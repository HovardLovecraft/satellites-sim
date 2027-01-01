"""Orbit physics of the course, in plain Python.

This is the reference: tools/check_numbers.py compares the numbers of the simulators with it.
Units are km, seconds and radians, unless a name says otherwise.
"""
from math import acos, asin, atan2, ceil, cos, hypot, inf, pi, sin, sqrt
from typing import NamedTuple

EARTH_MU = 398600.4418          # km³/s², strength of Earth's gravity: G times the mass of Earth
EARTH_RADIUS = 6378.137         # km, at the equator
EARTH_ROTATION = 7.2921159e-5   # rad/s, relative to the stars
SIDEREAL_DAY = 86164.1          # s, one full turn of Earth relative to the stars
LIGHT_SPEED = 299792.458        # km/s
GEO_ALTITUDE = 35786            # km, where one lap takes a sidereal day
COMPASS = ("north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west")


class CircularOrbit(NamedTuple):
    radius: float   # km from the centre of Earth
    speed: float    # km/s
    period: float   # s for one full circle


def circular_orbit(altitude):
    """A circular orbit `altitude` km above the equatorial radius: spherical Earth, no air drag.

    Raises ValueError if there is no such orbit (a negative altitude or NaN), because a wrong
    number in a lesson is worse than an error.
    """
    if not altitude >= 0:   # also true for NaN, unlike `altitude < 0`
        raise ValueError(f"an orbit cannot be {altitude} km above the ground")
    orbit_radius = altitude + EARTH_RADIUS
    speed = sqrt(EARTH_MU / orbit_radius)
    period = 2 * pi * orbit_radius / speed
    return CircularOrbit(orbit_radius, speed, period)


def gravity(altitude):
    """How strongly Earth pulls at `altitude` km, in km/s²: the speed gained per second of fall."""
    return EARTH_MU / (EARTH_RADIUS + altitude) ** 2


def escape_speed(altitude):
    """The speed, in km/s, from which a body coasts away from Earth and never comes back."""
    return sqrt(2 * EARTH_MU / (EARTH_RADIUS + altitude))


class Coast(NamedTuple):
    """The path of a body that flies parallel to the ground at one point and then only coasts.

    Its distance from the centre of Earth is size / (1 + stretch * cos(angle)), where `angle` is
    measured at the centre of Earth from that point. This covers a circle (stretch = 0), an
    ellipse that starts at its lowest point (0 to 1) or at its highest (below 0), and a path that
    never comes back (1 or more).
    """
    size: float         # km
    stretch: float
    turning: float      # km²/s: distance times sideways speed; it never changes along the path
    opposite: float     # km from the centre of Earth on the opposite side; inf if it never returns
    period: float       # s; inf if it never returns


def coast(radius, speed):
    """Coast from `radius` km from the centre of Earth, at `speed` km/s parallel to the ground."""
    turning = radius * speed
    size = turning ** 2 / EARTH_MU
    stretch = size / radius - 1
    if stretch >= 1:
        return Coast(size, stretch, turning, inf, inf)
    opposite = size / (1 - stretch)
    period = 2 * pi * sqrt(((radius + opposite) / 2) ** 3 / EARTH_MU)
    return Coast(size, stretch, turning, opposite, period)


def coast_radius(path, angle):
    """Distance from the centre of Earth, in km, at `angle` radians from the start of the path."""
    return path.size / (1 + path.stretch * cos(angle))


def landing_angle(path):
    """The angle, in radians, at which the path meets the ground; None if it misses it."""
    if path.opposite >= EARTH_RADIUS:
        return None
    return acos((path.size / EARTH_RADIUS - 1) / path.stretch)


def coast_angle(path, angle, seconds):
    """Where on the path, as an angle in radians, the body is `seconds` after it was at `angle`."""
    steps = ceil(seconds / 10)
    for _ in range(steps):
        dt = seconds / steps
        middle = angle + dt / 2 * path.turning / coast_radius(path, angle) ** 2
        angle += dt * path.turning / coast_radius(path, middle) ** 2
    return angle


