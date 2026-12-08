# P10.1 Whiteboard homepage (option A): brief for Claude Code

This brief turns the approved mockup `docs/design/homepage-whiteboard-a.html` into the real page. Follow the step gate in `CLAUDE.md`: start in plan mode, print the config block below, ask Fred to settle the decision change in "Decisions this touches", write nothing until he replies `ok`, then apply, check, tick, commit once and stop.

## Setup (Fred, before starting)

1. Copy this file and `homepage-whiteboard-a.html` into `docs/design/`.
2. In Claude Code, from the repository root: *"Read docs/design/homepage-whiteboard.md and carry out step P10.1 under the step gate."*

## Goal

Give the start screen the calm, sketchbook feel of a whiteboard welcome screen. Everything sits in a few floating controls around a centred hero, and grey hand-drawn arrows with handwritten notes explain what each control is for. Nothing about the data, the five questions or the views changes (D22). This is a change of look and layout only.

Open the mockup in a browser at 1440 × 900 and keep it beside you. It is the target, with these exceptions:
- its colours are light-theme literals, and the page must use tokens in both themes;
- its fonts come from Google Fonts, and the page must self-host them;
- its links are placeholders.

## Decisions this touches

- **D19 (locked) says "Public Sans only".** The notes need a handwriting face. Ask Fred to amend D19 as follows: *"Public Sans for everything except the start screen's annotations, which use Kalam (OFL, self-hosted, regular weight only)."* Record it as an amendment row in the decisions change log, with today's date and "Fred". Do not proceed without his answer.
- **D12:** fonts stay self-hosted, with no request to any outside host.
- **D8:** static HTML, vanilla JS and CSS only.
- **D22:** the five questions, their order, their views, `#view=` hashes and Back behaviour stay exactly as they are.
- **Fred, 2026-11-27 (theme switch):** the icon button works as in LoopLab and AlgoLab, so it stays visible and is never hidden in the menu.

## Config block (print this, with these defaults)

| # | Choice | Default |
| --- | --- | --- |
| 1 | Which pages get the new header (menu button, toolbar nav, theme button, Explore button)? | All pages. `nav.site` is shared, so the guides match. |
| 2 | Brand when the hero is not shown (other views and guide pages) | A compact logo and "BenchLens" link in the left slot, after the menu button. On the start view the left slot holds the menu button only, because the hero shows the brand. |
| 3 | What goes in the menu | "Copy link to this view" (with its copy box) and "Hide charts". The theme button stays visible next to Explore. |
| 4 | Question descriptions (`.d`) in the list | Dropped from the start screen. Each view already opens with its own lead. |
| 5 | Purpose sentence ("Public benchmark results for coding agents…") | Kept as the line under the wordmark, followed by: "Nothing you choose here leaves your browser." |
| 6 | Handwritten notes | Start view only, at 1260 px wide and above. Never in the tab order, and `aria-hidden="true"`, because each one repeats a visible label. |
| 7 | "?" help button (bottom right, links to `glossary.html`) | Start view only. |
| 8 | Data line ("Data as of … : N benchmarks, N results, N models") | Under the toolbar on the start view, with each number in a small outlined chip. |

## What to build

### Header (`header.top`, every page per choice 1)

Lay out a three-column grid, `1fr auto 1fr`, with `align-items: start` and padding of 16px 20px. It stays sticky with `var(--bg)` behind it.

