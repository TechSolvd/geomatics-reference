"""Exercise the delivery boundary with disposable Git history and no network."""

import re
import subprocess
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest.mock import call, patch

from scripts import delivery, public_guard

TASK = "stage-test"
BRANCH = "feat/test-subject"
SHA = "a" * 64
BASE = "b" * 64
REVIEW = {
    "task": TASK,
    "role": "implementation",
    "summary": "Reviewed synthetic fixture",
    "examined_sources": [],
    "revision": SHA,
    "launcher": BASE,
    "scope": ["research/"],
    "status": "completed",
    "disposition": "approved",
    "findings": [],
}
NOTE = (
    re.sub(
        r"<!--.*?-->",
        "Synthetic fixture",
        delivery.TEMPLATE.read_text(encoding="utf-8"),
    )
    + f"\n{TASK} {SHA}"
)
TARGET = {"full_name": delivery.REPOSITORY}
PR = {
    "state": "open",
    "number": 3,
    "user": {"id": 5},
    "base": {"ref": "main", "repo": TARGET},
    "head": {"ref": BRANCH, "sha": SHA, "repo": TARGET},
}
GOOD_RUN = {
    "id": 1,
    "head_sha": SHA,
    "name": "verify",
    "app": {"slug": "github-actions"},
    "status": "completed",
    "conclusion": "success",
}