class GroundPoint(NamedTuple):
    """A place on the ground, in radians: Kyiv is GroundPoint(radians(50.45), radians(30.52))."""
    lat: float      # north is positive
    lon: float      # -pi to pi, east is positive


def track_shift(altitude):
    """How far Earth turns during one lap, in radians: each lap crosses the equator this much
    farther west than the one before. The orbit plane itself is taken to stand still.
    """
    return EARTH_ROTATION * circular_orbit(altitude).period


def subsatellite_point(altitude, inclination, crossing, seconds):
    """The place directly under a satellite on a circular orbit.

    At seconds = 0 it crosses the equator on its way north, above the longitude `crossing`.
    All angles are in radians.
    """
    travelled = 2 * pi * seconds / circular_orbit(altitude).period
    lat = asin(sin(inclination) * sin(travelled))
    east = atan2(cos(inclination) * sin(travelled), cos(travelled))     # if Earth stood still
    lon = crossing + east - EARTH_ROTATION * seconds
    return GroundPoint(lat, (lon + pi) % (2 * pi) - pi)


class Look(NamedTuple):
    """Where an observer has to look to see a satellite."""
    azimuth: float      # radians from north, clockwise: east is pi / 2
    elevation: float    # radians above the horizon; negative means below it
    distance: float     # km in a straight line


def look(observer, below, altitude):
    """Look from `observer` at a satellite that is `altitude` km above the point `below`."""
    turn = below.lon - observer.lon
    # The direction from the centre of Earth to the satellite, split along the observer's
    # east, north and up.
    east = cos(below.lat) * sin(turn)
    north = cos(observer.lat) * sin(below.lat) - sin(observer.lat) * cos(below.lat) * cos(turn)
    up = sin(observer.lat) * sin(below.lat) + cos(observer.lat) * cos(below.lat) * cos(turn)
    radius = EARTH_RADIUS + altitude
    level = radius * hypot(east, north)
    height = radius * up - EARTH_RADIUS     # the observer stands on the ground, not in the centre
    return Look(atan2(east, north) % (2 * pi), atan2(height, level), hypot(level, height))


def footprint_angle(altitude, min_elevation=0):
    """The radius of the footprint, as an angle in radians at the centre of Earth.

    An observer inside it sees the satellite at least `min_elevation` radians above the horizon.
    Multiply by EARTH_RADIUS to get km along the ground.
    """
    return acos(EARTH_RADIUS / (EARTH_RADIUS + altitude) * cos(min_elevation)) - min_elevation


def footprint_share(angle):
    """The share of Earth's surface, from 0 to 1, inside a footprint with the radius `angle`."""
    return (1 - cos(angle)) / 2


def slant_range(altitude, elevation):
    """The distance, in km, to a satellite that an observer sees `elevation` radians up."""
    level = EARTH_RADIUS * cos(elevation)
    return sqrt((EARTH_RADIUS + altitude) ** 2 - level ** 2) - EARTH_RADIUS * sin(elevation)


def relay_delay(altitude, elevation=pi / 2):
    """Seconds that a signal needs from the ground to a satellite and down to the ground again.

    Both ends see the satellite at the same elevation; pi / 2 is straight up, the shortest way.
    """
    return 2 * slant_range(altitude, elevation) / LIGHT_SPEED


def lowest_inclination(latitude, altitude, min_elevation=0):
    """The lowest inclination at which a satellite can ever be seen from `latitude`, in radians.

    "Seen" means at least `min_elevation` radians above the horizon. The answer is 0 if a satellite
    that stays above the equator can be seen too. Southern latitudes are negative.
    """
    footprint = footprint_angle(altitude, min_elevation)
    distance = abs(latitude)
    return max(0, distance - footprint)


def compass_name(azimuth):
    """The nearest of the eight directions: "north", "north-east", "east" and so on, clockwise.

    `azimuth` is in radians, from 0 to 2 pi. compassName() in assets/js/map.js does the same.
    """
    return COMPASS[round(azimuth / (pi / 4)) % 8]   # % 8: after north-west comes north again


