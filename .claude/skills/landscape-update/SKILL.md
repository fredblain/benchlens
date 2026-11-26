---
name: landscape-update
description: Run the agentic-landscape update cycle (discover feeds, fetch every source, parse and LLM-extract, diff into CHANGES.md) and summarise the result for Fred in plain words. Use whenever Fred says "run the update", "weekly update", "/landscape-update", "check the sources", "what's new on the boards" or asks to refresh the tracker's data.
---

# landscape-update

One manual run of the pipeline (P6.1). It stops at `CHANGES.md`: Fred reviews it, and nothing reaches `data/` until he ticks lines and runs `landscape accept`. This skill never ticks lines, never runs `accept` and never edits `data/`.

## 1. Run it
```sh
uv run landscape update                 # discover → fetch → parse/extract → diff
uv run landscape update --skip-fetch    # re-parse the snapshots already on disk
uv run landscape update --engine ollama # only if Fred asks (D9 fallback)
```
- **Long runs:** parsing calls `claude -p` for `llm-extract` and pricing pages. Pages already seen are cached by content hash, so only changed pages cost anything. Run the command in the background when many pages changed.
- **Usage limit:** if `claude -p` hits it, the run waits for the reset by itself. Say so; don't restart the run.
- **Pending ticks:** if the run stops with "ticked lines not yet applied", Fred has reviewed the last report but not applied it. Tell him which ids are pending and ask whether to accept them first. Never pass `--force` without his say-so, because it throws his review away.

## 2. Summarise in plain words
Each run appends one line to `runs.log` (P6.2); `landscape accept` adds its own. Compare with the previous lines when something looks unusual, e.g. a source that failed last time too.

Read the command output and `CHANGES.md`, then tell Fred, in this order:
1. **Run health:** sources fetched, unchanged and failed, with the error for each failure (also listed under "Problems in this run" at the end of `CHANGES.md`). "0 rows, had N: layout may have changed" means the page needs a look or its parser a fix; its previous candidates were kept. A failed stage doesn't stop the later ones. Failures in one source never block the rest.
2. **Watched systems:** one line per system, saying what is new or changed:
   - the score, the benchmark and who reported it;
   - flag self-reported numbers and conflicts between sources (D17).
3. **Others:** counts only, unless something stands out (a new top score, a new model family).
4. **What needs his decision:**
   - held (unresolved) names, especially new benchmarks, which need a family (D3a) and properties (D3e); held models and scaffolds are admitted in reviewed batches with `landscape admit --draft` / `--apply` (P6.6);
   - metadata changes, such as context length or prices;
   - new items in `discovery/to-look-at.md` (offer the `extract-results` skill for those).
5. **Next commands:** `landscape accept --dry-run` → `landscape accept` → `landscape build`.

Keep it short; link lines by their id (e.g. `5984420d`) so he can find them in `CHANGES.md`. Don't invent rows or names, and don't judge which model is "best" (D12).

## 3. After Fred ticks
Only when he asks:
1. Run `uv run landscape accept --dry-run` and show the lines.
2. Then run `uv run landscape accept`; it prints the `git diff --stat` of `data/`, which now includes the new `data/changelog.yaml` entries shown on the page (P6.4). Show him the diff before any commit.
3. Run `uv run landscape build` to regenerate `site/`.
