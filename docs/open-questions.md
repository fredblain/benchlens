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
