# Changes proposed on 2026-11-25

Tick lines to accept (`[x]`), mark `[-]` to reject for good, leave or delete the rest; then run `landscape accept`. Lines without a checkbox are information only. Nothing in `data/` has changed yet.

Sources: anthropic-pricing (2026-11-25), bedrock-pricing (2026-11-25), claude-plans (2026-11-25), hf-deepseek-r1 (2026-11-25), hf-minimax-m2-5 (2026-11-25), mle-bench (2026-11-25), ollama-deepseek-r1 (2026-11-25), openai-gpt-6-2-launch (2026-11-25), openai-pricing (2026-11-25), swe-bench-leaderboards (2026-11-25), terminal-bench (2026-11-25)

| | Watched | Others |
| --- | --- | --- |
| new result | 16 | 0 |
| price change | 2 | 0 |
| metadata change | 2 | 0 |
| new access | 0 | 2 |

## Watched systems

### claude-opus-4-6

- [x] `694e01d9` **mle-bench** (v1, low, medal_rate) · claude-opus-4-6 · aibuildai: 77.27 · **self-reported** · 2026-03-06 · [source](https://github.com/openai/mle-bench)
- [x] `7ad4f123` **mle-bench** (v1, medium, medal_rate) · claude-opus-4-6 · aibuildai: 61.4 · **self-reported** · 2026-03-06 · [source](https://github.com/openai/mle-bench)
- [x] `e2d69852` **mle-bench** (v1, high, medal_rate) · claude-opus-4-6 · aibuildai: 46.67 · **self-reported** · 2026-03-06 · [source](https://github.com/openai/mle-bench)

### deepseek-r1

- [x] `b9062e16` **mle-bench** (v1, low, medal_rate) · deepseek-r1 · 12h · internagent: 62.12 · **self-reported** · 2025-09-12 · [source](https://github.com/openai/mle-bench)
- [x] `51ea84ef` **mle-bench** (v1, medium, medal_rate) · deepseek-r1 · 12h · internagent: 26.32 · **self-reported** · 2025-09-12 · [source](https://github.com/openai/mle-bench)
- [x] `c150fdac` **mle-bench** (v1, high, medal_rate) · deepseek-r1 · 12h · internagent: 24.44 · **self-reported** · 2025-09-12 · [source](https://github.com/openai/mle-bench)
- [-] `58c65d6a` deepseek-r1 params_total 671 → 684.49 · `"total":684489845504` · [source](https://huggingface.co/api/models/deepseek-ai/DeepSeek-R1)
- [ ] `498676c7` deepseek-r1 context_length 128000 → 160000 · `deepseek-r1:671b 404GB · 160K context window` · [source](https://ollama.com/library/deepseek-r1)

### gemini-3-pro-preview

- [x] `087f0d4d` **mle-bench** (v1, low, medal_rate) · gemini-3-pro-preview · famou-agent-2: 80.3 · **self-reported** · 2026-02-23 · [source](https://github.com/openai/mle-bench)
- [x] `0fad9a1b` **mle-bench** (v1, medium, medal_rate) · gemini-3-pro-preview · famou-agent-2: 64.04 · **self-reported** · 2026-02-23 · [source](https://github.com/openai/mle-bench)
- [x] `38b3978e` **mle-bench** (v1, high, medal_rate) · gemini-3-pro-preview · famou-agent-2: 42.22 · **self-reported** · 2026-02-23 · [source](https://github.com/openai/mle-bench)
- [x] `60d6760a` **mle-bench** (v1, low, medal_rate) · gemini-3-pro-preview · cair-mars-plus: 78.79 · **self-reported** · 2026-02-17 · [source](https://github.com/openai/mle-bench)
- [x] `6e9ee353` **mle-bench** (v1, medium, medal_rate) · gemini-3-pro-preview · cair-mars-plus: 60.53 · **self-reported** · 2026-02-17 · [source](https://github.com/openai/mle-bench)
- [x] `b50b17e3` **mle-bench** (v1, high, medal_rate) · gemini-3-pro-preview · cair-mars-plus: 44.44 · **self-reported** · 2026-02-17 · [source](https://github.com/openai/mle-bench)
- [x] `30db2d27` **mle-bench** (v1, low, medal_rate) · gemini-3-pro-preview · 12h · mlevolve: 80.3 · **self-reported** · 2026-02-14 · [source](https://github.com/openai/mle-bench)
- [x] `c1cd47fe` **mle-bench** (v1, medium, medal_rate) · gemini-3-pro-preview · 12h · mlevolve: 57.89 · **self-reported** · 2026-02-14 · [source](https://github.com/openai/mle-bench)
- [x] `c5954b75` **mle-bench** (v1, high, medal_rate) · gemini-3-pro-preview · 12h · mlevolve: 42.22 · **self-reported** · 2026-02-14 · [source](https://github.com/openai/mle-bench)
- [x] `6be0f2a9` **swe-bench-verified** (unversioned, resolve_rate) · gemini-3-pro-preview · high · mini-swe-agent-v2: 69.6 · new system · maintainer · 2026-02-26 · [source](https://www.swebench.com/)

### minimax-m2-5

- [-] `966eb122` minimax-m2-5-bedrock-eu price.per_mtok_in 0.36 → 0.3 · `MiniMax M2.5 $ 0.30 $ 1.20` · [source](https://aws.amazon.com/bedrock/pricing/) · check the region: this option is Europe (Frankfurt), Europe (Stockholm), Europe (Ireland), Europe (Milan), as listed on the Bedrock pricing page
- [-] `b20a28fe` minimax-m2-5-bedrock-eu price.per_mtok_out 1.44 → 1.2 · `MiniMax M2.5 $ 0.30 $ 1.20` · [source](https://aws.amazon.com/bedrock/pricing/) · check the region: this option is Europe (Frankfurt), Europe (Stockholm), Europe (Ireland), Europe (Milan), as listed on the Bedrock pricing page

## Other systems: accept in bulk

- [ ] `all-others` accept every line in this section

### claude-opus-5-5

- not tracked: claude-opus-5-5 api per_mtok_in 4 · `Input $4 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5-5 api per_mtok_out 20 · `Output $20 / MTok` · [source](https://claude.com/pricing)

## Benchmarks

- held benchmark 'AA‑AnalystAgent' from openai-gpt-6-2-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Terminal-Bench-Science 0.1' from openai-gpt-6-2-launch (1 rows): add it (family D3a, properties D3e) or leave it out

## Unresolved names

243 names held in `unresolved.yaml` (488 rows); the top 20:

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

- mle-bench: 5 rows already in data
- swe-bench-leaderboards: 9 rows already in data
- terminal-bench: 3 rows already in data
