"""runs.log (P6.2): one human-readable line per `landscape update` and `accept`.

The stage functions fill a stats dict; this module only turns it into a line
and appends it. Append-only: earlier lines are never rewritten.
"""

from datetime import datetime
from pathlib import Path

HEADER = "# One line per `landscape update` and `landscape accept` (P6.2).\n"


def _n(n: int, word: str) -> str:
    return f"{n} {word}"


def update_line(stats: dict, fetched: bool = True) -> str:
    parts = ["update" if fetched else "update (no fetch)"]
    if "stopped" in stats:
        return f"{parts[0]} · stopped: {stats['stopped']}"
    if fetched:
        parts.append(
            f"fetched {stats.get('fetched', 0)}, unchanged {stats.get('unchanged', 0)}, "
            f"failed {stats.get('fetch_failed', 0)}"
        )
        parts.append(f"feeds {stats.get('feeds_new', 0)} new")
    counts = stats.get("report", {})
    kinds = ", ".join(
        _n(n, k.replace("_", " ")) for k, n in counts.items() if k != "conflict"
    )
    proposed = sum(n for k, n in counts.items() if k != "conflict")
    parts.append(f"proposed {proposed}" + (f" ({kinds})" if kinds else ""))
    parts.append(f"held {stats.get('held_names', 0)} names")
    parts.append(f"conflicts {counts.get('conflict', 0)}")
    failures = stats.get("failures", [])
    parts.append("failures: " + ("; ".join(failures) if failures else "none"))
    return " · ".join(parts)


def accept_line(stats: dict) -> str:
    files = ", ".join(stats.get("files", [])) or "none changed"
    return (
        f"accept · accepted {stats.get('accepted', 0)}, "
        f"rejected {stats.get('rejected', 0)} · data: {files}"
    )


def append(path: Path, line: str, now: datetime | None = None) -> str:
    stamp = (now or datetime.now()).strftime("%Y-%m-%d %H:%M")
    text = f"{stamp} {line}\n"
    with path.open("a") as f:
        if f.tell() == 0:
            f.write(HEADER)
        f.write(text)
    return text
