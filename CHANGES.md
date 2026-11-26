# Changes proposed on 2026-11-26

Tick lines to accept (`[x]`), mark `[-]` to reject for good, leave or delete the rest; then run `landscape accept`. Lines without a checkbox are information only. Nothing in `data/` has changed yet.

Sources: anthropic-opus-4-5-system-card (2026-11-25), anthropic-pricing (2026-11-25), bedrock-pricing (2026-11-25), claude-plans (2026-11-25), google-gemini-3-launch (2026-11-25), hf-deepseek-r1 (2026-11-26), hf-minimax-m2-5 (2026-11-26), mle-bench (2026-11-25), ollama-deepseek-r1 (2026-11-26), openai-gpt-6-2-launch (2026-11-25), openai-pricing (2026-11-25), swe-bench-leaderboards (2026-11-25), terminal-bench (2026-11-26)

11 rejected ids hidden (`review/rejected.txt`).

| | Watched | Others |
| --- | --- | --- |
| new result | 23 | 100 |
| metadata change | 1 | 0 |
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

### claude-3-5-sonnet-20240620

- [ ] `4861e509` **mle-bench** (v1, low, medal_rate) · claude-3-5-sonnet-20240620 · aide: 19.7 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `cddf3900` **mle-bench** (v1, medium, medal_rate) · claude-3-5-sonnet-20240620 · aide: 2.63 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `f407187c` **mle-bench** (v1, high, medal_rate) · claude-3-5-sonnet-20240620 · aide: 2.22 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `05fbadeb` **mle-bench** (v1, all, medal_rate) · claude-3-5-sonnet-20240620 · aide: 7.56 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)

### claude-3-5-sonnet-20241022

