// "Why rankings disagree" (P7.2): each cause is illustrated with a case picked
// from the data by a fixed rule (largest gap, ties by name), so the examples
// update with the data and are never invented. Describes, never judges (D12).
(function () {
  "use strict";
  const G = window.GUIDE;
  if (!G) return;
  const { data, $, el, fmt, modelName, scaffoldName, benchName, WHO, liveLink, benchmarks } = G;
  const rows = data.results.filter((r) => r.latest);

  const setting = (r) => [r.benchmark_id, r.benchmark_version, r.split || "", r.metric, r.k || ""].join("|");
  const settingText = (r) =>
    [benchName(r.benchmark_id), r.benchmark_version !== "unversioned" ? r.benchmark_version : null,
      r.split ? `${r.split} split` : null, r.metric.replace(/_/g, " ")].filter(Boolean).join(" · ");
  const gap = (list) => Math.max(...list.map((r) => r.score)) - Math.min(...list.map((r) => r.score));

  // Group rows by a key, keep groups whose rows differ on `vary`, return the one with the largest gap.
  function pick(keyOf, vary) {
    const groups = new Map();
    for (const r of rows) {
      const k = keyOf(r);
      if (k === null) continue;
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k).push(r);
    }
    let best = null;
    for (const [k, list] of groups) {
      if (new Set(list.map(vary)).size < 2) continue;
      const g = gap(list);
      if (!best || g > best.gap || (g === best.gap && k < best.key)) best = { key: k, gap: g, list };
    }
    return best;
  }

  const COLS = {
    model: ["Model", (r) => modelName(r.model_id)],
    scaffold: ["Scaffold", (r) => scaffoldName(r.scaffold_id)],
    effort: ["Effort / budget", (r) => r.effort || "not stated"],
    split: ["Version · split", (r) => [r.benchmark_version, r.split].filter((x) => x && x !== "unversioned").join(" · ") || "–"],
    who: ["Reported by", (r) => WHO[r.reported_by] || r.reported_by],
    date: ["Reported", (r) => r.date_reported],
    score: ["Score", (r) => fmt(r.score)],
  };

  function table(list, cols, caption) {
    const sorted = [...list].sort((a, b) => b.score - a.score);
    return el("div", { class: "table-x" }, el("table", { class: "req example" },
      el("caption", {}, caption),
      el("thead", {}, el("tr", {}, ...cols.map((c) => el("th", { scope: "col" }, COLS[c][0])), el("th", { scope: "col" }, ""))),
      el("tbody", {}, ...sorted.map((r) => el("tr", {},
        ...cols.map((c) => el("td", { class: c === "score" ? "num" : "" }, COLS[c][1](r))),
        el("td", {}, liveLink(r.model_id, r.benchmark_id, "who reported what")))))));
  }

  const none = () => el("p", { class: "empty" }, "No example in the current data.");
  const gapLine = (p) => el("p", { class: "gap" }, `Gap: ${fmt(+p.gap.toFixed(2))} points between the highest and lowest score above.`);

  function render(id, found, cols, caption) {
    $(id).replaceChildren(...(found ? [table(found.list, cols, caption(found.list[0])), gapLine(found)] : [none()]));
  }

  // 1. Scaffold: same model, effort, reporter and setting; only the (named) scaffold differs.
  const scaffold = pick(
    (r) => (r.scaffold_id === "unspecified" ? null : [r.model_id, r.effort || "", r.reported_by, setting(r)].join("~")),
    (r) => r.scaffold_id);
  render("ex-scaffold", scaffold, ["scaffold", "who", "date", "score"],
    (r) => `${modelName(r.model_id)}, effort ${r.effort || "not stated"}, on ${settingText(r)}`);

  // 2. Version or split: same system, reporter and benchmark, different version or split.
  const split = pick(
    (r) => [r.model_id, r.effort || "", r.scaffold_id, r.reported_by, r.benchmark_id, r.metric, r.k || ""].join("~"),
    (r) => `${r.benchmark_version}|${r.split || ""}`);
  render("ex-split", split, ["split", "who", "date", "score"],
    (r) => `${modelName(r.model_id)} with ${scaffoldName(r.scaffold_id)} on ${benchName(r.benchmark_id)}`);

  // 3. Budget: same model, scaffold, reporter and setting; only the effort or time budget differs.
  const budget = pick((r) => [r.model_id, r.scaffold_id, r.reported_by, setting(r)].join("~"), (r) => r.effort || "");
  render("ex-budget", budget, ["effort", "who", "date", "score"],
    (r) => `${modelName(r.model_id)} with ${scaffoldName(r.scaffold_id)} on ${settingText(r)}`);

  // 4. Who reported it: same model and setting, reported by the vendor and by someone else.
  const who = pick((r) => [r.model_id, setting(r)].join("~"), (r) => (r.reported_by === "self" ? "self" : "other"));
  render("ex-who", who, ["who", "scaffold", "effort", "date", "score"],
    (r) => `${modelName(r.model_id)} on ${settingText(r)}`);

  // 5. Date and contamination: the same models on a contamination-prone and a
  //    contamination-resistant benchmark of the same family (primary metric, best system each).
  function contamination() {
    const prim = rows.filter((r) => benchmarks[r.benchmark_id] && r.metric === benchmarks[r.benchmark_id].primary_metric);
    const bestOf = {};
    for (const r of prim) {
      const k = `${r.model_id}~${r.benchmark_id}`;
      if (!bestOf[k] || r.score > bestOf[k].score) bestOf[k] = r;
    }
    let found = null;
    for (const open of data.benchmarks.filter((b) => !b.contamination_resistant)) {
      for (const closed of data.benchmarks.filter((b) => b.contamination_resistant && b.family === open.family)) {
        const both = data.models.map((m) => [bestOf[`${m.id}~${open.id}`], bestOf[`${m.id}~${closed.id}`]]).filter(([a, b]) => a && b);
        if (both.length && (!found || both.length > found.both.length)) found = { open, closed, both };
      }
    }
    if (!found) return $("ex-contamination").replaceChildren(none());
    const { open, closed, both } = found;
    both.sort((x, y) => modelName(x[0].model_id).localeCompare(modelName(y[0].model_id)));
    const cell = (r) => el("td", { class: "num" }, fmt(r.score), el("span", { class: "muted small" }, ` (${r.date_reported})`));
    $("ex-contamination").replaceChildren(el("div", { class: "table-x" }, el("table", { class: "req example" },
      el("caption", {}, `${both.length} models with a score on both ${open.name} and ${closed.name} (${G.families[open.family].name}); best system each, report date in brackets`),
      el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Model"),
        el("th", { scope: "col" }, `${open.name} (public tasks)`),
        el("th", { scope: "col" }, `${closed.name} (contamination-resistant)`), el("th", { scope: "col" }, ""))),
      el("tbody", {}, ...both.map(([a, b]) => el("tr", {}, el("td", {}, modelName(a.model_id)), cell(a), cell(b),
        el("td", {}, liveLink(a.model_id, null))))))));
  }
  contamination();
})();
