# Changes proposed on 2026-11-26

Tick lines to accept (`[x]`), mark `[-]` to reject for good, leave or delete the rest; then run `landscape accept`. Lines without a checkbox are information only. Nothing in `data/` has changed yet.

Sources: anthropic-opus-4-5-system-card (2026-11-25), anthropic-pricing (2026-11-25), bedrock-pricing (2026-11-25), claude-plans (2026-11-25), google-gemini-3-launch (2026-11-25), hf-deepseek-r1 (2026-11-26), hf-deepseek-v3-2-speciale (2026-11-26), hf-deepswe-preview (2026-11-26), hf-glm-4-5 (2026-11-26), hf-glm-4-6 (2026-11-26), hf-kimi-k2-instruct (2026-11-26), hf-llama-3-1-405b-instruct (2026-11-26), hf-minimax-m2-5 (2026-11-26), hf-qwen2-5-coder-32b-instruct (2026-11-26), hf-qwen3-coder-30b-a3b-instruct (2026-11-26), hf-qwen3-coder-480b-a35b-instruct (2026-11-26), mle-bench (2026-11-25), ollama-deepseek-r1 (2026-11-26), openai-gpt-6-2-launch (2026-11-25), openai-pricing (2026-11-25), swe-bench-leaderboards (2026-11-25), terminal-bench (2026-11-26)

11 rejected ids hidden (`review/rejected.txt`).

| | Watched | Others |
| --- | --- | --- |
| new result | 23 | 0 |
| changed score | 0 | 3 |
| metadata change | 1 | 28 |
| new access | 2 | 2 |

## Watched systems

### claude-opus-4-5

