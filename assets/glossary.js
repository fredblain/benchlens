// Glossary page (P7.3): data/glossary.yaml, alphabetical, one anchor per term.
(function () {
  "use strict";
  const G = window.GUIDE;
  if (!G) return;
  const { data, $, el } = G;
  const terms = data.glossary || [];
  const byId = Object.fromEntries(terms.map((t) => [t.id, t]));
  if (!terms.length) {
    $("glossary").replaceWith(el("p", { class: "empty" }, "No glossary entries yet."));
    return;
  }
  $("glossary").replaceChildren(...terms.flatMap((t) => [
    el("dt", { id: t.id }, el("a", { class: "anchor", href: `#${t.id}` }, t.term)),
    el("dd", {},
      el("p", {}, t.definition),
      t.aliases && t.aliases.length ? el("p", { class: "muted small" }, `Also written: ${t.aliases.join(", ")}.`) : null,
      t.see_also && t.see_also.length
        ? el("p", { class: "small" }, "See also: ",
          ...t.see_also.flatMap((id, i) => [i ? ", " : null, el("a", { href: `#${id}` }, byId[id].term)]).filter(Boolean))
        : null,
      t.sources && t.sources.length
        ? el("p", { class: "small" }, "Source: ",
          ...t.sources.flatMap((u, i) => [i ? ", " : null, el("a", { href: u }, new URL(u).hostname.replace(/^www\./, "") + new URL(u).pathname)]).filter(Boolean))
        : null),
  ]));
  if (location.hash.length > 1) {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)).split("&")[0]);
    if (target) target.scrollIntoView();
  }
})();
