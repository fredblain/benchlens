// Families page (P7.6): one section per family in radar order, from data.
(function () {
  "use strict";
  const G = window.GUIDE;
  if (!G) return;
  const { data, $, el, benchName } = G;
  const latest = data.results.filter((r) => r.latest);
  const counts = (b) => latest.filter((r) => r.benchmark_id === b.id).length;
  // the radar rule (D3a): at least RADAR_MIN active, current benchmarks, counted once per lineage
  const RADAR_MIN = data.meta.radar_min_benchmarks || 1;
  const eligible = (b) => b.status === "active" && !(b.succeeded_by || []).length;
  $("family-list").replaceChildren(...data.families.map((f) => {
    const list = data.benchmarks.filter((b) => b.family === f.id).sort((a, b) => a.name.localeCompare(b.name));
    const lineages = new Set(list.filter(eligible).map((b) => b.lineage)).size;
    const results = list.reduce((n, b) => n + counts(b), 0);
    const radar = f.on_radar === false
      ? "Not drawn on the radar: kept as a baseline."
      : lineages >= RADAR_MIN
        ? `On the radar (${lineages} active benchmark${lineages === 1 ? "" : "s"}).`
        : `Not on the radar yet: it needs at least ${RADAR_MIN} active benchmark${RADAR_MIN === 1 ? "" : "s"} and has ${lineages}.`;
    return el("section", { id: f.id, "aria-labelledby": `${f.id}-h` },
      el("h2", { id: `${f.id}-h` }, el("span", { class: "swatch", style: `--c: var(--f-${f.id})`, "aria-hidden": "true" }), f.name),
      el("dl", { class: "spec family-spec" },
        el("dt", {}, "The agent must"), el("dd", {}, f.description),
        el("dt", {}, "Why it is a separate kind of work"), el("dd", {}, f.why),
        el("dt", {}, "Benchmarks"), el("dd", {}, list.length
          ? list.flatMap((b, i) => [i ? ", " : null, el("a", { href: `index.html#at=${encodeURIComponent(b.id)}` }, benchName(b.id))]).filter(Boolean)
          : el("span", { class: "muted" }, "none tracked yet")),
        el("dt", {}, "Results"), el("dd", {}, `${results} tracked`),
        el("dt", {}, "Radar"), el("dd", {}, radar)));
  }));
  if (location.hash.length > 1) {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)).split("&")[0]);
    if (target) target.scrollIntoView();
  }
})();
