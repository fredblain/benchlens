import argparse
import sys
from pathlib import Path

from landscape.schema import load_and_validate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="landscape")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check the curated files in data/")
    validate.add_argument("--data", type=Path, default=Path("data"))
    args = parser.parse_args(argv)

    data, errors = load_and_validate(args.data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("ok: " + ", ".join(f"{len(items)} {key}" for key, items in data.items()))
    return 0
