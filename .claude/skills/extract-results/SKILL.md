---
name: extract-results
description: Extract benchmark results from a messy page (vendor launch post, model card, blog, paper page) into quote-checked candidate rows for the agentic-landscape tracker. Use whenever Fred shares a page with benchmark numbers that is not a clean leaderboard, says "extract results from…", "/extract-results", or points at an item in discovery/to-look-at.md.
---

# extract-results

Messy pages go through LLM extraction (P3.2, D9). The model proposes rows; code checks each one. Nothing reaches `data/` here: rows become candidates for review (P3.4, P3.5).

## 1. Register the page
If the page is not yet in `sources.yaml`, use the `add-source` skill with `method: llm-extract`. Then set:
- `kind`: usually `model-card`;
- `trust: self-reported` for a vendor's own page (D2);
- `hash_on: text`.

Show the entry first, as add-source does.

## 2. Fetch and extract
```sh
uv run landscape fetch <source-id>
uv run landscape parse <source-id>            # engine: claude -p (D9)
uv run landscape parse <source-id> --engine ollama   # only if Fred asks
```
`parse` prints every kept row as `score | model | benchmark | "quote"`.
- **Rejected rows:** if a row's quote is not on the page, or its score is not in the quote, it is rejected as `unverified`. Never re-add it by hand.
- **Usage limit:** if `claude -p` hits the limit, the run waits for the reset and retries by itself, for up to 6 hours. Pages already done are cached by content hash, so they are never asked again.

## 3. Report for review
Show Fred, in this order:
1. **Kept rows:** each with its quote and the page link, so each can be checked in seconds.
2. **Rejected (`unverified`) rows:** the model claimed them, but the page doesn't support them.
3. **Held names:** from `unresolved.yaml` for this source, meaning benchmarks, models or scaffolds not in `data/`.

   A held *benchmark* needs Fred's decision. Adding a benchmark needs its family (D3a) and properties (D3e). A different version of a known benchmark is a new benchmark entry, linked by `lineage`. Never add entities, aliases or rows without his ok.

Remember that pages often put scores in charts (images), which have no text to quote. Say so when a page clearly has more results than were extracted.
