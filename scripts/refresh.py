"""Qualify a signed update of an approved task branch from current main."""

import difflib
import subprocess
from pathlib import Path
from typing import Literal

from pydantic import Field

from scripts.agent import git, snapshot
from scripts.research import Model, Text

MAX_REFRESH_ATTEMPTS = 3


class Refresh(Model):
    approved: Text
    base: Text
    # Exact files or trees which must remain byte-identical across bases.
    dependencies: list[Text] = Field(min_length=1)
    # Exhaustive classification of the remaining upstream delta.
    impact: dict[Text, Text] = Field(min_length=1)
    assessment: Text
    classification: Literal["unaffected"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def changes(left, right):
    raw = (
        subprocess.check_output(
            [
                "git",
                "--no-replace-objects",
                "diff",
                "--raw",
                "--no-abbrev",
                "--no-ext-diff",
                "--no-textconv",
                "--no-renames",
                "--ignore-submodules=none",
                "-z",
                left,
                right,
                "--",
            ]
        )
        .decode()
        .split("\0")
    )
    return dict(zip(raw[1::2], raw[:-1:2], strict=True))


def unchanged_append(path, old, new, approved, candidate):
    # Shared policy files may receive a separate appended decision. Require
    # the same suffix on both sides and no changes to any existing bytes.
    if path not in {"AGENTS.md", "CONTRIBUTING.md"}:
        return False
    contents = []
    for rev in (old, new, approved, candidate):
        entry = git("ls-tree", rev, "--", path)
        if not entry.startswith("100644 blob "):
            return False
        contents.append(
            subprocess.check_output(
                ["git", "--no-replace-objects", "cat-file", "blob", f"{rev}:{path}"]
            )
        )
    before, after, task, result = contents
    suffix = after[len(before) :]
    return (
        before.endswith(b"\n")
        and task.endswith(b"\n")
        and after.startswith(before)
        and suffix.startswith(b"\n## ")
        and result == task + suffix
    )


def control(path):
    return not path.startswith(("research/", "src/content/docs/"))


def control_diffs(refresh):
    # Input is cleared by snapshot for both sides. Include this only in the
    # bounded reviewer payload, never in the journal. New files are already
    # supplied in full, and deleted controls cannot qualify.
    result = {}
    for path in refresh["upstream_delta"]:
        if control(path) and git("ls-tree", refresh["old_base"], "--", path):
            old = snapshot(refresh["old_base"], [path])["files"][path]
            new = snapshot(refresh["base"], [path])["files"][path]
            result[path] = "".join(
                difflib.unified_diff(
                    old.splitlines(keepends=True),
                    new.splitlines(keepends=True),
                    fromfile="prior base",
                    tofile="current base",
                    n=3,
                )
            )
    return result


def verify_current(base):
    ref = "refs/heads/main"
    require(
        git("rev-parse", "--verify", "refs/remotes/origin/main^{commit}") == base,
        "refresh must target origin/main",
    )
    require(
        git("ls-remote", "--refs", "origin", ref).split() == [base, ref],
        "fetch current origin/main before refresh",
    )


def verify_refresh(history, prior, revision, plan, scope, base):
    require(
        prior and prior["disposition"] == "approved", "approved predecessor required"
    )
    require(
        sum("refresh" in a for a in history) < MAX_REFRESH_ATTEMPTS,
        "base refresh attempts exhausted",
    )
    approved = prior["revision"]
    require(approved == plan.approved and base == plan.base, "refresh binding mismatch")
    require(
        all(a["revision"] == revision for a in history[history.index(prior) + 1 :]),
        "different failed candidate requires normal review",
    )
    verify_current(base)
    require(
        git("rev-parse", "--is-shallow-repository") == "false", "full history required"
    )
    parents = git("rev-list", "--parents", "-n", "1", revision).split()
    require(
        parents == [revision, approved, base], "expected approved head and current main"
    )
    old = git("merge-base", "--all", approved, base)
    # Legacy receipts list prior bases alongside earlier task revisions.
    # Only the unique graph merge base can qualify, never an arbitrary key.
    require(
        len(old.splitlines()) == 1
        and old in prior["removed"]
        and old == prior.get("base", old)
        and old not in {base, approved}
        and old not in {a["revision"] for a in history},
        "missing or ambiguous prior base, no advance or task already integrated",
    )
    require(
        not any(a.get("base") == base and a["status"] == "completed" for a in history),
        "base already reviewed",
    )
    # A legacy journal may cover several successive main tips. Do not let
    # a divergent or rolled back tip select an earlier recorded ancestor.
    for recorded in set(prior["removed"]) - {a["revision"] for a in history}:
        git("merge-base", "--is-ancestor", recorded, old)
    upstream = changes(old, base)
    original = changes(old, approved)
    refreshed = changes(base, revision)
    require(
        original
        and original.keys() == refreshed.keys()
        and set(original) <= set(prior["scope"]),
        "task paths differ",
    )
    require(upstream.keys() == plan.impact.keys(), "classify every upstream path")
    for path in plan.dependencies:
        require(
            not path.startswith("/")
            and all(part not in ("", ".", "..") for part in path.split("/")),
            "expected repository-relative dependency",
        )
        entries = [git("ls-tree", rev, "--", path) for rev in (old, base)]
        require(
            entries[0] and entries[0] == entries[1], "dependency changed or missing"
        )
    for path in upstream.keys() & set(prior["scope"]):
        require(
            path in original and unchanged_append(path, old, base, approved, revision),
            "reviewed input changed",
        )
    for path, delta in original.items():
        if path not in upstream:
            require(delta == refreshed[path], "task blob or mode changed")
    # Require independent inspection of upstream tooling and policy changes.
    # Never automatically include unrelated research records or private data.
    for path in upstream:
        if control(path):
            require(path in scope, "include upstream controls for independent review")
    require(
        not any(
            Path(p).name == ".gitattributes" for p in upstream.keys() | original.keys()
        ),
        "attribute changes require normal review",
    )
    # Reproduce the clean two-parent result without touching the index,
    # executing candidate hooks or consulting candidate merge drivers.
    drivers = subprocess.run(
        ["git", "config", "--get-regexp", r"^merge\..*\.driver$"],
        stdout=subprocess.DEVNULL,
        check=False,
    )
    require(drivers.returncode == 1, "custom merge drivers prohibited")
    tree = git("merge-tree", "--write-tree", approved, base)
    require(
        tree == git("rev-parse", revision + "^{tree}"), "unexpected merge resolution"
    )
    for commit in git("rev-list", f"{base}..{revision}").splitlines():
        git("verify-commit", commit)
    return {
        **plan.model_dump(),
        "old_base": old,
        "tree": tree,
        "approved_delta": original,
        "refreshed_delta": refreshed,
        "upstream_delta": upstream,
        "number": 1 + sum("refresh" in a for a in history),
    }
