// The world map and the globe, shared by the simulators. Load coast.js, sim.js and orbit.js first.
//
// Places are { lat, lon } in radians, as in orbit.js. The globe is seen from very far away, so
// nothing looks larger for being closer.

const radians = (degrees) => degrees * Math.PI / 180;
const degrees = (radians) => radians * 180 / Math.PI;

const CITIES = [                              // the first one is the default observer
  ["Kyiv", 50.45, 30.52], ["London", 51.51, -0.13], ["New York", 40.71, -74.01],
  ["Quito", -0.18, -78.47], ["Reykjavik", 64.15, -21.94], ["Singapore", 1.35, 103.82],
  ["Sydney", -33.87, 151.21],
].map(([name, lat, lon]) => Object.freeze({ name, lat: radians(lat), lon: radians(lon) }));

/** Fill a <select> with the cities and call `choose` with one whenever the reader picks it. */
function citySelect(select, choose) {
  for (const { name } of CITIES) select.add(new Option(name));
  select.addEventListener("change", () => choose(CITIES[select.selectedIndex]));
}

const formatDegrees = (angle, digits = 1) =>
  `${degrees(angle).toFixed(digits).replace("-", "−")}°`;

const COMPASS = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"];
const compassName = (azimuth) => COMPASS[Math.round(azimuth / (Math.PI / 4)) % 8];

/** A place as a point on a ball of radius 1: x towards 0° E, y towards 90° E, z towards the North Pole. */
function toVector({ lat, lon }) {
  return [Math.cos(lat) * Math.cos(lon), Math.cos(lat) * Math.sin(lon), Math.sin(lat)];
}

/** All places at the same distance from a centre; `angle` is measured at the centre of Earth. */
function circleAround(center, angle, count = 180) {
  const points = [];
  for (let i = 0; i <= count; i++) {
    const azimuth = 2 * Math.PI * i / count;
    const lat = Math.asin(Math.sin(center.lat) * Math.cos(angle)
      + Math.cos(center.lat) * Math.sin(angle) * Math.cos(azimuth));
    const turn = Math.atan2(Math.sin(azimuth) * Math.sin(angle) * Math.cos(center.lat),
      Math.cos(angle) - Math.sin(center.lat) * Math.sin(lat));
    points.push({ lat, lon: wrapAngle(center.lon + turn) });
  }
  return points;
}

const COASTLINES = COAST.map((line) => {
  const points = [];
  for (let i = 0; i < line.length; i += 2) points.push({ lat: radians(line[i + 1] / 10), lon: radians(line[i] / 10) });
  return points;
});
const COAST_VECTORS = COASTLINES.map((line) => line.map(toVector));

// Parallels and meridians every 30°, for the globe
const GRID_VECTORS = [];
for (let lat = -60; lat <= 60; lat += 30) {
  GRID_VECTORS.push(Array.from({ length: 121 }, (_, i) => toVector({ lat: radians(lat), lon: radians(3 * i) })));
}
for (let lon = 0; lon < 360; lon += 30) {
  GRID_VECTORS.push(Array.from({ length: 61 }, (_, i) => toVector({ lat: radians(3 * i - 90), lon: radians(lon) })));
}

function applyStroke(ctx, { color, width = 1.5, dash = [], alpha = 1 }) {
  ctx.strokeStyle = simColor(color);
  ctx.lineWidth = width;
  ctx.setLineDash(dash);
  ctx.globalAlpha = alpha;
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.globalAlpha = 1;
}

function drawDot(ctx, x, y, color, radius = 6) {
  traceCircle(ctx, x, y, radius);
  ctx.fillStyle = simColor(color);
  ctx.fill();
  ctx.lineWidth = 1.5;
  ctx.strokeStyle = simColor("space");
  ctx.stroke();
}

/**
 * Draw a flat map of the world, twice as wide as it is high, and return what is needed to draw
 * on it: at(place) gives [x, y]; trace(places, style) draws a line, which may leave the map on one
 * side and come back on the other; fill(places, color) shades the area inside a closed line.
 * `shade`, if given, is a picture of the whole world that goes under the coastlines.
 */
