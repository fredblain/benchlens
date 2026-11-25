# Changes proposed on 2026-11-25

Tick lines to accept (`[x]`), mark `[-]` to reject for good, leave or delete the rest; then run `landscape accept`. Lines without a checkbox are information only. Nothing in `data/` has changed yet.

Sources: anthropic-opus-4-5-system-card (2026-11-25), anthropic-pricing (2026-11-25), bedrock-pricing (2026-11-25), claude-plans (2026-11-25), google-gemini-3-launch (2026-11-25), hf-deepseek-r1 (2026-11-25), hf-minimax-m2-5 (2026-11-25), mle-bench (2026-11-25), ollama-deepseek-r1 (2026-11-25), openai-gpt-6-2-launch (2026-11-25), openai-pricing (2026-11-25), swe-bench-leaderboards (2026-11-25), terminal-bench (2026-11-25)

3 rejected ids hidden (`review/rejected.txt`).

| | Watched | Others |
| --- | --- | --- |
| new result | 6 | 1 |
| metadata change | 1 | 0 |
| new access | 0 | 2 |

## Watched systems

### claude-opus-4-5

- [-] `140f6be7` **swe-bench-verified** (unversioned, resolve_rate) · claude-opus-4-5 · no extended thinking · unspecified: 80.9 · new system · **self-reported** · 2025-11-24 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)
- [x] `5984420d` **swe-bench-verified** (unversioned, resolve_rate) · claude-opus-4-5 · 64k thinking · unspecified: 80.6 · new system · **self-reported** · 2025-11-24 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)
- [-] `ffd47ff5` **swe-bench-pro** (unversioned, resolve_rate) · claude-opus-4-5 · 64k thinking · unspecified: 51.6 · new system · **self-reported** · 2025-11-24 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)
- [x] `be43c1a0` **swe-bench-verified** (unversioned, resolve_rate) · claude-opus-4-5 · no thinking · unspecified: 80.9 · new system · **self-reported** · 2025-11-24 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)
- [-] `acb29118` **swe-bench-pro** (unversioned, resolve_rate) · claude-opus-4-5 · no thinking · unspecified: 52 · new system · **self-reported** · 2025-11-24 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)

### deepseek-r1

- [ ] `498676c7` deepseek-r1 context_length 128000 → 160000 · `deepseek-r1:671b 404GB · 160K context window` · [source](https://ollama.com/library/deepseek-r1)

### gemini-3-pro-preview

- [-] `c18c01e3` **swe-bench-verified** (unversioned, resolve_rate) · gemini-3-pro-preview · unspecified: 76.2 · **self-reported** · 2025-11-24 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)

## Other systems: accept in bulk

- [ ] `all-others` accept every line in this section

### claude-opus-5-5

- not tracked: claude-opus-5-5 api per_mtok_in 4 · `Input $4 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5-5 api per_mtok_out 20 · `Output $20 / MTok` · [source](https://claude.com/pricing)

### claude-sonnet-4-5

- [x] `b253ad33` **swe-bench-verified** (unversioned, resolve_rate) · claude-sonnet-4-5 · unspecified: 77.2 · **self-reported** · 2025-11-24 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)

## Benchmarks

- held benchmark 'AA‑AnalystAgent' from openai-gpt-6-2-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Terminal-Bench-Science 0.1' from openai-gpt-6-2-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'τ2-bench' from anthropic-opus-4-5-system-card (12 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'τ²-Bench' from anthropic-opus-4-5-system-card (11 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'WebArena' from anthropic-opus-4-5-system-card (10 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'BrowseComp-Plus' from anthropic-opus-4-5-system-card (8 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'GPQA Diamond' from anthropic-opus-4-5-system-card (6 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MMMLU' from anthropic-opus-4-5-system-card (6 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Terminal-bench 2.0' from anthropic-opus-4-5-system-card (6 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'ARC-AGI-2' from anthropic-opus-4-5-system-card (5 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MMMU' from anthropic-opus-4-5-system-card (5 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Multi-agent search (internal)' from anthropic-opus-4-5-system-card (5 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'LAB-Bench FigQA' from anthropic-opus-4-5-system-card (4 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'OSWorld' from anthropic-opus-4-5-system-card (4 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'FinanceAgent' from anthropic-opus-4-5-system-card (3 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MCP Atlas' from anthropic-opus-4-5-system-card (3 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Terminal-Bench 2.0' from anthropic-opus-4-5-system-card (3 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'AIME 2025' from anthropic-opus-4-5-system-card (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MCP-Atlas' from anthropic-opus-4-5-system-card (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'SWE-bench Multilingual' from anthropic-opus-4-5-system-card (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'ARC-AGI-1' from anthropic-opus-4-5-system-card (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'CyberGym' from anthropic-opus-4-5-system-card (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'SpreadsheetBench' from anthropic-opus-4-5-system-card (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'GPQA Diamond' from google-gemini-3-launch (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Humanity’s Last Exam' from google-gemini-3-launch (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'ARC-AGI-2' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MMMU-Pro' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MathArena Apex' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'SimpleQA Verified' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Terminal-Bench 2.0 2.0' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Video-MMMU' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out

## Unresolved names

247 names held in `unresolved.yaml` (492 rows); the top 20:

- model 'Undisclosed' · swe-bench-leaderboards · 24 rows
- model 'Gemini-2.5-Pro' · mle-bench · 16 rows
- scaffold 'AIDE' · mle-bench · 16 rows
- model 'claude-3-5-sonnet-20241022' · swe-bench-leaderboards · 12 rows
- model 'gpt-4o-2024-08-06' · mle-bench · 12 rows
- scaffold 'OpenHands' · swe-bench-leaderboards · 9 rows
- scaffold 'SWE-agent' · swe-bench-leaderboards · 8 rows
- model 'o1-preview' · mle-bench · 8 rows
- scaffold 'PiEvolve (Fractal AI Research)' · mle-bench · 8 rows
- scaffold 'R&D-Agent' · mle-bench · 8 rows
- model 'claude-4-sonnet-20250514' · swe-bench-leaderboards · 7 rows
- scaffold 'EPAM AI/Run Developer Agent' · swe-bench-leaderboards · 6 rows
- scaffold 'RAG baseline' · swe-bench-leaderboards · 6 rows
- model 'gpt-4o-2024-05-13' · swe-bench-leaderboards · 4 rows
- multi-model 'claude-3-5-sonnet-20241022 + gpt-4o-2024-08-06' · swe-bench-leaderboards · 4 rows
- scaffold 'Amazon Q Developer Agent' · swe-bench-leaderboards · 4 rows
- scaffold 'Lingma Agent' · swe-bench-leaderboards · 4 rows
- scaffold 'Tools' · swe-bench-leaderboards · 4 rows
- model 'Deepseek-V3.2-Speciale' · mle-bench · 4 rows
- model 'claude-3-5-sonnet-20240620' · mle-bench · 4 rows

## Unchanged

- mle-bench: 20 rows already in data
- swe-bench-leaderboards: 10 rows already in data
- terminal-bench: 3 rows already in data
