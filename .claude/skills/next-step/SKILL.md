---
name: next-step
description: Start the next step of the agentic-landscape build plan. Reads docs/plan.md, finds the first unticked step, checks its decisions in docs/decisions.md, and prints the step's config block with defaults, then waits for Fred's "ok". Use whenever Fred says "next", "next step", "/next-step", "what's next" or "continue the plan" in this repo.
---

# next-step

This repo is built one step at a time behind a confirmation gate (see CLAUDE.md). This skill covers the first beat only: show what the next step will do and wait. It never writes project files, ticks a box or commits. Those happen after Fred replies `ok`.

## 1. Enter plan mode
Enter plan mode first, so nothing can be written before Fred's confirmation.

## 2. Find the step
Run `grep -n -m1 '^\s*- \[ \]' docs/plan.md`, then read that line and any indented sub-bullets below it (e.g. P1.1 lists entity fields). The step id is the bold `P<phase>.<n>`. If nothing is unticked, say the plan is complete and stop.

Also glance at `docs/open-questions.md` if it exists. If an unanswered question bears on this step, raise it before anything else.

## 3. Check decisions
`docs/decisions.md` is authoritative over plan.md. Work out which decisions (D1–D10, plus the "Scope and workflow" section) the step relies on: the ones it names, and the ones its choices clearly depend on. If any of them is `default` or `open`, ask Fred to lock it (AskUserQuestion, recommended choice first) before showing the config. Record the answer later, when the step is applied, not now.

If the step raises a design question that neither file covers, write it to `docs/open-questions.md` (the one file you may write here) and stop.

## 4. Print the config block
Turn the step's "Confirm:" text into the plan's template, filling in concrete defaults. Defaults come from, in order: decisions.md, the plan text, the current repo (check what is installed or already exists, read-only), then your recommendation with a one-line reason as a comment.

```yaml
step: P0.5
goal: <one line>
config:            # what Fred confirms
  <key>: <default>   # why, or the alternatives
done_when: <the plan's done-when, made into a runnable check where possible>
commit: "<step id> <area>: <summary>"
```

Then list the files you will create or change and the actions you will take after `ok`. Put the block in the plan file and call ExitPlanMode so Fred can approve or edit it.

## 5. Stop
Wait for `ok` or edited values. Do not start applying, and do not look ahead to the step after.