function drawMap(ctx, left, top, width, shade) {
  const height = width / 2;
  const at = ({ lat, lon }) => [left + (lon / (2 * Math.PI) + 0.5) * width, top + (0.5 - lat / Math.PI) * height];

  function onMap(draw) {
    ctx.save();
    ctx.beginPath();
    ctx.rect(left, top, width, height);
    ctx.clip();
    draw();
    ctx.restore();
  }

  function trace(places, style) {
    onMap(() => {
      ctx.beginPath();
      places.forEach((place, i) => {
        const before = places[i - 1];
        const jump = before ? Math.round((place.lon - before.lon) / (2 * Math.PI)) * 2 * Math.PI : 0;
        if (jump) {                           // off one edge, and on again from the other
          ctx.lineTo(...at({ lat: place.lat, lon: place.lon - jump }));
          ctx.moveTo(...at({ lat: before.lat, lon: before.lon + jump }));
        }
        ctx.lineTo(...at(place));
      });
      applyStroke(ctx, style);
    });
  }

  function fill(places, color) {
    let lon = places[0].lon;
    const line = places.map((place) => ({ lat: place.lat, lon: lon += wrapAngle(place.lon - lon) }));
    if (Math.abs(line.at(-1).lon - line[0].lon) > Math.PI) {      // it goes around a pole
      const pole = Math.sign(line.reduce((sum, p) => sum + p.lat, 0)) * Math.PI / 2;
      line.push({ lat: pole, lon: line.at(-1).lon }, { lat: pole, lon: line[0].lon });
    }
    onMap(() => {
      ctx.fillStyle = simColor(color);
      ctx.globalAlpha = 0.22;
      for (const turn of [-2 * Math.PI, 0, 2 * Math.PI]) {
        ctx.beginPath();
        for (const place of line) ctx.lineTo(...at({ lat: place.lat, lon: place.lon + turn }));
        ctx.fill();
      }
    });
  }

  ctx.fillStyle = simColor("earth");
  ctx.fillRect(left, top, width, height);
  if (shade) ctx.drawImage(shade, left, top, width, height);
  ctx.beginPath();
  for (let lon = -120; lon <= 120; lon += 60) {
    const [x] = at({ lat: 0, lon: radians(lon) });
    ctx.moveTo(x, top);
    ctx.lineTo(x, top + height);
  }
  for (let lat = -60; lat <= 60; lat += 30) {
    const [, y] = at({ lat: radians(lat), lon: 0 });
    ctx.moveTo(left, y);
    ctx.lineTo(left + width, y);
  }
  applyStroke(ctx, { color: "grid", width: 1 });
  for (const line of COASTLINES) trace(line, { color: "coast", width: 1 });

  const small = width < 480;
  for (let lon = -120; lon <= 120; lon += small ? 120 : 60) {
    const text = `${Math.abs(lon)}°${lon < 0 ? " W" : lon > 0 ? " E" : ""}`;
    drawLabel(ctx, text, at({ lat: 0, lon: radians(lon) })[0], top + height - 5, { align: "center", color: simColor("muted") });
  }
  for (let lat = -60; lat <= 60; lat += small ? 60 : 30) {
    const text = `${Math.abs(lat)}°${lat < 0 ? " S" : lat > 0 ? " N" : ""}`;
    drawLabel(ctx, text, left + 4, at({ lat: radians(lat), lon: 0 })[1] + 5, { color: simColor("muted") });
  }
  return { at, trace, fill };
}

/**
 * Draw a globe and return what is needed to draw on and around it.
 *
 * `camera` is { around, above } in radians: where the camera stands, around the axis and above the
 * equator. `turned` says how far Earth itself has turned.
 * Points are vectors from toVector(). Those fixed to the ground go through ground(vector) first.
 * trace(vectors, style, behind) draws a line; the part behind Earth gets the style `behind`, or is
 * left out.
 */
function drawGlobe(ctx, cx, cy, radius, camera, turned) {
  const { sin, cos } = Math;
  const [sa, ca, se, ce] = [sin(camera.around), cos(camera.around), sin(camera.above), cos(camera.above)];
  const [st, ct] = [sin(turned), cos(turned)];
  const ground = ([x, y, z]) => [ct * x - st * y, st * x + ct * y, z];

  function at([x, y, z]) {
    const right = -sa * x + ca * y;
    const up = -se * ca * x - se * sa * y + ce * z;
    const near = ce * ca * x + ce * sa * y + se * z;
    return { x: cx + right * radius, y: cy - up * radius, near, hidden: near < 0 && Math.hypot(right, up) < 1 };
  }

  function trace(vectors, style, behind) {
    const points = vectors.map(at);
    for (const [wanted, look] of [[true, behind], [false, style]]) {
      if (!look) continue;
      ctx.beginPath();
      points.forEach((p, i) => {
        if (p.hidden !== wanted) return;
        if (i && points[i - 1].hidden === wanted) ctx.lineTo(p.x, p.y); else ctx.moveTo(p.x, p.y);
      });
      applyStroke(ctx, look);
    }
  }

  // Shade the area inside a closed line on the ground; what is behind the edge ends at the edge.
  function fill(vectors, color) {
    const points = vectors.map(at);
    if (points.every((p) => p.near < 0)) return;
    ctx.beginPath();
    for (const { x, y, near } of points) {
      const stretch = near < 0 ? radius / Math.hypot(x - cx, y - cy) : 1;
      ctx.lineTo(cx + (x - cx) * stretch, cy + (y - cy) * stretch);
    }
    ctx.fillStyle = simColor(color);
    ctx.globalAlpha = 0.22;
    ctx.fill();
    ctx.globalAlpha = 1;
  }

  traceCircle(ctx, cx, cy, radius);
  ctx.fillStyle = simColor("earth");
  ctx.fill();
  for (const line of GRID_VECTORS) trace(line.map(ground), { color: "grid", width: 1 });
  for (const line of COAST_VECTORS) trace(line.map(ground), { color: "coast", width: 1 });
  return { at, ground, trace, fill };
}
