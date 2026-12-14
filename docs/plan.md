# BenchLens (Agentic Coding Landscape) — Build Plan

Nov 25, 2026 · Fred Blain

The project is built in 10 phases (0–9), and no step runs until you have confirmed its configuration. Phases 0–6 give a working, publishable tracker; 7–8 add the teaching layer and publishing polish; 9 documents the project for whoever runs or extends it.

## How to use this plan

Every step follows the same five-beat gate. Claude Code enforces it through a rule in `CLAUDE.md` and a small project skill (`/next-step`, built in Phase 0).

1. **Config.** Claude Code prints the step's config block: the choices it is about to make, with defaults.
2. **Confirm.** You reply `ok`, or edit values. Nothing is written before this.
3. **Run.** Claude Code executes in plan mode first, then applies the change.
4. **Check.** The step's done-when test runs (a command, a validation, or a page you look at).
5. **Commit.** One commit per step, message prefixed with the step id (e.g. `P2.3 fetcher: terminal-bench`).

Each step below uses this template:

```yaml
step: P2.3
goal: Fetch Terminal-Bench 2.0 results
config:            # what you confirm
  source_id: terminal-bench-2
  method: hf-dataset   # hf-dataset | json-api | html | llm-extract
  cadence: manual
done_when: uv run landscape fetch terminal-bench-2 writes a dated snapshot
commit: "P2.3 fetcher: terminal-bench-2"
```

This file lives in the repo as `docs/plan.md`, with a checkbox per step. `/next-step` reads the first unticked step, prints its config, and waits.

## Decisions to lock before building

Sixteen decisions shape the code (D3 is detailed in D3a–f); each has a recommended default. They are kept in `docs/decisions.md`, which is the authoritative version if the two files ever differ.

| # | Decision | Recommended default | Why |
| --- | --- | --- | --- |
| D1 | Unit of comparison | System = model + effort setting + scaffold; views can aggregate to model | Scaffold changes scores; it can't be recovered later |
| D2 | Self-reported vendor numbers | Include, flagged; a filter hides them | Coverage for discovery, rigour on demand |
| D3 | Radar axes | One axis per capability family; click an axis to drill down to its benchmarks | Stable shape; per-benchmark axes leave holes |
| D3a | Families | A family is the kind of task an agent must complete to succeed (not grading method, language or maintainer). Families are defined by us, never taken from sources; a property of benchmarks only. Fields: id, name, description, axis_order (fixed radar order), on_radar (false for function-level baseline). The pipeline may suggest a family for a new benchmark; Fred confirms in review; new families are added only by a recorded decision. Families (radar axes, in this axis_order): 1. Issue resolution: fix a reported bug in an existing repo; 2. Feature work and evolution: add or change behaviour in an existing codebase, possibly over many steps; 3. Build from a specification: create a program or library from a spec; 4. Terminal and environment: set up, configure and operate a system through the shell; 5. Codebase understanding: answer questions about an unfamiliar repo; 6. Testing: write tests that catch real bugs; 7. Performance engineering: make existing code faster without breaking it; 8. Front-end and apps: build or fix interfaces judged visually or by behaviour; 9. Data, ML and scientific code: analysis, ML experiments, research code. Baseline (on_radar: false): Function-level: write a single function. Radar rule: a family is drawn as an axis only when it has at least 2 active benchmarks; otherwise it appears in tables and drill-down only. Security is out of scope for now. | — |
| D3b | One family per benchmark | Exactly one. Suites with distinct parts are split into separate benchmark entries linked by `suite`. Secondary aspects go into `tags`, used for filtering and explanation, never in scores. | — |
| D3c | Eligibility | Radar and family scores use only benchmarks with status active, the current version of each `lineage`, and each benchmark's `primary_metric`. One score per system and benchmark: the canonical one (P3.3); if self-reported results are hidden, the next independent result, else missing. | — |
| D3d | Drill-down | Clicking a family axis shows that family's benchmarks × selected systems with RAW scores, CI, reporter, version, coverage per system; older versions and saturated benchmarks greyed out. State kept in the URL. | — |
| D3e | Benchmark properties | Properties of how a benchmark is built are tags and filters, never families: contamination_resistant (bool), horizon (single-step / multi-step / long-horizon), interaction (autonomous / simulated-user), languages (list). 'Contamination-resistant', 'long-horizon' and 'iterative' are no longer families. | — |
| D3f | Qualities | Qualities are measured across tasks and are not families: reliability (worst-of-k, pass^k), code quality (e.g. maintainability, degradation over iterations), integrity (gaming tests or reward hacking, from audits), efficiency (cost and time per task, see D14). Each benchmark declares which of its reported metrics map to which quality. First shown as table columns; a second 'how it behaves' radar comes later. | — |
| D4 | History | Store every dated result from day one; show trends in v2 | Free via git; can't be backfilled reliably |
| D5 | Score normalisation for radar | Fraction of best, i.e. score ÷ best tracked score on that benchmark (over ALL tracked systems, never the selection). Family score = equal-weight mean over eligible benchmarks (D3c). Coverage: 0% → gap; under 50% → hollow point with "n/m" label. | A system's radar shape must not change when other systems are added to or removed from the view |
| D6 | Language and environment | Python 3.12 with uv | Matches your teaching stack; one lockfile |
| D7 | Data format | YAML for curated entities, JSON Lines for results, pydantic validation | Hand-editable where you curate, diffable everywhere |
| D8 | Page tech | Static HTML + vanilla JS + Chart.js; no framework | Same spirit as LoopLab; no build toolchain |
| D9 | LLM extraction engine | Claude Code headless (`claude -p`); local Ollama as fallback | Strong at messy tables; Ollama for free reruns |
| D10 | Repo and URL | Own repo, published under your GitHub Pages site | Keeps the data history separate from the website repo |
| D11 | Watchlist and selection | Collect every system the sources report; display a subset. data/watchlist.yaml names models and scaffolds of interest plus named presets (e.g. research, teaching). The page opens on the watchlist, with a 'show all' toggle. One shared selection drives every view; selecting a model selects all its scaffold variants. | Aggregators list 100+ models; only some matter for a given use |
| D12 | Audience and stance | Public, neutral reference for students, lecturers and researchers to find tools that fit their needs and understand why. The page shows data and never states recommendations or institutional verdicts. No exercises; explanations available throughout; lecturers can make dated snapshots. Privacy: all filtering runs in the browser; no accounts, analytics, cookies or server; user settings live only in the URL hash (and optionally browser local storage). | — |
| D13 | Requirements | Model fields params_total, params_active, licence, licence_type (permissive / restricted / proprietary), download_size_gb per quantisation, local_runtime (Ollama tag, Hugging Face id), context_length. A requirements panel with (a) hard constraints: open weights, licence type and permitted use (research / commercial), max active params, data must stay local or in the EU (as stated by the provider), budget cap per month, released after; (b) user-side settings: my hardware memory (GB), tools I already have access to; (c) rank by: a family, a benchmark, or the mean of families. Ranking uses only benchmarks shared by all candidates, shown as "ranked on k shared benchmarks"; candidates without that coverage are listed separately. Each model shows its best reported system with the scaffold named; the user can fix a scaffold. The result becomes the shared selection (D11) and can be saved as a preset. | — |
| D14 | Access options and cost | New entity AccessOption: id, model_id or system ref, type (local / api / subscription), provider, price, price_unit (per Mtok in/out, per month), usage_limits (text), data_region (as stated by provider), data_policy_url, docs_url, setup_url, as_of date, source_url. Four cost bases: free-local; already-have (user-marked, counts as 0); subscription per month; API $/task where a leaderboard reports it (estimates from tokens × price only if flagged as estimates). Pareto chart: quality (family score per D5) vs cost; continuous axis for API $/task; ordinal axis for access tiers (local, already have, subscription with monthly price, API). Non-dominated systems highlighted. | — |
| D15 | Next steps | For each selected system, a panel listing its access options with: how to get access in one or two sentences, links to the official model docs, scaffold docs, data policy and pricing pages; for local models, the Ollama / Hugging Face id plus a link to one generic "run a model locally" page on the site. Link out rather than copy vendor docs. Data-region and licence information shown as "as stated by provider", with a note that the page is not legal advice. | — |
| D16 | Model variants | Distilled, quantised and fine-tuned versions are separate models, linked to their base with `base_model` (id), `variant` (distilled / quantised / fine-tuned) and, where it applies, `quantisation`. Results never transfer between a variant and its base: a variant is shown and ranked only on its own results. Download size per quantisation stays on each model (D13). | The models students can run locally are mostly small variants; the base model's scores must not be shown as theirs |

