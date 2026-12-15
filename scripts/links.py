"""Check local documentation links and rendered site routes/fragments offline."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from markdown_it import MarkdownIt


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            if key in ("href", "src") and value:
                self.urls.append(value)


def check(root, paths, rendered=False):
    pages = {}
    for path in paths:
        page = Links()
        text = path.read_text()
        page.feed(text if rendered else MarkdownIt().render(text))
        pages[path] = page
    for path, page in pages.items():
        for link in page.urls:
            url = urlsplit(urljoin("/" + path.relative_to(root).as_posix(), link))
            if url.scheme or url.netloc:
                continue
            target = root / unquote(url.path).lstrip("/")
            if not target.resolve().is_relative_to(root.resolve()):
                raise ValueError(f"{path}: unsafe link {link}")
            if rendered and target.is_dir():
                target /= "index.html"
            if not target.exists() or (
                rendered
                and url.fragment
                and target in pages
                and unquote(url.fragment) not in pages[target].ids
            ):
                raise ValueError(f"{path}: broken link {link}")


if __name__ == "__main__":
    check(Path("."), [*Path(".").glob("*.md"), *Path("docs").rglob("*.md")])
    check(Path("dist"), Path("dist").rglob("*.html"), True)
