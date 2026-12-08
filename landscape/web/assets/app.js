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
  const MEM = data.meta.memory; // D20 constants, shared with landscape/memory.py
  const DEFAULT_RANK = families["issue-resolution"] ? "family:issue-resolution" : "mean";
  const defaultReq = () => ({
    openWeights: false,
    licence: "", // "", "permissive", "not-proprietary"
    use: "", // "", "research", "commercial"
    maxActive: "", // billions, as typed
    region: "", // "", "local", "local-eu"
    budget: "", // USD per month, as typed
    after: "", // ISO date
    memory: "", // GB, as typed
    quant: "4-bit",
    context: "32000",
    have: new Set(), // subscription access ids and "api:<provider>"
    rank: DEFAULT_RANK, // "family:<id>", "benchmark:<id>" or "mean"
    scaffold: "",
    run: "either", // P7b.3: "own" (open weights, on my machine), "service" or "either"
  });
  // D22: question-first. "start" is the question list; "explore" is the full page.
  const VIEWS = ["start", "smallest", "fit", "compare", "cost", "disagree", "explore"];
  const QUESTIONS = [
    ["smallest", "Find", "What is the smallest model that is good enough for coding?", "Pick the task type and how good it must be; get the smallest model that clears the bar.", "search"],
    ["fit", "Find", "Which models fit my setup and budget?", "Your own machine or a service, memory, monthly budget, licence and data region.", "sliders"],
    ["compare", "Compare", "How do models compare on a task type?", "Bug fixing, feature work, building from a spec, terminal tasks, data and ML.", "bars"],
    ["cost", "Compare", "What does it cost?", "Free to run yourself, a subscription you already have, or pay per use.", "coin"],
    ["disagree", "Understand", "Why do the numbers disagree?", "The same model can score very differently. See who reported what, and why.", "split"],
  ];
  const ICONS = { // 18px strokes for the start screen's questions (P10.1)
    search: '<circle cx="7.5" cy="7.5" r="5"/><path d="M11.5 11.5 16 16"/>',
    sliders: '<path d="M2 5h14M2 13h14"/><circle cx="6" cy="5" r="2" style="fill: var(--bg)"/><circle cx="12" cy="13" r="2" style="fill: var(--bg)"/>',
    bars: '<path d="M3 16V9M9 16V3M15 16v-5"/>',
    coin: '<circle cx="9" cy="9" r="7"/><path d="M11 6.5H8a1.5 1.5 0 0 0 0 3h2a1.5 1.5 0 0 1 0 3H7M9 5v1.5M9 12.5V14"/>',
    split: '<path d="M2 9h5l4-5h5M11 14h5M7 9l4 5"/><path d="M14 2l2 2-2 2M14 12l2 2-2 2"/>',
  };
  const defaultState = () => ({
    view: "start",
    sm: "", // P7b.2: task type (family id); chosen by the user, never defaulted (D22)
    bar: 80, // share of the best tracked score that counts as good enough (%)
    smOpen: true, // only models with open weights
    smSize: "total", // "total" or "active" parameters
    profSort: { key: "", dir: -1 }, // Profiles table: "" = the first family column with results, best first
    cmpSort: { key: "", dir: -1 }, // P7b.4: "" = the task type with most models; "name", "size" or a family id
    cmpWho: "results", // "results" = every model with results, "sel" = the selection
    cmpRadar: false, // also draw the radar (up to 4 rows)
    costTab: "tier", // P7b.5: the cost chart shown, "tier" (by access) or "task" (by cost per task)
    preset: watch.default_preset,
    models: new Set(watch.presets[watch.default_preset].models),
    showAll: true, // Explore starts with every model (Fred, 2026-11-27)
    sort: { key: "date", dir: 1 }, // P4.4; newest first by default (Fred, 2026-11-27)
    text: "",
    canonicalOnly: false,
    theme: "", // "" = follow the system setting
    at: "", // benchmark card to scroll to (P4.6)
    req: defaultReq(), // requirements panel (P4.7, D13)
    radar: [], // up to 4 system keys; empty = picked automatically (P5.1)
    hm: "", // same-model view: model id; empty = automatic (P5.2)
    hs: [], // its systems; empty = automatic
    db: "", // who-reported-what view: benchmark; empty = automatic (P5.3)
    noCharts: false, // P5.5: charts hidden, numbers shown
    level: "model", // radar compares "model" (best system per benchmark) or "system" (D1)
    fd: "", // P5.6: family drill-down open on this family
    cq: "", // P5.7: quality basis for the cost charts ("" = default family, or "mean")
    dm: "", // and model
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
    const put = (k, v) => out.push(`${k}=${encodeURIComponent(v).replace(/%2C/g, ",").replace(/%3A/g, ":")}`);
    if (s.preset !== d.preset) put("p", s.preset);
    if (!sameSet(s.models, new Set(watch.presets[s.preset].models))) put("m", list(s.models));
    if (!s.showAll) put("all", "0");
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
    if (s.level !== "model") put("lv", s.level);
    if (s.radar.length) put("rs", s.radar.join(","));
    if (s.hm) put("hm", s.hm);
    if (s.hs.length) put("hs", s.hs.join(","));
    if (s.db) put("db", s.db);
    if (s.noCharts) put("nc", "1");
    if (s.fd) put("fd", s.fd);
    if (s.cq) put("cq", s.cq);
    if (s.dm) put("dm", s.dm);
    const r = s.req, dr = d.req;
    if (r.openWeights) put("ow2", "1");
    if (r.licence) put("lic", r.licence);
    if (r.use) put("use", r.use);
    if (r.maxActive) put("act", r.maxActive);
    if (r.region) put("region", r.region);
    if (r.budget) put("budget", r.budget);
    if (r.after) put("after", r.after);
    if (r.memory) put("mem", r.memory);
    if (r.quant !== dr.quant) put("quant", r.quant);
    if (r.context !== dr.context) put("ctx", r.context);
    if (r.have.size) put("have", list(r.have));
    if (r.rank !== dr.rank) put("rank", r.rank);
    if (r.scaffold) put("scaf", r.scaffold);
    if (r.run !== dr.run) put("run", r.run);
    // a link with settings but no view opens Explore, so name the view whenever anything is set
    if (s.sm) put("sm", s.sm);
    if (s.bar !== d.bar) put("bar", s.bar);
    if (!s.smOpen) put("smo", "0");
    if (s.smSize !== d.smSize) put("sms", s.smSize);
    if (s.cmpSort.key) put("cms", (s.cmpSort.dir < 0 ? "-" : "") + s.cmpSort.key);
    if (s.profSort.key) put("pso", (s.profSort.dir < 0 ? "-" : "") + s.profSort.key);
    if (s.cmpWho !== d.cmpWho) put("cmw", s.cmpWho);
    if (s.cmpRadar) put("cmr", "1");
    if (s.costTab !== d.costTab) put("ct", s.costTab);
    if (s.view !== "start" || out.length) out.unshift(`view=${s.view}`);
    return out.length ? [`v=${HASH_VERSION}`, ...out].join("&") : "";
  }

  // Returns [state, notes]; anything the page does not know is dropped and named.
  function fromHash(hash) {
    const s = defaultState();
    const f = s.filters;
    const q = new URLSearchParams(hash.replace(/^#/, ""));
    const dropped = { model: [], family: [], value: [] };
    // P7b.1: links made before the question views (no "view") open the full page
    if (q.has("view")) {
      if (VIEWS.includes(q.get("view"))) s.view = q.get("view");
      else dropped.value.push(`view "${q.get("view")}"`);
    } else if ([...q.keys()].length) s.view = "explore";
    if (q.has("sm")) (families[q.get("sm")] ? (s.sm = q.get("sm")) : dropped.family.push(q.get("sm")));
    if (q.has("bar")) {
      const b = Number(q.get("bar"));
      if (b >= 30 && b <= 100) s.bar = Math.round(b / 5) * 5; else dropped.value.push(`bar "${q.get("bar")}"`);
    }
    if (q.get("smo") === "0") s.smOpen = false;
    if (q.get("sms") === "active") s.smSize = "active";
    if (q.has("cms")) {
      const raw = q.get("cms"), key = raw.replace(/^-/, "");
      if (["name", "size"].includes(key) || families[key]) s.cmpSort = { key, dir: raw.startsWith("-") ? -1 : 1 };
      else dropped.value.push(`sort "${raw}"`);
    }
    if (q.get("pso")) {
      const raw = q.get("pso"), key = raw.replace(/^-/, "");
      if (key === "name" || families[key]) s.profSort = { key, dir: raw.startsWith("-") ? -1 : 1 };
      else dropped.value.push(`sort "${raw}"`);
    }
    if (q.get("cmw") === "sel") s.cmpWho = "sel";
    s.cmpRadar = q.get("cmr") === "1";
    if (q.get("ct") === "task") s.costTab = "task";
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
    // every model unless the link says otherwise; older links that name models or a preset keep their selection
    s.showAll = q.has("all") ? q.get("all") === "1" : !(q.has("m") || q.has("p"));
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
    if (q.get("lv") === "system" || q.get("lv") === "model") s.level = q.get("lv");
    else if (split(q.get("rs")).some((k) => systemIndex[k])) s.level = "system"; // links made before levels existed
    // up to RADAR_MAX (8) radar picks; the constant is defined further down
    for (const k of split(q.get("rs")).slice(0, 8)) (validKey(k) ? s.radar.push(k) : dropped.value.push(`radar system "${k}"`));
    if (q.has("hm")) (models[q.get("hm")] ? (s.hm = q.get("hm")) : dropped.value.push(`model "${q.get("hm")}"`));
    s.noCharts = q.get("nc") === "1";
    if (q.has("cq")) (q.get("cq") === "mean" || families[q.get("cq")] ? (s.cq = q.get("cq")) : dropped.family.push(q.get("cq")));
    if (q.has("fd")) (families[q.get("fd")] ? (s.fd = q.get("fd")) : dropped.family.push(q.get("fd")));
    if (q.has("db")) (benchmarks[q.get("db")] ? (s.db = q.get("db")) : dropped.value.push(`benchmark "${q.get("db")}"`));
    if (q.has("dm")) (models[q.get("dm")] ? (s.dm = q.get("dm")) : dropped.value.push(`model "${q.get("dm")}"`));
    for (const k of split(q.get("hs")).slice(0, 4)) {
      if (systemIndex[k] && (!s.hm || systemIndex[k].model_id === s.hm)) s.hs.push(k);
      else dropped.value.push(`system "${k}"`);
    }
    const r = s.req;
    const number = (k) => {
      const v = q.get(k);
      if (v === null) return "";
      if (v !== "" && Number(v) >= 0) return v;
      dropped.value.push(`${k} "${v}"`);
      return "";
    };
    const oneOf = (k, allowed) => {
      const v = q.get(k);
      if (v === null) return null;
      if (allowed.includes(v)) return v;
      dropped.value.push(`${k} "${v}"`);
      return null;
    };
    r.openWeights = q.get("ow2") === "1";
    r.licence = oneOf("lic", ["permissive", "not-proprietary"]) || "";
    r.use = oneOf("use", ["research", "commercial"]) || "";
    r.maxActive = number("act");
    r.region = oneOf("region", ["local", "local-eu"]) || "";
    r.budget = number("budget");
    r.memory = number("mem");
    if (q.has("after")) {
      if (/^\d{4}-\d{2}-\d{2}$/.test(q.get("after"))) r.after = q.get("after");
      else dropped.value.push(`after "${q.get("after")}"`);
    }
    r.quant = oneOf("quant", Object.keys(MEM.bits)) || r.quant;
    r.context = oneOf("ctx", ["8000", "32000", "128000"]) || r.context;
    for (const t of split(q.get("have"))) (haveOptions().some((o) => o.value === t) ? r.have.add(t) : dropped.value.push(`tool "${t}"`));
    r.rank = oneOf("rank", rankOptions().map((o) => o.value)) || r.rank;
    r.scaffold = oneOf("scaf", scaffoldOptions()) || "";
    const notes = [];
    const n = dropped.model.length;
    if (n) notes.push(`This link named ${n} model${n === 1 ? "" : "s"} that ${n === 1 ? "is" : "are"} no longer tracked (${dropped.model.join(", ")}).`);
    if (dropped.family.length) notes.push(`Unknown task types were ignored (${dropped.family.join(", ")}).`);
    if (dropped.value.length) notes.push(`Unknown settings were ignored: ${dropped.value.join(", ")}.`);
    // P7b.3: "run on my own machine" and "open weights" are one setting
    if (["own", "service"].includes(q.get("run"))) s.req.run = q.get("run");
    if (s.req.run === "own") s.req.openWeights = true;
    else if (s.req.openWeights) s.req.run = "own";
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
    // a theme in the link wins on this visit; otherwise the saved choice (theme.js), else the system
    const saved = window.siteTheme ? window.siteTheme.saved() : "";
    if (state.theme || saved) document.documentElement.dataset.theme = state.theme || saved;
    else delete document.documentElement.dataset.theme;
    if (window.siteTheme) window.siteTheme.paint();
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
  // Radar keys: a system (model~effort~scaffold, D1) or a whole model ("model:<id>"),
  // which takes the model's best system on each benchmark.
  const isModelKey = (k) => k.startsWith("model:");
  const modelOfKey = (k) => (isModelKey(k) ? k.slice(6) : systemIndex[k] && systemIndex[k].model_id);
  const validKey = (k) => (isModelKey(k) ? !!models[k.slice(6)] : !!systemIndex[k]);
  const matches = (r, k) => (isModelKey(k) ? r.model_id === k.slice(6) : systemKey(r) === k);
  const keyText = (k) => (isModelKey(k) ? models[k.slice(6)].name : systemText(systemIndex[k]));
  function scaffoldName(r) {
    return r.scaffold_id === "unspecified" ? "agent harness not stated" : scaffolds[r.scaffold_id].name;
  }

  // Explore's rule (Fred, 2026-11-27): the Filters (task types and benchmarks, models, your
  // setup) narrow every section below them. A model is in the pool when it is selected, passes
  // the open-weights filter and fails no requirement (one that could not be checked stays).
  let fitOut = null; // ids failing a requirement; recomputed on every render
  const fitExcluded = (id) => (fitOut || (fitOut = new Set(data.models.filter((m) => checks(m, state.req).some((x) => x.fail)).map((m) => m.id)))).has(id);
  const inPool = (id) => (state.showAll || state.models.has(id)) && (!state.filters.openWeights || models[id].open_weights) && !fitExcluded(id);

  function visibleResults() {
    const f = state.filters;
    const needle = state.text.trim().toLowerCase();
    return data.results.filter((r) => {
      if (!r.latest || qualityOf(r)) return false; // older rows are history (D4); quality rows join their main row
      if (!inPool(r.model_id)) return false; // a model selects all its variants
      if (f.hideSelf && r.reported_by === "self") return false;
      if (state.canonicalOnly && !(f.hideSelf ? r.canonical_no_self : r.canonical)) return false;
      if (needle) {
        const hay = [systemText(r), benchmarks[r.benchmark_id].name, r.source_url].join(" ").toLowerCase();
        if (!hay.includes(needle)) return false;
      }
      return benchmarkPasses(benchmarks[r.benchmark_id]);
    });
  }

  const SORTS = {
    // the model first, so one model's rows stay together ("GPT-5 mini" never splits "GPT-5")
    system: (a, b) => models[a.model_id].name.localeCompare(models[b.model_id].name) || systemText(a).localeCompare(systemText(b))
      || benchmarks[a.benchmark_id].name.localeCompare(benchmarks[b.benchmark_id].name),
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

  // ---- requirements panel (P4.7, D13, D20) -------------------------------
  const accessOf = {};
  for (const a of data.access) (accessOf[a.model_id] = accessOf[a.model_id] || []).push(a);
  const eligible = (b) => b.status === "active" && !(b.succeeded_by || []).length; // D3c

  // "claude-pro-claude-code" reads "Claude Pro (Claude Code)"
  const title = (s) => s.replace(/\b\w/g, (c) => c.toUpperCase());
  // P7b.8: plain names for provider ids and reporter kinds (as on the guide pages)
  const PROVIDERS = { openai: "OpenAI", "aws-bedrock": "AWS Bedrock", "google-cloud": "Google Cloud", "hugging-face": "Hugging Face", ollama: "Ollama" };
  const providerName = (p) => PROVIDERS[p] || title(String(p).replace(/-/g, " "));
  const WHO_TEXT = { self: "self-reported", maintainer: "benchmark maintainer", independent: "independent group" };
  const whoText = (r) => WHO_TEXT[r.reported_by] || r.reported_by;
  function accessName(a) {
    if (a.type !== "subscription") return `${providerName(a.provider)} API`;
    const plan = title(a.id.replace(new RegExp(`-${a.scaffold_id}$`), "").replace(/-/g, " "));
    return a.scaffold_id && scaffolds[a.scaffold_id] ? `${plan} (${scaffolds[a.scaffold_id].name})` : plan;
  }
  function haveOptions() {
    const subs = data.access.filter((a) => a.type === "subscription").map((a) => ({ value: a.id, label: accessName(a) }));
    const apis = [...new Set(data.access.filter((a) => a.type === "api").map((a) => a.provider))].sort()
      .map((p) => ({ value: `api:${p}`, label: `${providerName(p)} API` }));
    return [...subs, ...apis];
  }
  function rankOptions() {
    // a task type without results stays in the menu but says so (Fred, 2026-11-27)
    const hasResult = new Set(data.results.filter((r) => r.latest && eligible(benchmarks[r.benchmark_id])).map((r) => benchmarks[r.benchmark_id].family));
    const hasBench = new Set(data.benchmarks.filter(eligible).map((b) => b.family));
    const note = (f) => (hasResult.has(f.id) ? "" : hasBench.has(f.id) ? " (no results yet)" : " (no benchmark yet)");
    const fams = data.families.filter((f) => f.on_radar !== false).sort((a, b) => a.axis_order - b.axis_order)
      .map((f) => ({ value: `family:${f.id}`, label: `Task type: ${f.name}${note(f)}` }));
    const benches = directoryOrder.filter(eligible).map((b) => ({ value: `benchmark:${b.id}`, label: `Benchmark: ${b.name}` }));
    return [...fams, { value: "mean", label: "Average over all task types" }, ...benches];
  }
  function scaffoldOptions() {
    return [...new Set(data.results.filter((r) => r.latest).map((r) => r.scaffold_id))].sort();
  }

  // Same formula and constants as landscape/memory.py.
  // Model size (D13): total and active parameters in billions, as sources state them.
  const fmtB = (x) => (x >= 100 ? String(Math.round(x)) : String(Math.round(x * 10) / 10));
  function sizeShort(m) {
    if (!m.params_total) return m.open_weights ? "size not stated" : "size not published";
    return `${fmtB(m.params_total)}B${m.params_active ? ` (${fmtB(m.params_active)}B active)` : ""}`;
  }
  function sizeLine(m) {
    const parts = [m.open_weights ? "Open weights" : "Closed weights", sizeShort(m)];
    if (m.params_total && m.params_active) parts[1] = `${fmtB(m.params_total)}B parameters, ${fmtB(m.params_active)}B active`;
    else if (m.params_total) parts[1] = `${fmtB(m.params_total)}B parameters`;
    if (m.context_length) parts.push(`${Math.round(m.context_length / 1000)}k-token context`);
    return parts.join(" · ");
  }

  function memoryEstimate(m, quant, context) {
    if (m.memory_gb && m.memory_gb[quant] !== undefined) return { gb: m.memory_gb[quant], kind: "stated" };
    if (!m.params_total) return null;
    const weights = (m.params_total * MEM.bits[quant]) / 8;
    const a = m.architecture || {};
    let perToken = null;
    if (a.layers && a.kv_lora_rank && a.rope_dim) perToken = a.layers * (a.kv_lora_rank + a.rope_dim);
    else if (a.layers && a.kv_heads && a.head_dim) perToken = 2 * a.layers * a.kv_heads * a.head_dim;
    if (perToken === null) return { gb: Math.round(weights * 10) / 10, kind: "lower-bound" };
    const kv = (perToken * context * MEM.kv_bytes) / 1e9;
    return { gb: Math.round((weights + kv) * (1 + MEM.overhead) * 10) / 10, kind: "estimate" };
  }

  const EU = /\b(EU|Europe|European)\b/i;
  // Each check returns null (passes), {fail: reason} or {unknown: reason}.
  function checks(m, r) {
    const out = [];
    const lt = m.licence_type;
    if (r.openWeights && !m.open_weights) out.push({ fail: "closed weights" });
    if (r.licence) {
      if (!lt) out.push({ unknown: "licence type not stated" });
      else if (r.licence === "permissive" && lt !== "permissive") out.push({ fail: `${lt} licence` });
      else if (r.licence === "not-proprietary" && lt === "proprietary") out.push({ fail: "proprietary licence" });
    }
    if (r.use) {
      if (!lt) out.push({ unknown: "licence type not stated" });
      else if (lt === "restricted") out.push({ unknown: `restricted licence: check it allows ${r.use} use` });
      else if (lt === "proprietary") out.push({ unknown: `${r.use} use is governed by the provider's terms` });
    }
    if (r.maxActive !== "") {
      const max = Number(r.maxActive);
      if (m.params_active) {
        if (m.params_active > max) out.push({ fail: `${m.params_active} B active parameters` });
      } else if (m.params_total && m.params_total <= max) {
        // total is an upper bound on active
      } else out.push({ unknown: "active parameters not stated" });
    }
    if (r.memory !== "") {
      const limit = Number(r.memory);
      const e = m.open_weights ? memoryEstimate(m, r.quant, Number(r.context)) : null;
      if (!m.open_weights) {
        if (!r.openWeights) out.push({ fail: "closed weights: cannot run locally" }); // else already said
      }
      else if (!e) out.push({ unknown: "model size not stated" });
      else if (e.gb > limit) out.push({ fail: `needs ${e.kind === "lower-bound" ? "at least " : "about "}${e.gb} GB at ${r.quant} (${e.kind === "stated" ? "as stated" : e.kind === "lower-bound" ? "weights alone" : "estimate"})` });
      else if (e.kind === "lower-bound") out.push({ unknown: `the weights alone need ${e.gb} GB at ${r.quant}; the extra memory for the context is not published` });
    }
    const options = accessOf[m.id] || [];
    if (r.run === "service" && !options.some((a) => a.type !== "local")) {
      out.push(options.length ? { fail: "no service offers it (as recorded)" } : { unknown: "no access option recorded" });
    }
    if (r.region) {
      const local = m.open_weights || options.some((a) => a.type === "local");
      const eu = options.some((a) => a.data_region && EU.test(a.data_region));
      if (!(local || (r.region === "local-eu" && eu))) out.push({ fail: r.region === "local" ? "no local option" : "no local or EU option (as stated by providers)" });
    }
    if (r.budget !== "") {
      const cap = Number(r.budget);
      const free = m.open_weights || options.some((a) => a.type === "local");
      const have = options.some((a) => r.have.has(a.id) || (a.type === "api" && r.have.has(`api:${a.provider}`)));
      const subs = options.filter((a) => a.type === "subscription" && a.price && a.price.per_month !== undefined);
      const api = options.some((a) => a.type === "api");
      if (!(free || have || subs.some((a) => a.price.per_month <= cap) || api)) {
        if (!options.length) out.push({ unknown: "no access option recorded" });
        else out.push({ fail: `cheapest plan $${Math.min(...subs.map((a) => a.price.per_month))} per month` });
      }
    }
    if (r.after) {
      if (!m.release_date) out.push({ unknown: "release date not stated" });
      else if (m.release_date <= r.after) out.push({ fail: `released ${m.release_date}` });
    }
    return out;
  }

  function costNote(m, r) {
    if (r.budget === "") return "";
    const options = accessOf[m.id] || [];
    if (m.open_weights || options.some((a) => a.type === "local")) return "free to run locally";
    if (options.some((a) => r.have.has(a.id) || (a.type === "api" && r.have.has(`api:${a.provider}`)))) return "already have";
    const subs = options.filter((a) => a.type === "subscription" && a.price && a.price.per_month <= Number(r.budget));
    if (subs.length) return `from $${Math.min(...subs.map((a) => a.price.per_month))} per month`;
    return "pay per use, not capped";
  }

  function scopeBenchmarks(rank) {
    const [kind, id] = rank.split(":");
    if (kind === "benchmark") return data.benchmarks.filter((b) => b.id === id && eligible(b));
    if (kind === "family") return directoryOrder.filter((b) => b.family === id && eligible(b));
    return directoryOrder.filter((b) => eligible(b) && families[b.family].on_radar !== false);
  }

  function rankModels(candidates, r) {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    const scope = scopeBenchmarks(r.rank);
    const rows = data.results.filter((x) => x.latest && x[flag] && scope.some((b) => b.id === x.benchmark_id && x.metric === b.primary_metric));
    const best = {}; // D5: best tracked score, over ALL systems
    for (const x of rows) best[x.benchmark_id] = Math.max(best[x.benchmark_id] || 0, x.score);
    const mine = (m) => {
      const out = {};
      for (const x of rows) {
        if (x.model_id !== m.id || (r.scaffold && x.scaffold_id !== r.scaffold)) continue;
        if (!out[x.benchmark_id] || x.score > out[x.benchmark_id].score) out[x.benchmark_id] = x;
      }
      return out;
    };
    let pool = candidates.map((m) => ({ m, by: mine(m) })).filter((c) => Object.keys(c.by).length);
    const none = candidates.filter((m) => !pool.some((c) => c.m === m));
    const thin = [];
    let shared = [];
    for (;;) { // drop the least-covered candidate until a shared benchmark remains
      shared = scope.filter((b) => pool.length && pool.every((c) => c.by[b.id]));
      if (shared.length || pool.length <= 1) break;
      pool.sort((a, b) => Object.keys(a.by).length - Object.keys(b.by).length || a.m.name.localeCompare(b.m.name));
      thin.push(pool.shift().m);
    }
    const ranked = pool.map((c) => {
      const fracs = shared.map((b) => ({ b, x: c.by[b.id], f: c.by[b.id].score / best[b.id] }));
      let score;
      if (r.rank === "mean") {
        const perFamily = {};
        for (const z of fracs) (perFamily[z.b.family] = perFamily[z.b.family] || []).push(z.f);
        const fs = Object.values(perFamily).map((v) => v.reduce((a, b) => a + b, 0) / v.length);
        score = fs.reduce((a, b) => a + b, 0) / fs.length;
      } else score = fracs.reduce((a, z) => a + z.f, 0) / fracs.length;
      const systems = [...new Set(fracs.map((z) => systemText(z.x)))];
      return { m: c.m, score, fracs, systems, covered: Object.keys(c.by).length };
    }).sort((a, b) => b.score - a.score || a.m.name.localeCompare(b.m.name));
    return { ranked, shared, scope, none, thin };
  }

  // Which models meet every requirement, which could not be checked, which fail; ranked (P4.7).
  // Shared by the requirements panel (Explore) and the "fit" question view (P7b.3).
  function fitGroups(r) {
    const groups = { ok: [], unknown: [], excluded: [] };
    for (const m of data.models) {
      const c = checks(m, r);
      const failed = c.filter((x) => x.fail), unknown = c.filter((x) => x.unknown);
      if (failed.length) groups.excluded.push({ m, why: failed.map((x) => x.fail) });
      else if (unknown.length) groups.unknown.push({ m, why: unknown.map((x) => x.unknown) });
      else groups.ok.push(m);
    }
    const res = rankModels(groups.ok, r);
    const label = rankOptions().find((o) => o.value === r.rank).label;
    return { groups, res, label };
  }

  function renderRequirements() {
    const r = state.req;
    for (const [id, key] of [["r-lic", "licence"], ["r-use", "use"], ["r-region", "region"], ["r-ctx", "context"]]) $(id).value = r[key];
    for (const [id, key] of [["r-act", "maxActive"], ["r-budget", "budget"], ["r-after", "after"], ["r-mem", "memory"]]) {
      if ($(id).value !== r[key]) $(id).value = r[key];
    }
    fillOptions("r-quant", Object.keys(MEM.bits).map((k) => ({ value: k, label: `${k} (${MEM.bits[k]} bits per weight)` })), r.quant);
    fillOptions("r-rank", rankOptions(), r.rank);
    fillOptions("r-scaf", [{ value: "", label: "best reported" }, ...scaffoldOptions().map((id) => ({ value: id, label: id === "unspecified" ? "agent harness not stated" : scaffolds[id].name }))], r.scaffold);
    $("r-have").replaceChildren(...haveOptions().map((o) => {
      const box = el("input", { type: "checkbox", value: o.value });
      box.checked = r.have.has(o.value);
      box.addEventListener("change", () => update((s) => (box.checked ? s.req.have.add(o.value) : s.req.have.delete(o.value))));
      return el("label", {}, box, o.label);
    }));
    $("r-formula").textContent =
      `Memory = weights + KV cache + ${MEM.overhead * 100}% overhead. Weights = parameters × bits per weight ÷ 8 ` +
      `(${Object.entries(MEM.bits).map(([k, v]) => `${k}: ${v}`).join(", ")}). KV cache = 2 × layers × KV heads × head size × ` +
      `context × ${MEM.kv_bytes} bytes (latent-attention models: layers × (latent rank + rope size) × context × ${MEM.kv_bytes} bytes). ` +
      "A figure the provider states is used as is. Without architecture numbers only the weights are known: a lower bound, " +
      "so the model is listed under could not check unless the weights alone are too big. One number covers GPU memory and " +
      "unified memory; the kind of hardware is not modelled.";

    const { groups, res, label } = fitGroups(r);
    const out = [];
    const active = groups.excluded.length + groups.unknown.length > 0;
    out.push(el("p", { class: "count", id: "r-summary" }, ...(active ? [
      el("b", {}, `${groups.ok.length + groups.unknown.length} of ${data.models.length} models stay`),
      `: ${groups.ok.length} meet every requirement, ${groups.unknown.length} could not be checked (kept, listed below); `,
      el("b", {}, `${groups.excluded.length} excluded`), " from every section below."]
      : [`Every model meets your requirements (${data.models.length} of ${data.models.length} stay). Set one above to narrow the page.`])));
    const ranked = [];
    if (res.ranked.length) {
      ranked.push(el("p", { class: "muted" }, `${res.ranked.length} ranked on ${res.shared.length} shared benchmark${res.shared.length === 1 ? "" : "s"} (${label}, ${res.scope.length} in scope).`));
      ranked.push(el("table", { class: "req", id: "r-ranked" },
        el("thead", {}, el("tr", {}, ...["#", "Model", "Size", "Best reported system", "Score", "Coverage", ...(r.memory !== "" ? ["Memory"] : []), ...(r.budget !== "" ? ["Cost"] : [])].map((h) => el("th", { scope: "col" }, h)))),
        el("tbody", {}, ...res.ranked.map((x, i) => {
          const e = r.memory !== "" ? memoryEstimate(x.m, r.quant, Number(r.context)) : null;
          const raw = x.fracs.map((z) => `${z.b.name}: ${z.x.score} (best tracked ${best(z.b)})`).join("; ");
          return el("tr", {},
            el("td", {}, String(i + 1)),
            el("td", { class: "m" }, x.m.name),
            el("td", { class: "nowrap muted" }, sizeShort(x.m)),
            el("td", { class: "sys" }, x.systems.length === 1 ? x.systems[0] : `mixed: ${x.systems.join("; ")}`),
            el("td", { class: "nowrap", title: raw }, `${Math.round(x.score * 100)}% of best`, el("span", { class: "sr-only" }, ` (${raw})`)),
            el("td", { class: "nowrap" }, `${x.covered}/${res.scope.length} benchmarks`),
            ...(r.memory !== "" ? [el("td", { class: "nowrap" }, e ? `${e.gb} GB${e.kind === "stated" ? " (stated)" : " (estimate)"}` : "—")] : []),
            ...(r.budget !== "" ? [el("td", { class: "nowrap" }, costNote(x.m, r))] : []));
        }))));
      ranked.push(el("p", { class: "note" }, "Score: the mean, over the shared benchmarks, of each score as a share of the best tracked score on that benchmark (D5). Hover a score for the raw numbers." +
        (r.memory !== "" ? " Quantised local runs may score below the published full-precision results." : "")));
    }
    const list = (title, id, items) => items.length ? el("div", { class: "req-group", id },
      el("h3", {}, `${title} (${items.length})`),
      el("ul", { class: "plain" }, ...items.map((x) => el("li", {}, el("b", {}, x.m.name), x.why ? `: ${x.why.join("; ")}` : "")))) : null;
    out.push(list("Could not check (kept)", "r-unknown", groups.unknown));
    out.push(list("Excluded", "r-excluded", groups.excluded));
    ranked.push(list("Not ranked: no results in this scope", "r-none", res.none.map((m) => ({ m, why: null }))));
    ranked.push(list("Not ranked: no benchmark shared with the others", "r-thin", res.thin.map((m) => ({ m, why: null }))));
    out.push(el("details", { class: "how", id: "r-rank-details" }, el("summary", {}, "Rank the models that stay"),
      ...ranked.filter(Boolean)));
    $("req-out").replaceChildren(...out.filter(Boolean));
  }
  function best(b) {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    return Math.max(...data.results.filter((x) => x.latest && x[flag] && x.benchmark_id === b.id && x.metric === b.primary_metric).map((x) => x.score));
  }
  function fillOptions(id, options, current) {
    const select = $(id);
    const sig = options.map((o) => o.value + "=" + o.label).join("|");
    if (select.dataset.sig !== sig) {
      select.replaceChildren(...options.map((o) => el("option", { value: o.value }, o.label)));
      select.dataset.sig = sig;
    }
    select.value = current;
  }

  // ---- profiles: radar + table (P5.1; D3, D3a, D3c, D5) ---------------
  const systemKey = (r) => `${r.model_id}~${r.effort || ""}~${r.scaffold_id}`;
  const systemIndex = {};
  for (const r of data.results) if (r.latest) systemIndex[systemKey(r)] = r;
  const SERIES = ["--s1", "--s2", "--s3", "--s4"];
  // Radar lines differ by colour, point shape and (from the fifth) a dashed line, so up to
  // RADAR_MAX stay apart without colour alone (Fred, 2026-11-27).
  const RADAR_MAX = 8;
  const SHAPES = ["circle", "triangle", "rect", "rectRot", "star", "crossRot", "rectRounded", "cross"];
  const lineStyle = (i) => ({ color: SERIES[i % SERIES.length], shape: SHAPES[i % SHAPES.length], dash: i >= SERIES.length });
  // the same mark as on the radar, for tables and lists: colour + shape (+ dash)
  function lineIcon(i) {
    const { color, shape, dash } = lineStyle(i);
    const c = `var(${color})`, s = `stroke="${c}" stroke-width="1.8"`, f = `fill="${c}" ${s}`;
    const mark = {
      circle: `<circle cx="12" cy="8" r="3.6" ${f}/>`,
      triangle: `<path d="M12 3.8 16 11.2H8Z" ${f}/>`,
      rect: `<rect x="8.6" y="4.6" width="6.8" height="6.8" ${f}/>`,
      rectRot: `<path d="M12 3.4 16.6 8 12 12.6 7.4 8Z" ${f}/>`,
      star: `<path d="M12 3.6v8.8M8.2 5.8l7.6 4.4M15.8 5.8l-7.6 4.4" ${s} fill="none"/>`,
      crossRot: `<path d="M8.8 4.8l6.4 6.4M15.2 4.8l-6.4 6.4" ${s} fill="none"/>`,
      rectRounded: `<rect x="8.6" y="4.6" width="6.8" height="6.8" rx="2" ${f}/>`,
      cross: `<path d="M12 3.6v8.8M7.6 8h8.8" ${s} fill="none"/>`,
    }[shape];
    const line = `<path d="M1 8h22" stroke="${c}" stroke-width="2"${dash ? ' stroke-dasharray="4 3"' : ""}/>`;
    const span = el("span", { class: "line-icon", "aria-hidden": "true" });
    span.innerHTML = `<svg viewBox="0 0 24 16" width="24" height="16">${line}${mark}</svg>`;
    return span;
  }

  // Families with eligible benchmarks; an axis needs RADAR_MIN, counted once per lineage (D3a).
  const RADAR_MIN = data.meta.radar_min_benchmarks || 1; // landscape/radar.py
  // explore = true: Explore's sections, where the family and benchmark-type filters also apply.
  function familyBenchmarks(explore = false) {
    const out = data.families.filter((f) => f.on_radar !== false).map((f) => {
      const list = directoryOrder.filter((b) => b.family === f.id && eligible(b) && (!explore || benchmarkPasses(b)));
      return { f, list, lineages: new Set(list.map((b) => b.lineage)).size };
    });
    return { axes: out.filter((x) => x.lineages >= RADAR_MIN), off: out.filter((x) => x.lineages < RADAR_MIN) };
  }

  // One system's value per family: mean of score / best tracked score (D5) over the
  // family's eligible benchmarks it has; null when it has none (a gap, never a zero).
  // The key's best latest canonical primary-metric row on one benchmark, or null.
  function bestRow(k, b) {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    return data.results.filter((r) => r.latest && r[flag] && matches(r, k) && r.benchmark_id === b.id && r.metric === b.primary_metric)
      .reduce((a, r) => (!a || r.score > a.score ? r : a), null);
  }
  function profile(key, fams) {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    const rows = data.results.filter((r) => r.latest && r[flag] && matches(r, key));
    return fams.map(({ f, list }) => {
      const parts = [];
      for (const b of list) {
        const mine = rows.filter((r) => r.benchmark_id === b.id && r.metric === b.primary_metric);
        if (!mine.length) continue;
        const x = mine.reduce((a, r) => (r.score > a.score ? r : a));
        // P7c.5: every source's latest score for this same system and setting (D17)
        const same = data.results.filter((r) => r.latest && sameSystemSetting(r, x) && !(state.filters.hideSelf && r.reported_by === "self"));
        const scores = same.map((r) => r.score);
        parts.push({ b, score: x.score, best: best(b), r: x, lo: Math.min(...scores), hi: Math.max(...scores),
          vouched: same.some((r) => r.reported_by !== "self") });
      }
      const mean = (pick) => parts.reduce((a, p) => a + pick(p) / p.best, 0) / parts.length;
      const value = parts.length ? mean((p) => p.score) : null;
      return { family: f, value, n: parts.length, m: list.length, parts,
        lo: parts.length ? mean((p) => p.lo) : null, hi: parts.length ? mean((p) => p.hi) : null, conf: confidence(parts) };
    });
  }
  // P7c.5 (decisions.md): the range recomputes the value with each benchmark's lowest and
  // highest latest score for the same system and setting across sources; never an adjustment.
  const sameSystemSetting = (r, x) => ["benchmark_id", "benchmark_version", "split", "model_id", "effort", "scaffold_id", "metric", "k"]
    .every((f) => (r[f] ?? null) === (x[f] ?? null));
  // high: 2+ benchmarks and at least one maintainer or independent score; low: a single
  // self-reported score; medium otherwise.
  function confidence(parts) {
    if (!parts.length) return null;
    if (parts.length >= 2 && parts.some((p) => p.vouched)) return "high";
    if (parts.length === 1 && !parts[0].vouched) return "low";
    return "medium";
  }
  const pctText = (p) => {
    const [a, b] = [Math.round(p.lo * 100), Math.round(p.hi * 100)];
    return a === b ? `${Math.round(p.value * 100)}%` : `${a}–${b}%`;
  };
  const CONF_TIP = {
    high: "2 or more benchmarks, at least one score from a benchmark maintainer or independent group",
    medium: "neither high nor low: one benchmark with a maintainer or independent score, or several self-reported only",
    low: "a single self-reported score",
  };
  const confWord = (p) => el("span", { class: `conf conf-${p.conf}`, title: `Confidence ${p.conf}: ${CONF_TIP[p.conf]}` }, p.conf);

  function radarCandidates() {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    const allowed = (r) => inPool(r.model_id) && r.latest && r[flag];
    const keyOf = state.level === "model" ? (r) => `model:${r.model_id}` : systemKey;
    return [...new Set(data.results.filter(allowed).map(keyOf))];
  }

  // Every selected model (or system) that passes the filters and has a result in these
  // families: most benchmarks covered first, then the higher mean share, then by name.
  function profileRows(fams) {
    return radarCandidates().map((k) => {
      const p = profile(k, fams).filter((x) => x.value !== null);
      return { k, cov: p.reduce((a, x) => a + x.n, 0), mean: p.reduce((a, x) => a + x.value, 0) / (p.length || 1) };
    }).filter((x) => x.cov).sort((a, b) => b.cov - a.cov || b.mean - a.mean || keyText(a.k).localeCompare(keyText(b.k)));
  }
  // The radar compares a model across task types, so it draws only rows with results on
  // at least 2 of its axes (Fred, 2026-11-27); one result is a dot, shown in the top 5 instead.
  // Ranked for the default pick: in the top 5 on more axes, then more axes, then higher mean.
  function radarPool() {
    const { axes } = familyBenchmarks(true);
    const per = profileRows(axes).map((x) => ({ ...x, p: profile(x.k, axes) }));
    const tops = new Map();
    axes.forEach((_, i) => per.filter((x) => x.p[i].value !== null).sort((a, b) => b.p[i].value - a.p[i].value).slice(0, 5)
      .forEach((x) => tops.set(x.k, (tops.get(x.k) || 0) + 1)));
    const covered = (x) => x.p.filter((v) => v.value !== null).length;
    return per.filter((x) => covered(x) >= 2).map((x) => ({ ...x, axes: covered(x), tops: tops.get(x.k) || 0 }))
      .sort((a, b) => b.tops - a.tops || b.axes - a.axes || b.mean - a.mean || keyText(a.k).localeCompare(keyText(b.k)));
  }
  // The lines on the radar: the user's picks still in the pool, else up to 4 by default (one per model).
  function radarSystems() {
    const pool = radarPool();
    const inPool = new Set(pool.map((x) => x.k));
    const picked = state.radar.filter((k) => inPool.has(k)).slice(0, RADAR_MAX);
    if (picked.length) return picked;
    const byModel = new Map();
    for (const x of pool) if (!byModel.has(modelOfKey(x.k))) byModel.set(modelOfKey(x.k), x.k);
    return [...byModel.values()].slice(0, 4);
  }

  if (window.Chart) window.Chart.defaults.font.family = '"Public Sans", system-ui, sans-serif';
  // Long family names on two lines, so the axis labels are not clipped.
  function wrapLabel(name) {
    if (name.length <= 16) return name;
    const words = name.split(" ");
    let best = [name], diff = Infinity;
    for (let i = 1; i < words.length; i++) {
      const a = words.slice(0, i).join(" "), b = words.slice(i).join(" ");
      if (Math.abs(a.length - b.length) < diff) { diff = Math.abs(a.length - b.length); best = [a, b]; }
    }
    return best;
  }
  // One radar chart: families (P5.1, P5.2) and qualities (P5.8) look and behave alike.
  function radarChart(name, box, labels, series, summaryId, onAxis) {
    const css = getComputedStyle(document.documentElement);
    const color = (v) => css.getPropertyValue(v).trim();
    const canvas = el("canvas", { role: "img", "aria-label": "Radar chart; the table beside it has the same numbers", "aria-describedby": summaryId });
    box.replaceChildren(canvas);
    canvas.dataset.series = JSON.stringify({ labels, series: series.map(({ key, data, coverage, shape, dash }) => ({ key, data, coverage, shape, dash: !!dash })) });
    charts[name] = new window.Chart(canvas, {
      type: "radar",
      data: {
        labels: labels.map(wrapLabel),
        datasets: series.map((s) => ({
          label: s.label, data: s.data, spanGaps: false,
          borderColor: s.color, backgroundColor: "transparent", borderWidth: 2, borderDash: s.dash ? [6, 4] : [],
          pointStyle: s.shape || "circle", pointRadius: 5, pointHoverRadius: 7, pointBorderWidth: 2, pointBorderColor: s.color,
          pointBackgroundColor: s.coverage.map(([n, m]) => (n / m < 0.5 ? color("--bg") : s.color)), // hollow under 50% coverage
        })),
      },
      options: {
        animation: false, maintainAspectRatio: false, layout: { padding: 8 },
        onClick: (evt, _items, chart) => { // P5.6: an axis label opens its details, when the radar has any
          if (!onAxis) return;
          const items = chart.scales.r._pointLabelItems || [];
          const i = items.findIndex((l) => evt.x >= l.left && evt.x <= l.right && evt.y >= l.top && evt.y <= l.bottom);
          if (i >= 0) onAxis(i);
        },
        scales: { r: { min: 0, max: 100, ticks: { stepSize: 25, color: color("--muted"), backdropColor: "transparent", callback: (v) => `${v}%` },
          grid: { color: color("--grid") }, angleLines: { color: color("--grid") },
          pointLabels: { color: color("--ink"), font: { size: 12 } } } },
        plugins: {
          legend: { position: "bottom", labels: { color: color("--ink"), boxWidth: 12, usePointStyle: true } },
          tooltip: { callbacks: { label: (c) => {
            const [n, m] = series[c.datasetIndex].coverage[c.dataIndex];
            const sure = (series[c.datasetIndex].sure || [])[c.dataIndex];
            return sure ? `${c.dataset.label}: ${sure.text} of best · ${n}/${m} benchmarks · ${sure.conf} confidence`
              : `${c.dataset.label}: ${c.raw}% of best · ${n}/${m} benchmarks`;
          } } },
        },
      },
    });
  }

  // P7c.3: at model level a row's cells can take their best scores from different agent
  // harnesses; cells whose harness differs from the row's most used one say which.
  function withHarnessNotes(cells, byModel) {
    if (!byModel) return cells;
    const name = (s) => (s === "unspecified" ? "harness not stated" : scaffolds[s].name);
    const harnesses = (c) => [...new Set((c.parts || []).map((x) => x.r.scaffold_id))].sort();
    const valued = cells.filter((c) => c.value !== null);
    // only when the row's cells (not the benchmarks inside one cell) come from different harnesses
    if (valued.length < 2 || new Set(valued.map((c) => harnesses(c).join("+"))).size < 2) return cells;
    return cells.map((c) => (c.value === null ? c : { ...c, harnessNote: harnesses(c).map(name).join(", ") }));
  }

  // One profile table cell: share of best · n/m, the raw scores behind it on hover and for screen readers.
  function profileCell(p, byModel) {
    if (p.value === null) return el("td", {}, el("span", { class: "muted" }, `— · 0/${p.m}`));
    const via = (x) => (byModel ? `, ${systemText(x.r)}` : "");
    const raw = p.parts.map((x) => `${x.b.name}: ${x.score}${via(x)} (best tracked ${x.best})`).join("; ");
    const mark = disagreeMark(p.parts[0].r.model_id, p.parts.map((x) => x.b.id));
    const harness = p.harnessNote ? el("span", { class: "harness-note", title: "This row's cells come from different agent harnesses, so they do not compare like with like" }, ` via ${p.harnessNote}`) : null;
    return el("td", { class: "nowrap", title: raw, "data-v": String(p.value), "data-n": `${p.n}/${p.m}`,
      "data-lo": String(p.lo), "data-hi": String(p.hi), "data-conf": p.conf },
      `${pctText(p)} · ${p.n}/${p.m} · `, confWord(p), harness, mark ? [" ", mark] : null, el("span", { class: "sr-only" }, ` (${raw})`));
  }
  function radarSeries(keys, axes, labelOf) {
    const css = getComputedStyle(document.documentElement);
    return keys.map((k, i) => {
      const p = profile(k, axes);
      const st = lineStyle(i);
      return { key: k, label: labelOf(k), color: css.getPropertyValue(st.color).trim(), shape: st.shape, dash: st.dash,
        data: p.map((x) => (x.value === null ? null : Math.round(x.value * 1000) / 10)), coverage: p.map((x) => [x.n, x.m]),
        sure: p.map((x) => (x.value === null ? null : { text: pctText(x), conf: x.conf })) };
    });
  }

  // Shared by the system radar (P5.1) and the same-model radar (P5.2).
  const charts = {};
  // keys: on the radar (coloured, shaped); rows: every row of the table (default: keys).
  // sort (optional): { key, dir, onSort } makes the table sortable ("name" or a family id).
  function drawProfiles({ name, box, table, summaryBox = null, keys, rows = keys, labelOf, empty, sort = null }) {
    const { axes, off } = familyBenchmarks(true);
    const withBench = [...axes, ...off.filter((x) => x.list.length)];

    const profiles = keys.map((k) => profile(k, withBench).map((p) => ({ ...p, byModel: isModelKey(k) })));
    let order = rows.map((k) => ({ k, p: withHarnessNotes(profile(k, withBench).map((p) => ({ ...p, byModel: isModelKey(k) })), isModelKey(k)) }));
    let sortKey = null, dir = -1;
    if (sort) {
      // default: the first column with results, best first (Fred, 2026-11-27)
      const firstWith = withBench.find((x, i) => order.some((r) => r.p[i].value !== null));
      sortKey = sort.key === "name" || withBench.some((x) => x.f.id === sort.key) ? sort.key : firstWith ? firstWith.f.id : "name";
      dir = sort.key === sortKey ? sort.dir : sortKey === "name" ? 1 : -1;
      const ci = withBench.findIndex((x) => x.f.id === sortKey);
      order = [...order].sort((a, b) => {
        if (sortKey === "name") return dir * labelOf(a.k).localeCompare(labelOf(b.k));
        const va = a.p[ci].value, vb = b.p[ci].value;
        if (va === null || vb === null) return (va === null) - (vb === null) || labelOf(a.k).localeCompare(labelOf(b.k)); // gaps last
        return dir * (va - vb) || labelOf(a.k).localeCompare(labelOf(b.k));
      });
    }
    const cell = (p) => profileCell(p, p.byModel);
    const summaryId = `${name}-summary`;
    const strongest = keys.map((k, i) => {
      const best = profiles[i].slice(0, axes.length).filter((p) => p.value !== null).sort((a, b) => b.value - a.value)[0];
      return best ? `${labelOf(k)} is strongest on ${best.family.name.toLowerCase()} (${Math.round(best.value * 100)}% of best, ${best.n}/${best.m} benchmarks)` : null;
    }).filter(Boolean);
    const summary = axes.length >= 3 && strongest.length ? el("p", { class: "summary", id: summaryId }, `${strongest.join("; ")}.`) : null;
    const unit = rows.length && isModelKey(rows[0]) ? "model" : "system";
    const sortButton = (key, text, label) => {
      const b = el("button", { type: "button", class: "sort", "data-sort": key, "aria-label": label || `Sort by ${text}` },
        text, sortKey === key ? (dir < 0 ? " ▼" : " ▲") : el("span", { class: "unsorted", "aria-hidden": "true" }, " ⇅"));
      b.addEventListener("click", () => sort.onSort(key, sortKey === key ? -dir : key === "name" ? 1 : -1));
      return b;
    };
    const th = (key, cls, ...kids) => el("th", { scope: "col", class: cls, ...(sort && sortKey === key ? { "aria-sort": dir < 0 ? "descending" : "ascending" } : {}) }, ...kids);
    if (summaryBox) summaryBox.replaceChildren(...(summary ? [summary] : [])); // beside the radar; the table goes below
    table.replaceChildren(...[summaryBox ? null : summary, rows.length
      ? el("table", { class: "profile", id: `${name}-profile` },
        el("caption", {}, `Share of the best tracked score per task type (D5), with how many of its benchmarks each ${unit} has.`
          + (sort ? " Click ⇅ in a column title to sort." : "")),
        el("thead", {}, el("tr", {},
          th("name", "", sort ? sortButton("name", unit === "model" ? "Model" : "System") : unit === "model" ? "Model" : "System"),
          ...withBench.map((x, i) => th(x.f.id, i < axes.length ? "" : "off", swatch(x.f.id), familyButton(x.f), " ", aboutFamily(x.f),
            i < axes.length ? "" : " (not on the radar)", sort ? sortButton(x.f.id, "", `Sort by ${x.f.name}`) : "")))),
        el("tbody", {}, ...order.map(({ k, p }) => {
          const r = keys.indexOf(k);
          return el("tr", { class: r < 0 ? "" : "on-radar", "data-key": k },
            el("th", { scope: "row" }, r < 0 ? el("span", { class: "line-icon none", "aria-hidden": "true" }) : lineIcon(r), " ", labelOf(k)),
            ...p.map(cell));
        })))
      : el("p", { class: "empty" }, empty)].filter(Boolean));

    if (charts[name]) { charts[name].destroy(); delete charts[name]; }
    if (axes.length < 3 || !keys.length || !window.Chart) { box.replaceChildren(); return axes; }
    radarChart(name, box, axes.map((x) => x.f.name), radarSeries(keys, axes, labelOf), summaryId, (i) => openFamily(axes[i].f.id));
    return axes;
  }

  // Beside the radar: every row it can draw (results on 2+ axes), ticked when drawn.
  function renderRadarPick(pool, keys) {
    const unit = state.level === "model" ? "model" : "system";
    const level = el("select", { id: "radar-level", "aria-label": "Compare" },
      el("option", { value: "model" }, "models (best system per benchmark)"),
      el("option", { value: "system" }, "systems (model + effort + agent harness)"));
    level.value = state.level;
    level.addEventListener("change", () => update((s) => { s.level = level.value; s.radar = []; }));
    const box = (x) => {
      const on = keys.includes(x.k);
      const input = el("input", { type: "checkbox", value: x.k, "aria-label": `Show ${keyText(x.k)} on the radar` });
      input.checked = on;
      input.disabled = (!on && keys.length >= RADAR_MAX) || (on && keys.length <= 1);
      input.title = input.disabled ? (on ? "The radar needs at least one line" : `At most ${RADAR_MAX} lines; untick one first`) : "";
      input.addEventListener("change", () => update((s) => {
        s.radar = input.checked ? [...keys, x.k] : keys.filter((k) => k !== x.k);
      }));
      return input;
    };
    $("radar-pick").replaceChildren(
      el("label", { class: "level" }, "Compare ", level),
      pool.length ? el("table", { class: "radar-pick", id: "radar-pick-table" },
        el("caption", {}, `On the radar (up to ${RADAR_MAX}): every ${unit} with results on at least 2 of its task types.`),
        el("thead", {}, el("tr", {},
          el("th", { scope: "col" }, el("span", { class: "sr-only" }, "On the radar")),
          el("th", { scope: "col" }, unit === "model" ? "Model" : "System"),
          el("th", { scope: "col", title: "Task types on the radar with a result" }, "Kinds"),
          el("th", { scope: "col", title: "Task types where it is in the top 5" }, "Top 5 in"))),
        el("tbody", {}, ...pool.map((x) => {
          const r = keys.indexOf(x.k);
          return el("tr", { class: r < 0 ? "" : "on-radar", "data-key": x.k },
            el("td", {}, box(x)),
            el("th", { scope: "row" }, r < 0 ? el("span", { class: "line-icon none", "aria-hidden": "true" }) : lineIcon(r), " ", keyText(x.k)),
            el("td", { class: "num" }, String(x.axes)),
            el("td", { class: "num" }, String(x.tops)));
        })))
        : el("p", { class: "empty" }, `No selected ${unit} has results on 2 or more task types yet, so the radar has nothing to compare. The top 5 and the table below show every result.`));
  }

  // Top 5 per task type: one small bar chart per family with results (Fred, 2026-11-27).
  function renderTopFive(fams, rows, keys) {
    const per = rows.map((k) => ({ k, p: profile(k, fams) }));
    const lists = fams.map((x, i) => ({ x, top: per.filter((r) => r.p[i].value !== null).sort((a, b) => b.p[i].value - a.p[i].value
      || keyText(a.k).localeCompare(keyText(b.k))).slice(0, 5).map((r) => ({ k: r.k, v: r.p[i] })), n: per.filter((r) => r.p[i].value !== null).length }))
      .filter((l) => l.top.length);
    const count = new Map();
    for (const l of lists) for (const r of l.top) count.set(r.k, (count.get(r.k) || 0) + 1);
    const also = (k, here) => lists.filter((l) => l.x !== here && l.top.some((r) => r.k === k)).map((l) => l.x.f.name);
    $("top5").replaceChildren(...(lists.length ? lists.map((l) => el("figure", { class: "top5", "data-fam": l.x.f.id },
      el("figcaption", {}, swatch(l.x.f.id), familyButton(l.x.f), el("span", { class: "muted" }, ` ${l.n} ${l.n === 1 ? "result" : "with results"}`)),
      el("ol", {}, ...l.top.map((r, rank) => {
        const pct = Math.round(r.v.value * 100);
        const others = also(r.k, l.x);
        const ri = keys.indexOf(r.k);
        const mark = disagreeMark(modelOfKey(r.k), r.v.parts.map((x) => x.b.id));
        // Fred, 2026-11-28: readable at a glance: rank, full name, value; bar; then the details
        return el("li", { "data-key": r.k, "data-lo": String(r.v.lo), "data-hi": String(r.v.hi), "data-conf": r.v.conf,
          title: `${keyText(r.k)}: ${pctText(r.v)} of the best tracked score, ${r.v.n}/${r.v.m} benchmarks, ${r.v.conf} confidence` },
          el("span", { class: "t5-rank", "aria-hidden": "true" }, String(rank + 1)),
          el("span", { class: "t5-name" }, ri < 0 ? "" : lineIcon(ri), el("span", { class: "t5-label" }, keyText(r.k))),
          el("span", { class: "t5-val" }, pctText(r.v)),
          el("span", { class: "t5-bar", "aria-hidden": "true" }, el("span", { style: `width: ${Math.max(pct, 1)}%` })),
          el("span", { class: "t5-meta" },
            `${r.v.n} of ${r.v.m} benchmark${r.v.m === 1 ? "" : "s"} · `, confWord(r.v), " confidence",
            others.length ? el("span", { class: "t5-also", title: `Also in the top 5 for ${others.join(", ")}` }, ` · also top 5 in ${others.join(", ")}`) : "",
            mark ? [" ", mark] : null));
      })))) : [el("p", { class: "empty" }, "No selected model has results that pass your filters.")]));
    return count;
  }

  function renderProfiles() {
    const { axes, off } = familyBenchmarks(true);
    const fams = [...axes, ...off.filter((x) => x.list.length)];
    const pool = radarPool();
    const keys = radarSystems();
    const rows = profileRows(fams).map((x) => x.k);

    renderRadarPick(pool, keys);
    drawProfiles({ name: "main", box: $("radar-box"), table: $("profile-table"), summaryBox: $("profile-summary"), keys, rows,
      labelOf: keyText, empty: "No selected model has results on an active benchmark.",
      sort: { ...state.profSort, onSort: (key, dir) => update((s) => (s.profSort = { key, dir })) } });
    renderTopFive(fams, rows, keys);
    // what the radar shows out of what is selected, and which selected models have nothing to draw
    const unit = state.level === "model" ? "model" : "system";
    const withRows = new Set(rows.map(modelOfKey));
    const scored = new Set(data.results.map((r) => r.model_id));
    const missing = data.models.filter((m) => inPool(m.id) && !withRows.has(m.id));
    const names = (list) => (list.length <= 6 ? list.join(", ") : `${list.slice(0, 5).join(", ")} and ${list.length - 5} more`);
    const none = missing.filter((m) => !scored.has(m.id)).map((m) => m.name);
    const hidden = missing.filter((m) => scored.has(m.id)).map((m) => m.name);
    const notListed = (list, why) => (list.length ? ` Not listed, ${why}: ${names(list)}.` : "");
    const plural = (n) => `${n} ${unit}${n === 1 ? "" : "s"}`;
    $("radar-status").replaceChildren(...(rows.length ? [
      el("b", {}, `On the radar: ${keys.length} of ${plural(pool.length)} with results on 2 or more task types.`),
      ` Tick up to ${RADAR_MAX} in the table beside it; each line has its own colour and point shape. `,
      `Below: the five best per task type, then all ${plural(rows.length)} with results in one table.`,
      notListed(none, "no accepted result yet"), notListed(hidden, "your filters leave no result")]
      : []));
    $("radar-level-note").replaceChildren(...(state.level === "model"
      ? [el("p", { class: "note" }, "Model level: each benchmark uses the model's best system, so the agent harness and effort setting can differ from one axis to the next (", el("a", { href: "why.html#scaffold" }, "why that matters"), "). Switch to systems to compare like with like.")]
      : []));

    const offList = off.filter((x) => x.list.length).map((x) => el("li", {}, `${x.f.name} (${x.list.length} active benchmark${x.list.length === 1 ? "" : "s"})`));
    // why a ticked family has no axis: say exactly which reason applies (an unticked family is simply left out)
    const ticked = (f) => !state.filters.families.size || state.filters.families.has(f.id);
    const tracked = (f) => directoryOrder.filter((b) => b.family === f.id && eligible(b)).length;
    const why = { none: [], tags: [], design: [] };
    for (const x of off.filter((y) => !y.list.length && ticked(y.f))) (tracked(x.f) ? why.tags : why.none).push(x.f.name);
    for (const f of data.families) if (f.on_radar === false && ticked(f)) why.design.push(f.name);
    const shownFams = axes.length + offList.length;
    $("radar-off").replaceChildren(...[
      axes.length < 3 ? el("p", { id: "radar-needs" }, axes.length
        ? `The radar needs at least 3 task types with a benchmark; your filters leave ${axes.length}, so only the table is shown.`
        : "No ticked task type has a benchmark that passes your filters.") : null,
      offList.length ? el("div", { id: "radar-not-yet" }, "Not yet on the radar:", el("ul", {}, ...offList)) : null,
      why.none.length ? el("p", { id: "radar-no-bench" }, `Ticked but no benchmark tracked yet, so no axis: ${why.none.join(", ")}.`) : null,
      why.tags.length ? el("p", { id: "radar-tags" }, `Ticked, but none of their benchmarks passes your other filters: ${why.tags.join(", ")}.`) : null,
      why.design.length ? el("p", {}, `Never drawn on the radar: ${why.design.join(", ")} (a baseline with no work inside a repository).`) : null,
      shownFams && axes.length >= 3 ? el("p", { class: "muted" }, `The radar's axes are the ${axes.length} ticked task type${axes.length === 1 ? "" : "s"} with at least one benchmark (D3a).`) : null].filter(Boolean));
    renderQualities();
    renderModelView();
    renderDrill();
  }

  // ---- qualities radar (P5.8, D3f) ---------------------------------------
  const QUALITIES = [["reliability", "Reliability"], ["code_quality", "Code quality"], ["integrity", "Integrity"], ["efficiency", "Efficiency"]];
  // A system's value per quality: mean over eligible benchmarks of value / best tracked
  // value (D5) for the metrics the benchmark maps to that quality; efficiency uses cost
  // per task (reported, else estimated) as best / value, since lower is better.
  function taskCost(r) {
    if (r.cost_per_task !== undefined) return r.cost_per_task;
    if (r.tokens_in_per_task === undefined || r.tokens_out_per_task === undefined) return null;
    const api = apiPrice(models[r.model_id]);
    return api ? (r.tokens_in_per_task * api.price.per_mtok_in + r.tokens_out_per_task * api.price.per_mtok_out) / 1e6 : null;
  }
  function qualityProfiles(keys) {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    const rows = data.results.filter((r) => r.latest && (r[flag] || qualityOf(r)) && eligible(benchmarks[r.benchmark_id]) && benchmarkPasses(benchmarks[r.benchmark_id]))
      .filter((r) => !(state.filters.hideSelf && r.reported_by === "self"));
    const cells = {}; // quality -> setting -> { best, mine: {key: value} }
    const put = (q, setting, key, v, lowerIsBetter) => {
      const c = ((cells[q] = cells[q] || {})[setting] = cells[q][setting] || { best: null, mine: {}, lower: lowerIsBetter });
      c.best = c.best === null ? v : lowerIsBetter ? Math.min(c.best, v) : Math.max(c.best, v);
      const k = key;
      c.mine[k] = c.mine[k] === undefined ? v : lowerIsBetter ? Math.min(c.mine[k], v) : Math.max(c.mine[k], v);
    };
    for (const r of rows) {
      const b = benchmarks[r.benchmark_id];
      const q = qualityOf(r);
      for (const k of [systemKey(r), `model:${r.model_id}`]) {
        if (q && q !== "efficiency") put(q, `${b.id}|${r.metric}|${r.k || ""}`, k, r.score, false);
        if (!q && r.metric === b.primary_metric) {
          const cost = taskCost(r);
          if (cost !== null && cost > 0) put("efficiency", b.id, k, cost, true);
        }
      }
    }
    return keys.map((k) => QUALITIES.map(([q, label]) => {
      const settings = Object.values(cells[q] || {});
      const mine = settings.filter((c) => c.mine[k] !== undefined);
      const shares = mine.map((c) => (c.lower ? c.best / c.mine[k] : c.mine[k] / c.best));
      return { q, label, value: shares.length ? shares.reduce((a, b) => a + b, 0) / shares.length : null, n: mine.length, m: settings.length };
    }));
  }

  function renderQualities() {
    const { axes, off } = familyBenchmarks(true);
    const keys = radarSystems([...axes, ...off.filter((x) => x.list.length)]);
    const profs = qualityProfiles(keys);
    const withData = QUALITIES.filter((_, j) => profs.some((p) => p[j].value !== null)).length;
    $("qual-wrap").hidden = withData === 0; // nothing measured yet for these models: hide it (Fred, 2026-11-27)
    if (charts.qual) { charts.qual.destroy(); delete charts.qual; }
    const box = $("qual-box");
    const cell = (p) => (p.value === null ? el("td", {}, el("span", { class: "muted" }, `— · 0/${p.m}`))
      : el("td", { class: "nowrap" }, `${Math.round(p.value * 100)}% · ${p.n}/${p.m}`));
    const strongest = keys.map((k, i) => {
      const top = profs[i].filter((p) => p.value !== null).sort((a, b) => b.value - a.value)[0];
      return top ? `${keyText(k)} is strongest on ${top.label.toLowerCase()} (${Math.round(top.value * 100)}% of best)` : null;
    }).filter(Boolean);
    $("qual-side").replaceChildren(...[
      withData >= 3 && strongest.length ? el("p", { class: "summary", id: "qual-summary" }, `${strongest.join("; ")}.`) : null,
      keys.length && withData ? el("table", { class: "profile", id: "qual-table" },
        el("caption", {}, "Share of the best tracked value per quality (D3f); efficiency is best cost ÷ this system's cost."),
        el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "System"), ...QUALITIES.map(([, l]) => el("th", { scope: "col" }, l)))),
        el("tbody", {}, ...keys.map((k, i) => el("tr", {},
          el("th", { scope: "row" }, el("span", { class: "key", style: `--c: var(${SERIES[i]})`, "aria-hidden": "true" }), " ", keyText(k)),
          ...profs[i].map(cell))))) : null,
      withData < 3 ? el("p", { class: "note", id: "qual-needs" }, withData
        ? `Only ${withData} of the 4 qualities have data for these systems; the radar needs at least 3.`
        : "No quality data yet: no source reports reliability (worst@k, pass^k), code quality, integrity or cost per task for these systems.") : null,
    ].filter(Boolean));
    if (withData < 3 || !keys.length || !window.Chart) { box.replaceChildren(); return; }
    const css = getComputedStyle(document.documentElement);
    const series = keys.map((k, i) => ({ key: k, label: keyText(k), color: css.getPropertyValue(SERIES[i]).trim(),
      data: profs[i].map((p) => (p.value === null ? null : Math.round(p.value * 1000) / 10)), coverage: profs[i].map((p) => [p.n, p.m || 1]) }));
    radarChart("qual", box, QUALITIES.map(([, l]) => l), series, "qual-summary", null);
  }

  // ---- family drill-down (P5.6, D3d) ------------------------------------
  function openFamily(id) {
    update((s) => (s.fd = id));
    $("drill").scrollIntoView({ block: "start" });
  }
  // P7.6: every family view links to its section on the families page
  const aboutFamily = (f, text = "about") =>
    el("a", { class: "about-fam", href: `families.html#${f.id}`, title: `About ${f.name}: what the agent must do and why it is a separate task type` }, text);
  function familyButton(f) {
    const b = el("button", { type: "button", class: "link fam", title: `Show ${f.name}: its benchmarks and raw scores` }, f.name);
    b.addEventListener("click", () => openFamily(f.id));
    return b;
  }
  function whyNot(b) {
    if ((b.succeeded_by || []).length) return `older version: ${b.succeeded_by.map((id) => benchmarks[id] ? benchmarks[id].name : id).join(", ")} replaces it`;
    if (b.status !== "active") return b.status;
    return "";
  }

  function renderDrill() {
    const box = $("drill");
    fillOptions("drill-family", [{ value: "", label: "choose a task type" },
      ...data.families.map((f) => ({ value: f.id, label: f.name }))], state.fd);
    if (!state.fd) { box.replaceChildren(); return; }
    const f = families[state.fd];
    const { axes, off } = familyBenchmarks(true);
    const keys = radarSystems([...axes, ...off.filter((x) => x.list.length)]);
    const all = directoryOrder.filter((b) => b.family === f.id);
    const counted = all.filter((b) => eligible(b) && benchmarkPasses(b));
    const cellRow = bestRow;
    const head = el("tr", {}, el("th", { scope: "col" }, "Benchmark"),
      ...keys.map((k, i) => el("th", { scope: "col" }, el("span", { class: "key", style: `--c: var(${SERIES[i]})`, "aria-hidden": "true" }), " ", keyText(k))),
      el("th", { scope: "col" }, "Best tracked"));
    const rows = all.map((b) => {
      const why = whyNot(b) || (benchmarkPasses(b) ? "" : "hidden by your filters");
      const top = eligible(b) ? best(b) : null;
      return el("tr", { class: why ? "greyed" : "" },
        el("th", { scope: "row" }, b.name, el("span", { class: "muted" }, ` ${b.version !== "unversioned" ? b.version + ", " : ""}${metricName(b.primary_metric)}`),
          why ? el("span", { class: "why" }, ` (${why}; not counted in its value)`) : null),
        ...keys.map((k) => {
          const r = cellRow(k, b);
          if (!r) return el("td", {}, el("span", { class: "muted" }, "—"));
          const ci = r.ci_low !== undefined && r.ci_high !== undefined ? ` ${r.ci_low}–${r.ci_high}` : "";
          const share = top ? ` (${Math.round((r.score / top) * 100)}%)` : "";
          return el("td", { class: "nowrap" }, `${r.score}${share}`, ci ? el("span", { class: "muted" }, ci) : null,
            r.reported_by === "self" ? el("span", { class: "tag" }, " self-reported") : null);
        }),
        el("td", { class: "nowrap" }, top === null || !isFinite(top) ? "—" : String(top)));
    });
    const values = keys.map((k) => profile(k, [{ f, list: counted }])[0]);
    const foot = [
      el("tr", {}, el("th", { scope: "row" }, "Coverage"), ...values.map((v) => el("td", {}, `${v.n}/${v.m} benchmarks`)), el("td", {}, "")),
      el("tr", { class: "value" }, el("th", { scope: "row" }, "Value for this task type (mean share of best, D5)"),
        ...values.map((v) => el("td", {}, v.value === null ? "—" : `${Math.round(v.value * 100)}% of best`)), el("td", {}, "")),
    ];
    const close = el("button", { type: "button" }, "Close");
    close.addEventListener("click", () => update((s) => (s.fd = "")));
    box.replaceChildren(...[
      el("div", { class: "drill-head" }, el("h4", {}, swatch(f.id), f.name), close),
      el("p", { class: "lead" }, f.description, " ", aboutFamily(f, "About this task type")),
      keys.length
        ? el("div", { class: "table-x" }, el("table", { class: "profile", id: "drill-table" },
          el("caption", {}, "Raw scores (share of the best tracked score); the value is the mean of the shares over the benchmarks each system has."),
          el("thead", {}, head), el("tbody", {}, ...rows), el("tfoot", {}, ...foot)))
        : el("p", { class: "empty" }, "No selected system has results here."),
      all.length ? null : el("p", { class: "empty" }, "No benchmark for this task type yet.")].filter(Boolean));
  }

  // ---- same model, different harnesses (P5.2, D1) -----------------------
  const harnessLabel = (k) => {
    const r = systemIndex[k];
    return [scaffoldName(r), r.effort].filter(Boolean).join(", ");
  };
  // Systems per model that have an eligible primary-metric canonical result.
  function modelSystems() {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    const out = {};
    for (const r of data.results) {
      const b = benchmarks[r.benchmark_id];
      if (!r.latest || !r[flag] || !eligible(b) || r.metric !== b.primary_metric) continue;
      (out[r.model_id] = out[r.model_id] || new Set()).add(systemKey(r));
    }
    return Object.fromEntries(Object.entries(out).filter(([, v]) => v.size >= 2).map(([m, v]) => [m, [...v]]));
  }
  function coverageOf(k) {
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    return new Set(data.results.filter((r) => r.latest && r[flag] && systemKey(r) === k && eligible(benchmarks[r.benchmark_id])).map((r) => r.benchmark_id)).size;
  }
  function modelViewChoice() {
    const per = modelSystems();
    const ids = Object.keys(per);
    if (!ids.length) return { model: "", keys: [], per };
    const selected = ids.filter(inPool);
    const pool = selected.length ? selected : ids;
    const model = per[state.hm] ? state.hm
      : pool.sort((a, b) => per[b].length - per[a].length || models[a].name.localeCompare(models[b].name))[0];
    const mine = per[model];
    const chosen = state.hs.filter((k) => mine.includes(k));
    const keys = chosen.length ? chosen.slice(0, 4)
      : mine.slice().sort((a, b) => coverageOf(b) - coverageOf(a) || harnessLabel(a).localeCompare(harnessLabel(b))).slice(0, 4);
    return { model, keys, per };
  }

  function renderModelView() {
    const { model, keys, per } = modelViewChoice();
    const menu = $("hm");
    const ids = Object.keys(per).sort((a, b) => models[a].name.localeCompare(models[b].name));
    menu.replaceChildren(...ids.map((m) => el("option", { value: m }, `${models[m].name} (${per[m].length} systems)`)));
    menu.value = model;
    $("hs").replaceChildren(...(model ? per[model] : []).slice().sort((a, b) => harnessLabel(a).localeCompare(harnessLabel(b))).map((k) => {
      const box = el("input", { type: "checkbox", value: k });
      box.checked = keys.includes(k);
      box.disabled = !box.checked && keys.length >= 4;
      box.addEventListener("change", () => update((s) => {
        const next = new Set(keys);
        if (box.checked) next.add(k); else next.delete(k);
        s.hm = model;
        s.hs = [...next];
      }));
      return el("label", {}, box, harnessLabel(k));
    }));
    const axes = drawProfiles({ name: "model", box: $("model-radar-box"), table: $("model-profile-table"), keys,
      labelOf: harnessLabel, empty: "No model has results from two or more systems yet." });
    $("model-needs").textContent = axes.length < 3 ? "No radar yet (see above); the tables show the same comparison in numbers." : "";

    // raw scores: the harness effect in points, even without a radar
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    const cells = {};
    for (const r of data.results) {
      const b = benchmarks[r.benchmark_id];
      if (!r.latest || !r[flag] || !eligible(b) || r.metric !== b.primary_metric || !keys.includes(systemKey(r))) continue;
      const id = `${systemKey(r)}|${b.id}`;
      if (!cells[id] || r.score > cells[id].score) cells[id] = r;
    }
    const benches = directoryOrder.filter((b) => keys.some((k) => cells[`${k}|${b.id}`]));
    const spread = (b) => {
      const v = keys.map((k) => cells[`${k}|${b.id}`]).filter(Boolean).map((r) => r.score);
      return v.length >= 2 ? String(Math.round((Math.max(...v) - Math.min(...v)) * 100) / 100) : "—";
    };
    $("model-raw").replaceChildren(keys.length && benches.length
      ? el("table", { class: "profile", id: "model-raw-table" },
        el("caption", { class: "sr-only" }, "Raw scores per benchmark, with the spread between systems"),
        el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "System"), ...benches.map((b) => el("th", { scope: "col" }, swatch(b.family), b.name)))),
        el("tbody", {},
          ...keys.map((k, i) => el("tr", {},
            el("th", { scope: "row" }, el("span", { class: "key", style: `--c: var(${SERIES[i]})`, "aria-hidden": "true" }), " ", harnessLabel(k)),
            ...benches.map((b) => {
              const r = cells[`${k}|${b.id}`];
              return r ? el("td", { class: "nowrap", title: `${whoText(r)}, ${host(r.source_url)}, ${r.date_reported}` }, String(r.score))
                : el("td", {}, el("span", { class: "muted" }, "—"));
            }))),
          el("tr", { class: "spread" }, el("th", { scope: "row" }, "Spread (points)"), ...benches.map((b) => el("td", {}, spread(b))))))
      : null);
  }

  // ---- who reported what (P5.3; D1, D2, D4, D17) ------------------------
  // Grouped by model: every source's latest row, the harness named on each, and
  // rows that are the same system (D1) bracketed with their D17 gap.
  const SOURCE_TYPE_LABEL = { leaderboard: "leaderboard", paper: "paper", aggregator: "aggregator", "model-card": "model card", blog: "blog post" };
  const settingKey = (r) => [systemKey(r), r.benchmark_version, r.split || "", r.metric, r.k || ""].join("|");
  function whoPairs() {
    const pairs = {};
    for (const r of data.results) {
      if (!r.latest || qualityOf(r)) continue;
      const id = `${r.benchmark_id}|${r.model_id}`;
      (pairs[id] = pairs[id] || new Set()).add(r.source_url);
    }
    return Object.entries(pairs).filter(([, v]) => v.size >= 2).map(([id, v]) => {
      const [b, m] = id.split("|");
      return { b, m, n: v.size };
    }).sort((x, y) => y.n - x.n || benchmarks[x.b].name.localeCompare(benchmarks[y.b].name) || models[x.m].name.localeCompare(models[y.m].name));
  }

  function renderWho() {
    const pairs = whoPairs();
    const out = $("who-body");
    if (!pairs.length) {
      $("who-b").replaceChildren(); $("who-m").replaceChildren();
      out.replaceChildren(el("p", { class: "empty" }, "No benchmark has the same model from two sources yet."));
      return;
    }
    const b = pairs.some((p) => p.b === state.db) ? state.db : pairs[0].b;
    const forB = pairs.filter((p) => p.b === b);
    const m = forB.some((p) => p.m === state.dm) ? state.dm : forB[0].m;
    const benchIds = [...new Set(pairs.map((p) => p.b))].sort((x, y) => benchmarks[x].name.localeCompare(benchmarks[y].name));
    fillOptions("who-b", benchIds.map((id) => ({ value: id, label: benchmarks[id].name })), b);
    fillOptions("who-m", forB.slice().sort((x, y) => models[x.m].name.localeCompare(models[y.m].name))
      .map((p) => ({ value: p.m, label: `${models[p.m].name} (${p.n} sources)` })), m);

    const all = data.results.filter((r) => r.benchmark_id === b && r.model_id === m && !qualityOf(r));
    const latest = all.filter((r) => r.latest).sort((x, y) => y.score - x.score);
    const earlier = all.filter((r) => !r.latest).sort((x, y) => y.date_reported.localeCompare(x.date_reported));
    // same-system groups (identical system and setting, more than one source)
    const groups = {};
    for (const r of latest) (groups[settingKey(r)] = groups[settingKey(r)] || []).push(r);
    const multi = Object.values(groups).filter((g) => g.length > 1);
    const letter = new Map(multi.map((g, i) => [settingKey(g[0]), String.fromCharCode(65 + i)]));
    const systems = new Set(latest.map(systemKey)).size;
    const lo = Math.min(...latest.map((r) => r.score)), hi = Math.max(...latest.map((r) => r.score));

    const row = (r, old) => {
      const g = letter.get(settingKey(r));
      return el("tr", { class: old ? "earlier" : "" },
        el("td", { class: "grp" }, g ? el("span", { class: "badge", title: "same system as the other rows with this letter" }, g) : ""),
        scoreCell(r),
        el("td", { class: "nowrap", "data-label": "Reported by" }, whoText(r),
          g && r.canonical ? el("span", { class: "canon" }, " canonical") : null),
        el("td", { class: "nowrap", "data-label": "Source type" }, SOURCE_TYPE_LABEL[r.source_type] || r.source_type),
        el("td", { "data-label": "Agent harness" }, scaffoldName(r)),
        el("td", { "data-label": "Effort" }, r.effort || el("span", { class: "muted" }, "not stated")),
        el("td", { "data-label": "Split" }, r.split || el("span", { class: "muted" }, "—")),
        el("td", { class: "nowrap", "data-label": "Date" }, r.date_reported),
        el("td", { "data-label": "Source" }, el("a", { href: r.source_url }, host(r.source_url))));
    };
    const head = el("tr", {}, ...["", "Score (%)", "Reported by", "Source type", "Agent harness", "Effort", "Split", "Date", "Source"]
      .map((h) => el("th", { scope: "col" }, h)));
    const notes = multi.map((g) => {
      const gap = Math.round((Math.max(...g.map((r) => r.score)) - Math.min(...g.map((r) => r.score))) * 100) / 100;
      const canon = g.find((r) => r.canonical);
      return el("li", {}, el("span", { class: "badge" }, letter.get(settingKey(g[0]))), ` Same system from ${g.length} sources: `,
        gap > 0.05 ? `they differ by ${gap} points` : "they agree (within 0.05 points)",
        canon ? `; the canonical row is ${host(canon.source_url)} (${canon.reported_by === "self" ? "self-reported" : canon.reported_by}, D17).` : ".");
    });
    out.replaceChildren(...[
      el("p", { class: "count", id: "who-summary" },
        `${models[m].name} on ${benchmarks[b].name}: ${latest.length} result${latest.length === 1 ? "" : "s"} from ${new Set(latest.map((r) => r.source_url)).size} sources, `,
        `${systems} different system${systems === 1 ? "" : "s"}, scores from ${lo} to ${hi}.`),
      el("div", { class: "table-scroll" }, el("table", { id: "who-table" },
        el("caption", {}, "Each source's latest result, highest first."),
        el("thead", {}, head),
        el("tbody", {}, ...latest.map((r) => row(r, false)),
          ...(earlier.length ? [el("tr", { class: "earlier-h" }, el("td", { colspan: "9" }, "Earlier results (history, D4)")), ...earlier.map((r) => row(r, true))] : [])))),
      notes.length ? el("ul", { class: "plain", id: "who-groups" }, ...notes) : null,
      el("p", { class: "note" }, "Rows with a different agent harness or effort are different systems (D1); their gap is not a disagreement but a different setup.")].filter(Boolean));
  }

  // ---- trends (P5.4, D4): best score so far, by report date ------------
  const DAY = 86400000;
  const ts = (iso) => Date.parse(iso + "T00:00:00Z");
  const monthLabel = (t) => new Date(t).toLocaleDateString("en-GB", { month: "short", year: "numeric", timeZone: "UTC" });
  // Rows that set a new best on the primary metric, in report-date order. All
  // dated rows count, including older ones from a source (D4).
  function records(b) {
    const rows = data.results
      .filter((r) => r.benchmark_id === b.id && r.metric === b.primary_metric && !qualityOf(r) && inPool(r.model_id))
      .filter((r) => !(state.filters.hideSelf && r.reported_by === "self"))
      .sort((x, y) => x.date_reported.localeCompare(y.date_reported) || y.score - x.score);
    const out = [];
    for (const r of rows) if (!out.length || r.score > out[out.length - 1].score) out.push(r);
    return out;
  }

  function renderTrends() {
    const css = getComputedStyle(document.documentElement);
    const color = (v) => css.getPropertyValue(v).trim();
    const end = ts(data.meta.as_of);
    for (const k of Object.keys(charts)) if (k.startsWith("trend-")) { charts[k].destroy(); delete charts[k]; }
    const shown = directoryOrder.filter((b) => benchmarkPasses(b) && records(b).length);
    $("trends").replaceChildren(...(shown.length ? shown.map((b) => {
      const rec = records(b);
      const retired = b.status !== "active";
      const dates = new Set(rec.map((r) => r.date_reported)).size;
      const first = rec[0], latest = rec[rec.length - 1];
      const when = (r) => monthLabel(ts(r.date_reported));
      const sumText = rec.length >= 2
        ? `Best score rose from ${first.score} (${when(first)}) to ${latest.score} (${when(latest)}) in ${rec.length} records; latest record ${latest.reported_by === "self" ? "self-reported" : `by the ${latest.reported_by}`}.`
        : `Best score so far: ${first.score} (${when(first)}), ${systemText(first)}, ${first.reported_by === "self" ? "self-reported" : first.reported_by}.`;
      const summary = el("p", { class: "summary", id: `trend-sum-${b.id}` }, sumText);
      const canvas = el("canvas", { role: "img", "aria-label": `Best score so far on ${b.name}; the numbers are in the table below`, "aria-describedby": `trend-sum-${b.id}` });
      canvas.dataset.records = JSON.stringify(rec.map((r) => ({ date: r.date_reported, score: r.score, self: r.reported_by === "self" })));
      const table = el("details", { class: "numbers", ...(state.noCharts ? { open: "" } : {}) }, el("summary", {}, "Show the numbers"),
        el("div", { class: "table-x" }, el("table", { class: "profile" },
          el("thead", {}, el("tr", {}, ...["Date", "Best so far", "System", "Reported by", "Source"].map((h) => el("th", { scope: "col" }, h)))),
          el("tbody", {}, ...rec.map((r) => el("tr", {},
            el("td", { class: "nowrap" }, r.date_reported), el("td", {}, String(r.score)), el("td", {}, systemText(r)),
            el("td", {}, whoText(r)),
            el("td", {}, el("a", { href: r.source_url }, host(r.source_url)))))))));
      const card = el("figure", { class: "trend", id: `trend-${b.id}` },
        el("figcaption", {}, swatch(b.family), b.name, retired ? el("span", { class: "tag" }, ` ${b.status}`) : null),
        summary,
        el("div", { class: "trend-box" }, canvas),
        dates < 2 ? el("p", { class: "note one-date" }, "One date so far.",
          rec.some((r) => r.date_reported === r.date_fetched) ? " The source gives no date, so the point sits at the day it was fetched." : "") : null,
        table);
      const points = rec.map((r) => ({ x: ts(r.date_reported), y: r.score, r }));
      const last = points[points.length - 1];
      const line = [...points, ...(end > last.x ? [{ x: end, y: last.y, tail: true }] : [])];
      card._draw = () => {
        charts[`trend-${b.id}`] = new window.Chart(canvas, {
          type: "line",
          data: { datasets: [{
            data: line, stepped: "before", borderColor: color("--bar"), borderWidth: 2, borderDash: retired ? [6, 4] : [],
            pointRadius: line.map((p) => (p.tail ? 0 : 4)), pointHoverRadius: line.map((p) => (p.tail ? 0 : 6)),
            pointBorderColor: color("--bar"), pointBorderWidth: 2,
            pointBackgroundColor: line.map((p) => (p.r && p.r.reported_by === "self" ? color("--bg") : color("--bar"))),
          }] },
          options: {
            animation: false, maintainAspectRatio: false, parsing: false,
            scales: {
              x: { type: "linear", min: Math.min(points[0].x, end) - 15 * DAY, max: end + 15 * DAY,
                ticks: { color: color("--muted"), maxTicksLimit: 4, callback: (v) => monthLabel(v) }, grid: { color: color("--grid") } },
              y: { min: 0, max: 100, ticks: { color: color("--muted"), stepSize: 25, callback: (v) => `${v}%` }, grid: { color: color("--grid") } },
            },
            plugins: {
              legend: { display: false },
              tooltip: { filter: (c) => !c.raw.tail, callbacks: {
                title: (items) => items[0].raw.r.date_reported,
                label: (c) => {
                  const r = c.raw.r;
                  return `${r.score}%: ${systemText(r)}, ${whoText(r)}, ${host(r.source_url)}`;
                },
              } },
            },
          },
        });
      };
      return card;
    }) : [el("p", { class: "empty" }, "No benchmark matches these filters.")]));
    if (window.Chart) for (const card of $("trends").children) if (card._draw) card._draw();
  }

  // ---- cost and quality (P5.7, D14) -------------------------------------
  // Points are models: quality = their best system's family value (D5); cost from
  // reported $/task, an estimate from tokens x price, or the cheapest access tier.
  const cqBasis = () => state.cq || (families["issue-resolution"] ? "issue-resolution" : data.families[0].id);
  function modelQuality(m, basis) {
    const fams = basis === "mean" ? data.families.filter((f) => f.on_radar !== false) : [families[basis]];
    const keys = [...new Set(data.results.filter((r) => r.latest && r.model_id === m.id).map(systemKey))];
    let bestKey = null, bestVal = null;
    for (const k of keys) {
      const vals = fams.map((f) => profile(k, [{ f, list: directoryOrder.filter((b) => b.family === f.id && eligible(b) && benchmarkPasses(b)) }])[0].value)
        .filter((v) => v !== null);
      if (!vals.length) continue;
      const v = vals.reduce((a, b) => a + b, 0) / vals.length;
      if (bestVal === null || v > bestVal) { bestVal = v; bestKey = k; }
    }
    return bestKey ? { value: bestVal, key: bestKey } : null;
  }
  function apiPrice(m) {
    const apis = (accessOf[m.id] || []).filter((a) => a.type === "api" && a.price && a.price.per_mtok_in !== undefined && a.price.per_mtok_out !== undefined)
      .sort((a, b) => (a.data_region ? 1 : 0) - (b.data_region ? 1 : 0));
    return apis[0] || null;
  }
  function dollarsPerTask(m) { // reported first (D14), else an estimate from tokens x price
    const rows = data.results.filter((r) => r.latest && r.model_id === m.id);
    const reported = rows.filter((r) => r.cost_per_task !== undefined).map((r) => r.cost_per_task);
    if (reported.length) return { cost: Math.min(...reported), estimate: false };
    const api = apiPrice(m);
    const tok = rows.filter((r) => r.tokens_in_per_task !== undefined && r.tokens_out_per_task !== undefined);
    if (!api || !tok.length) return null;
    const est = Math.min(...tok.map((r) => (r.tokens_in_per_task * api.price.per_mtok_in + r.tokens_out_per_task * api.price.per_mtok_out) / 1e6));
    return { cost: Math.round(est * 10000) / 10000, estimate: true, via: api.id };
  }
  // local = false skips running it yourself (P7b.5: "as a service"); via names the access option.
  function cheapestTier(m, local = true) {
    const options = accessOf[m.id] || [];
    const have = state.req.have;
    if (local && (m.open_weights || options.some((a) => a.type === "local"))) return { rank: 0, label: "Local (free)" };
    const had = options.find((a) => a.type !== "local" && (have.has(a.id) || (a.type === "api" && have.has(`api:${a.provider}`))));
    if (had) return { rank: 1, label: "Already have", via: had };
    const subs = options.filter((a) => a.type === "subscription" && a.price && a.price.per_month !== undefined).sort((a, b) => a.price.per_month - b.price.per_month);
    if (subs.length) { const p = subs[0].price.per_month; return { rank: 2, price: p, label: `USD ${p} / month`, via: subs[0] }; }
    const api = options.find((a) => a.type === "api");
    if (api) return { rank: 3, label: "API (pay per use)", via: api };
    return null;
  }
  function frontier(points) { // non-dominated: nobody has >= quality at <= cost, one strictly better
    return points.filter((p) => !points.some((q) => q !== p && q.cost <= p.cost && q.y >= p.y && (q.cost < p.cost || q.y > p.y)));
  }

  function cqChart(name, box, points, xOpts, costLabel) {
    if (charts[name]) { charts[name].destroy(); delete charts[name]; }
    const css = getComputedStyle(document.documentElement);
    const color = (v) => css.getPropertyValue(v).trim();
    const front = new Set(frontier(points));
    const canvas = el("canvas", { role: "img", "aria-label": `Quality against cost; the table beside it lists the same models`, "aria-describedby": `${name}-summary` });
    canvas.dataset.points = JSON.stringify(points.map((p) => ({ model: p.m.id, x: p.x, y: p.y, frontier: front.has(p), estimate: !!p.estimate })));
    box.replaceChildren(canvas);
    if (!window.Chart) return front;
    const line = [...front].sort((a, b) => a.x - b.x || b.y - a.y);
    charts[name] = new window.Chart(canvas, {
      type: "scatter",
      data: { datasets: [
        { data: line.map((p) => ({ x: p.x, y: p.y })), showLine: true, borderColor: color("--bar"), borderWidth: 2, pointRadius: 0, pointHitRadius: 0 },
        { data: points.map((p) => ({ x: p.x, y: p.y, p })), clip: false, pointRadius: 5, pointHoverRadius: 7, pointBorderWidth: 2,
          pointBorderColor: points.map((p) => (front.has(p) ? color("--bar") : color("--muted"))),
          pointBackgroundColor: points.map((p) => (p.estimate ? color("--bg") : front.has(p) ? color("--bar") : color("--muted"))) },
      ] },
      options: {
        animation: false, maintainAspectRatio: false, layout: { padding: { top: 10, right: 10 } },
        scales: { x: { ...xOpts, grid: { color: color("--grid") }, ticks: { ...(xOpts.ticks || {}), color: color("--muted") } },
          y: { min: 0, max: 100, ticks: { color: color("--muted"), stepSize: 25, callback: (v) => `${v}%` }, grid: { color: color("--grid") },
            title: { display: true, text: "Quality (% of best)", color: color("--muted") } } },
        plugins: { legend: { display: false }, tooltip: { filter: (c) => c.datasetIndex === 1, callbacks: {
          label: (c) => { const p = c.raw.p; return `${p.m.name}: ${Math.round(p.y)}% of best, ${costLabel(p)}${p.estimate ? " (estimate)" : ""}; ${systemText(systemIndex[p.key])}`; },
        } } },
      },
    });
    return front;
  }

  function cqTable(id, points, front, costLabel) {
    const rows = points.slice().sort((a, b) => a.cost - b.cost || b.y - a.y);
    return el("div", { class: "table-x" }, el("table", { class: "profile", id },
      el("caption", {}, "Each model at its best system; ringed points are on the frontier (nothing is both cheaper and better)."),
      el("thead", {}, el("tr", {}, ...["Model", "Best system", "Cost", "Quality", "Frontier"].map((h) => el("th", { scope: "col" }, h)))),
      el("tbody", {}, ...rows.map((p) => el("tr", { class: front.has(p) ? "front" : "" },
        el("th", { scope: "row" }, p.m.name), el("td", {}, harnessLabel(p.key)),
        el("td", { class: "nowrap" }, costLabel(p), p.estimate ? el("span", { class: "tag" }, " estimate") : null),
        el("td", { class: "nowrap" }, `${Math.round(p.y)}% of best`), el("td", {}, front.has(p) ? "yes" : ""))))));
  }

  function cqSummary(id, front, costLabel) {
    const list = [...front].sort((a, b) => a.cost - b.cost).map((p) => `${p.m.name} (${costLabel(p)}, ${Math.round(p.y)}%)`);
    return el("p", { class: "summary", id }, list.length ? `On the frontier: ${list.join("; ")}.` : "");
  }

  function renderCost() {
    const basis = cqBasis();
    fillOptions("cq", [...data.families.filter((f) => f.on_radar !== false).map((f) => ({ value: f.id, label: f.name })),
      { value: "mean", label: "Average over all task types" }], basis);
    const pool = data.models.filter((m) => inPool(m.id));
    const { missing, noScore } = costCharts("cq", pool, (m) => modelQuality(m, basis), ["task", "tier"]);
    $("cq-notes").replaceChildren(...[
      missing.length ? el("p", {}, `No access option recorded: ${missing.join(", ")}.`) : null,
      noScore.length ? el("p", {}, `No result for this task type: ${noScore.join(", ")}.`) : null,
      el("p", {}, "Tick tools under \"Find models that fit\", Tools I already have, to move their models to \"Already have\" (no extra cost, D14). Estimates use the model's API price and the tokens a source reports per task.")].filter(Boolean));
  }

  // The two cost charts (P5.7) for a pool of models and a quality function; prefix picks the
  // target ids (<prefix>-task-box, -task-side, -tier-box, -tier-side); which = charts to draw.
  function costCharts(prefix, pool, qualityOf, which) {
    const quality = pool.map((m) => ({ m, q: qualityOf(m) })).filter((x) => x.q);
    const drop = (name) => { if (charts[name]) { charts[name].destroy(); delete charts[name]; } };
    // chart 1: API $/task
    const p1 = quality.map(({ m, q }) => ({ m, q, d: dollarsPerTask(m) })).filter((x) => x.d)
      .map(({ m, q, d }) => ({ m, key: q.key, y: q.value * 100, x: d.cost, cost: d.cost, estimate: d.estimate }));
    const usd = (p) => `USD ${p.cost} per task`;
    if (!which.includes("task")) { drop(`${prefix}-task`); $(`${prefix}-task-box`).replaceChildren(); $(`${prefix}-task-side`).replaceChildren(); }
    else if (p1.length) {
      const nice = (v) => [1, 2, 5].includes(Math.round(v / 10 ** Math.floor(Math.log10(v)))) && Math.abs(v / 10 ** Math.floor(Math.log10(v)) - Math.round(v / 10 ** Math.floor(Math.log10(v)))) < 1e-9;
      const front = cqChart(`${prefix}-task`, $(`${prefix}-task-box`), p1, { type: "logarithmic", title: { display: true, text: "USD per task (log scale)" },
        ticks: { autoSkip: false, maxRotation: 0, callback: (v) => (nice(v) ? `$${v}` : "") } }, usd);
      $(`${prefix}-task-side`).replaceChildren(cqSummary(`${prefix}-task-summary`, front, usd), cqTable(`${prefix}-task-table`, p1, front, usd));
    } else {
      drop(`${prefix}-task`);
      $(`${prefix}-task-box`).replaceChildren();
      $(`${prefix}-task-side`).replaceChildren(el("p", { class: "empty", id: `${prefix}-task-empty` }, "No source reports cost or tokens per task yet."));
    }
    // chart 2: access tiers
    const tiered = quality.map(({ m, q }) => ({ m, q, t: cheapestTier(m) }));
    const p2raw = tiered.filter((x) => x.t);
    const cats = [...new Map(p2raw.map((x) => [x.t.label, x.t])).values()].sort((a, b) => a.rank - b.rank || (a.price || 0) - (b.price || 0));
    const idx = new Map(cats.map((c, i) => [c.label, i]));
    const seen = {};
    const p2 = p2raw.map(({ m, q, t }) => {
      const i = idx.get(t.label); const n = (seen[i] = (seen[i] || 0) + 1) - 1;
      return { m, key: q.key, y: q.value * 100, cost: i, x: i + (n % 2 ? 1 : -1) * Math.ceil(n / 2) * 0.12, tier: t.label };
    });
    const tierLabel = (p) => p.tier;
    if (!which.includes("tier")) { drop(`${prefix}-tier`); $(`${prefix}-tier-box`).replaceChildren(); $(`${prefix}-tier-side`).replaceChildren(); }
    else if (p2.length) {
      const front = cqChart(`${prefix}-tier`, $(`${prefix}-tier-box`), p2, { type: "linear", min: -0.5, max: cats.length - 0.5,
        afterBuildTicks: (axis) => { axis.ticks = cats.map((_, i) => ({ value: i })); }, // one tick per tier
        ticks: { autoSkip: false, maxRotation: 0, callback: (v) => (cats[v] ? cats[v].label : "") } }, tierLabel);
      $(`${prefix}-tier-side`).replaceChildren(cqSummary(`${prefix}-tier-summary`, front, tierLabel), cqTable(`${prefix}-tier-table`, p2, front, tierLabel));
    } else {
      drop(`${prefix}-tier`);
      $(`${prefix}-tier-box`).replaceChildren();
      $(`${prefix}-tier-side`).replaceChildren(el("p", { class: "empty" }, "No model has both a score here and an access option."));
    }
    return { missing: tiered.filter((x) => !x.t).map((x) => x.m.name), noScore: pool.filter((m) => !quality.some((x) => x.m === m)).map((m) => m.name) };
  }

  // ---- next steps (P4.8, D15): sentences built from the data, never hand-written ----
  const TYPE_ORDER = { local: 0, subscription: 1, api: 2 };
  const usd = (n) => `USD ${n}`;
  const stop = (t) => (/[.!?]$/.test(t.trim()) ? t.trim() : `${t.trim()}.`); // data text may end with its own full stop
  function accessSentence(a, m) {
    const parts = [];
    if (a.type === "local") {
      const ids = (m.runtime_links || []).map((l) => `${l.label}: ${l.id}`);
      parts.push(`Runs on your own machine${ids.length ? `. ${ids.join(" · ")}` : ""}.`);
      parts.push("The run-locally guide describes the general steps.");
    } else if (a.type === "subscription") {
      const plan = a.id.replace(new RegExp(`-${a.scaffold_id}$`), "").replace(/-/g, " ");
      const price = a.price && a.price.per_month !== undefined ? ` (${usd(a.price.per_month)} per month)` : "";
      const via = a.scaffold_id && scaffolds[a.scaffold_id] ? `, used through ${scaffolds[a.scaffold_id].name}` : "";
      parts.push(`Included in the ${providerName(a.provider)} subscription "${plan}"${price}${via}.`);
    } else {
      const p = a.price || {};
      const price = p.per_mtok_in !== undefined && p.per_mtok_out !== undefined
        ? `: ${usd(p.per_mtok_in)} per million input tokens, ${usd(p.per_mtok_out)} per million output tokens`
        : "; price not recorded";
      parts.push(`Pay per use through the ${providerName(a.provider)} API${price}.`);
    }
    if (a.data_region && a.type !== "local") parts.push(stop(`Data region, as stated by the provider: ${a.data_region}`));
    if (a.usage_limits) parts.push(stop(`Usage limits, as stated: ${a.usage_limits}`));
    if (a.price && Object.keys(a.price).length) parts.push(`Prices as of ${fmtDate(a.as_of)}.`);
    return parts.join(" ");
  }
  function accessLinks(a, m) {
    const links = [["Model docs", a.docs_url], ["Pricing", a.source_url], ["Data policy", a.data_policy_url], ["Setup", a.setup_url]];
    if (a.type === "local") {
      for (const l of m.runtime_links || []) links.push([l.label, l.url]);
      links.push(["Run-locally guide", "run-locally.html"]); // P7.5, D15
    }
    return el("span", { class: "links" }, ...links.filter(([, u]) => u).flatMap(([label, url], i) => [i ? " · " : "", el("a", { href: url }, label)]));
  }
  const ACCESS_LABEL = { local: "Local", subscription: "Subscription", api: "API" };

  function nextBlock(m) {
    const options = (accessOf[m.id] || []).slice().sort((x, y) =>
      TYPE_ORDER[x.type] - TYPE_ORDER[y.type] || (x.data_region ? 1 : 0) - (y.data_region ? 1 : 0) || x.id.localeCompare(y.id));
    const licence = m.licence || m.licence_type
      ? `Licence, as stated by the provider: ${[m.licence, m.licence_type ? `(${m.licence_type})` : null].filter(Boolean).join(" ")}.`
      : "Licence not recorded.";
    const used = [...new Set(data.results.filter((r) => r.latest && r.model_id === m.id && r.scaffold_id !== "unspecified").map((r) => r.scaffold_id))].sort();
    return el("article", { class: "next-block", id: `next-${m.id}` },
      el("h3", {}, m.name),
      el("p", { class: "muted small size-line" }, sizeLine(m)),
      el("p", { class: "muted small" }, licence),
      options.length
        ? el("ul", { class: "access" }, ...options.map((a) =>
          el("li", { "data-type": a.type },
            el("b", {}, a.data_region && a.type === "api" ? "API, regional" : ACCESS_LABEL[a.type]), " ",
            el("span", { class: "sentence" }, accessSentence(a, m)), " ",
            accessLinks(a, m))))
        : el("p", { class: "empty" }, "No access option recorded yet."),
      used.length
        ? el("p", { class: "harnesses" }, "Tested with: ", ...used.flatMap((id, i) => {
          const s = scaffolds[id];
          return [i ? "; " : "", s.docs_url ? el("a", { href: s.docs_url }, s.name) : `${s.name} (no public docs)`];
        }))
        : null);
  }

  function renderNext() {
    const ids = data.models.map((m) => m.id).filter(inPool);
    $("next").replaceChildren(...(ids.length
      ? ids.map((id) => nextBlock(models[id]))
      : [el("p", { class: "empty" }, "Select a model above to see how to get it.")]));
  }

  // ---- views ---------------------------------------------------------------
  function renderSummary() {
    const c = data.meta.counts;
    const s = $("summary");
    const chip = (n) => el("span", { class: "chip" }, String(n));
    s.replaceChildren("Data as of ", el("b", {}, fmtDate(data.meta.as_of)), ": ",
      chip(c.benchmarks), " benchmarks, ", chip(c.results), " results, ", chip(c.models), " models");
  }

  let modelFind = ""; // the Systems search box: a display aid, not part of the shared state or the link
  function renderSystems() {
    const select = $("preset");
    if (!select.options.length) {
      for (const name of Object.keys(watch.presets)) select.append(el("option", { value: name }, name));
    }
    select.value = state.preset;
    $("preset-note").textContent = watch.presets[state.preset].description || "";
    $("show-all").checked = state.showAll;
    // every model: the watchlist and presets first (in their order), then the rest A to Z; the
    // search box only narrows what is listed, never the selection
    const first = [...new Set([...watch.models, ...Object.values(watch.presets).flatMap((p) => p.models)])].filter((id) => models[id]);
    const rest = data.models.map((m) => m.id).filter((id) => !first.includes(id)).sort((a, b) => models[a].name.localeCompare(models[b].name));
    const needle = modelFind.trim().toLowerCase();
    const list = [...first, ...rest].filter((id) => !needle || `${models[id].name} ${models[id].provider || ""} ${id}`.toLowerCase().includes(needle));
    const picked = state.showAll ? data.models.length : data.models.filter((m) => state.models.has(m.id)).length;
    const scored = new Set(data.results.map((r) => r.model_id));
    const pickedScored = data.models.filter((m) => (state.showAll || state.models.has(m.id)) && scored.has(m.id)).length;
    $("models-count").textContent = `${state.showAll ? "all" : picked} of ${data.models.length} selected, ${pickedScored} with results${needle ? `; ${list.length} match “${modelFind.trim()}”` : ""}`;
    $("models").replaceChildren(...(list.length ? [] : [el("p", { class: "empty" }, "No model matches.")]),
      ...list.map((id) => {
        const box = el("input", { type: "checkbox", value: id });
        box.checked = state.showAll || state.models.has(id);
        box.disabled = state.showAll;
        box.addEventListener("change", () =>
          update((s) => (box.checked ? s.models.add(id) : s.models.delete(id)))
        );
        return el("label", {}, box, models[id].name,
          models[id].params_total ? el("span", { class: "muted size" }, ` ${sizeShort(models[id])}`) : null);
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
      // Every family is ticked by default (state: an empty set = all, so links stay short);
      // the last ticked family cannot be unticked.
      ...data.families.map((fam) => {
        const box = el("input", { type: "checkbox", value: fam.id });
        const on = (id) => !f.families.size || f.families.has(id);
        box.checked = on(fam.id);
        box.disabled = box.checked && data.families.filter((x) => on(x.id)).length === 1;
        box.addEventListener("change", () => update((s) => {
          const inc = s.filters.families.size ? new Set(s.filters.families) : new Set(data.families.map((x) => x.id));
          if (box.checked) inc.add(fam.id); else inc.delete(fam.id);
          s.filters.families = inc.size === data.families.length ? new Set() : inc;
        }));
        const benches = directoryOrder.filter((b) => b.family === fam.id && eligible(b));
        // each name opens its card; one the filters leave out is struck through
        const names = benches.map((b) => {
          const item = el("li", {}, cardLink(b.id));
          if (!benchmarkPasses(b)) item.append(el("span", { class: "sr-only" }, " (left out by the filters)")), item.classList.add("off");
          return item;
        });
        return el("div", {},
          el("label", {}, box, swatch(fam.id), fam.name),
          el("ul", { class: "fam-benches" }, ...(names.length ? names : [el("li", { class: "muted" }, "no benchmark yet")])));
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
    const value = el("button", { type: "button", class: "val evidence-btn", "data-type": r.source_type, "aria-label": `${r.score}: where this number comes from` }, String(r.score));
    if (range) value.append(el("span", { class: "sr-only" }, ` (confidence interval ${range})`));
    value.addEventListener("click", () => openEvidence(r));
    return el("td", { class: "score", title: range ? `confidence interval ${range}` : "" }, el("div", { class: "bar" }, track, value));
  }

  // P7c.2: where a number comes from. The page links to the source; it never shows a copy of it.
  function openEvidence(r) {
    const b = benchmarks[r.benchmark_id];
    const setting = [b.name, r.benchmark_version !== "unversioned" ? r.benchmark_version : null, r.split, metricName(r.metric) + (r.k ? ` (k=${r.k})` : "")]
      .filter(Boolean).join(" · ");
    const row = (label, ...value) => [el("dt", {}, label), el("dd", {}, ...value)];
    const system = `${models[r.model_id].name}${r.effort ? `, ${r.effort}` : ""}, ${scaffoldName(r)}`;
    // P8.4: a plain link to the issue form, pre-filled; nothing is sent unless the reader submits on GitHub
    const report = new URL(data.meta.report_url);
    for (const [k, v] of Object.entries({
      title: `Wrong number: ${models[r.model_id].name} on ${b.name}`,
      system, benchmark: setting, shown: String(r.score), source: r.source_url,
    })) report.searchParams.set(k, v);
    const dialog = $("evidence");
    $("evidence-body").replaceChildren(
      el("p", { class: "ev-score" }, el("b", {}, String(r.score)), r.ci_low !== undefined ? el("span", { class: "muted" }, ` (interval ${r.ci_low}–${r.ci_high})`) : null),
      el("dl", { class: "spec" },
        ...row("Benchmark", setting),
        ...row("System", models[r.model_id].name, r.effort ? `, ${r.effort}` : "", `, ${scaffoldName(r)}`),
        ...row("Reported by", whoText(r)),
        ...row("Source", el("a", { href: r.source_url, rel: "noopener" }, r.source_url)),
        ...row("What was read", r.locator ? el("span", { class: "locator" }, r.locator) : el("span", { class: "muted" }, "not recorded")),
        ...row("Reported", r.date_reported),
        ...row("Fetched", r.date_fetched)),
      el("p", { class: "note" }, "BenchLens keeps a dated copy of each source for review but publishes only the link: open the source to check the number."),
      el("p", { class: "note" }, "Does the source say something else? ",
        el("a", { class: "report", href: report.href, target: "_blank", rel: "noopener" }, "Report this number"),
        " on GitHub, with a link to the page that states the right one."));
    if (dialog.showModal) dialog.showModal(); else dialog.setAttribute("open", "");
  }

  function conflictNote(r) {
    if (r.conflict_gap === null || r.conflict_gap === undefined) return null;
    const see = el("button", { type: "button", class: "link" }, "why the numbers differ");
    see.addEventListener("click", () => {
      update((s) => { s.db = r.benchmark_id; s.dm = r.model_id; });
      go("disagree");
    });
    if (r.canonical) return el("span", { class: "note" }, `other sources differ by up to ${r.conflict_gap}; `, see);
    const best = data.results.find((o) => o.canonical && o.latest && sameSetting({ ...o, source_url: null }, { ...r, source_url: null }));
    const where = best ? ` (${best.score}, ${best.reported_by}, ${host(best.source_url)})` : "";
    return el("span", { class: "note" }, `differs from the canonical score${where} by ${r.conflict_gap}; `, see);
  }

  function whyEmpty() {
    const f = state.filters;
    const active = [];
    if (!state.showAll && !state.models.size) active.push("no model is selected");
    if (state.text.trim()) active.push(`text "${state.text.trim()}"`);
    if (state.canonicalOnly) active.push("one score per system and benchmark");
    if (f.families.size) active.push("the task-type filter");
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
      return el("tr", { "data-pair": `${r.model_id}|${r.benchmark_id}` },
        el("td", { class: "sys" }, el("span", { class: "m" }, models[r.model_id].name), " ", el("span", { class: "s" }, detail), conflictNote(r),
          disagreeMark(r.model_id, [r.benchmark_id])),
        el("td", { class: "bench" }, swatch(b.family), b.name, setting ? el("span", { class: "muted" }, `, ${setting}`) : null),
        scoreCell(r),
        el("td", { class: "nowrap" }, whoText(r)),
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
      if (r.benchmark_id !== b.id || !r.latest || !r[flag] || r.metric !== b.primary_metric || !inPool(r.model_id)) continue;
      const seen = best.get(r.system);
      if (!seen || r.score > seen.score) best.set(r.system, r);
    }
    return [...best.values()].sort((x, y) => y.score - x.score).slice(0, n);
  }

  topSystems.any = (b) => data.results.some((r) => r.benchmark_id === b.id && r.latest);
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
    if (!top.length) return el("span", { class: "muted" }, topSystems.any(b) ? "no result from your selected systems" : "no results yet");
    return el("ol", { class: "top" },
      ...top.map((r) =>
        el("li", { "data-pair": `${r.model_id}|${b.id}` },
          el("span", { class: "who" }, el("span", { class: "m" }, models[r.model_id].name), " ",
            el("span", { class: "s" }, [r.effort, scaffoldName(r)].filter(Boolean).join(", "))),
          el("span", { class: "bar" },
            el("span", { class: "track" }, el("span", { class: r.reported_by === "self" ? "fill self" : "fill", style: `--v: ${r.score}` })),
            el("span", { class: "val" }, String(r.score))),
          el("span", { class: "by" }, whoText(r)),
          disagreeMark(r.model_id, [b.id]))));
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
        el("dt", {}, "Task type"), el("dd", {}, fam.name, " · ", aboutFamily(fam, "About this task type")),
        ...explainerRows(b, fam),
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
        el("dt", {}, "Homepage"), el("dd", {}, el("a", { href: b.homepage }, host(b.homepage))),
        ...alsoEvaluated(b)));
  }

  // P7c.1 (Fred): evaluators whose terms do not allow reusing their numbers are linked, never quoted
  function alsoEvaluated(b) {
    const links = data.sources.filter((s) => s.numbers === false && (s.benchmarks || []).includes(b.id));
    return links.length ? [el("dt", {}, "Also evaluated by"), el("dd", { class: "also-evaluated" },
      ...links.flatMap((s, i) => [i ? " · " : null, el("a", { href: s.url }, s.name)].filter(Boolean)),
      el("span", { class: "muted" }, " (their own results; not shown here because their terms do not allow reusing them)"))] : [];
  }

  // P7.1: summary and one example task, what a score means, caveats, sources
  function explainerRows(b, fam) {
    const x = b.explainer;
    if (!x) {
      return [el("dt", {}, "A task"), el("dd", {},
        fam.description, el("span", { class: "muted" }, " (description of the task type; benchmark explainer to come)"))];
    }
    return [
      el("dt", {}, "What it asks"), el("dd", {}, x.summary),
      el("dt", {}, "Example"), el("dd", {}, x.example),
      el("dt", {}, "A score means"), el("dd", {}, x.score_means),
      el("dt", {}, "Caveats"), el("dd", {}, el("ul", { class: "caveats" }, ...x.caveats.map((c) => el("li", {}, c)))),
      el("dt", {}, "Checked against"), el("dd", { class: "small" },
        ...x.sources.flatMap((u, i) => [i ? " · " : null, el("a", { href: u }, host(u))].filter(Boolean)),
        el("span", { class: "muted" }, ` (${x.checked})`)),
    ];
  }

  // The benchmarks your selected systems have results on (after the filters) come first;
  // the other tracked ones that pass the filters are folded below.
  function renderDirectory() {
    const shown = directoryOrder.filter(benchmarkPasses);
    const mine = (b) => data.results.some((r) => r.benchmark_id === b.id && r.latest && inPool(r.model_id)
      && !(state.filters.hideSelf && r.reported_by === "self"));
    const concerned = shown.filter(mine), others = shown.filter((b) => !mine(b));
    $("bench-count").textContent = `${concerned.length} benchmark${concerned.length === 1 ? "" : "s"} with results from your selected systems`
      + ` (${data.benchmarks.length} tracked). Top systems are among your selection, one score each (the canonical one).`;
    $("directory").replaceChildren(...[
      ...(concerned.length ? concerned.map(card) : [el("p", { class: "empty" }, shown.length ? "None of your selected systems has a result on these benchmarks." : "No benchmark matches these filters.")]),
      others.length ? el("details", { class: "more-bench", id: "bench-others" },
        el("summary", {}, `Other tracked benchmarks, with no result from your selection (${others.length})`),
        el("div", { class: "dir-grid" }, ...others.map(card))) : null].filter(Boolean));
  }

  function renderSources() {
    const line = window.downloadLine ? window.downloadLine() : null; // P7c.6
    $("download").replaceChildren(...(line ? [line] : []));
    const trust = { primary: "primary", aggregator: "aggregator", "self-reported": "self-reported" };
    $("source-list").replaceChildren(
      ...data.sources.filter((s) => s.numbers !== false).map((s) =>
        el("li", {}, el("a", { href: s.url }, s.name), el("span", { class: "muted" }, ` (${s.kind}, ${trust[s.trust]})`))),
      ...data.sources.filter((s) => s.numbers === false).map((s) =>
        el("li", { class: "link-only" }, el("a", { href: s.url }, s.name),
          el("span", { class: "muted" }, " (linked only: its terms do not allow reusing its numbers, so none appear here)")))
    );
  }

  // P6.4: accepted changes, grouped by date, newest first; the last 5 dates open
  const CHANGELOG_DATES = 5;
  function renderChangelog() {
    const items = data.changelog || [];
    const weeks = data.lectures || [];
    // P7.4: frozen copies for course weeks, newest first
    $("lectures").replaceChildren(...(weeks.length
      ? [el("h3", { class: "sub" }, "Frozen copies for lectures"),
        el("ul", { class: "plain lectures" }, ...weeks.map((w) => el("li", {},
          el("a", { href: `lectures/${w.week}/index.html` }, w.week),
          w.as_of ? el("span", { class: "muted" }, ` (data as of ${w.as_of})`) : null)))]
      : []));
    if (!items.length) {
      $("changes").replaceChildren(el("p", { class: "empty" }, "No published changes yet."));
      return;
    }
    const byDate = new Map();
    for (const c of items) {
      if (!byDate.has(c.date)) byDate.set(c.date, []);
      byDate.get(c.date).push(c);
    }
    const day = ([d, list]) =>
      el(
        "div",
        { class: "change-day" },
        el("h3", { class: "sub" }, el("time", { datetime: d }, d)),
        el(
          "ul",
          { class: "plain" },
          ...list.map((c) =>
            el(
              "li",
              {},
              c.text,
              ...(c.models || [])
                .filter((m) => models[m])
                .map((m) => el("a", { class: "change-link", href: `#all=1&m=${encodeURIComponent(m)}`, "aria-label": `Show ${models[m].name} in all views` }, "show"))
            )
          )
        )
      );
    const days = [...byDate];
    const recent = days.slice(0, CHANGELOG_DATES).map(day);
    const older = days.slice(CHANGELOG_DATES);
    $("changes").replaceChildren(
      ...recent,
      ...(older.length
        ? [el("details", { class: "change-older" }, el("summary", {}, `Show older (${older.length} dates)`), ...older.map(day))]
        : [])
    );
  }

  function renderControls() {
    document.documentElement.dataset.charts = state.noCharts ? "off" : "on";
    $("charts").textContent = state.noCharts ? "Show charts" : "Hide charts";
    $("charts").setAttribute("aria-pressed", String(state.noCharts));
    if ($("text").value !== state.text) $("text").value = state.text;
    $("canonical-only").checked = state.canonicalOnly;
  }

  // ---- views (P7b.1, D22) ------------------------------------------------
  function renderViews() {
    for (const v of VIEWS) $(`view-${v}`).hidden = state.view !== v;
    document.body.dataset.screen = state.view; // not data-view: that marks the links that change view
    if (!$("questions").children.length) {
      $("questions").replaceChildren(...QUESTIONS.map(([id, tag, q, , icon]) => {
        const button = el("button", { type: "button", class: "q", "data-view": id }, el("b", {}, q), el("span", { class: "tag" }, tag));
        button.insertAdjacentHTML("afterbegin", `<svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true">${ICONS[icon]}</svg>`);
        return button;
      }));
    }
  }
  // A change of view is a new browser history entry, so Back returns to the question list.
  function go(view) {
    if (!VIEWS.includes(view) || view === state.view) return;
    state.view = view;
    render();
    const h = toHash(state);
    history.pushState(null, "", h ? `#${h}` : location.pathname + location.search);
    window.scrollTo(0, 0);
  }
  document.addEventListener("click", (e) => {
    const t = e.target.closest("[data-view]");
    if (!t) return;
    e.preventDefault();
    go(t.dataset.view);
  });
  window.addEventListener("popstate", applyHash);
  // P7b.7: the Explore index scrolls to a section; a plain #anchor would replace the state in the hash
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-section]");
    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const target = $(a.dataset.section);
    if (!target) return;
    e.preventDefault();
    target.scrollIntoView({ block: "start" });
    const h = target.querySelector("h2");
    if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
  });

  // ---- P7b.2: the smallest model that is good enough ---------------------
  // Model level (best system per benchmark, D5 shares); shared with the cost view (P7b.5).
  function goodEnough(famId) {
    const fam = [...familyBenchmarks().axes, ...familyBenchmarks().off].find((x) => x.f.id === famId);
    if (!fam || !fam.list.length) return [];
    return data.models.map((m) => ({ m, p: profile(`model:${m.id}`, [fam])[0] })).filter((x) => x.p.value !== null);
  }
  const sizeOfModel = (m, by) => (by === "active" ? m.params_active || null : m.params_total || null);
  function smallestFor(famId, bar, openOnly, by) {
    const rows = goodEnough(famId);
    const pool = rows.filter((x) => !openOnly || x.m.open_weights);
    const sized = pool.filter((x) => sizeOfModel(x.m, by)).sort((a, b) => sizeOfModel(a.m, by) - sizeOfModel(b.m, by) || a.m.name.localeCompare(b.m.name));
    const pass = sized.filter((x) => x.p.value * 100 >= bar - 1e-9);
    return { rows, pool, sized, pass, unsized: pool.filter((x) => !sizeOfModel(x.m, by)), closed: rows.length - pool.length };
  }

  // Task-type chips and the quality bar: one choice (state.sm, state.bar) shared by the
  // smallest-model and cost views, so "good enough" means the same in both.
  function famChips(id) {
    // every task type is listed; one with no results yet is shown, disabled, with the reason (Fred, 2026-11-27)
    const withResults = familyBenchmarks();
    const fams = [...withResults.axes, ...withResults.off].sort((a, b) => a.f.axis_order - b.f.axis_order);
    $(id).replaceChildren(...fams.map(({ f, list }) => {
      const n = goodEnough(f.id).length;
      const why = !list.length ? "no benchmark yet" : !n ? "no results yet" : "";
      const b = el("button", { type: "button", class: "chip chip-d", "aria-pressed": String(state.sm === f.id), "data-fam": f.id, ...(why ? { disabled: "" } : {}) },
        el("span", { class: "chip-name" }, f.name, el("small", {}, why ? ` ${why}` : ` ${n} model${n === 1 ? "" : "s"}`)),
        el("span", { class: "chip-desc" }, f.description)); // P7b.8: what the task type means, before picking it
      b.addEventListener("click", () => update((s) => (s.sm = f.id)));
      return b;
    }));
  }
  function barControl(prefix) {
    if ($(`${prefix}-bar`).value !== String(state.bar)) $(`${prefix}-bar`).value = state.bar;
    $(`${prefix}-bar-val`).textContent = `(at least ${state.bar}% of the best)`;
  }

  function renderSmallest() {
    famChips("sm-fam");
    barControl("sm");
    $("sm-open").checked = state.smOpen;
    $("sm-size").value = state.smSize;
    const by = state.smSize;
    if (!state.sm) {
      $("sm-answer").replaceChildren(el("p", { class: "empty" }, "Pick a kind of coding work above to see the answer."));
      if (charts.sm) { charts.sm.destroy(); delete charts.sm; }
      $("sm-chart").replaceChildren(); $("sm-table").replaceChildren(); $("sm-left").replaceChildren();
      return;
    }
    const fam = families[state.sm];
    const r = smallestFor(state.sm, state.bar, state.smOpen, by);
    const open = state.smOpen ? "open-weights " : "";
    const params = by === "active" ? "active parameters" : "parameters";
    const top = r.pass[0];
    const scoresOf = (x) => x.p.parts.map((p) => `${p.b.name} ${p.score}${p.r.reported_by === "self" ? " (self-reported)" : ""}`).join(", ");
    $("sm-answer").replaceChildren(el("div", { class: "answer", id: "sm-sentence", "data-model": top ? top.m.id : "" }, ...(top
      ? [el("p", {}, `The smallest ${open}model at or above ${state.bar}% of the best on `, el("b", {}, fam.name.toLowerCase()), " is ",
          el("b", {}, top.m.name), `, with ${fmtB(sizeOfModel(top.m, by))}B ${params}.`),
        el("p", { class: "sub" }, `It reaches ${Math.round(top.p.value * 100)}% of the best tracked score on ${top.p.n} of ${top.p.m} benchmark${top.p.m === 1 ? "" : "s"}: ${scoresOf(top)}. `,
          r.pass.length > 1 ? `${r.pass.length - 1} larger model${r.pass.length === 2 ? "" : "s"} also clear${r.pass.length === 2 ? "s" : ""} the bar.` : "No other model with a known size clears the bar.")]
      : [el("p", {}, `No ${open}model with a known size reaches ${state.bar}% of the best on `, el("b", {}, fam.name.toLowerCase()), "."),
        el("p", { class: "sub" }, (() => {
          const near = r.sized.slice().sort((a, b) => b.p.value - a.p.value)[0];
          return near ? `The closest is ${near.m.name} at ${Math.round(near.p.value * 100)}%. Lower the bar${state.smOpen ? " or include closed models" : ""}.`
            : `None of these models has a published ${by === "active" ? "active-parameter count" : "size"} yet.`;
        })())])));

    // chart + table: models with a known size
    if (charts.sm) { charts.sm.destroy(); delete charts.sm; }
    const pts = r.sized.map((x) => ({ m: x.m, x: sizeOfModel(x.m, by), y: Math.min(100, x.p.value * 100), pass: x.p.value * 100 >= state.bar - 1e-9 }));
    const summaryId = "sm-summary";
    const canvas = el("canvas", { role: "img", "aria-label": `Size against quality on ${fam.name.toLowerCase()}`, "aria-describedby": summaryId });
    canvas.dataset.points = JSON.stringify(pts.map((p) => ({ model: p.m.id, x: p.x, y: Math.round(p.y * 10) / 10, pass: p.pass })));
    $("sm-chart").replaceChildren(...(pts.length ? [canvas] : []));
    if (pts.length && window.Chart) {
      const css = getComputedStyle(document.documentElement);
      const color = (v) => css.getPropertyValue(v).trim();
      const xs = pts.map((p) => p.x);
      const lo = Math.min(...xs) / 1.6, hi = Math.max(...xs) * 1.6;
      charts.sm = new window.Chart(canvas, {
        type: "scatter",
        data: { datasets: [
          { data: [{ x: lo, y: state.bar }, { x: hi, y: state.bar }], showLine: true, borderColor: color("--bar"), borderDash: [5, 4], borderWidth: 1.5, pointRadius: 0, pointHitRadius: 0 },
          { data: pts.map((p) => ({ x: p.x, y: p.y, p })), clip: false, pointRadius: 6, pointHoverRadius: 8, pointBorderWidth: 2,
            pointBorderColor: pts.map((p) => (p.pass ? color("--bar") : color("--muted"))),
            pointBackgroundColor: pts.map((p) => (p.pass ? color("--bar") : color("--bg"))) },
        ] },
        options: {
          animation: false, maintainAspectRatio: false, layout: { padding: { top: 10, right: 12 } },
          scales: {
            x: { type: "logarithmic", min: lo, max: hi, grid: { color: color("--grid") },
              title: { display: true, text: `${by === "active" ? "Active parameters" : "Parameters"}, billions (log scale)`, color: color("--muted") },
              ticks: { color: color("--muted"), autoSkip: false, maxRotation: 0,
                callback: (v) => ([1, 3, 10, 30, 100, 300, 1000].includes(Math.round(v * 1000) / 1000) ? `${v}B` : "") } },
            y: { min: 0, max: 100, ticks: { color: color("--muted"), stepSize: 25, callback: (v) => `${v}%` }, grid: { color: color("--grid") },
              title: { display: true, text: "Quality (% of best)", color: color("--muted") } },
          },
          plugins: { legend: { display: false }, tooltip: { filter: (c) => c.datasetIndex === 1, callbacks: {
            label: (c) => `${c.raw.p.m.name}: ${fmtB(c.raw.p.x)}B, ${Math.round(c.raw.p.y)}% of best`,
          } } },
        },
      });
    }
    $("sm-table").replaceChildren(...(r.sized.length ? [
      el("p", { class: "summary", id: summaryId }, `Filled points clear your bar of ${state.bar}%. Smallest first: ${r.sized.map((x) => `${x.m.name} ${fmtB(sizeOfModel(x.m, by))}B, ${Math.round(x.p.value * 100)}%`).join("; ")}.`),
      el("table", { class: "profile", id: "sm-rows" },
        el("caption", {}, `Models with a known size on ${fam.name.toLowerCase()}, smallest first.`),
        el("thead", {}, el("tr", {}, ...["Model", "Size", "Quality", "Benchmarks", ""].map((h) => el("th", { scope: "col" }, h)))),
        el("tbody", {}, ...r.sized.map((x) => {
          const ok = x.p.value * 100 >= state.bar - 1e-9;
          return el("tr", { class: ok ? "pass" : "below" },
            el("th", { scope: "row" }, x.m.name),
            el("td", { class: "nowrap" }, `${fmtB(sizeOfModel(x.m, by))}B`, by === "total" && x.m.params_active ? el("span", { class: "muted" }, ` (${fmtB(x.m.params_active)}B active)`) : null),
            el("td", { class: "nowrap" }, `${Math.round(x.p.value * 100)}%`),
            el("td", { class: "nowrap" }, `${x.p.n} of ${x.p.m}`, x.p.parts.some((p) => p.r.reported_by === "self") ? el("span", { class: "tag" }, " self-reported") : null),
            el("td", {}, ok ? el("span", { class: "ok" }, "clears the bar") : ""));
        })))] : []));
    const left = [];
    const openNoSize = r.unsized.filter((x) => x.m.open_weights);
    const closedNoSize = r.unsized.filter((x) => !x.m.open_weights);
    if (openNoSize.length) left.push(`${openNoSize.length} open-weights model${openNoSize.length === 1 ? " has" : "s have"} results but no ${by === "active" ? "active-parameter count" : "size"} on record (${openNoSize.map((x) => x.m.name).join(", ")})`);
    if (closedNoSize.length) left.push(`${closedNoSize.length} closed model${closedNoSize.length === 1 ? "" : "s"} with results, whose makers do not publish sizes`);
    if (r.closed) left.push(`${r.closed} closed model${r.closed === 1 ? "" : "s"} left out because you want to run it yourself; their makers do not publish sizes`);
    $("sm-left").textContent = left.length ? `Not shown: ${left.join("; ")}.` : "";
  }
  for (const id of ["sm-bar", "cost-bar"]) $(id).addEventListener("input", (e) => update((s) => (s.bar = Number(e.target.value))));
  $("sm-open").addEventListener("change", (e) => update((s) => (s.smOpen = e.target.checked)));
  $("sm-size").addEventListener("change", (e) => update((s) => (s.smSize = e.target.value)));

  // ---- P7b.3: which models fit my setup and budget ------------------------
  function renderFit() {
    const r = state.req;
    $("fit-run").value = r.openWeights ? "own" : r.run === "service" ? "service" : "either";
    $("fit-mem-row").hidden = $("fit-run").value !== "own";
    for (const [id, key] of [["fit-mem", "memory"], ["fit-budget", "budget"], ["fit-after", "after"]]) if ($(id).value !== r[key]) $(id).value = r[key];
    for (const [id, key] of [["fit-lic", "licence"], ["fit-use", "use"], ["fit-region", "region"], ["fit-ctx", "context"]]) $(id).value = r[key];
    fillOptions("fit-quant", Object.keys(MEM.bits).map((k) => ({ value: k, label: k })), r.quant);
    fillOptions("fit-rank", rankOptions(), r.rank);
    $("fit-have").replaceChildren(...haveOptions().map((o) => {
      const box = el("input", { type: "checkbox", value: o.value });
      box.checked = r.have.has(o.value);
      box.addEventListener("change", () => update((s) => (box.checked ? s.req.have.add(o.value) : s.req.have.delete(o.value))));
      return el("label", {}, box, o.label);
    }));
    const more = [r.licence, r.use, r.region, r.after, r.have.size ? "have" : ""].filter(Boolean).length;
    $("fit-more-count").textContent = more ? ` (${more} set)` : "";

    const { groups, res, label } = fitGroups(r);
    // P7b.8: a model whose weights fit and whose only open question is context memory probably fits
    const onlyContext = (x) => x.why.length && x.why.every((w) => / the extra memory for the context is not published$/.test(w));
    const likely = groups.unknown.filter(onlyContext);
    const unknown = groups.unknown.filter((x) => !onlyContext(x));
    const reasons = {};
    for (const x of unknown) for (const w of x.why) reasons[w] = (reasons[w] || 0) + 1;
    const why = Object.entries(reasons).sort((a, b) => b[1] - a[1]).map(([w, n]) => `${w} (${n})`).join("; ");
    const fits = groups.ok.length;
    const answer = el("div", { class: "answer", id: "fit-sentence" },
      el("p", {}, el("b", {}, `${fits} of ${data.models.length} models fit`), fits ? "." : likely.length ? ": none is confirmed to fit." : ": none meets every condition you set.",
        likely.length ? [" ", el("b", {}, `${likely.length} more probably fit${likely.length === 1 ? "s" : ""}`),
          `: ${likely.map((x) => x.m.name).join(", ")}. Their weights fit in your ${r.memory} GB, but the extra memory they need for the context is not published.`] : "",
        unknown.length ? ` ${unknown.length} ${likely.length ? "others" : "more"} could not be checked: ${why}.` : ""),
      el("p", { class: "sub" }, res.ranked.length
        ? `Ranked by ${label.toLowerCase()}, on the ${res.shared.length} benchmark${res.shared.length === 1 ? "" : "s"} they all have results on. ${res.none.length + res.thin.length ? `${res.none.length + res.thin.length} that fit have no comparable results and are listed below.` : ""}`
        : fits ? "None of the models that fit has results to rank them by; they are listed below."
          : likely.length ? ["Check how much memory a long context adds in the ", el("a", { href: "run-locally.html" }, "run-locally guide"), "; the models that do not fit are listed below."]
          : "Loosen a condition, or open “More conditions” to see what is set."));
    const table = res.ranked.length ? el("div", { class: "table-x" }, el("table", { class: "req", id: "fit-ranked" },
      el("thead", {}, el("tr", {}, ...["#", "Model", "Size", "Quality", "Results on", ...(r.memory !== "" && r.openWeights ? ["Memory"] : []), ...(r.budget !== "" ? ["Cost"] : [])].map((h) => el("th", { scope: "col" }, h)))),
      el("tbody", {}, ...res.ranked.map((x, i) => {
        const e = r.memory !== "" && r.openWeights ? memoryEstimate(x.m, r.quant, Number(r.context)) : null;
        return el("tr", {},
          el("td", {}, String(i + 1)),
          el("td", { class: "m" }, x.m.name),
          el("td", { class: "nowrap muted" }, sizeShort(x.m)),
          el("td", { class: "nowrap" }, `${Math.round(x.score * 100)}% of best`),
          el("td", { class: "nowrap" }, `${x.covered} of ${res.scope.length} benchmarks`),
          ...(r.memory !== "" && r.openWeights ? [el("td", { class: "nowrap" }, e ? `${e.gb} GB` : "—")] : []),
          ...(r.budget !== "" ? [el("td", { class: "nowrap" }, costNote(x.m, r))] : []));
      })))) : null;
    const list = (title, id, items) => items.length ? el("details", { class: "req-group", id },
      el("summary", {}, `${title} (${items.length})`),
      el("ul", { class: "plain" }, ...items.map((x) => el("li", {}, el("b", {}, x.m.name), x.why ? `: ${x.why.join("; ")}` : "")))) : null;
    $("fit-out").replaceChildren(...[answer, table,
      list("Fit, but no comparable results", "fit-none", [...res.none, ...res.thin].map((m) => ({ m, why: null }))),
      list("Probably fit (weights fit, context memory not published)", "fit-likely", likely),
      list("Could not be checked", "fit-unknown", unknown),
      list("Do not fit", "fit-excluded", groups.excluded)].filter(Boolean));
  }

  // ---- P7b.4: how models compare on a task type -------------------------
  // One row per model (or system), one column per task type with results; each
  // cell is profile() at that level, the same value as the radar and its table.
  function compareData() {
    const { axes, off } = familyBenchmarks();
    const fams = [...axes, ...off].filter((x) => x.list.length).sort((a, b) => a.f.axis_order - b.f.axis_order);
    const flag = state.filters.hideSelf ? "canonical_no_self" : "canonical";
    const keyOf = state.level === "system" ? systemKey : (r) => `model:${r.model_id}`;
    const pick = (r) => state.cmpWho !== "sel" || state.showAll || state.models.has(r.model_id);
    const keys = [...new Set(data.results.filter((r) => r.latest && r[flag] && pick(r)).map(keyOf))];
    let rows = keys.map((k) => ({ k, m: models[modelOfKey(k)], label: keyText(k), p: withHarnessNotes(profile(k, fams), isModelKey(k)) }));
    rows = rows.filter((x) => x.p.some((v) => v.value !== null));
    // every family with a benchmark gets a column, even before it has results (it says so);
    // families with no benchmark yet are named under the table (Fred, 2026-11-27)
    const cols = fams;
    const count = (i) => rows.filter((x) => x.p[i].value !== null).length;
    for (const [i, c] of cols.entries()) c.results = count(i);
    const autoKey = cols.length ? cols[cols.map((_, i) => count(i)).reduce((a, n, i, all) => (n > all[a] ? i : a), 0)].f.id : "name";
    const sortKey = state.cmpSort.key && (["name", "size"].includes(state.cmpSort.key) || cols.some((c) => c.f.id === state.cmpSort.key)) ? state.cmpSort.key : autoKey;
    const dir = state.cmpSort.key === sortKey ? state.cmpSort.dir : sortKey === "name" ? 1 : -1;
    const ci = cols.findIndex((c) => c.f.id === sortKey);
    const val = (x) => (sortKey === "name" ? null : sortKey === "size" ? x.m.params_total || null : x.p[ci].value);
    rows.sort((a, b) => {
      if (sortKey === "name") return dir * a.label.localeCompare(b.label);
      const va = val(a), vb = val(b);
      if (va === null || vb === null) return (va === null) - (vb === null) || a.label.localeCompare(b.label); // gaps last
      return dir * (va - vb) || a.label.localeCompare(b.label);
    });
    const noBench = data.families.filter((f) => f.on_radar !== false && !directoryOrder.some((b) => b.family === f.id && eligible(b)))
      .sort((a, b) => a.axis_order - b.axis_order);
    return { rows, cols, noBench, axes: axes.filter((a) => cols.some((c) => c.f.id === a.f.id && c.results)), sortKey, dir };
  }

  function sortCompare(key) {
    update((s) => {
      const cur = compareData();
      const first = key === "name" || key === "size" ? 1 : -1; // names A-Z, sizes smallest first, scores best first
      s.cmpSort = cur.sortKey === key ? { key, dir: -cur.dir } : { key, dir: key === "size" ? 1 : first };
    });
  }

  function renderCompare() {
    $("cmp-level").value = state.level;
    $("cmp-who").value = state.cmpWho;
    $("cmp-radar").checked = state.cmpRadar;
    if (state.view !== "compare") return; // the table is built when its view is open
    const { rows, cols, noBench, axes, sortKey, dir } = compareData();
    const unit = state.level === "system" ? "system" : "model";
    const sortButton = (key, text) => {
      const b = el("button", { type: "button", class: "sort", "data-sort": key }, text, sortKey === key ? (dir < 0 ? " ▼" : " ▲") : "");
      b.addEventListener("click", () => sortCompare(key));
      return b;
    };
    const th = (key, ...kids) => el("th", { scope: "col", ...(sortKey === key ? { "aria-sort": dir < 0 ? "descending" : "ascending" } : {}) }, ...kids);
    const detailsButton = (f) => {
      const b = el("button", { type: "button", class: "link", "data-fam": f.id, title: `The benchmarks and raw scores behind ${f.name}` }, "scores");
      b.addEventListener("click", () => { update((s) => (s.fd = f.id)); $("cmp-drill").scrollIntoView({ block: "start" }); });
      return b;
    };
    const onRadar = state.radar.filter((k) => isModelKey(k) === (unit === "model") && rows.some((x) => x.k === k));
    // default radar: the rows covering the most task types, then in table order
    const covered = (x) => x.p.filter((v) => v.value !== null).length;
    const radarKeys = onRadar.length ? onRadar : rows.map((x, i) => [x, i]).sort((a, b) => covered(b[0]) - covered(a[0]) || a[1] - b[1]).slice(0, 4).map(([x]) => x.k);
    const sorted = sortKey === "name" ? "name" : sortKey === "size" ? "size" : families[sortKey].name.toLowerCase();
    const top = rows[0];
    $("cmp-summary").replaceChildren(...(rows.length ? [
      el("p", {}, `${rows.length} ${unit}s with results on ${cols.filter((c) => c.results).length} of ${cols.length + noBench.length} task types, sorted by ${sorted}. `,
        families[sortKey] && top && top.p[cols.findIndex((c) => c.f.id === sortKey)].value !== null
          ? [el("b", {}, top.label), ` leads on ${sorted} at ${Math.round(top.p[cols.findIndex((c) => c.f.id === sortKey)].value * 100)}% of the best tracked score.`] : ""),
      el("p", { class: "sub" }, "Each cell: share of the best tracked score (100% = the best result we track), then how many of that kind's benchmarks the row has results on, then how sure the value is (high, medium or low; a range like 72–81% when sources differ). A dash means no result, not a zero. ", el("a", { href: "method.html#uncertainty" }, "How sure a value is"))] : [
      el("p", {}, state.cmpWho === "sel" ? "No model in your selection has results. Show every model with results instead." : "No results yet.")]));

    $("cmp-table").replaceChildren(...(rows.length ? [el("table", { class: "profile", id: "cmp-rows" },
      el("caption", { class: "sr-only" }, `Share of the best tracked score per task type, one row per ${unit}`),
      el("thead", {}, el("tr", {},
        state.cmpRadar ? el("th", { scope: "col" }, el("span", { class: "sr-only" }, "On the radar")) : null,
        th("name", sortButton("name", unit === "model" ? "Model" : "System")),
        th("size", sortButton("size", "Size")),
        ...cols.map((c) => c.results
          ? th(c.f.id, swatch(c.f.id), sortButton(c.f.id, c.f.name), " ", detailsButton(c.f))
          : el("th", { scope: "col", class: "off", "data-empty": c.f.id }, swatch(c.f.id), c.f.name, el("span", { class: "muted small-note" }, ` no results yet (${c.list.length} benchmark${c.list.length === 1 ? "" : "s"})`))))),
      el("tbody", {}, ...rows.map((x) => el("tr", { "data-key": x.k },
        state.cmpRadar ? el("td", {}, (() => {
          const box = el("input", { type: "checkbox", "aria-label": `Show ${x.label} on the radar` });
          box.checked = radarKeys.includes(x.k);
          box.disabled = !box.checked && radarKeys.length >= 4;
          box.addEventListener("change", () => update((s) => {
            const next = new Set(radarKeys);
            if (box.checked) next.add(x.k); else next.delete(x.k);
            s.radar = [...next];
          }));
          return box;
        })()) : null,
        el("th", { scope: "row" }, x.label),
        el("td", { class: "nowrap muted" }, x.m.params_total ? sizeShort(x.m) : x.m.open_weights ? "not stated" : "not published"),
        ...x.p.map((v) => {
          if (v.value === null) return el("td", { "data-v": "" }, el("span", { class: "muted" }, "—"), el("span", { class: "sr-only" }, " no result"));
          const td = profileCell(v, unit === "model");
          if (v.parts.some((y) => y.r.reported_by === "self")) td.append(el("abbr", { class: "self", title: "includes a self-reported score" }, "*"));
          return td;
        }))))),
      el("p", { class: "note" }, "* includes a score the model's maker reported about itself."),
      noBench.length ? el("p", { class: "note", id: "cmp-no-bench" }, `No benchmark tracked yet for: ${noBench.map((f) => f.name).join(", ")}.`) : null].filter(Boolean) : []));

    // optional radar: up to 4 rows, on the task types that qualify as axes (D3a)
    if (charts.cmp) { charts.cmp.destroy(); delete charts.cmp; }
    const box = $("cmp-radar-box");
    if (!state.cmpRadar || !window.Chart) { box.replaceChildren(); $("cmp-radar-note").textContent = ""; }
    else if (axes.length < 3) { box.replaceChildren(); $("cmp-radar-note").textContent = "A radar needs at least 3 task types with results; the table shows the same numbers."; }
    else {
      const keys = radarKeys.filter((k) => profile(k, axes).some((v) => v.value !== null));
      radarChart("cmp", box, axes.map((x) => x.f.name), radarSeries(keys, axes, keyText), "cmp-radar-note", (i) => update((s) => (s.fd = axes[i].f.id)));
      $("cmp-radar-note").textContent = `On the radar: ${keys.map(keyText).join(", ")}. Tick rows in the table to change them (up to 4).`;
    }

    // the scores behind one task type (the drill-down, as a row per model)
    const fam = state.fd && cols.find((c) => c.f.id === state.fd);
    if (!fam) { $("cmp-drill").replaceChildren(); return; }
    const mine = rows.filter((x) => x.p[cols.indexOf(fam)].value !== null);
    const close = el("button", { type: "button" }, "Close");
    close.addEventListener("click", () => update((s) => (s.fd = "")));
    const notCounted = directoryOrder.filter((b) => b.family === fam.f.id && !eligible(b));
    $("cmp-drill").replaceChildren(
      el("div", { class: "drill-head" }, el("h3", {}, swatch(fam.f.id), `${fam.f.name}: the scores behind the column`), close),
      el("p", { class: "lead" }, fam.f.description, " ", aboutFamily(fam.f, "About this task type")),
      el("div", { class: "table-x" }, el("table", { class: "profile", id: "cmp-drill-table" },
        el("caption", {}, "Raw scores, with the share of the best tracked score in brackets; the column value is the mean of the shares."),
        el("thead", {}, el("tr", {}, el("th", { scope: "col" }, unit === "model" ? "Model" : "System"),
          ...fam.list.map((b) => el("th", { scope: "col" }, b.name, el("span", { class: "muted" }, ` ${metricName(b.primary_metric)}`))),
          el("th", { scope: "col" }, "Value"))),
        el("tbody", {}, ...mine.map((x) => el("tr", {}, el("th", { scope: "row" }, x.label),
          ...fam.list.map((b) => {
            const r = bestRow(x.k, b);
            if (!r) return el("td", {}, el("span", { class: "muted" }, "—"));
            return el("td", { class: "nowrap", title: unit === "model" ? systemText(r) : "" }, `${r.score} (${Math.round((r.score / best(b)) * 100)}%)`,
              r.reported_by === "self" ? el("span", { class: "tag" }, " self-reported") : null);
          }),
          el("td", { class: "nowrap" }, `${Math.round(x.p[cols.indexOf(fam)].value * 100)}%`)))),
        el("tfoot", {}, el("tr", {}, el("th", { scope: "row" }, "Best tracked"), ...fam.list.map((b) => el("td", {}, String(best(b)))), el("td", {}, "100%"))))),
      notCounted.length ? el("p", { class: "note" }, `Not counted: ${notCounted.map((b) => `${b.name} (${whyNot(b)})`).join("; ")}.`) : "");
  }
  $("cmp-level").addEventListener("change", (e) => update((s) => { s.level = e.target.value; s.radar = []; }));
  $("cmp-who").addEventListener("change", (e) => update((s) => (s.cmpWho = e.target.value)));
  $("cmp-radar").addEventListener("change", (e) => update((s) => (s.cmpRadar = e.target.checked)));

  // ---- P7b.5: what does it cost --------------------------------------------
  // Among models at or above the bar (goodEnough, as in P7b.2): the cheapest way to use one
  // as a service (cheapestTier without "local": already have, then the cheapest
  // subscription, then pay per use by cost per task), and separately the open-weights
  // models you could run yourself, smallest first.
  function cheapestFor(famId, bar) {
    const ok = goodEnough(famId).filter((x) => x.p.value * 100 >= bar - 1e-9);
    // pay per use: by cost per task where a source reports it, then by token price (input + output per million)
    const perTask = (x) => { const d = dollarsPerTask(x.m); return d ? d.cost : Infinity; };
    const perTok = (x) => { const a = apiPrice(x.m); return a ? a.price.per_mtok_in + a.price.per_mtok_out : Infinity; };
    const diff = (f, a, b) => { const u = f(a), v = f(b); return u === v ? 0 : u - v; };
    const service = ok.map((x) => ({ ...x, t: cheapestTier(x.m, false) })).filter((x) => x.t).sort((a, b) =>
      a.t.rank - b.t.rank || (a.t.price || 0) - (b.t.price || 0) || (a.t.rank === 3 ? diff(perTask, a, b) || diff(perTok, a, b) : 0)
      || b.p.value - a.p.value || a.m.name.localeCompare(b.m.name));
    const local = ok.filter((x) => x.m.open_weights).sort((a, b) =>
      (a.m.params_total || Infinity) - (b.m.params_total || Infinity) || b.p.value - a.p.value || a.m.name.localeCompare(b.m.name));
    const nowhere = ok.filter((x) => !x.m.open_weights && !cheapestTier(x.m, false));
    return { ok, service, local, nowhere };
  }
  // A model-level quality for the cost charts, with the system behind its best share (for the table).
  function famQuality(famId) {
    const fam = [...familyBenchmarks().axes, ...familyBenchmarks().off].find((x) => x.f.id === famId);
    return (m) => {
      const p = profile(`model:${m.id}`, [fam])[0];
      if (p.value === null) return null;
      const top = p.parts.reduce((a, x) => (x.score / x.best > a.score / a.best ? x : a));
      return { value: p.value, key: systemKey(top.r) };
    };
  }

  function renderCostView() {
    $("cost-have").replaceChildren(...haveOptions().map((o) => {
      const box = el("input", { type: "checkbox", value: o.value });
      box.checked = state.req.have.has(o.value);
      box.addEventListener("change", () => update((s) => (box.checked ? s.req.have.add(o.value) : s.req.have.delete(o.value))));
      return el("label", {}, box, o.label);
    }));
    famChips("cost-fam");
    barControl("cost");
    for (const tab of ["tier", "task"]) {
      $(`cost-tab-${tab}`).setAttribute("aria-selected", String(state.costTab === tab));
      $(`cost-panel-${tab}`).hidden = state.costTab !== tab;
    }
    if (state.view !== "cost") return; // charts are drawn when the view is open
    if (!state.sm) {
      $("cost-answer").replaceChildren(el("p", { class: "empty" }, "Pick a kind of coding work above to see the answer."));
      costCharts("cv", [], () => null, []);
      return;
    }
    const fam = families[state.sm];
    const r = cheapestFor(state.sm, state.bar);
    const top = r.service[0];
    const work = fam.name.toLowerCase();
    const how = (x) => {
      const a = x.t.via, name = accessName(a);
      if (x.t.rank === 1) return [" through ", el("b", {}, a.type === "api" ? `your ${providerName(a.provider)} API account` : name), ", which you already have: no extra cost."];
      if (x.t.rank === 2) return [" with the ", el("b", {}, name), ` subscription, ${usd(x.t.price)} per month.`];
      const d = dollarsPerTask(x.m), api = apiPrice(x.m);
      const price = d ? `, about ${usd(d.cost)} per task${d.estimate ? " (estimate)" : ""}`
        : api ? `, ${usd(api.price.per_mtok_in)} in and ${usd(api.price.per_mtok_out)} out per million tokens` : "";
      return [` through the ${providerName(a.provider)} API, pay per use${price}.`];
    };
    const own = r.local[0];
    const mem = own ? memoryEstimate(own.m, state.req.quant, Number(state.req.context)) : null;
    $("cost-answer").replaceChildren(el("div", { class: "answer", id: "cost-sentence", "data-model": top ? top.m.id : "", "data-tier": top ? top.t.label : "", "data-local": own ? own.m.id : "" },
      top ? el("p", {}, `The cheapest way to use a model at or above ${state.bar}% of the best on `, el("b", {}, work), ": ",
        el("b", {}, top.m.name), ...how(top))
        : el("p", {}, `No model at or above ${state.bar}% on `, el("b", {}, work), ` is available as a service in our records${r.ok.length ? "" : "; none reaches the bar at all. Lower the bar"}.`),
      el("p", { class: "sub" }, own
        ? `Free if you run it yourself: ${own.m.name} (open weights, ${sizeShort(own.m)}${mem ? `; ${mem.kind === "lower-bound" ? "at least " : "about "}${mem.gb} GB of memory at ${state.req.quant}` : ""}) also clears the bar. `
        : "No open-weights model clears this bar, so running it yourself is not an option here. ",
        r.service.length > 1 ? `${r.service.length - 1} other service option${r.service.length === 2 ? "" : "s"} clear${r.service.length === 2 ? "s" : ""} the bar; the chart below shows them all.` : "",
        r.nowhere.length ? ` No access option is recorded for ${r.nowhere.map((x) => x.m.name).join(", ")}.` : "")));
    const pool = goodEnough(state.sm).map((x) => x.m);
    costCharts("cv", pool, famQuality(state.sm), [state.costTab]);
  }
  for (const tab of ["tier", "task"]) $(`cost-tab-${tab}`).addEventListener("click", () => update((s) => (s.costTab = tab)));

  // ---- P7b.6: why do the numbers disagree -----------------------------------
  // Every latest score for one model and benchmark; each is compared with the highest and
  // labelled with what differs, by the rules of the why page (P7.2). Describes, never judges.
  const CAUSES = {
    harness: ["agent harness", "scaffold", "the agent harness (the program that drives the model, such as Claude Code) differs"],
    effort: ["effort", "budget", "the effort or budget setting differs"],
    split: ["version or split", "split", "the benchmark version, split or metric differs"],
    reporter: ["reporter", "who", "someone else reported it"],
    date: ["date", "contamination", "reported more than three months apart"],
    same: ["same setup, different source", "who", "nothing recorded differs: the sources disagree (D17 shows one)"],
  };
  const DATE_GAP_DAYS = 90;
  function causesOf(r, top) {
    const out = [];
    if (r.scaffold_id !== top.scaffold_id) out.push("harness");
    if ((r.effort || "") !== (top.effort || "")) out.push("effort");
    if (r.benchmark_version !== top.benchmark_version || (r.split || "") !== (top.split || "") || r.metric !== top.metric || (r.k || "") !== (top.k || "")) out.push("split");
    if (r.reported_by !== top.reported_by) out.push("reporter");
    if (Math.abs(Date.parse(r.date_reported) - Date.parse(top.date_reported)) > DATE_GAP_DAYS * DAY) out.push("date");
    return out.length ? out : ["same"];
  }
  // P7c.3: where several latest scores exist for one model and benchmark, say so wherever a
  // score is shown ("3 scores, 74–81"), linking to "Why do the numbers disagree?" on that pair.
  let disagreeIndex = null;
  function disagreement(modelId, benchId) {
    if (!disagreeIndex) {
      disagreeIndex = new Map();
      for (const p of disagreePairs()) {
        const primary = p.rows.filter((r) => r.metric === benchmarks[p.b].primary_metric);
        const scores = (primary.length >= 2 ? primary : p.rows).map((r) => r.score);
        disagreeIndex.set(`${p.m}|${p.b}`, { m: p.m, b: p.b, n: p.rows.length, lo: Math.min(...scores), hi: Math.max(...scores) });
      }
    }
    return disagreeIndex.get(`${modelId}|${benchId}`) || null;
  }
  // one marker for one pair, or for a cell that combines several benchmarks
  function disagreeMark(modelId, benchIds) {
    const found = [...new Set(benchIds)].map((b) => disagreement(modelId, b)).filter(Boolean);
    if (!found.length) return null;
    const first = found[0];
    const range = (x) => (x.lo === x.hi ? `${x.lo}` : `${x.lo}–${x.hi}`);
    const text = found.length === 1 ? `${first.n} scores, ${range(first)}` : `${found.length} benchmarks with several scores`;
    const b = el("button", { type: "button", class: "disagree-mark", "data-pairs": found.map((x) => `${x.m}|${x.b}`).join(" "),
      title: found.map((x) => `${benchmarks[x.b].name}: ${x.n} scores, ${range(x)}`).join("; ") + ". Why do they differ?" }, text);
    b.addEventListener("click", (e) => {
      e.stopPropagation();
      update((s) => { s.dm = first.m; s.db = first.b; });
      go("disagree");
    });
    return b;
  }

  function disagreePairs() {
    const pairs = {};
    for (const r of data.results) {
      if (!r.latest || qualityOf(r)) continue;
      const id = `${r.model_id}|${r.benchmark_id}`;
      (pairs[id] = pairs[id] || []).push(r);
    }
    return Object.values(pairs).filter((l) => l.length >= 2)
      .map((l) => ({ m: l[0].model_id, b: l[0].benchmark_id, rows: l, sources: new Set(l.map((r) => r.source_url)).size }))
      .sort((x, y) => y.sources - x.sources || y.rows.length - x.rows.length
        || models[x.m].name.localeCompare(models[y.m].name) || benchmarks[x.b].name.localeCompare(benchmarks[y.b].name));
  }

  function renderDisagree() {
    const pairs = disagreePairs();
    if (!pairs.length) {
      $("why-m").replaceChildren(); $("why-b").replaceChildren();
      $("why-out").replaceChildren(el("p", { class: "empty" }, "No model has two scores on the same benchmark yet."));
      return;
    }
    const m = pairs.some((p) => p.m === state.dm) ? state.dm : pairs[0].m;
    const forM = pairs.filter((p) => p.m === m);
    const pair = forM.find((p) => p.b === state.db) || forM[0];
    fillOptions("why-m", [...new Set(pairs.map((p) => p.m))].sort((x, y) => models[x].name.localeCompare(models[y].name))
      .map((id) => ({ value: id, label: models[id].name })), m);
    fillOptions("why-b", forM.map((p) => ({ value: p.b, label: `${benchmarks[p.b].name} (${p.rows.length} scores)` })), pair.b);
    if (state.view !== "disagree") return;

    const top = pair.rows.reduce((a, r) => (r.score > a.score || (r.score === a.score && r.date_reported > a.date_reported) ? r : a));
    const rows = pair.rows.slice().sort((x, y) => y.date_reported.localeCompare(x.date_reported) || y.score - x.score);
    const counts = {};
    for (const r of rows) if (r !== top) for (const c of causesOf(r, top)) counts[c] = (counts[c] || 0) + 1;
    const lo = Math.min(...rows.map((r) => r.score));
    const who = whoText;
    const chip = (c) => el("a", { class: "cause", href: `why.html#${CAUSES[c][1]}`, "data-cause": c, title: CAUSES[c][2] }, CAUSES[c][0]);
    const earlier = data.results.filter((r) => !r.latest && r.model_id === m && r.benchmark_id === pair.b && !qualityOf(r)).length;
    $("why-out").replaceChildren(
      el("div", { class: "answer", id: "why-sentence" },
        el("p", {}, `${rows.length} scores for `, el("b", {}, models[m].name), " on ", el("b", {}, benchmarks[pair.b].name),
          `, from ${lo} to ${top.score} (a gap of ${Math.round((top.score - lo) * 100) / 100} points), from ${pair.sources} source${pair.sources === 1 ? "" : "s"}.`),
        el("p", { class: "sub" }, `Compared with the highest (${top.score}, ${who(top)}, ${scaffoldName(top)}${top.effort ? `, ${top.effort}` : ""}): `,
          Object.entries(counts).sort((a, b) => b[1] - a[1]).map(([c, n]) => `${CAUSES[c][0]} in ${n} of ${rows.length - 1}`).join("; "), ".")),
      el("div", { class: "table-x" }, el("table", { class: "profile", id: "why-table" },
        el("caption", {}, "Every latest score, newest first; each labelled with what differs from the highest."),
        el("thead", {}, el("tr", {}, ...["Score", "What differs from the highest", "Reported by", "Agent harness", "Effort", "Version · split", "Date", "Source"]
          .map((x) => el("th", { scope: "col" }, x)))),
        el("tbody", {}, ...rows.map((r) => el("tr", { class: r === top ? "top" : "", "data-causes": r === top ? "" : causesOf(r, top).join(",") },
          el("td", { class: "nowrap" }, String(r.score)),
          el("td", {}, ...(r === top ? [el("b", {}, "the highest")] : causesOf(r, top).flatMap((c, i) => [i ? " " : "", chip(c)]))),
          el("td", { class: "nowrap" }, who(r)),
          el("td", {}, scaffoldName(r)),
          el("td", {}, r.effort || el("span", { class: "muted" }, "not stated")),
          el("td", {}, [r.benchmark_version !== "unversioned" ? r.benchmark_version : null, r.split, r.metric !== benchmarks[pair.b].primary_metric ? metricName(r.metric) : null].filter(Boolean).join(" · ") || el("span", { class: "muted" }, "—")),
          el("td", { class: "nowrap" }, r.date_reported),
          el("td", {}, el("a", { href: r.source_url }, host(r.source_url)))))))),
      earlier ? el("p", { class: "note" }, `${earlier} earlier score${earlier === 1 ? " was" : "s were"} replaced by newer ones from the same source; Explore's “Who reported what” lists them.`) : "");
  }
  $("why-m").addEventListener("change", (e) => update((s) => { s.dm = e.target.value; s.db = ""; }));
  $("why-b").addEventListener("change", (e) => update((s) => (s.db = e.target.value)));

  function render() {
    fitOut = null;
    renderViews();
    renderDisagree();
    renderCostView();
    renderCompare();
    renderFit();
    renderSmallest();
    renderControls();
    renderSummary();
    renderSystems();
    renderFilters();
    renderProfiles();
    renderRequirements();
    renderResults();
    renderTrends();
    renderCost();
    renderNext();
    renderDirectory();
    renderSources();
    renderChangelog();
    window.linkTerms(document.querySelector(".wrap")); // P7.3: first use per section links to the glossary
  }

  // ---- controls that live outside the re-rendered parts ------------------
  $("preset").addEventListener("change", (e) =>
    update((s) => {
      s.preset = e.target.value;
      s.models = new Set(watch.presets[s.preset].models);
      s.showAll = false; // a preset is a choice of models: it replaces "All models"
    })
  );
  $("model-find").addEventListener("input", (e) => { modelFind = e.target.value; renderSystems(); });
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
  // the theme button lives in theme.js (shared with the guide pages); the choice is saved in the
  // browser, so it is dropped from the link, and the charts redraw with the new colours
  document.addEventListener("themechange", () => update((s) => (s.theme = "")));
  $("charts").addEventListener("click", () => update((s) => (s.noCharts = !s.noCharts)));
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
  window.addEventListener("hashchange", applyHash);
  $("cq").addEventListener("change", (e) => update((s) => (s.cq = e.target.value)));
  $("drill-family").addEventListener("change", (e) => update((s) => (s.fd = e.target.value)));
  $("hm").addEventListener("change", (e) => update((s) => { s.hm = e.target.value; s.hs = []; }));
  // charts are redrawn once the fonts load; P7b.7: the redrawn sections get their glossary links again
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { renderProfiles(); renderTrends(); window.linkTerms(document.querySelector(".wrap")); });
  const reqInputs = [
    ["r-lic", "licence"], ["r-use", "use"], ["r-region", "region"], ["r-quant", "quant"], ["r-ctx", "context"],
    ["r-rank", "rank"], ["r-scaf", "scaffold"], ["r-after", "after"],
    ["r-act", "maxActive", "input"], ["r-budget", "budget", "input"], ["r-mem", "memory", "input"],
  ];
  // "Open weights" and "How will you run it?" (P7b.3) are one setting seen from two places
  $("fit-run").addEventListener("change", (e) => update((s) => {
    s.req.run = e.target.value;
    s.req.openWeights = e.target.value === "own";
  }));
  const fitInputs = [
    ["fit-mem", "memory", "input"], ["fit-budget", "budget", "input"], ["fit-after", "after"],
    ["fit-lic", "licence"], ["fit-use", "use"], ["fit-region", "region"], ["fit-quant", "quant"], ["fit-ctx", "context"], ["fit-rank", "rank"],
  ];
  for (const [id, key, event = "change"] of fitInputs) $(id).addEventListener(event, (e) => update((s) => (s.req[key] = e.target.value)));
  for (const [id, key, event = "change", read = (e) => e.target.value] of reqInputs) {
    $(id).addEventListener(event, (e) => update((s) => (s.req[key] = read(e))));
  } // a pasted link, or back/forward

  // Explore: each section card gets a way back to the index (P7b.7 follow-up)
  for (const sec of document.querySelectorAll("#view-explore section[id]")) {
    sec.append(el("a", { class: "to-index", href: "#explore-index", "data-section": "explore-index" }, "↑ Index"));
  }

  applyHash();
})();
