"""Offline assignment, handoff and integration checks with fictional records."""

import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

from scripts.publication import reports
from scripts.research import read_yaml, records, review_digest
from scripts.stage import Stage, load_plan

FIX = Path("tests/fixtures")
PLAN = {
    "id": "demo",
    "scope": "Check simulator timing.",
    "as_of": date(2001, 1, 6),
    "acceptance": ["Check the interval against the original simulation."],
}
PACKAGE = {
    "id": "interval",
    "role": "technical",
    "owner": "researcher",
    "question": "Which interval applies?",
    "jurisdiction": "Training site",
    "discipline": "Training",
    "subject_id": "SUB-INTERVAL",
    "authority": "Example institute",
    "records": ["SRC-DEMO", "EV-DEMO"],
}
SECOND = PACKAGE | {
    "id": "archive",
    "role": "historical",
    "owner": "archivist",
    "authority": "Training archive",
    "records": ["SRC-ARCHIVE"],
}


def plan(*packages, **fields):
    return Stage.model_validate(PLAN | {"packages": packages} | fields)


class Assignments(unittest.TestCase):
    def test_capacity_and_ownership(self):
        self.assertEqual(
            plan(PACKAGE, SECOND).progress()["ready"], ["interval", "archive"]
        )
        progress = plan(PACKAGE, SECOND, concurrency=1).progress()
        self.assertEqual(progress["ready"], ["interval"])
        self.assertEqual(progress["waiting"], {"archive": ["capacity"]})
        self.assertEqual(
            progress["files"]["archive"], ["research/sources/SRC-ARCHIVE.yaml"]
        )
        self.assertEqual(
            plan(
                PACKAGE | {"status": "running"}, SECOND | {"owner": "Researcher"}
            ).progress()["ready"],
            [],
        )
        with self.assertRaisesRegex(ValueError, "concurrency exceeded"):
            plan(
                PACKAGE | {"status": "running"},
                SECOND | {"status": "running"},
                concurrency=1,
            )

    def test_conflicts_and_dependencies(self):
        for patch in [
            {"id": "interval"},
            {"records": ["EV-DEMO"]},
            {"records": ["SRC-../../AGENTS"]},
            {"records": ["REC-POLICY"]},
            {"authority": "EXAMPLE  INSTITUTE"},
            {"depends_on": ["unknown"]},
            {"status": "running", "depends_on": ["interval"]},
            {"status": "blocked"},
            {"escalation": "rights"},
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                plan(PACKAGE, SECOND | patch)
        with self.assertRaises(ValueError):
            plan(
                PACKAGE | {"depends_on": ["archive"]},
                SECOND | {"depends_on": ["interval"]},
            )
        dependent = SECOND | {"depends_on": ["interval"]}
        self.assertEqual(
            plan(PACKAGE, dependent).progress()["waiting"], {"archive": ["interval"]}
        )
        self.assertEqual(
            plan(PACKAGE | {"status": "integrated"}, dependent).progress()["ready"],
            ["archive"],
        )

    def test_escalation_does_not_stop_independent_work(self):
        blocked = PACKAGE | {
            "status": "blocked",
            "blocker": "Cannot confirm redistribution rights.",
        }
        self.assertFalse(plan(blocked, SECOND).progress()["escalations"])
        progress = plan(blocked | {"escalation": "rights"}, SECOND).progress()
        self.assertEqual(progress["escalations"], {"interval": "rights"})
        self.assertEqual(progress["ready"], ["archive"])
        with self.assertRaisesRegex(ValueError, "unfinished"):
            plan(blocked).check_integration()

    def test_isolated_handoff(self):
        package = plan(PACKAGE | {"status": "running"}).packages[0]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for kind in ("sources", "evidence"):
                shutil.copytree(FIX / "valid" / kind, folder / kind)
            with self.assertRaisesRegex(ValueError, "expected pending"):
                package.check_handoff(folder)
            for path in folder.rglob("*.yaml"):
                raw = read_yaml(path.read_text(encoding="utf-8"))
                for key in (
                    "reviewer",
                    "reviewer_kind",
                    "reviewed_on",
                    "review_digest",
                    "notes",
                ):
                    del raw[key]
                raw["status"] = "pending"
                path.write_text(yaml.safe_dump(raw), encoding="utf-8")
            package.check_handoff(folder)
            extra = folder / "AGENTS.md"
            extra.write_text("Do not integrate", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "assigned files"):
                package.check_handoff(folder)
            extra.unlink()
            extra.symlink_to(folder / "evidence/EV-DEMO.yaml")
            with self.assertRaisesRegex(ValueError, "unsafe"):
                package.check_handoff(folder)

    def test_integrated_coverage(self):
        package = PACKAGE | {"status": "integrated"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "stage.yaml"
            path.write_text(
                yaml.safe_dump(
                    PLAN | {"packages": [package], "comparisons": ["CMP-DEMO"]}
                ),
                encoding="utf-8",
            )
            stage = load_plan(path)
            root = shutil.copytree(FIX / "valid", Path(tmp) / "research")
            docs = FIX / "pages"
            with self.assertRaisesRegex(ValueError, "missing report"):
                stage.check_integration(root, docs)
            reports(root, records(root), True)
            self.assertIn("EV-DEMO", stage.check_integration(root, docs))
            stage.check_integration(root, docs, changed=stage.packages[0].files)
            with self.assertRaisesRegex(ValueError, "unassigned"):
                stage.check_integration(
                    root, docs, changed=["research/evidence/EV-OTHER.yaml"]
                )
            for patch in [
                {"subject_id": "SUB-OTHER"},
                {"authority": "other"},
                {"owner": "other"},
                {"records": ["SRC-MISSING"]},
            ]:
                with self.subTest(patch=patch), self.assertRaises(ValueError):
                    plan(package | patch).check_integration(root, docs)
            with self.assertRaisesRegex(ValueError, "missing reviewed comparison"):
                plan(package, comparisons=["CMP-MISSING"]).check_integration(root, docs)

    def test_planned_dispositions(self):
        package = PACKAGE | {"status": "integrated"}
        with self.assertRaisesRegex(ValueError, "assigned records"):
            plan(package | {"expected": {"EV-OTHER": "pending"}})
        with self.assertRaisesRegex(ValueError, "limitations"):
            plan(package | {"expected": {"EV-DEMO": "rejected"}})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "research"
            docs = Path(tmp) / "pages"
            docs.mkdir()
            for kind in ("sources", "evidence"):
                shutil.copytree(FIX / "valid" / kind, root / kind)
            path = root / "evidence/EV-DEMO.yaml"
            original = read_yaml(path.read_text(encoding="utf-8"))
            for status in ("pending", "rejected", "disputed", "superseded"):
                entry = original | {"status": status}
                expected = package | {"expected": {"EV-DEMO": status}}
                if status == "pending":
                    for key in (
                        "reviewer",
                        "reviewer_kind",
                        "reviewed_on",
                        "review_digest",
                        "notes",
                    ):
                        del entry[key]
                else:
                    expected["limitations"] = [
                        "This exercise has no confirmed interval."
                    ]
                    path.write_text(yaml.safe_dump(entry), encoding="utf-8")
                    data = records(root)
                    entry["review_digest"] = review_digest(data["EV-DEMO"], data)
                path.write_text(yaml.safe_dump(entry), encoding="utf-8")
                reports(root, records(root), True)
                plan(expected).check_integration(root, docs)
                with self.assertRaisesRegex(ValueError, "expected verified"):
                    plan(package).check_integration(root, docs)
                with self.assertRaisesRegex(ValueError, "outside assigned authority"):
                    plan(
                        expected | {"records": ["EV-DEMO"], "authority": "Other"}
                    ).check_integration(root, docs)
            path.unlink()
            (root / "reports/EV-DEMO.md").unlink()
            with self.assertRaisesRegex(ValueError, "expected superseded"):
                plan(expected).check_integration(
                    root, docs, changed=["research/evidence/EV-DEMO.yaml"]
                )

    def test_coordinator_ownership(self):
        package = PACKAGE | {"status": "integrated"}
        for ids in (["SRC-FREE"], ["EV-FREE"], ["REC-DEMO", "REC-DEMO"], ["CMP-DEMO"]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                plan(package, comparisons=["CMP-DEMO"], coordinator_records=ids)
        with tempfile.TemporaryDirectory() as tmp:
            root = shutil.copytree(FIX / "valid", Path(tmp) / "research")
            docs = FIX / "pages"
            reports(root, records(root), True)
            changes = [
                "research/comparisons/CMP-DEMO.yaml",
                "research/recommendations/REC-DEMO.yaml",
                "research/publications/PUB-DEMO.yaml",
            ]
            for path in changes:
                with (
                    self.subTest(path=path),
                    self.assertRaisesRegex(ValueError, "unassigned"),
                ):
                    plan(package).check_integration(root, docs, changed=[path])
            plan(
                package,
                comparisons=["CMP-DEMO"],
                coordinator_records=["REC-DEMO", "PUB-DEMO"],
            ).check_integration(root, docs, changed=changes)
            with self.assertRaisesRegex(ValueError, "missing coordinator record"):
                plan(package, coordinator_records=["REC-MISSING"]).check_integration(
                    root, docs
                )

            path = root / "comparisons/CMP-DRAFT.yaml"
            entry = read_yaml(
                (path.parent / "CMP-DEMO.yaml").read_text(encoding="utf-8")
            )
            for key in (
                "reviewer",
                "reviewer_kind",
                "reviewed_on",
                "review_digest",
                "notes",
            ):
                del entry[key]
            entry.update(id="CMP-DRAFT", status="draft")
            path.write_text(yaml.safe_dump(entry), encoding="utf-8")
            reports(root, records(root), True)
            plan(package, coordinator_records=["CMP-DRAFT"]).check_integration(
                root, docs, changed=["research/comparisons/CMP-DRAFT.yaml"]
            )
            with self.assertRaisesRegex(ValueError, "missing reviewed comparison"):
                plan(package, comparisons=["CMP-DRAFT"]).check_integration(root, docs)
