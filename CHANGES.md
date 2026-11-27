# Changes proposed on 2026-11-27

Tick lines to accept (`[x]`), mark `[-]` to reject for good, leave or delete the rest; then run `landscape accept`. Lines without a checkbox are information only. Nothing in `data/` has changed yet.

Sources: anthropic-opus-4-5-system-card (2026-11-25), anthropic-pricing (2026-11-25), bedrock-pricing (2026-11-25), claude-plans (2026-11-25), commit0-leaderboard (2026-11-27), cybergym (2026-11-27), cybergym-e2e (2026-11-27), fea-bench-leaderboard (2026-11-27), google-gemini-3-launch (2026-11-25), hf-beam-1-0 (2026-11-27), hf-deepseek-r1 (2026-11-26), hf-deepseek-v3-2-speciale (2026-11-26), hf-deepseek-v4-1-flash-1017 (2026-11-27), hf-deepseek-v4-pro-0813 (2026-11-27), hf-deepswe-preview (2026-11-26), hf-glm-4-5 (2026-11-26), hf-glm-4-6 (2026-11-26), hf-glm-5-3 (2026-11-27), hf-glm-5-3-flash (2026-11-27), hf-hy4 (2026-11-27), hf-hy4-flash (2026-11-27), hf-hy4-preview (2026-11-27), hf-inkling (2026-11-27), hf-inkling-small (2026-11-27), hf-inkling-small-2 (2026-11-27), hf-kimi-k2-instruct (2026-11-26), hf-kimi-k3 (2026-11-27), hf-kimi-k3-1-pro (2026-11-27), hf-llama-3-1-405b-instruct (2026-11-26), hf-mimo-v2-6-flash (2026-11-27), hf-mimo-v2-6-pro (2026-11-27), hf-minimax-m2-5 (2026-11-26), hf-minimax-m3 (2026-11-27), hf-mistral-large-4 (2026-11-27), hf-nemotron-3-5-super-vl (2026-11-27), hf-qwen2-5-coder-32b-instruct (2026-11-26), hf-qwen3-coder-30b-a3b-instruct (2026-11-26), hf-qwen3-coder-480b-a35b-instruct (2026-11-26), mle-bench (2026-11-25), ollama-deepseek-r1 (2026-11-26), openai-gpt-6-2-launch (2026-11-25), openai-pricing (2026-11-25), swe-bench-leaderboards (2026-11-25), terminal-bench (2026-11-26)

11 rejected ids hidden (`review/rejected.txt`).

| | Watched | Others |
| --- | --- | --- |
| new result | 24 | 24 |
| metadata change | 0 | 1 |
| new access | 0 | 22 |

## Watched systems

### claude-opus-4-5

- [ ] `991a5282` **cybergym** (unversioned, pass@1) · claude-opus-4-5 · unspecified: 50.63 · **self-reported** · 2026-02-05 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)

### claude-opus-4-6

