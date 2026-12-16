"""Exercise real local Git graphs. Substitute only the host signing service and reviewer."""

import json
import subprocess
import tempfile
import unittest
from argparse import Namespace
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

from scripts import refresh, review
from scripts.agent import git


class RefreshTest(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(root))
        git("init", "-q", "-b", "main")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.invalid")
        git("config", "commit.gpgsign", "false")
        git("config", "core.hooksPath", str(Path(root) / "empty-hooks"))
        git("remote", "add", "origin", ".")
        self.base = self.commit(
            {"dep": "stable", "AGENTS.md": "one\ntwo\nthree\n", "other": "old"}
        )
        git("switch", "-qc", "fix/test")
        self.approved = self.commit(
            {"work": "approved", "AGENTS.md": "ONE\ntwo\nthree\n"}
        )
        git("switch", "-q", "main")
        self.main = self.commit(
            {"other": "new", "AGENTS.md": "one\ntwo\nthree\n\n## New\nText\n"}
        )
        git("update-ref", "refs/remotes/origin/main", self.main)
        git("switch", "-q", "fix/test")
        git("merge", "--no-ff", "-qm", "fixture", self.main)
        self.head = git("rev-parse", "HEAD")
        git("switch", "-q", "main")
        self.scope = ["work", "AGENTS.md", "other"]
        self.prior = dict(
            task="demo",
            role="implementation",
            scope=self.scope[:2],
            limit=3,
            cycle=3,
            revision=self.approved,
            status="completed",
            disposition="approved",
            removed={self.base: []},
            findings=[],
        )
        self.plan = refresh.Refresh(
            approved=self.approved,
            base=self.main,
            dependencies=["dep"],
            impact={"other": "No imports", "AGENTS.md": "Append only"},
            assessment="Checked dependency graph",
            classification="unaffected",
        )
        self.verified = []

        def fixture_git(*args):
            if args[0] == "verify-commit":
                self.verified.append(args[1])
                return ""
            return git(*args)

        self.enterContext(patch.object(refresh, "git", side_effect=fixture_git))

    def commit(self, files):
        for key, value in files.items():
            Path(key).write_text(value)
        git("add", "-A")
        git("commit", "-qm", "fixture")
        return git("rev-parse", "HEAD")

    def check(self, **kw):
        return refresh.verify_refresh(
            kw.get("history", [self.prior]),
            self.prior,
            kw.get("revision", self.head),
            self.plan,
            set(self.scope),
            self.main,
        )

    def test_legacy_and_new_receipt(self):
        self.assertEqual(self.check()["old_base"], self.base)
        self.assertEqual(set(self.verified), {self.head, self.approved})
        self.prior["base"] = self.base
        self.assertEqual(self.check()["number"], 1)
        self.prior["base"] = self.approved
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.check()

    def test_exact_reapproval_at_limit(self):
        self.run_refresh("approved", 0)

    def test_changes_required_at_limit(self):
        self.run_refresh("changes_required", 3)

    def run_refresh(self, disposition, expected):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        first = folder / "attempt-0001.json"
        original = json.dumps(self.prior)
        first.write_text(original)
        plan = folder / "input"
        plan.write_text(self.plan.model_dump_json())
        args = Namespace(
            base="origin/main",
            task="demo",
            revision=self.head,
            paths=self.scope,
            criteria="Check scope",
            role="implementation",
            limit=3,
            decisions=None,
            source=[],
            image="test",
            base_refresh=plan,
        )
        response = dict(
            task="demo",
            revision=self.head,
            summary="Reviewed",
            disposition=disposition,
            findings=[]
            if expected == 0
            else [
                dict(
                    id="F1",
                    severity="medium",
                    summary="Incorrect",
                    evidence="Target",
                    recommendation="Recheck",
                )
            ],
            examined_sources=[],
        )
        envelope = json.dumps(
            {
                "type": "result",
                "stop_reason": "end_turn",
                "result": json.dumps(response),
                "is_error": False,
                "subtype": "success",
            }
        ).encode()
        with patch.object(review, "launch", return_value=envelope) as launch:
            self.assertEqual(review.run(args, folder), expected)
            self.assertIn(self.head.encode(), launch.call_args.args[2])
            self.assertIn(b"base_refresh", launch.call_args.args[2])
            self.assertIn(b"upstream_control_changes", launch.call_args.args[2])
            self.assertIn(b"-old", launch.call_args.args[2])
        self.assertEqual(first.read_text(), original)
        fresh = json.loads((folder / "attempt-0002.json").read_text())
        self.assertEqual(
            (fresh["cycle"], fresh["limit"], fresh["base"]), (3, 3, self.main)
        )
        self.assertEqual(fresh["revision"], self.head)
        self.assertEqual(fresh["refresh"]["number"], 1)
        self.assertEqual(fresh["status"], "completed")
        self.assertEqual(fresh["disposition"], disposition)

    def test_retry_limits(self):
        failed = {"status": "failed", "revision": self.head, "refresh": {}}
        self.assertEqual(self.check(history=[self.prior, failed])["number"], 2)
        with self.assertRaisesRegex(ValueError, "exhausted"):
            self.check(history=[self.prior] + [failed] * 3)
        with self.assertRaisesRegex(ValueError, "different failed"):
            self.check(history=[self.prior, failed | {"revision": self.main}])
        self.prior["disposition"] = "changes_required"
        with self.assertRaisesRegex(ValueError, "approved predecessor"):
            self.check()

    def test_dependency_or_scope_changed(self):
        self.plan.dependencies = ["other"]
        with self.assertRaisesRegex(ValueError, "dependency changed"):
            self.check()
        self.plan.dependencies = ["dep"]
        self.scope.remove("other")
        with self.assertRaisesRegex(ValueError, "upstream controls"):
            self.check()
        self.plan.impact.pop("other")
        with self.assertRaisesRegex(ValueError, "every upstream"):
            self.check()

    def test_forged_resolution(self):
        git("switch", "-q", "--detach", self.head)
        for path in ("work", "AGENTS.md"):
            git("restore", "--source", self.head, "--staged", "--worktree", "--", ".")
            Path(path).write_text("substantive")
            git("add", path)
            fake = git(
                "commit-tree",
                git("write-tree"),
                "-p",
                self.approved,
                "-p",
                self.main,
                "-m",
                "fake",
            )
            with self.assertRaisesRegex(ValueError, "reviewed input|task blob"):
                self.check(revision=fake)
        with self.assertRaisesRegex(ValueError, "expected approved"):
            self.check(revision=self.approved)

    def test_stale_or_missing_recorded_base(self):
        self.prior["removed"] = {}
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.check()
        git("update-ref", "refs/remotes/origin/main", self.base)
        with self.assertRaisesRegex(ValueError, "origin/main"):
            self.check()

    def test_conflict(self):
        self.main = self.commit({"AGENTS.md": "incompatible\n"})
        git("update-ref", "refs/remotes/origin/main", self.main)
        self.plan.base = self.main
        fake = git(
            "commit-tree",
            self.head + "^{tree}",
            "-p",
            self.approved,
            "-p",
            self.main,
            "-m",
            "fake",
        )
        with self.assertRaisesRegex(ValueError, "reviewed input"):
            self.check(revision=fake)

    def test_bad_signature(self):
        def reject(*args):
            if args[0] == "verify-commit":
                raise subprocess.CalledProcessError(1, "verify-commit")
            return git(*args)

        with (
            patch.object(refresh, "git", side_effect=reject),
            self.assertRaises(subprocess.CalledProcessError),
        ):
            self.check()

    def test_governance_and_drivers(self):
        for path in ("docs/publishers.txt", "docs/research.md", "docs/adr/0011.md"):
            self.assertTrue(refresh.control(path))
        git("config", "merge.local.driver", "false")
        with self.assertRaisesRegex(ValueError, "merge drivers"):
            self.check()

    def test_two_consecutive_refreshes(self):
        proof = self.check()
        previous = self.prior | {
            "revision": self.head,
            "base": self.main,
            "scope": self.scope.copy(),
            "removed": {self.base: [], self.approved: [], self.main: []},
            "refresh": proof,
        }
        next_base = self.commit({"new-context": "second advance"})
        git("update-ref", "refs/remotes/origin/main", next_base)
        git("switch", "-q", "fix/test")
        git("merge", "--no-ff", "-qm", "second", next_base)
        next_head = git("rev-parse", "HEAD")
        self.plan.base = next_base
        self.plan.approved = self.head
        self.plan.impact = {"new-context": "Independent"}
        second = refresh.verify_refresh(
            [self.prior, previous],
            previous,
            next_head,
            self.plan,
            set(self.scope) | {"new-context"},
            next_base,
        )
        self.assertEqual(second["number"], 2)
        self.assertEqual(second["old_base"], self.main)

    def test_tree_check(self):
        def altered(*args):
            if args[0] == "merge-tree":
                return self.base
            return git(*args)

        with (
            patch.object(refresh, "git", side_effect=altered),
            self.assertRaisesRegex(ValueError, "merge resolution"),
        ):
            self.check()

    def test_real_conflicting_appends(self):
        git("switch", "-q", "--detach", self.base)
        text = Path("AGENTS.md").read_text() + "\n## Task\n"
        task = self.commit({"AGENTS.md": text, "work": "approved"})
        self.plan.approved = self.prior["revision"] = task
        Path("AGENTS.md").write_text(text + "\n## New\nText\n")
        git("restore", "--source", self.main, "--staged", "--worktree", "--", "other")
        git("add", "AGENTS.md")
        conflict = git(
            "commit-tree",
            git("write-tree"),
            "-p",
            task,
            "-p",
            self.main,
            "-m",
            "manual",
        )
        with self.assertRaises(subprocess.CalledProcessError) as exc:
            self.check(revision=conflict)
        self.assertIn("merge-tree", exc.exception.cmd)
        self.assertEqual(exc.exception.returncode, 1)

    def test_attributes_and_dependency_paths(self):
        for p in ("../dep", "/dep", "dep/", "./dep"):
            self.plan.dependencies = [p]
            with self.assertRaisesRegex(ValueError, "repository-relative"):
                self.check()
        self.plan.dependencies = ["dep"]
        self.main = self.commit({".gitattributes": "* text=auto\n"})
        git("update-ref", "refs/remotes/origin/main", self.main)
        self.plan.base = self.main
        self.scope.append(".gitattributes")
        self.plan.impact[".gitattributes"] = "New attributes"
        git("switch", "-q", "fix/test")
        git("merge", "-qm", "reconstruct", "--no-ff", self.main)
        # Build the exact expected tree with the original approved parent.
        new = git(
            "commit-tree",
            "HEAD^{tree}",
            "-p",
            self.approved,
            "-p",
            self.main,
            "-m",
            "fixture",
        )
        with self.assertRaisesRegex(ValueError, "attribute changes"):
            self.check(revision=new)

    def test_shallow_and_divergent_history(self):
        with patch.object(
            refresh,
            "git",
            side_effect=lambda *a: (
                "true" if "--is-shallow-repository" in a else git(*a)
            ),
        ):
            with self.assertRaisesRegex(ValueError, "full history"):
                self.check()
        self.prior["removed"][self.head] = []
        with self.assertRaises(subprocess.CalledProcessError) as exc:
            self.check()
        self.assertIn("--is-ancestor", exc.exception.cmd)