Open question for D10: the exact path (e.g. a research section next to `edu/looplab`).

## Tools and skills map

Decisions and research stay in Claude chat; everything that touches the repo happens in Claude Code. The skills that matter most are frontend-design, skill-creator, ponytail, and four project skills you create yourself.

### Where each kind of work happens

| Work | Where | How |
| --- | --- | --- |
| Decisions, benchmark research, reviewing this plan | Claude chat (a Project) | Web search, the chat doc as decisions log |
| Turning a phase into concrete files | Claude Code | Plan mode, one step at a time |
| Writing code, fetchers, page | Claude Code | Terminal or claudecode.nvim |
| Messy-source extraction during updates | Claude Code headless | `claude -p` with the `extract-results` skill |
| Reviewing what changed | You | `CHANGES.md` + `git diff` |

### Handoff between chat and Claude Code

- Phase 0: files are carried by hand. Decisions made in chat are written into `docs/decisions.md`.
- From Phase 1: the chat conversation is linked to this project folder through the Claude desktop app ("Add folder"), so it can read and update `docs/` directly.
- Claude Code writes design questions it cannot settle into `docs/open-questions.md`; answers go into `docs/decisions.md`.

### Existing skills to use

| Skill | Source | Use it for | Phase |
| --- | --- | --- | --- |
| frontend-design | Anthropic | A deliberate visual direction for the page, so it doesn't look like a template | 4–5 |
| skill-creator | Anthropic | Writing and testing the four project skills below | 0, 2, 3, 6 |
| [ponytail](https://github.com/DietrichGebert/ponytail) | Community (MIT) | Keeping the codebase small: reuse stdlib and native browser features before adding code or dependencies | All |
| /ponytail-review | Comes with ponytail | One-line report of what can be deleted in each diff, ending with a net line count | Each commit |

### Ponytail: what it is and how to install it

Ponytail makes Claude Code climb a ladder before writing anything: skip it, reuse existing code, use the stdlib or a native platform feature, then write the minimum. It keeps validation, error handling, security and accessibility off the chopping block.

An independent JetBrains test over 80 paired tasks measured about 15% less code and 10% lower cost, against advertised figures of 54% and 20%, with no detectable quality difference ([JetBrains](https://blog.jetbrains.com/ai/2026/07/ponytail-skill-claude-tested/)). Savings concentrate on tasks where the agent would over-build.

Install it as a plugin, not as a copied SKILL.md: in the JetBrains test, the plain skill self-activated zero times in ten sessions. Send these as two separate prompts in Claude Code, with Node on your PATH ([guide](https://skillselion.com/guides/ponytail-skill-claude-code-guide)):

```
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```

`/ponytail-review` ignores correctness and security bugs, so it complements a normal review rather than replacing it.

### Project skills to create (with skill-creator)

| Skill | What it does | Created in |
| --- | --- | --- |
| `next-step` | Reads `docs/plan.md`, prints the next step's config block, waits for confirmation | P0.4 |
| `add-source` | Registers a new leaderboard in `sources.yaml` and scaffolds its fetcher and test | P2.1 |
| `extract-results` | Turns an unstructured page (model card, blog, paper table) into schema-valid result rows, each with its source URL and the cell it came from | P3.2 |
| `landscape-update` | Runs fetch, normalise, diff; summarises what is new for your review | P6.1 |

### Claude Code features to set up

- **`CLAUDE.md`**: stack, folder layout, the gate rule, and "never edit `data/` without showing a diff".
- **Plan mode**: every step starts there.
- **A hook** that runs schema validation and tests after edits, so broken data never reaches a commit.

## Target architecture and repo layout

The tool is a local Python pipeline with three stages and one human gate. It runs on your laptop, writes a static site, and you push that site when you're happy.

```
Collect (Phase 2):      Sources (sources.yaml) -> Fetch -> Snapshots (dated raw files)
Curate  (Phase 3):      Parse + LLM extract -> YOU REVIEW (CHANGES.md) -> Data (data/, history in git)
Publish (Phases 4-8):   Build (landscape build) -> Site (site/, static) -> GitHub Pages (you push)
```

Fetchers only write raw snapshots; parsed rows become data only after you accept them in `CHANGES.md`.

```text
agentic-landscape/
├── CLAUDE.md            # rules for Claude Code, incl. the gate
├── CHANGES.md           # review report of the latest run
├── sources.yaml         # registry of sources (P2.1)
├── docs/                # plan.md, decisions.md, open-questions.md
├── data/                # reviewed, curated data
│   ├── families.yaml  benchmarks.yaml  models.yaml  scaffolds.yaml
│   ├── watchlist.yaml   # systems of interest + named presets (D11)
│   ├── access.yaml      # access options per model or system (D14)
│   └── results.jsonl
├── snapshots/           # dated raw fetches, the evidence behind each number
├── landscape/           # Python package: schema, fetch/, parse/, build, cli
├── site/                # generated page: index.html, data.json, assets/
├── tests/
└── .claude/skills/      # next-step, add-source, extract-results, landscape-update
```

Commit `snapshots/` so every number traces back to the raw page; move it to Git LFS or ignore it if it grows large.

## Phase 0 — Repository and environment setup

Phase 0 ends with an empty but working repo: tooling installed, `CLAUDE.md` written, and the gate skill running. No project code yet.

- [x] **P0.1 Create the repo.** Confirm: repo name (e.g. `agentic-landscape`), public or private, licence for code (MIT) and for data (CC BY 4.0). Done when: `git init` done, README stub committed.
- [x] **P0.2 Python environment.** Confirm: Python 3.12, uv, dev tools (ruff, pytest). Done when: `uv run pytest` passes on an empty test.
- [x] **P0.3 Write `CLAUDE.md`.** Confirm: stack (D6–D8), folder layout (see architecture), the gate rule, "never edit `data/` without a diff", commit convention. Done when: you have read and approved the file.
- [x] **P0.4 Create `/next-step`.** Confirm: it reads `docs/plan.md`, prints the first unticked step's config block, stops. Built with skill-creator. Done when: running it shows the next unticked step.
- [x] **P0.5 Install ponytail.** Confirm: mode `full` (default) or `lite` (builds what you asked, then names the lazier option). Done when: `/ponytail-help` responds and a test prompt shows the ladder applied.
- [x] **P0.6 Validation hook.** Confirm: run `ruff` + `pytest` + schema validation after edits; block commits on failure. Done when: a deliberately broken file is caught.
- [x] **P0.7 Commit the plan.** Commit `docs/plan.md` and `docs/decisions.md`. Done when: both are in git.

## Phase 1 — Data model and seed data

Phase 1 builds the schema and fills it by hand with about 5 benchmarks and 30 results, before any fetching. A tracker whose data model is right can be fed by anything; one whose model is wrong can't be fixed by better fetchers.

- [x] **P1.1 Entity schemas.** Confirm the fields of five entities, as pydantic models in `landscape/schema.py`:
    - `Benchmark`: id, name, family, version, task_count, languages, grading (tests / rubric / llm-judge), status (active / saturating / archived), successor_of, homepage, explainer, suite, tags, lineage, primary_metric (D3b, D3c), contamination_resistant, horizon, interaction (D3e), quality_metrics (metric name → quality, D3f).
    - `Model`: id, provider, open_weights, release_date, aliases, params_total, params_active, licence, licence_type (permissive / restricted / proprietary), download_size_gb per quantisation, local_runtime (Ollama tag, Hugging Face id), context_length (D13).
    - `Scaffold`: id, name, vendor, open_source, aliases.
    - `Family`: id, name, description, axis_order, on_radar (the radar axes, D3, D3a).
    - `AccessOption`: id, model_id or system ref, type (local / api / subscription), provider, price, price_unit, usage_limits, data_region, data_policy_url, docs_url, setup_url, as_of, source_url (D14).
    Done when: `uv run landscape validate` passes on empty files.
- [x] **P1.2 Result schema.** Confirm: benchmark_id, benchmark_version, split, model_id, effort, scaffold_id, metric (resolve_rate / pass@1 / pass@k / mean@k / worst@k / pass^k), score, ci_low, ci_high, n_trials, cost_per_task, time_per_task, reported_by (self / independent / maintainer), source_url, source_type, date_reported, date_fetched. Metrics declared in quality_metrics are stored as results like any other. Done when: a sample row validates and a bad one fails with a readable error.
- [x] **P1.3 Identity resolution.** Confirm: every model and scaffold has a canonical id plus aliases, so "Opus 5.5", "claude-opus-5-5" and "Claude Opus 5.5" resolve to one id. Unknown names stop the pipeline rather than create new entities. Done when: a test with three alias spellings passes.
- [x] **P1.4 Families.** Confirm the radar axes, in this axis order (D3a): issue resolution, feature work and evolution, build from a specification, terminal and environment, codebase understanding, testing, performance engineering, front-end and apps, data, ML and scientific code; function-level kept as a baseline, not an axis. Done when: data/families.yaml has 9 radar families + 1 baseline, and a function computes which families meet the 2-benchmark radar rule.
- [x] **P1.5 Seed data.** Confirm the starter set: at least one benchmark each in issue resolution, terminal and environment, build from a specification, feature work and evolution, and data, ML and scientific code; two in issue resolution (e.g. SWE-bench Verified and SWE-Bench Pro) so the radar rule can be tested; 5–8 systems. Entered by hand with sources, which also tests whether the schema fits real numbers. Done when: about 30 rows validate.
- [x] **P1.6 Watchlist.** Confirm the data/watchlist.yaml format: models and scaffolds by canonical id, named presets, a default preset. Validated against the alias table from P1.3. Done when: a watchlist naming 5 systems validates and an unknown id fails.
- [x] **P1.7 Seed access options.** Confirm: one or more access options per seeded system (local, API, subscription), each dated and sourced. Done when: every seeded system has at least one valid access option with docs_url.
- [x] **P1.8 Model variants.** Confirm the D16 fields on Model (`base_model`, `variant`, `quantisation`) and the rule that results never transfer between a variant and its base. Variants are added only with their own sourced results or access options. Done when: a variant pointing to an unknown base fails validation, and a variant with no results of its own has no scores.

## Phase 2 — Source registry and fetchers

Phase 2 makes data arrive automatically from structured sources only. Fetchers never write to `data/` directly: they save dated raw snapshots, and Phase 3 decides what becomes data.

- [x] **P2.1 Source registry.** Confirm the `sources.yaml` fields: id, name, url, kind (leaderboard / aggregator / model-card / paper / feed), method (hf-dataset / json-api / github / html / llm-extract), benchmarks covered, trust (primary / aggregator / self-reported), enabled. Create the `add-source` skill here. Done when: 3 sources registered.
- [x] **P2.2 Fetcher interface.** Confirm: one module per method in `landscape/fetch/`, each returning raw content plus metadata (url, fetched_at, http status, content hash). Snapshots go to `snapshots/<source>/<date>.<ext>`. Extend the `add-source` skill to scaffold the fetcher and its test. Done when: a dummy fetcher passes its test.
- [x] **P2.3 First structured fetcher.** Confirm the source. Prefer one that publishes data rather than a rendered page, e.g. the Terminal-Bench submissions dataset on Hugging Face or an aggregator's data export. Done when: a dated snapshot is written.
- [x] **P2.4 Second and third fetchers.** Confirm sources, one per method type in use (github, html); json-api comes with P2.7. Done when: all three fetch in one command.
- [x] **P2.5 Politeness and caching.** Confirm: user agent naming the project, rate limit, skip if content hash unchanged, respect robots.txt, no fetching behind logins. Done when: a second run downloads nothing new.
- [x] **P2.6 Discovery feeds.** Confirm 3–5 feeds watched for new models and benchmarks (e.g. arXiv cs.SE search, major lab news pages, aggregator changelogs). These produce a "to look at" list, not data. Done when: the run lists new items since the last run.
- [x] **P2.7 Model metadata and pricing sources.** Confirm sources for model facts (Hugging Face model cards and config, Ollama library) and prices and plans (provider pricing pages). Changes go through the same review as results. The Hugging Face model API is the first json-api source. Done when: every new source fetches and a second run reports it unchanged (Google's model pages excepted: per-request tokens, re-snapshotted each run).

## Phase 3 — Normalisation, diff and review

Phase 3 turns snapshots into proposed result rows and shows you a readable diff before anything is merged. This is the human-in-the-loop point that keeps the data trustworthy for research use.

- [x] **P3.1 Parsers.** Confirm: one parser per source, snapshot in, candidate result rows out, using alias resolution from P1.3. Unknown model or scaffold names go to an `unresolved.yaml` queue for you, never silently into data. Done when: each Phase 2 board yields valid rows (pricing and metadata parsers come later).
- [x] **P3.2 LLM extraction for messy sources.** Confirm: engine (D9), the prompt contract, and the rule that every extracted row carries its source URL and the exact table cell or sentence it came from. Create the `extract-results` skill here. Done when: one model card produces rows you can verify against the page in under a minute.
- [x] **P3.3 Conflict rules.** Confirm what happens when two sources disagree for the same system and benchmark: keep both, mark the primary source as canonical, and surface the gap. The gap is a feature, because it is exactly what explains ranking differences. Done when: a test with two conflicting sources keeps both rows.
- [x] **P3.4 Diff report.** Confirm the `CHANGES.md` layout: new systems, new benchmarks, changed scores, conflicts, unresolved names, each line linking to its source. Rows are grouped by watchlist: watched systems first for careful review, the rest in a section that can be accepted in bulk. Includes changes to model metadata and access options (prices, limits, regions). Done when: a price change appears in CHANGES.md, and a run on seed data plus one fetch produces a report you find easy to read.
- [x] **P3.5 Accept and merge.** Confirm the review gesture: you tick or delete lines in the report, then `landscape accept` merges ticked rows into `data/results.jsonl`. Done when: an accepted change shows up in `git diff` of the data file and nothing else does.

## Phase 4 — Static page generator

Phase 4 produces a page you could already publish: one HTML file plus one JSON file, built by a single command, with tables before any charts. Charts come in Phase 5 on top of a page that already works.

- [x] **P4.1 Build command.** Confirm: `landscape build` reads `data/`, writes `site/data.json` (denormalised, everything the page needs) and copies static assets to `site/`. Done when: `site/` opens locally from the filesystem with no server.
- [x] **P4.2 Visual direction.** Use the frontend-design skill to settle typography, colour and layout before writing CSS. Confirm: one direction from 2–3 options, plus light and dark mode. Done when: you approve a static mockup.
- [x] **P4.3 Page skeleton.** Confirm sections: header with as-of date, filters (family, reported_by, open weights, and the D3e tags: contamination_resistant, horizon, interaction, languages), main view, benchmark directory, sources, changelog. One shared selection state (selected systems + active preset) that every view reads from; model-level selection includes all scaffold variants; 'show all' toggle. Done when: all sections render from `data.json`.
- [x] **P4.4 Results table.** Confirm columns: system (model · effort · scaffold), benchmark, score with CI, reported by, date, source link. Sortable and filterable in plain JS. Shows the shared selection by default. Quality columns (D3f) where data exists: reliability, code quality, integrity, cost per task. Done when: sorting and the self-reported filter (D2) work.
- [x] **P4.5 Benchmark directory.** Confirm the card fields: family, what a task looks like, grading, status, lineage (successor of), top systems. Done when: every seeded benchmark has a card.
- [x] **P4.6 Shareable state.** Confirm: filters and selected systems are kept in the URL hash, so a colleague opens exactly your view. The URL hash also carries the active preset. The URL hash also carries the requirements and user-side settings; nothing is sent anywhere. Done when: a copied link reproduces the view.
- [x] **P4.7 Requirements panel.** Confirm the constraints, user-side settings and rank-by options (D13). Done when: 'open weights, permissive licence, under 16 GB at 4-bit, ranked on issue resolution' returns a ranked list with coverage and scaffold shown.
- [x] **P4.8 Next-steps panel.** Confirm the panel content (D15). Done when: each seeded system shows working links and access instructions.

## Phase 5 — Visualisations: radar, drill-down, trends, cost

Phase 5 adds six views, each answering one question. The radar compares profiles, but it is never the only view: a table always sits next to it, because a radar's shape depends on axis order and normalisation. Every view redraws from the shared selection (D11).

- [x] **P5.1 Radar: system profiles.** Confirm: axes = families (D3), normalised as D5 (fraction of best over all tracked systems); eligibility per D3c, up to 4 systems overlaid, coverage shown per axis (e.g. "2/4 benchmarks"), missing axes drawn as gaps, not zeros. Fixed axis order shared by all radars. Axes follow the D3a radar rule; families without enough benchmarks are listed under the radar as 'not yet on the radar'. Done when: two systems with different strengths show visibly different shapes.
- [x] **P5.2 Radar: same model, different scaffolds.** Confirm: one model, each scaffold as a polygon. This is the view that makes D1 visible to students. Done when: a model with two or more scaffolds renders.
- [x] **P5.3 Disagreement view.** Confirm: for one benchmark, the same system's score as reported by each source, side by side, with who reported it and when. Done when: the SWE-bench Verified case (self-reported vs independent vs official) renders.
- [x] **P5.4 Trends.** Confirm: best score per benchmark over time, one line per benchmark, saturation marked. Can wait until a few update runs have built history (D4). Done when: seed data plus one update shows two points per line.
- [x] **P5.5 Accessibility.** Confirm: every chart has a table alternative and text summary; colours meet contrast in both themes. Done when: the page is usable with charts hidden.
- [x] **P5.6 Family drill-down.** Confirm the D3d layout. Done when: clicking each family axis shows its benchmarks with raw scores and coverage.
- [x] **P5.7 Cost–quality Pareto chart.** Confirm the cost bases and axes (D14). Done when: the frontier is drawn for API $/task and for access tiers, and 'already have' settings move systems to zero cost.
- [x] **P5.8 Qualities radar (later).** Confirm: a second radar for the D3f qualities, next to the families radar, with the same coverage rules. Done when: two systems with at least 3 of the 4 qualities render.

## Phase 6 — The update run (monitoring)

Phase 6 wraps Phases 2–4 into one command you run by hand every week or two. Automation stays manual for now; scheduling is a later, separate step.

- [x] **P6.1 One command.** Confirm: `landscape update` runs fetch → parse → extract → diff, stops at `CHANGES.md` for your review; `landscape accept` then merges, and `landscape build` regenerates the page. Create the `landscape-update` skill so Claude Code can run it and summarise the result in plain words. Done when: a full cycle runs end to end.
- [x] **P6.2 Run log.** Confirm: each run appends to `runs.log` (date, sources fetched, rows proposed, accepted, conflicts, failures). Done when: two runs appear in the log.
- [x] **P6.3 Failure handling.** Confirm: a source that fails or changes layout is reported and skipped, never blocks the run, and never deletes existing data. Done when: a deliberately broken source produces a warning and the rest completes.
- [x] **P6.4 Public changelog.** Confirm: accepted changes become dated entries on the page ("new: Benchmark X v2", "Model Y added on 3 benchmarks"). Done when: the changelog section shows the last run.
- [ ] **P6.5 Scheduling (optional, later).** Confirm when ready: a scheduled task or a local launchd job that runs `landscape update` and leaves `CHANGES.md` waiting for you. Merging always stays manual. Done when: a scheduled run produces a report without your involvement.
- [x] **P6.6 Admit held names.** (Added 2026-11-26 at Fred's request.) Confirm: `landscape admit --draft` groups held model and scaffold spellings into proposed entries (dated snapshots, sizes and variants kept apart; generic names flagged), the facts (name, provider, open weights or open source, docs) are checked against each entry's own page, and `landscape admit --apply` merges the batch Fred approves, all or nothing. Done when: batch 1 (names with >= 2 held rows) is admitted and a `--skip-fetch` update turns its held rows into CHANGES.md candidates.

## Phase 7 — Explanation layer

Phase 7 makes the page a documentation resource: what each benchmark measures, why scores disagree, and how to read the requirements and cost views. No exercises (D12).

- [x] **P7.1 Benchmark explainers.** Confirm the format per benchmark: 3–5 sentences, one example task described in plain words, what a score of X% means, known caveats (contamination, saturation, version changes). Written and checked in Claude chat, stored in `data/benchmarks.yaml`. Done when: every active benchmark has one.
- [x] **P7.2 "Why rankings disagree" page.** Confirm the structure: one section per cause (scaffold, version or split, budget, who reported it, date and contamination), each illustrated with a live example drawn from the data. Done when: each section shows a real case from the data.
- [x] **P7.3 Glossary.** Confirm the terms: scaffold, harness, pass@k, resolve rate, contamination, saturation, effort setting. Done when: terms on the page link to the glossary.
- [x] **P7.4 Lecture snapshots.** Confirm: a frozen, dated snapshot of the page for a given course week, so lecture slides refer to fixed numbers. Done when: `landscape snapshot 2027-W06` produces a static copy.
- [x] **P7.5 How-to-choose page.** Confirm: how to read the requirements panel, coverage and the Pareto chart, plus the generic 'run a model locally' guide. Done when: both pages are linked from the panel.
- [x] **P7.6 Families page.** Confirm: one short section per family (what the agent must do, example benchmarks, why it is a separate family), plus why benchmark properties and qualities are not families. Done when: every radar axis links to its section.

## Phase 7b — Question-first interface

Added 2026-11-26 at Fred's request (D22): the page was hard to follow, with thirteen sections at one level and no way to answer a plain question. The page now opens on five questions, each a focused view that answers in a sentence with the evidence underneath; today's full page stays as "Explore everything". Mockup: https://claude.ai/artifact/XXUq745PRVFjb4qF8efx3G. Done before publishing (Phase 8). Data prerequisite: the size views cover only models with a recorded size, so the size facts in CHANGES.md need reviewing first.

- [x] **P7b.1 Shell and routing.** Confirm: a start screen with the 5 questions as cards, "Explore everything" and the guide nav; one view at a time, the URL hash holding the view and its state; today's page moves intact into the Explore view; old links (#v=1&…) open Explore with their state, so snapshots and shared links keep working; a one-line purpose in the header. Done when: each card opens its view and the back link returns to the start, an old-style link restores the same state in Explore, and the existing page tests pass inside Explore.
- [x] **P7b.2 "Smallest model that is good enough".** Confirm, as in the mockup: kind of work (required, no default), a quality bar (share of best, D5), open weights only, size as total or active parameters; an answer sentence, a size-against-quality chart with the bar drawn on it, a table sorted smallest first and a "not shown, and why" line; scores from each model's best system per benchmark, self-reported marked. Done when: the answer on real data matches a Python reference computation for each family and bar in a test grid, and the empty and no-model states read correctly.
- [x] **P7b.3 "Which models fit my setup and budget?"** Confirm: three plain questions first (run it myself or use a service; memory; monthly budget), with licence, data region, release date, quantisation and context under "More conditions"; the answer leads ("N models fit; K could not be checked because …"); the ranked table has a Size column; the logic is today's checks() and rankModels(). Done when: the view and today's panel give the same result for the same settings (test), and every outcome type is shown.
- [x] **P7b.4 "How do models compare on a kind of work?"** Confirm: a model × kind-of-work table by default (share of best, n/m), sortable, with sizes; a column opens that family's drill-down; an optional radar (up to 4 models) and a "systems" switch for like-with-like. Done when: the table matches the model-level radar values (test).
- [x] **P7b.5 "What does it cost?"** Confirm: it starts with "Tools I already have"; one chart at a time (by access, or by cost per task); an answer sentence naming the cheapest model at or above a bar on a chosen kind of work; reuses the P5.7 frontier logic. Done when: the sentence names the cheapest model meeting the bar, both charts render, and "already have" changes the answer (test).
- [x] **P7b.6 "Why do the numbers disagree?"** Confirm: pick a model and a benchmark to see every reported score, as in "Who reported what"; each difference labelled with its cause (harness, effort, split or version, reporter, date) by the rules of the P7.2 page; links to the guide. Done when: every pair shown carries at least one cause label, and a test covers each cause on real or synthetic data.
- [x] **P7b.7 Explore everything, tidied.** Confirm: today's sections with an in-page index at the top; duplicated controls (preset, show-all, filters) grouped once; terms linked to the glossary; nothing removed. Done when: every current section is reachable from the index and the full test suite passes.
- [ ] **P7b.8 Plain-words and usability check.** Confirm: a copy pass over every view (questions and answers in plain words, terms linked to the glossary); a keyboard, screen-reader and phone pass per view; a five-task check run by Fred or a colleague, noting time and confusion per task (smallest open model at least 70% on bug fixing; what fits in 32 GB; compare two models; cheapest option using a subscription you have; why two numbers disagree); fixes from the check. Done when: each task is completed without help, the notes are in docs/, and the fixes are committed.

## Phase 7c — Trust and evidence

Added 2026-11-27 at Fred's request, after comparing with BenchLM.ai (benchlm.ai, read 2026-11-27): it covers far more (1,036 models, 837 benchmark records) and is more polished, but it ranks models only (no harness column), shows disagreeing scores side by side without explaining them, combines scores with a model it names but does not publish, and about half its results are reported by the labs. This tracker should not compete on breadth; it should be the place where every number can be checked and every difference explained. Measured on our own data the same day: 108 of 146 results (74%) are self-reported and only 3 rows carry a source quote, so the first two steps close our own gaps before the page goes public (Phase 8).

- [x] **P7c.1 Independent sources.** Confirm: which independent evaluators to add (candidates: Artificial Analysis, Epoch AI, Vals AI, plus the maintainers' own boards we do not yet read), checked one by one for terms of use that allow citing their numbers with a link; one `sources.yaml` entry and a deterministic parser per source where the page allows it (LLM extraction otherwise, D9); their rows marked `independent` (D2). Decision needed at the step: whether a source whose terms forbid redistribution may still be linked without its numbers. Done when: each new source has a parser test on a saved snapshot, and the share of self-reported rows among the latest results of the watched models is reported before and after (target: below half).
- [x] **P7c.2 Evidence on every score.** Confirm: every result row carries a locator for its number: the quoted text for extracted rows (as today), and for rows parsed from leaderboards the exact table row or JSON record; a score opens a small evidence panel (source line, page, date reported, date fetched, who reported it, harness and effort) on the page; the saved snapshots stay in the repo, and the page links to the source itself, never republishes a snapshot. Done when: validation fails for a new row without a locator, every row in `data/` has one (backfilled from the snapshots), and a test opens the panel for one row of each source type.
- [x] **P7c.3 Disagreement first.** Confirm: wherever a score is shown (results table, profiles, compare view, benchmark cards), a small marker says when other sources report a different score for the same model and benchmark ("3 scores, 74–81"), linking to "Why do the numbers disagree?" with that pair; the profile tables mark cells whose best score comes from a different harness than the row's other cells. Done when: on real data, every pair with two or more latest scores shows the marker in each place (test), and no pair with one score does.
- [x] **P7c.4 Methodology page.** Confirm: one guide page, `method.html`, stating in plain words how a number gets onto the page and how scores are combined: sources and review (D2, D17, the review gate), what counts (D3c), share of best per family and coverage n/m (D5, D3a), model level versus systems (D1), what we do not do (no own runs, no hidden weights, no interpolation of missing scores), each rule with a small worked example from the data, linked from every view's "how to read this". Done when: every rule named in decisions.md D2, D3a, D3c, D5 and D17 appears on the page (test), and each worked example is computed from the data at build time, not written by hand.
- [x] **P7c.5 Uncertainty.** Confirm: a family value shows how sure it is, from what we already have: coverage (n of m benchmarks), the spread between sources for the same pair, and confidence intervals where a source publishes them; shown as a range or a confidence word next to the value, never as a hidden adjustment. Decision needed at the step: the exact rule (for example, the range of the value over the latest scores from each source, or a bootstrap over benchmarks), recorded in decisions.md. Done when: the rule is published on the methodology page, a Python reference matches the page for every family value on real data (test), and a value from one self-reported score reads as less certain than one from several independent scores.
- [x] **P7c.6 Open data download.** Confirm: the reviewed data as a download from the page (JSON and CSV: results with source, date, reporter, harness, effort and locator; models, scaffolds, benchmarks with their explainers), under the data licence chosen in P8.3, free and without an account; snapshots excluded. Done when: the download validates against the schema, a CSV row round-trips to the same result, and the page links it.
- [x] **P7c.7 Coverage within scope.** Confirm: more models and harnesses where results already wait, by admitting held names in reviewed batches (P6.6: 205 names at 2026-11-27, e.g. Terminus-2, GPT-5.1, Claude Opus 4.1), and new benchmarks only when they are agentic, coding-related and have a public page (as for the four added on 2026-11-27); the scope stays coding agents' kinds of work, not every AI benchmark. Done when: each batch is reviewed and accepted, and the held results it frees appear in CHANGES.md.

Freshness is P6.5 (scheduled update run); do it alongside this phase when Fred chooses.

## Phase 8 — Publishing

Phase 8 puts the page online at the URL from D10. Publishing stays a deliberate act by you: the build is local, and pushing is the only step that makes it public.

- [x] **P8.1 Hosting target.** Confirm: GitHub Pages from this repo's `site/` folder or a `gh-pages` branch, and the final path. Done when: a test page is reachable.
- [x] **P8.2 Publish command.** Confirm: `landscape publish` runs validation and build, shows what will change on the live page, and asks before pushing. Done when: a publish updates the live page.
- [x] **P8.3 Citation and licence.** Confirm: `CITATION.cff`, data licence on the page, an as-of date in the header, a privacy statement (no tracking, nothing leaves the browser) and a 'not legal advice' note for licence and data-region information. Done when: GitHub shows a "Cite this repository" button.
- [x] **P8.4 Feedback route.** Confirm: a link to GitHub issues for "this number is wrong" reports from colleagues, with a template asking for the source. Done when: a test issue uses the template.

## Phase 9 — Project documentation

Phase 9 documents the project itself, for whoever runs, maintains or extends it (Fred, a colleague taking over, a contributor). Phase 7 explains the *page* to its readers; this phase explains the *repo*. It comes last so it describes what was actually built, not what was planned.

- [x] **P9.1 README.** Confirm the sections: what the tracker is and isn't (D12), setup, the update cycle in one diagram (fetch → parse → review `CHANGES.md` → accept → build → publish), every `landscape` command with one example, where the page lives, licences and citation. Done when: following the README on a fresh clone runs a full cycle without other help.
- [x] **P9.2 Maintainer guide.** Confirm the recipes in `docs/maintaining.md`, each pointing to its command or skill: add a source, a benchmark, a model or an alias; clear `unresolved.yaml` and held benchmarks; read conflicts (D17); handle a failed or changed source; usage-limit waits; lecture snapshots; publishing. Done when: each recipe has been followed once as written.
- [x] **P9.3 Data and architecture reference.** Confirm: `docs/data-model.md` with each entity's fields generated from the pydantic schema (so it can't drift, checked by a test), and `docs/architecture.md` with the pipeline, folders and where each decision (D1–D17) is enforced in code. Done when: the generated reference matches the schema and every decision links to its code or is marked "page only".

## Phase 10 — Look and feel

- [x] **P10.1 Whiteboard start screen.** Confirm the config block in `docs/design/homepage-whiteboard.md`: new header on every page, centred start screen, handwritten notes. Look and layout only (D22). Done when: tests and lint pass, the build succeeds, and screenshots in both themes match the mockup.
- [x] **P10.2 Sources and Changelog in the menu (Fred).** Both leave Explore and become pages reached from the hamburger menu; Sources gets a search box. Done when: tests and lint pass and the menu, both pages and Explore were checked in screenshots.

## Risks and open questions

The biggest risk is maintenance: sources change layout and benchmarks change versions faster than one person can follow. The plan answers that with structured sources first, failures that skip instead of block, and review before merge.

| Risk | Mitigation | Where |
| --- | --- | --- |
| Leaderboards render with JavaScript or change layout | Prefer published datasets and exports; HTML scraping last; LLM extraction as fallback | P2.3, P3.2 |
| Model and scaffold names spelled many ways | Canonical ids + aliases; unknown names queued, never invented | P1.3 |
| Benchmark versions and splits churn | Version and split are part of every result; never mixed in one score | P1.2 |
| Self-reported numbers dominate some boards | Flagged and filterable; disagreement view makes it visible | D2, P5.3 |
| Radar shapes mislead | Fixed axis order, coverage shown, table next to every radar | P5.1 |
| LLM extraction hallucinates a number | Every row carries its source cell; you review before merge | P3.2, P3.5 |
| Terms of use of some sites | Respect robots.txt and rate limits; link rather than copy where unclear | P2.5 |
| Prices, plans and usage limits change often | Every access option dated and sourced; changes reviewed like results | P2.7, P3.4 |
| Provider claims about data region and licence are unverified | Shown as stated by provider, linked, with a not-legal-advice note | D15 |

Open questions:

- Final URL path (D10).
- Whether colleagues should be able to suggest data directly (pull requests) or only report issues (P8.4). Answered at P8.4: issues only.
- Whether to show estimated API cost when no leaderboard reports it (D14).
- Whether to add security later, as a family or a tag.
