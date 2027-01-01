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
const GEO_ALTITUDE = 35786;     // km, where one lap takes a sidereal day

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

/** The share of Earth's surface, from 0 to 1, inside a footprint with the radius `angle`. */
function footprintShare(angle) {
  return (1 - Math.cos(angle)) / 2;
}

/** The distance, in km, to a satellite that an observer sees `elevation` radians up. */
function slantRange(altitude, elevation) {
  const level = EARTH.radius * Math.cos(elevation);
  return Math.sqrt((EARTH.radius + altitude) ** 2 - level ** 2) - EARTH.radius * Math.sin(elevation);
}

/**
 * Seconds that a signal needs from the ground to a satellite and down to the ground again. Both
 * ends see the satellite at the same elevation; straight up is the shortest way.
 */
function relayDelay(altitude, elevation = Math.PI / 2) {
  return 2 * slantRange(altitude, elevation) / LIGHT_SPEED;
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

// A constellation is { altitude, inclination, planes, perPlane }: orbit planes spread evenly around
// the globe, with satellites spread evenly along each plane. Each plane flies a little ahead of the
// plane before it: all these leads add up to one gap between satellites.

/** How far the first satellite of a plane is ahead of the first one of plane 0, in radians. */
function planeLead({ planes, perPlane }, plane) {
  return 2 * Math.PI * plane / planes / perPlane;
}

/**
 * The subsatellite points of all satellites, plane by plane. The first satellite is the one of
 * subsatellitePoint() with the same `crossing`.
 */
function constellationPoints(constellation, crossing, seconds) {
  const { altitude, inclination, planes, perPlane } = constellation;
  const { period } = circularOrbit(altitude);
  const points = [];
  for (let plane = 0; plane < planes; plane++) {
    for (let number = 0; number < perPlane; number++) {
      const ahead = (number / perPlane + planeLead(constellation, plane) / (2 * Math.PI)) * period;
      const node = crossing + 2 * Math.PI * plane / planes + EARTH.rotation * ahead;
      points.push(subsatellitePoint(altitude, inclination, node, seconds + ahead));
    }
  }
  return points;
}

/**
 * How many satellites an observer sees at least `minElevation` radians above the horizon.
 *
 * It doesn't look at every satellite. In each plane it finds the stretch of the orbit that the
 * observer can see, and counts the satellites that are in it.
 */
function satellitesInView(constellation, crossing, observer, minElevation, seconds) {
  const { altitude, inclination, planes, perPlane } = constellation;
  const edge = Math.cos(footprintAngle(altitude, minElevation));
  const flown = 2 * Math.PI * seconds / circularOrbit(altitude).period;
  const gap = 2 * Math.PI / perPlane;
  let count = 0;
  for (let plane = 0; plane < planes; plane++) {
    // The observer, as seen from the plane: towards its crossing of the equator, and a quarter
    // of a lap after it
    const lon = observer.lon - crossing - 2 * Math.PI * plane / planes + EARTH.rotation * seconds;
    const start = Math.cos(observer.lat) * Math.cos(lon);
    const quarter = Math.cos(observer.lat) * Math.sin(lon) * Math.cos(inclination)
      + Math.sin(observer.lat) * Math.sin(inclination);
    const near = Math.hypot(start, quarter);
    if (near < edge) continue;                // the whole plane stays too low
    const half = Math.acos(edge / near);
    const middle = Math.atan2(quarter, start) - flown - planeLead(constellation, plane);
    count += Math.floor((middle + half) / gap) - Math.ceil((middle - half) / gap) + 1;
  }
  return count;
}

/** The longest time, in s, with no satellite in view between 0 and `seconds`, looking once a minute. */
function longestGap(constellation, crossing, observer, minElevation, seconds) {
  let longest = 0, gap = 0;
  for (let time = 0; time < seconds; time += 60) {
    gap = satellitesInView(constellation, crossing, observer, minElevation, time) ? 0 : gap + 60;
    longest = Math.max(longest, gap);
  }
  return longest;
}

/**
 * How many footprints with the radius `angle` cover each place, as a map of 360 x 180 squares of
 * one degree: row by row from the north, each row from 180° W.
 */
function coverageMap(points, angle) {
  const counts = new Uint16Array(360 * 180);
  const degree = Math.PI / 180;
  for (const { lat, lon } of points) {
    const north = Math.max(0, Math.floor(90 - (lat + angle) / degree));
    const south = Math.min(179, Math.ceil(90 - (lat - angle) / degree));
    for (let row = north; row <= south; row++) {
      const there = (89.5 - row) * degree;    // the latitude of the middle of the row
      const turn = (Math.cos(angle) - Math.sin(lat) * Math.sin(there))
        / Math.max(Math.cos(lat) * Math.cos(there), 1e-12);
      if (turn >= 1) continue;                // the footprint misses this row
      const half = turn <= -1 ? 180 : Math.acos(turn) / degree;
      const middle = lon / degree + 179.5;    // in squares
      const last = half === 180 ? Math.ceil(middle - half) + 359 : Math.floor(middle + half);
      for (let column = Math.ceil(middle - half); column <= last; column++) {
        counts[row * 360 + (column + 720) % 360]++;
      }
    }
  }
  return counts;
}

/** The share of Earth, from 0 to 1, that coverageMap() shows inside at least one footprint. */
function coveredShare(counts) {
  let covered = 0, all = 0;
  for (let row = 0; row < 180; row++) {
    const size = Math.cos((89.5 - row) * Math.PI / 180);      // squares are smaller near the poles
    for (let column = 0; column < 360; column++) {
      all += size;
      if (counts[row * 360 + column]) covered += size;
    }
  }
  return covered / all;
}
