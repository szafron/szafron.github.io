/* Filters and search for the publication and talk lists. */
(function () {
  "use strict";
  var list = document.querySelector("[data-filter-list]");
  if (!list) return;
  var items = Array.prototype.slice.call(list.querySelectorAll("[data-kind]"));
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".tab"));
  var search = document.querySelector(".search");
  var empty = document.querySelector(".empty");
  var pressed = document.querySelector('.tab[aria-pressed="true"]');
  var kind = pressed ? pressed.dataset.show : "all";

  function apply() {
    var q = search ? search.value.trim().toLowerCase() : "";
    var shown = 0;
    items.forEach(function (el) {
      var kinds = el.dataset.kind.split(" ");
      var ok = (kind === "all" || kinds.indexOf(kind) !== -1) &&
               (!q || el.textContent.toLowerCase().indexOf(q) !== -1);
      el.hidden = !ok;
      if (ok) shown++;
    });
    Array.prototype.forEach.call(list.querySelectorAll("[data-group]"), function (g) {
      g.hidden = !g.querySelector("[data-kind]:not([hidden])");
    });
    if (empty) empty.hidden = shown > 0;
  }
  tabs.forEach(function (b) {
    b.addEventListener("click", function () {
      kind = b.dataset.show;
      tabs.forEach(function (o) { o.setAttribute("aria-pressed", o === b ? "true" : "false"); });
      apply();
    });
  });
  if (search) search.addEventListener("input", apply);
  apply();
})();

/* Energy scale on the home page: a band lists the papers of that area. */
(function () {
  "use strict";
  var panels = Array.prototype.slice.call(document.querySelectorAll("[data-area]"));
  if (!panels.length) return;
  var controls = Array.prototype.slice.call(document.querySelectorAll("[data-topic]"));
  var current = null;

  function select(topic, scroll) {
    current = topic === current ? null : topic;
    panels.forEach(function (p) { p.hidden = p.dataset.area !== current; });
    controls.forEach(function (c) {
      var on = c.dataset.topic === current;
      c.setAttribute("aria-pressed", on ? "true" : "false");
      c.classList.toggle("on", on);
    });
    if (current && scroll) {
      // bring the head of the list into view, keeping the scale on screen where possible
      var top = document.querySelector('[data-area="' + current + '"]').getBoundingClientRect().top;
      var limit = window.innerHeight * 0.55;
      if (top > limit || top < 0) {
        var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        window.scrollBy({ top: top - limit, behavior: calm ? "auto" : "smooth" });
      }
    }
  }
  controls.forEach(function (c) {
    c.addEventListener("click", function (e) { e.preventDefault(); select(c.dataset.topic, true); });
    c.addEventListener("keydown", function (e) {
      if (e.key === " ") { e.preventDefault(); select(c.dataset.topic, true); }
    });
  });
})();
