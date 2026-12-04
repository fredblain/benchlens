# Architecture

How the repository fits together. Entities and fields are in [data-model.md](data-model.md); how to keep it running
is in [maintaining.md](maintaining.md); the reasons are in [decisions.md](decisions.md), which wins over this page.

## Pipeline

```
sources.yaml
    │
discover ──► fetch ───────► parse ────────► diff ────────► CHANGES.md ──► accept ──► data/ ──► build ──► site/ ──► publish
(feeds)      snapshots/     candidates/     against data/  (you tick)                          static page          `published` branch
discovery/                  unresolved.yaml review/rejected.txt
```

`update` runs discover, fetch, parse and diff and stops at `CHANGES.md`. Only `accept` and `admit --apply` (both
after review) and `locate --write` write to `data/`. Every `update`, `accept` and successful `publish` appends a line to
`runs.log`.

## Folders

| Path | Holds | In git |
| --- | --- | --- |
| `data/` | Reviewed entities and results | yes |
| `snapshots/` | Raw dated fetches, the evidence for each number | yes |
| `candidates/` | Parsed rows awaiting review, and the extraction cache | no |
| `discovery/`, `review/` | New feed items; review drafts and rejected ids | yes |
| `landscape/` | The Python package; `landscape/web/` is the page's source | yes |
| `lectures/` | Frozen copies of the page (created by `snapshot`) | yes |
| `site/` | The built page | no |
| `tests/`, `docs/`, `scripts/` | Tests, documents, the pre-commit checks | yes |

## Modules

| Module (`landscape/`) | Job |
| --- | --- |
| `cli.py` | Every command; `update` and failure reporting (P6.1, P6.3) |
| `schema.py`, `identity.py` | Entities and validation; names and aliases to canonical ids |
| `discover.py`, `fetch/` | Feeds; politeness, hashing and snapshots |
| `parse/`, `extract.py` | One parser per structured board; LLM extraction with quote checks for messy pages |
| `diff.py`, `accept.py`, `admit.py`, `changelog.py` | The review report, merging ticked lines, admitting names, the public changelog |
| `conflicts.py`, `radar.py`, `memory.py`, `method.py` | Canonical row; radar families; memory estimate; worked examples |
| `build.py`, `export.py`, `snapshot.py`, `links.py`, `publish.py` | The page, the data download, frozen copies, link check, publishing |
| `locate.py`, `runlog.py`, `reference.py` | Locators for rows; the run log; the data-model generator |
| `web/` | Static HTML, vanilla JS and Chart.js; `assets/app.js` is the main page |

The page does its filtering and scoring in the browser from the `data.js` that `build.py` writes. Where a rule exists
both in Python and in `app.js`, the tests compare them on real data.

## Where each decision is enforced

Each link is `file::text found in that file`. `tests/test_reference.py` checks that every decision in `decisions.md`
has a row and that every link still resolves.

| # | About | Enforced in |
| --- | --- | --- |
| D1 | System = model, effort, harness | `landscape/schema.py::class Result`, `landscape/conflicts.py::def comparison_key`, `landscape/web/assets/app.js::systemKey` |
| D2 | Self-reported numbers, flagged and hideable | `landscape/schema.py::reported_by`, `landscape/web/assets/app.js::hideSelf` |
| D3 | One radar axis per family | `landscape/radar.py::def radar_families`, `landscape/web/assets/app.js::function radarChart` |
| D3a | Families by kind of task | `data/families.yaml::axis_order`, `landscape/schema.py::class Family` |
| D3b | Exactly one family per benchmark | `landscape/schema.py::family: Id` |
| D3c | Which benchmarks and scores count | `landscape/web/assets/app.js::const eligible`, `landscape/radar.py::def radar_families` |
| D3d | Family drill-down | `landscape/web/assets/app.js::function renderDrill` |
| D3e | Benchmark properties are tags | `landscape/schema.py::contamination_resistant`, `landscape/web/assets/app.js::function benchmarkPasses` |
| D3f | Qualities are not families | `landscape/schema.py::quality_metrics`, `landscape/web/assets/app.js::function qualityProfiles` |
| D4 | Every dated result kept | `landscape/schema.py::def key`, `landscape/web/assets/app.js::function renderTrends` |
| D5 | Share of best, with coverage | `landscape/web/assets/app.js::function profile` |
| D6 | Python 3.12 with uv | `pyproject.toml::requires-python`, `uv.lock::requires-python` |
| D7 | YAML, JSON Lines, pydantic | `landscape/schema.py::def load_and_validate` |
| D8 | Static page, no framework | `landscape/build.py::def build`, `landscape/web/index.html::chart` |
| D9 | `claude -p`, Ollama fallback | `landscape/extract.py::def run_claude`, `landscape/extract.py::def run_ollama` |
| D10 | Repository and URL | `landscape/publish.py::LIVE_URL`, `landscape/publish.py::BRANCH = "published"` |
| D11 | Collect all, show a watchlist | `landscape/schema.py::class Watchlist`, `landscape/diff.py::def watched_models`, `landscape/web/assets/app.js::watch.default_preset` |
| D12 | Neutral, private | `landscape/web/assets/app.js::function toHash` (state stays in the URL). The neutral wording is page only: the text in `landscape/web/` |
| D13 | Requirements panel | `landscape/schema.py::licence_type`, `landscape/web/assets/app.js::function checks` |
| D14 | Access options and cost | `landscape/schema.py::class AccessOption`, `landscape/web/assets/app.js::function frontier` |
| D15 | Next steps per system | `landscape/web/assets/app.js::function accessSentence`, `landscape/links.py::def panel_links` |
| D16 | Variants never borrow results | `landscape/schema.py::def results_for`, `landscape/schema.py::def _variant_fields` |
| D17 | Conflicting results | `landscape/conflicts.py::def find_conflicts`, `landscape/conflicts.py::def canonical` |
| D18 | Pricing and model metadata | `landscape/extract.py::PRICING_PROMPT`, `landscape/parse/pricing.py::def convert` |
| D19 | Visual direction | `landscape/web/assets/style.css::Public Sans` |
| D20 | Memory estimate | `landscape/memory.py::def estimate`, `landscape/web/assets/app.js::function memoryEstimate` |
| D21 | Rejections survive new dates | `landscape/diff.py::def claim_key`, `landscape/parse/llm_extract.py::date_reported.isoformat()` |
| D22 | Question-first interface | `landscape/web/assets/app.js::const QUESTIONS`, `landscape/web/assets/app.js::function renderViews` |
