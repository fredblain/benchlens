# Changes proposed on 2026-12-08

Tick lines to accept (`[x]`), mark `[-]` to reject for good, leave or delete the rest; then run `landscape accept`. Lines without a checkbox are information only. Nothing in `data/` has changed yet.

Sources: anthropic-opus-4-5-system-card (2026-11-25), anthropic-pricing (2026-11-25), bedrock-pricing (2026-11-25), claude-plans (2026-11-25), codesign-bench (2026-12-08), commit0-leaderboard (2026-11-27), cybergym (2026-11-27), cybergym-e2e (2026-11-27), epoch-ai (2026-11-27), fea-bench-leaderboard (2026-11-27), google-gemini-3-launch (2026-11-25), hf-beam-1-0 (2026-11-27), hf-deepseek-r1 (2026-11-26), hf-deepseek-v3-2-speciale (2026-11-26), hf-deepseek-v4-1-flash-1017 (2026-11-27), hf-deepseek-v4-pro-0813 (2026-11-27), hf-deepswe-preview (2026-11-26), hf-glm-4-5 (2026-11-26), hf-glm-4-6 (2026-11-26), hf-glm-5-3 (2026-11-27), hf-glm-5-3-flash (2026-11-27), hf-hy4 (2026-11-27), hf-hy4-flash (2026-11-27), hf-hy4-preview (2026-11-27), hf-inkling (2026-11-27), hf-inkling-small (2026-11-27), hf-inkling-small-2 (2026-11-27), hf-kimi-k2-instruct (2026-11-26), hf-kimi-k3 (2026-11-27), hf-kimi-k3-1-pro (2026-11-27), hf-llama-3-1-405b-instruct (2026-11-26), hf-mimo-v2-6-flash (2026-11-27), hf-mimo-v2-6-pro (2026-11-27), hf-minimax-m2-5 (2026-11-26), hf-minimax-m3 (2026-11-27), hf-mistral-large-4 (2026-11-27), hf-nemotron-3-5-super-vl (2026-11-27), hf-qwen2-5-coder-32b-instruct (2026-11-26), hf-qwen3-8-27b (2026-12-08), hf-qwen3-coder-30b-a3b-instruct (2026-11-26), hf-qwen3-coder-480b-a35b-instruct (2026-11-26), mle-bench (2026-11-25), ollama-deepseek-r1 (2026-11-26), openai-gpt-6-2-launch (2026-11-25), openai-pricing (2026-11-25), swe-bench-leaderboards (2026-11-25), terminal-bench (2026-11-26)

13 rejected ids hidden (`review/rejected.txt`).

| | Watched | Others |
| --- | --- | --- |
| new result | 0 | 10 |
| new access | 0 | 26 |

## Watched systems

Nothing new for watched systems.

## Other systems: accept in bulk

- [ ] `all-others` accept every line in this section

### claude-fable-5

