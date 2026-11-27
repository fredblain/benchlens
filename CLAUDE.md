# BenchLens (repository: agentic-landscape)

A tracker of agentic coding benchmarks and system results, built as a local Python pipeline plus a static page. The plan is in `docs/plan.md`. `docs/decisions.md` is authoritative: if it conflicts with the plan or with this file, it wins.

## Stack (locked: D6–D8)
- Python 3.12 with uv. Run everything via `uv run`; add deps with `uv add` (dev tools: `uv add --dev`).
- Data: YAML for curated entities, JSON Lines for results, validated with pydantic.
- Page: static HTML + vanilla JS + Chart.js. No framework, no npm, no build toolchain.

## Layout (target; folders appear as their phase builds them)
- `docs/`: plan.md, decisions.md, open-questions.md
- `data/`: reviewed, curated data (families/benchmarks/models/scaffolds/watchlist/access .yaml, results.jsonl)
- `snapshots/<source>/<date>.<ext>`: raw dated fetches, the evidence behind each number
- `landscape/`: Python package (schema, fetch/, parse/, build, cli)
- `site/`: generated page; `tests/`: pytest
- `sources.yaml`: source registry; `CHANGES.md`: review report of the latest run
- `.claude/skills/`: project skills

## The step gate (every step in docs/plan.md)
1. Start in plan mode. Print the step's config block (choices + defaults).
2. If the step depends on a decision marked `default` or `open` in decisions.md, ask Fred to lock it first, then record the answer there (status + change-log row).
3. Write nothing until Fred replies `ok` (or edits the values).
4. Apply, then run the step's done-when check and report the result.
5. Tick the step in docs/plan.md and make one commit for the step.
6. Stop. Do not start the next step until asked.

A design question not covered by the plan or decisions: write it to `docs/open-questions.md` and stop.

## Data rules
- Never edit `data/` without first showing the diff and getting approval.
- Fetchers write only to `snapshots/`; parsed rows enter `data/` only after review in `CHANGES.md`.
- Unknown model or scaffold names stop the pipeline; never invent an entity or a number.
- Every result row carries its source URL.
- Never show a base model's results for a variant, or the reverse (D16).

## Commits
- One commit per step, message `<step id> <area>: <summary>` (e.g. `P2.3 fetcher: terminal-bench-2`).
- No `Co-Authored-By` trailer.
- Work in place on `main`. Never push: publishing is Fred's call.

## Checks
- `uv run pytest`
- `uv run ruff check .` and `uv run ruff format --check .`
