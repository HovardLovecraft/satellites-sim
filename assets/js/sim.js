// Drawing helpers shared by every simulator.

// The colour of a thing, from --sim-<name> in theme.css: simColor("orbit").
const simColor = (() => {
  const known = new Map();
  return (name) => {
    if (!known.has(name)) {
      const value = getComputedStyle(document.documentElement).getPropertyValue(`--sim-${name}`).trim();
      if (!value) throw new Error(`theme.css has no --sim-${name}`);
      known.set(name, value);
    }
    return known.get(name);
  };
})();

// Clear a canvas and match it to its size on the page. Afterwards one unit is one CSS pixel, so
// "13px" text is 13 px on the reader's screen. Call it at the start of every draw.
function fitCanvas(canvas) {
  const { width, height } = canvas.getBoundingClientRect();
  const density = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * density);
  canvas.height = Math.round(height * density);
  const ctx = canvas.getContext("2d");
  ctx.scale(density, density);
  ctx.font = "13px system-ui, sans-serif"; // the smallest text allowed in a simulator
  return { ctx, width, height };
}

// Start a circle; call ctx.fill() or ctx.stroke() next.
function traceCircle(ctx, x, y, radius) {
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, 2 * Math.PI);
}

function drawArrow(ctx, x, y, dx, dy, color) {
  const angle = Math.atan2(dy, dx);
  const head = 7;
  ctx.strokeStyle = ctx.fillStyle = color;
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.lineTo(x + dx - head * Math.cos(angle), y + dy - head * Math.sin(angle));
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(x + dx, y + dy);
  ctx.lineTo(x + dx - 1.4 * head * Math.cos(angle - 0.5), y + dy - 1.4 * head * Math.sin(angle - 0.5));
  ctx.lineTo(x + dx - 1.4 * head * Math.cos(angle + 0.5), y + dy - 1.4 * head * Math.sin(angle + 0.5));
  ctx.fill();
}

// Text with a dark outline, so that it stays readable on top of lines. It is kept inside the canvas.
function drawLabel(ctx, text, x, y, { color = simColor("ink"), align = "left" } = {}) {
  const size = ctx.measureText(text).width;
  const left = align === "center" ? x - size / 2 : align === "right" ? x - size : x;
  const inside = Math.max(4, Math.min(ctx.canvas.clientWidth - size - 4, left));
  ctx.textAlign = "left";
  ctx.lineJoin = "round";
  ctx.lineWidth = 4;
  ctx.strokeStyle = simColor("space");
  ctx.strokeText(text, inside, y);
  ctx.fillStyle = color;
  ctx.fillText(text, inside, y);
}

// Show the value of a slider with its unit, on the page and to screen readers. The <output> of
// <input id="altitude"> has the id "altitude-value".
function showValue(slider, text) {
  document.getElementById(`${slider.id}-value`).textContent = text;
  slider.setAttribute("aria-valuetext", text);
}

// The altitude slider for all kinds of orbits, from 200 to 36,000 km, runs from 0 to 1000. It is
// logarithmic: 200 to 2,000 km takes as much room as 2,000 to 20,000 km.
function sliderToAltitude(position) {
  const km = 200 * 180 ** (position / 1000);
  const step = km < 2000 ? 10 : 100;
  return Math.round(km / step) * step;
}
const altitudeToSlider = (km) => 1000 * Math.log(km / 200) / Math.log(180);

function formatKm(km) {
  const step = km < 100000 ? 1 : 1000;
  return `${(Math.round(km / step) * step).toLocaleString("en-US")} km`;
}

function formatDuration(seconds) {
  const minutes = Math.round(seconds / 60);
  if (minutes < 120) return `${minutes} min`;
  if (minutes < 48 * 60) return `${Math.floor(minutes / 60)} h ${minutes % 60} min`;
  return `${Math.round(minutes / 1440)} days`;
}

// Inside a lesson, tell the page how tall this simulator is (page.js listens). A page opened from
// file:// may not look inside its iframes, but it can always receive a message.
if (window.parent !== window) {
  new ResizeObserver(() => {
    const height = Math.ceil(document.documentElement.getBoundingClientRect().height);
    window.parent.postMessage({ simHeight: height }, "*");
  }).observe(document.documentElement);
}
