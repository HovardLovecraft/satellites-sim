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

SCRIPTS = [ROOT / "assets" / "js" / "orbit.js"]
ALTITUDES = [0, 420, 550, 2000, 20200, 35786]   # km
BAD_ALTITUDES = [("-5", -5), ("NaN", math.nan)]
LAUNCH_SPEEDS = [3, 7, 7.6, 9, 10.8, 11]        # km/s, sideways from 420 km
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
    return pairs


def same(got, value):
    """Compare a value from JavaScript with one from Python: a number, infinity or nothing."""
    if value is None:
        return got is None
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
    for what, value, expected, error, unit in known_values() + coasting_values():
        report(abs(value - expected) <= error,
               f"{what}: {value:.3f} {unit} (expected {expected:.10g} ± {error})")
    for name, altitude in BAD_ALTITUDES:
        report(refuses(altitude), f"an altitude of {name} km raises ValueError")

    print("Simulators against Python")
    pairs = simulator_values()
    results = run_javascript([e for e, _ in pairs] + [f"circularOrbit({n})" for n, _ in BAD_ALTITUDES])
    differ = [(e, got, value) for (e, value), got in zip(pairs, results)
              if not same(got, value)]
    for expression, got, value in differ:
        report(False, f"{expression}: simulator {got}, Python {value}")
    if not differ:
        report(True, f"all {len(pairs)} values agree")
    for (name, _), got in zip(BAD_ALTITUDES, results[len(pairs):]):
        report(str(got).startswith("RangeError"), f"an altitude of {name} km raises RangeError")

    print(f"{wrong} wrong" if wrong else "All numbers agree.")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
