// Sources page: every source the data comes from, with a search box (the list will grow).
(function () {
  "use strict";
  const G = window.GUIDE;
  if (!G) return;
  const { data, $, el, benchName } = G;

  const line = window.downloadLine ? window.downloadLine() : null; // P7c.6
  if (line) $("download").append(line);

  const linkedOnly = (s) => s.numbers === false;
  const sources = [...data.sources.filter((s) => !linkedOnly(s)), ...data.sources.filter(linkedOnly)];
  const items = sources.map((s) => {
    const reports = (s.benchmarks || []).map(benchName);
    const li = el("li", linkedOnly(s) ? { class: "link-only" } : {}, el("a", { href: s.url }, s.name),
      el("span", { class: "muted" }, linkedOnly(s)
        ? " (linked only: its terms do not allow reusing its numbers, so none appear here)"
        : ` (${s.kind}, ${s.trust})`),
      reports.length ? el("span", { class: "muted reports" }, ` · reports ${reports.join(", ")}`) : null);
    const text = [s.name, s.kind, s.trust, ...reports].join(" ").toLowerCase();
    return { li, text };
  });
  $("source-list").replaceChildren(...items.map((x) => x.li));

  function filter() {
    const words = $("source-find").value.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const x of items) {
      x.li.hidden = !words.every((w) => x.text.includes(w));
      if (!x.li.hidden) shown += 1;
    }
    $("source-count").textContent = !words.length ? `${items.length} sources`
      : shown ? `${shown} of ${items.length} sources` : "No source matches.";
  }
  $("source-find").addEventListener("input", filter);
  filter();
})();
