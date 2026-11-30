"""landscape publish (P8.2), against a throwaway repo with a local bare origin."""

import subprocess
from pathlib import Path

import pytest

from landscape.publish import (
    NOTIFY_PATH,
    PublishError,
    preflight,
    run,
    summarise,
    summary_lines,
)

DATA = Path("data").resolve()
SOURCES = Path("sources.yaml").resolve()


def sh(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture(autouse=True)
def plain_git(monkeypatch):
    # Inside the pre-commit hook git exports these; they would point the test repos
    # at this repo's index.
    for var in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_PREFIX"):
        monkeypatch.delenv(var, raising=False)


@pytest.fixture
def repo(tmp_path):
    origin = tmp_path / "origin.git"
    sh(tmp_path, "init", "--quiet", "--bare", str(origin))
    r = tmp_path / "repo"
    r.mkdir()
    sh(r, "init", "--quiet", "-b", "main")
    for key, value in (
        ("user.name", "Test"),
        ("user.email", "test@example.org"),
        ("commit.gpgsign", "false"),
    ):
        sh(r, "config", key, value)
    (r / "README.md").write_text("test\n")
    sh(r, "add", "README.md")
    sh(r, "commit", "--quiet", "-m", "start")
    sh(r, "checkout", "--quiet", "--orphan", "published")
    sh(r, "rm", "--quiet", "-rf", ".")
    (r / "index.html").write_text("old build\n")
    sh(r, "add", "index.html")
    sh(r, "commit", "--quiet", "-m", "Built page from main 0000000")
    sh(r, "checkout", "--quiet", "main")
    sh(r, "remote", "add", "origin", str(origin))
    sh(r, "push", "--quiet", "origin", "main", "published")
    return r


def publish(repo: Path, answer: str = "y", dry_run: bool = False):
    said: list[str] = []
    code = run(
        repo,
        DATA,
        SOURCES,
        repo / "site",
        None,
        repo / "runs.log",
        dry_run=dry_run,
        sign=False,
        ask=lambda _: answer,
        say=said.append,
    )
    return code, "\n".join(said)


def test_preflight_refuses_uncommitted_page_inputs(repo):
    (repo / "data").mkdir()
    (repo / "data" / "results.jsonl").write_text("{}\n")
    with pytest.raises(PublishError, match="uncommitted"):
        preflight(repo)


def test_preflight_refuses_other_branch(repo):
    sh(repo, "checkout", "--quiet", "-b", "work")
    with pytest.raises(PublishError, match="publish from main"):
        preflight(repo)


def test_summary_lists_added_and_removed_rows():
    row = {
        "model_id": "m",
        "scaffold_id": "s",
        "benchmark_id": "b",
        "split": "all",
        "metric": "x",
        "score": 1.0,
        "source_url": "u",
    }
    old = {"results": [row], "meta": {"as_of": "2026-11-01"}}
    new = {"results": [{**row, "score": 2.0}], "meta": {"as_of": "2026-11-02"}}
    s = summarise(old, new)
    assert s["added"] == ["m · s · b all · 2.0"]
    assert s["removed"] == ["m · s · b all · 1.0"]
    # two settings with the same score are two results (Opus 4.5 on the system card)
    pair = [{**row, "effort": "64k thinking"}, {**row, "effort": "no thinking"}]
    s = summarise(old, {"results": [row, *pair], "meta": {}})
    assert s["results"] == (1, 3) and len(s["added"]) == 2 and not s["removed"]
    s = summarise({"results": [row, row]}, {"results": [row], "meta": {}})
    assert s["results"] == (2, 1) and s["removed"] == ["m · s · b all · 1.0"]
    assert summary_lines(summarise(old, new))[:2] == [
        "results: 1 -> 1",
        "data as of: 2026-11-01 -> 2026-11-02",
    ]


def test_dry_run_and_no_change_nothing(repo):
    before = sh(repo, "rev-parse", "published")
    code, out = publish(repo, dry_run=True)
    assert code == 0 and "Dry run" in out and "results: 0 ->" in out
    code, out = publish(repo, answer="n")
    assert code == 0 and "Not published" in out
    assert sh(repo, "rev-parse", "published") == before
    assert sh(repo, "rev-parse", "origin/published") == before
    assert not (repo / "runs.log").exists()
    assert "published" not in sh(repo, "worktree", "list")  # temp checkout removed


def test_publish_commits_the_build_and_pushes_both_branches(repo):
    code, out = publish(repo)
    assert code == 0, out
    main_sha = sh(repo, "rev-parse", "--short", "main")
    assert sh(repo, "log", "-1", "--format=%s", "published") == (
        f"Built page from main {main_sha}"
    )
    tree = set(sh(repo, "ls-tree", "-r", "--name-only", "published").splitlines())
    site = {str(p.relative_to(repo / "site")) for p in (repo / "site").rglob("*")}
    site = {p for p in site if (repo / "site" / p).is_file()}
    assert tree == site | {str(NOTIFY_PATH)}  # the old index.html content is replaced
    assert "index.html" in tree and "old build" not in sh(
        repo, "show", "published:index.html"
    )
    origin = repo.parent / "origin.git"
    for branch in ("main", "published"):
        assert sh(origin, "rev-parse", branch) == sh(repo, "rev-parse", branch)
    assert "publish · main" in (repo / "runs.log").read_text()
    code, out = publish(repo)  # same build again
    assert code == 0 and "already matches" in out
