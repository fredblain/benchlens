# Open questions

Design questions Claude Code could not settle from `docs/plan.md` or `docs/decisions.md`. Answers go into `docs/decisions.md`; then the entry here is marked answered.

## Q1 (P0.5): ponytail's task ledger and status band
Raised 2026-11-25 while reviewing ponytail v5.3.3 (commit ebd8654) before installing it.

The plan covers only ponytail's mode (`full` / `lite`). The plugin also ships:
- **Task ledger, on by default** (`ledger: true`). After every turn, it writes the task's row (cost, turns, agent time, tokens, reuse, tests, task name) to `~/.config/ponytail/band/<project>.csv` and builds a local `board.html`. Everything stays on this machine.
- **Optional webhook** (`webhookUrl`, empty by default). If set, each row is also POSTed to that URL. With it empty, nothing leaves the machine; I checked that the webhook is the plugin's only network call.
- **A status band** above the prompt (cost, tokens, reuse %), shown by default, hidden with `/ponytail band off`.
- **Hooks** on SessionStart, SubagentStart and UserPromptSubmit (Node). They inject the ponytail rules and a short repo map; none of them writes into the repo.
- `/ponytail band import` reads past Claude Code session transcripts into the ledger. It runs only when you type it.

Question: keep the ledger on (default), or install with `--config ledger=false`? The webhook stays empty either way.

Status: answered 2026-11-25. Ledger on, no webhook; installed at user scope. Recorded in decisions.md under "Tooling".

## Q2 (raised at P1.7): model size and required resources
Raised 2026-11-25 by Fred: do we account for model size and required resources (e.g. memory)?

Current state: D13 gives Model `params_total`, `params_active`, `download_size_gb` per quantisation, `context_length` and `local_runtime`, and the requirements panel (P4.7) has "max active params" and "my hardware memory (GB)". Gaps:
1. There's no memory requirement. Download size is a lower bound; the KV cache (which grows with context) and runtime overhead come on top, so "fits in 16 GB" based on download size alone gives false positives.
2. Sources often don't name the quantisation (Ollama: `deepseek-r1:671b` 404 GB), so "at 4-bit" can't be evaluated.
3. Distilled variants (`deepseek-r1:7b/14b/32b`) are separate models with their own (unreported) scores; only the 671B model carries benchmark results.
4. Quantised local runs may score below published full-precision results.
5. Hardware type (GPU VRAM, unified memory, CPU) isn't modelled.

Options:
- (a) Add `memory_gb` per quantisation **when a source states it**; otherwise compute an estimate (weights + KV cache at a stated context + overhead), with a published formula, flagged as an estimate.
- (b) Keep `download_size_gb` only, and label the panel "download size", not "fits in memory".
- (c) Also treat distilled and quantised variants as separate models linked to their base (e.g. `base_model`, `quantisation`), so results never transfer silently.

Needed by P4.7 (requirements panel), and by P2.7 if model-metadata sources should collect these fields.

Status: answered 2026-11-25. Option (c) chosen, recorded as D16, built in P1.8. Gaps 1 and 2: full memory estimate, recorded as D20, built in P4.7 (stated memory, else weights + KV cache + overhead; an unnamed quantisation is not used). Gap 5 (hardware type): not modelled; one memory number. Gap 4: noted in the panel.

## Q3 (raised at P6.1): rejections that come back when a date changes
Raised 2026-11-26 during the first full `landscape update`.

A CHANGES.md line id is a hash of the whole change, including `date_reported`. For extracted pages (D9), `date_reported` is the page's own date only when the model quotes it and the quote is on the page; otherwise it falls back to the fetch date. The P4.8 prompt change gave the Opus 4.5 system card a new cache key, the re-extraction did not verify the date, and the 5 lines Fred rejected on 2026-11-25 (`140f6be7`, `ffd47ff5`, `acb29118`, `c18c01e3`, plus one superseded) came back under new ids with date 2026-11-25 instead of 2025-11-24. Accepted rows were not affected (matching against data/ ignores the date).

Options:
- (a) Key rejections on the claim without dates (benchmark setting, system, score, source URL), so a re-dated row stays rejected. A changed score still comes back.
- (b) Keep ids as they are; Fred re-rejects after a re-extraction.
- (c) (a) plus: when an extracted row's date falls back to the fetch date but data/ already holds the same claim with an earlier date, keep the earlier date.

Recommendation: (c). Needed by P6.2/P6.3 at the latest, since every prompt change will otherwise resurface old rejections.

Status: answered 2026-11-26. Option (c), recorded as D21, built in P6.2.
