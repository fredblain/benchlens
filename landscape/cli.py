import argparse
import sys
from pathlib import Path

from landscape.fetch import FetchError, fetch, save_snapshot
from landscape.schema import load_and_validate, load_sources


def validate(args) -> int:
    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    w = data["watchlist"]
    counts = ", ".join(f"{len(v)} {k}" for k, v in data.items() if isinstance(v, list))
    print(f"ok: {counts}, watchlist: {len(w.models)} models, {len(w.presets)} presets")
    return 0


def fetch_source(args) -> int:
    sources, errors = load_sources(args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if args.all:
        targets = [s for s in sources if s.enabled]
    else:
        by_id = {s.id: s for s in sources}
        source = by_id.get(args.source)
        if source is None:
            known = ", ".join(sorted(by_id)) or "none"
            print(f"unknown source '{args.source}'; known: {known}", file=sys.stderr)
            return 1
        if not source.enabled:
            print(f"{source.id} is disabled in {args.sources}", file=sys.stderr)
            return 1
        targets = [source]

    failed = 0
    for source in targets:
        try:
            fetched = fetch(source)
        except FetchError as e:  # report and carry on with the other sources
            print(e, file=sys.stderr)
            failed += 1
            continue
        path = save_snapshot(fetched, root=args.snapshots)
        size = len(fetched.content) / 1e6
        print(
            f"{source.id}: {fetched.status}, {size:.1f} MB, "
            f"sha256 {fetched.content_hash[:8]}… -> {path}"
        )
    if args.all:
        print(f"{len(targets) - failed} fetched, {failed} failed")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="landscape")
    commands = parser.add_subparsers(dest="command", required=True)

    v = commands.add_parser("validate", help="check the curated files in data/")
    v.add_argument("--data", type=Path, default=Path("data"))
    v.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    v.set_defaults(run=validate)

    f = commands.add_parser("fetch", help="fetch sources into snapshots/")
    f.add_argument("source", nargs="?", help="a source id from sources.yaml")
    f.add_argument("--all", action="store_true", help="every enabled source")
    f.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    f.add_argument("--snapshots", type=Path, default=Path("snapshots"))
    f.set_defaults(run=fetch_source)

    args = parser.parse_args(argv)
    if args.command == "fetch" and bool(args.source) == args.all:
        parser.error("fetch: give one source id or --all")
    return args.run(args)
