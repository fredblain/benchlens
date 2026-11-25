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
```

If the source reports a benchmark that is not in `data/benchmarks.yaml`, do not invent one. Say so, and suggest adding the benchmark first: a new benchmark needs its family (D3a) and properties (D3e) confirmed by Fred.

## 3. Show, then write
Show Fred the proposed entry and the reasons for `method` and `trust`. Write to `sources.yaml` only after his ok. Then run `uv run landscape validate` and report its output.

## Not yet
From P2.2, this skill will also scaffold the fetcher in `landscape/fetch/<method>` and its test. Until P2.2 is done, stop after the entry is validated.
