"""Derive reports and a disposable site catalog from the validated exchange files."""

import json
import os
import subprocess
import sys
from pathlib import Path

from scripts.research import (
    TYPES,
    dependencies,
    page_digest,
    read_page,
    records,
    review_digest,
    validate,
)

REPOSITORY = "TechSolvd/geomatics-reference"


def directory(item):
    return next(folder for folder, kind in TYPES.items() if isinstance(item, kind))


def report(item):
    lines = [
        f"# Research record {item.id}",
        "",
        f"Disposition **{item.status}**",
        "",
        "This report documents a research decision. Only reviewed manual pages provide guidance.",
        "",
        f"[Canonical YAML](../{directory(item)}/{item.id}.yaml)",
        "",
    ]
    for key, value in item.model_dump(mode="json", exclude_none=True).items():
        if isinstance(value, (list, dict)):
            value = json.dumps(value, ensure_ascii=False, indent=2)
        lines.extend([f"## {key.replace('_', ' ').capitalize()}", ""])
        lines.extend("    " + line if line else "" for line in str(value).splitlines())
        lines.append("")
    return "\n".join(lines)


def reports(root, data, write=False):
    folder = root / "reports"
    if write:
        folder.mkdir(exist_ok=True)
    for key, item in data.items():
        path = folder / f"{key}.md"
        if write:
            path.write_text(report(item), encoding="utf-8")
        if not path.exists() or path.read_text(encoding="utf-8") != report(item):
            raise ValueError(f"{key}: stale or missing report, run just reports")
    if any(p.stem not in data for p in folder.glob("*.md")):
        raise ValueError("orphan report")


def release_revision():
    # Gitless builds and local branches intentionally use local record links.
    if os.environ.get("MANUAL_RELEASE") != "1":
        return None

    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", *args])

    url = git("remote", "get-url", "origin").decode().strip().removesuffix(".git")
    if url not in (f"https://github.com/{REPOSITORY}", f"git@github.com:{REPOSITORY}"):
        raise ValueError("unexpected release remote")
    oid = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    if oid != git("rev-parse", "--verify", "refs/remotes/origin/main").decode().strip():
        raise ValueError("release must match fetched origin/main")
    roots = ["research", "src/content/docs"]
    tracked = set(
        git("ls-tree", "-r", "--name-only", "-z", oid, "--", *roots)
        .decode()
        .split("\0")[:-1]
    )
    current = {
        p.as_posix() for root in roots for p in Path(root).rglob("*") if p.is_file()
    }
    if current != tracked or any(
        git("cat-file", "blob", f"{oid}:{name}") != Path(name).read_bytes()
        for name in current
    ):
        raise ValueError("release inputs differ from pinned commit")
    return oid


def catalog(data, revision):
    base = "https://github.com/" + REPOSITORY
    entries = {}
    for key, item in data.items():
        path = f"research/{directory(item)}/{key}.yaml"
        doc = f"research/reports/{key}.md"
        entries[key] = {
            **item.model_dump(mode="json"),
            "path": path,
            "support": dependencies(item),
            "record": f"{base}/blob/{revision}/{path}"
            if revision
            else f"/records/{key}.yaml",
            "report": f"{base}/blob/{revision}/{doc}"
            if revision
            else f"/records/{key}.md",
            "history": f"{base}/commits/main/{path}" if revision else None,
        }
    return {"base": base, "revision": revision, "entries": entries}


def main():
    root = Path("research")
    mode = sys.argv[1]
    if mode == "digests":
        data = records(root, preparing=True)
        for path in Path("src/content/docs").rglob("*.md"):
            page, body = read_page(path)
            if page.proof:
                fingerprint = page_digest(page, body)
                print(path, "content_digest", fingerprint)
                if page.proof in data:
                    data[page.proof].content_digest = fingerprint
        for key, item in data.items():
            if item.review_digest:
                print(key, "review_digest", review_digest(item, data))
        return
    data = validate()
    reports(root, data, mode == "reports")
    if mode == "site":
        path = Path(".generated/catalog.json")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(catalog(data, release_revision())), encoding="utf-8")


if __name__ == "__main__":
    main()
