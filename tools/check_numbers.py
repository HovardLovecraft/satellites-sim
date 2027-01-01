#!/usr/bin/env python3
"""Check the numbers of the course.

Usage:  python3 tools/check_numbers.py

1. physics/ (Python) must agree with well-known values, such as the period of the ISS, and with a
   body that falls step by step, using nothing but the pull of gravity.
2. The simulators must agree with physics/. Their JavaScript runs in a hidden Chrome; if yours is
   in an unusual place, set the environment variable CHROME to its path.

The physics is written twice on purpose: when you add a formula to one side, add it to the other
side and to this file.

The exit code is 1 if anything disagrees.
"""
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from physics import orbit  # noqa: E402  (needs the path above)

SCRIPTS = [ROOT / "assets" / "js" / name for name in ("coast.js", "orbit.js", "map.js")]
ALTITUDES = [0, 420, 550, 2000, 20200, 35786]   # km
BAD_ALTITUDES = [("-5", -5), ("NaN", math.nan)]
LAUNCH_SPEEDS = [3, 7, 7.6, 9, 10.8, 11]        # km/s, sideways from 420 km
KYIV = orbit.GroundPoint(math.radians(50.45), math.radians(30.52))
LONDON = orbit.GroundPoint(math.radians(51.51), math.radians(-0.13))
QUITO = orbit.GroundPoint(math.radians(-0.18), math.radians(-78.47))
CAPE_TOWN = orbit.GroundPoint(math.radians(-33.93), math.radians(18.42))
ISS = (420, math.radians(51.6), 0.0)    # altitude, inclination, and where it crosses the equator
SEEN_FROM = [   # place, altitude in km, minimum elevation in degrees
    ("Kyiv", KYIV, 420, 0), ("Kyiv", KYIV, 420, 10), ("Kyiv", KYIV, 35786, 0),
    ("Cape Town", CAPE_TOWN, 550, 25), ("Quito", QUITO, 420, 0),
]
COMPASS = [     # azimuth in degrees and its name
    (0, "north"), (22, "north"), (23, "north-east"), (90, "east"), (140, "south-east"),
    (180, "south"), (230, "south-west"), (275, "west"), (337, "north-west"), (338, "north"),
    (359, "north"),
]
FLEETS = [      # constellations, and the minimum elevation in degrees
    (orbit.Constellation(550, math.radians(53), 1, 1), 0),
    (orbit.Constellation(550, math.radians(53), 1, 22), 25),
    (orbit.Constellation(1200, math.radians(70), 5, 8), 10),
    (orbit.Constellation(20200, math.radians(55), 6, 4), 5),
    (orbit.Constellation(35786, 0.0, 1, 3), 0),
]
SAME = 1e-9     # relative difference: allows rounding in the last digits, nothing more


def known_values():
    """(what, value from physics/, expected value, allowed error, unit)"""
    iss, gps, geo = (orbit.circular_orbit(h) for h in (420, 20200, 35786))
    return [
        ("ISS, 420 km: speed", iss.speed, 7.66, 0.005, "km/s"),
        ("ISS, 420 km: period", iss.period / 60, 93.0, 0.05, "min"),
        ("GPS, 20,200 km: period", gps.period / 3600, 11.98, 0.005, "h"),
        ("GEO, 35,786 km: period is a sidereal day", geo.period, orbit.SIDEREAL_DAY, 1, "s"),
        ("Earth's turn in a sidereal day",
         math.degrees(orbit.EARTH_ROTATION * orbit.SIDEREAL_DAY), 360, 0.001, "°"),
        ("Gravity on the ground", orbit.gravity(0) * 1000, 9.80, 0.005, "m/s²"),
        ("Escape speed from the ground", orbit.escape_speed(0), 11.2, 0.05, "km/s"),
    ]


