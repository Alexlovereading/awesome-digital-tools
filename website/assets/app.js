/* Progressive enhancement only. Every page works without this file. */
(function () {
  "use strict";

  // Theme toggle (stored preference wins over prefers-color-scheme)
  var root = document.documentElement;
  try {
    var saved = localStorage.getItem("adt-theme");
    if (saved === "light" || saved === "dark") root.setAttribute("data-theme", saved);
  } catch (e) { /* storage blocked */ }
  var btn = document.getElementById("theme-toggle");
  if (btn) {
    btn.hidden = false;
    btn.addEventListener("click", function () {
      var current = root.getAttribute("data-theme");
      var isDark = current ? current === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
      var next = isDark ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("adt-theme", next); } catch (e) { /* ignore */ }
      btn.textContent = next === "dark" ? "Light mode" : "Dark mode";
    });
  }

  // Catalogue filter: data-filter-form on a <form> with data-tools list items
  var form = document.querySelector("[data-filter-form]");
  var list = document.getElementById("tool-list");
  if (!form || !list) return;
  var items = Array.prototype.slice.call(list.querySelectorAll("[data-tool]"));
  var count = document.getElementById("result-count");
  var empty = document.getElementById("no-results");
  var fields = {
    q: form.querySelector('[name="q"]'),
    category: form.querySelector('[name="category"]'),
    pricing: form.querySelector('[name="pricing"]'),
    flag: form.querySelector('[name="flag"]')
  };

  function apply() {
    var q = (fields.q && fields.q.value || "").trim().toLowerCase();
    var terms = q.split(/\s+/).filter(Boolean);
    var cat = fields.category && fields.category.value;
    var pricing = fields.pricing && fields.pricing.value;
    var flag = fields.flag && fields.flag.value;
    var shown = 0;
    items.forEach(function (el) {
      var hay = el.getAttribute("data-search") || "";
      var ok = terms.every(function (t) { return hay.indexOf(t) !== -1; });
      if (ok && cat) ok = (el.getAttribute("data-cats") || "").split(" ").indexOf(cat) !== -1;
      if (ok && pricing) ok = el.getAttribute("data-pricing") === pricing;
      if (ok && flag) ok = el.getAttribute("data-" + flag) === "true";
      el.classList.toggle("hidden", !ok);
      if (ok) shown++;
    });
    if (count) count.textContent = shown + (shown === 1 ? " tool" : " tools");
    if (empty) empty.classList.toggle("hidden", shown !== 0);
  }

  Object.keys(fields).forEach(function (k) {
    if (fields[k]) fields[k].addEventListener("input", apply);
  });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); apply(); });

  // Deep link: /tools/?q=mcp&category=mcp-servers
  try {
    var params = new URLSearchParams(window.location.search);
    var has = false;
    Object.keys(fields).forEach(function (k) {
      if (fields[k] && params.get(k)) { fields[k].value = params.get(k); has = true; }
    });
    if (has) {
      apply();
      var state = { q: fields.q && fields.q.value, category: fields.category && fields.category.value };
      history.replaceState(null, "", window.location.pathname + "?" + new URLSearchParams(
        Object.keys(state).filter(function (k) { return state[k]; }).map(function (k) { return [k, state[k]]; })
      ).toString());
    }
  } catch (e) { /* older browser: ignore */ }
})();
