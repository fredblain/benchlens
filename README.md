# BenchLens

*A model compass for software work.* (Repository and Python package: `agentic-landscape`, `landscape`.)

BenchLens tracks agentic coding benchmarks and how **systems** score on them. A system is a model, an effort
setting and a harness (the scaffold around the model, such as Claude Code, Codex or mini-swe-agent). It is a
local Python pipeline that collects published results, plus a static page that shows them.

## What it is, and what it isn't

- **A neutral reference** for students, lecturers and researchers: which tools fit their needs, and why.
- **Every number is checkable.** Each result carries its source link, who reported it (self-reported,
  maintainer or independent), the date and a locator for the exact line or record it came from.
- **Differences are explained**, not averaged away: when sources disagree, the page shows each score and why.
- **No recommendations or verdicts.** The page shows data; you decide.
- **No runs of our own.** We collect published results; we never run benchmarks or fill in missing scores.
- **No tracking.** No accounts, analytics, cookies or server; your settings live only in the page's URL.

The reasoning behind each rule is in [`docs/decisions.md`](docs/decisions.md) (authoritative) and the build
plan in [`docs/plan.md`](docs/plan.md). The page's own methodology is `site/method.html` once built.
To keep it running, follow the recipes in the [maintainer guide](docs/maintaining.md); to change it, start with
[architecture](docs/architecture.md) and the [data model](docs/data-model.md).

## Setup

