import argparse
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from landscape import runlog
from landscape.accept import (
    AcceptError,
    accept,
    parse_ticks,
    remember_rejections,
    select,
)
from landscape.build import build
from landscape.conflicts import corroborated, find_conflicts
from landscape.diff import (
    build_report,
    collect,
    load_candidates,
    load_rejected,
    load_unresolved,
    split_watched,
)
from landscape.discover import add_to_inbox, load_seen, new_items, recent, save_seen
from landscape.fetch import FetchError, fetch, latest_meta, save_snapshot
from landscape.parse import (
    PARSERS,
    drop_unresolved,
    parse_source,
    update_unresolved,
    write_candidates,
    write_facts,
)
from landscape.parse.pricing import is_metadata_source
from landscape.schema import load_and_validate, load_sources


def _stats(args) -> dict:
    """The run's stats (P6.2), filled when `landscape update` passes one."""
    stats = getattr(args, "stats", None)
    if stats is None:
        return {"failures": []}
    stats.setdefault("failures", [])
    return stats


def _why(e: Exception) -> str:
    return str(e).rsplit(": ", 1)[-1]


def validate(args) -> int:
    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    w = data["watchlist"]
    counts = ", ".join(f"{len(v)} {k}" for k, v in data.items() if isinstance(v, list))
    print(f"ok: {counts}, watchlist: {len(w.models)} models, {len(w.presets)} presets")
    print(
        f"conflicts: {len(find_conflicts(data['results']))} (see `landscape conflicts`)"
    )
    if idle := models_without_results(data):
        # every model comes from a benchmark, so one with no result is waiting for review
        # (CHANGES.md) or for a held harness name (unresolved.yaml); a warning, not an error
        print(f"models without results: {len(idle)} ({', '.join(idle)})")
    if unread := unparsed_sources(data):
        print(f"sources with no parser, so never read: {', '.join(unread)}")
    return 0


def _enabled(data: dict) -> set[str]:
    return {s.id for s in data["sources"] if s.enabled}


def unparsed_sources(data: dict) -> list[str]:
    """Enabled result sources no parser reads: `parse` would skip them without a word."""
    return sorted(
        s.id
        for s in data.get("sources", [])
        if s.enabled and s.numbers and s.kind != "feed" and not _parseable(s)
    )


def models_without_results(data: dict) -> list[str]:
    scored = {r.model_id for r in data["results"]}
    return sorted(m.id for m in data["models"] if m.id not in scored)


def _row(r) -> str:
    when = f"{r.reported_by}, {r.source_type}, {r.date_reported}"
    return f"{r.score:g} ({when}) {r.source_url}"


def conflicts(args) -> int:
    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    results = data["results"]
    if args.benchmark:
        results = [r for r in results if r.benchmark_id == args.benchmark]
    found = find_conflicts(results)
    for c in found:
        r = c.canonical
        system = " · ".join(filter(None, [r.model_id, r.effort, r.scaffold_id]))
        setting = " ".join(filter(None, [r.benchmark_id, r.benchmark_version, r.split]))
        print(f"{system} on {setting} ({r.metric}): gap {c.gap:g} points")
        print(f"  canonical: {_row(r)}")
        for o in c.others:
            print(f"  also:      {_row(o)}")
    agree = len(corroborated(results))
    print(f"{len(found)} conflicts, {agree} corroborated")
    return 0


