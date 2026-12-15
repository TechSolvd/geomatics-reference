import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.compare import compare
from scripts.links import check
from scripts.research import records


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
        self.assertEqual(len(list(compare(data, "SUB-INTERVAL"))), 1)
        data["EV-DEMO"].status = "disputed"
        self.assertEqual(list(compare(data, "SUB-INTERVAL")), [])

    def test_hooks(self):
        hooks = Path(".githooks").resolve()
        with tempfile.TemporaryDirectory() as folder:

            def run(*args):
                return subprocess.run(
                    args, cwd=folder, check=False, capture_output=True
                ).returncode

            self.assertEqual(run("git", "init", "-b", "main"), 0)
            self.assertNotEqual(run(hooks / "pre-commit"), 0)
            self.assertEqual(run("git", "switch", "-c", "research/pilot"), 0)
            self.assertEqual(run(hooks / "pre-commit"), 0)
            msg = Path(folder) / "msg"
            msg.write_text("bad subject")
            self.assertNotEqual(run(hooks / "commit-msg", msg), 0)
            msg.write_text("research(pilot): register source")
            self.assertEqual(run(hooks / "commit-msg", msg), 0)
