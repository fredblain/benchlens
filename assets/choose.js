// How to choose (P7.5): the memory example is computed from a real model in the
// data with the same formula as the requirements panel (D20).
(function () {
  "use strict";
  const G = window.GUIDE;
  if (!G) return;
  const { data, $, el } = G;
  const MEM = data.meta.memory;
  const QUANT = "4-bit";
  const CONTEXT = 32000;
  const candidates = data.models.filter((m) => m.open_weights && m.params_total)
    .sort((a, b) => a.params_total - b.params_total || a.name.localeCompare(b.name));
  // prefer a model whose architecture is known, so the example shows every part
  const known = (m) => m.architecture && m.architecture.layers;
  const m = candidates.find(known) || candidates[0];
  if (!m) {
    $("memory-example").replaceChildren(el("p", { class: "empty" }, "No open-weights model with a parameter count in the current data."));
    return;
  }
  const stated = m.memory_gb && m.memory_gb[QUANT];
  const weights = (m.params_total * MEM.bits[QUANT]) / 8;
  const r1 = (x) => Math.round(x * 10) / 10;
  const steps = [
    `${m.name} has ${m.params_total} billion parameters.`,
    `At ${QUANT} (${MEM.bits[QUANT]} bits per weight), the weights take ${m.params_total} × ${MEM.bits[QUANT]} ÷ 8 = ${r1(weights)} GB.`,
  ];
  const a = m.architecture || {};
  let per = null;
  if (a.layers && a.kv_lora_rank && a.rope_dim) per = a.layers * (a.kv_lora_rank + a.rope_dim);
  else if (a.layers && a.kv_heads && a.head_dim) per = 2 * a.layers * a.kv_heads * a.head_dim;
  if (per === null) {
    steps.push(`Its architecture numbers are not in the data, so the context memory cannot be computed: the panel shows ${r1(weights)} GB as a lower bound ("at least").`);
  } else {
    const kv = (per * CONTEXT * MEM.kv_bytes) / 1e9;
    steps.push(`With a ${CONTEXT / 1000}k-token context, the KV cache adds ${r1(kv)} GB; with ${MEM.overhead * 100}% overhead the estimate is ${r1((weights + kv) * (1 + MEM.overhead))} GB.`);
  }
  if (stated !== undefined && stated !== null) steps.push(`A source also states ${stated} GB at ${QUANT}; where that exists, the panel uses it instead.`);
  $("memory-example").replaceChildren(el("div", { class: "worked" },
    el("p", { class: "muted small" }, `Worked example from the data (${QUANT}, ${CONTEXT / 1000}k context):`),
    el("ol", {}, ...steps.map((s) => el("li", {}, s)))));
})();
