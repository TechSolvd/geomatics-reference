import hashlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.excerpts import Selection, excerpt
from scripts.source import extract


class Windows(unittest.TestCase):
    def test_reacquisition(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = b"<p>Example</p>"
            sha = hashlib.sha256(original).hexdigest()
            folder = Path(tmp) / "fresh"
            old = folder.parent / sha
            old.mkdir()
            (old / "original").write_bytes(original)
            src = SimpleNamespace(digest=sha, sharing="public")
            meta = {"content_type": "text/html", "encoding": "utf-8", "sha256": "other"}
            sel = Selection(ranges=[(1, 1)])
            with self.assertRaises(ValueError):
                excerpt(folder, src, original, meta, sel)
            sel.visible_match = True
            self.assertIn(
                "Example",
                excerpt(folder, src, original + b"<!--different-->", meta, sel),
            )
            with self.assertRaises(ValueError):
                excerpt(folder, src, b"Different", meta, sel)
            with self.assertRaises(ValueError):
                excerpt(
                    folder,
                    src,
                    original,
                    meta,
                    Selection(ranges=[(1, 2)], visible_match=True),
                )
            self.assertEqual(
                extract(
                    b'<meta http-equiv=Content-Type content="text/html; charset=windows-1252">\x93x\x94',
                    "text/html",
                )[3],
                "“x”",
            )

    def test_pages(self):
        src = SimpleNamespace(digest="sha", sharing="excerpt-only")
        meta = {"content_type": "application/pdf", "sha256": "sha"}
        sel = Selection(ranges=[(1, 1)], pdf_lines=[(2, 2)])
        with patch(
            "scripts.excerpts.pdf_pages", return_value=["skip\nexcerpt\nend"]
        ) as pages:
            result = excerpt(None, src, b"%PDF-1", meta, sel)
            self.assertIn("excerpt", result)
            self.assertNotIn("skip", result)
            pages.return_value = ["skip\n" + "word " * 301]
            with self.assertRaises(ValueError):
                excerpt(None, src, b"%PDF-1", meta, sel)
            pages.return_value = []
            with self.assertRaises(ValueError):
                excerpt(None, src, b"%PDF-1", meta, sel)

    def test_only_verified_reports_are_collapsed(self):
        from scripts.publication import report
        from scripts.research import Source, read_yaml
        from scripts.review import collapse_reports

        path = "research/sources/SRC-DEMO.yaml"
        raw = Path("tests/fixtures/valid/sources/SRC-DEMO.yaml").read_text()
        name = "research/reports/SRC-DEMO.md"
        body = report(Source.model_validate(read_yaml(raw)))
        self.assertIn("SHA256", collapse_reports({name: body, path: raw})[name])
        for inputs in [{name: body}, {name: body + "extra", path: raw}]:
            with self.assertRaises(ValueError):
                collapse_reports(inputs)

    def test_isolated_parser(self):
        from scripts.excerpts import pdf_pages

        with patch("scripts.excerpts.subprocess.run") as runner:
            runner.return_value.stdout = b"Page one\f"
            self.assertEqual(pdf_pages(b"fixture", 1, 1), ["Page one"])
            command = runner.call_args.args[0]
            self.assertEqual(command[0], "bwrap")
            self.assertIn("--unshare-all", command)
            self.assertIn("--clearenv", command)
            self.assertNotIn("--share-net", command)
            self.assertNotIn("--bind", command)
            self.assertEqual(runner.call_args.kwargs["input"], b"fixture")
