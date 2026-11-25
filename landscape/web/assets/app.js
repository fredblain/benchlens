// Placeholder (P4.1): reads window.LANDSCAPE, set by data.js, and lists what loaded.
(function () {
  "use strict";
  const data = window.LANDSCAPE;
  const asOf = document.getElementById("as-of");
  if (!data) {
    asOf.textContent = "data.js did not load: run `landscape build` again.";
    return;
  }
  asOf.textContent = "Data as of " + data.meta.as_of;
  const c = data.meta.counts;
  document.getElementById("counts").textContent =
    c.results + " results, " + c.benchmarks + " benchmarks, " + c.models +
    " models, " + c.scaffolds + " scaffolds, " + c.access + " access options";
  const perBenchmark = {};
  data.results.forEach(function (r) {
    perBenchmark[r.benchmark_id] = (perBenchmark[r.benchmark_id] || 0) + 1;
  });
  const list = document.getElementById("benchmarks");
  data.benchmarks.forEach(function (b) {
    const li = document.createElement("li");
    li.textContent = b.name + " (" + b.family_name + "): " +
      (perBenchmark[b.id] || 0) + " results";
    list.appendChild(li);
  });
})();
