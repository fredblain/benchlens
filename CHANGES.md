# Changes proposed on 2026-12-09

Tick lines to accept (`[x]`), mark `[-]` to reject for good, leave or delete the rest; then run `landscape accept`. Lines without a checkbox are information only. Nothing in `data/` has changed yet.

Sources: anthropic-opus-4-5-system-card (2026-11-25), anthropic-pricing (2026-11-25), bedrock-pricing (2026-11-25), claude-plans (2026-11-25), codesign-bench (2026-12-08), commit0-leaderboard (2026-11-27), cybergym (2026-11-27), cybergym-e2e (2026-11-27), epoch-ai (2026-11-27), fea-bench-leaderboard (2026-11-27), google-gemini-3-launch (2026-11-25), hf-beam-1-0 (2026-11-27), hf-deepseek-r1 (2026-11-26), hf-deepseek-v3-2-speciale (2026-11-26), hf-deepseek-v4-1-flash-1017 (2026-11-27), hf-deepseek-v4-pro-0813 (2026-11-27), hf-deepswe-preview (2026-11-26), hf-glm-4-5 (2026-11-26), hf-glm-4-6 (2026-11-26), hf-glm-5-3 (2026-11-27), hf-glm-5-3-flash (2026-11-27), hf-hy4 (2026-11-27), hf-hy4-flash (2026-11-27), hf-hy4-preview (2026-11-27), hf-inkling (2026-11-27), hf-inkling-small (2026-11-27), hf-inkling-small-2 (2026-11-27), hf-kimi-k2-instruct (2026-11-26), hf-kimi-k3 (2026-11-27), hf-kimi-k3-1-pro (2026-11-27), hf-llama-3-1-405b-instruct (2026-11-26), hf-mimo-v2-6-flash (2026-11-27), hf-mimo-v2-6-pro (2026-11-27), hf-minimax-m2-5 (2026-11-26), hf-minimax-m3 (2026-11-27), hf-mistral-large-4 (2026-11-27), hf-nemotron-3-5-super-vl (2026-11-27), hf-qwen2-5-coder-32b-instruct (2026-11-26), hf-qwen3-8-27b (2026-12-08), hf-qwen3-coder-30b-a3b-instruct (2026-11-26), hf-qwen3-coder-480b-a35b-instruct (2026-11-26), livebench (2026-12-09), mle-bench (2026-11-25), ollama-deepseek-r1 (2026-11-26), openai-gpt-6-2-launch (2026-11-25), openai-pricing (2026-11-25), swe-bench-leaderboards (2026-11-25), terminal-bench (2026-11-26)

13 rejected ids hidden (`review/rejected.txt`).

| | Watched | Others |
| --- | --- | --- |
| new result | 0 | 27 |
| new access | 0 | 26 |

## Watched systems

Nothing new for watched systems.

## Other systems: accept in bulk

- [ ] `all-others` accept every line in this section

### claude-fable-5

