import argparse
import sys
from pathlib import Path

from landscape.schema import load_and_validate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="landscape")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check the curated files in data/")
    validate.add_argument("--data", type=Path, default=Path("data"))
    validate.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    args = parser.parse_args(argv)

    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    w = data["watchlist"]
    counts = ", ".join(f"{len(v)} {k}" for k, v in data.items() if isinstance(v, list))
    print(f"ok: {counts}, watchlist: {len(w.models)} models, {len(w.presets)} presets")
    return 0
