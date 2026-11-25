// The page (P4.3): one shared selection state; every view renders from it (D11).
// Classic script, not an ES module: browsers block module imports from file://.
(function () {
  "use strict";
  const data = window.LANDSCAPE;
  const $ = (id) => document.getElementById(id);
  if (!data) {
    $("summary").textContent = "The data did not load (data.js is missing). Run `landscape build` again.";
    return;
  }

  const byId = (list) => Object.fromEntries(list.map((x) => [x.id, x]));
  const models = byId(data.models);
  const scaffolds = byId(data.scaffolds);
  const benchmarks = byId(data.benchmarks);
  const families = byId(data.families);
  const watch = data.watchlist;

  // ---- shared state ------------------------------------------------------
  const state = {
    preset: watch.default_preset,
    models: new Set(watch.presets[watch.default_preset].models),
    showAll: false,
    filters: {
      families: new Set(), // empty = every family
      hideSelf: false,
      openWeights: false,
      contamination: false,
      horizon: "",
      interaction: "",
      language: "",
    },
  };

  function update(change) {
    change(state);
    render();
  }

  // ---- helpers -------------------------------------------------------------
  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "class") node.className = v;
      else if (k === "style") node.setAttribute("style", v);
      else node.setAttribute(k, v);
    }
    for (const c of children.flat()) {
      if (c !== null && c !== undefined && c !== false) node.append(c);
    }
    return node;
  }
  const swatch = (familyId) => el("span", { class: "swatch", style: `--c: var(--f-${familyId})`, "aria-hidden": "true" });
  const fmtDate = (iso) =>
    new Date(iso + "T00:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  const host = (url) => new URL(url).hostname.replace(/^www\./, "");

  function benchmarkPasses(b) {
    const f = state.filters;
    if (f.families.size && !f.families.has(b.family)) return false;
    if (f.contamination && !b.contamination_resistant) return false;
    if (f.horizon && b.horizon !== f.horizon) return false;
    if (f.interaction && b.interaction !== f.interaction) return false;
    if (f.language) {
      const langs = b.languages && b.languages.length ? b.languages : ["not stated"];
      if (!langs.includes(f.language)) return false;
    }
    return true;
  }

  function visibleResults() {
    const f = state.filters;
    return data.results.filter((r) => {
      if (!r.latest) return false; // older rows from the same source are history (D4)
      if (!state.showAll && !state.models.has(r.model_id)) return false; // a model selects all its variants
      if (f.hideSelf && r.reported_by === "self") return false;
      if (f.openWeights && !models[r.model_id].open_weights) return false;
      return benchmarkPasses(benchmarks[r.benchmark_id]);
    });
  }

  // ---- views ---------------------------------------------------------------
  function renderSummary() {
    const c = data.meta.counts;
    const s = $("summary");
    s.replaceChildren(
      "How coding agents score on public benchmarks. Data as of ",
      el("b", {}, fmtDate(data.meta.as_of)),
      `: ${c.benchmarks} benchmarks, ${c.results} results, ${c.models} models.`
    );
  }

  function renderSystems() {
    const select = $("preset");
    if (!select.options.length) {
      for (const name of Object.keys(watch.presets)) select.append(el("option", { value: name }, name));
    }
    select.value = state.preset;
    $("preset-note").textContent = watch.presets[state.preset].description || "";
    $("show-all").checked = state.showAll;
    const shown = [...new Set([...watch.models, ...Object.values(watch.presets).flatMap((p) => p.models)])];
    const list = state.showAll ? data.models.map((m) => m.id) : shown;
    $("models").replaceChildren(
      ...list.map((id) => {
        const box = el("input", { type: "checkbox", value: id });
        box.checked = state.showAll || state.models.has(id);
        box.disabled = state.showAll;
        box.addEventListener("change", () =>
          update((s) => (box.checked ? s.models.add(id) : s.models.delete(id)))
        );
        return el("label", {}, box, models[id].name);
      })
    );
  }

  function fillSelect(id, label, values, current) {
    const select = $(id);
    select.replaceChildren(el("option", { value: "" }, label), ...values.map((v) => el("option", { value: v }, v)));
    select.value = current;
  }

  function renderFilters() {
    const f = state.filters;
    $("families").replaceChildren(
      ...data.families.map((fam) => {
        const box = el("input", { type: "checkbox", value: fam.id });
        box.checked = f.families.has(fam.id);
        box.addEventListener("change", () =>
          update((s) => (box.checked ? s.filters.families.add(fam.id) : s.filters.families.delete(fam.id)))
        );
        return el("label", {}, box, swatch(fam.id), fam.name);
      })
    );
    $("hide-self").checked = f.hideSelf;
    $("open-weights").checked = f.openWeights;
    $("contamination").checked = f.contamination;
    const values = (key) => [...new Set(data.benchmarks.map((b) => b[key]).filter(Boolean))].sort();
    const langs = [...new Set(data.benchmarks.flatMap((b) => (b.languages && b.languages.length ? b.languages : ["not stated"])))].sort();
    fillSelect("horizon", "any", values("horizon"), f.horizon);
    fillSelect("interaction", "any", values("interaction"), f.interaction);
    fillSelect("language", "any", langs, f.language);
  }

  function scoreCell(r) {
    const track = el("div", { class: "track" }, el("div", { class: r.reported_by === "self" ? "fill self" : "fill", style: `--v: ${r.score}` }));
    if (r.ci_low !== undefined && r.ci_high !== undefined) {
      track.append(el("div", { class: "whisker", style: `--lo: ${r.ci_low}; --hi: ${r.ci_high}`, title: `${r.ci_low} to ${r.ci_high}` }));
    }
    return el("td", { class: "score" }, el("div", { class: "bar" }, track, el("span", { class: "val" }, String(r.score))));
  }

  function whyEmpty() {
    const f = state.filters;
    const active = [];
    if (!state.showAll && !state.models.size) active.push("no model is selected");
    if (f.families.size) active.push("the family filter");
    if (f.hideSelf) active.push("hiding self-reported results");
    if (f.openWeights) active.push("open weights only");
    if (f.contamination) active.push("contamination-resistant only");
    for (const k of ["horizon", "interaction", "language"]) if (f[k]) active.push(`${k}: ${f[k]}`);
    return active.length ? `No results match. Active: ${active.join("; ")}.` : "No results for this selection.";
  }

  function renderResults() {
    const rows = visibleResults().sort(
      (a, b) => a.benchmark_id.localeCompare(b.benchmark_id) || b.score - a.score
    );
    const total = data.results.filter((r) => r.latest).length;
    $("count").textContent = `Showing ${rows.length} of ${total} results${state.showAll ? "" : ` for the ${state.preset} preset`}.`;
    if (!rows.length) {
      $("results-body").replaceChildren(el("p", { class: "empty" }, whyEmpty()));
      return;
    }
    const head = el("tr", {}, ...["Benchmark", "System", "Score (%)", "Reported by", "Date", "Source"].map((h, i) =>
      el("th", { scope: "col", class: i >= 4 ? "hide-sm" : "" }, h)));
    const body = rows.map((r) => {
      const b = benchmarks[r.benchmark_id];
      const setting = [r.split, r.metric !== b.primary_metric ? r.metric : null].filter(Boolean).join(", ");
      const harness = r.scaffold_id === "unspecified" ? "harness not stated" : scaffolds[r.scaffold_id].name;
      const detail = [r.effort, harness].filter(Boolean).join(", ");
      return el("tr", {},
        el("td", { class: "bench" }, swatch(b.family), b.name, setting ? el("span", { class: "muted" }, `, ${setting}`) : null),
        el("td", { class: "sys" }, el("span", { class: "m" }, models[r.model_id].name), " ", el("span", { class: "s" }, detail)),
        scoreCell(r),
        el("td", { class: "nowrap" }, r.reported_by === "self" ? "self-reported" : r.reported_by),
        el("td", { class: "hide-sm nowrap" }, r.date_reported),
        el("td", { class: "hide-sm" }, el("a", { href: r.source_url }, host(r.source_url)))
      );
    });
    $("results-body").replaceChildren(
      el("div", { class: "table-scroll" },
        el("table", {},
          el("caption", {}, "Latest result from each source; scores in percent."),
          el("thead", {}, head),
          el("tbody", {}, ...body)))
    );
  }

  function renderDirectory() {
    const counts = {};
    for (const r of data.results) if (r.latest) counts[r.benchmark_id] = (counts[r.benchmark_id] || 0) + 1;
    const entries = data.benchmarks.filter(benchmarkPasses).map((b) =>
      el("article", { class: "entry" },
        el("h3", {}, b.name),
        el("dl", { class: "spec" },
          el("dt", {}, "Family"), el("dd", {}, swatch(b.family), families[b.family].name),
          el("dt", {}, "A task"), el("dd", {}, b.explainer || el("span", { class: "muted" }, "Explanation to come (P7.1).")),
          el("dt", {}, "Tasks"), el("dd", {}, b.task_count ? String(b.task_count) : "not stated"),
          el("dt", {}, "Graded by"), el("dd", {}, b.grading),
          el("dt", {}, "Horizon"), el("dd", {}, `${b.horizon}, ${b.interaction}`),
          el("dt", {}, "Status"), el("dd", {}, b.status),
          el("dt", {}, "Results"), el("dd", {}, String(counts[b.id] || 0)),
          el("dt", {}, "Homepage"), el("dd", {}, el("a", { href: b.homepage }, host(b.homepage))))));
    $("directory").replaceChildren(...(entries.length ? entries : [el("p", { class: "empty" }, "No benchmark matches these filters.")]));
  }

  function renderSources() {
    const trust = { primary: "primary", aggregator: "aggregator", "self-reported": "self-reported" };
    $("source-list").replaceChildren(
      ...data.sources.map((s) =>
        el("li", {}, el("a", { href: s.url }, s.name), el("span", { class: "muted" }, ` (${s.kind}, ${trust[s.trust]})`)))
    );
  }

  function renderChangelog() {
    const items = data.changelog || [];
    $("changes").replaceChildren(
      items.length
        ? el("ul", { class: "plain" }, ...items.map((c) => el("li", {}, `${c.date}: ${c.text}`)))
        : el("p", { class: "empty" }, "No published changes yet.")
    );
  }

  function render() {
    renderSummary();
    renderSystems();
    renderFilters();
    renderResults();
    renderDirectory();
    renderSources();
    renderChangelog();
  }

  // ---- controls that live outside the re-rendered parts ------------------
  $("preset").addEventListener("change", (e) =>
    update((s) => {
      s.preset = e.target.value;
      s.models = new Set(watch.presets[s.preset].models);
    })
  );
  $("show-all").addEventListener("change", (e) => update((s) => (s.showAll = e.target.checked)));
  $("hide-self").addEventListener("change", (e) => update((s) => (s.filters.hideSelf = e.target.checked)));
  $("open-weights").addEventListener("change", (e) => update((s) => (s.filters.openWeights = e.target.checked)));
  $("contamination").addEventListener("change", (e) => update((s) => (s.filters.contamination = e.target.checked)));
  for (const key of ["horizon", "interaction", "language"]) {
    $(key).addEventListener("change", (e) => update((s) => (s.filters[key] = e.target.value)));
  }
  $("theme").addEventListener("click", () => {
    const root = document.documentElement;
    const dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
  });

  render();
})();
