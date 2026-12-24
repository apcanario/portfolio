// /stack/: the drawing comes apart under a finger. Without this script it is drawn apart, with no slider.
(function () {
  var fig = document.getElementById("fig-layers"), pull = fig && fig.querySelector(".pull");
  if (!pull) return;
  var range = pull.querySelector("input"), frame = fig.querySelector(".frame"), layers = fig.querySelectorAll(".layer");
  var still = matchMedia("(prefers-reduced-motion: reduce)"), now = 1, frameId = 0, from = null, moved = false;
  function put(v) {   // 0: one pile, 1: apart
    now = Math.max(0, Math.min(1, v));
    layers.forEach(function (g) {
      g.setAttribute("transform", "translate(0 " + (g.getAttribute("data-shut") * (1 - now)).toFixed(1) + ")");
      g.firstElementChild.setAttribute("opacity", Math.max(0, now * 2 - 1).toFixed(2));
    });
    range.value = Math.round(now * 100);
  }
  function go(to) {
    cancelAnimationFrame(frameId);
    if (still.matches) return put(to);
    var start = performance.now(), a = now;
    (function step(t) {
      var k = Math.max(0, Math.min(1, (t - start) / 700));
      put(a + (to - a) * (1 - Math.pow(1 - k, 3)));
      if (k < 1) frameId = requestAnimationFrame(step);
    })(start);
  }
  range.addEventListener("input", function () { cancelAnimationFrame(frameId); put(range.value / 100); });
  frame.addEventListener("pointerdown", function (e) { from = { x: e.clientX, v: now }; moved = false; });
  addEventListener("pointermove", function (e) {   // a finger that goes sideways; up and down stays the page's
    if (!from || (!moved && Math.abs(e.clientX - from.x) < 8)) return;
    moved = true; cancelAnimationFrame(frameId); put(from.v + (e.clientX - from.x) / 180);
  });
  ["pointerup", "pointercancel"].forEach(function (n) { addEventListener(n, function () { from = null; }); });
  frame.addEventListener("click", function () { if (!moved) go(now > .5 ? 0 : 1); });
  pull.hidden = false;
  if (!still.matches && window.IntersectionObserver) {   // once, when it comes into view: the pile opens
    var seen = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return;
      seen.disconnect(); put(0); go(1);
    }, { threshold: .35 });
    seen.observe(frame);
  }
})();
