# Maintaining BenchLens

Recipes for whoever keeps the tracker running. Set up first as in the [README](../README.md#setup); every command
is listed with an example in its [commands table](../README.md#commands). All commands run from the repository root.

Three rules hold in every recipe (see [`CLAUDE.md`](../CLAUDE.md) and [`decisions.md`](decisions.md)):

- **Look at the diff of `data/` before you commit it.** Fetchers write only `snapshots/`; numbers reach `data/`
  through review.
- **Never invent** a name or a number. An unknown name stays held until you have a page that supports it.
- **Check, then commit:** `uv run landscape validate`; the pre-commit hook also runs ruff and the tests.

| I want to … | Recipe |
| --- | --- |
| track a new leaderboard or results page | [Add a source](#add-a-source) |
| track a new benchmark | [Add a benchmark](#add-a-benchmark) |
| let held models or harnesses in | [Add a model or harness](#add-a-model-or-harness) |
| teach the pipeline another spelling | [Add an alias](#add-an-alias) |
| empty the queue of unknown names | [Clear held names and benchmarks](#clear-held-names-and-benchmarks) |
| put proposed changes into `data/` | [Review and accept](#review-and-accept) |
| understand two different numbers | [Read conflicts](#read-conflicts) |
| fix a source that stopped working | [A source fails or changes](#a-source-fails-or-changes) |
| deal with a Claude usage limit | [Usage-limit waits](#usage-limit-waits) |
| freeze numbers for a lecture | [Lecture snapshots](#lecture-snapshots) |
| update the live page | [Publish](#publish) |

## Add a source

With Claude Code: `/add-source <url>`; for a launch post, model card or paper, `/extract-results <url>`.

By hand:

1. Add an entry to `sources.yaml`. Required: `id`, `name`, `url`, `kind`, `method`, `benchmarks` (ids from
   `data/benchmarks.yaml`, may be `[]`), `trust` (`primary` = the benchmark's maintainers, `aggregator`,
   `self-reported` = the vendor; D2). Prefer a published JSON, CSV or dataset over rendered HTML. For a messy
   page use `method: llm-extract` with `hash_on: text`.
2. `uv run landscape validate`
3. `uv run landscape fetch <source-id>` saves `snapshots/<source-id>/<date>.<ext>`.
4. `uv run landscape parse <source-id>`. This works for `llm-extract` pages, Hugging Face model API pages,
   pricing pages and the boards that have a parser (`PARSERS` in `landscape/parse/__init__.py`). Another
   leaderboard needs its own parser there, with a test (see [A source fails or changes](#a-source-fails-or-changes)).
5. `uv run landscape diff`, then [review and accept](#review-and-accept). Commit `sources.yaml` and the snapshot.

A source whose terms do not allow reusing its numbers gets `numbers: false`: it is linked, never fetched.

## Add a benchmark

No command or skill: edit `data/benchmarks.yaml`. Only agentic, coding-related benchmarks with a public page.

1. Copy an existing entry and fill every field from the benchmark's own page:
   - `family`: exactly one, by the kind of task the agent must complete (D3a, D3b; families are in
     `data/families.yaml`);
   - `version`, `lineage`, `primary_metric`, `status` (a new version is a new entry with the same `lineage` and
     `successor_of`);
   - `contamination_resistant`, `horizon`, `interaction` (D3e);
   - `aliases`: the spellings sources use, including the version;
   - `explainer`: required for an active benchmark (`summary`, `example`, `score_means`, 1–3 `caveats`,
     `sources`, `checked`). Every statement must be on one of its `sources`.
2. Add the id to `benchmarks:` of each source that reports it, in `sources.yaml`.
3. `uv run landscape validate`
4. `uv run landscape update --skip-fetch` re-parses the snapshots; rows that were held now appear in `CHANGES.md`.
   For `llm-extract` pages this can call `claude -p` again.

The page needs no edit: its filters, cards, task-type page, counts, sources list and download are built from `data/`
and `sources.yaml`.

## Remove a source or benchmark

**A source:** set `enabled: false` in `sources.yaml` (it stays listed), or delete its entry.
- Its pending candidates and held names are ignored from then on; run `uv run landscape update --skip-fetch` to refresh `CHANGES.md` and `unresolved.yaml`.
- Rows already accepted stay, with their source links, and so do its `snapshots/` (the evidence).
- If you delete the entry and it has a parser, delete it too: its line in `PARSERS`, the module and its test (a test
  fails otherwise). A source credited by name in `LICENSE-DATA` (Epoch AI) needs that line removed with its rows.

**A benchmark:** set `status: archived` to stop it counting while keeping its history. Deleting the entry also means
deleting its results, its changelog entries and its id in `sources.yaml`; `landscape validate` names each one left.

## Add a model or harness

Held names are admitted in reviewed batches (P6.6):

1. `uv run landscape admit --draft --kind model --min-rows 2` (or `--kind scaffold`) writes `review/admit.yaml`,
   replacing the previous draft.
2. For each entry you accept: fill `name`, `provider` and `open_weights` (harness: `name`, `open_source`, and
   `vendor`, `docs_url` if known) from the entry's own page, put that page in `evidence_url`, set `approve: true`.
   Leave generic names ("Undisclosed") and settings inside a name ("gpt-5 (low effort)") unapproved.
   A distilled, quantised or fine-tuned version is its own model with `base_model` and `variant`, added by hand
   in `data/models.yaml` (D16).
3. `uv run landscape admit --apply review/admit.yaml --dry-run`, then without `--dry-run`.
4. `uv run landscape validate`, then `uv run landscape update --skip-fetch`: the freed rows appear in `CHANGES.md`.
5. Optional: add the id to `data/watchlist.yaml` so the page opens on it (D11).

## Add an alias

For a held name that is just another spelling of something already in `data/`. No command: edit the file.

1. Add the spelling to `aliases:` of the entry in `data/models.yaml`, `data/scaffolds.yaml` or
   `data/benchmarks.yaml` (add the `aliases:` list if the entry has none). Only when you are sure it is the same thing: a dated snapshot, a size or a quantisation
   is usually a different model (D16).
2. `uv run landscape validate` (it rejects a spelling claimed by two entries).
3. `uv run landscape update --skip-fetch`: the name leaves `unresolved.yaml`, and rows whose names are now all known
   appear in `CHANGES.md`.

An alias does not help where a parser builds the harness id itself (`mini-swe-agent-v0`, from the SWE-bench
version field): that needs an entry with exactly that id ([add it](#add-a-model-or-harness)).

## Clear held names and benchmarks

`unresolved.yaml` is rewritten by `parse` and lists each unknown name, its source and its row count. To see the
biggest first, read the "Unresolved names" and "Benchmarks" sections of `CHANGES.md`. For each name:

- another spelling of a known entry: [add an alias](#add-an-alias);
- a real new model or harness: [add it](#add-a-model-or-harness);
- a new benchmark: [add it](#add-a-benchmark), or leave it out;
- not an entity ("Undisclosed", several models in one name): leave it held.

There is no "leave out" mark. A benchmark or name you decide against stays in `unresolved.yaml`, and held
benchmarks are listed again in every report. That is expected.

## Review and accept

1. `uv run landscape update` (or `/landscape-update`) writes `CHANGES.md`.
2. Tick `[x]` to accept, `[-]` to reject for good (the id goes to `review/rejected.txt`), leave `[ ]` to decide
   later. `all-others` covers only the section "Other systems: accept in bulk"; every watched-system line (D11)
   needs its own tick.
3. `uv run landscape accept --dry-run`, then `uv run landscape accept`.
4. `git diff data/`, `uv run landscape validate`, then commit `CHANGES.md`, `data/`, `review/rejected.txt` and
   `runs.log`.

Two pitfalls:

- **Two lines for the same row overwrite each other.** A row is identified by benchmark, version, split, system,
  metric, source and date, not by its score. If a source states one score twice (59.3 and 59.27), tick one and mark
  the other `[-]`. Ticking both keeps one without warning, and the changelog counts both. Check that the number of
  new lines in `git diff data/results.jsonl` matches the results you ticked.
- **`diff` replaces `CHANGES.md`.** `update` refuses to overwrite ticks you have not applied; `diff` run on its
  own does not. Accept (or commit) your ticks before running it.

## Read conflicts

`uv run landscape conflicts` (add `--benchmark <id>` for one benchmark) lists systems for which sources disagree
(D17): same model, effort, harness and benchmark setting. Each source's latest row takes part. The line marked
`canonical` is the one the page uses, chosen in D17's order: reporter (maintainer, independent, self-reported), then
kind of page (leaderboard, paper, aggregator, model card, blog), then newest date, most trials, source URL. The
others stay in `data/` and are shown as "also reported". Nothing to fix unless a row is wrong; then reject or
correct it at its source. Different harness, effort or split is not a conflict: the page's "Why do the numbers
disagree?" view explains those.

## A source fails or changes

One failing source never stops a run. Look at the command output, the last line of `runs.log`
(`failures: …`) and "Problems in this run" at the end of `CHANGES.md`. The old snapshot and candidates are kept.

| Message | Meaning | Do |
| --- | --- | --- |
| `<id>: <url>: <reason>` (`fetch <id> (…)` in `runs.log`) | The page could not be read | Open the URL. Moved: update `url`. Gone for good: `enabled: false`, with a note |
| `0 rows, had N: layout may have changed` | The page was read but the parser found nothing | Fix the parser or the extraction |
| `warning: N rows, had M` | Less than half the rows | Compare the two snapshots; a board can shrink for real |
| `parser failed, skipped` | The parser raised an error | As for 0 rows |

To fix a parser: `uv run landscape fetch <id>`, compare the files in `snapshots/<id>/`, change
`landscape/parse/<name>.py`, add a case to `tests/test_parse.py` with a few lines cut from the new snapshot, then
`uv run pytest tests/test_parse.py` and `uv run landscape parse <id>`.

## Usage-limit waits

Extraction and pricing pages call `claude -p` (D9). On a usage limit the run does not fail: it logs
`usage limit reached; waiting until HH:MM then retrying`, waits for the reset the message states (plus 2 minutes),
or polls every 15 minutes, and gives up on that source if the wait would pass 6 hours (`with_limit_retry` in
`landscape/extract.py`). Leave it running; do not start a second run. Pages already extracted are cached by content
hash in `candidates/.extract-cache/` and are not asked again. To avoid the limit, add `--engine ollama` to `parse`
or `update` (needs [Ollama](https://ollama.com) running).

## Lecture snapshots

1. `uv run landscape snapshot 2027-W06` writes a frozen copy of the whole site to `lectures/2027-W06/` (add
   `--force` to replace an existing week).
2. Commit `lectures/2027-W06/`.
3. `uv run landscape build` includes it under `site/lectures/`; it goes live with the next [publish](#publish).

## Where the data is listed on the page

Sources and the changelog are pages (`sources.html`, `changelog.html`) opened from the hamburger menu; Explore does not list them. Both are built from `sources.yaml` and `data/changelog.yaml`, so adding or removing a source or accepting results needs no page edit.

## Publish

1. Be on `main` with `data/`, `landscape/`, `sources.yaml` and `lectures/` committed. On a fresh clone, create the
   local branch once: `git branch published origin/published`.
2. `uv run landscape publish --dry-run` shows what would change on the live page.
3. `uv run landscape publish`, read the summary, answer `y`. It makes a signed commit on `published`, so your GPG
   signing key must work, and pushes it together with `main`.
4. The hub rebuilds in about a minute: https://fredblain.github.io/res/benchlens/. Commit the new `runs.log` line
   with your next commit.

If your commits do not change the page (docs only, say), it reports nothing to publish and pushes nothing: use
`git push origin main`.

**Run it in a real terminal.** Where there is no keyboard input (for example a `!` command inside Claude Code) it
stops at the question with `EOFError`; nothing is pushed.