- not tracked: claude-fable-5 api per_mtok_in 10 · `Fable 5 Prompt caching Read $1 / MTok Write $12.50 / MTok Input $10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5 api per_mtok_out 50 · `Fable 5 Prompt caching Read $1 / MTok Write $12.50 / MTok Input $10 / MTok Output $50 / MTok` · [source](https://claude.com/pricing)

### claude-fable-5-1

- [x] `8cd79fe4` **livebench-coding** (2.0, mean_task_score) · claude-fable-5-1 · highest supported · livebench-harness: 89.7 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)
- not tracked: claude-fable-5-1 api per_mtok_in 10 · `Fable 5.1 Prompt caching Read $0.25 / MTok Write $12.50 / MTok Input $10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5-1 api per_mtok_out 50 · `Fable 5.1 Prompt caching Read $0.25 / MTok Write $12.50 / MTok Input $10 / MTok Output $50 / MTok` · [source](https://claude.com/pricing)

### claude-fable-5-2

- [x] `8cabbea7` **livebench-coding** (2.0, mean_task_score) · claude-fable-5-2 · xhigh · livebench-harness: 79.2 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)
- not tracked: claude-fable-5-2 api per_mtok_in 8 · `Fable 5.2 Next generation intelligence for long-running agents Prompt caching Read $0.20 / MTok Write $10 / MTok Input $8 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-fable-5-2 api per_mtok_out 40 · `Input $8 / MTok Output $40 / MTok` · [source](https://claude.com/pricing)

### claude-haiku-5-5

- [x] `f3d632ad` **livebench-coding** (2.0, mean_task_score) · claude-haiku-5-5 · highest supported · livebench-harness: 77.6 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)
- not tracked: claude-haiku-5-5 api per_mtok_in 0.1 · `Input Prompts ≤ 100K tokens $0.10 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-haiku-5-5 api per_mtok_out 0.5 · `Output Prompts ≤ 100K tokens $0.50 / MTok` · [source](https://claude.com/pricing)

### claude-opus-4-8

- not tracked: claude-opus-4-8 api per_mtok_in 5 · `Opus 4.8 Prompt caching Read $0.50 / MTok Write $6.25 / MTok Input $5 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-4-8 api per_mtok_out 25 · `Opus 4.8 Prompt caching Read $0.50 / MTok Write $6.25 / MTok Input $5 / MTok Output $25 / MTok` · [source](https://claude.com/pricing)

### claude-opus-5

- not tracked: claude-opus-5 api per_mtok_in 5 · `Opus 5 Prompt caching Read $0.50 / MTok Write $6.25 / MTok Input $5 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5 api per_mtok_out 25 · `Opus 5 Prompt caching Read $0.50 / MTok Write $6.25 / MTok Input $5 / MTok Output $25 / MTok` · [source](https://claude.com/pricing)

### claude-opus-5-5

- [x] `f9524999` **livebench-coding** (2.0, mean_task_score) · claude-opus-5-5 · highest supported · livebench-harness: 87.1 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)
- not tracked: claude-opus-5-5 api per_mtok_in 4 · `Opus 5.5 Daily driver for agentic coding and enterprise work Prompt caching Read $0.20 / MTok Write $5 / MTok Input $4 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5-5 api per_mtok_out 20 · `Input $4 / MTok Output $20 / MTok` · [source](https://claude.com/pricing)

### claude-sonnet-4-6

- not tracked: claude-sonnet-4-6 api per_mtok_in 3 · `Claude Sonnet 4.6 $3 / MTok $15 / MTok` · [source](https://platform.claude.com/docs/en/about-claude/pricing)
- not tracked: claude-sonnet-4-6 api per_mtok_out 15 · `Claude Sonnet 4.6 $3 / MTok $15 / MTok` · [source](https://platform.claude.com/docs/en/about-claude/pricing)

### claude-sonnet-5

- not tracked: claude-sonnet-5 api per_mtok_in 2 · `Sonnet 5 Prompt caching Read $0.20 / MTok Write $2.50 / MTok Input $2 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-sonnet-5 api per_mtok_out 10 · `Sonnet 5 Prompt caching Read $0.20 / MTok Write $2.50 / MTok Input $2 / MTok Output $10 / MTok` · [source](https://claude.com/pricing)

### claude-sonnet-5-5

- [x] `5e7de97f` **livebench-coding** (2.0, mean_task_score) · claude-sonnet-5-5 · highest supported · livebench-harness: 77.2 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)
- not tracked: claude-sonnet-5-5 api per_mtok_in 2 · `Sonnet 5.5 High-performance model for coding and agents Prompt caching Read $0.10 / MTok Write $2.50 / MTok Input $2 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-sonnet-5-5 api per_mtok_out 10 · `Sonnet 5.5 High-performance model for coding and agents Prompt caching Read $0.10 / MTok Write $2.50 / MTok Input $2 / MTok Output $10 / MTok` · [source](https://claude.com/pricing)

### deepseek-v4-1-flash-1017

- [x] `196c52ae` **livebench-coding** (2.0, mean_task_score) · deepseek-v4-1-flash-1017 · highest supported · livebench-harness: 80.4 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gemini-3-8-flash

- [x] `1e72be12` **livebench-coding** (2.0, mean_task_score) · gemini-3-8-flash · highest supported · livebench-harness: 73.3 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gemini-4-argon

- [x] `1c96eea3` **livebench-coding** (2.0, mean_task_score) · gemini-4-argon · highest supported · livebench-harness: 85.7 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gemini-4-carbon

- [x] `e1e6d3b3` **livebench-coding** (2.0, mean_task_score) · gemini-4-carbon · highest supported · livebench-harness: 91 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gemini-4-hydrogen

- [x] `600559cf` **livebench-coding** (2.0, mean_task_score) · gemini-4-hydrogen · highest supported · livebench-harness: 78.5 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gemini-4-neon

- [x] `72489648` **livebench-coding** (2.0, mean_task_score) · gemini-4-neon · highest supported · livebench-harness: 89.7 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### glm-5

- not tracked: glm-5 api (US East (N. Virginia), US East (Ohio) and US West (Oregon)) per_mtok_in 1 · `GLM 5 $ 1.00 $ 3.20` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: glm-5 api (US East (N. Virginia), US East (Ohio) and US West (Oregon)) per_mtok_out 3.2 · `GLM 5 $ 1.00 $ 3.20` · [source](https://aws.amazon.com/bedrock/pricing/)

### glm-5-3

- not tracked: glm-5-3 api (Global CRIS) per_mtok_in 1.68 · `Global CRIS $ 1.68 $ 5.28 $ 0.312 $ 2.10` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: glm-5-3 api (Global CRIS) per_mtok_out 5.28 · `Global CRIS $ 1.68 $ 5.28 $ 0.312 $ 2.10` · [source](https://aws.amazon.com/bedrock/pricing/)

### glm-5-3-flash

- [x] `29ad5fd2` **livebench-coding** (2.0, mean_task_score) · glm-5-3-flash · highest supported · livebench-harness: 70.9 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gpt-5-6-terra

- [x] `78b68606` **livebench-coding** (2.0, mean_task_score) · gpt-5-6-terra · highest supported · livebench-harness: 84.2 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gpt-6-1-sol

- [x] `b9328deb` **livebench-coding** (2.0, mean_task_score) · gpt-6-1-sol · highest supported · livebench-harness: 82.1 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gpt-6-1-terra

- [x] `f4cfef69` **livebench-coding** (2.0, mean_task_score) · gpt-6-1-terra · highest supported · livebench-harness: 89.2 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gpt-6-2-astra

- [x] `62f4cd9e` **livebench-coding** (2.0, mean_task_score) · gpt-6-2-astra · highest supported · livebench-harness: 91.9 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gpt-6-2-sol

- [x] `abaf7b83` **livebench-coding** (2.0, mean_task_score) · gpt-6-2-sol · highest supported · livebench-harness: 83.7 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gpt-6-astra

- [x] `e6744939` **livebench-coding** (2.0, mean_task_score) · gpt-6-astra · highest supported · livebench-harness: 87.5 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### gpt-6-luna

- [x] `1d7cbcdb` **livebench-coding** (2.0, mean_task_score) · gpt-6-luna · highest supported · livebench-harness: 70.8 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### grok-4-6

- [x] `58ddef0d` **livebench-coding** (2.0, mean_task_score) · grok-4-6 · highest supported · livebench-harness: 76.7 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### grok-4-7

- [x] `c6058049` **livebench-coding** (2.0, mean_task_score) · grok-4-7 · highest supported · livebench-harness: 73.1 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### inkling

- [x] `2f036a28` **livebench-coding** (2.0, mean_task_score) · inkling · highest supported · livebench-harness: 48.7 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### kimi-k2-5

- not tracked: kimi-k2-5 api (US East (N. Virginia), US East (Ohio) and US West (Oregon)) per_mtok_in 0.6 · `Kimi K2.5 $ 0.60 $ 3.00` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: kimi-k2-5 api (US East (N. Virginia), US East (Ohio) and US West (Oregon)) per_mtok_out 3 · `Kimi K2.5 $ 0.60 $ 3.00` · [source](https://aws.amazon.com/bedrock/pricing/)

### kimi-k3

- [x] `3b09c71e` **livebench-coding** (2.0, mean_task_score) · kimi-k3 · highest supported · livebench-harness: 53.1 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### kimi-k3-1-pro

- [x] `f152bef7` **livebench-coding** (2.0, mean_task_score) · kimi-k3-1-pro · highest supported · livebench-harness: 67.8 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### mimo-v2-6-pro

- [x] `75330279` **livebench-coding** (2.0, mean_task_score) · mimo-v2-6-pro · highest supported · livebench-harness: 64.5 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### mistral-large-4

- [x] `06bcbdc7` **livebench-coding** (2.0, mean_task_score) · mistral-large-4 · highest supported · livebench-harness: 44.4 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

### qwen3-8-27b

- [x] `8829a4e8` **livebench-coding** (2.0, mean_task_score) · qwen3-8-27b · highest supported · livebench-harness: 69.3 · new system · maintainer · 2026-11-06 · [source](https://livebench.ai/)

## Benchmarks

- **livebench-coding**: first 27 results (listed above)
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

238 names held in `unresolved.yaml` (312 rows); the top 20:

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
- codesign-bench: 10 rows already in data
- commit0-leaderboard: 2 rows already in data
- cybergym: 30 rows already in data
- cybergym-e2e: 5 rows already in data
- epoch-ai: 22 rows already in data
- fea-bench-leaderboard: 25 rows already in data
- mle-bench: 100 rows already in data
- openai-gpt-6-2-launch: 1 rows already in data
- swe-bench-leaderboards: 56 rows already in data
- terminal-bench: 53 rows already in data
