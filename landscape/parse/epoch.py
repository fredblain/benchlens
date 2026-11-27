"""Epoch AI Benchmarking Hub data archive -> Raw rows (P7c.1).

The hub publishes its data as one zip of CSVs (CC BY, credit Epoch AI). Only the
runs Epoch performs itself are read (files without the "_external" suffix), so
the rows are independent (D2); today that is SWE-bench Verified.

SWE-bench Verified: Epoch uses 484 of the 500 tasks ("484 samples that are
validated on our infrastructure"), so rows carry that split and are never shown
as a full-set score. Its own harness is "a simple loop" with bash, a text editor
and apply_patch (epoch.ai/benchmarks/swe-bench-verified). A model version ends
with the reasoning-effort label it was run with ("gpt-5-2025-08-07_high"); that
label is the row's effort. Each row links to Epoch's public log of the run.
"""

import csv
import io
import zipfile

FILES = {"swe_bench_verified.csv": "swe-bench-verified"}
EFFORTS = {"minimal", "low", "medium", "high", "xhigh", "max"}
SPLIT = "484 of 500 tasks (Epoch)"
HARNESS = "epoch-swe-bench-scaffold"


def model_and_effort(version: str) -> tuple[str, str | None]:
    head, _, tail = version.rpartition("_")
    return (head, tail) if head and tail in EFFORTS else (version, None)


def parse(content: bytes, source, fetched: str) -> list:
    from landscape.parse import Raw

    archive = zipfile.ZipFile(io.BytesIO(content))
    raws = []
    for name, benchmark_id in FILES.items():
        if name not in archive.namelist():
            continue
        for r in csv.DictReader(io.StringIO(archive.read(name).decode("utf-8"))):
            model, effort = model_and_effort(r["Model version"])
            score = round(float(r["mean_score"]) * 100, 2)
            fields = {
                "benchmark_id": benchmark_id,
                "benchmark_version": "unversioned",
                "split": SPLIT,
                "metric": "resolve_rate",
                "score": score,
                "effort": effort,
                "reported_by": "independent",
                # one source (Epoch's hub), so a re-run is history (D4), not a conflict; the
                # run's own log is named in the locator
                "source_url": str(source.homepage or source.url),
                "source_type": "leaderboard",
                "date_reported": (r.get("Started at") or fetched)[:10],
                "date_fetched": fetched,
                "locator": f'{name}, run {r.get("id") or r["Model version"]} ("{r["Model version"]}")'
                + (f"; log {r['Log viewer']}" if r.get("Log viewer") else ""),
            }
            if r.get(
                "stderr"
            ):  # Epoch's error bars: one standard error; stored as a 95% interval
                half = 1.96 * float(r["stderr"]) * 100
                fields["ci_low"] = round(max(score - half, 0), 2)
                fields["ci_high"] = round(min(score + half, 100), 2)
            raws.append(Raw(model, fields, scaffold_id=HARNESS))
    return raws
