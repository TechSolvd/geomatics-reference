import tempfile
import unittest
from pathlib import Path

from scripts.links import check_sidebar


class SidebarTest(unittest.TestCase):
    def test_links_in_body_do_not_replace_sidebar_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            routes = ("practice/west/haw", "federal/control", "chapters/units")
            for route in routes:
                folder = root / route
                folder.mkdir(parents=True)
                (folder / "index.html").touch()
            links = "".join(f'<a href="/{route}/">Link</a>' for route in routes)
            nav = '<nav id="celestia-sidebar-nav"><a href="/research/progress/">Progress</a>'
            home = root / "index.html"
            home.write_text(nav + "</nav>" + links)
            with self.assertRaisesRegex(ValueError, "missing sidebar routes"):
                check_sidebar(root)
            home.write_text(nav + links + "</nav>")
            check_sidebar(root)
