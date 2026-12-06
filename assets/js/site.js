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
