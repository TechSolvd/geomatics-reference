"""Retrieve one approved public HTTPS document, without redirects or credentials."""

import hashlib
import ipaddress
import socket
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

from scripts.research import Source, records


class Extract(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines = []

    def handle_data(self, data):
        if data.strip():
            self.lines.append(data.strip())


def fetch(source):
    url = source.url
    host = url.host
    if (
        url.scheme != "https"
        or url.port != 443
        or url.username
        or url.password
        or host not in Path("docs/publishers.txt").read_text().splitlines()
    ):
        raise ValueError("Expected an approved HTTPS publisher")
    address = socket.gethostbyname(host)
    if not ipaddress.ip_address(address).is_global:
        raise ValueError("Expected a public address")
    response = subprocess.run(
        [
            "curl",
            "-q",
            "--silent",
            "--show-error",
            "--fail",
            "--globoff",
            "--noproxy",
            "*",
            "--proto",
            "=https",
            "--max-time",
            "45",
            "--max-filesize",
            "20971520",
            "--resolve",
            f"{host}:443:{address}",
            "-w",
            "%{http_code}",
            str(url),
        ],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    if response[-3:] != b"200":
        raise ValueError("Check the official URL manually")
    data = response[:-3]
    digest = hashlib.sha256(data).hexdigest()
    folder = Path(".local-sources") / source.id / digest
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "original").write_bytes(data)
    if not data.startswith(b"%PDF"):
        parser = Extract()
        parser.feed(data.decode("utf-8", errors="replace"))
        (folder / "extract.txt").write_text("\n".join(parser.lines))
    print(folder)


if __name__ == "__main__":
    source = records(Path("research"))[sys.argv[1]]
    if not isinstance(source, Source):
        sys.exit("Expected a source ID")
    fetch(source)
