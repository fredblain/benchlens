// The open data download line (P7c.6), shared by Explore's Sources section and
// method.html: the files `landscape build` writes into data/, their sizes, the date
// and the licence, all from data.meta.download. Nothing here is hand-written.
(function () {
  "use strict";
  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) node.setAttribute(k, v);
    for (const c of children.flat()) if (c !== null && c !== undefined) node.append(c);
    return node;
  }
  window.downloadLine = function () {
    const data = window.LANDSCAPE;
    const d = data && data.meta.download;
    if (!d) return null;
    const kb = (n) => `${Math.max(1, Math.round(n / 1024))} KB`;
    const label = (f) => (f.name.endsWith(".csv") ? "results as CSV" : "everything as JSON");
    return el("span", {}, el("b", {}, "Download the data: "),
      ...d.files.flatMap((f, i) => [i ? ", " : "", el("a", { href: `data/${f.name}`, download: f.name, "data-file": f.name }, label(f)), ` (${kb(f.bytes)})`]),
      `. The reviewed data as of ${data.meta.as_of}, free and without an account, under `, el("a", { href: d.licence_url }, d.licence),
      " (credit BenchLens). Each score keeps its source link, and that source's own terms apply to its numbers.");
  };
})();
