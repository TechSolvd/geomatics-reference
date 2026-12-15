import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.research import Evidence, read_yaml, validate

FIX = Path("tests/fixtures")


class Publication(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.data = shutil.copytree(FIX / "valid", self.root / "research")
        self.docs = shutil.copytree(FIX / "pages", self.root / "pages")

    def check(self):
        return validate(self.data, self.docs)

    def change(self, key, **fields):
        path = next(self.data.rglob(key + ".yaml"))
        path.write_text(yaml.safe_dump(read_yaml(path.read_text()) | fields))

    def test_invalid_examples(self):
        for file, field in [
            ("classification", "classification"),
            ("uncited", "locator"),
        ]:
            with self.assertRaisesRegex(ValueError, field):
                Evidence.model_validate(
                    read_yaml((FIX / f"invalid/{file}.yaml").read_text())
                )

    def test_duplicates(self):
        with self.assertRaisesRegex(ValueError, "duplicate YAML"):
            read_yaml("id: old\nid: new")
        shutil.copy(self.data / "sources/SRC-DEMO.yaml", self.data / "sources/Z.yaml")
        with self.assertRaisesRegex(ValueError, "duplicate ID"):
            self.check()

    def test_blocked_transitions(self):
        for key, fields, reason in [
            ("EV", {"source": "SRC-UNKNOWN"}, "unknown reference"),
            ("EV", {"classification": "legal"}, "legal authority"),
            ("EV", {"reviewer": "Researcher"}, "self-review"),
            ("EV", {"status": "disputed"}, "unverified evidence"),
            ("SRC", {"status": "superseded"}, "unverified source"),
            ("SRC", {"schema_version": "2"}, "schema_version"),
            ("SRC", {"title": " "}, "title"),
            ("REC", {"notes": None}, "missing review"),
            ("REC", {"classification": "legal"}, "classification"),
            ("REC", {"status": "draft"}, "unreviewed"),
            ("REC", {"pages": []}, "incomplete"),
            ("REC", {"reviewer": "researcher"}, "contributed"),
            ("REC", {"evidence": []}, "evidence"),
        ]:
            with self.subTest(fields=fields):
                path = next(self.data.rglob(key + "-DEMO.yaml"))
                original = path.read_bytes()
                self.change(key + "-DEMO", **fields)
                with self.assertRaisesRegex(ValueError, reason):
                    self.check()
                path.write_bytes(original)

    def test_missing_citation(self):
        page = self.docs / "exercise.md"
        page.write_text(page.read_text().replace("Section 1", "Section 3"))
        with self.assertRaisesRegex(ValueError, "missing source"):
            self.check()

    def test_wrong_link_target(self):
        page = self.docs / "exercise.md"
        page.write_text(
            page.read_text().replace("invalid/exercise", "invalid/exercise-other")
        )
        with self.assertRaisesRegex(ValueError, "missing source"):
            self.check()

    def test_pending_work(self):
        for file in (self.data / "recommendations").glob("*.yaml"):
            file.unlink()
        (self.docs / "exercise.md").unlink()
        for key in ["SRC-DEMO", "EV-DEMO"]:
            self.change(
                key, status="pending", reviewer=None, reviewed_on=None, notes=None
            )
        self.change("EV-DEMO", classification="legal")
        self.assertEqual(len(self.check()), 2)
        shutil.copy(FIX / "pages/exercise.md", self.docs)
        with self.assertRaisesRegex(ValueError, "unreviewed"):
            self.check()

    def test_pilot_publication(self):
        # Exercise each authority type without attributing real claims to a publisher.
        shutil.copytree(
            "src", self.root / "src", ignore=shutil.ignore_patterns("content")
        )
        content = self.root / "src/content/docs"
        content.mkdir(parents=True)
        for file in ["index.md", "outline.md", "disclaimer.mdx"]:
            shutil.copy(Path("src/content/docs") / file, content)
        combined = self.root / "combined"
        for name in ["SC", "NC", "TX", "HISTORY", "ASPRS"]:
            kind, classification = {
                "HISTORY": ("archive", "historical"),
                "ASPRS": ("standard", "standard"),
            }.get(name, ("rule", "legal"))
            self.change(
                "SRC-DEMO",
                jurisdiction=f"Simulated {name}",
                source_type=kind,
                effective="2000-02-01" if kind == "rule" else None,
            )
            self.change("EV-DEMO", classification=classification)
            self.assertTrue(validate(self.data, self.docs))
            for file in [*self.data.rglob("*-DEMO.yaml"), self.docs / "exercise.md"]:
                target = (
                    content if file.suffix == ".md" else combined / file.parent.name
                ) / file.name.replace("DEMO", name).replace("exercise", name.lower())
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    file.read_text()
                    .replace("-DEMO", "-" + name)
                    .replace("exercise.md", name.lower() + ".md")
                )
        self.assertEqual(len(validate(combined, content)), 15)
        for file in ["astro.config.ts", "tsconfig.json", "package.json"]:
            shutil.copy(file, self.root)
        shutil.copytree("node_modules", self.root / "node_modules", symlinks=True)
        subprocess.run(["node_modules/.bin/astro", "build"], cwd=self.root, check=True)
        for name in ["SC", "NC", "TX", "HISTORY", "ASPRS"]:
            html = (self.root / f"dist/{name.lower()}/index.html").read_text()
            self.assertIn(f"REC-{name}", html)
            self.assertIn("https://example.invalid/exercise", html)
