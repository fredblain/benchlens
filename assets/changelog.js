// Changelog page (P6.4): accepted changes grouped by date, newest first; the last 5 dates open.
(function () {
  "use strict";
  const G = window.GUIDE;
  if (!G) return;
  const { data, $, el, models } = G;
  const OPEN_DATES = 5;
  const items = data.changelog || [];
  const weeks = data.lectures || [];

  // P7.4: frozen copies for course weeks, newest first
  $("lectures").replaceChildren(...(weeks.length
    ? [el("h2", {}, "Frozen copies for lectures"),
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
  const day = ([d, list]) => el("div", { class: "change-day" },
    el("h3", { class: "sub" }, el("time", { datetime: d }, d)),
    el("ul", { class: "plain" }, ...list.map((c) => el("li", {}, c.text,
      ...(c.models || []).filter((m) => models[m]).map((m) =>
        el("a", { class: "change-link", href: `index.html#all=1&m=${encodeURIComponent(m)}`, "aria-label": `Show ${models[m].name} in all views` }, "show"))))));
  const days = [...byDate];
  const older = days.slice(OPEN_DATES);
  $("changes").replaceChildren(...days.slice(0, OPEN_DATES).map(day),
    ...(older.length ? [el("details", { class: "change-older" }, el("summary", {}, `Show older (${older.length} dates)`), ...older.map(day))] : []));
})();
