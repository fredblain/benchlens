// Shared helpers for the guide pages (Phase 7). Classic script: works from file://.
// Each guide page loads data.js, this file, then its own script, which reads
// window.GUIDE. Nothing here changes data; everything runs in the browser (D12).
(function () {
  "use strict";
  const data = window.LANDSCAPE;
  const $ = (id) => document.getElementById(id);
  const byId = (list) => Object.fromEntries((list || []).map((x) => [x.id, x]));

  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "class") node.className = v;
      else node.setAttribute(k, v);
    }
    for (const c of children.flat()) {
      if (c !== null && c !== undefined && c !== false) node.append(c);
    }
    return node;
  }

  // Theme: the same "theme=light|dark" hash key as the main page; nav links carry it.
  const hashTheme = new URLSearchParams(location.hash.replace(/^#/, "")).get("theme");
  if (hashTheme === "light" || hashTheme === "dark") {
    document.documentElement.dataset.theme = hashTheme;
    for (const a of document.querySelectorAll("nav.site a, .menu a")) a.href += `#theme=${hashTheme}`;
    const explore = document.querySelector(".explore-btn");
    if (explore) explore.href += `&theme=${hashTheme}`;
  }

  // the menu's "Copy link", as on the main page
  const copy = $("copy-link");
  if (copy) {
    copy.addEventListener("click", () => {
      const box = $("copy-box");
      const done = () => {
        copy.textContent = "Link copied";
        setTimeout(() => (copy.textContent = "Copy link to this view"), 2000);
      };
      const fallback = () => { // the clipboard is often blocked on file://
        box.value = location.href;
        box.hidden = false;
        box.select();
      };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(location.href).then(done, fallback);
      else fallback();
    });
  }

  if (!data) {
    const main = document.querySelector("main");
    if (main) main.prepend(el("p", { class: "empty" }, "The data did not load (data.js is missing). Run `landscape build` again."));
    window.GUIDE = null;
    return;
  }

  const models = byId(data.models);
  const scaffolds = byId(data.scaffolds);
  const benchmarks = byId(data.benchmarks);
  const families = byId(data.families);
  const fmt = (x) => (x === null || x === undefined ? "–" : Number.isInteger(x) ? String(x) : x.toFixed(2).replace(/0$/, ""));
  const modelName = (id) => (models[id] ? models[id].name : id);
  const scaffoldName = (id) => (scaffolds[id] ? scaffolds[id].name : id);
  const benchName = (id) => (benchmarks[id] ? benchmarks[id].name : id);
  const WHO = { self: "self-reported", maintainer: "benchmark maintainer", independent: "independent group" };
  // A link into the live page: every score for a model on a benchmark ("Why do the numbers
  // disagree?", P7b.6), or the model in Explore.
  const liveLink = (modelId, benchId, text) => {
    const q = benchId
      ? [`v=1`, `view=disagree`, `db=${encodeURIComponent(benchId)}`, `dm=${encodeURIComponent(modelId)}`]
      : [`v=1`, `view=explore`, `all=1`, `m=${encodeURIComponent(modelId)}`];
    return el("a", { href: `index.html#${q.join("&")}` }, text || "open in the landscape");
  };

  window.GUIDE = { data, $, el, models, scaffolds, benchmarks, families, fmt, modelName, scaffoldName, benchName, WHO, liveLink };
})();
