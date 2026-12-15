"""Public HTTPS retrieval. No redirects, proxy, credential or query support."""

import hashlib
import ipaddress
import json
import socket
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from email.message import Message
from html.parser import HTMLParser
from pathlib import Path

from pydantic import TypeAdapter

from scripts.research import Digest, Identity, Model, SourceID, Text, records

LIMIT = 20 * 1024 * 1024
CACHE = Path(".local-sources")


class SourceUnavailable(ValueError):
    """The approved publisher could not supply usable bytes within broker limits."""


class ManualExtract(Model):
    author: Identity
    method: Text
    extract_sha256: Digest


class Extract(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = False

    def handle_data(self, data):
        if not self.hidden and data.strip():
            self.lines.append(data.strip())


def download(url, host, address):
    with tempfile.TemporaryDirectory() as tmp:
        body = Path(tmp) / "body"
        result = subprocess.run(
            [
                "curl",
                "-q",
                "--silent",
                "--fail",
                "--globoff",
                "--noproxy",
                "*",
                "--proto",
                "=https",
                "--max-time",
                "45",
                "--max-filesize",
                str(LIMIT),
                "--resolve",
                f"{host}:443:{address}",
                "-o",
                str(body),
                "-w",
                "%{http_code}\n%{content_type}",
                url,
            ],
            check=False,
            capture_output=True,
        )
        status, _, mime = result.stdout.decode("latin1").partition("\n")
        if result.returncode or status != "200":
            # Keep local write, TLS and tool failures separate from absent content.
            if result.returncode not in (0, 7, 18, 22, 28, 52, 55, 56, 63):
                raise OSError("broker transport or local tool failure")
            raise SourceUnavailable(
                f"retrieval failed (HTTP {status[:3]}, curl {result.returncode})"
            )
        with body.open("rb") as stream:
            data = stream.read(LIMIT + 1)
        if not data or len(data) > LIMIT:
            raise SourceUnavailable("empty or oversized response")
        return data, mime


def extract(data, mime):
    header = Message()
    header["Content-Type"] = mime
    kind = header.get_content_type() if mime else "application/octet-stream"
    charset = header.get_content_charset()
    if (
        kind not in ("text/plain", "text/html")
        or b"\0" in data
        or data.startswith(b"%PDF")
    ):
        return kind, charset, "manual-required", None
    if (
        not charset
        and kind == "text/html"
        and b'<meta http-equiv=content-type content="text/html; charset=windows-1252">'
        in data[:1024].lower()
    ):
        charset = "windows-1252"
    encoding = charset or "utf-8"
    if encoding not in (
        "utf-8",
        "utf8",
        "ascii",
        "us-ascii",
        "iso-8859-1",
        "windows-1252",
    ):
        return kind, charset, "unsupported-encoding", None
    try:
        text = data.decode(encoding, errors="strict")
    except UnicodeError:
        return kind, encoding, "decoding-failed", None
    if kind == "text/html":
        parser = Extract()
        parser.feed(text)
        text = "\n".join(parser.lines)
    return kind, encoding, "html-text" if kind == "text/html" else "plain-text", text


def safe(path):
    if path.resolve() != path.absolute():
        raise ValueError("symlink in source cache")
    return path


def fetch(source):
    url = source.url
    host = url.host
    if (
        url.scheme != "https"
        or url.port != 443
        or host
        not in Path("docs/publishers.txt").read_text(encoding="utf-8").splitlines()
    ):
        raise ValueError("Expected an approved HTTPS publisher")
    base = safe(CACHE / source.id)
    base.mkdir(parents=True, exist_ok=True)
    log = {
        "id": source.id,
        "original_url": str(url),
        "final_url": str(url),
        "retrieved": datetime.now(UTC).isoformat(),
        "outcome": "failed",
    }
    try:
        try:
            address = socket.gethostbyname(host)
        except socket.gaierror as exc:
            # A temporary resolver failure is infrastructure, not an absent name.
            if exc.errno != socket.EAI_NONAME:
                raise
            raise SourceUnavailable("publisher lookup failed") from None
        ip = ipaddress.ip_address(address)
        if not ip.is_global or ip.is_multicast:
            raise ValueError("Expected a public address")
        data, mime = download(str(url), host, address)
        digest = hashlib.sha256(data).hexdigest()
        kind, encoding, method, text = extract(data, mime)
        automatic = text.encode("utf-8") if text else None
        log.update(
            automated_extract_sha256=hashlib.sha256(automatic).hexdigest()
            if automatic
            else None,
            content_type=kind,
            encoding=encoding,
            extraction=method,
            sha256=digest,
            size=len(data),
        )
        folder = safe(base / digest)
        folder.mkdir(exist_ok=True)
        for name, content in [
            ("original", data),
            ("extract.txt", automatic),
        ]:
            target = safe(folder / name)
            if content and not target.exists():
                with target.open("xb") as f:
                    f.write(content)
        if (folder / "original").read_bytes() != data:
            raise ValueError("cached original mismatch")
        log["outcome"] = "success"
        with safe(folder / "retrieval.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(log) + "\n")
        return folder
    finally:
        with safe(base / "attempts.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(log) + "\n")


def packet(source, digest, extract_digest):
    TypeAdapter(Digest).validate_python(digest)
    if source.digest != digest or source.sharing != "public":
        raise ValueError("packet requires matching registered public source digest")
    folder = CACHE / source.id / digest
    original = safe(folder / "original").read_bytes()
    metadata = json.loads(
        safe(folder / "retrieval.jsonl").read_text(encoding="utf-8").splitlines()[-1]
    )
    if (
        metadata["id"] != source.id
        or metadata["sha256"] != digest
        or metadata["size"] != len(original)
        or metadata["outcome"] != "success"
        or metadata["original_url"] != str(source.url)
        or metadata["final_url"] != str(source.url)
        or hashlib.sha256(original).hexdigest() != digest
    ):
        raise ValueError("packet provenance mismatch")
    text = safe(folder / "extract.txt").read_bytes().decode("utf-8")
    if hashlib.sha256(text.encode()).hexdigest() != extract_digest:
        raise ValueError("extract digest mismatch")
    if not text.strip() or "\0" in text:
        raise ValueError("invalid text extract")
    # Reproduce the automated bytes from the original, including for older
    # retrievals where the log did not yet contain a separate extraction hash.
    mime = metadata["content_type"]
    if metadata["encoding"]:
        mime += f"; charset={metadata['encoding']}"
    _, _, method, generated = extract(original, mime)
    automatic_hash = (
        hashlib.sha256(generated.encode()).hexdigest() if generated else None
    )
    if metadata.get("automated_extract_sha256", automatic_hash) != automatic_hash:
        raise ValueError("automated extraction digest mismatch")
    provenance = {
        k: metadata[k]
        for k in (
            "id",
            "sha256",
            "size",
            "outcome",
            "original_url",
            "final_url",
            "retrieved",
            "content_type",
            "encoding",
        )
    }
    provenance.update(extraction=method, automated_extract_sha256=automatic_hash)
    if extract_digest != automatic_hash:
        path = safe(folder / "manual.json")
        if not path.is_file():
            raise ValueError("modified or manual extract requires manual.json")
        manual = ManualExtract.model_validate_json(path.read_bytes())
        if manual.extract_sha256 != extract_digest:
            raise ValueError("manual extraction digest mismatch")
        provenance.update(
            extraction="modified" if automatic_hash else "manual",
            automated_extraction=method,
            manual=manual.model_dump(),
        )
    return {"metadata": provenance, "extract_sha256": extract_digest, "text": text}


if __name__ == "__main__":
    key = TypeAdapter(SourceID).validate_python(sys.argv[1])
    print(fetch(records(Path("research"))[key]))