def ground_values():
    """The same tuples as known_values(), for ground tracks, footprints and directions."""
    def degrees_up(observer, below, altitude=420):
        return math.degrees(orbit.look(observer, below, altitude).elevation)

    period = orbit.circular_orbit(420).period
    start, top, later = (orbit.subsatellite_point(*ISS, t) for t in (0, period / 4, period))
    edge = orbit.footprint_angle(420, math.radians(10))
    values = [
        ("ISS: shift per lap", math.degrees(orbit.track_shift(420)), 23.3, 0.05, "°"),
        ("ISS: the same, from two crossings", math.degrees(start.lon - later.lon), 23.3, 0.05, "°"),
        ("ISS: highest latitude", math.degrees(top.lat), 51.6, 1e-6, "°"),
        ("ISS: footprint radius", orbit.footprint_angle(420) * orbit.EARTH_RADIUS, 2254, 1, "km"),
        ("ISS: footprint radius above 10°", edge * orbit.EARTH_RADIUS, 1390, 1, "km"),
        ("GEO: footprint radius", math.degrees(orbit.footprint_angle(35786)), 81.3, 0.05, "°"),
        ("Straight overhead: elevation", degrees_up(KYIV, KYIV), 90, 1e-6, "°"),
        ("Straight overhead: distance", orbit.look(KYIV, KYIV, 420).distance, 420, 1e-6, "km"),
        ("On the edge of the 10° footprint: elevation",
         degrees_up(KYIV, KYIV._replace(lat=KYIV.lat - edge)), 10, 1e-6, "°"),
        ("ISS above Kyiv, seen from London: elevation", degrees_up(LONDON, KYIV), 1.1, 0.05, "°"),
    ]
    geo = orbit.GEO_ALTITUDE
    values += [
        ("GEO: up and down, straight below", orbit.relay_delay(geo), 0.2387, 5e-5, "s"),
        ("GEO: up and down, at the edge", orbit.relay_delay(geo, 0), 0.2781, 5e-5, "s"),
        ("GEO: share of Earth", 100 * orbit.footprint_share(orbit.footprint_angle(geo)), 42.4, 0.05, "%"),
        ("GEO from Kyiv, straight south: elevation",
         degrees_up(KYIV, orbit.GroundPoint(0.0, KYIV.lon), geo), 32.2, 0.05, "°"),
        ("GEO from Kyiv: slant_range() against look()", orbit.slant_range(
            geo, orbit.look(KYIV, orbit.GroundPoint(0.0, KYIV.lon), geo).elevation),
         orbit.look(KYIV, orbit.GroundPoint(0.0, KYIV.lon), geo).distance, 1e-6, "km"),
    ]
    origin = orbit.GroundPoint(0.0, 0.0)
    for name, lat, lon, azimuth in (("north", 1, 0, 0), ("east", 0, 1, 90),
                                    ("south", -1, 0, 180), ("west", 0, -1, 270)):
        below = orbit.GroundPoint(math.radians(lat), math.radians(lon))
        values.append((f"Satellite in the {name}: azimuth",
                       math.degrees(orbit.look(origin, below, 420).azimuth), azimuth, 1e-6, "°"))
    return values


def fall_step_by_step(radius, speed):
    """Fly by adding up gravity every half second, with no orbit formula at all.

    Returns the angle flown, the distance from the centre of Earth and the time, either at the
    ground or on the opposite side of Earth, whichever comes first.
    """
    dt = 0.5
    x, y, vx, vy, time = 0.0, radius, speed, 0.0, 0.0

    def pull(x, y):
        k = -orbit.EARTH_MU / math.hypot(x, y) ** 3
        return k * x, k * y

    ax, ay = pull(x, y)
    while x >= 0 and math.hypot(x, y) > orbit.EARTH_RADIUS:
        x += vx * dt + ax * dt * dt / 2
        y += vy * dt + ay * dt * dt / 2
        bx, by = pull(x, y)
        vx += (ax + bx) * dt / 2
        vy += (ay + by) * dt / 2
        ax, ay = bx, by
        time += dt
    return math.atan2(x, y) % (2 * math.pi), math.hypot(x, y), time


def coasting_values():
    """The same tuples as known_values(), for coast() against the step-by-step fall."""
    start = orbit.EARTH_RADIUS + 420
    values = []
    for speed in (3, 7, 7.6, 9):
        path = orbit.coast(start, speed)
        angle, radius, time = fall_step_by_step(start, speed)
        landing = orbit.landing_angle(path)
        if landing is None:
            values += [(f"{speed} km/s from 420 km: far side", path.opposite, radius, 1, "km"),
                       (f"{speed} km/s from 420 km: half a lap", path.period / 2, time, 1, "s")]
        else:
            values.append((f"{speed} km/s from 420 km: lands after", landing * orbit.EARTH_RADIUS,
                           angle * orbit.EARTH_RADIUS, 5, "km"))
        values.append((f"{speed} km/s from 420 km: distance at that time",
                       orbit.coast_radius(path, orbit.coast_angle(path, 0, time)), radius, 1, "km"))
    return values


