# Visual direction (P4.2, D19)

**Chosen:** option B "Test report" with option A's family colours. The approved mockup is `chosen.html`, with screenshots in `shots/chosen-*.png`.

`option-a.html`, `option-b.html` and `option-c.html` stay here for reference. The process followed the frontend-design skill: a brief, three token plans checked against the generic-design tells, mockups with real data, and screenshot critique.

## Brief
- **Subject:** agentic coding benchmarks and the systems (model + effort + scaffold, D1) scored on them.
- **Audience:** students, lecturers and researchers (D12).
- **Primary job:** compare systems and see why their rankings differ.
- **Tone:** neutral and documentary. The page shows data and never recommends.

## Idea
The page reads like a test-run report: what was measured, by whom, with what result.
- **The bold element:** each score is drawn as a bar inside its table cell, so you compare by length without reading numbers.
  - The confidence interval is a whisker.
  - Self-reported scores (D2) have hatched bars.
- **Family colours:** a small swatch next to each benchmark name. The same colours will be the radar axes and drill-down headers in P5, so a family keeps its colour in every view.
- Everything else is a quiet, dense grid: no gradients, no shadows, no identical rounded cards.

## Colour tokens

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `--bg` | #FFFFFF | #1C2128 | page |
| `--surface` | #F2F4F7 | #252C35 | table headers, bar track, controls |
| `--ink` | #15191F | #E6EAF0 | text, CI whiskers |
| `--muted` | #586170 | #9AA4B2 | secondary text (effort, scaffold, labels) |
| `--grid` | #DCE1E7 | #333C47 | rules and borders |
| `--bar` | #2D5BBF | #7FA4F0 | score bars (solid; hatched when self-reported), links, focus ring |

**Family colours** (`--f-*`) are used only for swatches and, later, the radar and drill-down. They never colour text in long passages.

| Family | Light | Dark |
| --- | --- | --- |
| Issue resolution (`--f-issue`) | #A23B5A | #E38AA6 |
| Feature work and evolution (`--f-feature`) | #3D6B4F | #8FC4A2 |
| Build from a specification (`--f-build`) | #5B4B9A | #AFA3E6 |
| Terminal and environment (`--f-terminal`) | #2F6C8F | #86BEDF |
| Codebase understanding (`--f-codebase`) | #7D6418 | #D8BC6B |
| Testing (`--f-testing`) | #1F7A72 | #7CCFC6 |
| Performance engineering (`--f-perf`) | #8B4A2B | #E0A584 |
| Front-end and apps (`--f-frontend`) | #8E4A8C | #DB9AD8 |
| Data, ML and scientific code (`--f-data`) | #556230 | #B9C98A |
| Function-level baseline (`--f-base`) | #6B7378 | #AEB6BA |

**Contrast:** text on its background is at least 5.6:1 in both modes. Family colours reach at least 5.8:1 in light mode and 6.6:1 in dark mode when used as text.

## Type
- **Public Sans** (OFL, variable weight 100–900), self-hosted. It's the only family.
- `font-variant-numeric: tabular-nums` everywhere, so scores line up.
- **Scale:**

  | Role | Size and weight |
  | --- | --- |
  | Title | 1.5rem, 700 |
  | Section heading | 1.1rem, 650 |
  | Text | 15px / 1.5 |
  | Tables and filters | 0.875rem |
  | Legend and footnotes | 0.8rem |

- Sentence case throughout. No all-caps labels and no monospace.

## Layout
- Full width, up to 80rem, with a 1.25rem gutter.
- **Header:** the title, then one sentence carrying the as-of date. On the right, the theme switch.
- **Counts:** a row of 4 boxes in the mockup. My suggestion was to move these counts into the header sentence; I'll raise it at P4.3.
- **Filter bar:** sticky, a single line with wrapping.
- **Results table:**
  - columns: benchmark (with swatch), system, score bar, reported by, date, source;
  - the system is the model in semibold, then effort and scaffold in muted text;
  - a legend for bars, hatching and whiskers sits under the table.
- **Benchmark details:** a ruled definition list, not a card.
- **Phone (≤ 700px):** the table rows stack (benchmark, system, bar, reporter), the bars stay visible, and date and source are hidden.
- **Theme:** follows the system setting. The switch sets `data-theme` on `<html>`. Only the URL hash or local storage may remember it (D12).

## Quality floor
- Visible keyboard focus: a 3px ring in `--bar`.
- Reduced motion respected; there's no motion anyway.
- Works at 390px wide.
- Fonts never load from a third party.

## Start screen (P10.1)
Target mockup: `homepage-whiteboard-a.html`. Brief: `homepage-whiteboard.md`.

- **Header (every page):** menu button, page toolbar, theme button, "Explore everything" button, in a `1fr auto 1fr` grid, sticky and full width. The menu holds "Copy link to this view" and, on the home page, "Hide charts". A compact logo sits beside the menu except on the start view. Below 1260px the toolbar takes its own row; at 45rem and below it scrolls sideways.
- **Start view:** data line, then a centred hero (mark, name, purpose sentence) and the five questions as one list (icon, question, tag), and a "?" button to the glossary.
- **Tokens:** `--hint` (notes, data line, tags; only ever on `--bg`), `--hint-line` (arrows, decorative), `--sel` / `--sel-ink` (current page, hover), `--on-bar` (text on the Explore button). Dark `--sel` is `#2B3752`, so that `--muted` on it passes 4.5:1.
- **Kalam:** the handwritten notes only, regular weight, self-hosted (D19). Everything else is Public Sans.
- **Five notes:** menu, toolbar, Explore button, question list, "?". Wider than 720px (below 1260px they are rearranged around a two-line toolbar; windows under 900px high drop the "?" note), none on phones; `aria-hidden`, never focusable, each repeats a visible label. Hidden while the menu is open; the header and "?" notes also hide once the page scrolls.

## Menu pages: Sources and Changelog (P10.2)
- The hamburger menu lists them under Copy link / Hide charts, on every page; they are not in the toolbar and no longer sections of Explore. The page you are on is marked `aria-current` in the menu.
- **Sources** (`sources.html`): one line per source (name, kind, trust, the benchmarks it reports; link-only ones say so), a "Find a source" box that matches all typed words against name, kind, trust and benchmarks, a live "N of M sources" line, and the open-data download line.
- **Changelog** (`changelog.html`): entries by date, the last five dates open, older under "Show older"; "show" links open that model in Explore; the frozen lecture copies are listed at the end.
