"""LLM extraction for messy pages (P3.2, D9): a page's text becomes candidate rows.

The model only proposes rows. Code then checks every row: its `source_quote` must
appear verbatim in the page, and its score must appear in that quote. A row that
fails is rejected as "unverified", never kept. Nothing is computed or inferred.

The engine is `claude -p` (D9). If it hits the usage limit, the run waits for the
reset and retries. Each page's answer is cached by content hash, so a rerun or a
restart never asks again for a page already done. Ollama is an explicit fallback.
"""

import hashlib
import json
import re
import subprocess
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

PROMPT = """You extract benchmark results from a web page for a research tracker.
The page text is on stdin. Return every benchmark result the page states.

Rules:
- One row per (model, benchmark, setting) score that the page states.
- Copy names as the page writes them. Include a benchmark version only if stated.
- score is the number exactly as printed, in percent (no rounding, no arithmetic).
- source_quote is the exact sentence or table cell the score comes from, copied
  character for character from the page text.
- Omit anything the page does not state. Never infer, compute or guess.
- published is the page's publication date (YYYY-MM-DD) if stated, with its quote.
"""

SCHEMA = {
    "type": "object",
    "properties": {
        "published": {"type": ["string", "null"]},
        "published_quote": {"type": ["string", "null"]},
        "rows": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "benchmark": {"type": "string"},
                    "version": {"type": ["string", "null"]},
                    "split": {"type": ["string", "null"]},
                    "model": {"type": "string"},
                    "effort": {"type": ["string", "null"]},
                    "scaffold": {"type": ["string", "null"]},
                    "metric": {"type": ["string", "null"]},
                    "score": {"type": "number"},
                    "k": {"type": ["integer", "null"]},
                    "source_quote": {"type": "string"},
                },
                "required": ["benchmark", "model", "score", "source_quote"],
            },
        },
    },
    "required": ["rows"],
}

FACT_FIELDS = [
    "per_mtok_in",
    "per_mtok_out",
    "per_month",
    "params_total",
    "params_active",
    "context_length",
    "licence",
    "download_size_gb",
    "memory_gb",
    "layers",
    "kv_heads",
    "head_dim",
    "kv_lora_rank",
    "rope_dim",
]

PRICING_PROMPT = """You extract prices and model facts from a provider's web page
for a research tracker. The page text is on stdin. Report only these models
(any spelling the page uses): {models}.

Fields:
- per_mtok_in / per_mtok_out: the standard price for input / output tokens (base
  tier: not batch, not cached, not a long-context surcharge), in USD.
- per_month: a subscription plan's monthly price in USD (offering = plan name).
- params_total / params_active: parameter counts. context_length: context window.
- licence: the licence name. download_size_gb: a download's size, with
  quantisation = the tag or file variant it belongs to (e.g. "671b").
- memory_gb: memory the page says the model needs to run, with quantisation as
  printed (e.g. "Q4_K_M", "int8", "bf16").
- layers / kv_heads / head_dim / kv_lora_rank / rope_dim: architecture numbers
  from a model config (num_hidden_layers, num_key_value_heads, head_dim,
  kv_lora_rank, qk_rope_head_dim).

Rules:
- model as the page writes it; type is api, subscription or local.
- value exactly as printed, without currency symbols; the unit as printed goes in
  unit (e.g. "per 1M tokens", "per 1K tokens", "K", "B", "GB").
- source_quote is the exact text the value comes from, copied character for
  character from the page text.
- Omit anything the page does not state. Never infer, compute or convert.
"""

PRICING_SCHEMA = {
    "type": "object",
    "properties": {
        "facts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "model": {"type": "string"},
                    "offering": {"type": ["string", "null"]},
                    "type": {"enum": ["api", "subscription", "local"]},
                    "field": {"enum": FACT_FIELDS},
                    "value": {"type": ["number", "string"]},
                    "unit": {"type": ["string", "null"]},
                    "quantisation": {"type": ["string", "null"]},
                    "source_quote": {"type": "string"},
                },
                "required": ["model", "type", "field", "value", "source_quote"],
            },
        }
    },
    "required": ["facts"],
}

