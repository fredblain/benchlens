// Light / dark switch, as on fredblain.github.io, LoopLab and AlgoLab: a square icon button
// at the end of the title row; the choice is saved in the browser under "theme" (shared
// with those sites when served from the same address) and applied before the page is drawn.
// A theme named in the link (older links: "theme=light|dark") still wins on that visit.
(function () {
  "use strict";
  var root = document.documentElement;
  function saved() {
    try { var t = localStorage.getItem("theme"); return t === "dark" || t === "light" ? t : ""; } catch (e) { return ""; }
  }
  var linked = (location.hash.match(/(?:^#|&)theme=(light|dark)(?:&|$)/) || [])[1] || "";
  if (linked || saved()) root.setAttribute("data-theme", linked || saved());

  var MOON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20.7 13.6A8.5 8.5 0 0 1 10.4 3.3a8.5 8.5 0 1 0 10.3 10.3z"/></svg>';
  var SUN = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.2" fill="currentColor" stroke="none"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>';
  function isDark() {
    var t = root.getAttribute("data-theme");
    if (t) return t === "dark";
    try { return matchMedia("(prefers-color-scheme: dark)").matches; } catch (e) { return false; }
  }
  function paint() {
    var btn = document.getElementById("themeBtn");
    if (!btn) return;
    var d = isDark();
    btn.innerHTML = d ? SUN : MOON;
    btn.setAttribute("aria-label", d ? "Switch to light theme" : "Switch to dark theme");
    btn.title = d ? "Light theme" : "Dark theme";
  }
  // the main page calls this when a link sets or clears the theme
  window.siteTheme = { saved: saved, paint: paint, isDark: isDark };
  // the header's menu: closes on Escape or an outside click, and hands focus back to its button
  function menu() {
    var button = document.getElementById("menu-btn"), panel = document.getElementById("menu");
    if (!button || !panel) return;
    function show(open) { panel.hidden = !open; button.setAttribute("aria-expanded", String(open)); }
    function close() { if (!panel.hidden) { show(false); button.focus(); } }
    button.addEventListener("click", function () { if (panel.hidden) show(true); else close(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
    document.addEventListener("click", function (e) { if (!panel.contains(e.target) && !button.contains(e.target)) close(); });
  }
  // the notes pointing at the header stop lining up once the page moves
  window.addEventListener("scroll", function () { document.body.classList.toggle("scrolled", window.scrollY > 8); }, { passive: true });
  document.addEventListener("DOMContentLoaded", function () {
    // the header stays on screen: tell the CSS its height, so jumps inside the page stop below it
    var header = document.querySelector("header.top");
    if (header) {
      var setH = function () { root.style.setProperty("--header-h", header.offsetHeight + "px"); };
      setH();
      try { new ResizeObserver(setH).observe(header); } catch (e) { window.addEventListener("resize", setH); }
    }
    menu();
    var btn = document.getElementById("themeBtn");
    if (!btn) return;
    btn.addEventListener("click", function () {
      var next = isDark() ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
      paint();
      document.dispatchEvent(new CustomEvent("themechange", { detail: next })); // charts redraw with the new colours
    });
    try { matchMedia("(prefers-color-scheme: dark)").addEventListener("change", paint); } catch (e) {}
    paint();
  });
})();
