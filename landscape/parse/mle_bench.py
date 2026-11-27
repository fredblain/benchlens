"""MLE-bench README -> Raw rows for the main leaderboard table (one row per split)."""

import re

LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")
FOOTNOTE = re.compile(r"\[\^\w+\]")
SCORE = re.compile(r"([\d.]+)\s*±\s*([\d.]+)")
SPLITS = ("low", "medium", "high", "all")
DEFAULT_HOURS = "24"  # the README's recommended run time; other budgets go in effort


def _clean(cell: str) -> str:
    cell = FOOTNOTE.sub("", LINK.sub(r"\1", cell)).replace("<br>", " ")
    return " ".join(cell.split())


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    text = content.decode("utf-8", "replace")
    main = text.split("## Leaderboard", 1)[1].split("### Additional Leaderboard", 1)[0]
    raws = []
    for line in main.splitlines():
        cells = [_clean(c) for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or not re.match(r"\d{4}-\d{2}-\d{2}", cells[7]):
            continue  # header, separator or prose
        agent, llm, hours, day = cells[0], cells[1], cells[6], cells[7]
        model = [m.strip() for m in llm.split("+")] if "+" in llm else llm
        for split, cell in zip(SPLITS, cells[2:6]):
            score = SCORE.search(cell)
            if not score:
                continue
            value, se = float(score.group(1)), float(score.group(2))
            fields = {
                "benchmark_id": "mle-bench",
                "benchmark_version": "v1",
                "split": split,
                "metric": "medal_rate",
                "score": value,
                "ci_low": round(max(value - se, 0), 2),
                "ci_high": round(min(value + se, 100), 2),
                "effort": None if hours == DEFAULT_HOURS else f"{hours}h",
                "reported_by": "self",  # submitted by the agents' builders
                "source_url": str(source.homepage or source.url),
                "source_type": "leaderboard",
                "date_reported": day,
                "date_fetched": fetched,
                "locator": f'README "Leaderboard" table, row "{agent}" / "{llm}", column {split}',
            }
            raws.append(Raw(model, fields, scaffold=agent))
    return raws
