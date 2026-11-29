// "How the numbers are made" (P7c.4): each rule's worked example is computed at build
// time by landscape/method.py (data.method) from the same rows the page shows; this
// script only lays it out. Each shown number carries data-ex="<path>" so a test can
// check it against the Python computation. Never invents an example.
(function () {
  "use strict";
  const G = window.GUIDE;
  if (!G) return;
  const { data, $, el, fmt, scaffoldName, WHO } = G;
  const ex = data.method || {};

  const num = (path, value, text) => el("span", { class: "num", "data-ex": path }, text !== undefined ? text : fmt(value));
  const none = () => el("p", { class: "empty" }, "No example in the current data.");
  const box = (...children) => el("div", { class: "worked" }, ...children);
  const table = (caption, head, rows) =>
    el("div", { class: "table-x" }, el("table", { class: "req example" },
      el("caption", {}, caption),
      el("thead", {}, el("tr", {}, ...head.map((h) => el("th", { scope: "col" }, h)))),
      el("tbody", {}, ...rows.map((cells) => el("tr", {}, ...cells.map((c) => el("td", { class: typeof c === "object" && c.dataset && c.dataset.ex ? "num" : "" }, c)))))));
  const put = (id, content) => $(id).replaceChildren(...(content ? [content] : [none()]));

  // D2: who reported the latest results; link-only sources listed by name
  const s = ex.sources;
  put("ex-sources", s && box(
    el("p", {}, "Today the data holds ", num("sources.latest", s.latest), " latest results: ",
      num("sources.maintainer", s.maintainer || 0), " from benchmark maintainers, ",
      num("sources.independent", s.independent || 0), " from independent groups and ",
      num("sources.self", s.self || 0), " self-reported."),
    (() => {
      const linked = (data.sources || []).filter((x) => x.numbers === false);
      return linked.length ? el("p", {}, "Linked but not copied (their terms do not allow reuse): ",
        ...linked.flatMap((x, i) => [i ? ", " : "", el("a", { href: x.url }, x.name)]), ".") : null;
    })()));

  // D17: the canonical case, else the closest real case (same pair, different setups)
  const c = ex.canonical, nc = ex.not_conflict;
  if (c) {
    put("ex-canonical", box(
      table(`${c.model} on ${c.benchmark}: one setup, several sources`, ["Reported by", "Source type", "Reported", "Where", "Score", ""],
        c.rows.map((r, i) => [WHO[r.reported_by] || r.reported_by, r.source_type, r.date, r.host,
          num(`canonical.rows.${i}.score`, r.score), r.canonical ? "used" : ""])),
      el("p", { class: "gap" }, "Gap: ", num("canonical.gap", c.gap), " points.")));
  } else if (nc) {
    put("ex-canonical", box(
      el("p", {}, "No two sources report exactly the same setup in the current data, so no row has had to be chosen yet. The closest case is two sources on one model and benchmark with different setups: both are kept, and it is not a conflict."),
      table(`${nc.model} on ${nc.benchmark}`, ["Reported by", "Agent harness", "Effort", "Where", "Score"],
        nc.rows.map((r, i) => [WHO[r.reported_by] || r.reported_by, scaffoldName(r.scaffold), r.effort || "not stated", r.host,
          num(`not_conflict.rows.${i}.score`, r.score)])),
      el("p", { class: "gap" }, "Gap: ", num("not_conflict.gap", nc.gap), " points, explained by the setup, not by disagreement.")));
  } else put("ex-canonical", null);

  // D3c: a replaced benchmark
  const rp = ex.replaced;
  put("ex-counts", rp && box(el("p", {}, `${rp.name} has been replaced by ${rp.by.join(", ")}. Its `,
    num("replaced.rows", rp.rows), ` latest ${rp.rows === 1 ? "result is" : "results are"} still listed, but ${rp.rows === 1 ? "it does" : "they do"} not count towards its task type.`)));

  // D5: one model's value on one task type, benchmark by benchmark
  const sh = ex.share;
  put("ex-share", sh && box(
    table(`${sh.model}, ${sh.family}`, ["Benchmark", "Its score", "Best tracked score", "Share of best"],
      sh.parts.map((p, i) => [p.benchmark, num(`share.parts.${i}.score`, p.score), num(`share.parts.${i}.best`, p.best),
        num(`share.parts.${i}.share`, p.share, `${fmt(p.share)}%`)])),
    el("p", {}, "Mean of the shares: ", num("share.value", sh.value, `${sh.value}%`), ", on ",
      num("share.n", sh.n), " of ", num("share.m", sh.m), " counted benchmarks (coverage ", `${sh.n}/${sh.m}`, ").")));

  // D3a: which task types are axes today
  const ax = ex.axes;
  put("ex-axes", ax && box(el("p", {}, "Radar axes today: ", ax.drawn.join(", ") || "none", ".",
    ax.not_yet.length ? ` Not yet an axis (no active benchmark): ${ax.not_yet.join(", ")}.` : "")));

  // P7c.5: how the confidence words fall today
  const ce = ex.certainty;
  put("ex-uncertainty", ce && box(el("p", {}, "Today, of ", num("certainty.values", ce.values), " model-level task-type values, ",
    num("certainty.high", ce.high), " read high, ", num("certainty.medium", ce.medium), " medium and ",
    num("certainty.low", ce.low), " low; ", num("certainty.ranges", ce.ranges),
    ` ${ce.ranges === 1 ? "shows" : "show"} a range, because sources rarely report exactly the same setup.`)));

  // P7c.6: the download line (assets/download.js)
  const dl = window.downloadLine ? window.downloadLine() : null;
  $("download-line").replaceChildren(...(dl ? [dl] : []));

  // D1: one model, several systems on one benchmark
  const sy = ex.systems;
  put("ex-systems", sy && box(
    table(`${sy.model} on ${sy.benchmark}: one model, ${sy.rows.length} systems`, ["Agent harness", "Effort", "Score"],
      sy.rows.map((r, i) => [scaffoldName(r.scaffold), r.effort || "not stated", num(`systems.rows.${i}.score`, r.score)])),
    el("p", {}, "At model level this benchmark shows ", num("systems.model_level", sy.model_level),
      ", the best of the systems above; at system level each row is its own entry.")));
})();