def simulator_values():
    """(JavaScript expression, the value that physics/ gives)"""
    pairs = [
        ("EARTH.mu", orbit.EARTH_MU),
        ("EARTH.radius", orbit.EARTH_RADIUS),
        ("EARTH.rotation", orbit.EARTH_ROTATION),
        ("EARTH.siderealDay", orbit.SIDEREAL_DAY),
        ("LIGHT_SPEED", orbit.LIGHT_SPEED),
        ("GEO_ALTITUDE", orbit.GEO_ALTITUDE),
    ]
    for h in ALTITUDES:
        for name, value in orbit.circular_orbit(h)._asdict().items():
            pairs.append((f"circularOrbit({h}).{name}", value))
        pairs.append((f"gravity({h})", orbit.gravity(h)))
        pairs.append((f"escapeSpeed({h})", orbit.escape_speed(h)))
    start = orbit.EARTH_RADIUS + 420
    for speed in LAUNCH_SPEEDS:
        path, js = orbit.coast(start, speed), f"coast({start}, {speed})"
        for name, value in path._asdict().items():
            pairs.append((f"{js}.{name}", value))
        pairs.append((f"coastRadius({js}, 0.5)", orbit.coast_radius(path, 0.5)))
        pairs.append((f"landingAngle({js})", orbit.landing_angle(path)))
        pairs.append((f"coastAngle({js}, 0.1, 1234)", orbit.coast_angle(path, 0.1, 1234)))
    for place in (KYIV, LONDON, QUITO):
        js_place = f"{{ lat: {place.lat!r}, lon: {place.lon!r} }}"
        for altitude, degrees, seconds in ((420, 51.6, 1234), (550, 53, 50000), (600, 97.8, -700),
                                           (550, 0, 3000), (35786, 0, 40000)):
            js = f"subsatellitePoint({altitude}, {math.radians(degrees)!r}, 0.5, {seconds})"
            below = orbit.subsatellite_point(altitude, math.radians(degrees), 0.5, seconds)
            pairs += [(f"{js}.{name}", value) for name, value in below._asdict().items()]
            pairs += [(f"look({js_place}, {js}, {altitude}).{name}", value)
                      for name, value in orbit.look(place, below, altitude)._asdict().items()]
    for h in (420, 550, 20200, 35786):
        pairs.append((f"trackShift({h})", orbit.track_shift(h)))
        for degrees in (0, 10, 25):
            angle = math.radians(degrees)
            pairs.append((f"footprintAngle({h}, {angle!r})", orbit.footprint_angle(h, angle)))
            pairs.append((f"footprintShare({angle!r})", orbit.footprint_share(angle)))
            pairs.append((f"slantRange({h}, {angle!r})", orbit.slant_range(h, angle)))
            pairs.append((f"relayDelay({h}, {angle!r})", orbit.relay_delay(h, angle)))
    for _, place, h, degrees in SEEN_FROM:
        angle = math.radians(degrees)
        pairs.append((f"lowestInclination({place.lat!r}, {h}, {angle!r})",
                      orbit.lowest_inclination(place.lat, h, angle)))
    for degrees, _ in COMPASS:
        angle = math.radians(degrees)
        pairs.append((f"compassName({angle!r})", orbit.compass_name(angle)))
    for fleet, degrees in FLEETS:       # Python looks at every satellite, JavaScript does not
        js, limit = js_fleet(fleet), math.radians(degrees)
        last = len(orbit.constellation_points(fleet, 0.3, 5000)) - 1
        for name, value in orbit.constellation_points(fleet, 0.3, 5000)[last]._asdict().items():
            pairs.append((f"constellationPoints({js}, 0.3, 5000)[{last}].{name}", value))
        for place in (KYIV, QUITO):
            js_place = f"{{ lat: {place.lat!r}, lon: {place.lon!r} }}"
            for seconds in range(0, 86400, 7000):
                pairs.append((f"satellitesInView({js}, 0.3, {js_place}, {limit!r}, {seconds})",
                              orbit.satellites_in_view(fleet, 0.3, place, limit, seconds)))
            pairs.append((f"longestGap({js}, 0.3, {js_place}, {limit!r}, 20000)",
                          orbit.longest_gap(fleet, 0.3, place, limit, 20000)))
    return pairs


