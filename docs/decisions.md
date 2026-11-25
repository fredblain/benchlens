# Decisions log

Authoritative record of design decisions for the Agentic Coding Landscape project. Claude Code reads this before every step; if it conflicts with `docs/plan.md`, this file wins.

Status: `default` = recommended, not yet confirmed · `locked` = confirmed by Fred · `open` = still to decide.

| # | Decision | Choice | Status | Why |
| --- | --- | --- | --- | --- |
| D1 | Unit of comparison | System = model + effort setting + scaffold; views can aggregate to model | locked | Scaffold changes scores; it can't be recovered later |
| D2 | Self-reported vendor numbers | Include, flagged; a filter hides them | default | Coverage for discovery, rigour on demand |
| D3 | Radar axes | One axis per capability family; click an axis to drill down to its benchmarks | default | Stable shape; per-benchmark axes leave holes |
| D4 | History | Store every dated result from day one; show trends in v2 | default | Free via git; can't be backfilled reliably |
| D5 | Score normalisation for radar | Min-max per benchmark over ALL tracked systems, never over the current selection; family = mean of available benchmarks; coverage shown on the axis | default | A system's radar shape must not change when other systems are added to or removed from the view |
| D6 | Language and environment | Python 3.12 with uv | locked | Matches the teaching stack; one lockfile |
| D7 | Data format | YAML for curated entities, JSON Lines for results, pydantic validation | locked | Hand-editable where curated, diffable everywhere |
| D8 | Page tech | Static HTML + vanilla JS + Chart.js; no framework | locked | Same spirit as LoopLab; no build toolchain |
| D9 | LLM extraction engine | Claude Code headless (`claude -p`); local Ollama as fallback | default | Strong at messy tables; Ollama for free reruns |
| D10 | Repo and URL | Own repo `agentic-landscape` (public), published under Fred's GitHub Pages site; URL path decided at P8.1 | locked | Keeps data history separate from the website repo |
| D11 | Watchlist and selection | Collect every system the sources report; display a subset. data/watchlist.yaml names models and scaffolds of interest plus named presets (e.g. research, teaching). The page opens on the watchlist, with a 'show all' toggle. One shared selection drives every view; selecting a model selects all its scaffold variants. | default | Aggregators list 100+ models; only some matter for a given use |

## Scope and workflow (locked)

- Audience: Fred and colleagues in the department and research centre; two purposes, research and education.
- Scope: all agentic coding benchmarks for now; refine later.
- Automation: Fred runs the update manually and reviews every change before merge.
- Chat ↔ Claude Code handoff: files carried by hand in Phase 0; from Phase 1 the chat is linked to this folder through the Claude desktop app.

## Tooling (locked)

- ponytail v5.3.3: installed as a plugin at user scope (not committed to the repo); mode `full` (default); task ledger on, written locally to `~/.config/ponytail/band/`; no webhook.

## Change log

| Date | Decision | Change |
| --- | --- | --- |
| 2026-11-25 | D1, scope, workflow | Locked in chat |
| 2026-11-25 | D10 | Locked at P0.1: own repo `agentic-landscape`, public; URL path still to decide at P8.1 |
| 2026-11-25 | D6 | Locked at P0.2: Python 3.12 with uv |
| 2026-11-25 | D7 | Locked at P0.3: YAML for curated entities, JSON Lines for results, pydantic validation |
| 2026-11-25 | D8 | Locked at P0.3: static HTML + vanilla JS + Chart.js, no framework |
| 2026-11-25 | Tooling (Q1) | Locked at P0.5: ponytail at user scope, mode full, ledger on, no webhook |
| 2026-11-25 | D5, D11 | D5 revised, D11 added |