class Pass(NamedTuple):
    """One pass over an observer. Times are in seconds, as in subsatellite_point()."""
    rise: float
    set: float
    highest: float          # the highest elevation of the pass, in radians
    rise_azimuth: float     # radians from north, clockwise
    set_azimuth: float


def passes(altitude, inclination, crossing, observer, seconds):
    """All passes over `observer` from 0 to `seconds`, as a list of Pass in order of time.

    A pass already under way at 0 rises at 0, and one not finished at the end sets at `seconds`.
    See "A pass lasts minutes" in lesson 2. findPasses() in assets/js/orbit.js does the same job for
    the simulators, and tools/check_numbers.py compares the two.
    """
    def look_up(time):
        below = subsatellite_point(altitude, inclination, crossing, time)
        return look(observer, below, altitude)

    def finished(rise, end, highest):
        return Pass(rise, end, highest, look_up(rise).azimuth, look_up(end).azimuth)

    found = []
    rise = None                 # None means: no pass right now
    highest = 0
    for time in range(0, seconds + 1, 5):
        angle = look_up(time).elevation
        if angle > 0:           # above the horizon
            if rise is None:    # it was under the horizon 5 s ago: the pass begins
                rise = time
                highest = angle
            highest = max(highest, angle)
        elif rise is not None:  # it was up 5 s ago: the pass is over
            found.append(finished(rise, time, highest))
            rise = None
    if rise is not None:        # still up when the time runs out
        found.append(finished(rise, seconds, highest))
    return found


class Constellation(NamedTuple):
    """Satellites on equal circular orbits: `planes` orbit planes with `per_plane` satellites each.

    The planes are spread evenly around the globe, and the satellites evenly along each plane.
    """
    altitude: float
    inclination: float
    planes: int
    per_plane: int


def constellation_points(constellation, crossing, seconds):
    """The subsatellite points of all satellites, plane by plane.

    The first satellite is the one of subsatellite_point() with the same `crossing`. Each plane flies
    a little ahead of the plane before it: all these leads add up to one gap between satellites.
    """
    altitude, inclination, planes, per_plane = constellation
    period = circular_orbit(altitude).period
    points = []
    for plane in range(planes):
        for number in range(per_plane):
            lap = (number + plane / planes) / per_plane     # how many laps ahead of the first one
            node = crossing + 2 * pi * plane / planes + EARTH_ROTATION * lap * period
            points.append(subsatellite_point(altitude, inclination, node, seconds + lap * period))
    return points


def satellites_in_view(constellation, crossing, observer, min_elevation, seconds):
    """How many satellites an observer sees at least `min_elevation` radians above the horizon."""
    points = constellation_points(constellation, crossing, seconds)
    return sum(look(observer, p, constellation.altitude).elevation >= min_elevation for p in points)


def longest_gap(constellation, crossing, observer, min_elevation, seconds):
    """The longest time, in seconds, with no satellite in view between 0 and `seconds`.

    It looks at the sky once a minute.
    """
    longest = gap = 0
    for time in range(0, seconds, 60):
        seen = satellites_in_view(constellation, crossing, observer, min_elevation, time)
        gap = 0 if seen else gap + 60
        longest = max(longest, gap)
    return longest


def covered_share(points, angle, samples=4000):
    """The share of Earth, from 0 to 1, inside at least one footprint with the radius `angle`.

    `points` are the subsatellite points. It tries places spread evenly over the globe.
    """
    covered = 0
    for i in range(samples):
        up = 1 - (2 * i + 1) / samples      # the sine of the latitude
        level = sqrt(1 - up * up)
        lon = i * pi * (3 - sqrt(5))        # the golden angle: no two places line up
        covered += any(up * sin(p.lat) + level * cos(p.lat) * cos(p.lon - lon) >= cos(angle)
                       for p in points)
    return covered / samples
