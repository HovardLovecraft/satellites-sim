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

// Places on the ground are { lat, lon } in radians: north and east are positive. The cities that a
// reader can choose are in map.js.

/** An angle in radians, brought into the range from -pi to pi. */
function wrapAngle(angle) {
  const turn = 2 * Math.PI;
  return ((angle + Math.PI) % turn + turn) % turn - Math.PI;
}

/**
 * How far Earth turns during one lap, in radians: each lap crosses the equator this much farther
 * west than the one before. The orbit plane itself is taken to stand still.
 */
function trackShift(altitude) {
  return EARTH.rotation * circularOrbit(altitude).period;
}

/**
 * The place directly under a satellite on a circular orbit.
 *
 * @param {number} altitude     km
 * @param {number} inclination  radians
 * @param {number} crossing     longitude, in radians, where it crosses the equator on its way
 *                              north when seconds = 0
 * @param {number} seconds
 * @returns {{lat: number, lon: number}}
 */
function subsatellitePoint(altitude, inclination, crossing, seconds) {
  const travelled = 2 * Math.PI * seconds / circularOrbit(altitude).period;
  const lat = Math.asin(Math.sin(inclination) * Math.sin(travelled));
  // Where it would be if Earth stood still:
  const east = Math.atan2(Math.cos(inclination) * Math.sin(travelled), Math.cos(travelled));
  return { lat, lon: wrapAngle(crossing + east - EARTH.rotation * seconds) };
}

/**
 * Look from an observer at a satellite that is `altitude` km above the point `below`.
 *
 * @returns {{azimuth: number, elevation: number, distance: number}}
 *   azimuth: radians from north, clockwise; elevation: radians above the horizon, negative below
 *   it; distance: km in a straight line
 */
function look(observer, below, altitude) {
  const { sin, cos } = Math;
  const turn = below.lon - observer.lon;
  // The direction from the centre of Earth to the satellite, split along the observer's east,
  // north and up.
  const east = cos(below.lat) * sin(turn);
  const north = cos(observer.lat) * sin(below.lat) - sin(observer.lat) * cos(below.lat) * cos(turn);
  const up = sin(observer.lat) * sin(below.lat) + cos(observer.lat) * cos(below.lat) * cos(turn);
  const radius = EARTH.radius + altitude;
  const level = radius * Math.hypot(east, north);
  const height = radius * up - EARTH.radius;  // the observer stands on the ground, not in the centre
  const azimuth = Math.atan2(east, north);
  return {
    azimuth: azimuth < 0 ? azimuth + 2 * Math.PI : azimuth,
    elevation: Math.atan2(height, level),
    distance: Math.hypot(level, height),
  };
}

/**
 * The radius of the footprint, as an angle in radians at the centre of Earth. An observer inside
 * it sees the satellite at least `minElevation` radians above the horizon.
 */
function footprintAngle(altitude, minElevation = 0) {
  return Math.acos(EARTH.radius / (EARTH.radius + altitude) * Math.cos(minElevation)) - minElevation;
}

/**
 * The lowest inclination, in radians, at which a satellite can ever be seen from a latitude, at
 * least `minElevation` radians above the horizon.
 */
function lowestInclination(latitude, altitude, minElevation = 0) {
  return Math.max(0, Math.abs(latitude) - footprintAngle(altitude, minElevation));
}

/**
 * All passes over an observer between two moments, in seconds as in subsatellitePoint().
 *
 * It looks at the sky every 10 s, then finds each rise and set more precisely by halving the
 * interval in which it happened. A pass already under way at `from` is counted from there.
 *
 * @returns {{rise: number, set: number, highest: number, best: number}[]}
 *   rise, set, best (the moment when the satellite is highest): s; highest: elevation, radians
 */
function findPasses(altitude, inclination, crossing, observer, from, to) {
  const elevation = (t) =>
    look(observer, subsatellitePoint(altitude, inclination, crossing, t), altitude).elevation;
  function horizonBetween(a, b) {             // the satellite is up at one of the two, not at both
    const upAtA = elevation(a) > 0;
    while (b - a > 0.01) {
      const middle = (a + b) / 2;
      if (elevation(middle) > 0 === upAtA) a = middle; else b = middle;
    }
    return (a + b) / 2;
  }
  function topBetween(a, b) {
    while (b - a > 0.01) {
      const third = (b - a) / 3;
      if (elevation(a + third) < elevation(b - third)) a += third; else b -= third;
    }
    return (a + b) / 2;
  }
  const passes = [];
  let previous = from, rise = elevation(from) > 0 ? from : null;
  while (previous < to) {
    const now = Math.min(previous + 10, to);
    const up = elevation(now) > 0;
    if (up && rise === null) rise = horizonBetween(previous, now);
    if (rise !== null && (!up || now === to)) {
      const set = up ? to : horizonBetween(previous, now);
      const best = topBetween(rise, set);
      passes.push({ rise, set, best, highest: elevation(best) });
      rise = null;
    }
    previous = now;
  }
  return passes;
}
