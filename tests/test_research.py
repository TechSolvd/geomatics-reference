import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

from scripts.links import Links
from scripts.publication import reports
from scripts.research import (
    LABELS,
    Evidence,
    Measurement,
    page_digest,
    read_page,
    read_yaml,
    records,
    review_digest,
    validate,
)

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

    def sign_synthetic(self):
        data = records(self.data)
        for key, item in data.items():
            if item.review_digest:
                self.change(key, review_digest=review_digest(item, data))

    def test_blocked_transitions(self):
        for key, fields, reason in [
            ("EV", {"source": "SRC-UNKNOWN"}, "unknown reference"),
            ("EV", {"classification": "legal"}, "legal authority"),
            ("EV", {"reviewer": "Researcher"}, "self-review"),
            ("EV", {"status": "disputed"}, "unverified"),
            ("EV", {"status": "rejected", "notes": None}, "missing review"),
            ("SRC", {"status": "superseded"}, "unverified"),
            ("SRC", {"schema_version": "1"}, "schema_version"),
            ("SRC", {"title": " "}, "title"),
            ("SRC", {"reviewed_on": date(1999, 1, 1)}, "access date"),
            ("SRC", {"accessed": date.max}, "access date"),
            ("SRC", {"url": "https://example.invalid/?key=secret"}, "canonical URL"),
            ("SRC", {"clearance": "restricted"}, "clearance"),
            ("REC", {"notes": None}, "missing review"),
            ("REC", {"classification": "legal"}, "classification"),
            ("REC", {"status": "draft"}, "stale review"),
            ("REC", {"pages": []}, "incomplete"),
            ("REC", {"reviewer": "researcher"}, "contributed"),
            ("REC", {"evidence": []}, "evidence"),
            ("PUB", {"reviewer_kind": "agent"}, "professional"),
            ("PUB", {"editor": "writer"}, "independent"),
            ("PUB", {"edited_on": date.max}, "editorial date"),
            ("PUB", {"editorial_status": "rejected"}, "approval"),
            ("EV", {"finding": "changed"}, "stale review"),
            ("REC", {"proposal": "changed"}, "stale review"),
        ]:
            with self.subTest(fields=fields):
                path = next(self.data.rglob(key + "-DEMO.yaml"))
                original = path.read_bytes()
                self.change(key + "-DEMO", **fields)
                with self.assertRaisesRegex(ValueError, reason):
                    self.check()
                path.write_bytes(original)

    def test_digest_normalization_and_cascade(self):
        self.change("SRC-DEMO", accessed=date(2001, 1, 2))
        self.check()
        self.change("EV-DEMO", finding="Changed source interpretation")
        data = records(self.data)
        self.change("EV-DEMO", review_digest=review_digest(data["EV-DEMO"], data))
        with self.assertRaisesRegex(ValueError, "CMP-DEMO: stale"):
            self.check()

    def test_history(self):
        (self.docs / "exercise.md").unlink()
        for key, status in [
            ("PUB", "withdrawn"),
            ("REC", "withdrawn"),
            ("CMP", "historical"),
            ("EV", "superseded"),
            ("SRC", "superseded"),
        ]:
            self.change(key + "-DEMO", status=status)
        old = self.data / "sources/SRC-DEMO.yaml"
        (old.parent / "SRC-NEW.yaml").write_text(
            old.read_text()
            .replace("SRC-DEMO", "SRC-NEW")
            .replace("superseded", "verified")
            + "replaces: [SRC-DEMO]\n"
        )
        self.sign_synthetic()
        self.assertEqual(len(self.check()), 6)
        self.change("EV-DEMO", status="rejected")
        self.sign_synthetic()
        self.check()
        self.change("REC-DEMO", status="approved")
        with self.assertRaisesRegex(ValueError, "unverified"):
            self.check()

    def test_dispute(self):
        self.change("EV-DEMO", conflicts=["EV-OTHER"])
        old = self.data / "evidence/EV-DEMO.yaml"
        (old.parent / "EV-OTHER.yaml").write_text(
            old.read_text()
            .replace("EV-DEMO", "EV-OTHER")
            .replace("verified", "disputed")
        )
        self.change("EV-OTHER", conflicts=[])
        with self.assertRaisesRegex(ValueError, "reciprocal"):
            self.check()
        self.change("EV-OTHER", conflicts=["EV-DEMO"])
        for status in ("disputed", "verified"):
            self.change("EV-OTHER", status=status)
            self.sign_synthetic()
            with self.assertRaisesRegex(ValueError, "CMP-DEMO: unresolved conflict"):
                self.check()
        for status in ("superseded", "rejected"):
            self.change("EV-OTHER", status=status)
            self.sign_synthetic()
            self.check()
        self.change("EV-OTHER", notes="Revised rationale")
        data = records(self.data)
        self.change("EV-OTHER", review_digest=review_digest(data["EV-OTHER"], data))
        with self.assertRaisesRegex(ValueError, "stale review"):
            self.check()

        # Direct approvals must work the same way without a comparison.
        self.change("EV-OTHER", status="disputed")
        self.change("REC-DEMO", comparisons=[])
        shutil.rmtree(self.data / "comparisons")
        shutil.rmtree(self.data / "publications")
        self.sign_synthetic()
        with self.assertRaisesRegex(ValueError, "REC-DEMO: unresolved conflict"):
            self.check()
        shutil.rmtree(self.data / "recommendations")
        shutil.copytree(FIX / "valid/publications", self.data / "publications")
        self.change("PUB-DEMO", citations=["EV-DEMO"])
        self.sign_synthetic()
        with self.assertRaisesRegex(ValueError, "PUB-DEMO: unresolved conflict"):
            self.check()

    def test_authority(self):
        self.change("SRC-DEMO", source_type="study")
        with self.assertRaisesRegex(ValueError, "standard source"):
            self.check()
        self.change("SRC-DEMO", source_type="supplement")
        self.change("EV-DEMO", classification="practice")
        self.sign_synthetic()
        with self.assertRaisesRegex(ValueError, "comparison requires primary"):
            self.check()
        for folder in ("evidence", "sources"):
            old = next((self.data / folder).glob("*-DEMO.yaml"))
            old.with_name(old.name.replace("DEMO", "OTHER")).write_text(
                old.read_text().replace("-DEMO", "-OTHER")
            )
        self.change("SRC-DEMO", source_type="standard")
        self.change("EV-DEMO", classification="standard")
        self.change("CMP-DEMO", evidence=["EV-DEMO", "EV-OTHER"])
        self.sign_synthetic()
        self.check()
        self.change("REC-DEMO", evidence=["EV-OTHER"], comparisons=[])
        self.sign_synthetic()
        with self.assertRaisesRegex(ValueError, "REC-DEMO: supplementary evidence"):
            self.check()
        self.change("PUB-DEMO", citations=["EV-OTHER"])
        self.sign_synthetic()
        with self.assertRaisesRegex(ValueError, "PUB-DEMO: supplementary evidence"):
            self.check()

    def test_headings_and_single_label(self):
        path = self.docs / "exercise.md"
        text = path.read_text()
        path.write_text(text.replace("**Industry", "## Timing methods\n\n**Industry"))
        self.change("PUB-DEMO", content_digest=page_digest(*read_page(path)))
        self.sign_synthetic()
        self.check()
        for heading in (
            "EV-DEMO",
            "&#69;V-DEMO",
            "**Verified fact**",
            "Reviewed recommendation",
            "[Link](/)",
            "*Emphasis*",
        ):
            path.write_text(text.replace("**Industry", f"## {heading}\n\n**Industry"))
            with (
                self.subTest(heading=heading),
                self.assertRaisesRegex(ValueError, "headings"),
            ):
                self.check()
        path.write_text(
            text.replace(
                "The simulator", "Another statement. **Verified fact** The simulator"
            )
        )
        with self.assertRaisesRegex(ValueError, "one strong claim label"):
            self.check()

    def test_precision(self):
        measurement = self.check()["EV-DEMO"].measurement
        self.assertEqual(str(measurement.decimal), "10.00")
        self.assertEqual(measurement.reference_frame, "simulator clock")
        for value in ("0.050", "0.012345678901234567890123"):
            raw = measurement.model_dump() | {"value": value}
            self.assertEqual(str(Measurement.model_validate(raw).decimal), value)
            with self.assertRaises(ValueError):
                Measurement.model_validate(raw | read_yaml("value: " + value))

    def test_pages(self):
        path = self.docs / "exercise.md"
        text = path.read_text()
        path.write_text(text.replace("Synthetic exercise", "Synthetic --- exercise"))
        self.assertIn("---", read_page(path)[0].title)
        for content, reason in [
            ("no header", "frontmatter"),
            (text.replace("ten", "eleven"), "stale publication"),
            (text.replace(" (EV-DEMO)", "") + "\n(EV-DEMO)", "each claim"),
            (
                text.replace("Industry standard provision", "Regulatory requirement"),
                "classification",
            ),
            (text.replace("(EV-DEMO)", "(EV-UNKNOWN)"), "unreviewed"),
            (text.replace("proof: PUB-DEMO", ""), "publication review"),
        ]:
            path.write_text(content)
            with self.assertRaisesRegex(ValueError, reason):
                self.check()
        path.write_text(text)
        for extension in ("markdown", "mdown", "mkdn", "mkd", "mdwn", "mdoc"):
            other = path.with_suffix("." + extension)
            other.write_text(text)
            with self.assertRaisesRegex(ValueError, "extension"):
                self.check()
            other.unlink()

    def test_pending_work(self):
        for folder in ("recommendations", "comparisons", "publications"):
            shutil.rmtree(self.data / folder)
        (self.docs / "exercise.md").unlink()
        for key in ("SRC-DEMO", "EV-DEMO"):
            self.change(
                key,
                status="pending",
                reviewer=None,
                reviewed_on=None,
                reviewer_kind=None,
                notes=None,
                review_digest=None,
            )
        self.change("EV-DEMO", classification="legal")
        self.assertEqual(len(self.check()), 2)
        shutil.copy(FIX / "pages/exercise.md", self.docs)
        with self.assertRaisesRegex(ValueError, "unreviewed"):
            self.check()

    def test_disclosure_and_reports(self):
        data = self.check()
        reports(self.data, data, True)
        path = self.data / "reports/EV-DEMO.md"
        self.assertIn("Simulated locator and unit check", path.read_text())
        path.write_text("unapproved override")
        with self.assertRaisesRegex(ValueError, "stale"):
            reports(self.data, data)
        self.change("EV-DEMO", quotation="restricted")
        with self.assertRaisesRegex(ValueError, "quotation"):
            self.check()

    def test_proposal(self):
        path = self.docs / "proposal.md"
        path.write_text(
            "---\ntitle: Proposal\ndescription: Draft\nkind: proposal\ncitations: []\n---\nIllustrative discussion"
        )
        self.check()
        path.write_text(
            path.read_text().replace(
                "Illustrative discussion", "**Reviewed recommendation**"
            )
        )
        with self.assertRaisesRegex(ValueError, "unreviewed"):
            self.check()

    def test_cited_draft(self):
        path = self.docs / "draft.md"
        draft = (
            "---\ntitle: Timing\ndescription: Exercise\nkind: educational-draft\n"
            "citations: [EV-DEMO]\n---\n## Observation intervals\n\n"
            "**Observation** The exercise uses seconds. (EV-DEMO)"
        )
        path.write_text(draft)
        self.check()
        for invalid, error in [
            (draft.replace("EV-DEMO", "EV-MISSING"), "expected verified"),
            (draft.replace("EV-DEMO", "REC-DEMO"), "expected verified"),
            (draft.replace("**Observation**", "**Draft proposal**"), "classification"),
            (draft.replace("uses", "must use"), "unreviewed"),
            (draft.replace("uses", "~~approved~~"), "unreviewed"),
            (draft.replace("[EV-DEMO]", "[EV-OTHER]"), "disagree"),
            (draft.replace("[EV-DEMO]", "[]"), "disagree"),
            (draft.replace("[EV-DEMO]", "[]").replace(" (EV-DEMO)", ""), "each claim"),
            (draft.replace(" (EV-DEMO)", ""), "each claim"),
            (draft + "\n\nNo citation.", "each claim"),
            (draft.replace("citations:", "proof: PUB-DEMO\ncitations:"), "unexpected"),
            (draft.replace("educational-draft", "example"), "uncited"),
        ]:
            with (
                self.subTest(invalid=invalid),
                self.assertRaisesRegex(ValueError, error),
            ):
                path.write_text(invalid)
                self.check()
        path.write_text(draft)
        for folder in ("recommendations", "comparisons", "publications"):
            shutil.rmtree(self.data / folder)
        (self.docs / "exercise.md").unlink()
        self.change(
            "EV-DEMO",
            status="pending",
            reviewer=None,
            reviewed_on=None,
            reviewer_kind=None,
            review_digest=None,
        )
        with self.assertRaisesRegex(ValueError, "expected verified"):
            self.check()

    def test_cited_proposal(self):
        path = self.docs / "proposal.md"
        draft = (
            "---\ntitle: Timing\ndescription: Exercise\nkind: proposal\n"
            "citations: [REC-DEMO]\n---\n## Recording\n\n"
            "**Draft proposal** Record the interval in seconds. (REC-DEMO)"
        )
        path.write_text(draft)
        with self.assertRaisesRegex(ValueError, "expected draft"):
            self.check()
        (self.docs / "exercise.md").unlink()
        shutil.rmtree(self.data / "publications")
        self.change(
            "REC-DEMO",
            status="draft",
            reviewer=None,
            reviewed_on=None,
            reviewer_kind=None,
            review_digest=None,
            pages=["proposal.md"],
        )
        self.check()
        path.write_text(draft.replace("REC-DEMO", "EV-DEMO"))
        with self.assertRaisesRegex(ValueError, "expected draft"):
            self.check()
        path.write_text(draft)
        self.change("REC-DEMO", pages=[])
        with self.assertRaisesRegex(ValueError, "backlink"):
            self.check()

    def test_unreviewed_claim_labels(self):
        path = self.docs / "draft.md"
        for kind in ("proposal", "educational-draft", "example"):
            header = f"---\ntitle: Draft\ndescription: Draft\nkind: {kind}\ncitations: []\n---\n"
            for label in (*LABELS.values(), "approved guidance"):
                with self.subTest(kind=kind, label=label):
                    path.write_text(header + f"**{label}** A claim.")
                    with self.assertRaisesRegex(ValueError, "unreviewed"):
                        self.check()
        for text in (
            "HISTORICAL\n practice",
            "**Industry** standard provision",
            "Alternative&#32;method",
        ):
            path.write_text(header + text)
            with self.assertRaisesRegex(ValueError, "unreviewed"):
                self.check()
        for field in ("title", "description"):
            path.write_text(
                header.replace(f"{field}: Draft", f"{field}: Professional practice")
            )
            with self.assertRaisesRegex(ValueError, "unreviewed"):
                self.check()

    def test_unreviewed_raw_html(self):
        path = self.docs / "draft.md"
        for kind in ("proposal", "educational-draft", "example"):
            header = f"---\ntitle: Draft\ndescription: Draft\nkind: {kind}\ncitations: []\n---\n"
            for html in (
                "A Verified <span>fact</span>",
                "<div>Reviewed <b>recommendation</b></div>",
                "<p>Plain text</p>",
            ):
                with self.subTest(kind=kind, html=html):
                    path.write_text(header + html)
                    with self.assertRaisesRegex(ValueError, "raw HTML"):
                        self.check()
            path.write_text(header + "An escaped tag example: `<span>`.")
            self.check()

    def test_pilot_publication(self):
        # Exercise publication with fictional inputs only.
        shutil.copytree(
            "src", self.root / "src", ignore=shutil.ignore_patterns("content")
        )
        content = self.root / "src/content/docs"
        shutil.copytree(
            "src/content/docs", content, ignore=shutil.ignore_patterns("*.md", "*.mdx")
        )
        for name in [
            "index.md",
            "outline.md",
            "disclaimer.mdx",
            "research/index.mdx",
            "research/methodology.md",
            "research/sources.md",
            "research/review.md",
        ]:
            shutil.copy(Path("src/content/docs") / name, content / name)
        old = self.data.rename(self.root / "templates")
        self.data.mkdir()
        for name in ["SC", "NC", "TX", "HISTORY", "ASPRS"]:
            kind, classification = {
                "HISTORY": ("archive", "historical"),
                "ASPRS": ("standard", "standard"),
            }.get(name, ("rule", "legal"))
            for file in [*old.rglob("*.yaml"), self.docs / "exercise.md"]:
                target = (
                    content if file.suffix == ".md" else self.data / file.parent.name
                ) / file.name.replace("DEMO", name).replace("exercise", name.lower())
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    file.read_text()
                    .replace("-DEMO", "-" + name)
                    .replace("exercise.md", name.lower() + ".md")
                    .replace("Industry standard provision", LABELS[classification])
                )
            self.change(
                "SRC-" + name, jurisdiction="Simulated " + name, source_type=kind
            )
            self.change(
                "EV-" + name,
                classification=classification,
                provision={
                    "jurisdiction": name,
                    "activity": "simulation",
                    "actors": ["trainees"],
                    "trigger": "exercise",
                    "exemptions": [],
                    "effective": date(2000, 5, 1),
                    "expires": None,
                    "binding": "binding",
                }
                if kind == "rule"
                else None,
            )
            self.change(
                "PUB-" + name,
                content_digest=page_digest(
                    *read_page(content / (name.lower() + ".md"))
                ),
            )
        self.sign_synthetic()
        (content / "observation.md").write_text(
            "---\ntitle: Observation\ndescription: Exercise\nkind: educational-draft\n"
            "citations: [EV-HISTORY]\n---\n**Observation** The exercise uses seconds. (EV-HISTORY)"
        )
        data = validate(self.data, content)
        self.assertEqual(len(data), 25)
        self.assertEqual(data["EV-SC"].provision.effective, date(2000, 5, 1))
        reports(self.data, data, True)
        for file in ["astro.config.ts", "tsconfig.json", "package.json"]:
            shutil.copy(file, self.root)
        shutil.copytree("scripts", self.root / "scripts")
        (self.root / ".venv").symlink_to(Path(".venv").resolve())
        shutil.copytree("node_modules", self.root / "node_modules", symlinks=True)

        def git(*args):
            return subprocess.check_output(
                ["git", *args], cwd=self.root, text=True
            ).strip()

        git("init", "-q", "-b", "main")
        git(
            "remote",
            "add",
            "origin",
            "https://github.com/TechSolvd/geomatics-reference.git",
        )
        (self.root / ".gitignore").write_text(
            Path(".gitignore").read_text() + "\n.venv\n"
        )
        git("add", ".")
        git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "test: fixture",
        )
        oid = git("rev-parse", "HEAD")
        git("update-ref", "refs/remotes/origin/main", oid)

        domain = "manual.example.org"

        def build(release, ok=True, **variables):
            result = subprocess.run(
                ["node_modules/.bin/astro", "build"],
                cwd=self.root,
                check=False,
                env=os.environ
                | {
                    "MANUAL_RELEASE": str(int(release)),
                    "VERCEL_PROJECT_PRODUCTION_URL": domain,
                    "VERCEL_ENV": "preview",
                }
                | variables,
                capture_output=True,
                text=True,
            )
            self.assertEqual(
                result.returncode == 0, ok, result.stderr[:1200] + result.stderr[-1000:]
            )
            return result.stderr

        build(False)
        html = (self.root / "dist/sc/index.html").read_text()
        links = Links()
        links.feed(html)
        self.assertIn("/records/EV-SC.yaml", links.urls)
        self.assertTrue((self.root / "dist/records/EV-SC.yaml").exists())
        for url in links.urls:
            self.assertNotIn("/blob/", url)
        self.assertFalse((self.root / "dist/sitemap-index.xml").exists())
        site = f"https://{domain}"
        self.assertNotIn(site, html)
        self.assertNotIn("<vercel-analytics", html)
        self.assertIn("release build", build(False, False, VERCEL_ENV="production"))
        for invalid in ("", "example.org/unexpected"):
            self.assertIn(
                "invalid Vercel production domain",
                build(True, False, VERCEL_ENV="production", VERCEL_PROJECT_PRODUCTION_URL=invalid),
            )
        build(True, VERCEL_ENV="production")
        self.assertIn(
            site + "/sitemap-0.xml", (self.root / "dist/sitemap-index.xml").read_text()
        )
        self.assertIn(
            site + "/observation/", (self.root / "dist/sitemap-0.xml").read_text()
        )
        draft_html = (self.root / "dist/observation/index.html").read_text()
        self.assertEqual(draft_html.count("<vercel-analytics"), 1)
        self.assertIn(f'rel="canonical" href="{site}/observation/"', draft_html)
        self.assertIn("No technical approval", draft_html)
        self.assertIn(f"/blob/{oid}/research/evidence/EV-HISTORY.yaml", draft_html)
        self.assertIn("https://example.invalid/exercise", draft_html)
        self.assertNotIn("PUB-HISTORY", draft_html)
        for name in ["SC", "NC", "TX", "HISTORY", "ASPRS"]:
            html = (self.root / f"dist/{name.lower()}/index.html").read_text()
            for prefix in ["EV", "REC", "CMP", "PUB", "SRC"]:
                self.assertIn(f"/blob/{oid}/research/reports/{prefix}-{name}.md", html)
            self.assertIn(f"/blob/{oid}/research/evidence/EV-{name}.yaml", html)
            self.assertIn("https://example.invalid/exercise", html)
            self.assertIn("Section 1, page 2", html)
            self.assertIn("2001-01-02", html)
        index = (self.root / "dist/research/index.html").read_text()
        self.assertEqual(index.count("<vercel-analytics"), 1)
        for keyword in ("Simulated TX", "Training", "SUB-INTERVAL"):
            self.assertIn(keyword, index)
        for route in ("src/pages/guidance.md", "public/bypass.html"):
            unsafe = self.root / route
            unsafe.parent.mkdir(exist_ok=True)
            unsafe.write_text("Undeclared content")
            self.assertIn("unreviewed route", build(False, False))
            unsafe.unlink()
        renderer = self.root / "src/components/ManualContent.astro"
        original = renderer.read_text()
        renderer.write_text(original + "\n")
        self.assertIn("differ from pinned", build(True, False))
        renderer.write_text(original)
        file = self.data / "sources/SRC-SC.yaml"
        file.write_text(file.read_text() + "\n")
        self.assertIn("differ from pinned", build(True, False))
        self.change("EV-SC", source="SRC-UNKNOWN")
        self.assertIn("unknown reference", build(False, False))
