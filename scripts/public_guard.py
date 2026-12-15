"""Inspect the staged index or every commit proposed for public disclosure."""

import argparse
import re
import subprocess
import tempfile
from pathlib import Path

BLOCKED = re.compile(
    rb"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----|(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{30,}|(?:AKIA|ASIA)[A-Z0-9]{16}|sk-(?:proj-)?[A-Za-z0-9_-]{32,}"
)
SENSITIVE = re.compile(
    rb"(?im)^\s*(?:confidential|proprietary|internal use only|do not distribute|commercially licensed)\b|[?&](?:access_token|api[_-]?key|signature|password|token|x-amz-signature)="
)


def inspect_file(name, content):
    path = Path(name.lower())
    if (
        set(path.parts)
        & {
            ".local-sources",
            ".aws",
            "auth.json",
            ".credentials.json",
            ".ssh",
            "credentials",
            "node_modules",
            ".venv",
        }
        or path.name.startswith(".env")
        or path.suffix
        in {
            ".doc",
            ".docx",
            ".pdf",
            ".zip",
            ".xls",
            ".xlsx",
            ".pem",
            ".key",
            ".p12",
            ".pfx",
            ".tar",
            ".gz",
            ".pptx",
        }
        or content.startswith((b"%PDF", b"PK\x03\x04"))
        or b"\0" in content
        or BLOCKED.search(content)
        or SENSITIVE.search(content)
    ):
        raise ValueError(
            f"{name}: possible restricted material, remove and review privately"
        )
    content.decode("utf-8")


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])


def inspect_tree(commit, seen, scan_only):
    """Read immutable blobs directly. Never check out or execute a prior revision."""
    entries = (
        git("ls-tree", "-r", "-z", commit)
        if commit
        else git("ls-files", "--stage", "-z")
    )
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / "research"
        for entry in entries.split(b"\0"):
            if not entry:
                continue
            meta, name = entry.decode("utf-8").split("\t", 1)
            if commit:
                mode, kind, oid = meta.split()
                regular = kind == "blob"
            else:
                mode, oid, stage = meta.split()
                regular = stage == "0"
            if (
                not regular
                or mode not in ("100644", "100755")
                or Path(name).is_absolute()
                or ".." in Path(name).parts
            ):
                raise ValueError(f"{name}: regular files only")
            materialize = not scan_only and name.startswith("research/")
            if (name, oid) in seen and not materialize:
                continue
            content = git("cat-file", "blob", oid)
            inspect_file(name, content)
            seen.add((name, oid))
            if materialize:
                target = Path(folder) / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
        if not scan_only:
            from scripts.publication import reports
            from scripts.research import check_graph, records

            data = records(root)
            check_graph(data)
            reports(root, data)


def check_history(base, revision, *, scan_only=False):
    if base == revision or not all(
        re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", oid) for oid in (base, revision)
    ):
        raise ValueError("Expected distinct full commit identifiers")
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("Complete history required for disclosure review")
    seen = set()
    for commit in git("rev-list", f"{base}..{revision}").decode().splitlines():
        inspect_file("commit.txt", git("cat-file", "commit", commit))
        inspect_tree(commit, seen, scan_only)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scan",
        action="store_true",
        help="Only run the standard-library disclosure checks",
    )
    parser.add_argument("--history", nargs=2, metavar=("BASE", "HEAD"))
    args = parser.parse_args()
    if args.history:
        check_history(*args.history, scan_only=args.scan)
    else:
        inspect_tree(None, set(), args.scan)