LIMIT_TEXT = re.compile(
    r"usage limit|limit reached|rate limit|limit will reset", re.IGNORECASE
)
RESET_EPOCH = re.compile(r"\|(\d{10})\b")
RESET_CLOCK = re.compile(
    r"resets?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)", re.IGNORECASE
)
POLL = timedelta(minutes=15)
MARGIN = timedelta(minutes=2)
MAX_WAIT = timedelta(hours=6)


class UsageLimit(Exception):
    def __init__(self, message: str, reset: datetime | None):
        super().__init__(message)
        self.reset = reset


class ExtractError(RuntimeError):
    pass


def reset_time(message: str, now: datetime) -> datetime | None:
    """When the usage limit resets, if the message says so."""
    if m := RESET_EPOCH.search(message):
        return datetime.fromtimestamp(int(m.group(1)))
    if m := RESET_CLOCK.search(message):
        hour = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "pm" else 0)
        reset = now.replace(hour=hour, minute=int(m.group(2) or 0), second=0)
        return reset if reset > now else reset + timedelta(days=1)
    return None


def run_claude(
    text: str, runner=subprocess.run, prompt: str = PROMPT, schema: dict = SCHEMA
) -> dict:
    proc = runner(
        [
            "claude",
            "-p",
            prompt,
            "--output-format",
            "json",
            "--json-schema",
            json.dumps(schema),
        ],
        input=text,
        capture_output=True,
        text=True,
        timeout=900,
    )
    try:
        out = json.loads(proc.stdout)
    except json.JSONDecodeError:
        message = (proc.stderr or proc.stdout or "").strip()
        if LIMIT_TEXT.search(message):
            raise UsageLimit(message, reset_time(message, datetime.now())) from None
        raise ExtractError(f"claude -p failed: {message[:300]}") from None
    if out.get("is_error"):
        message = str(out.get("result", ""))
        if out.get("api_error_status") == 429 or LIMIT_TEXT.search(message):
            raise UsageLimit(message, reset_time(message, datetime.now()))
        raise ExtractError(f"claude -p error: {message[:300]}")
    return out["structured_output"]


def run_ollama(
    text: str, model: str = "qwen3.5:9b", prompt: str = PROMPT, schema: dict = SCHEMA
) -> dict:
    body = json.dumps(
        {
            "model": model,
            "stream": False,
            "format": schema,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": text},
            ],
        }
    ).encode()
    request = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.loads(json.loads(response.read())["message"]["content"])


def with_limit_retry(call, text: str, sleep=time.sleep, now=datetime.now, log=print):
    """Run `call`; on a usage limit, wait for the reset (or poll) and try again."""
    started = now()
    while True:
        try:
            return call(text)
        except UsageLimit as limit:
            wake = (limit.reset + MARGIN) if limit.reset else now() + POLL
            if wake - started > MAX_WAIT:
                raise ExtractError(
                    f"usage limit still in force after {MAX_WAIT}: {limit}"
                ) from None
            log(f"usage limit reached; waiting until {wake:%H:%M} then retrying")
            sleep(max((wake - now()).total_seconds(), 0))


def _norm(s: str) -> str:
    return " ".join(s.split())


def quote_check(row: dict, page_text: str, field: str = "score") -> str | None:
    """None if the row is backed by the page, else the reason it is not."""
    quote = _norm(row.get("source_quote") or "")
    if not quote or quote not in _norm(page_text):
        return "quote not found on the page"
    value = row[field]
    if isinstance(value, str):
        if _norm(value).casefold() not in quote.casefold():
            return f"{field} '{value}' not in its quote"
        return None
    shown = f"{value:g}"
    digits = quote.replace(",", "")  # 163,840 -> 163840
    if not any(v in digits for v in (shown, str(value))):
        return f"{field} {shown} not in its quote"
    return None


def cached_extract(
    page_text: str,
    cache: Path,
    engine: str = "claude",
    prompt: str = PROMPT,
    schema: dict = SCHEMA,
) -> dict:
    """The engine's answer for this exact text and prompt, from cache when done."""
    asked = page_text if prompt == PROMPT else f"{prompt}\n{page_text}"
    key = hashlib.sha256(f"{engine}\n{asked}".encode()).hexdigest()[:16]
    path = cache / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text())
    engine_call = run_claude if engine == "claude" else run_ollama

    def call(text):
        return engine_call(text, prompt=prompt, schema=schema)

    answer = with_limit_retry(call, page_text)
    cache.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(answer, indent=1) + "\n")
    return answer