def js_fleet(fleet):
    """A Constellation as JavaScript."""
    return (f"{{ altitude: {fleet.altitude}, inclination: {fleet.inclination!r}, "
            f"planes: {fleet.planes}, perPlane: {fleet.per_plane} }}")


def check_coverage(shares):
    """Compare the coverage map of the simulator, made of squares of 1°, with covered_share(),
    which tries single places. Yields (passed, text).
    """
    for (fleet, degrees), share in zip(FLEETS, shares):
        angle = orbit.footprint_angle(fleet.altitude, math.radians(degrees))
        own = orbit.covered_share(orbit.constellation_points(fleet, 0.3, 5000), angle)
        yield abs(own - share) < 0.005, (f"{fleet.planes} x {fleet.per_plane} at {fleet.altitude:,} km cover "
                                         f"{100 * share:.1f}% of Earth (Python: {100 * own:.1f}%)")


def check_passes(place, found):
    """Check the passes of the ISS in 24 hours that findPasses() found, with look() from Python.

    Yields (passed, text).
    """
    def degrees_up(seconds):
        below = orbit.subsatellite_point(*ISS, seconds)
        return math.degrees(orbit.look(place, below, ISS[0]).elevation)

    up = [t for t in range(0, 86401, 5) if degrees_up(t) > 0]
    inside = [t for t in up if any(p["rise"] <= t <= p["set"] for p in found)]
    yield up == inside, f"{len(found)} passes in 24 hours cover every moment when the ISS is up"
    worst = max(abs(degrees_up(p[end])) for p in found for end in ("rise", "set") if p[end] > 0)
    yield worst < 0.01, f"the ISS is on the horizon at every rise and set (within {worst:.4f}°)"
    wrong = max(abs(math.degrees(p["highest"]) - max(
        degrees_up(p["rise"] + (p["set"] - p["rise"]) * i / 500) for i in range(501))) for p in found)
    yield wrong < 0.1, f"the highest elevation of every pass is right (within {wrong:.4f}°)"


def compare_passes(place, found):
    """Compare passes() from Python with the passes that findPasses() found. Yields (passed, text).

    The limits are wide because passes() looks at the sky only every 5 s.
    """
    def azimuth(seconds):
        return orbit.look(place, orbit.subsatellite_point(*ISS, seconds), ISS[0]).azimuth

    own = orbit.passes(*ISS, place, 86400)
    yield len(own) == len(found), f"passes() in Python finds {len(own)}, the simulator {len(found)}"
    pairs = list(zip(own, found))
    late = max((abs(getattr(a, end) - b[end]) for a, b in pairs for end in ("rise", "set")), default=0)
    yield late <= 5.1, f"their rises and sets differ by at most {late:.1f} s"
    off = max((abs(math.degrees(a.highest - b["highest"])) for a, b in pairs), default=0)
    yield off <= 3, f"their highest elevations differ by at most {off:.1f}°"
    turns = [getattr(a, f"{end}_azimuth") - azimuth(b[end]) for a, b in pairs for end in ("rise", "set")]
    off = max((abs(math.degrees(math.remainder(t, 2 * math.pi))) for t in turns), default=0)
    yield off <= 2, f"their directions of rise and set differ by at most {off:.1f}°"


def check_lowest_inclination():
    """Check lowest_inclination() for SEEN_FROM with look(). Yields (passed, text).

    The satellite comes closest when the top of its track has the longitude of the observer.
    """
    for name, place, altitude, limit in SEEN_FROM:
        inclination = orbit.lowest_inclination(place.lat, altitude, math.radians(limit))
        top = orbit.GroundPoint(math.copysign(inclination, place.lat), place.lon)
        highest = math.degrees(orbit.look(place, top, altitude).elevation)
        passed = highest >= limit if inclination == 0 else math.isclose(highest, limit, abs_tol=1e-6)
        yield passed, (f"{name}, {altitude:,} km, above {limit}°: lowest inclination "
                       f"{math.degrees(inclination):.1f}°, highest elevation {highest:.1f}°")


