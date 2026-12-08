"""Colour contrast of the design tokens in both themes (P5.5, D19), by the WCAG 2.1 formula.

Tokens are parsed from style.css, so a colour change that breaks contrast fails here.
"""

import re
from pathlib import Path

import pytest

CSS = Path("landscape/web/assets/style.css").read_text()
# Series colours below 3:1 on white, relieved by the table and summary beside every chart (P5.1, P5.5).
RELIEVED = {("light", "--s3"), ("light", "--s4")}


def tokens(block_start: str) -> dict[str, str]:
    i = CSS.index(block_start)
    body = CSS[i : CSS.index("}", i)]
    return dict(re.findall(r"(--[\w-]+):\s*(#[0-9A-Fa-f]{6})", body))


THEMES = {"light": tokens(":root {"), "dark": tokens(':root[data-theme="dark"] {')}


def luminance(hex_colour: str) -> float:
    def channel(c: int) -> float:
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (int(hex_colour[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_whiteboard_pairs(theme):
    """P10.1: --hint is only ever drawn on --bg; hovered tags switch to --muted."""
    t = THEMES[theme]
    pairs = [
        ("--hint", "--bg"),
        ("--muted", "--sel"),
        ("--sel-ink", "--sel"),
        ("--on-bar", "--bar"),
    ]
    for fg, bg in pairs:
        assert contrast(t[fg], t[bg]) >= 4.5, (theme, fg, bg)


def test_both_themes_define_the_same_tokens():
    assert set(THEMES["light"]) == set(THEMES["dark"])


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_text_and_links(theme):
    t = THEMES[theme]
    for fg in ("--ink", "--muted"):
        for bg in ("--bg", "--surface"):
            assert contrast(t[fg], t[bg]) >= 4.5, (theme, fg, bg)
    assert contrast(t["--bar"], t["--bg"]) >= 4.5, (theme, "links")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_family_and_series_colours_as_marks(theme):
    t = THEMES[theme]
    for name, colour in t.items():
        if name.startswith("--f-"):
            assert contrast(colour, t["--bg"]) >= 3, (theme, name)
        if re.fullmatch(r"--s\d", name) and (theme, name) not in RELIEVED:
            assert contrast(colour, t["--bg"]) >= 3, (theme, name)
