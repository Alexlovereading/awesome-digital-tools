/* Awesome Digital Tools — progressive enhancement only.
   Every page works without this file: navigation, theme, forms and the tool list are HTML. */
(function () {
  "use strict";

  /* ------------------------------------------------------------ footer year */
  var yearEl = document.querySelector("[data-year]");
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  /* ---------------------------------------------------------------- theme */
  var root = document.documentElement;
  var btns = Array.prototype.slice.call(document.querySelectorAll(".js-theme-toggle"));
  function isDark() {
    var t = root.getAttribute("data-theme");
    if (t) return t === "dark";
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
  }
  function paintToggle() {
    var dark = isDark();
    btns.forEach(function (b) {
      var txt = b.querySelector(".theme-toggle-text");
      if (txt) txt.textContent = dark ? "Light" : "Dark";
      else b.textContent = dark ? "Light" : "Dark";
      b.setAttribute("aria-pressed", String(dark));
      b.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
    });
  }
  function prefersReduced() {
    return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }
  /* Directional theme wipe from the button:
     - to light  => WIPE IN : old dark plate stays, a hole grows from the button and reveals
                    the light page outward (centre -> edges).
     - to dark   => WIPE OUT: old light plate shrinks as a circle around the button and
                    disappears (edges -> centre), revealing the dark page.
     Both run 600 ms and are skipped under prefers-reduced-motion. */
  function applyThemeWithWipe(next, source) {
    if (prefersReduced() || !document.body || !window.requestAnimationFrame) {
      root.setAttribute("data-theme", next);
      return;
    }
    var r = source && source.getBoundingClientRect ? source.getBoundingClientRect() : null;
    var cx = r && r.width ? r.left + r.width / 2 : window.innerWidth - 32;
    var cy = r && r.height ? r.top + r.height / 2 : 32;
    var far = Math.hypot(Math.max(cx, window.innerWidth - cx), Math.max(cy, window.innerHeight - cy));
    var oldBg = getComputedStyle(document.body).backgroundColor;
    var overlay = document.createElement("div");
    overlay.className = "theme-wipe";
    overlay.setAttribute("aria-hidden", "true");
    overlay.style.background = oldBg;
    var done = function () { if (overlay.parentNode) overlay.parentNode.removeChild(overlay); };
    var wipeIn = next === "light";
    if (wipeIn) {
      overlay.classList.add("wipe-in");
      overlay.style.setProperty("--wipe-x", cx + "px");
      overlay.style.setProperty("--wipe-y", cy + "px");
      overlay.style.setProperty("--wipe-r", "0px");
    } else {
      overlay.style.clipPath = "circle(" + far + "px at " + cx + "px " + cy + "px)";
    }
    document.body.appendChild(overlay);
    root.setAttribute("data-theme", next);
    try {
      var frames = wipeIn
        ? [{ "--wipe-r": "0px" }, { "--wipe-r": far + "px" }]
        : [{ clipPath: "circle(" + far + "px at " + cx + "px " + cy + "px)" },
           { clipPath: "circle(0px at " + cx + "px " + cy + "px)" }];
      var anim = overlay.animate(frames, { duration: 600, easing: "cubic-bezier(0.4, 0, 0.2, 1)" });
      anim.onfinish = done;
      anim.oncancel = done;
    } catch (e) {
      done();
    }
    setTimeout(done, 1000);
  }
  try {
    var saved = localStorage.getItem("adt-theme");
    if (saved === "light" || saved === "dark") root.setAttribute("data-theme", saved);
  } catch (e) { /* storage blocked */ }
  if (btns.length) {
    btns.forEach(function (b) {
      b.hidden = false;
      b.addEventListener("click", function () {
        var next = isDark() ? "light" : "dark";
        try { localStorage.setItem("adt-theme", next); } catch (e) { /* ignore */ }
        applyThemeWithWipe(next, b);
        paintToggle();
      });
    });
    paintToggle();
    if (window.matchMedia) {
      var mq = window.matchMedia("(prefers-color-scheme: dark)");
      if (mq.addEventListener) mq.addEventListener("change", paintToggle);
    }
  }

  /* ------------------------------------------------------------ mobile nav */
  /* The mobile menu is a <details> element, so it opens and closes without JavaScript.
     These handlers only add Escape-to-close and click-outside-to-close. */
  var menu = document.getElementById("mobile-menu");
  if (menu) {
    var summary = menu.querySelector("summary");
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && menu.open) {
        menu.open = false;
        if (summary) summary.focus();
      }
    });
    document.addEventListener("click", function (ev) {
      if (menu.open && !menu.contains(ev.target)) menu.open = false;
    });
  }

  /* --------------------------------------------------------------- filters */
  var form = document.querySelector("[data-filter-form]");
  var list = document.getElementById("tool-list");
  if (!form || !list) return;

  var countEl = document.getElementById("result-count");
  var noteEl = document.getElementById("filter-note");
  var emptyEl = document.getElementById("no-results");
  var loadingEl = document.getElementById("loading");
  var f = {
    q: form.querySelector('[name="q"]'),
    category: form.querySelector('[name="category"]'),
    pricing: form.querySelector('[name="pricing"]'),
    flag: form.querySelector('[name="flag"]')
  };
  var serverRows = Array.prototype.slice.call(list.children);
  var PAGE = 24;
  var catalog = null;
  var loading = false;
  var shown = PAGE;
  var queue = null;

  function active() {
    return Boolean((f.q && f.q.value.trim()) || (f.category && f.category.value) ||
                   (f.pricing && f.pricing.value) || (f.flag && f.flag.value));
  }

  function matches(t) {
    var q = (f.q && f.q.value || "").trim().toLowerCase();
    var terms = q.split(/\s+/).filter(Boolean);
    if (terms.length) {
      var hay = [t.name, t.description, (t.tags || []).join(" "), (t.capabilities || []).join(" "),
                 (t.use_cases || []).join(" "), (t.alternatives_to || []).join(" "),
                 (t.supported_platforms || []).join(" ")].join(" ").toLowerCase();
      for (var i = 0; i < terms.length; i++) if (hay.indexOf(terms[i]) === -1) return false;
    }
    if (f.category && f.category.value && (t.categories || []).indexOf(f.category.value) === -1) return false;
    if (f.pricing && f.pricing.value && t.pricing.model !== f.pricing.value) return false;
    if (f.flag && f.flag.value) {
      var flag = f.flag.value;
      var ok = flag === "free"
        ? (t.pricing.model === "free")
        : (flag === "self_hosted" ? t.self_hosted === true
          : (flag === "no_signup" ? t.no_signup === true
            : (t.integrations || {})[flag] === true));
      if (!ok) return false;
    }
    return true;
  }

  function buildRow(t) {
    var li = document.createElement("li");
    li.className = "row";
    var a = document.createElement("a");
    a.className = "row-link";
    a.href = "../tools/" + encodeURIComponent(t.id) + ".html";
    var name = document.createElement("span");
    name.className = "row-name";
    name.textContent = t.name;
    var desc = document.createElement("span");
    desc.className = "row-desc";
    desc.textContent = t.description;
    var meta = document.createElement("span");
    meta.className = "row-meta";
    var bits = [t.pricing.model === "open_source" ? "open source licence" : t.pricing.model.replace(/_/g, " "),
                t.self_hosted ? "self-hosted" : "", t.no_signup ? "no signup" : "",
                (t.integrations || {}).cli ? "CLI" : "", (t.integrations || {}).api ? "API" : "",
                (t.integrations || {}).mcp ? "MCP" : "", t.status === "unmaintained" ? "archived" : ""];
    var span = document.createElement("span");
    span.textContent = bits.filter(Boolean).join(" · ");
    var pill = document.createElement("span");
    pill.className = "pill " + (t.verification.status === "verified" ? "pill-verified" : "pill-submitted");
    pill.textContent = t.verification.status === "verified" ? "Verified" : "Maintainer-submitted";
    var tags = document.createElement("span");
    tags.className = "row-tags";
    var status = document.createElement("span");
    status.className = "row-status";
    status.appendChild(span);
    status.appendChild(pill);
    meta.appendChild(tags);
    meta.appendChild(status);
    a.appendChild(name); a.appendChild(desc); a.appendChild(meta);
    li.appendChild(a);
    return li;
  }

  function clearList() { while (list.firstChild) list.removeChild(list.firstChild); }

  function updateUrl() {
    var params = new URLSearchParams();
    ["q", "category", "pricing", "flag"].forEach(function (k) { if (f[k] && f[k].value) params.set(k, f[k].value); });
    var qs = params.toString();
    try { history.replaceState(null, "", window.location.pathname + (qs ? "?" + qs : "")); } catch (e) { /* ignore */ }
  }

  function render() {
    if (!catalog) return;
    var out = [];
    for (var i = 0; i < catalog.tools.length; i++) if (matches(catalog.tools[i])) out.push(catalog.tools[i]);
    clearList();
    out.slice(0, shown).forEach(function (t) { list.appendChild(buildRow(t)); });
    if (countEl) countEl.textContent = out.length + (out.length === 1 ? " tool" : " tools");
    if (noteEl) noteEl.textContent = active() ? " · matching your filters" : "";
    if (emptyEl) emptyEl.classList.toggle("hidden", out.length !== 0);
    if (out.length > shown) {
      var more = document.createElement("p");
      var b = document.createElement("button");
      b.type = "button"; b.className = "btn btn-ghost";
      b.textContent = "Show " + Math.min(PAGE, out.length - shown) + " more";
      b.addEventListener("click", function () { shown += PAGE; render(); });
      more.appendChild(b); list.appendChild(more);
    }
    var pag = document.querySelector(".pagination");
    if (pag && pag.parentNode) pag.parentNode.classList.toggle("hidden", active());
  }

  function apply() {
    shown = PAGE;
    updateUrl();
    var pag = document.querySelector(".pagination");
    if (!active()) {
      clearList();
      serverRows.forEach(function (r) { list.appendChild(r); });
      if (countEl) countEl.textContent = serverRows.length + " tools";
      if (noteEl) noteEl.textContent = "";
      if (emptyEl) emptyEl.classList.add("hidden");
      if (pag && pag.parentNode) pag.parentNode.classList.remove("hidden");
      return;
    }
    if (catalog) { render(); return; }
    if (loading) return;
    loading = true;
    if (loadingEl) loadingEl.classList.remove("hidden");
    fetch(form.getAttribute("data-catalog") || "../catalog.json")
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(function (data) {
        catalog = data;
        if (loadingEl) loadingEl.classList.add("hidden");
        loading = false;
        render();
      })
      .catch(function (err) {
        loading = false;
        if (loadingEl) loadingEl.classList.add("hidden");
        if (emptyEl) {
          emptyEl.textContent = "Search could not load the catalogue (" + err.message + "). Clear the filters to see the full list.";
          emptyEl.classList.remove("hidden");
        }
      });
  }

  function debounce(fn, ms) {
    return function () { clearTimeout(queue); queue = setTimeout(fn, ms); };
  }
  var run = debounce(apply, 120);
  Object.keys(f).forEach(function (k) { if (f[k]) f[k].addEventListener("input", run); });
  form.addEventListener("submit", function (ev) { ev.preventDefault(); apply(); });

  /* deep link ?q=…&category=… */
  try {
    var p = new URLSearchParams(window.location.search);
    var deep = false;
    ["q", "category", "pricing", "flag"].forEach(function (k) { if (p.get(k) && f[k]) { f[k].value = p.get(k); deep = true; } });
    if (deep) apply();
  } catch (e) { /* ignore */ }
})();
