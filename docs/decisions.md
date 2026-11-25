# Decisions log

Authoritative record of design decisions for the Agentic Coding Landscape project. Claude Code reads this before every step; if it conflicts with `docs/plan.md`, this file wins.

Status: `default` = recommended, not yet confirmed · `locked` = confirmed by Fred · `locked (fields)` = the data fields are confirmed, the behaviour is still default · `open` = still to decide.

| # | Decision | Choice | Status | Why |
| --- | --- | --- | --- | --- |
| D1 | Unit of comparison | System = model + effort setting + scaffold; views can aggregate to model | locked | Scaffold changes scores; it can't be recovered later |
| D2 | Self-reported vendor numbers | Include, flagged; a filter hides them | locked | Coverage for discovery, rigour on demand |
| D3 | Radar axes | One axis per capability family; click an axis to drill down to its benchmarks | locked | Stable shape; per-benchmark axes leave holes |
| D3a | Families | A family is the kind of task an agent must complete to succeed (not grading method, language or maintainer). Families are defined by us, never taken from sources; a property of benchmarks only. Fields: id, name, description, axis_order (fixed radar order), on_radar (false for function-level baseline). The pipeline may suggest a family for a new benchmark; Fred confirms in review; new families are added only by a recorded decision. Families (radar axes, in this axis_order): 1. Issue resolution: fix a reported bug in an existing repo; 2. Feature work and evolution: add or change behaviour in an existing codebase, possibly over many steps; 3. Build from a specification: create a program or library from a spec; 4. Terminal and environment: set up, configure and operate a system through the shell; 5. Codebase understanding: answer questions about an unfamiliar repo; 6. Testing: write tests that catch real bugs; 7. Performance engineering: make existing code faster without breaking it; 8. Front-end and apps: build or fix interfaces judged visually or by behaviour; 9. Data, ML and scientific code: analysis, ML experiments, research code. Baseline (on_radar: false): Function-level: write a single function. Radar rule: a family is drawn as an axis only when it has at least 2 active benchmarks; otherwise it appears in tables and drill-down only. Security is out of scope for now. | locked | — |
| D3b | One family per benchmark | Exactly one. Suites with distinct parts are split into separate benchmark entries linked by `suite`. Secondary aspects go into `tags`, used for filtering and explanation, never in scores. | locked | — |
| D3c | Eligibility | Radar and family scores use only benchmarks with status active, the current version of each `lineage`, and each benchmark's `primary_metric`. One score per system and benchmark: the canonical one (P3.3); if self-reported results are hidden, the next independent result, else missing. | locked (fields) | — |
| D3d | Drill-down | Clicking a family axis shows that family's benchmarks × selected systems with RAW scores, CI, reporter, version, coverage per system; older versions and saturated benchmarks greyed out. State kept in the URL. | default | — |
| D3e | Benchmark properties | Properties of how a benchmark is built are tags and filters, never families: contamination_resistant (bool), horizon (single-step / multi-step / long-horizon), interaction (autonomous / simulated-user), languages (list). 'Contamination-resistant', 'long-horizon' and 'iterative' are no longer families. | locked | — |
| D3f | Qualities | Qualities are measured across tasks and are not families: reliability (worst-of-k, pass^k), code quality (e.g. maintainability, degradation over iterations), integrity (gaming tests or reward hacking, from audits), efficiency (cost and time per task, see D14). Each benchmark declares which of its reported metrics map to which quality. First shown as table columns; a second 'how it behaves' radar comes later. | locked | — |
| D4 | History | Store every dated result from day one; show trends in v2 | locked | Free via git; can't be backfilled reliably |
| D5 | Score normalisation for radar | Fraction of best, i.e. score ÷ best tracked score on that benchmark (over ALL tracked systems, never the selection). Family score = equal-weight mean over eligible benchmarks (D3c). Coverage: 0% → gap; under 50% → hollow point with "n/m" label. | default | A system's radar shape must not change when other systems are added to or removed from the view |
| D6 | Language and environment | Python 3.12 with uv | locked | Matches the teaching stack; one lockfile |
| D7 | Data format | YAML for curated entities, JSON Lines for results, pydantic validation | locked | Hand-editable where curated, diffable everywhere |
| D8 | Page tech | Static HTML + vanilla JS + Chart.js; no framework | locked | Same spirit as LoopLab; no build toolchain |
| D9 | LLM extraction engine | Claude Code headless (`claude -p`); local Ollama as fallback | default | Strong at messy tables; Ollama for free reruns |
| D10 | Repo and URL | Own repo `agentic-landscape` (public), published under Fred's GitHub Pages site; URL path decided at P8.1 | locked | Keeps data history separate from the website repo |
| D11 | Watchlist and selection | Collect every system the sources report; display a subset. data/watchlist.yaml names models and scaffolds of interest plus named presets (e.g. research, teaching). The page opens on the watchlist, with a 'show all' toggle. One shared selection drives every view; selecting a model selects all its scaffold variants. | locked | Aggregators list 100+ models; only some matter for a given use |
| D12 | Audience and stance | Public, neutral reference for students, lecturers and researchers to find tools that fit their needs and understand why. The page shows data and never states recommendations or institutional verdicts. No exercises; explanations available throughout; lecturers can make dated snapshots. Privacy: all filtering runs in the browser; no accounts, analytics, cookies or server; user settings live only in the URL hash (and optionally browser local storage). | locked | — |
| D13 | Requirements | Model fields params_total, params_active, licence, licence_type (permissive / restricted / proprietary), download_size_gb per quantisation, local_runtime (Ollama tag, Hugging Face id), context_length. A requirements panel with (a) hard constraints: open weights, licence type and permitted use (research / commercial), max active params, data must stay local or in the EU (as stated by the provider), budget cap per month, released after; (b) user-side settings: my hardware memory (GB), tools I already have access to; (c) rank by: a family, a benchmark, or the mean of families. Ranking uses only benchmarks shared by all candidates, shown as "ranked on k shared benchmarks"; candidates without that coverage are listed separately. Each model shows its best reported system with the scaffold named; the user can fix a scaffold. The result becomes the shared selection (D11) and can be saved as a preset. | locked (fields) | — |
| D14 | Access options and cost | New entity AccessOption: id, model_id or system ref, type (local / api / subscription), provider, price, price_unit (per Mtok in/out, per month), usage_limits (text), data_region (as stated by provider), data_policy_url, docs_url, setup_url, as_of date, source_url. Four cost bases: free-local; already-have (user-marked, counts as 0); subscription per month; API $/task where a leaderboard reports it (estimates from tokens × price only if flagged as estimates). Pareto chart: quality (family score per D5) vs cost; continuous axis for API $/task; ordinal axis for access tiers (local, already have, subscription with monthly price, API). Non-dominated systems highlighted. | locked (fields) | — |
| D15 | Next steps | For each selected system, a panel listing its access options with: how to get access in one or two sentences, links to the official model docs, scaffold docs, data policy and pricing pages; for local models, the Ollama / Hugging Face id plus a link to one generic "run a model locally" page on the site. Link out rather than copy vendor docs. Data-region and licence information shown as "as stated by provider", with a note that the page is not legal advice. | default | — |
| D16 | Model variants | Distilled, quantised and fine-tuned versions are separate models, linked to their base with `base_model` (id), `variant` (distilled / quantised / fine-tuned) and, where it applies, `quantisation`. Results never transfer between a variant and its base: a variant is shown and ranked only on its own results. Download size per quantisation stays on each model (D13). | locked | The models students can run locally are mostly small variants; the base model's scores must not be shown as theirs |