You need [uv](https://docs.astral.sh/uv/) (it installs Python 3.12 for you) and git.

```sh
git clone <this repo> agentic-landscape
cd agentic-landscape
uv sync                                # installs the package and its tools
git config core.hooksPath .githooks    # runs scripts/check.sh before every commit
uv run landscape validate              # checks the curated data; should end with "ok: ..."
```

Optional, for sources whose numbers are on messy pages (vendor posts, model cards):

- The [Claude Code](https://code.claude.com/docs/en/overview) CLI, signed in. Extraction runs `claude -p`
  (the default engine). If it hits a usage limit, the run waits and resumes.
- Or [Ollama](https://ollama.com) as a free local fallback: add `--engine ollama` to `parse` or `update`.

Without either, the clean leaderboards still parse; only `llm-extract` sources in `sources.yaml` fail, and the
run reports them and carries on. Extraction results are not kept in git (`candidates/`), so on a fresh clone
the first `update` re-extracts those pages (a few minutes), and a few proposed lines may differ from another
machine's; every line is still checked in review before it reaches `data/`.

## The update cycle

```
 ┌──────────────── landscape update ────────────────┐
 discover ──► fetch ──────► parse ──────► diff ──────► CHANGES.md
 (feeds)      (snapshots/)  (candidates/)  (vs data/)       │
                                                     you review: tick [x]
                                                            │
                     publish ◄── build ◄──────────── accept
                     (live page) (site/)             (data/)
```

1. **Collect:** `uv run landscape update` discovers new items, fetches every source into `snapshots/`, parses
   them and writes the proposed changes to `CHANGES.md`. Nothing in `data/` changes. Use `--skip-fetch` to
   re-parse the snapshots you already have (offline; also how a fresh clone starts).
2. **Review:** open `CHANGES.md`. Tick a line `[x]` to accept it, mark it `[-]` to reject it for good, leave it
   to decide later. Names the pipeline does not know are held in `unresolved.yaml`, never guessed.
3. **Accept:** `uv run landscape accept --dry-run` shows what would change; `uv run landscape accept` merges
   the ticked lines into `data/` and adds an entry to the public changelog.
4. **Build:** `uv run landscape build` writes the page to `site/`.
5. **Publish:** commit your changes on `main`, then `uv run landscape publish`. It validates, builds, shows
   what will change on the live page (files, results added and removed, the as-of date, the `main` commits
   going up with it) and asks before anything is pushed. `--dry-run` shows the same and stops.

Every run is logged in one line in `runs.log`.

## Commands

All commands run as `uv run landscape <command>`; add `--help` to any of them for its options.

| Stage | Command | What it does | Example |
| --- | --- | --- | --- |
| Check | `validate` | Checks the curated files in `data/` against the schema and each other | `landscape validate` |
| Collect | `discover` | Lists new items from the feeds into `discovery/to-look-at.md` | `landscape discover` |
| | `fetch` | Saves one source (or `--all`) into `snapshots/<source>/<date>` | `landscape fetch terminal-bench` |
| | `parse` | Turns snapshots into candidate rows and held names | `landscape parse --all` |
| | `diff` | Compares candidates with `data/` and writes `CHANGES.md` | `landscape diff` |
| | `update` | `discover`, `fetch`, `parse` and `diff` in one go; stops at `CHANGES.md` | `landscape update --skip-fetch` |
| Review | `accept` | Merges the ticked `CHANGES.md` lines into `data/` | `landscape accept --dry-run` |
| | `conflicts` | Lists sources that disagree, with the score the page uses (D17) | `landscape conflicts --benchmark swe-bench-verified` |
| | `admit` | Drafts held model and harness names for review, then adds the approved ones | `landscape admit --draft --kind model --min-rows 2` |
| | `locate` | Gives every result row a locator from the saved snapshots | `landscape locate --write` |
| Build | `build` | Writes the static page, and the data download, to `site/` | `landscape build` |
| | `snapshot` | Freezes a dated copy of the page for a course week in `lectures/` | `landscape snapshot 2027-W06` |
| | `links` | Checks every outgoing link on the page (needs the network) | `landscape links` |
| Docs | `reference` | Writes [`docs/data-model.md`](docs/data-model.md) from the schema; `--check` compares only | `landscape reference` |
| Publish | `publish` | Builds, shows the changes against the live page, asks, then pushes a signed build | `landscape publish --dry-run` |

`admit` is a two-step command: `--draft` writes `review/admit.yaml`; you set `approve: true` on the entries you
accept, then `landscape admit --apply review/admit.yaml` and `landscape update --skip-fetch` free their rows.

## With Claude Code

The repo carries project skills in `.claude/skills/`; type them in a Claude Code session here:

- `/landscape-update`: runs the update cycle and summarises `CHANGES.md` in plain words.
- `/add-source`: registers a new leaderboard or results page in `sources.yaml`.
- `/extract-results`: pulls quote-checked results from a messy page (launch post, model card, paper).
- `/next-step`: starts the next step of the build plan.

`CLAUDE.md` holds the rules Claude follows in this repo (review gate, data rules, commits).

## Where things live

| Path | What |
| --- | --- |
| `data/` | Reviewed data: families, benchmarks, models, scaffolds (harnesses), access options and prices (YAML), `results.jsonl` |
| `sources.yaml` | Every source we read, how it is parsed and who reports its numbers |
| `snapshots/` | Raw dated copies of each source: the evidence behind each number (kept in git) |
| `candidates/`, `unresolved.yaml` | Parsed rows waiting for review, and names we don't know yet |
| `CHANGES.md`, `review/` | The current review report, and drafts for reviewing new names |
| `landscape/` | The Python package: schema, fetchers, parsers, build, CLI |
| `site/` | The generated page (not in git; rebuild with `landscape build`) |
| `tests/` | `uv run pytest` |
| `docs/` | Plan, decisions, open questions, design notes |

Before committing: `uv run pytest`, `uv run ruff check .` and `uv run ruff format --check .` (the pre-commit
hook runs them, plus `landscape validate`).

## Where the page lives

- **Locally:** after `uv run landscape build`, open `site/index.html` in a browser. It works straight from the
  file, with no server.
- **Online:** https://fredblain.github.io/res/benchlens/ (decision D10). The `published` branch holds only the
  built page, one signed commit per publish; Fred's research hub ([fredblain/res](https://github.com/fredblain/res))
  copies it into `/res/benchlens/`. Each push to `published` asks the hub to rebuild, so the page updates about
  a minute after `landscape publish`. The page is online but not yet listed on `/res/`.

## Licences and citation

- Code: [MIT](LICENSE).
- Data (`data/` and the download from the page): [CC BY 4.0](LICENSE-DATA). Credit it as
  "BenchLens, data as of <date>". Each source keeps its own terms; see LICENSE-DATA.
- To cite BenchLens, use GitHub's "Cite this repository" button (APA or BibTeX), which reads
  [`CITATION.cff`](CITATION.cff): BenchLens is cited as a dataset under CC BY 4.0, with the data's as-of date.
- Found a wrong number? Use the ["This number is wrong" form](https://github.com/fredblain/benchlens/issues/new?template=wrong-number.yml),
  also linked from the footer and from each score on the page (pre-filled). It asks for a source that states the right
  number. Data changes come in as issues only, not pull requests: every number enters through the same review.