def same(got, value):
    """Compare a value from JavaScript with one from Python: a number, a text, infinity or nothing."""
    if value is None:
        return got is None
    if isinstance(value, str):
        return got == value
    if math.isinf(value):
        return got == "Infinity"
    return isinstance(got, (int, float)) and math.isclose(got, value, rel_tol=SAME, abs_tol=1e-12)


def refuses(altitude):
    try:
        orbit.circular_orbit(altitude)
    except ValueError:
        return True
    return False


def find_chrome():
    places = [
        os.environ.get("CHROME"),
        *map(shutil.which, ("google-chrome", "google-chrome-stable", "chromium", "chrome")),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for place in places:
        if place and Path(place).is_file():
            return place
    sys.exit("Chrome not found, so the simulators were not checked. Set CHROME to its path.")


def run_javascript(expressions):
    """Evaluate expressions next to the shared scripts. An error comes back as its text."""
    scripts = "".join(f'<script src="{path.as_uri()}"></script>' for path in SCRIPTS)
    tries = ",".join(f"() => {e}" for e in expressions)
    page = f"""<!DOCTYPE html><meta charset="utf-8">{scripts}<pre id="result"></pre><script>
        document.getElementById("result").textContent = JSON.stringify([{tries}].map((f) => {{
          try {{
            const value = f();
            return value === Infinity ? "Infinity" : value;     // JSON has no infinity
          }} catch (error) {{ return String(error); }}
        }}));</script>"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "check.html"
        path.write_text(page, encoding="utf-8")
        done = subprocess.run(
            [find_chrome(), "--headless", "--disable-gpu", "--no-first-run",
             f"--user-data-dir={folder}/profile", "--dump-dom", path.as_uri()],
            capture_output=True, text=True, encoding="utf-8", timeout=60)
    result = re.search(r'<pre id="result">(.+?)</pre>', done.stdout, re.S)
    if not result:
        sys.exit(f"Chrome gave no result.\n{done.stderr}")
    return json.loads(html.unescape(result[1]))


def main():
    wrong = 0

    def report(passed, text):
        nonlocal wrong
        wrong += not passed
        print("  ok   " if passed else "  WRONG", text)

    print("Python against known values and a step-by-step fall")
    for what, value, expected, error, unit in known_values() + coasting_values() + ground_values():
        report(abs(value - expected) <= error,
               f"{what}: {value:.3f} {unit} (expected {expected:.10g} ± {error})")
    for name, altitude in BAD_ALTITUDES:
        report(refuses(altitude), f"an altitude of {name} km raises ValueError")
    for passed, text in check_lowest_inclination():
        report(passed, text)
    wrong_names = [a for a, name in COMPASS if orbit.compass_name(math.radians(a)) != name]
    report(not wrong_names, f"compass_name() is right for {len(COMPASS) - len(wrong_names)} "
                            f"of {len(COMPASS)} azimuths")

    print("Simulators against Python")
    pairs = simulator_values()
    places = {"Kyiv": KYIV, "Quito": QUITO}
    groups = [
        [e for e, _ in pairs],
        [f"circularOrbit({n})" for n, _ in BAD_ALTITUDES],
        [f"findPasses({', '.join(map(repr, ISS))}, {{ lat: {p.lat!r}, lon: {p.lon!r} }}, 0, 86400)"
         for p in places.values()],
        [f"coveredShare(coverageMap(constellationPoints({js_fleet(fleet)}, 0.3, 5000), "
         f"footprintAngle({fleet.altitude}, {math.radians(degrees)!r})))" for fleet, degrees in FLEETS],
    ]
    results = iter(run_javascript([e for group in groups for e in group]))
    values, refusals, passes, shares = [[next(results) for _ in g] for g in groups]
    differ = [(e, got, value) for (e, value), got in zip(pairs, values)
              if not same(got, value)]
    for expression, got, value in differ:
        report(False, f"{expression}: simulator {got}, Python {value}")
    if not differ:
        report(True, f"all {len(pairs)} values agree")
    for (name, _), got in zip(BAD_ALTITUDES, refusals):
        report(str(got).startswith("RangeError"), f"an altitude of {name} km raises RangeError")
    for (name, place), found in zip(places.items(), passes):
        for passed, text in (*check_passes(place, found), *compare_passes(place, found)):
            report(passed, f"{name}: {text}")

    for passed, text in check_coverage(shares):
        report(passed, text)

    print(f"{wrong} wrong" if wrong else "All numbers agree.")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
