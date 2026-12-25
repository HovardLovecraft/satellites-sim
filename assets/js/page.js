// Fit each embedded simulator's iframe to the height that the simulator reports (see sim.js).
addEventListener("message", (event) => {
  const height = event.data?.simHeight;
  if (!Number.isFinite(height)) return;
  for (const frame of document.querySelectorAll(".sim iframe")) {
    if (frame.contentWindow === event.source) frame.style.height = `${height}px`;
  }
});