- [ ] `51d8781c` **swe-bench-verified** (unversioned, resolve_rate) · claude-opus-4-5 · sonar-foundation-agent: 79.2 · new system · **self-reported** · 2025-12-05 · [source](https://www.swebench.com/)
- [ ] `9ea55fcb` **swe-bench-verified** (unversioned, resolve_rate) · claude-opus-4-5 · medium · live-swe-agent: 79.2 · new system · **self-reported** · 2025-12-15 · [source](https://www.swebench.com/)

### deepseek-r1

- [ ] `7d5fbb1c` **mle-bench** (v1, low, medal_rate) · deepseek-r1 · 12h · ml-master: 48.48 · new system · **self-reported** · 2025-06-17 · [source](https://github.com/openai/mle-bench)
- [ ] `6f298c6a` **mle-bench** (v1, medium, medal_rate) · deepseek-r1 · 12h · ml-master: 20.18 · new system · **self-reported** · 2025-06-17 · [source](https://github.com/openai/mle-bench)
- [ ] `b0f14196` **mle-bench** (v1, high, medal_rate) · deepseek-r1 · 12h · ml-master: 24.44 · new system · **self-reported** · 2025-06-17 · [source](https://github.com/openai/mle-bench)
- [ ] `19697986` **mle-bench** (v1, all, medal_rate) · deepseek-r1 · 12h · ml-master: 29.33 · new system · **self-reported** · 2025-06-17 · [source](https://github.com/openai/mle-bench)
- [ ] `498676c7` deepseek-r1 context_length 128000 → 160000 · `deepseek-r1:671b 404GB · 160K context window` · [source](https://ollama.com/library/deepseek-r1)
- not tracked: deepseek-r1 api per_mtok_in 1.35 · `Total hourly cost incurred = 2K tokens/1000 * $0.00135 + 1K tokens/1000 * $0.0054 = $0.0081` · [source](https://aws.amazon.com/bedrock/pricing/)
- not tracked: deepseek-r1 api per_mtok_out 5.4 · `Total hourly cost incurred = 2K tokens/1000 * $0.00135 + 1K tokens/1000 * $0.0054 = $0.0081` · [source](https://aws.amazon.com/bedrock/pricing/)

### gemini-3-pro-preview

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

- [ ] `all-others` accept every line in this section

### claude-3-5-sonnet-20241022

- [ ] `9bab2b10` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-5-sonnet-20241022 · epam-ai-run-developer-agent: 62.8 → 55.4 · **self-reported** · 2024-12-12 · [source](https://www.swebench.com/)
- [ ] `2c3406bb` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-5-sonnet-20241022 · epam-ai-run-developer-agent: 62.8 → 39.6 · **self-reported** · 2024-10-29 · [source](https://www.swebench.com/)

### claude-opus-5-5

- not tracked: claude-opus-5-5 api per_mtok_in 4 · `Opus 5.5 Daily driver for agentic coding and enterprise work Prompt caching Read $0.20 / MTok Write $5 / MTok Input $4 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5-5 api per_mtok_out 20 · `Input $4 / MTok Output $20 / MTok` · [source](https://claude.com/pricing)

### deepseek-v3-2-speciale

- [ ] `18215186` deepseek-v3-2-speciale params_total — → 685.4 · `"total":685396921376` · [source](https://huggingface.co/api/models/deepseek-ai/DeepSeek-V3.2-Speciale)
- [ ] `4e86cb09` deepseek-v3-2-speciale licence — → mit · `"license":"mit"` · [source](https://huggingface.co/api/models/deepseek-ai/DeepSeek-V3.2-Speciale)
- [ ] `b2dfd095` deepseek-v3-2-speciale licence_type — → permissive · `"license":"mit"` · [source](https://huggingface.co/api/models/deepseek-ai/DeepSeek-V3.2-Speciale)

### deepswe-preview

- [ ] `e8f9eedd` deepswe-preview params_total — → 32.76 · `"total":32762123264` · [source](https://huggingface.co/api/models/agentica-org/DeepSWE-Preview)
- [ ] `7b13d924` deepswe-preview licence — → mit · `"license":"mit"` · [source](https://huggingface.co/api/models/agentica-org/DeepSWE-Preview)
- [ ] `d4c28b8c` deepswe-preview licence_type — → permissive · `"license":"mit"` · [source](https://huggingface.co/api/models/agentica-org/DeepSWE-Preview)

### glm-4-5

- [ ] `f85c62a3` glm-4-5 params_total — → 358.34 · `"total":358337791296` · [source](https://huggingface.co/api/models/zai-org/GLM-4.5)
- [ ] `de594084` glm-4-5 licence — → mit · `"license":"mit"` · [source](https://huggingface.co/api/models/zai-org/GLM-4.5)
- [ ] `b3b04152` glm-4-5 licence_type — → permissive · `"license":"mit"` · [source](https://huggingface.co/api/models/zai-org/GLM-4.5)

### glm-4-6

- [ ] `c4685112` glm-4-6 params_total — → 356.79 · `"total":356785898816` · [source](https://huggingface.co/api/models/zai-org/GLM-4.6)
- [ ] `3a24da4b` glm-4-6 licence — → mit · `"license":"mit"` · [source](https://huggingface.co/api/models/zai-org/GLM-4.6)
- [ ] `b0024726` glm-4-6 licence_type — → permissive · `"license":"mit"` · [source](https://huggingface.co/api/models/zai-org/GLM-4.6)

### gpt-4o-2024-08-06

- [ ] `33a5f263` **swe-bench-verified** (unversioned, resolve_rate) · gpt-4o-2024-08-06 · epam-ai-run-developer-agent: 27 → 24 · **self-reported** · 2024-08-20 · [source](https://www.swebench.com/)

### kimi-k2-instruct

- [ ] `b76a0c41` kimi-k2-instruct params_total — → 1026.41 · `"total":1026408235864` · [source](https://huggingface.co/api/models/moonshotai/Kimi-K2-Instruct)
- [ ] `aa40354c` kimi-k2-instruct licence — → modified-mit · `"license_name":"modified-mit"` · [source](https://huggingface.co/api/models/moonshotai/Kimi-K2-Instruct)

### llama-3-1-405b-instruct

- [ ] `22128086` llama-3-1-405b-instruct params_total — → 405.85 · `"total":405853388800` · [source](https://huggingface.co/api/models/meta-llama/Llama-3.1-405B-Instruct)
- [ ] `cbceeaeb` llama-3-1-405b-instruct licence — → llama3.1 · `"license":"llama3.1"` · [source](https://huggingface.co/api/models/meta-llama/Llama-3.1-405B-Instruct)
- [ ] `a77e2d48` llama-3-1-405b-instruct licence_type — → restricted · `"license":"llama3.1"` · [source](https://huggingface.co/api/models/meta-llama/Llama-3.1-405B-Instruct)

### qwen2-5-coder-32b-instruct

- [ ] `15bb88a5` qwen2-5-coder-32b-instruct params_total — → 32.76 · `"total":32763876352` · [source](https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-32B-Instruct)
- [ ] `173b5f21` qwen2-5-coder-32b-instruct licence — → apache-2.0 · `"license":"apache-2.0"` · [source](https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-32B-Instruct)
- [ ] `0d1698a4` qwen2-5-coder-32b-instruct licence_type — → permissive · `"license":"apache-2.0"` · [source](https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-32B-Instruct)

### qwen3-coder-30b-a3b-instruct

- [ ] `57e7d455` qwen3-coder-30b-a3b-instruct params_total — → 30.53 · `"total":30532122624` · [source](https://huggingface.co/api/models/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- [ ] `c8420b2b` qwen3-coder-30b-a3b-instruct params_active — → 3 · `"id":"Qwen/Qwen3-Coder-30B-A3B-Instruct"` · [source](https://huggingface.co/api/models/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- [ ] `58c32607` qwen3-coder-30b-a3b-instruct licence — → apache-2.0 · `"license":"apache-2.0"` · [source](https://huggingface.co/api/models/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- [ ] `a47baef4` qwen3-coder-30b-a3b-instruct licence_type — → permissive · `"license":"apache-2.0"` · [source](https://huggingface.co/api/models/Qwen/Qwen3-Coder-30B-A3B-Instruct)

### qwen3-coder-480b-a35b-instruct

- [ ] `81fcb7d3` qwen3-coder-480b-a35b-instruct params_total — → 480.15 · `"total":480154875392` · [source](https://huggingface.co/api/models/Qwen/Qwen3-Coder-480B-A35B-Instruct)
- [ ] `4b861569` qwen3-coder-480b-a35b-instruct params_active — → 35 · `"id":"Qwen/Qwen3-Coder-480B-A35B-Instruct"` · [source](https://huggingface.co/api/models/Qwen/Qwen3-Coder-480B-A35B-Instruct)
- [ ] `b299012d` qwen3-coder-480b-a35b-instruct licence — → apache-2.0 · `"license":"apache-2.0"` · [source](https://huggingface.co/api/models/Qwen/Qwen3-Coder-480B-A35B-Instruct)
- [ ] `63dec310` qwen3-coder-480b-a35b-instruct licence_type — → permissive · `"license":"apache-2.0"` · [source](https://huggingface.co/api/models/Qwen/Qwen3-Coder-480B-A35B-Instruct)

## Benchmarks

- held benchmark 'AA‑AnalystAgent' from openai-gpt-6-2-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Terminal-Bench-Science 0.1' from openai-gpt-6-2-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'GPQA Diamond' from google-gemini-3-launch (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Humanity’s Last Exam' from google-gemini-3-launch (2 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'ARC-AGI-2' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MMMU-Pro' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'MathArena Apex' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'SimpleQA Verified' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Terminal-Bench 2.0 2.0' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
- held benchmark 'Video-MMMU' from google-gemini-3-launch (1 rows): add it (family D3a, properties D3e) or leave it out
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

## Unresolved names

177 names held in `unresolved.yaml` (225 rows); the top 20:

- model 'Undisclosed' · swe-bench-leaderboards · 24 rows
- scaffold 'mini-swe-agent-v0' · swe-bench-leaderboards · 6 rows
- multi-model 'claude-3-5-sonnet-20241022 + gpt-4o-2024-08-06' · swe-bench-leaderboards · 4 rows
- model 'gpt-5 (low verbosity/effort)' · mle-bench · 4 rows
- model 'undisclosed' · mle-bench · 4 rows
- multi-model 'o3 + GPT-4.1' · mle-bench · 4 rows
- model 'Qwen 2.5' · swe-bench-leaderboards · 3 rows
- multi-model 'claude-3-5-sonnet-20241022 + claude-3.5-sonnet-20241022' · swe-bench-leaderboards · 2 rows
- multi-model 'claude-sonnet-4.5 + gpt-5' · swe-bench-leaderboards · 2 rows
- scaffold 'EntroPO + R2E' · swe-bench-leaderboards · 2 rows
- scaffold 'Skywork-SWE-32B' · swe-bench-leaderboards · 2 rows
- scaffold 'Undisclosed' · swe-bench-leaderboards · 2 rows
- scaffold 'nFactorial' · swe-bench-leaderboards · 2 rows
- model '4x Scaled' · swe-bench-leaderboards · 1 rows
- model 'Co-PatcheR' · swe-bench-leaderboards · 1 rows
- model 'CodeAct v2.1 (claude-3-5-sonnet-20241022)' · swe-bench-leaderboards · 1 rows
- model 'DeepSeek-V3-0324' · swe-bench-leaderboards · 1 rows
- model 'FrogBoss-32B-2510' · swe-bench-leaderboards · 1 rows
- model 'FrogMini-14B-2510' · swe-bench-leaderboards · 1 rows
- model 'GPT-3.5' · swe-bench-leaderboards · 1 rows

## Unchanged

- anthropic-opus-4-5-system-card: 3 rows already in data
- mle-bench: 80 rows already in data
- swe-bench-leaderboards: 46 rows already in data
- terminal-bench: 3 rows already in data
