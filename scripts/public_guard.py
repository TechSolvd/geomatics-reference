"""Inspect actual Git index blobs before committing or building a public checkout."""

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


def check_index():
    import sys

    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / "research"
        for entry in subprocess.check_output(
            ["git", "ls-files", "--stage", "-z"]
        ).split(b"\0"):
            if not entry:
                continue
            meta, name = entry.decode("utf-8").split("\t", 1)
            mode, oid, stage = meta.split()
            if mode not in ("100644", "100755") or stage != "0":
                raise ValueError(f"{name}: regular files only")
            content = subprocess.check_output(
                ["git", "--no-replace-objects", "cat-file", "blob", oid]
            )
            inspect_file(name, content)
            if name.startswith("research/"):
                target = Path(folder) / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
        if "--scan" not in sys.argv:
            from scripts.publication import reports
            from scripts.research import check_graph, records

            data = records(root)
            check_graph(data)
            reports(root, data)


if __name__ == "__main__":
    check_index()
