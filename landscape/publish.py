"""`landscape publish` (P8.2): put a checked build on the live page.

The live page (D10) is the `published` branch: an orphan branch holding only the
built site/, which the res hub copies to https://fredblain.github.io/res/benchlens/.
publish validates, builds, shows what will change against the current `published`,
asks, then makes one signed commit on `published` and pushes it together with
`main` (atomic). Nothing is committed or pushed without a "y".
"""

import json
import shutil
import subprocess
import tempfile
from collections import Counter
from collections.abc import Callable
from pathlib import Path

from landscape import runlog
from landscape.build import build
from landscape.schema import load_and_validate

BRANCH = "published"
MAIN = "main"
REMOTE = "origin"
NOTIFY = Path(__file__).with_name("publish_notify.yml")
NOTIFY_PATH = Path(".github/workflows/notify.yml")
TRACKED = (
    "data",
    "landscape",
    "sources.yaml",
    "lectures",
)  # what the page is built from
LIVE_URL = "https://fredblain.github.io/res/benchlens/"
HUB_ACTIONS = "https://github.com/fredblain/res/actions"
SHOW = 20  # added / removed results listed before "and N more"


class PublishError(Exception):
    pass


def git(repo: Path, *args: str, check: bool = True) -> str:
    done = subprocess.run(
        ["git", *args], cwd=repo, capture_output=True, text=True, check=False
    )
    if check and done.returncode:
        raise PublishError(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout.strip()


def _has_ref(repo: Path, ref: str) -> bool:
    return bool(git(repo, "rev-parse", "--verify", "--quiet", ref, check=False))


def preflight(repo: Path, fetch: bool = True) -> None:
    """Stop unless the page can be built from a commit on main and pushed cleanly."""
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    if branch != MAIN:
        raise PublishError(f"on branch {branch}; publish from {MAIN}")
    dirty = git(repo, "status", "--porcelain", "--", *TRACKED)
    if dirty:
        raise PublishError(
            "uncommitted changes the page is built from; commit them first:\n" + dirty
        )
    if not git(repo, "remote", "get-url", REMOTE, check=False):
        raise PublishError(f"no remote '{REMOTE}'")
    if not _has_ref(repo, f"refs/heads/{BRANCH}"):
        raise PublishError(f"no local '{BRANCH}' branch")
    if fetch:
        git(repo, "fetch", "--quiet", REMOTE)
    for local in (MAIN, BRANCH):
        remote = f"refs/remotes/{REMOTE}/{local}"
        if _has_ref(repo, remote):
            behind = git(repo, "rev-list", "--count", f"{local}..{remote}")
            if behind != "0":
                raise PublishError(
                    f"'{local}' is {behind} commit(s) behind {REMOTE}/{local}; pull first"
                )


def live_data(repo: Path) -> dict | None:
    """data.json as on the `published` branch, or None if it has none."""
    text = git(repo, "show", f"{BRANCH}:data.json", check=False)
    return json.loads(text) if text else None


KEY = (
    "model_id",
    "effort",
    "scaffold_id",
    "benchmark_id",
    "benchmark_version",
    "split",
    "metric",
    "score",
    "source_url",
    "date_reported",
)


def _key(r: dict) -> tuple:
    return tuple(r.get(k) for k in KEY)


def _label(r: dict) -> str:
    bench = " ".join(str(x) for x in (r["benchmark_id"], r.get("split")) if x)
    system = r.get("system") or f"{r['model_id']} · {r.get('scaffold_id') or '-'}"
    return f"{system} · {bench} · {r['score']}"


def summarise(old: dict | None, new: dict) -> dict:
    """Result rows added and removed, and the as-of date, from old to new data.json.

    Rows are compared as a multiset on KEY, so two rows alike on KEY still count twice.
    """
    rows_before = (old or {}).get("results", [])
    before = Counter(map(_key, rows_before))
    after = Counter(map(_key, new["results"]))
    label = {_key(r): _label(r) for r in [*rows_before, *new["results"]]}
    return {
        "results": (len(rows_before), len(new["results"])),
        "added": sorted(label[k] for k in (after - before).elements()),
        "removed": sorted(label[k] for k in (before - after).elements()),
        "as_of": ((old or {}).get("meta", {}).get("as_of"), new["meta"].get("as_of")),
    }


def summary_lines(s: dict) -> list[str]:
    (n0, n1), (d0, d1) = s["results"], s["as_of"]
    lines = [f"results: {n0} -> {n1}", f"data as of: {d0} -> {d1}"]
    for word, rows in (("added", s["added"]), ("removed", s["removed"])):
        if rows:
            lines.append(f"{word} ({len(rows)}):")
            lines += [
                f"  + {r}" if word == "added" else f"  - {r}" for r in rows[:SHOW]
            ]
            if len(rows) > SHOW:
                lines.append(f"  and {len(rows) - SHOW} more")
    return lines


def prepare(repo: Path, site: Path, work: Path) -> Path:
    """Check out `published` in work/ and stage site/ (plus notify.yml) as its whole tree."""
    tree = work / BRANCH
    git(repo, "worktree", "add", "--quiet", str(tree), BRANCH)
    for p in tree.iterdir():
        if p.name != ".git":
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    shutil.copytree(site, tree, dirs_exist_ok=True)
    (tree / NOTIFY_PATH).parent.mkdir(parents=True)
    shutil.copyfile(NOTIFY, tree / NOTIFY_PATH)
    git(tree, "add", "--all")
    return tree


def staged_stat(tree: Path) -> str:
    """git's file summary of the staged build against `published`; empty = no change."""
    return git(tree, "diff", "--cached", "--stat")


def commit(tree: Path, message: str, sign: bool = True) -> str:
    """Commit the staged build on `published`; with sign, refuse anything but a good signature."""
    git(tree, "commit", "--quiet", "-S" if sign else "--no-gpg-sign", "-m", message)
    if sign and git(tree, "log", "-1", "--format=%G?") != "G":
        git(tree, "reset", "--quiet", "--hard", "HEAD~1")
        raise PublishError("the build commit has no good signature; nothing published")
    return git(tree, "rev-parse", "--short", "HEAD")


def remove(repo: Path, tree: Path) -> None:
    git(repo, "worktree", "remove", "--force", str(tree), check=False)
    git(repo, "worktree", "prune", check=False)


def unpushed(repo: Path) -> list[str]:
    """main's commits that are not on the remote yet (they go up with the build)."""
    remote = f"refs/remotes/{REMOTE}/{MAIN}"
    span = f"{remote}..{MAIN}" if _has_ref(repo, remote) else MAIN
    out = git(repo, "log", "--oneline", span)
    return out.splitlines() if out else []


def push(repo: Path) -> None:
    git(repo, "push", "--atomic", "--quiet", REMOTE, MAIN, BRANCH)


def run(
    repo: Path,
    data_dir: Path,
    sources: Path,
    out: Path,
    lectures: Path | None,
    log: Path,
    dry_run: bool = False,
    sign: bool = True,
    fetch: bool = True,
    ask: Callable[[str], str] = input,
    say: Callable[[str], None] = print,
) -> int:
    preflight(repo, fetch=fetch)
    data, errors = load_and_validate(data_dir, sources)
    if errors:
        say("\n".join(errors))
        return 1
    build(data, out, lectures=lectures)
    summary = summarise(live_data(repo), json.loads((out / "data.json").read_text()))
    main_sha = git(repo, "rev-parse", "--short", MAIN)
    with tempfile.TemporaryDirectory(prefix="landscape-publish-") as tmp:
        tree = prepare(repo, out.resolve(), Path(tmp))
        try:
            stat = staged_stat(tree)
            if not stat:
                say("The live page already matches this build; nothing to publish.")
                return 0
            say(f"Changes to the live page ({BRANCH}, from main {main_sha}):")
            say(stat)
            for line in summary_lines(summary):
                say(line)
            ahead = unpushed(repo)
            if ahead:
                say(f"main commits pushed with it ({len(ahead)}):")
                for line in ahead:
                    say(f"  {line}")
            if dry_run:
                say("Dry run: nothing committed or pushed.")
                return 0
            if ask("Push to the live page? [y/N] ").strip().lower() not in ("y", "yes"):
                say("Not published; nothing committed or pushed.")
                return 0
            build_sha = commit(tree, f"Built page from main {main_sha}", sign=sign)
        finally:
            remove(repo, tree)
    try:
        push(repo)
    except PublishError as e:
        say(f"{e}\nThe build commit {build_sha} is on the local '{BRANCH}' branch.")
        say(f"Push it when ready: git push --atomic {REMOTE} {MAIN} {BRANCH}")
        return 1
    n = summary["results"][1]
    runlog.append(
        log, f"publish · main {main_sha} -> {BRANCH} {build_sha} · {n} results · pushed"
    )
    say(f"Pushed main {main_sha} and {BRANCH} {build_sha}.")
    say(f"The hub rebuilds in about a minute: {LIVE_URL}")
    say(f"(rebuild status: {HUB_ACTIONS})")
    return 0
