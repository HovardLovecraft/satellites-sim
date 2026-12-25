"""Orbit physics of the course, in plain Python.

This is the reference: tools/check_numbers.py compares the numbers of the simulators with it.
Units are km, seconds and radians, unless a name says otherwise.
"""
from math import acos, ceil, cos, inf, pi, sqrt
from typing import NamedTuple

EARTH_MU = 398600.4418          # km³/s², strength of Earth's gravity: G times the mass of Earth
EARTH_RADIUS = 6378.137         # km, at the equator
EARTH_ROTATION = 7.2921159e-5   # rad/s, relative to the stars
SIDEREAL_DAY = 86164.1          # s, one full turn of Earth relative to the stars
LIGHT_SPEED = 299792.458        # km/s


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