## Scope and workflow (locked)

- Audience: see D12 (public, neutral reference for students, lecturers and researchers). Fred maintains the data.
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
| 2026-11-25 | D3a–d, D5, D12–D15 | D3a–d added, D5 revised, D12–D15 added |
| 2026-11-25 | Scope | Audience line now points to D12 |
| 2026-11-25 | D3a, D3b | Locked at P1.1 |
| 2026-11-25 | D3c, D13, D14 | Fields locked at P1.1; eligibility rules (P5.1), requirements panel (P4.7), cost bases and Pareto chart (P5.7) still default |
| 2026-11-25 | D14 fields | AccessOption `price` is a map {per_mtok_in, per_mtok_out, per_month} instead of `price` + `price_unit`; Model gains a display `name` |
| 2026-11-25 | D2, D4 | Locked at P1.2: self-reported rows kept with reported_by: self; results.jsonl append-only, a new date is a new row |
| 2026-11-25 | Result fields (P1.2) | Scores are percent 0–100; `k` is required for pass@k and mean@k, forbidden otherwise; scaffold_id is required (an explicit "unspecified" scaffold covers sources that name none) |
| 2026-11-25 | D3a, D3e, D3f | D3a family list revised; D3e and D3f added |
| 2026-11-25 | D3 | Locked at P1.4 |
| 2026-11-25 | Schema (P1.1, P1.2) | Caught up with D3e/D3f at P1.4: Benchmark gains contamination_resistant, horizon, interaction (required) and quality_metrics; Metric gains worst@k and pass^k (both need k). Radar rule counts one benchmark per lineage |
| 2026-11-25 | Schema (P1.5) | Metric gains medal_rate (MLE-bench Any Medal %) and test_pass_rate (Commit0); grading gains competition-metric |
| 2026-11-25 | Seed rules (P1.5) | When a source shows no result date, date_reported = the date the page was seen; scaffold major versions that the source calls not comparable are separate scaffolds (mini-swe-agent-v1/-v2); a harness the source doesn't name is `unspecified`; leaderboard submissions by agent builders are reported_by self |
| 2026-11-25 | D11 | Locked at P1.6. First watchlist: 6 models; presets research (default) and teaching; empty scaffolds = all scaffold variants |
| 2026-11-25 | D16 (Q2) | Model variants added (Q2 option c); memory-fit part of Q2 still open |
| 2026-11-25 | Access scope (P1.7) | First providers: first-party API and plans, local (Ollama / Hugging Face) for open weights, EU-region offers on AWS Bedrock, Google Vertex AI and Azure. Official pages only; facts seen only in summaries are not entered. Retired models get no access option and keep their results. Tiered prices: base tier in `price`, higher tier described in `usage_limits` |
| 2026-11-25 | Fetching (P2.5) | User agent `agentic-landscape/0.1` (repo URL at P8.1); robots.txt checked per host; ≥2 s between requests to one host; conditional GET with stored ETag / Last-Modified; unchanged content (304 or same hash) is never rewritten; no logins. Sources may list `volatile` regexes that are ignored when hashing (Terminal-Bench render timestamps). Snapshots stay in git; review past ~500 MB |
| 2026-11-25 | Discovery (P2.6) | 5 feeds (arXiv cs.SE RSS, SWE-bench data commits via GitHub API, OpenAI, DeepMind and Hugging Face blogs). Feeds are not snapshotted. `discovery/to-look-at.md` is an inbox: new runs add a dated section on top, runs with nothing new leave it alone. A feed's first run lists only the last 60 days. Feeds may set `match`, which also searches item categories (OpenAI: launches and research only; customer stories noted in sources.yaml for later). arXiv's API host and GitHub .atom feeds are excluded by their robots.txt; Anthropic has no feed. Fetcher fix: decompress gzip sent unasked |
| 2026-11-25 | Pricing sources (P2.7) | 9 sources (Anthropic, Claude plans, OpenAI, two Google model pages, Bedrock, two Hugging Face model APIs, Ollama). `Source.hash_on: text` hashes visible text for pages whose scripts change per request. Google's model pages keep prices in script data with many per-request tokens; accepted as a fresh snapshot each run. The "price change appears in CHANGES.md" check moves to P3.4 |
| 2026-11-25 | Results (P3.1) | MLE-bench time budgets other than the README's 24 h default go in `effort` (e.g. `12h`). Two P1.5 seed rows (MLEvolve, InternAgent) corrected in place to effort `12h`: a transcription fix, not a new result (D4) |
