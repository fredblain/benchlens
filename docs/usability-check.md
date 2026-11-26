# Usability check (P7b.8)

Five tasks, run on the built page by someone who has not seen it being built (Fred, or a colleague). It checks whether the question-first page (D22) answers real questions without help. P7b.8 is ticked only after this is recorded and its fixes are committed.

## Setup
1. `uv run landscape build`, then open `site/index.html` in a browser (no server needed).
2. Start on the question screen (an empty address after `index.html`). Do not explain the page first.
3. Give the tasks one at a time, as written below. Do not help; if the person is stuck for 2 minutes, note it and move on.
4. For each task note: time taken, where they first clicked, any moment of confusion (a pause, a wrong turn, a question), and their answer.
5. Try at least one task on a phone (or a browser window about 390 px wide).

## Tasks and what "done" looks like

| # | Task, as given | Done when they… | The page's answer today |
|---|----------------|------------------|--------------------------|
| 1 | "Find the smallest open-weights model that gets at least 70% of the best score on bug fixing." | open "smallest model", pick *Issue resolution*, set the bar to 70%, and read the model name from the answer box | the model named in the answer box (check it against `tests/test_views.py::reference_smallest`) |
| 2 | "You have a machine with 32 GB of memory. Which models could you run on it?" | open "fit my setup", choose *On my own machine*, type 32, and read "N of M models fit" plus the list | the "fits" count and the ranked table; note whether they understood "could not be checked" |
| 3 | "Compare Claude Opus 4.6 and GPT-5.2 on the kinds of work where both have results." | open "compare", find both rows (sorting or scanning), read the cells, optionally tick both for the radar | the two rows of the table; a dash means no result |
| 4 | "You already pay for Claude Pro. What is the cheapest good-enough option for terminal work?" | open "cost", tick *Claude Pro (Claude Code)*, pick *Terminal and environment*, read the answer | the model named in the answer box, marked "already have" |
| 5 | "Claude Opus 4.5 has several scores on SWE-bench Verified. Why are they different?" | open "why the numbers disagree", pick the model and benchmark, and name at least one cause from the labels | the labels on each row (harness, effort, reporter …) |

## Record

Date: ____  Who: ____  Device / browser: ____

| # | Time | First click | Confusion (what, where) | Answer given | Correct? |
|---|------|-------------|-------------------------|--------------|----------|
| 1 |      |             |                         |              |          |
| 2 |      |             |                         |              |          |
| 3 |      |             |                         |              |          |
| 4 |      |             |                         |              |          |
| 5 |      |             |                         |              |          |

Overall: what was the hardest moment? What word did they not understand? Would they use it again?

## Fixes from this check

| Finding | Fix | Commit |
|---------|-----|--------|
|         |     |        |

## My own pass (before the check), 2026-11-26
- Plain words: provider ids read as names (AWS Bedrock API, OpenAI API, Claude Pro (Claude Code)); reporters read "benchmark maintainer" and "independent group", as on the guide pages; the "Rank by" menu says "Kind of work: …" and "Average over all kinds of work" instead of "Family" and "Mean of families".
- Phone: no view scrolls sideways at 390 px (test); long select menus shrink to the screen; wide tables scroll inside their own box. Checked by eye in light and dark.
- Keyboard: every control is a native button, link, checkbox, select or slider, so all are reachable with Tab and show the focus outline; kind-of-work chips are buttons with `aria-pressed`; the cost charts are tabs (`role="tab"`, `aria-selected`, `aria-controls`); the Explore index moves focus to the section heading.
- Screen readers: every chart has a text summary or a table with the same numbers (smallest: summary and table; compare: the table is primary, the radar is optional; cost: frontier summary and table); answers are in `aria-live` regions so they are read out when a choice changes.