- not tracked: claude-fable-5 api per_mtok_in 10 · `Fable 5 Prompt caching Read $1 / MTok Write $12.50 / MTok Input $10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5 api per_mtok_out 50 · `Fable 5 Prompt caching Read $1 / MTok Write $12.50 / MTok Input $10 / MTok Output $50 / MTok` · [source](https://claude.com/pricing)

### claude-fable-5-1

- not tracked: claude-fable-5-1 api per_mtok_in 10 · `Fable 5.1 Prompt caching Read $0.25 / MTok Write $12.50 / MTok Input $10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5-1 api per_mtok_out 50 · `Fable 5.1 Prompt caching Read $0.25 / MTok Write $12.50 / MTok Input $10 / MTok Output $50 / MTok` · [source](https://claude.com/pricing)

### claude-fable-5-2

- not tracked: claude-fable-5-2 api per_mtok_in 8 · `Fable 5.2 Next generation intelligence for long-running agents Prompt caching Read $0.20 / MTok Write $10 / MTok Input $8 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5-2 api per_mtok_out 40 · `Input $8 / MTok Output $40 / MTok` · [source](https://claude.com/pricing)

### claude-haiku-5-5

- not tracked: claude-haiku-5-5 api per_mtok_in 0.1 · `Input Prompts ≤ 100K tokens $0.10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-haiku-5-5 api per_mtok_out 0.5 · `Output Prompts ≤ 100K tokens $0.50 / MTok` · [source](https://claude.com/pricing)

### claude-opus-4-8

- [x] `aa5a4f81` **co-design-bench** (unversioned, criteria_pass_rate) · claude-opus-4-8 · low · claude-code: 58.1 · new system · maintainer · 2026-10-19 · [source](https://codesignbench.github.io/)
- not tracked: claude-opus-4-8 api per_mtok_in 5 · `Opus 4.8 Prompt caching Read $0.50 / MTok Write $6.25 / MTok Input $5 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-4-8 api per_mtok_out 25 · `Opus 4.8 Prompt caching Read $0.50 / MTok Write $6.25 / MTok Input $5 / MTok Output $25 / MTok` · [source](https://claude.com/pricing)

### claude-opus-5

- [x] `0a0bb4d1` **co-design-bench** (unversioned, criteria_pass_rate) · claude-opus-5 · low · claude-code: 66.1 · new system · maintainer · 2026-10-19 · [source](https://codesignbench.github.io/)
- not tracked: claude-opus-5 api per_mtok_in 5 · `Opus 5 Prompt caching Read $0.50 / MTok Write $6.25 / MTok Input $5 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5 api per_mtok_out 25 · `Opus 5 Prompt caching Read $0.50 / MTok Write $6.25 / MTok Input $5 / MTok Output $25 / MTok` · [source](https://claude.com/pricing)

### claude-opus-5-5

- not tracked: claude-opus-5-5 api per_mtok_in 4 · `Opus 5.5 Daily driver for agentic coding and enterprise work Prompt caching Read $0.20 / MTok Write $5 / MTok Input $4 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5-5 api per_mtok_out 20 · `Input $4 / MTok Output $20 / MTok` · [source](https://claude.com/pricing)

### claude-sonnet-4-6

- not tracked: claude-sonnet-4-6 api per_mtok_in 3 · `Claude Sonnet 4.6 $3 / MTok $15 / MTok` · [source](https://platform.claude.com/docs/en/about-claude/pricing)
- not tracked: claude-sonnet-4-6 api per_mtok_out 15 · `Claude Sonnet 4.6 $3 / MTok $15 / MTok` · [source](https://platform.claude.com/docs/en/about-claude/pricing)

### claude-sonnet-5

- not tracked: claude-sonnet-5 api per_mtok_in 2 · `Sonnet 5 Prompt caching Read $0.20 / MTok Write $2.50 / MTok Input $2 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-sonnet-5 api per_mtok_out 10 · `Sonnet 5 Prompt caching Read $0.20 / MTok Write $2.50 / MTok Input $2 / MTok Output $10 / MTok` · [source](https://claude.com/pricing)

### claude-sonnet-5-5

- not tracked: claude-sonnet-5-5 api per_mtok_in 2 · `Sonnet 5.5 High-performance model for coding and agents Prompt caching Read $0.10 / MTok Write $2.50 / MTok Input $2 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-sonnet-5-5 api per_mtok_out 10 · `Sonnet 5.5 High-performance model for coding and agents Prompt caching Read $0.10 / MTok Write $2.50 / MTok Input $2 / MTok Output $10 / MTok` · [source](https://claude.com/pricing)

### glm-5

- not tracked: glm-5 api (US East (N. Virginia), US East (Ohio) and US West (Oregon)) per_mtok_in 1 · `GLM 5 $ 1.00 $ 3.20` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: glm-5 api (US East (N. Virginia), US East (Ohio) and US West (Oregon)) per_mtok_out 3.2 · `GLM 5 $ 1.00 $ 3.20` · [source](https://aws.amazon.com/bedrock/pricing/)

### glm-5-2

- [x] `91eb083a` **co-design-bench** (unversioned, criteria_pass_rate) · glm-5-2 · low · claude-code: 56.7 · new system · maintainer · 2026-10-19 · [source](https://codesignbench.github.io/)

### glm-5-3

- not tracked: glm-5-3 api (Global CRIS) per_mtok_in 1.68 · `Global CRIS $ 1.68 $ 5.28 $ 0.312 $ 2.10` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: glm-5-3 api (Global CRIS) per_mtok_out 5.28 · `Global CRIS $ 1.68 $ 5.28 $ 0.312 $ 2.10` · [source](https://aws.amazon.com/bedrock/pricing/)

### glm-5-3-flash

- [x] `1adc63c4` **co-design-bench** (unversioned, criteria_pass_rate) · glm-5-3-flash · low · claude-code: 57.3 · new system · maintainer · 2026-10-19 · [source](https://codesignbench.github.io/)

### gpt-5-6-sol

- [x] `b6617f37` **co-design-bench** (unversioned, criteria_pass_rate) · gpt-5-6-sol · low · claude-code: 61.1 · new system · maintainer · 2026-10-19 · [source](https://codesignbench.github.io/)

### gpt-6-astra

- [x] `69f6f0b1` **co-design-bench** (unversioned, criteria_pass_rate) · gpt-6-astra · low · claude-code: 69.9 · new system · maintainer · 2026-10-19 · [source](https://codesignbench.github.io/)

### grok-4-6

- [x] `ff179e2f` **co-design-bench** (unversioned, criteria_pass_rate) · grok-4-6 · low · claude-code: 51.1 · new system · maintainer · 2026-10-19 · [source](https://codesignbench.github.io/)

### kimi-k2-5

- not tracked: kimi-k2-5 api (US East (N. Virginia), US East (Ohio) and US West (Oregon)) per_mtok_in 0.6 · `Kimi K2.5 $ 0.60 $ 3.00` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: kimi-k2-5 api (US East (N. Virginia), US East (Ohio) and US West (Oregon)) per_mtok_out 3 · `Kimi K2.5 $ 0.60 $ 3.00` · [source](https://aws.amazon.com/bedrock/pricing/)

### kimi-k3

- [x] `982f8e04` **co-design-bench** (unversioned, criteria_pass_rate) · kimi-k3 · low · claude-code: 62.9 · new system · maintainer · 2026-10-19 · [source](https://codesignbench.github.io/)

### qwen3-8-27b

- [x] `b1fe06e2` **co-design-bench** (unversioned, criteria_pass_rate) · qwen3-8-27b · low · claude-code: 64.4 · new system · **self-reported** · 2026-10-19 · [source](https://codesignbench.github.io/)

### qwen3-8-max-0902

- [x] `2b4cc798` **co-design-bench** (unversioned, criteria_pass_rate) · qwen3-8-max-0902 · low · claude-code: 65.3 · new system · **self-reported** · 2026-10-19 · [source](https://codesignbench.github.io/)

## Benchmarks

- **co-design-bench**: first 10 results (listed above)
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

219 names held in `unresolved.yaml` (293 rows); the top 20:

- model 'Undisclosed' · swe-bench-leaderboards · 24 rows
- model 'DeepSeek-V4-Flash' · cybergym · 11 rows
- scaffold 'mini-swe-agent-v0' · swe-bench-leaderboards · 6 rows
- multi-model 'claude-3-5-sonnet-20241022 + gpt-4o-2024-08-06' · swe-bench-leaderboards · 4 rows
- model 'gpt-5 (low verbosity/effort)' · mle-bench · 4 rows
- model 'undisclosed' · mle-bench · 4 rows
- multi-model 'o3 + GPT-4.1' · mle-bench · 4 rows
- model 'DeepSeek-V4.1-Flash' · cybergym · 4 rows
- model 'Qwen 2.5' · swe-bench-leaderboards · 3 rows
- model 'DeepSeek-V4-Pro' · cybergym · 3 rows
- multi-model 'claude-3-5-sonnet-20241022 + claude-3.5-sonnet-20241022' · swe-bench-leaderboards · 2 rows
- multi-model 'claude-sonnet-4.5 + gpt-5' · swe-bench-leaderboards · 2 rows
- scaffold 'EntroPO + R2E' · swe-bench-leaderboards · 2 rows
- scaffold 'Skywork-SWE-32B' · swe-bench-leaderboards · 2 rows
- scaffold 'Undisclosed' · swe-bench-leaderboards · 2 rows
- scaffold 'nFactorial' · swe-bench-leaderboards · 2 rows
- model 'Gemini 3' · google-gemini-3-launch · 2 rows
- model 'DeepSeek-V4-Pro Preview' · cybergym · 2 rows
- multi-model 'GPT-5.4 + Claude Opus 4.6 + Claude Sonnet 4.6' · cybergym · 2 rows
- scaffold 'JiuXuan (九玄)' · cybergym · 2 rows

## Unchanged

- anthropic-opus-4-5-system-card: 14 rows already in data
- commit0-leaderboard: 2 rows already in data
- cybergym: 30 rows already in data
- cybergym-e2e: 5 rows already in data
- epoch-ai: 22 rows already in data
- fea-bench-leaderboard: 25 rows already in data
- mle-bench: 100 rows already in data
- openai-gpt-6-2-launch: 1 rows already in data
- swe-bench-leaderboards: 56 rows already in data
- terminal-bench: 53 rows already in data
