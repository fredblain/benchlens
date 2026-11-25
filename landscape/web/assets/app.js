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
  const defaultState = () => ({
    preset: watch.default_preset,
    models: new Set(watch.presets[watch.default_preset].models),
    showAll: false,
    sort: { key: "benchmark", dir: 1 }, // P4.4
    text: "",
    canonicalOnly: false,
    theme: "", // "" = follow the system setting
    at: "", // benchmark card to scroll to (P4.6)
    filters: {
      families: new Set(), // empty = every family
      hideSelf: false,
      openWeights: false,
      contamination: false,
      horizon: "",
      interaction: "",
      language: "",
    },
  });
  let state = defaultState();

  function update(change) {
    change(state);
    render();
    writeHash();
  }

  // ---- the URL hash carries the whole view (P4.6, D12) -------------------
  // Only values that differ from the default are written, so the default page
  // has an empty hash. Nothing leaves the browser. P4.7 adds its keys here.
  const HASH_VERSION = "1";
  const sameSet = (a, b) => a.size === b.size && [...a].every((x) => b.has(x));
  const list = (set) => [...set].sort().join(",");
  const split = (v) => (v ? v.split(",").filter(Boolean) : []);

  function toHash(s) {
    const d = defaultState();
    const f = s.filters;
    const out = [];
    const put = (k, v) => out.push(`${k}=${encodeURIComponent(v).replace(/%2C/g, ",")}`);
    if (s.preset !== d.preset) put("p", s.preset);
    if (!sameSet(s.models, new Set(watch.presets[s.preset].models))) put("m", list(s.models));
    if (s.showAll) put("all", "1");
    if (f.families.size) put("fam", list(f.families));
    if (f.hideSelf) put("self", "0");
    if (f.openWeights) put("ow", "1");
    if (f.contamination) put("cr", "1");
    if (f.horizon) put("hz", f.horizon);
    if (f.interaction) put("ia", f.interaction);
    if (f.language) put("lang", f.language);
    if (s.text) put("q", s.text);
    if (s.canonicalOnly) put("one", "1");
    if (s.sort.key !== d.sort.key || s.sort.dir !== d.sort.dir) put("sort", (s.sort.dir < 0 ? "-" : "") + s.sort.key);
    if (s.theme) put("theme", s.theme);
    if (s.at) put("at", s.at);
    return out.length ? [`v=${HASH_VERSION}`, ...out].join("&") : "";
  }

  // Returns [state, notes]; anything the page does not know is dropped and named.
  function fromHash(hash) {
    const s = defaultState();
    const f = s.filters;
    const q = new URLSearchParams(hash.replace(/^#/, ""));
    const dropped = { model: [], family: [], value: [] };
    const known = (key) => new Set(data.benchmarks.map((b) => b[key]).filter(Boolean));
    const langs = new Set(data.benchmarks.flatMap((b) => (b.languages && b.languages.length ? b.languages : ["not stated"])));
    if (q.has("p")) {
      if (watch.presets[q.get("p")]) s.preset = q.get("p");
      else dropped.value.push(`preset "${q.get("p")}"`);
      s.models = new Set(watch.presets[s.preset].models);
    }
    if (q.has("m")) {
      s.models = new Set();
      for (const id of split(q.get("m"))) (models[id] ? s.models.add(id) : dropped.model.push(id));
    }
    s.showAll = q.get("all") === "1";
    for (const id of split(q.get("fam"))) (families[id] ? f.families.add(id) : dropped.family.push(id));
    f.hideSelf = q.get("self") === "0";
    f.openWeights = q.get("ow") === "1";
    f.contamination = q.get("cr") === "1";
    for (const [k, field, allowed] of [["hz", "horizon", known("horizon")], ["ia", "interaction", known("interaction")], ["lang", "language", langs]]) {
      if (!q.has(k)) continue;
      if (allowed.has(q.get(k))) f[field] = q.get(k);
      else dropped.value.push(`${field} "${q.get(k)}"`);
    }
    s.text = q.get("q") || "";
    s.canonicalOnly = q.get("one") === "1";
    if (q.has("sort")) {
      const raw = q.get("sort");
      const key = raw.replace(/^-/, "");
      if (SORTS[key]) s.sort = { key, dir: raw.startsWith("-") ? -1 : 1 };
      else dropped.value.push(`sort "${raw}"`);
    }
    if (["light", "dark"].includes(q.get("theme"))) s.theme = q.get("theme");
    if (q.has("at")) {
      if (benchmarks[q.get("at")]) s.at = q.get("at");
      else dropped.value.push(`benchmark "${q.get("at")}"`);
    }
    const notes = [];
    const n = dropped.model.length;
    if (n) notes.push(`This link named ${n} model${n === 1 ? "" : "s"} that ${n === 1 ? "is" : "are"} no longer tracked (${dropped.model.join(", ")}).`);
    if (dropped.family.length) notes.push(`Unknown families were ignored (${dropped.family.join(", ")}).`);
    if (dropped.value.length) notes.push(`Unknown settings were ignored: ${dropped.value.join(", ")}.`);
    return [s, notes];
  }

  function writeHash() {
    const h = toHash(state);
    if (h === location.hash.replace(/^#/, "")) return;
    history.replaceState(null, "", h ? `#${h}` : location.pathname + location.search);
  }

  function applyHash() {
    const [s, notes] = fromHash(location.hash);
    state = s;
    if (state.theme) document.documentElement.dataset.theme = state.theme;
    else delete document.documentElement.dataset.theme;
    const note = $("hash-note");
    note.textContent = notes.join(" ");
    note.hidden = !notes.length;
    render();
    writeHash(); // the cleaned link: dropped ids gone, keys in a fixed order
    if (state.at) jumpTo(state.at);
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

  // A row whose metric measures a quality (D3f) is shown in its main row's column, not as a score row.
  const RELIABILITY = ["worst@k", "pass^k"];
  function qualityOf(r) {
    const b = benchmarks[r.benchmark_id];
    if (b.quality_metrics && b.quality_metrics[r.metric]) return b.quality_metrics[r.metric];
    if (RELIABILITY.includes(r.metric) && r.metric !== b.primary_metric) return "reliability";
    return null;
  }
  const sameSetting = (a, b) =>
    ["benchmark_id", "benchmark_version", "split", "model_id", "effort", "scaffold_id", "source_url"].every(
      (k) => (a[k] || null) === (b[k] || null)
    );
  const qualityRows = data.results.filter((r) => r.latest && qualityOf(r));
  function qualities(r) {
    const out = {};
    for (const q of qualityRows) {
      if (!sameSetting(q, r)) continue;
      const label = q.k ? q.metric.replace("k", String(q.k)) : q.metric;
      out[qualityOf(q)] = `${label} ${q.score}`;
    }
    if (r.cost_per_task !== undefined) out.cost = `$${r.cost_per_task}`;
    if (r.time_per_task !== undefined) out.time = `${Math.round(r.time_per_task / 60)} min`;
    return out;
  }
  const QUALITY_COLUMNS = [
    ["reliability", "Reliability"],
    ["code_quality", "Code quality"],
    ["integrity", "Integrity"],
    ["cost", "Cost per task"],
    ["time", "Time per task"],
  ];

  const systemText = (r) =>
    [models[r.model_id].name, r.effort, scaffoldName(r)].filter(Boolean).join(" ");
  function scaffoldName(r) {
    return r.scaffold_id === "unspecified" ? "harness not stated" : scaffolds[r.scaffold_id].name;
  }

  function visibleResults() {
    const f = state.filters;
    const needle = state.text.trim().toLowerCase();
    return data.results.filter((r) => {
      if (!r.latest || qualityOf(r)) return false; // older rows are history (D4); quality rows join their main row
      if (!state.showAll && !state.models.has(r.model_id)) return false; // a model selects all its variants
      if (f.hideSelf && r.reported_by === "self") return false;
      if (f.openWeights && !models[r.model_id].open_weights) return false;
      if (state.canonicalOnly && !(f.hideSelf ? r.canonical_no_self : r.canonical)) return false;
      if (needle) {
        const hay = [systemText(r), benchmarks[r.benchmark_id].name, r.source_url].join(" ").toLowerCase();
        if (!hay.includes(needle)) return false;
      }
      return benchmarkPasses(benchmarks[r.benchmark_id]);
    });
  }

  const SORTS = {
    system: (a, b) => systemText(a).localeCompare(systemText(b)) || benchmarks[a.benchmark_id].name.localeCompare(benchmarks[b.benchmark_id].name),
    benchmark: (a, b) => benchmarks[a.benchmark_id].name.localeCompare(benchmarks[b.benchmark_id].name) || b.score - a.score,
    score: (a, b) => b.score - a.score,
    reported_by: (a, b) => a.reported_by.localeCompare(b.reported_by),
    date: (a, b) => b.date_reported.localeCompare(a.date_reported),
    source: (a, b) => host(a.source_url).localeCompare(host(b.source_url)),
  };
  const SORT_LABELS = { system: "system", benchmark: "benchmark", score: "score", reported_by: "reporter", date: "date", source: "source" };
  function sorted(rows) {
    const cmp = SORTS[state.sort.key];
    return rows
      .map((r, i) => [r, i])
      .sort((x, y) => state.sort.dir * cmp(x[0], y[0]) || x[1] - y[1]) // stable
      .map((x) => x[0]);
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
    let range = "";
    if (r.ci_low !== undefined && r.ci_high !== undefined) {
      range = `${r.ci_low}–${r.ci_high}`;
      track.append(el("div", { class: "whisker", style: `--lo: ${r.ci_low}; --hi: ${r.ci_high}`, "aria-hidden": "true" }));
    }
    const value = el("span", { class: "val" }, String(r.score));
    if (range) value.append(el("span", { class: "sr-only" }, ` (confidence interval ${range})`));
    return el("td", { class: "score", title: range ? `confidence interval ${range}` : "" }, el("div", { class: "bar" }, track, value));
  }

  function conflictNote(r) {
    if (r.conflict_gap === null || r.conflict_gap === undefined) return null;
    if (r.canonical) return el("span", { class: "note" }, `other sources differ by up to ${r.conflict_gap}`);
    const best = data.results.find((o) => o.canonical && o.latest && sameSetting({ ...o, source_url: null }, { ...r, source_url: null }));
    const where = best ? ` (${best.score}, ${best.reported_by}, ${host(best.source_url)})` : "";
    return el("span", { class: "note" }, `differs from the canonical score${where} by ${r.conflict_gap}`);
  }

  function whyEmpty() {
    const f = state.filters;
    const active = [];
    if (!state.showAll && !state.models.size) active.push("no model is selected");
    if (state.text.trim()) active.push(`text "${state.text.trim()}"`);
    if (state.canonicalOnly) active.push("one score per system and benchmark");
    if (f.families.size) active.push("the family filter");
    if (f.hideSelf) active.push("hiding self-reported results");
    if (f.openWeights) active.push("open weights only");
    if (f.contamination) active.push("contamination-resistant only");
    for (const k of ["horizon", "interaction", "language"]) if (f[k]) active.push(`${k}: ${f[k]}`);
    return active.length ? `No results match. Active: ${active.join("; ")}.` : "No results for this selection.";
  }

  function renderResults() {
    const rows = sorted(visibleResults());
    const total = data.results.filter((r) => r.latest && !qualityOf(r)).length;
    const scope = state.showAll ? "" : ` for the ${state.preset} preset`;
    const hidden = state.filters.hideSelf ? ", self-reported hidden" : "";
    $("count").textContent = `Showing ${rows.length} of ${total} results${scope}${hidden}, sorted by ${SORT_LABELS[state.sort.key]}.`;
    $("sort-by").value = state.sort.key;
    if (!rows.length) {
      $("results-body").replaceChildren(el("p", { class: "empty" }, whyEmpty()));
      return;
    }
    const extra = rows.map(qualities);
    const qcols = QUALITY_COLUMNS.filter(([key]) => extra.some((q) => q[key]));
    const columns = [
      ["system", "System"], ["benchmark", "Benchmark"], ["score", "Score (%)"],
      ["reported_by", "Reported by"], ["date", "Date"], ["source", "Source"],
    ];
    const head = el("tr", {},
      ...columns.map(([key, label]) => {
        const active = state.sort.key === key;
        const descending = (state.sort.dir > 0) === (key === "score" || key === "date");
        const button = el("button", { type: "button", class: "sort" }, label, el("span", { class: "arrow", "aria-hidden": "true" }, active ? (descending ? " ▼" : " ▲") : ""));
        button.addEventListener("click", () =>
          update((s) => (s.sort = { key, dir: s.sort.key === key ? -s.sort.dir : 1 }))
        );
        const attrs = { scope: "col", class: key === "date" || key === "source" ? "hide-sm" : "" };
        if (active) attrs["aria-sort"] = descending ? "descending" : "ascending";
        return el("th", attrs, button);
      }),
      ...qcols.map(([, label]) => el("th", { scope: "col" }, label))
    );
    const body = rows.map((r, i) => {
      const b = benchmarks[r.benchmark_id];
      const setting = [r.split, r.metric !== b.primary_metric ? r.metric : null].filter(Boolean).join(", ");
      const detail = [r.effort, scaffoldName(r)].filter(Boolean).join(", ");
      return el("tr", {},
        el("td", { class: "sys" }, el("span", { class: "m" }, models[r.model_id].name), " ", el("span", { class: "s" }, detail), conflictNote(r)),
        el("td", { class: "bench" }, swatch(b.family), b.name, setting ? el("span", { class: "muted" }, `, ${setting}`) : null),
        scoreCell(r),
        el("td", { class: "nowrap" }, r.reported_by === "self" ? "self-reported" : r.reported_by),
        el("td", { class: "hide-sm nowrap" }, r.date_reported),
        el("td", { class: "hide-sm" }, el("a", { href: r.source_url }, host(r.source_url))),
        ...qcols.map(([key]) => el("td", { class: "nowrap" }, extra[i][key] || "—"))
      );
    });
    $("results-body").replaceChildren(
      el("div", { class: "table-scroll" },
        el("table", {},
          el("caption", {}, "Latest result from each source; scores in percent. Click a column heading to sort."),
          el("thead", {}, head),
          el("tbody", {}, ...body)))
    );
  }

  // ---- benchmark directory (P4.5) ----------------------------------------
  const GRADING = {
    tests: "hidden tests run against the result",
    rubric: "a written rubric",
    "llm-judge": "an LLM judge",
    "competition-metric": "the competition's own metric (e.g. a Kaggle medal)",
  };
  const STATUS = {
    active: "in use; counts toward radar scores",
    saturating: "top scores are near the ceiling; not used in radar scores",
    archived: "no longer maintained; not used in radar scores",
  };
  const metricName = (m) => m.replace(/_/g, " ");
  const familyRank = (b) => {
    const f = families[b.family];
    return [f.on_radar === false ? 1 : 0, f.axis_order];
  };
  const directoryOrder = [...data.benchmarks].sort((a, b) => {
    const [x, y] = [familyRank(a), familyRank(b)];
    return x[0] - y[0] || x[1] - y[1] || a.name.localeCompare(b.name);
  });

  // Best systems on the benchmark's primary metric among ALL tracked systems (not the
  // selection), one score per system: the canonical row (D17), or the best
  // non-self row when self-reported results are hidden (D3c).
  function topSystems(b, n) {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    const best = new Map();
    for (const r of data.results) {
      if (r.benchmark_id !== b.id || !r.latest || !r[flag] || r.metric !== b.primary_metric) continue;
      const seen = best.get(r.system);
      if (!seen || r.score > seen.score) best.set(r.system, r);
    }
    return [...best.values()].sort((x, y) => y.score - x.score).slice(0, n);
  }

  function jumpTo(id) {
    const card = $(`bench-${id}`);
    if (card) card.scrollIntoView({ block: "start" });
  }
  const cardLink = (id) => {
    const target = benchmarks[id];
    const button = el("button", { type: "button", class: "link" }, target ? target.name : id);
    button.addEventListener("click", () => {
      update((s) => (s.at = id));
      jumpTo(id);
    });
    return button;
  };

  // Puts this card in the URL so a copied link opens on it.
  function here(id) {
    const button = el("button", { type: "button", class: "link here", "aria-label": `Link to ${benchmarks[id].name}` }, "link");
    button.addEventListener("click", () => {
      update((s) => (s.at = id));
      jumpTo(id);
    });
    return button;
  }

  function lineage(b) {
    const parts = [];
    if (b.successor_of) parts.push(el("span", {}, "successor of ", cardLink(b.successor_of)));
    for (const id of b.succeeded_by || []) parts.push(el("span", {}, "succeeded by ", cardLink(id)));
    if (b.suite) parts.push(el("span", {}, `part of the ${b.suite} suite`));
    if (!parts.length) return "first in its line";
    return parts.flatMap((p, i) => (i ? ["; ", p] : [p]));
  }

  function topList(b) {
    const top = topSystems(b, 3);
    if (!top.length) return el("span", { class: "muted" }, "no results yet");
    return el("ol", { class: "top" },
      ...top.map((r) =>
        el("li", {},
          el("span", { class: "who" }, el("span", { class: "m" }, models[r.model_id].name), " ",
            el("span", { class: "s" }, [r.effort, scaffoldName(r)].filter(Boolean).join(", "))),
          el("span", { class: "bar" },
            el("span", { class: "track" }, el("span", { class: r.reported_by === "self" ? "fill self" : "fill", style: `--v: ${r.score}` })),
            el("span", { class: "val" }, String(r.score))),
          el("span", { class: "by" }, r.reported_by === "self" ? "self-reported" : r.reported_by))));
  }

  function card(b) {
    const fam = families[b.family];
    const rows = data.results.filter((r) => r.latest && r.benchmark_id === b.id);
    const sources = new Set(rows.map((r) => host(r.source_url))).size;
    const size = [b.task_count ? `${b.task_count} tasks` : "task count not stated",
      b.languages && b.languages.length ? b.languages.join(", ") : null].filter(Boolean).join(" · ");
    const built = [b.horizon, b.interaction, b.contamination_resistant ? "contamination-resistant" : null].filter(Boolean).join(", ");
    const qualities = Object.entries(b.quality_metrics || {}).map(([m, q]) => `${q.replace(/_/g, " ")} (${m})`);
    const inRadar = b.status === "active" && !(b.succeeded_by || []).length;
    const show = el("button", { type: "button", class: "show" }, "Show in table");
    show.addEventListener("click", () => {
      update((s) => (s.text = b.name));
      $("text").value = b.name;
      $("results").scrollIntoView({ block: "start" });
    });
    const version = b.version && b.version !== "unversioned" && !b.name.includes(b.version) ? el("span", { class: "muted" }, ` ${b.version}`) : null;
    return el("article", { class: inRadar ? "entry" : "entry retired", id: `bench-${b.id}` },
      el("h3", {}, swatch(b.family), b.name, version, " ", here(b.id)),
      el("dl", { class: "spec" },
        el("dt", {}, "Family"), el("dd", {}, fam.name),
        el("dt", {}, "A task"), el("dd", {}, b.explainer ||
          [fam.description, el("span", { class: "muted" }, " (family description; benchmark explainer to come)")]),
        el("dt", {}, "Size"), el("dd", {}, size),
        el("dt", {}, "Graded by"), el("dd", {}, GRADING[b.grading] || b.grading),
        el("dt", {}, "Built as"), el("dd", {}, built),
        el("dt", {}, "Primary metric"), el("dd", {}, metricName(b.primary_metric),
          qualities.length ? el("span", { class: "muted" }, `; also measures ${qualities.join(", ")}`) : null),
        el("dt", {}, "Status"), el("dd", {}, el("b", {}, b.status), `: ${STATUS[b.status]}`,
          b.status === "active" && !inRadar ? el("span", { class: "muted" }, "; a newer version replaces it in radar scores") : null),
        el("dt", {}, "Lineage"), el("dd", {}, lineage(b)),
        el("dt", {}, "Top systems"), el("dd", {}, topList(b)),
        el("dt", {}, "Results"), el("dd", {}, `${rows.length} result${rows.length === 1 ? "" : "s"} from ${sources} source${sources === 1 ? "" : "s"} `,
          rows.length ? show : null),
        el("dt", {}, "Homepage"), el("dd", {}, el("a", { href: b.homepage }, host(b.homepage)))));
  }

  function renderDirectory() {
    const shown = directoryOrder.filter(benchmarkPasses);
    $("bench-count").textContent = `${shown.length} of ${data.benchmarks.length} benchmarks. Top systems are among all tracked systems, one score each (the canonical one).`;
    $("directory").replaceChildren(...(shown.length ? shown.map(card) : [el("p", { class: "empty" }, "No benchmark matches these filters.")]));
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

  function renderControls() {
    if ($("text").value !== state.text) $("text").value = state.text;
    $("canonical-only").checked = state.canonicalOnly;
  }

  function render() {
    renderControls();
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
  $("text").addEventListener("input", (e) => update((s) => (s.text = e.target.value)));
  $("canonical-only").addEventListener("change", (e) => update((s) => (s.canonicalOnly = e.target.checked)));
  $("sort-by").addEventListener("change", (e) =>
    update((s) => (s.sort = { key: e.target.value, dir: 1 }))
  );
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
    update((s) => (s.theme = root.dataset.theme));
  });
  $("copy-link").addEventListener("click", () => {
    const button = $("copy-link");
    const box = $("copy-box");
    const done = () => {
      button.textContent = "Link copied";
      setTimeout(() => (button.textContent = "Copy link to this view"), 2000);
    };
    const fallback = () => { // the clipboard is often blocked on file://
      box.value = location.href;
      box.hidden = false;
      box.select();
    };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(location.href).then(done, fallback);
    else fallback();
  });
  window.addEventListener("hashchange", applyHash); // a pasted link, or back/forward

  applyHash();
})();
