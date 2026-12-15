"""Select original pages or lines under a trusted coordinator's explicit instructions."""

import hashlib
import subprocess
from pathlib import Path

from pydantic import Field, StrictInt

from scripts.research import Model
from scripts.source import extract, safe


class Selection(Model):
    # One-based inclusive ranges. PDF ranges are physical pages.
    ranges: list[tuple[StrictInt, StrictInt]] = Field(min_length=1, max_length=40)
    visible_match: bool = False
    pdf_lines: list[tuple[StrictInt, StrictInt]] = Field(
        default_factory=list, max_length=20
    )


def pdf_pages(data, start, end, raw_order=False):
    # No network, checkout, credentials, home directory or writable host mount.
    return (
        subprocess.run(
            [
                "bwrap",
                "--unshare-all",
                "--die-with-parent",
                "--new-session",
                "--clearenv",
                "--ro-bind",
                "/usr",
                "/usr",
                "--symlink",
                "usr/lib",
                "/lib",
                "--symlink",
                "usr/lib",
                "/lib64",
                "--tmpfs",
                "/tmp",
                "--setenv",
                "LC_ALL",
                "C.UTF-8",
                "/usr/bin/pdftotext",
                "-raw" if raw_order else "-layout",
                "-f",
                str(start),
                "-l",
                str(end),
                "-",
                "-",
            ],
            input=data,
            capture_output=True,
            check=True,
            timeout=25,
        )
        .stdout.decode("utf-8")
        .split("\f")[:-1]
    )


def excerpt(folder: Path, source, raw, meta, selection):
    pdf = raw.startswith(b"%PDF-") and meta["content_type"] == "application/pdf"
    text = None
    if not pdf:
        mime = meta["content_type"]
        if meta["encoding"]:
            mime += "; charset=" + meta["encoding"]
        text = extract(raw, mime)[3]
        if not text:
            raise ValueError("unsupported text encoding")
    if meta["sha256"] != source.digest:
        if pdf or not selection.visible_match or meta["content_type"] != "text/html":
            raise ValueError("changed original")
        # Reparse the registered bytes, never a cached or researcher-edited extract.
        archived = safe(folder.parent / source.digest / "original").read_bytes()
        if (
            hashlib.sha256(archived).hexdigest() != source.digest
            or extract(archived, mime)[3] != text
        ):
            raise ValueError("changed source text")
        meta["registered_sha256"] = source.digest
        meta["visible_sha256"] = hashlib.sha256(text.encode()).hexdigest()
    lines = text.splitlines() if text else []
    segments = []
    if selection.pdf_lines:
        if not pdf or len(selection.ranges) != 1:
            raise ValueError("expected one PDF span for line selection")
        start, end = selection.ranges[0]
        if start < 1 or end < start or end - start >= 40:
            raise ValueError("invalid page range")
        pages = pdf_pages(raw, start, end, True)
        if len(pages) != end - start + 1:
            raise ValueError("incomplete extraction")
        lines = "".join(pages).splitlines()
        segments.append(f"[PDF pages {start}-{end}, raw text order]")
        pdf = False
    for start, end in selection.pdf_lines or selection.ranges:
        if start < 1 or end < start or end - start >= (40 if pdf else 2000):
            raise ValueError("invalid excerpt range")
        parts = pdf_pages(raw, start, end) if pdf else lines[start - 1 : end]
        if len(parts) != end - start + 1 or not any(p.strip() for p in parts):
            raise ValueError("missing original context")
        segments.append(
            f"[{'PDF pages' if pdf else 'lines'} {start}-{end}]\n" + "\n".join(parts)
        )
    if source.sharing == "excerpt-only" and len(" ".join(segments).split()) > 300:
        raise ValueError("excerpt exceeds sharing ceiling")
    meta["selection"] = selection.model_dump()
    return "\n".join(segments)
