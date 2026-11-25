"""How much memory a model needs to run locally (D20, answering Q2).

memory = weights + KV cache + overhead, where
- weights  = params_total x bits per weight / 8 (GB, params in billions);
- KV cache = 2 x layers x kv_heads x head_dim x context x 2 bytes, or for
  latent attention (MLA) layers x (kv_lora_rank + rope_dim) x context x 2 bytes;
- overhead = 10% of (weights + KV cache).
A memory figure a source states for that quantisation is used as is. Without
architecture numbers only the weights are known: a lower bound, never a pass.
The page (assets/app.js) computes the same thing with the constants below,
which build.py passes to it, and tests/test_page.py checks they agree.
"""

import re
from dataclasses import dataclass

BITS = {"16-bit": 16, "8-bit": 8.5, "4-bit": 4.5}  # bits per weight, GGUF-like
OVERHEAD = 0.10
KV_BYTES = 2  # fp16 cache

_QUANT = [
    ("16-bit", r"bf16|fp16|f16|16[- ]?bit"),
    ("8-bit", r"int8|fp8|q8\w*|8[- ]?bit"),
    ("4-bit", r"int4|fp4|q4\w*|4[- ]?bit|awq|gptq"),
]


def bits_key(text: str | None) -> str | None:
    """'Q4_K_M', 'int4', '4-bit' -> '4-bit'; None when the quantisation is not named."""
    t = (text or "").casefold()
    for key, pattern in _QUANT:
        if re.search(rf"(^|[^a-z0-9])({pattern})($|[^a-z0-9])", t):
            return key
    return None


@dataclass
class Estimate:
    gb: float
    kind: str  # "stated", "estimate" or "lower-bound"
    weights: float | None = None
    kv: float | None = None


def kv_cache_gb(arch, context: int) -> float | None:
    if arch is None or not arch.layers:
        return None
    if arch.kv_lora_rank and arch.rope_dim:
        per_token = arch.layers * (arch.kv_lora_rank + arch.rope_dim)
    elif arch.kv_heads and arch.head_dim:
        per_token = 2 * arch.layers * arch.kv_heads * arch.head_dim
    else:
        return None
    return per_token * context * KV_BYTES / 1e9


def estimate(model, quant: str, context: int) -> Estimate | None:
    if quant in model.memory_gb:
        return Estimate(model.memory_gb[quant], "stated")
    if not model.params_total:
        return None
    weights = model.params_total * BITS[quant] / 8
    kv = kv_cache_gb(model.architecture, context)
    if kv is None:
        return Estimate(round(weights, 1), "lower-bound", weights=weights)
    total = (weights + kv) * (1 + OVERHEAD)
    return Estimate(round(total, 1), "estimate", weights=weights, kv=kv)