- **Left:** a square 44 px menu button with radius 10px, background `var(--surface)`, no border, a three-line icon and `aria-label="Menu"`. It sets `aria-expanded` and `aria-controls`. It opens a small popover panel with the items from choice 3, which closes on Escape or an outside click and returns focus to the button. The existing ids (`copy-link`, `copy-box`, `charts`) and their handlers must keep working. Move the elements; do not rebuild them.
- **Centre:** `nav.site` restyled as a floating toolbar:
  - background `var(--bg)`, border 1px `var(--grid)`, radius 12px, padding 5px, gap 4px, a soft shadow (`0 1px 4px` at about 8% ink);
  - links at 14px with padding 9px 12px and radius 8px, coloured `var(--ink)` with no underline, and `var(--surface)` on hover;
  - `aria-current="page"` shown with background `var(--sel)`, text `var(--sel-ink)` and weight 600 (this replaces today's underline shadow);
  - a 1px × 22px divider, `aria-hidden`, between "Run locally" and "Why rankings disagree", separating doing from understanding.

  Keep the markup's link list identical on every page. `tests/test_guides.py` checks this.
- **Right:** `#themeBtn` (unchanged behaviour, same 44 px square as the menu button), then "Explore everything" as a primary link:
  - height 44px, radius 10px, background `var(--bar)`, text `var(--on-bar)`, weight 600, with a four-square grid icon;
  - on the home page it is `href="#view=explore" data-view="explore"`; on guide pages it is `href="index.html#view=explore"`.
- **Phones (45rem and below):** row 1 has the menu (and brand) on the left and the theme and Explore buttons on the right. Row 2 is the toolbar, on one horizontally scrolling line, as today.

### Start view (`#view-start`, index only)

- **Data line:** move `#summary` directly under the toolbar, centred, 13px, `var(--hint)`. Change `renderSummary()` so the three counts sit in `<span class="chip">`: border 1px `var(--grid)`, radius 4px, padding 0 5px, `var(--muted)`.
- **Hero:** centred, max-width 600px, top margin about 150px from the header on desktop and about 56px on phones. It contains:
  - the logo mark at 56px (the same SVG as `assets/logo.svg`, coloured with tokens);
  - an `<h1>` "BenchLens" at 46px, weight 700, letter spacing −0.02em;
  - the line from choice 5 at 15px, `var(--muted)`, centred.

  The header no longer holds the `<h1>` on the start view. Keep exactly one `<h1>` per view.
- **Question list:** `#questions` becomes a single column the width of the hero, with a 2px gap. Each item stays a `button.q` with `data-view` and the question in `<b>`, because `tests/test_views.py` relies on both. Inside, from left to right:
  - an 18px stroke icon in `var(--bar)`, `aria-hidden`;
  - the question at 15px, regular weight, set on the `<b>` by CSS;
  - the tag ("Find", "Compare" or "Understand") pushed right at 12px, `var(--hint)`, with no uppercase.

  Style: no border, radius 8px, padding 11px 12px, `var(--sel)` on hover and on `:focus-visible` (as well as the focus outline). Take the icons from the mockup, in the same order as `QUESTIONS`: magnifier, sliders, bars, coin, split arrows. Add the icon id as a fifth field in `QUESTIONS` rather than matching by position.
- **Explore link line:** `.explore-link` stays under the list, smaller and centred.
- **"?" button:** fixed at bottom right (20px), 44px square, radius 10px, `var(--surface)`, linking to `glossary.html` with `aria-label="Glossary: what the words mean"`. It shows on the start view only.

### Handwritten notes (start view, 1260 px and above)

Put them in one `<div class="hints" aria-hidden="true">` inside `#view-start`. Position each note and arrow relative to the element it points at (the header, `#questions`, the "?" button), not to the window, so they survive changes in header height. Note text is Kalam at 20px with line height 1.3 in `var(--hint)`. Arrows are inline SVG with `fill="none"`, a 2px stroke in `var(--hint-line)` and round caps and joins. Copy each path exactly from the mockup:

| Points at | Note text | Note box (mockup) | Arrow (SVG box and path) |
| --- | --- | --- | --- |
| Menu button | "Copy link, charts on or off, …" | left 82, top 120, width 260 | 70×80 at left 22, top 64: `M52 70 C 26 70, 16 46, 20 10 M12 21 L20 10 L27 20` |
| Toolbar | "Guides: how to choose, run locally &amp; more!" | left 50%−190, top 190, width 250, right aligned | 110×120 at left 50%+70, top 104: `M10 104 C 58 110, 84 64, 70 8 M61 19 L70 8 L77 20` |
| Explore button | "Every table, chart &amp; filter on one page" | right 100, top 150, width 230, right aligned | 80×80 at right 52, top 64: `M14 70 C 50 66, 62 40, 56 8 M48 19 L56 8 L63 19` |
| Question list | "Pick a question &amp; get an answer!" | left 50%−610, top 432, width 200, right aligned | 96×70 at left 50%−402, top 404: `M6 46 C 34 52, 62 40, 84 16 M71 17 L84 16 L82 29` |
| "?" button | "New words? The glossary has them." | right 74, bottom 96, width 230, right aligned | 70×60 at right 24, bottom 66: `M14 18 C 40 14, 56 30, 52 54 M44 46 L52 56 L58 45` |

The menu note's text changes from the mockup ("Theme, …") because the theme button stays visible (choice 3). Arrow tips must land just short of their target in both themes. Check this in the screenshots.

### Tokens (`style.css`, in both the light and the dark blocks)

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `--hint` | `#6B7280` | `#A3AAB5` | note text, data line, tags |
| `--hint-line` | `#9AA1AC` | `#6E7783` | arrows (decorative) |
| `--sel` | `#E3EAF8` | `#2E3B57` | current page, question hover |
| `--sel-ink` | `#1E3F87` | `#C3D4F8` | text on `--sel` |
| `--on-bar` | `#FFFFFF` | `#0F1A33` | text on the Explore button |

`--hint` passes only on `--bg`: about 4.8:1 in light and 6.9:1 in dark, but 4.4:1 on the light `--surface` and under 4:1 on `--sel`. So never put it on another background. On a hovered or focused question, the tag switches to `var(--muted)`.

Add these pairs to `tests/test_contrast.py`, each at 4.5:1 or more in both themes:
- `--hint` on `--bg`
- `--muted` on `--sel`
- `--sel-ink` on `--sel`
- `--on-bar` on `--bar`

If a value fails, darken or lighten it until it passes, and say which value changed.

### Font

Get Kalam Regular from the google/fonts repository (`ofl/kalam`, `Kalam-Regular.ttf` and `OFL.txt`). Save it as `landscape/web/assets/fonts/Kalam-Regular.ttf` and the licence as `landscape/web/assets/fonts/OFL-Kalam.txt`. Then:
- add `@font-face` with `font-display: swap` and a `cursive` fallback;
- copy the files into `docs/design/fonts/` too, as for the other faces;
- check that the build copies the font into `site/`.

## Must keep working

- These ids: `summary`, `hash-note`, `copy-link`, `copy-box`, `charts`, `themeBtn`, `questions`.
- `button.q[data-view] b`, `header.top`, and `nav.site` with exactly one `aria-current="page"`, identical on every page.
- The theme behaviour and labels ("Switch to dark theme" and "Switch to light theme").
- History and Back across views, and the sticky header offset used by `tests/test_views.py` (around line 565).
- Glossary term links: the notes must not create nested links.

## Tests to add

1. The start view has the hints; every other view and every guide page has none. Hints are hidden below 1260 px and contain no focusable element.
2. The menu opens and closes (button click, Escape, outside click) and `aria-expanded` follows. "Copy link" and "Hide charts" still work from inside it.
3. The questions render with an icon, a question and a tag, in the order of `QUESTIONS`, and each still opens its view.
4. Kalam is served from `site/assets/fonts/`, and no file in `site/` references an outside font host.
5. The contrast pairs above, in both themes.

## Done when

- `uv run pytest`, `uv run ruff check .` and `uv run ruff format --check .` pass.
- `uv run landscape build` succeeds.
- Playwright screenshots of the built start view in both themes are saved to `docs/design/shots/` as `home-a-light.png`, `home-a-dark.png`, `home-a-1024.png` and `home-a-phone.png`. The phone shot uses the iPhone 13 device preset. The light screenshot at 1440 × 900 matches the mockup's layout, apart from the agreed choices. Show the shots to Fred.
- `docs/design/design.md` gains a short "Start screen (P10.1)" section: layout, tokens, the Kalam rule and the five notes. `docs/plan.md` gains "Phase 10 — Look and feel" with P10.1 ticked, and the decisions change log has the D19 amendment.
- One commit, `P10.1 page: whiteboard start screen`, with no `Co-Authored-By` trailer and no push. Publishing stays Fred's call (`landscape publish`).