- [ ] `2362786d` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-5-sonnet-20241022 · epam-ai-run-developer-agent: 62.8 · new system · **self-reported** · 2025-02-28 · [source](https://www.swebench.com/)
- [ ] `9bab2b10` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-5-sonnet-20241022 · epam-ai-run-developer-agent: 55.4 · new system · **self-reported** · 2024-12-12 · [source](https://www.swebench.com/)
- [ ] `a1b955e0` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-5-sonnet-20241022 · devlo: 54.2 · new system · **self-reported** · 2024-11-08 · [source](https://www.swebench.com/)
- [ ] `99ecf3d2` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-5-sonnet-20241022 · agentless-1-5: 50.8 · new system · **self-reported** · 2024-12-02 · [source](https://www.swebench.com/)
- [ ] `2c3406bb` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-5-sonnet-20241022 · epam-ai-run-developer-agent: 39.6 · new system · **self-reported** · 2024-10-29 · [source](https://www.swebench.com/)
- [ ] `5d341742` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-5-sonnet-20241022 · swe-agent: 33.6 · new system · **self-reported** · 2024-06-20 · [source](https://www.swebench.com/)

### claude-3-7-sonnet-20250219

- [ ] `063c9b42` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-7-sonnet-20250219 · anthropic-two-tools: 63.2 · new system · **self-reported** · 2025-02-24 · [source](https://www.swebench.com/)
- [ ] `e0009382` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-7-sonnet-20250219 · swe-agent: 62.4 · new system · **self-reported** · 2025-02-25 · [source](https://www.swebench.com/)
- [ ] `4b86a1db` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-7-sonnet-20250219 · mini-swe-agent-v0: 52.8 · new system · maintainer · 2025-07-20 · [source](https://www.swebench.com/)

### claude-3-opus-20240229

- [ ] `a06d149c` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-opus-20240229 · swe-agent: 15.8 · new system · **self-reported** · 2024-04-02 · [source](https://www.swebench.com/)
- [ ] `b3da575f` **swe-bench-verified** (unversioned, resolve_rate) · claude-3-opus-20240229 · swe-bench-rag-baseline: 7 · new system · **self-reported** · 2024-04-02 · [source](https://www.swebench.com/)

### claude-opus-4

- [ ] `f784b917` **swe-bench-verified** (unversioned, resolve_rate) · claude-opus-4 · anthropic-two-tools: 73.2 · new system · **self-reported** · 2025-05-22 · [source](https://www.swebench.com/)
- [ ] `289e331b` **swe-bench-verified** (unversioned, resolve_rate) · claude-opus-4 · mini-swe-agent-v1: 67.6 · new system · maintainer · 2025-08-02 · [source](https://www.swebench.com/)

### claude-opus-5-5

- not tracked: claude-opus-5-5 api per_mtok_in 4 · `Opus 5.5 Daily driver for agentic coding and enterprise work Prompt caching Read $0.20 / MTok Write $5 / MTok Input $4 / MTok` · [source](https://claude.com/pricing)
- not tracked: claude-opus-5-5 api per_mtok_out 20 · `Input $4 / MTok Output $20 / MTok` · [source](https://claude.com/pricing)

### claude-sonnet-4

- [ ] `4110abff` **swe-bench-verified** (unversioned, resolve_rate) · claude-sonnet-4 · epam-ai-run-developer-agent: 76.8 · new system · **self-reported** · 2025-08-04 · [source](https://www.swebench.com/)
- [ ] `8acc68b5` **swe-bench-verified** (unversioned, resolve_rate) · claude-sonnet-4 · lingxi-v1-5: 74.6 · new system · **self-reported** · 2025-07-20 · [source](https://www.swebench.com/)
- [ ] `b7062132` **swe-bench-verified** (unversioned, resolve_rate) · claude-sonnet-4 · anthropic-two-tools: 72.4 · new system · **self-reported** · 2025-05-22 · [source](https://www.swebench.com/)
- [ ] `3b1da652` **swe-bench-verified** (unversioned, resolve_rate) · claude-sonnet-4 · openhands: 70.4 · new system · **self-reported** · 2025-05-24 · [source](https://www.swebench.com/)
- [ ] `b95df609` **swe-bench-verified** (unversioned, resolve_rate) · claude-sonnet-4 · swe-agent: 66.6 · new system · **self-reported** · 2025-05-22 · [source](https://www.swebench.com/)
- [ ] `b6953d20` **swe-bench-verified** (unversioned, resolve_rate) · claude-sonnet-4 · mini-swe-agent-v1: 64.93 · new system · maintainer · 2025-07-26 · [source](https://www.swebench.com/)

### claude-sonnet-4-5

- [ ] `c44eb875` **swe-bench-verified** (unversioned, resolve_rate) · claude-sonnet-4-5 · sonar-foundation-agent: 74.8 · new system · **self-reported** · 2025-11-03 · [source](https://www.swebench.com/)

### deepseek-v3-2-speciale

- [ ] `07a10dfc` **mle-bench** (v1, low, medal_rate) · deepseek-v3-2-speciale · ml-master-2-0: 75.76 · new system · **self-reported** · 2025-12-16 · [source](https://github.com/openai/mle-bench)
- [ ] `cf14e1db` **mle-bench** (v1, medium, medal_rate) · deepseek-v3-2-speciale · ml-master-2-0: 50.88 · new system · **self-reported** · 2025-12-16 · [source](https://github.com/openai/mle-bench)
- [ ] `8c5d1a97` **mle-bench** (v1, high, medal_rate) · deepseek-v3-2-speciale · ml-master-2-0: 42.22 · new system · **self-reported** · 2025-12-16 · [source](https://github.com/openai/mle-bench)
- [ ] `e923f58b` **mle-bench** (v1, all, medal_rate) · deepseek-v3-2-speciale · ml-master-2-0: 56.44 · new system · **self-reported** · 2025-12-16 · [source](https://github.com/openai/mle-bench)

### gemini-2-5-pro

- [ ] `e0af7cbb` **mle-bench** (v1, low, medal_rate) · gemini-2-5-pro · famou-agent-2: 75.76 · new system · **self-reported** · 2025-12-27 · [source](https://github.com/openai/mle-bench)
- [ ] `8c1e6e47` **mle-bench** (v1, medium, medal_rate) · gemini-2-5-pro · famou-agent-2: 57.89 · new system · **self-reported** · 2025-12-27 · [source](https://github.com/openai/mle-bench)
- [ ] `fa69c9f6` **mle-bench** (v1, high, medal_rate) · gemini-2-5-pro · famou-agent-2: 40 · new system · **self-reported** · 2025-12-27 · [source](https://github.com/openai/mle-bench)
- [ ] `f5700c01` **mle-bench** (v1, all, medal_rate) · gemini-2-5-pro · famou-agent-2: 59.56 · new system · **self-reported** · 2025-12-27 · [source](https://github.com/openai/mle-bench)
- [ ] `4e8a9946` **mle-bench** (v1, low, medal_rate) · gemini-2-5-pro · cair-mle-star-pro-1-5: 68.18 · new system · **self-reported** · 2025-11-25 · [source](https://github.com/openai/mle-bench)
- [ ] `7270aa2b` **mle-bench** (v1, medium, medal_rate) · gemini-2-5-pro · cair-mle-star-pro-1-5: 34.21 · new system · **self-reported** · 2025-11-25 · [source](https://github.com/openai/mle-bench)
- [ ] `5df5d527` **mle-bench** (v1, high, medal_rate) · gemini-2-5-pro · cair-mle-star-pro-1-5: 33.33 · new system · **self-reported** · 2025-11-25 · [source](https://github.com/openai/mle-bench)
- [ ] `72a1611c` **mle-bench** (v1, all, medal_rate) · gemini-2-5-pro · cair-mle-star-pro-1-5: 44 · new system · **self-reported** · 2025-11-25 · [source](https://github.com/openai/mle-bench)
- [ ] `9ae67254` **mle-bench** (v1, low, medal_rate) · gemini-2-5-pro · famou-agent: 62.12 · new system · **self-reported** · 2025-10-10 · [source](https://github.com/openai/mle-bench)
- [ ] `c85c2f84` **mle-bench** (v1, medium, medal_rate) · gemini-2-5-pro · famou-agent: 36.84 · new system · **self-reported** · 2025-10-10 · [source](https://github.com/openai/mle-bench)
- [ ] `a3316f92` **mle-bench** (v1, high, medal_rate) · gemini-2-5-pro · famou-agent: 33.33 · new system · **self-reported** · 2025-10-10 · [source](https://github.com/openai/mle-bench)
- [ ] `ba1e9f22` **mle-bench** (v1, all, medal_rate) · gemini-2-5-pro · famou-agent: 43.56 · new system · **self-reported** · 2025-10-10 · [source](https://github.com/openai/mle-bench)
- [ ] `96af2828` **mle-bench** (v1, low, medal_rate) · gemini-2-5-pro · 12h · cair-mle-star-pro-1-0: 66.67 · new system · **self-reported** · 2025-11-03 · [source](https://github.com/openai/mle-bench)
- [ ] `37ed9f4d` **mle-bench** (v1, medium, medal_rate) · gemini-2-5-pro · 12h · cair-mle-star-pro-1-0: 25.44 · new system · **self-reported** · 2025-11-03 · [source](https://github.com/openai/mle-bench)
- [ ] `1282df64` **mle-bench** (v1, high, medal_rate) · gemini-2-5-pro · 12h · cair-mle-star-pro-1-0: 31.11 · new system · **self-reported** · 2025-11-03 · [source](https://github.com/openai/mle-bench)
- [ ] `a8ae24eb` **mle-bench** (v1, all, medal_rate) · gemini-2-5-pro · 12h · cair-mle-star-pro-1-0: 38.67 · new system · **self-reported** · 2025-11-03 · [source](https://github.com/openai/mle-bench)
- [ ] `fbd03c20` **swe-bench-verified** (unversioned, resolve_rate) · gemini-2-5-pro · mini-swe-agent-v1: 53.6 · new system · maintainer · 2025-07-26 · [source](https://www.swebench.com/)

### glm-4-5

- [ ] `90724e5f` **swe-bench-verified** (unversioned, resolve_rate) · glm-4-5 · mini-swe-agent-v1: 54.2 · new system · maintainer · 2025-08-22 · [source](https://www.swebench.com/)

### glm-4-6

- [ ] `e5d9070b` **swe-bench-verified** (unversioned, resolve_rate) · glm-4-6 · mini-swe-agent-v1: 55.4 · new system · maintainer · 2025-12-01 · [source](https://www.swebench.com/)

### gpt-4-1106-preview

- [ ] `112c5995` **swe-bench-verified** (unversioned, resolve_rate) · gpt-4-1106-preview · swe-agent: 22.4 · new system · **self-reported** · 2024-04-02 · [source](https://www.swebench.com/)
- [ ] `05d4709c` **swe-bench-verified** (unversioned, resolve_rate) · gpt-4-1106-preview · swe-bench-rag-baseline: 2.8 · new system · **self-reported** · 2024-04-02 · [source](https://www.swebench.com/)

### gpt-4o-2024-05-13

- [ ] `1e192def` **swe-bench-verified** (unversioned, resolve_rate) · gpt-4o-2024-05-13 · agentless-1-5: 38.8 · new system · **self-reported** · 2024-10-28 · [source](https://www.swebench.com/)
- [ ] `1e7c3a50` **swe-bench-verified** (unversioned, resolve_rate) · gpt-4o-2024-05-13 · swe-agent: 23.2 · new system · **self-reported** · 2024-07-28 · [source](https://www.swebench.com/)

### gpt-4o-2024-08-06

- [ ] `b8f2d509` **mle-bench** (v1, low, medal_rate) · gpt-4o-2024-08-06 · aide: 18.55 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `c3aed769` **mle-bench** (v1, medium, medal_rate) · gpt-4o-2024-08-06 · aide: 3.06 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `3e0b56f3` **mle-bench** (v1, high, medal_rate) · gpt-4o-2024-08-06 · aide: 8.15 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `f9442b63` **mle-bench** (v1, all, medal_rate) · gpt-4o-2024-08-06 · aide: 8.63 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `77a6026d` **mle-bench** (v1, low, medal_rate) · gpt-4o-2024-08-06 · openhands: 12.12 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `e26fdde4` **mle-bench** (v1, medium, medal_rate) · gpt-4o-2024-08-06 · openhands: 1.75 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `a69eae0f` **mle-bench** (v1, high, medal_rate) · gpt-4o-2024-08-06 · openhands: 2.22 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `434ad96d` **mle-bench** (v1, all, medal_rate) · gpt-4o-2024-08-06 · openhands: 4.89 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `0270c104` **mle-bench** (v1, low, medal_rate) · gpt-4o-2024-08-06 · mlab: 4.55 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `7f1ec46d` **mle-bench** (v1, medium, medal_rate) · gpt-4o-2024-08-06 · mlab: 0 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `b8085ee5` **mle-bench** (v1, high, medal_rate) · gpt-4o-2024-08-06 · mlab: 0 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `1aa9065f` **mle-bench** (v1, all, medal_rate) · gpt-4o-2024-08-06 · mlab: 1.6 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `d6b79192` **swe-bench-verified** (unversioned, resolve_rate) · gpt-4o-2024-08-06 · epam-ai-run-developer-agent: 27 · new system · **self-reported** · 2024-10-16 · [source](https://www.swebench.com/)
- [ ] `33a5f263` **swe-bench-verified** (unversioned, resolve_rate) · gpt-4o-2024-08-06 · epam-ai-run-developer-agent: 24 · new system · **self-reported** · 2024-08-20 · [source](https://www.swebench.com/)

### gpt-5

- [ ] `3e21355f` **mle-bench** (v1, low, medal_rate) · gpt-5 · 12h · rd-agent: 68.18 · new system · **self-reported** · 2025-09-26 · [source](https://github.com/openai/mle-bench)
- [ ] `8ff7f514` **mle-bench** (v1, medium, medal_rate) · gpt-5 · 12h · rd-agent: 21.05 · new system · **self-reported** · 2025-09-26 · [source](https://github.com/openai/mle-bench)
- [ ] `ac87fe6b` **mle-bench** (v1, high, medal_rate) · gpt-5 · 12h · rd-agent: 22.22 · new system · **self-reported** · 2025-09-26 · [source](https://github.com/openai/mle-bench)
- [ ] `841a9f9e` **mle-bench** (v1, all, medal_rate) · gpt-5 · 12h · rd-agent: 35.11 · new system · **self-reported** · 2025-09-26 · [source](https://github.com/openai/mle-bench)
- [ ] `4fce7f1a` **swe-bench-verified** (unversioned, resolve_rate) · gpt-5 · medium · mini-swe-agent-v1: 65 · new system · maintainer · 2025-08-07 · [source](https://www.swebench.com/)

### gpt-5-2

- [ ] `4ffb158b` **swe-bench-verified** (unversioned, resolve_rate) · gpt-5-2 · high · mini-swe-agent-v2: 72.8 · new system · maintainer · 2026-02-17 · [source](https://www.swebench.com/)
- [ ] `33d0220c` **swe-bench-verified** (unversioned, resolve_rate) · gpt-5-2 · high · mini-swe-agent-v1: 71.8 · new system · maintainer · 2025-12-11 · [source](https://www.swebench.com/)
- [ ] `6da37bda` **swe-bench-verified** (unversioned, resolve_rate) · gpt-5-2 · mini-swe-agent-v1: 69 · new system · maintainer · 2025-12-11 · [source](https://www.swebench.com/)

### gpt-5-codex

- [ ] `1e239272` **mle-bench** (v1, low, medal_rate) · gpt-5-codex · thesis: 65.15 · new system · **self-reported** · 2025-11-10 · [source](https://github.com/openai/mle-bench)
- [ ] `a16195df` **mle-bench** (v1, medium, medal_rate) · gpt-5-codex · thesis: 45.61 · new system · **self-reported** · 2025-11-10 · [source](https://github.com/openai/mle-bench)
- [ ] `aa886ad3` **mle-bench** (v1, high, medal_rate) · gpt-5-codex · thesis: 31.11 · new system · **self-reported** · 2025-11-10 · [source](https://github.com/openai/mle-bench)
- [ ] `06435fba` **mle-bench** (v1, all, medal_rate) · gpt-5-codex · thesis: 48.44 · new system · **self-reported** · 2025-11-10 · [source](https://github.com/openai/mle-bench)

### gpt-5-mini

- [ ] `dc1f22ae` **swe-bench-verified** (unversioned, resolve_rate) · gpt-5-mini · medium · mini-swe-agent-v1: 59.8 · new system · maintainer · 2025-08-07 · [source](https://www.swebench.com/)
- [ ] `a6573080` **swe-bench-verified** (unversioned, resolve_rate) · gpt-5-mini · mini-swe-agent-v2: 56.2 · new system · maintainer · 2026-02-17 · [source](https://www.swebench.com/)

### kimi-k2-instruct

- [ ] `b8eecad5` **swe-bench-verified** (unversioned, resolve_rate) · kimi-k2-instruct · mini-swe-agent-v1: 43.8 · new system · maintainer · 2025-08-07 · [source](https://www.swebench.com/)

### llama-3-1-405b-instruct

- [ ] `8a076408` **mle-bench** (v1, low, medal_rate) · llama-3-1-405b-instruct · aide: 10.23 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `966ecc55` **mle-bench** (v1, medium, medal_rate) · llama-3-1-405b-instruct · aide: 0.66 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `9db5501a` **mle-bench** (v1, high, medal_rate) · llama-3-1-405b-instruct · aide: 0 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `68f11b0f` **mle-bench** (v1, all, medal_rate) · llama-3-1-405b-instruct · aide: 3.33 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)

### o1-preview

- [ ] `8f3cee49` **mle-bench** (v1, low, medal_rate) · o1-preview · rd-agent: 48.18 · new system · **self-reported** · 2025-05-14 · [source](https://github.com/openai/mle-bench)
- [ ] `84d52f8e` **mle-bench** (v1, medium, medal_rate) · o1-preview · rd-agent: 8.95 · new system · **self-reported** · 2025-05-14 · [source](https://github.com/openai/mle-bench)
- [ ] `db00ce6c` **mle-bench** (v1, high, medal_rate) · o1-preview · rd-agent: 18.67 · new system · **self-reported** · 2025-05-14 · [source](https://github.com/openai/mle-bench)
- [ ] `2df199a0` **mle-bench** (v1, all, medal_rate) · o1-preview · rd-agent: 22.4 · new system · **self-reported** · 2025-05-14 · [source](https://github.com/openai/mle-bench)
- [ ] `0f8ebed1` **mle-bench** (v1, low, medal_rate) · o1-preview · aide: 35.91 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `857799d1` **mle-bench** (v1, medium, medal_rate) · o1-preview · aide: 8.45 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `797f5356` **mle-bench** (v1, high, medal_rate) · o1-preview · aide: 11.67 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)
- [ ] `ed314f5d` **mle-bench** (v1, all, medal_rate) · o1-preview · aide: 17.12 · new system · **self-reported** · 2024-10-08 · [source](https://github.com/openai/mle-bench)

### o3

- [ ] `bc4fe937` **mle-bench** (v1, low, medal_rate) · o3 · aira-dojo: 55 · new system · **self-reported** · 2025-05-15 · [source](https://github.com/openai/mle-bench)
- [ ] `c0233a3c` **mle-bench** (v1, medium, medal_rate) · o3 · aira-dojo: 21.97 · new system · **self-reported** · 2025-05-15 · [source](https://github.com/openai/mle-bench)
- [ ] `3d96383c` **mle-bench** (v1, high, medal_rate) · o3 · aira-dojo: 21.67 · new system · **self-reported** · 2025-05-15 · [source](https://github.com/openai/mle-bench)
- [ ] `bc7eaf35` **mle-bench** (v1, all, medal_rate) · o3 · aira-dojo: 31.6 · new system · **self-reported** · 2025-05-15 · [source](https://github.com/openai/mle-bench)

### qwen2-5-coder-32b-instruct

- [ ] `290a36b2` **swe-bench-verified** (unversioned, resolve_rate) · qwen2-5-coder-32b-instruct · mini-swe-agent-v1: 9 · new system · maintainer · 2025-08-03 · [source](https://www.swebench.com/)

### qwen3-coder-30b-a3b-instruct

- [ ] `cac4d527` **swe-bench-verified** (unversioned, resolve_rate) · qwen3-coder-30b-a3b-instruct · openhands: 51.6 · new system · **self-reported** · 2025-08-05 · [source](https://www.swebench.com/)

### qwen3-coder-480b-a35b-instruct

- [ ] `d28b2fd1` **swe-bench-verified** (unversioned, resolve_rate) · qwen3-coder-480b-a35b-instruct · openhands: 69.6 · new system · **self-reported** · 2025-08-05 · [source](https://www.swebench.com/)
- [ ] `24a27db4` **swe-bench-verified** (unversioned, resolve_rate) · qwen3-coder-480b-a35b-instruct · mini-swe-agent-v1: 55.4 · new system · maintainer · 2025-08-02 · [source](https://www.swebench.com/)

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

176 names held in `unresolved.yaml` (219 rows); the top 20:

- model 'Undisclosed' · swe-bench-leaderboards · 24 rows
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
- model 'Gemini 2.0 Flash (v20241212-experimental)' · swe-bench-leaderboards · 1 rows

## Unchanged

- anthropic-opus-4-5-system-card: 3 rows already in data
- mle-bench: 20 rows already in data
- swe-bench-leaderboards: 10 rows already in data
- terminal-bench: 3 rows already in data

## Problems in this run

- parse hf-deepseek-r1 (0 rows, had 2: layout may have changed; previous candidates kept)