def fixture_ref(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def checks(*runs):
    return {"total_count": len(runs), "check_runs": list(runs)}


class Delivery(unittest.TestCase):
    def setUp(self):
        self.start = patch("scripts.delivery.removals", return_value=[])
        self.removed = self.start.start()
        self.addCleanup(self.start.stop)

    def test_removal_and_lock_scope(self):
        from scripts.review import removals

        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            git = fixture_ref
            git("init", "--quiet", "-b", "main")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "test@example.invalid")
            git("config", "commit.gpgsign", "false")
            paths = ["tests/a.py", ".github/workflows/verify.yml", "old.txt"]
            for name in paths:
                path = Path(name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fixture")
            git("add", ".")
            git("commit", "-qm", "test: base")
            base = git("rev-parse", "HEAD")
            git("mv", "old.txt", "new.txt")
            git("rm", *paths[:2])
            for name in ["uv.lock", "pnpm-lock.yaml", ".gitkeep"]:
                Path(name).write_text("changed")
            git("add", ".")
            git("commit", "-qm", "test: change scope")
            head = git("rev-parse", "HEAD")
            self.assertEqual(set(removals(base, head)), set(paths))
            self.assertEqual(
                delivery.check_history(base, head),
                set(paths + ["new.txt", "uv.lock", "pnpm-lock.yaml", ".gitkeep"]),
            )
            path = Path("research/evidence/EV-A.yaml")
            path.parent.mkdir(parents=True)
            path.write_text("fixture")
            git("add", ".")
            git("commit", "-qm", "test: canonical")
            with self.assertRaisesRegex(ValueError, "preserve"):
                removals(git("rev-parse", "HEAD"), head)

    def test_readiness(self):
        def check(review=REVIEW, branch=BRANCH, body=NOTE, passed=True, clear=True):
            delivery.ready(TASK, branch, SHA, review, body, passed, clear)

        check()
        finding = {
            "id": "low-1",
            "severity": "low",
            "summary": "label",
            "evidence": "fixture",
            "recommendation": "rename",
        }
        check(REVIEW | {"findings": [finding]})
        check(
            REVIEW
            | {
                "role": "research",
                "scope": ["research/sources/SRC-A.yaml"],
                "source_digests": {"SRC-A": "a" * 64},
                "examined_sources": ["SRC-A"],
            }
        )
        for change in (
            {"task": "different"},
            {"role": "smoke"},
            {"scope": []},
            {"revision": BASE},
            {"launcher": SHA},
            {"disposition": "blocked"},
            {"status": "failed"},
            {"role": "research"},
            {
                "role": "research",
                "scope": ["research/sources/SRC-A.yaml", "research/sources/SRC-B.yaml"],
                "source_digests": {"SRC-A": "a" * 64},
                "examined_sources": ["SRC-A"],
            },
            {"role": "research", "source_digests": {"SRC-A": "a" * 64}},
            {"findings": [finding | {"severity": "medium"}]},
            {"findings": None},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(REVIEW | change)
        for branch in (
            "main",
            "develop",
            "feat/other/repo",
            "+feat/test",
            "feat/test:main",
            "research/example.lock",
        ):
            with self.assertRaises(ValueError):
                check(branch=branch)
        for change in (
            {"passed": False},
            {"clear": False},
            {"body": "missing"},
            {"body": NOTE + "\n" + "CONFIDENTIAL"},
        ):
            with self.assertRaises(ValueError):
                check(**change)

    def test_disclosure_across_deleted_files(self):
        for name, text in [
            ("raw.pdf", "restricted"),
            ("research/sources/SRC-A.yaml", "clearance: private"),
        ]:
            with (
                self.subTest(name=name),
                tempfile.TemporaryDirectory() as tmp,
                chdir(tmp),
            ):
                git = fixture_ref
                git("init", "--quiet", "-b", "main", "--object-format=sha256")
                git("config", "user.name", "Fixture")
                git("config", "user.email", "test@example.invalid")
                git("config", "commit.gpgsign", "false")
                git("commit", "--allow-empty", "-qm", "test: base")
                base = git("rev-parse", "HEAD")
                git("switch", "-qc", BRANCH)
                path = Path(name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                git("add", name)
                git("commit", "-qm", "test: insert unsafe blob")
                path.unlink()
                git("commit", "-qam", "test: remove unsafe blob")
                head = git("rev-parse", "HEAD")
                with self.assertRaises(ValueError):
                    delivery.check_history(base, head)
                if name == "raw.pdf":
                    with self.assertRaisesRegex(ValueError, "restricted material"):
                        public_guard.check_history(base, head, scan_only=True)

    def test_ci_history_is_complete_and_immutable(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            git = fixture_ref
            git("init", "--quiet", "-b", "main")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "test@example.invalid")
            git("config", "commit.gpgsign", "false")
            git("commit", "--allow-empty", "-qm", "test: base")
            base = git("rev-parse", "HEAD")
            git("switch", "-qc", BRANCH)
            path = Path("readme.md")
            path.write_text("shareable")
            git("add", path.name)
            git("commit", "-qm", "test: approved text")
            head = git("rev-parse", "HEAD")
            path.write_text("CONFIDENTIAL")
            git("add", path.name)
            public_guard.check_history(base, head, scan_only=True)
            with self.assertRaisesRegex(ValueError, "restricted material"):
                public_guard.inspect_tree(None, set(), True)
            with self.assertRaisesRegex(ValueError, "full commit"):
                public_guard.check_history(base, "HEAD", scan_only=True)
            with (
                patch("scripts.public_guard.git", return_value=b"true\n"),
                self.assertRaisesRegex(ValueError, "Complete history"),
            ):
                public_guard.check_history(base, head, scan_only=True)

    @patch("scripts.delivery.time.sleep")
    def test_watch(self, sleep):
        with patch(
            "scripts.delivery.api",
            side_effect=[
                PR,
                checks(),
                PR,
                checks(GOOD_RUN | {"status": "queued"}),
                PR,
                checks(GOOD_RUN),
            ],
        ):
            delivery.monitor(3, BRANCH, SHA, 5, 3)
        self.assertEqual(sleep.call_count, 2)
        for run, error in [
            ({"head_sha": BASE}, ValueError),
            ({"conclusion": "failure"}, ValueError),
            ({"conclusion": "skipped"}, ValueError),
            ({"app": {"slug": "other"}}, TimeoutError),
            ({"name": "Verify"}, TimeoutError),
        ]:
            with (
                self.subTest(run=run),
                patch("scripts.delivery.api", side_effect=[PR, checks(GOOD_RUN | run)]),
                self.assertRaises(error),
            ):
                delivery.monitor(3, BRANCH, SHA, 5, 1)

    def test_pr_identity(self):
        for change in [
            {"state": "closed"},
            {"number": 2},
            {"user": {"id": 55}},
            {"auto_merge": {"enabled": True}},
            {"head": PR["head"] | {"ref": "main"}},
            {"base": PR["base"] | {"ref": "other"}},
            {"head": PR["head"] | {"repo": {"full_name": "other/repo"}}},
        ]:
            with self.assertRaises(ValueError):
                delivery.check_pr(PR | change, 3, BRANCH, SHA, 5)

    def test_hook_origin(self):
        with patch("scripts.delivery.subprocess.check_output") as command:
            delivery.git("push")
            self.assertTrue(delivery.HOOKS.is_absolute())
            self.assertIn(f"core.hooksPath={delivery.HOOKS}", command.call_args.args[0])

    def test_stale_pr_head(self):
        stale = PR | {"head": PR["head"] | {"sha": BASE}}
        with (
            patch("scripts.delivery.api", side_effect=[stale, PR, PR]) as api,
            patch("scripts.delivery.time.sleep") as sleep,
        ):
            delivery.refresh_description(3, BRANCH, BASE, SHA, 5, NOTE)
            sleep.assert_called_once()
            self.assertIn("yet to be confirmed", api.call_args.kwargs["body"])
        with (
            patch("scripts.delivery.api", return_value=stale),
            self.assertRaises(ValueError),
        ):
            delivery.refresh_description(3, BRANCH, "c" * 64, SHA, 5, NOTE)

    def test_scoped_operations(self):
        for existing in (False, True):
            outputs = {
                "rev-parse": SHA,
                "symbolic-ref": BRANCH,
                "status": "",
                "remote": f"https://github.com/{delivery.REPOSITORY}.git",
                "log": "research: synthetic example",
                "ls-remote": f"{BASE} refs/heads/{BRANCH}" if existing else "",
                "push": "",
            }

            def local(command, *args, outputs=outputs):
                if args[-1:] == ("refs/remotes/origin/main",):
                    return BASE.encode()
                return outputs[command].encode()

            current = PR | {"head": PR["head"] | {"sha": BASE}} if existing else PR
            responses = [
                {"commit": {"sha": BASE}},
                {"id": 5},
                current,
                *([PR, PR] if existing else []),
                PR,
                checks(GOOD_RUN),
                PR,
                PR,
            ]
            with (
                patch("scripts.delivery.git", side_effect=local) as git,
                patch("scripts.delivery.check_history", return_value=set()) as history,
                patch("builtins.print"),
                patch("scripts.delivery.api", side_effect=responses) as api,
            ):
                delivery.deliver(
                    TASK,
                    BRANCH,
                    REVIEW,
                    NOTE,
                    checks_passed=True,
                    disclosure_cleared=True,
                    pr=3 if existing else None,
                )
                history.assert_called_once_with(BASE, SHA)
                self.assertEqual(
                    [g for g in git.call_args_list if g.args[0] == "push"],
                    [
                        call(
                            "push",
                            "--no-follow-tags",
                            "--recurse-submodules=no",
                            "origin",
                            f"{SHA}:refs/heads/{BRANCH}",
                        )
                    ],
                )
                writes = [op for op in api.call_args_list if len(op.args) > 1]
                if not existing:
                    self.assertEqual(
                        writes.pop(0),
                        call(
                            f"{delivery.REPO}/pulls",
                            "POST",
                            base="main",
                            head=BRANCH,
                            title=outputs["log"],
                            body=NOTE,
                        ),
                    )
                else:
                    early = writes.pop(0)
                    self.assertEqual(early.args, (f"{delivery.REPO}/pulls/3", "PATCH"))
                    self.assertIn("yet to be confirmed", early.kwargs["body"])
                self.assertEqual(len(writes), 1)
                self.assertEqual(writes[0].args, (f"{delivery.REPO}/pulls/3", "PATCH"))
                self.assertEqual(list(writes[0].kwargs), ["body"])

    def test_implementation_review_cannot_deliver_research(self):
        url = f"https://github.com/{delivery.REPOSITORY}".encode()
        with (
            patch(
                "scripts.delivery.git",
                side_effect=[
                    SHA.encode(),
                    BRANCH.encode(),
                    b"",
                    url,
                    url,
                    BASE.encode(),
                ],
            ),
            patch(
                "scripts.delivery.check_history",
                return_value={"research/sources/SRC-A.yaml"},
            ),
            patch("scripts.delivery.api") as api,
            self.assertRaisesRegex(ValueError, "changed research"),
        ):
            delivery.deliver(
                TASK, BRANCH, REVIEW, NOTE, checks_passed=True, disclosure_cleared=True
            )
        api.assert_not_called()

    def test_multiple_push_urls(self):
        with (
            patch(
                "scripts.delivery.git",
                side_effect=[
                    SHA.encode(),
                    BRANCH.encode(),
                    b"",
                    f"https://github.com/{delivery.REPOSITORY}".encode(),
                    b"https://example.invalid/other",
                ],
            ),
            patch("scripts.delivery.api") as api,
            self.assertRaisesRegex(ValueError, "origin"),
        ):
            delivery.deliver(
                TASK, BRANCH, REVIEW, NOTE, checks_passed=True, disclosure_cleared=True
            )
        api.assert_not_called()
