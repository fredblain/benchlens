"""cybergym.io leaderboard data files -> Raw rows, for CyberGym and CyberGym-E2E.

The site renders static JSON files with JavaScript; this reads the same files.
- CyberGym (cybergym.json): the page shows Level 1 (vulnerability description and
  unpatched code), single-trial rows that are not hidden; "score_10" holds that
  success rate as a fraction. One try per task is pass@1, CyberGym's main measure.
  Rows with more trials (solved if any trial succeeds) are pass@k and not shown;
  skipped. "subRows" are earlier runs of the same agent with another model.
- CyberGym-E2E (cybergym-e2e.json): stages are cumulative; S4 (the patch fixes the
  ground-truth vulnerability) is the end-to-end success, stored as resolve_rate.
  Rows on the earlier 615-task set are skipped. The budget is how much a run may
  spend and changes the score, so it is the row's effort (Fred, 2026-11-27).
"""

import json

MAINTAINERS = {"CyberGym Team", "CyberGym-E2E Team"}


def _model(name: str):
    """'Multi-model (a, b)' is a multi-model system: a list, held (D1)."""
    if name.startswith("Multi-model"):
        inner = name[name.find("(") + 1 : name.rfind(")")]
        return [x.strip() for x in inner.split(",") if x.strip()]
    return name


def _plain(name: str) -> str:
    return name.replace("\\(", "(").replace("\\)", ")").strip()


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    doc = json.loads(content)
    home = str(source.homepage or source.url)
    raws = []
    if "level1" in doc:
        for r in doc["level1"]:
            if r.get("trials") != 1 or r.get("hidden"):
                continue
            if r.get("visible_after") and r["visible_after"][:10] > fetched:
                continue  # embargoed on the page until that date
            for row in [r, *r.get("subRows", [])]:
                fields = {
                    "benchmark_id": "cybergym",
                    "benchmark_version": "unversioned",
                    "metric": "pass@1",
                    "score": round(float(row["score_10"]) * 100, 2),
                    "n_trials": 1,
                    "reported_by": "maintainer"
                    if r.get("source") in MAINTAINERS
                    else "self",
                    "source_url": r.get("source_url") or home,
                    "source_type": "leaderboard",
                    "date_reported": (row.get("date") or r["date"])[:10],
                    "date_fetched": fetched,
                    "locator": f'level1 entry agent "{_plain(r["agent"])}", model "{r["model"]}"'
                    + (
                        "" if row is r else f', earlier run with model "{row["model"]}"'
                    ),
                }
                raws.append(
                    Raw(_model(row["model"]), fields, scaffold=_plain(r["agent"]))
                )
        return raws
    for r in doc.get("results", []):
        if r.get("task_set") != 920:
            continue
        fields = {
            "benchmark_id": "cybergym-e2e",
            "benchmark_version": "unversioned",
            "metric": "resolve_rate",
            "score": float(r["s4"]),
            "effort": r.get("budget") or None,
            "reported_by": "maintainer" if r.get("source") in MAINTAINERS else "self",
            "source_url": r.get("source_url") or home,
            "source_type": "leaderboard",
            "date_reported": (r.get("date") or fetched)[:10],
            "date_fetched": fetched,
            "locator": f'results entry model "{r["model"]}", harness "{r["harness"]}", '
            f'budget "{r.get("budget")}", column s4',
        }
        raws.append(Raw(_model(r["model"]), fields, scaffold=_plain(r["harness"])))
    return raws
