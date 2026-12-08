---
name: add-source
description: Register a new results source (leaderboard, aggregator, model card, paper or feed) in sources.yaml for the agentic-landscape tracker. Use whenever Fred gives a leaderboard or results URL to track, says "add a source", "/add-source", "track this board", or asks to register where benchmark numbers come from.
---

# add-source

`sources.yaml` (repo root) is the registry that fetchers are driven by. This skill adds one entry to it. It never fetches results into `data/`: fetchers write raw snapshots, and only reviewed rows reach `data/` (see CLAUDE.md).

## 1. Look at the source (read-only)
Open the URL Fred gave you (web fetch). Work out:
- **what it reports:** which benchmarks, and whether those exist in `data/benchmarks.yaml`;
- **the best machine-readable route.** Prefer published data over rendered pages, because pages change layout and often render tables with JavaScript. A static JSON or CSV file behind the page, a Hugging Face dataset, or a GitHub file is better than HTML. If only a messy page exists, the method is `llm-extract`.
- **who publishes the numbers.** This sets `trust` (D2 in docs/decisions.md):
  - `primary`: the benchmark's maintainers;
  - `aggregator`: a third party collecting others' numbers;
  - `self-reported`: the model or agent vendor.

## 2. Draft the entry
Fields (validated by `landscape/schema.py`, class `Source`):

```yaml
- id: <slug, unique>
  name: <human name>
  url: <what the fetcher reads>
  homepage: <human-facing page, if different>   # optional
  kind: leaderboard | aggregator | model-card | paper | feed
  method: hf-dataset | json-api | github | html | llm-extract
  benchmarks: [<ids from data/benchmarks.yaml>]
  trust: primary | aggregator | self-reported
  enabled: true
  notes: <anything a fetcher author must know: JS rendering, date semantics, closed board, …>
  volatile: [<regex>, …]   # optional: parts that change on every request (render timestamps, nonces); ignored when hashing
```

If the source reports a benchmark that is not in `data/benchmarks.yaml`, do not invent one. Say so, and suggest adding the benchmark first: a new benchmark needs its family (D3a) and properties (D3e) confirmed by Fred.

## 3. Show, then write
Show Fred the proposed entry and the reasons for `method` and `trust`. Write to `sources.yaml` only after his ok. Then run `uv run landscape validate` and report its output.

## 4. Fetcher
Fetchers are per method, not per source: `FETCHERS` in `landscape/fetch/__init__.py` maps each method to a function `get(url) -> (status, content)`.
- **If the method is already in `FETCHERS`:** nothing to write. The new source is fetched by the existing function.
- **If not:**
  1. Scaffold `landscape/fetch/<method>.py`, following the pattern of `landscape/fetch/http.py`.
  2. Register it in `FETCHERS`.
  3. Add a test like `tests/test_fetch.py`, using its local `server` fixture, so no network is needed.

  Show the code before writing it, like the entry. Keep politeness (user agent, rate limits, robots.txt) in the shared settings rather than per fetcher.

## 5. Parser
A source that reports results is read only if it has a parser (`PARSERS` in `landscape/parse/__init__.py`, keyed by source id) or its method is `llm-extract`. Without one, `parse` skips it silently; `landscape validate` names it. For a `json-api`, `github`, `html` or `download` source, write `landscape/parse/<name>.py` following `fea_bench.py`, register it and add a test, showing the code first.

The real fetch happens at the next update run, not here. Fetchers only write `snapshots/`, never `data/`.
