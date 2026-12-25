// Constants and orbit formulas shared by every simulator, so that their numbers agree.
// tools/check_numbers.py compares them with the Python version in physics/orbit.py.
//
// The files in assets/js/ are plain scripts, not ES modules: browsers refuse to import modules
// into a page opened from file://.

const EARTH = Object.freeze({
  mu: 398600.4418,        // km³/s², strength of Earth's gravity: G times the mass of Earth
  radius: 6378.137,       // km, at the equator
  rotation: 7.2921159e-5, // rad/s, relative to the stars
  siderealDay: 86164.1,   // s, one full turn relative to the stars
});
const LIGHT_SPEED = 299792.458; // km/s
const DEFAULT_OBSERVER = Object.freeze({ name: "Kyiv", lat: 50.45, lon: 30.52 }); // °N, °E

/**
 * A circular orbit around a spherical Earth, with no air drag.
 *
 * @param {number} altitude  km above the equatorial radius
 * @returns {{radius: number, speed: number, period: number}}
 *   radius: km from the centre of Earth; speed: km/s; period: s for one full circle
 */
function circularOrbit(altitude) {
  // Fail loudly: a wrong number in a lesson is worse than a simulator that stops.
  if (!(altitude >= 0)) throw new RangeError(`An orbit cannot be ${altitude} km above the ground`);
  const radius = EARTH.radius + altitude;
  const speed = Math.sqrt(EARTH.mu / radius);
  return { radius, speed, period: 2 * Math.PI * radius / speed };
}

/** How strongly Earth pulls at an altitude in km, in km/s²: the speed gained per second of fall. */
function gravity(altitude) {
  return EARTH.mu / (EARTH.radius + altitude) ** 2;
}

/** The speed, in km/s, from which a body coasts away from Earth and never comes back. */
function escapeSpeed(altitude) {
  return Math.sqrt(2 * EARTH.mu / (EARTH.radius + altitude));
}

/**
 * The path of a body that flies parallel to the ground at one point and then only coasts.
 *
 * Its distance from the centre of Earth is size / (1 + stretch * cos(angle)), where the angle is
 * measured at the centre of Earth from that point. This covers a circle (stretch = 0), an ellipse
 * that starts at its lowest point (0 to 1) or at its highest (below 0), and a path that never
 * comes back (1 or more).
 *
 * @param {number} radius  km from the centre of Earth
 * @param {number} speed   km/s, parallel to the ground
 * @returns {{size: number, stretch: number, turning: number, opposite: number, period: number}}
 *   turning: distance times sideways speed, km²/s, the same along the whole path;
 *   opposite: km from the centre of Earth on the opposite side; period: s.
 *   The last two are Infinity if the body never returns.
 */
function coast(radius, speed) {
  const turning = radius * speed;
  const size = turning ** 2 / EARTH.mu;
  const stretch = size / radius - 1;
  if (stretch >= 1) return { size, stretch, turning, opposite: Infinity, period: Infinity };
  const opposite = size / (1 - stretch);
  const period = 2 * Math.PI * Math.sqrt(((radius + opposite) / 2) ** 3 / EARTH.mu);
  return { size, stretch, turning, opposite, period };
}

/** Distance from the centre of Earth, in km, at an angle in radians from the start of the path. */
function coastRadius(path, angle) {
  return path.size / (1 + path.stretch * Math.cos(angle));
}

/** The angle, in radians, at which the path meets the ground; null if it misses it. */
function landingAngle(path) {
  if (path.opposite >= EARTH.radius) return null;
  return Math.acos((path.size / EARTH.radius - 1) / path.stretch);
}

/** Where on the path, as an angle in radians, the body is some seconds after it was at `angle`. */
function coastAngle(path, angle, seconds) {
  const steps = Math.ceil(seconds / 10);
  const dt = seconds / steps;
  for (let i = 0; i < steps; i++) {
    const middle = angle + dt / 2 * path.turning / coastRadius(path, angle) ** 2;
    angle += dt * path.turning / coastRadius(path, middle) ** 2;
  }
  return angle;
}