def fetch_source(args) -> int:
    sources, errors = load_sources(args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if args.all:
        targets = [s for s in sources if s.enabled and s.numbers and s.kind != "feed"]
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
        if source.kind == "feed":
            print(f"{source.id} is a feed; use `landscape discover`", file=sys.stderr)
            return 1
        if not source.numbers:
            print(
                f"{source.id} is linked only (its terms do not allow reusing its numbers)",
                file=sys.stderr,
            )
            return 1
        targets = [source]

    stats = _stats(args)
    fetched_n = unchanged_n = failed = 0
    for source in targets:
        try:
            fetched = fetch(source, latest_meta(args.snapshots, source.id))
        # P6.3: any failure in one source is reported; the old snapshot stays
        except Exception as e:  # noqa: BLE001
            print(
                f"{source.id}: {e}" if not isinstance(e, FetchError) else e,
                file=sys.stderr,
            )
            stats["failures"].append(f"fetch {source.id} ({_why(e)})")
            failed += 1
            continue
        path = save_snapshot(fetched, root=args.snapshots)
        if fetched.unchanged:
            unchanged_n += 1
            print(f"{source.id}: unchanged ({fetched.unchanged})")
            continue
        fetched_n += 1
        print(
            f"{source.id}: fetched, {fetched.status}, {_size(fetched.content)}, "
            f"sha256 {fetched.content_hash[:8]}… -> {path}"
        )
    stats |= {"fetched": fetched_n, "unchanged": unchanged_n, "fetch_failed": failed}
    if args.all:
        print(f"{fetched_n} fetched, {unchanged_n} unchanged, {failed} failed")
    return 1 if failed else 0


def discover(args) -> int:
    sources, errors = load_sources(args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    stats = _stats(args)
    seen = load_seen(args.state)
    found, failed = {}, 0
    for source in [s for s in sources if s.enabled and s.kind == "feed"]:
        try:
            items, all_ids = new_items(source, set(seen.get(source.id, [])))
        except FetchError as e:  # report and carry on with the other feeds
            print(e, file=sys.stderr)
            stats["failures"].append(f"discover {source.id} ({_why(e)})")
            failed += 1
            continue
        if source.id not in seen:  # first run for this feed: only recent items
            since = date.today() - timedelta(days=args.first_run_days)
            items = recent(items, since.isoformat())
        found[source.id] = items
        seen[source.id] = sorted(set(seen.get(source.id, [])) | set(all_ids))
        for item in items:
            print(f"{source.id}: {item.date} {item.title}\n    {item.link}")
    save_seen(args.state, seen)
    total = sum(len(v) for v in found.values())
    stats["feeds_new"] = total
    if total:  # a run with nothing new leaves the inbox untouched
        add_to_inbox(args.out, date.today().isoformat(), found)
    print(f"{total} new, {failed} feeds failed -> {args.out}")
    return 1 if failed else 0


def _parseable(source) -> bool:
    return (
        source.id in PARSERS
        or source.method == "llm-extract"
        or is_metadata_source(source)
    )


def _layout_changed(path: Path, n: int, source_id: str, stats: dict) -> bool:
    """P6.3: 0 rows where there were some means the page layout probably
    changed: keep the previous candidates. A drop by more than half is only a
    warning, since a board can shrink for real."""
    had = len(path.read_text().splitlines()) if path.exists() else 0
    if had and not n:
        why = f"0 rows, had {had}: layout may have changed; previous candidates kept"
        print(f"{source_id}: {why}", file=sys.stderr)
        stats["failures"].append(f"parse {source_id} ({why})")
        return True
    if had and n < had / 2:
        why = f"warning: {n} rows, had {had}"
        print(f"{source_id}: {why}", file=sys.stderr)
        stats["failures"].append(f"parse {source_id} ({why})")
    return False


def parse(args) -> int:
    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    by_id = {s.id: s for s in data["sources"]}
    if args.all:
        drop_unresolved(args.unresolved, _enabled(data))
        targets = [
            s for s in data["sources"] if s.enabled and s.numbers and _parseable(s)
        ]
    elif args.source in by_id and _parseable(by_id[args.source]):
        targets = [by_id[args.source]]
    else:
        print(
            f"no parser for '{args.source}'; parsers: {', '.join(PARSERS)}",
            file=sys.stderr,
        )
        return 1
    stats = _stats(args)
    held_names = stats.setdefault("held", set())
    today = date.today().isoformat()
    bad = 0
    for source in targets:
        try:
            parsed = parse_source(source, data, args.snapshots, args.engine)
        # P6.3: skip a failing parser; its candidates stay as they were
        except Exception as e:  # noqa: BLE001
            why = f"{type(e).__name__}: {e}".splitlines()[0][:120]
            print(f"{source.id}: parser failed, skipped ({why})", file=sys.stderr)
            stats["failures"].append(f"parse {source.id} ({why})")
            bad += 1
            continue
        if parsed is None:
            print(f"{source.id}: no snapshot yet (run `landscape fetch {source.id}`)")
            continue
        if is_metadata_source(source):
            path = args.candidates / f"{source.id}.access.jsonl"
            if _layout_changed(path, len(parsed.facts), source.id, stats):
                bad += 1
                continue
            write_facts(path, parsed.facts)
            print(
                f"{source.id}: {len(parsed.facts)} facts, {parsed.skipped} for "
                f"untracked models skipped, {len(parsed.invalid)} invalid"
            )
            for problem in parsed.invalid:
                print(f"  invalid: {problem}", file=sys.stderr)
            for f in parsed.facts:
                print(
                    f'  {f["model_id"]} {f["field"]} {f["value"]} | "{f["source_quote"]}"'
                )
            continue
        path = args.candidates / f"{source.id}.jsonl"
        if _layout_changed(path, len(parsed.candidates), source.id, stats):
            bad += 1
            continue
        write_candidates(path, parsed.candidates)
        update_unresolved(args.unresolved, source.id, parsed.held, today)
        held = sum(parsed.held.values())
        held_names.update(parsed.held)
        print(
            f"{source.id}: {len(parsed.candidates)} candidates, {held} held "
            f"({len(parsed.held)} unknown names), {len(parsed.invalid)} invalid"
        )
        for problem in parsed.invalid:
            print(f"  invalid: {problem}", file=sys.stderr)
        for row in parsed.candidates:
            if row.source_quote:  # extracted rows: show the evidence for review
                print(
                    f"  {row.score:g} | {row.model_id} | {row.benchmark_id}"
                    f' | "{row.source_quote}"'
                )
        n_bad = sum(not p.startswith("unverified") for p in parsed.invalid)
        if n_bad:
            stats["failures"].append(f"parse {source.id} ({n_bad} invalid rows)")
        bad += n_bad
    return 1 if bad else 0


def diff(args) -> int:
    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    candidates, facts = load_candidates(args.candidates, _enabled(data))
    report, counts = build_report(
        data,
        candidates,
        facts,
        load_unresolved(args.unresolved),
        args.snapshots,
        date.today().isoformat(),
        load_rejected(args.rejected),
    )
    args.out.write_text(report)
    _stats(args)["report"] = counts
    summary = ", ".join(f"{n} {k.replace('_', ' ')}" for k, n in counts.items())
    print(f"{summary or 'no changes'} -> {args.out}")
    return 0


def accept_changes(args) -> int:
    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    ticks = parse_ticks(args.changes.read_text())
    candidates, facts = load_candidates(args.candidates, _enabled(data))
    try:
        lines = select(data, candidates, facts, ticks, load_rejected(args.rejected))
        new = accept(args.data, lines, dry_run=args.dry_run)
    except AcceptError as e:
        print(f"nothing written: {e}", file=sys.stderr)
        return 1
    if not args.dry_run:
        line = runlog.accept_line(
            {
                "accepted": len(lines),
                "rejected": len(ticks.rejected),
                "files": sorted(new),
            }
        )
        runlog.append(args.log, line)
    verb = "would accept" if args.dry_run else "accepted"
    for line in lines:
        print(f"{verb}: {line.text}")
    files = ", ".join(sorted(new)) or "no data files"
    print(f"{len(lines)} lines {verb} -> {files}")
    if ticks.rejected and not args.dry_run:
        n = remember_rejections(args.rejected, ticks.rejected)
        print(f"{n} rejected ids added to {args.rejected}")
    elif ticks.rejected:
        print(f"would reject {len(ticks.rejected)} ids")
    if not args.dry_run and new:
        subprocess.run(["git", "diff", "--stat", "--", str(args.data)], check=False)
    return 0


def build_site(args) -> int:
    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    files = build(data, args.out, lectures=args.lectures)
    for name, size in files.items():
        print(f"  {name}  {_size_n(size)}")
    print(f"built {args.out}/ ({len(files)} files); open {args.out}/index.html")
    return 0


def publish_site(args) -> int:
    from landscape.publish import PublishError, run

    try:
        return run(
            Path.cwd(),  # paths are relative to the repo root, as for every command
            args.data,
            args.sources,
            args.out,
            args.lectures,
            args.log,
            dry_run=args.dry_run,
        )
    except PublishError as e:
        print(f"publish stopped: {e}", file=sys.stderr)
        return 1


def admit_names(args) -> int:
    import yaml

    from landscape.admit import AdmitError, apply, draft, write_draft

    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if args.apply:
        review = yaml.safe_load(args.apply.read_text()) or []
        try:
            new = apply(args.data, review, dry_run=args.dry_run)
        except AdmitError as e:
            print(f"nothing written: {e}", file=sys.stderr)
            return 1
        n = sum(1 for e in review if e.get("approve") is True)
        verb = "would admit" if args.dry_run else "admitted"
        print(f"{n} entries {verb} -> {', '.join(sorted(new)) or 'no data files'}")
        if new and not args.dry_run:
            subprocess.run(["git", "diff", "--stat", "--", str(args.data)], check=False)
            print(
                "Next: `landscape update --skip-fetch` turns their held rows into candidates."
            )
        return 0
    kinds = (args.kind,) if args.kind else ("model", "scaffold")
    held = (
        yaml.safe_load(args.unresolved.read_text()) or []
        if args.unresolved.exists()
        else []
    )
    entries, never = draft(data, held, kinds, args.min_rows, args.limit)
    write_draft(args.out, entries, never)
    for e in entries:
        flag = f"  [{e['note']}]" if e["note"] else ""
        print(
            f"{e['rows']:4} rows  {e['kind']:8} {e['id']}  ({', '.join(e['aliases'])}){flag}"
        )
    print(f"{len(entries)} proposed, {len(never)} never admitted -> {args.out}")
    return 0


def snapshot_week(args) -> int:
    from landscape.snapshot import SnapshotError, snapshot

    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    try:
        out = snapshot(data, args.week, args.lectures, force=args.force)
    except SnapshotError as e:
        print(f"nothing written: {e}", file=sys.stderr)
        return 1
    print(f"frozen copy for {args.week} -> {out}/index.html")
    print("Commit it, then `landscape build` publishes it under site/lectures/.")
    return 0


def links(args) -> int:
    from landscape.links import check, panel_links

    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    where = panel_links(data)
    failed = check(where)
    for url, code in failed.items():
        print(f"  {code}  {url}  ({', '.join(where[url])})")
    print(f"links: {len(where) - len(failed)} of {len(where)} working")
    return 1 if failed else 0


def pending_ticks(args) -> list[str]:
    """Ticked CHANGES.md ids that `landscape accept` would still act on."""
    if not args.changes.exists():
        return []
    ticks = parse_ticks(args.changes.read_text())
    if not (ticks.accepted or ticks.rejected or ticks.all_others):
        return []
    data, errors = load_and_validate(args.data, args.sources)
    if errors:
        return []  # validation errors are reported by the stages themselves
    candidates, facts = load_candidates(args.candidates, _enabled(data))
    rejected_before = load_rejected(args.rejected)
    lines, _, _ = collect(data, candidates, facts)
    in_report = {x.id for x in lines if x.key}
    pending = (ticks.accepted | (ticks.rejected - rejected_before)) & in_report
    if ticks.all_others:
        visible, _, _ = collect(data, candidates, facts, rejected_before)
        _, rest = split_watched(data, visible)
        if any(x.key for x in rest):
            pending.add("all-others")
    return sorted(pending)


def update(args) -> int:
    """P6.1: discover -> fetch -> parse (incl. LLM extraction) -> diff; stop at
    CHANGES.md. Never accepts or builds: merging stays Fred's call."""
    pending = [] if args.force else pending_ticks(args)
    fetching = not args.skip_fetch
    if pending:
        stopped = {"stopped": f"{len(pending)} ticks not applied"}
        runlog.append(args.log, runlog.update_line(stopped, fetching))
        print(
            f"{args.changes} has {len(pending)} ticked lines not yet applied "
            f"({', '.join(pending)}). Run `landscape accept` or clear the ticks "
            "first, or pass --force to overwrite the report.",
            file=sys.stderr,
        )
        return 1
    common = {"sources": args.sources, "snapshots": args.snapshots}
    stages = [
        (
            "discover",
            discover,
            {
                "sources": args.sources,
                "state": args.state,
                "out": args.inbox,
                "first_run_days": 60,
            },
        ),
        ("fetch", fetch_source, common | {"source": None, "all": True}),
        (
            "parse",
            parse,
            common
            | {
                "source": None,
                "all": True,
                "data": args.data,
                "candidates": args.candidates,
                "unresolved": args.unresolved,
                "engine": args.engine,
            },
        ),
        (
            "diff",
            diff,
            common
            | {
                "data": args.data,
                "candidates": args.candidates,
                "unresolved": args.unresolved,
                "out": args.changes,
                "rejected": args.rejected,
            },
        ),
    ]
    if args.skip_fetch:
        stages = [s for s in stages if s[0] not in ("discover", "fetch")]
    failed, stats = [], {"failures": []}
    for name, run, values in stages:
        print(f"== {name}")
        before = len(stats["failures"])
        if run(argparse.Namespace(**values, stats=stats)) != 0:  # report, carry on
            failed.append(name)
            if len(stats["failures"]) == before:
                stats["failures"].append(f"{name} failed")
    stats["held_names"] = len(stats.pop("held", ()))
    if stats["failures"] and "diff" not in failed and args.changes.exists():
        problems = "".join(f"- {f}\n" for f in stats["failures"])
        with args.changes.open("a") as f:  # information only, never tickable
            f.write(f"\n## Problems in this run\n\n{problems}")
    logged = runlog.append(args.log, runlog.update_line(stats, fetching))
    print(f"logged to {args.log}: {logged.strip()}")
    print(
        f"== update done{': problems in ' + ', '.join(failed) if failed else ''}\n"
        f"Review {args.changes}, then run `landscape accept --dry-run`, "
        "`landscape accept` and `landscape build`."
    )
    return 1 if failed else 0


def _size_n(n: int) -> str:
    return f"{n / 1e3:.0f} KB" if n >= 1e3 else f"{n} B"


def _size(content: bytes) -> str:
    n = len(content)
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{n / 1e3:.0f} KB"


def reference_docs(args) -> int:
    from landscape.reference import render

    text = render()
    if args.check:
        if args.out.exists() and args.out.read_text(encoding="utf-8") == text:
            print(f"{args.out} matches the schema")
            return 0
        print(f"{args.out} is out of date; run `landscape reference`", file=sys.stderr)
        return 1
    args.out.write_text(text, encoding="utf-8")
    print(f"wrote {args.out}")
    return 0


def locate_rows(args) -> int:
    from landscape.locate import locate, write

    data, errors = load_and_validate(args.data, args.sources)
    other = [e for e in errors if "locator: missing" not in e]
    if other:
        print("\n".join(other), file=sys.stderr)
        return 1
    filled, missing = locate(data, args.snapshots)
    print(f"{len(filled)} rows located, {len(missing)} without a match")
    for r in missing:
        print(
            f"  no match: {r.model_id} · {r.benchmark_id} {r.split or ''} · {r.score} · {r.source_url}"
        )
    if args.write and filled:
        write(args.data, data, filled)
        print(f"wrote {args.data / 'results.jsonl'}")
    return 0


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

    d = commands.add_parser("discover", help="list new items from the feeds")
    d.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    d.add_argument("--state", type=Path, default=Path("discovery/seen.json"))
    d.add_argument("--out", type=Path, default=Path("discovery/to-look-at.md"))
    d.add_argument(
        "--first-run-days", type=int, default=60, help="a new feed lists this far back"
    )
    d.set_defaults(run=discover)

    c = commands.add_parser(
        "conflicts", help="sources that disagree, with the canonical row (D17)"
    )
    c.add_argument("--benchmark", help="only this benchmark id")
    c.add_argument("--data", type=Path, default=Path("data"))
    c.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    c.set_defaults(run=conflicts)

    di = commands.add_parser("diff", help="candidates vs data/ -> CHANGES.md")
    di.add_argument("--data", type=Path, default=Path("data"))
    di.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    di.add_argument("--candidates", type=Path, default=Path("candidates"))
    di.add_argument("--unresolved", type=Path, default=Path("unresolved.yaml"))
    di.add_argument("--snapshots", type=Path, default=Path("snapshots"))
    di.add_argument("--out", type=Path, default=Path("CHANGES.md"))
    di.add_argument("--rejected", type=Path, default=Path("review/rejected.txt"))
    di.set_defaults(run=diff)

    b = commands.add_parser("build", help="data/ -> site/ (static page, no server)")
    b.add_argument("--data", type=Path, default=Path("data"))
    b.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    b.add_argument("--out", type=Path, default=Path("site"))
    b.add_argument("--lectures", type=Path, default=Path("lectures"))
    b.set_defaults(run=build_site)

    pb = commands.add_parser(
        "publish",
        help="validate, build, show changes, ask, push to the live page (P8.2)",
    )
    pb.add_argument("--dry-run", action="store_true", help="show, commit nothing")
    pb.add_argument("--data", type=Path, default=Path("data"))
    pb.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    pb.add_argument("--out", type=Path, default=Path("site"))
    pb.add_argument("--lectures", type=Path, default=Path("lectures"))
    pb.add_argument("--log", type=Path, default=Path("runs.log"))
    pb.set_defaults(run=publish_site)

    ad = commands.add_parser(
        "admit", help="held model/scaffold names -> reviewed data/ entities (P6.6)"
    )
    mode = ad.add_mutually_exclusive_group(required=True)
    mode.add_argument("--draft", action="store_true", help="write the review file")
    mode.add_argument("--apply", type=Path, help="merge approved entries from FILE")
    ad.add_argument("--kind", choices=["model", "scaffold"])
    ad.add_argument("--min-rows", type=int, default=1)
    ad.add_argument("--limit", type=int)
    ad.add_argument(
        "--dry-run", action="store_true", help="with --apply: write nothing"
    )
    ad.add_argument("--out", type=Path, default=Path("review/admit.yaml"))
    ad.add_argument("--data", type=Path, default=Path("data"))
    ad.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    ad.add_argument("--unresolved", type=Path, default=Path("unresolved.yaml"))
    ad.set_defaults(run=admit_names)

    sn = commands.add_parser(
        "snapshot", help="frozen, dated copy of the page for a course week (P7.4)"
    )
    sn.add_argument("week", help="ISO week, e.g. 2027-W06")
    sn.add_argument("--force", action="store_true", help="replace an existing week")
    sn.add_argument("--data", type=Path, default=Path("data"))
    sn.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    sn.add_argument("--lectures", type=Path, default=Path("lectures"))
    sn.set_defaults(run=snapshot_week)

    rd = commands.add_parser(
        "reference", help="write docs/data-model.md from the schema (P9.3)"
    )
    rd.add_argument("--check", action="store_true", help="compare only, write nothing")
    rd.add_argument("--out", type=Path, default=Path("docs/data-model.md"))
    rd.set_defaults(run=reference_docs)

    li = commands.add_parser("links", help="check every next-steps link (network)")
    li.add_argument("--data", type=Path, default=Path("data"))
    li.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    li.set_defaults(run=links)

    lo = commands.add_parser(
        "locate",
        help="give every result row a locator from the saved snapshots (P7c.2)",
    )
    lo.add_argument("--write", action="store_true", help="write data/results.jsonl")
    lo.add_argument("--data", type=Path, default=Path("data"))
    lo.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    lo.add_argument("--snapshots", type=Path, default=Path("snapshots"))
    lo.set_defaults(run=locate_rows)

    ac = commands.add_parser("accept", help="merge ticked CHANGES.md lines into data/")
    ac.add_argument("--dry-run", action="store_true", help="show, write nothing")
    ac.add_argument("--changes", type=Path, default=Path("CHANGES.md"))
    ac.add_argument("--data", type=Path, default=Path("data"))
    ac.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    ac.add_argument("--candidates", type=Path, default=Path("candidates"))
    ac.add_argument("--rejected", type=Path, default=Path("review/rejected.txt"))
    ac.add_argument("--log", type=Path, default=Path("runs.log"))
    ac.set_defaults(run=accept_changes)

    pa = commands.add_parser(
        "parse", help="snapshots -> candidate rows + unresolved names"
    )
    pa.add_argument("source", nargs="?", help="a source id with a parser")
    pa.add_argument(
        "--all", action="store_true", help="every enabled source with a parser"
    )
    pa.add_argument("--data", type=Path, default=Path("data"))
    pa.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    pa.add_argument("--snapshots", type=Path, default=Path("snapshots"))
    pa.add_argument("--candidates", type=Path, default=Path("candidates"))
    pa.add_argument("--unresolved", type=Path, default=Path("unresolved.yaml"))
    pa.add_argument(
        "--engine",
        choices=["claude", "ollama"],
        default="claude",
        help="for llm-extract (D9)",
    )
    pa.set_defaults(run=parse)

    up = commands.add_parser(
        "update", help="discover, fetch, parse and diff; stops at CHANGES.md (P6.1)"
    )
    up.add_argument(
        "--engine", choices=["claude", "ollama"], default="claude", help="D9"
    )
    up.add_argument(
        "--skip-fetch", action="store_true", help="re-parse the snapshots you have"
    )
    up.add_argument(
        "--force", action="store_true", help="overwrite a report with pending ticks"
    )
    up.add_argument("--data", type=Path, default=Path("data"))
    up.add_argument("--sources", type=Path, default=Path("sources.yaml"))
    up.add_argument("--snapshots", type=Path, default=Path("snapshots"))
    up.add_argument("--candidates", type=Path, default=Path("candidates"))
    up.add_argument("--unresolved", type=Path, default=Path("unresolved.yaml"))
    up.add_argument("--changes", type=Path, default=Path("CHANGES.md"))
    up.add_argument("--rejected", type=Path, default=Path("review/rejected.txt"))
    up.add_argument("--state", type=Path, default=Path("discovery/seen.json"))
    up.add_argument("--inbox", type=Path, default=Path("discovery/to-look-at.md"))
    up.add_argument("--log", type=Path, default=Path("runs.log"))
    up.set_defaults(run=update)

    args = parser.parse_args(argv)
    if args.command in ("fetch", "parse") and bool(args.source) == args.all:
        parser.error(f"{args.command}: give one source id or --all")
    return args.run(args)
