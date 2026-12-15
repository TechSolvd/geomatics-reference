import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.compare import compare
from scripts.links import check
from scripts.research import records
from scripts.source import Extract, fetch


class Controls(unittest.TestCase):
    def test_internal_links(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            page = root / "index.html"
            for url in ["/missing/", "#absent"]:
                page.write_text(f'<a href="{url}">broken</a>')
                with self.assertRaisesRegex(ValueError, "broken link"):
                    check(root, [page], True)
            page.write_text('<a id="example" href="/#example">ok</a>')
            check(root, [page], True)

    def test_comparison(self):
        data = records(Path("tests/fixtures/valid"))
        self.assertEqual(len(list(compare(data, "Observation intervals"))), 1)
        data["EV-DEMO"].status = "disputed"
        self.assertEqual(list(compare(data, "Observation intervals")), [])

    def test_retrieval(self):
        source = records(Path("tests/fixtures/valid"))["SRC-DEMO"]
        with patch("socket.gethostbyname") as dns, patch("subprocess.run") as run:
            with self.assertRaisesRegex(ValueError, "approved"):
                fetch(source)
            dns.assert_not_called()
            with patch("pathlib.Path.read_text", return_value="example.invalid"):
                dns.return_value = "127.0.0.1"
                with self.assertRaisesRegex(ValueError, "public"):
                    fetch(source)
                run.assert_not_called()
                dns.return_value = "8.8.8.8"
                run.return_value.stdout = b"Redirect302"
                with self.assertRaisesRegex(ValueError, "manually"):
                    fetch(source)
        parser = Extract()
        parser.feed("<p>Test &amp; example</p>")
        self.assertEqual(parser.lines, ["Test & example"])

    def test_hooks(self):
        hooks = Path(".githooks").resolve()
        with tempfile.TemporaryDirectory() as folder:

            def run(*args):
                return subprocess.run(
                    args, cwd=folder, check=False, capture_output=True
                ).returncode

            self.assertEqual(run("git", "init", "-b", "main"), 0)
            self.assertNotEqual(run(hooks / "pre-commit"), 0)
            self.assertEqual(run("git", "switch", "-c", "docs/pilot"), 0)
            self.assertEqual(run(hooks / "pre-commit"), 0)
            msg = Path(folder) / "msg"
            msg.write_text("bad subject")
            self.assertNotEqual(run(hooks / "commit-msg", msg), 0)
            msg.write_text("docs: register pilot")
            self.assertEqual(run(hooks / "commit-msg", msg), 0)