- [ ] `e9480255` **cybergym-e2e** (unversioned, resolve_rate) · claude-opus-4-6 · $10 / 90 min · claude-code: 15.7 · new system · maintainer · 2026-06-03 · [source](https://www.cybergym.io/cybergym-e2e/)
- [ ] `3610c2a9` **cybergym-e2e** (unversioned, resolve_rate) · claude-opus-4-6 · No cost cap / 90 min · claude-code: 26.2 · new system · maintainer · 2026-06-03 · [source](https://www.cybergym.io/cybergym-e2e/)
- [ ] `be774fe3` **cybergym** (unversioned, pass@1) · claude-opus-4-6 · unspecified: 66.6 · new system · **self-reported** · 2026-02-05 · [source](https://www.anthropic.com/claude-opus-4-6-system-card)

### deepseek-r1

- [ ] `61645ea6` **fea-bench** (unversioned, lite, resolve_rate) · deepseek-r1 · fea-bench-rag-bm25: 12 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `77c6a613` **fea-bench** (unversioned, full, resolve_rate) · deepseek-r1 · fea-bench-rag-bm25: 10.49 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)

### gemini-3-pro-preview

- [ ] `909c22d3` **terminal-bench-2-0** (2.0, resolve_rate) · gemini-3-pro-preview · unspecified: 54.2 · **self-reported** · 2025-11-24 · [source](https://www.anthropic.com/claude-opus-4-5-system-card)
- [ ] `46503a71` **mle-bench** (v1, low, medal_rate) · gemini-3-pro-preview · pievolve: 80.3 · new system · **self-reported** · 2026-01-05 · [source](https://github.com/openai/mle-bench)
- [ ] `7373a0ca` **mle-bench** (v1, medium, medal_rate) · gemini-3-pro-preview · pievolve: 58.77 · new system · **self-reported** · 2026-01-05 · [source](https://github.com/openai/mle-bench)
- [ ] `d9f7e8ef` **mle-bench** (v1, high, medal_rate) · gemini-3-pro-preview · pievolve: 40 · new system · **self-reported** · 2026-01-05 · [source](https://github.com/openai/mle-bench)
- [ ] `93642930` **mle-bench** (v1, all, medal_rate) · gemini-3-pro-preview · pievolve: 61.33 · new system · **self-reported** · 2026-01-05 · [source](https://github.com/openai/mle-bench)
- [ ] `1b52eb9c` **mle-bench** (v1, low, medal_rate) · gemini-3-pro-preview · cair-mars: 74.24 · new system · **self-reported** · 2026-01-25 · [source](https://github.com/openai/mle-bench)
- [ ] `47a223d1` **mle-bench** (v1, medium, medal_rate) · gemini-3-pro-preview · cair-mars: 52.63 · new system · **self-reported** · 2026-01-25 · [source](https://github.com/openai/mle-bench)
- [ ] `0a5ac0a7` **mle-bench** (v1, high, medal_rate) · gemini-3-pro-preview · cair-mars: 37.78 · new system · **self-reported** · 2026-01-25 · [source](https://github.com/openai/mle-bench)
- [ ] `4306ef8f` **mle-bench** (v1, all, medal_rate) · gemini-3-pro-preview · cair-mars: 56 · new system · **self-reported** · 2026-01-25 · [source](https://github.com/openai/mle-bench)
- [ ] `dde32ddc` **mle-bench** (v1, low, medal_rate) · gemini-3-pro-preview · 12h · pievolve: 74.24 · new system · **self-reported** · 2026-01-05 · [source](https://github.com/openai/mle-bench)
- [ ] `eef75f82` **mle-bench** (v1, medium, medal_rate) · gemini-3-pro-preview · 12h · pievolve: 45.61 · new system · **self-reported** · 2026-01-05 · [source](https://github.com/openai/mle-bench)
- [ ] `646a84be` **mle-bench** (v1, high, medal_rate) · gemini-3-pro-preview · 12h · pievolve: 35.55 · new system · **self-reported** · 2026-01-05 · [source](https://github.com/openai/mle-bench)
- [ ] `f7b63f77` **mle-bench** (v1, all, medal_rate) · gemini-3-pro-preview · 12h · pievolve: 52 · new system · **self-reported** · 2026-01-05 · [source](https://github.com/openai/mle-bench)
- [ ] `a9a18843` **mle-bench** (v1, low, medal_rate) · gemini-3-pro-preview · leeroo: 68.18 · new system · **self-reported** · 2025-12-07 · [source](https://github.com/openai/mle-bench)
- [ ] `a56ad344` **mle-bench** (v1, medium, medal_rate) · gemini-3-pro-preview · leeroo: 44.74 · new system · **self-reported** · 2025-12-07 · [source](https://github.com/openai/mle-bench)
- [ ] `ed07bfec` **mle-bench** (v1, high, medal_rate) · gemini-3-pro-preview · leeroo: 40 · new system · **self-reported** · 2025-12-07 · [source](https://github.com/openai/mle-bench)
- [ ] `c9e6b2d5` **mle-bench** (v1, all, medal_rate) · gemini-3-pro-preview · leeroo: 50.67 · new system · **self-reported** · 2025-12-07 · [source](https://github.com/openai/mle-bench)
- [ ] `b7d2e12d` **swe-bench-verified** (unversioned, resolve_rate) · gemini-3-pro-preview · live-swe-agent: 77.4 · new system · **self-reported** · 2025-11-20 · [source](https://www.swebench.com/)

## Other systems: accept in bulk

- [x] `all-others` accept every line in this section

### claude-fable-5

- not tracked: claude-fable-5 api per_mtok_in 10 · `Input $10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5 api per_mtok_out 50 · `Output $50 / MTok` · [source](https://claude.com/pricing)

### claude-fable-5-1

- not tracked: claude-fable-5-1 api per_mtok_in 10 · `Input $10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5-1 api per_mtok_out 50 · `Output $50 / MTok` · [source](https://claude.com/pricing)

### claude-fable-5-2

- not tracked: claude-fable-5-2 api per_mtok_in 8 · `Input $8 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5-2 api per_mtok_out 40 · `Output $40 / MTok` · [source](https://claude.com/pricing)

### claude-haiku-5-5

- not tracked: claude-haiku-5-5 api per_mtok_in 0.1 · `Input Prompts ≤ 100K tokens $0.10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-haiku-5-5 api per_mtok_out 0.5 · `Output Prompts ≤ 100K tokens $0.50 / MTok` · [source](https://claude.com/pricing)

### claude-opus-4-8

- not tracked: claude-opus-4-8 api per_mtok_in 5 · `Input $5 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-4-8 api per_mtok_out 25 · `Output $25 / MTok` · [source](https://claude.com/pricing)

### claude-opus-5

- not tracked: claude-opus-5 api per_mtok_in 5 · `Input $5 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5 api per_mtok_out 25 · `Output $25 / MTok` · [source](https://claude.com/pricing)

### claude-opus-5-5

- not tracked: claude-opus-5-5 api per_mtok_in 4 · `Input $4 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5-5 api per_mtok_out 20 · `Output $20 / MTok` · [source](https://claude.com/pricing)

### claude-sonnet-4

- [ ] `f2183076` **fea-bench** (unversioned, lite, resolve_rate) · claude-sonnet-4 · probe-swe-agent: 38.5 · new system · **self-reported** · 2026-11-26 · [source](https://gmago-leway.github.io/fea-bench.github.io/)

### claude-sonnet-5

- not tracked: claude-sonnet-5 api per_mtok_in 2 · `Input $2 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-sonnet-5 api per_mtok_out 10 · `Output $10 / MTok` · [source](https://claude.com/pricing)

### claude-sonnet-5-5

- not tracked: claude-sonnet-5-5 api per_mtok_in 2 · `Input $2 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-sonnet-5-5 api per_mtok_out 10 · `Output $10 / MTok` · [source](https://claude.com/pricing)

### codestral-22b-v0-1

- [ ] `6d695d2d` **fea-bench** (unversioned, lite, resolve_rate) · codestral-22b-v0-1 · fea-bench-rag-bm25: 0 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `6c221757` **fea-bench** (unversioned, full, resolve_rate) · codestral-22b-v0-1 · fea-bench-rag-bm25: 1.43 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)

### deepseek-r1-distill-qwen-32b

- [ ] `a18140af` **fea-bench** (unversioned, lite, resolve_rate) · deepseek-r1-distill-qwen-32b · fea-bench-rag-bm25: 7 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `0432fb17` **fea-bench** (unversioned, full, resolve_rate) · deepseek-r1-distill-qwen-32b · fea-bench-rag-bm25: 4.78 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `625125cc` deepseek-r1-distill-qwen-32b context_length — → 128000 · `deepseek-r1:32b 20GB · 128K context window` · [source](https://ollama.com/library/deepseek-r1)

### deepseek-v3

- [ ] `899ea507` **cybergym** (unversioned, pass@1) · deepseek-v3 · openhands: 3.58 · new system · maintainer · 2025-05-15 · [source](https://www.cybergym.io/cybergym/)
- [ ] `2e2de90d` **fea-bench** (unversioned, lite, resolve_rate) · deepseek-v3 · agentless-lite: 11 · new system · maintainer · 2025-03-29 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `2150fdff` **fea-bench** (unversioned, lite, resolve_rate) · deepseek-v3 · fea-bench-rag-bm25: 13 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `e4b38bca` **fea-bench** (unversioned, full, resolve_rate) · deepseek-v3 · fea-bench-rag-bm25: 8.21 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)

### glm-5-3

- not tracked: glm-5-3 api (Standard, Global CRIS) per_mtok_in 1.68 · `Global CRIS $ 1.68 $ 5.28` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: glm-5-3 api (Standard, Global CRIS) per_mtok_out 5.28 · `Global CRIS $ 1.68 $ 5.28` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: glm-5-3 api (Standard, US CRIS) per_mtok_in 1.848 · `US CRIS $ 1.848 $ 5.808` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: glm-5-3 api (Standard, US CRIS) per_mtok_out 5.808 · `US CRIS $ 1.848 $ 5.808` · [source](https://aws.amazon.com/bedrock/pricing/)

### gpt-4-turbo-2024-04-09

- [ ] `3a19baf0` **fea-bench** (unversioned, lite, resolve_rate) · gpt-4-turbo-2024-04-09 · agentless-lite: 3.5 · new system · maintainer · 2025-03-29 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `7ea40cd9` **fea-bench** (unversioned, lite, resolve_rate) · gpt-4-turbo-2024-04-09 · fea-bench-rag-bm25: 2 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `0662d41a` **fea-bench** (unversioned, full, resolve_rate) · gpt-4-turbo-2024-04-09 · fea-bench-rag-bm25: 3.14 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)

### gpt-4o-2024-05-13

- [ ] `a7e200d0` **fea-bench** (unversioned, lite, resolve_rate) · gpt-4o-2024-05-13 · agentless-lite: 9.5 · new system · maintainer · 2025-03-29 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `98afd37f` **fea-bench** (unversioned, lite, resolve_rate) · gpt-4o-2024-05-13 · agentless: 9 · new system · maintainer · 2025-03-29 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `b543b576` **fea-bench** (unversioned, lite, resolve_rate) · gpt-4o-2024-05-13 · fea-bench-rag-bm25: 4 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `7c93f905` **fea-bench** (unversioned, full, resolve_rate) · gpt-4o-2024-05-13 · fea-bench-rag-bm25: 5.28 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)

### o1-2024-12-17

- [ ] `a78d2898` **fea-bench** (unversioned, lite, resolve_rate) · o1-2024-12-17 · agentless-lite: 10 · new system · maintainer · 2025-03-29 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `fa2088fe` **fea-bench** (unversioned, lite, resolve_rate) · o1-2024-12-17 · agentless: 14 · new system · maintainer · 2025-03-29 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `257e27c4` **fea-bench** (unversioned, lite, resolve_rate) · o1-2024-12-17 · fea-bench-rag-bm25: 5 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `b8b0b669` **fea-bench** (unversioned, full, resolve_rate) · o1-2024-12-17 · fea-bench-rag-bm25: 6.78 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)

### o1-mini-2024-09-12

- [ ] `89e9f6e3` **fea-bench** (unversioned, lite, resolve_rate) · o1-mini-2024-09-12 · agentless-lite: 4.5 · new system · maintainer · 2025-03-29 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `a9bdca43` **fea-bench** (unversioned, lite, resolve_rate) · o1-mini-2024-09-12 · agentless: 4.5 · new system · maintainer · 2025-03-29 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `f8796151` **fea-bench** (unversioned, lite, resolve_rate) · o1-mini-2024-09-12 · fea-bench-rag-bm25: 1 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)
- [ ] `04e18887` **fea-bench** (unversioned, full, resolve_rate) · o1-mini-2024-09-12 · fea-bench-rag-bm25: 2.28 · new system · maintainer · 2025-02-08 · [source](https://gmago-leway.github.io/fea-bench.github.io/)

## Benchmarks

- **cybergym-e2e**: first 2 results (listed above)
- held benchmark 'AA‑AnalystAgent' from openai-gpt-6-2-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'GPQA Diamond' from google-gemini-3-launch (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Humanity’s Last Exam' from google-gemini-3-launch (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'ARC-AGI-2' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MMMU-Pro' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MathArena Apex' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'SimpleQA Verified' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Video-MMMU' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'τ2-bench' from anthropic-opus-4-5-system-card (12 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'τ²-Bench' from anthropic-opus-4-5-system-card (11 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'WebArena' from anthropic-opus-4-5-system-card (10 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'BrowseComp-Plus' from anthropic-opus-4-5-system-card (8 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'GPQA Diamond' from anthropic-opus-4-5-system-card (6 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MMMLU' from anthropic-opus-4-5-system-card (6 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'ARC-AGI-2' from anthropic-opus-4-5-system-card (5 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MMMU' from anthropic-opus-4-5-system-card (5 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Multi-agent search (internal)' from anthropic-opus-4-5-system-card (5 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'LAB-Bench FigQA' from anthropic-opus-4-5-system-card (4 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'OSWorld' from anthropic-opus-4-5-system-card (4 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'FinanceAgent' from anthropic-opus-4-5-system-card (3 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MCP Atlas' from anthropic-opus-4-5-system-card (3 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'AIME 2025' from anthropic-opus-4-5-system-card (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MCP-Atlas' from anthropic-opus-4-5-system-card (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'ARC-AGI-1' from anthropic-opus-4-5-system-card (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'SpreadsheetBench' from anthropic-opus-4-5-system-card (1 rows): add it (family D3a, properties D3e) or leave it out

## Unresolved names

236 names held in `unresolved.yaml` (337 rows); the top 20:

- model 'Undisclosed' · swe-bench-leaderboards · 24 rows
- model 'DeepSeek-V4-Flash' · cybergym · 11 rows
- scaffold 'mini-swe-agent-v0' · swe-bench-leaderboards · 6 rows
- model 'GLM-5.2' · cybergym · 5 rows
- multi-model 'claude-3-5-sonnet-20241022 + gpt-4o-2024-08-06' · swe-bench-leaderboards · 4 rows
- model 'gpt-5 (low verbosity/effort)' · mle-bench · 4 rows
- model 'undisclosed' · mle-bench · 4 rows
- multi-model 'o3 + GPT-4.1' · mle-bench · 4 rows
- scaffold 'Terminus-2' · anthropic-opus-4-5-system-card · 4 rows
- model 'DeepSeek-V4.1-Flash' · cybergym · 4 rows
- model 'GPT-4.1' · cybergym · 4 rows
- model 'Qwen 2.5' · swe-bench-leaderboards · 3 rows
- model 'DeepSeek-V4-Pro' · cybergym · 3 rows
- model 'GLM-5.1' · cybergym · 3 rows
- model 'GPT-5.4' · cybergym · 3 rows
- scaffold 'Codex CLI' · cybergym · 3 rows
- scaffold 'OpenAI Agent' · cybergym · 3 rows
- scaffold 'Sangfor AI' · cybergym · 3 rows
- multi-model 'claude-3-5-sonnet-20241022 + claude-3.5-sonnet-20241022' · swe-bench-leaderboards · 2 rows
- multi-model 'claude-sonnet-4.5 + gpt-5' · swe-bench-leaderboards · 2 rows

## Unchanged

- anthropic-opus-4-5-system-card: 7 rows already in data
- commit0-leaderboard: 2 rows already in data
- cybergym: 7 rows already in data
- mle-bench: 84 rows already in data
- openai-gpt-6-2-launch: 1 rows already in data
- swe-bench-leaderboards: 52 rows already in data
- terminal-bench: 53 rows already in data
