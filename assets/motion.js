// Motion control shared by every simulator. Load it in the <head>.
//
//   Motion.loop(step)   the widget's drawing function; step(dt) gets the seconds since the
//                       previous frame, and 0 when only a redraw is needed
//   Motion.redraw()     draw once, even while paused: call it when a control changes
//   Motion.play()       start and stop the animation of a widget that waits for the reader
//   Motion.pause()
//   Motion.reduced      true if the reader asked the system for less motion
//
// A widget with <body data-autoplay> starts by itself and gets a Pause button, unless the reader
// prefers less motion: then it waits for Play. Nothing is animated while the widget is off screen.
//
// The element with id="explain" becomes a live region: screen readers read it out whenever its
// text changes. So change it when a control moves, never on every frame.

const Motion = (() => {
  "use strict";

  const LONGEST_STEP = 0.1; // s; after a longer gap the tab was asleep, so don't leap ahead
  const lessMotion = matchMedia("(prefers-reduced-motion: reduce)");

  let step = null;
  let ready = false;
  let playing = false;
  let onScreen = true;
  let frame = 0;
  let previous = null; // time of the last animated frame, ms
  let button = null;

  function tick(now) {
    frame = 0;
    const running = playing && onScreen;
    const dt = running && previous !== null ? Math.min((now - previous) / 1000, LONGEST_STEP) : 0;
    previous = running ? now : null;
    step(dt);
    if (running) redraw();
  }

  function redraw() {
    if (ready && step && !frame) frame = requestAnimationFrame(tick);
  }

  function setPlaying(value) {
    playing = value;
    if (button) button.textContent = playing ? "Pause" : "Play";
    redraw();
  }

  addEventListener("DOMContentLoaded", () => {
    ready = true;

    const explain = document.getElementById("explain");
    if (explain) explain.setAttribute("aria-live", "polite");

    const autoplay = "autoplay" in document.body.dataset;
    if (autoplay) {
      button = document.createElement("button");
      button.type = "button";
      button.className = "sim-pause";
      button.addEventListener("click", () => setPlaying(!playing));
      (document.querySelector(".sim-controls") || document.body).append(button);
      lessMotion.addEventListener("change", () => lessMotion.matches && setPlaying(false));
    }
    setPlaying(playing || (autoplay && !lessMotion.matches));

    // In a lesson this sees the reader's real screen, even from inside the iframe.
    new IntersectionObserver((entries) => {
      onScreen = entries.at(-1).isIntersecting;
      redraw();
    }).observe(document.body);
  });
  addEventListener("resize", redraw);

  return {
    loop(draw) { step = draw; redraw(); },
    redraw,
    play() { setPlaying(true); },
    pause() { setPlaying(false); },
    get reduced() { return lessMotion.matches; },
  };
})();
