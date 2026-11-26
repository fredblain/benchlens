// Glossary links (P7.3): the first use of each term (or alias) in a section links
// to glossary.html#<id>. Runs on plain text only: never inside links, buttons,
// form labels, headings or charts, so nothing interactive changes. Idempotent:
// a section that already links a term is left alone, so it can run after every render.
(function () {
  "use strict";
  const data = window.LANDSCAPE;
  const terms = (data && data.glossary) || [];
  if (!terms.length) {
    window.linkTerms = () => {};
    return;
  }
  const escape = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const spellings = terms
    .flatMap((t) => [t.term, ...(t.aliases || [])].map((s) => ({ s, id: t.id })))
    .sort((a, b) => b.s.length - a.s.length);
  const idOf = Object.fromEntries(spellings.map((x) => [x.s.toLowerCase(), x.id]));
  const pattern = new RegExp(`(^|[^\\w@-])(${spellings.map((x) => escape(x.s)).join("|")})(?=$|[^\\w@-])`, "i");
  const SKIP = new Set(["A", "BUTTON", "LABEL", "OPTION", "SELECT", "TEXTAREA", "SUMMARY", "H1", "H2", "H3", "H4",
    "SCRIPT", "STYLE", "CANVAS", "SVG", "NAV", "TH", "CAPTION", "LEGEND", "INPUT", "TIME"]);
  const name = (id) => terms.find((t) => t.id === id).term;

  function skipped(node, root) {
    for (let n = node.parentNode; n && n !== root.parentNode; n = n.parentNode) {
      if (SKIP.has(n.nodeName.toUpperCase()) || (n.classList && n.classList.contains("no-terms"))) return true;
    }
    return false;
  }

  function linkIn(scope, href) {
    const done = new Set([...scope.querySelectorAll("a.term")].map((a) => a.dataset.term));
    const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
    const nodes = [];
    for (let n = walker.nextNode(); n; n = walker.nextNode()) nodes.push(n);
    for (const node of nodes) {
      if (!node.nodeValue.trim() || skipped(node, scope)) continue;
      let text = node.nodeValue;
      let rest = node;
      for (;;) {
        // find the first spelling in this text whose term isn't linked yet in this section
        let m = null;
        let offset = 0;
        let probe = text;
        while ((m = pattern.exec(probe))) {
          const id = idOf[m[2].toLowerCase()];
          if (!done.has(id)) break;
          offset += m.index + m[0].length;
          probe = probe.slice(m.index + m[0].length);
          m = null;
        }
        if (!m) break;
        const id = idOf[m[2].toLowerCase()];
        const start = offset + m.index + m[1].length;
        const word = rest.splitText(start);
        const after = word.splitText(m[2].length);
        const a = document.createElement("a");
        a.className = "term";
        a.href = `${href}#${id}`;
        a.dataset.term = id;
        a.title = `Glossary: ${name(id)}`;
        a.textContent = word.nodeValue;
        word.replaceWith(a);
        done.add(id);
        rest = after;
        text = after.nodeValue;
      }
    }
  }

  // Each <section> (or the root itself if it has none) is one scope.
  window.linkTerms = function (root, href = "glossary.html") {
    if (!root) return;
    const scopes = root.querySelectorAll("section");
    for (const scope of scopes.length ? scopes : [root]) linkIn(scope, href);
  };
})();
