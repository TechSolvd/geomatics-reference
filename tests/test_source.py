import hashlib
import json
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

from scripts.research import records
from scripts.source import download, extract, fetch, packet


class Retrieval(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cache = Path(temp.name)
        cache = patch("scripts.source.CACHE", self.cache)
        cache.start()
        self.addCleanup(cache.stop)
        self.source = records(Path("tests/fixtures/valid"))["SRC-DEMO"]

    def test_restrictions(self):
        with patch("socket.gethostbyname") as dns, patch("subprocess.run") as run:
            with self.assertRaisesRegex(ValueError, "approved"):
                fetch(self.source)
            dns.assert_not_called()
            with patch("pathlib.Path.read_text", return_value="example.invalid"):
                dns.return_value = "127.0.0.1"
                with self.assertRaisesRegex(ValueError, "public"):
                    fetch(self.source)
                run.assert_not_called()
                dns.return_value = "8.8.8.8"
                run.return_value.stdout = b"302\ntext/html"
                run.return_value.returncode = 0
                with self.assertRaisesRegex(ValueError, "retrieval failed"):
                    fetch(self.source)
                args = run.call_args.args[0]
                for flag in [
                    "--resolve",
                    "--noproxy",
                    "--proto",
                    "=https",
                    "-q",
                    "--max-filesize",
                ]:
                    self.assertIn(flag, args)
                self.assertNotIn("-L", args)
        self.assertEqual(
            json.loads(
                (self.cache / "SRC-DEMO/attempts.jsonl").read_text().splitlines()[-1]
            )["outcome"],
            "failed",
        )

    def test_success_and_packet(self):
        from pydantic import HttpUrl

        host = Path("docs/publishers.txt").read_text().splitlines()[0]
        self.source.url = HttpUrl("https://" + host + "/example")
        data = b"<p>Test &amp; caf\xe9</p>"
        digest = hashlib.sha256(data).hexdigest()

        def respond(cmd, **kwargs):
            Path(cmd[cmd.index("-o") + 1]).write_bytes(data)
            return subprocess.CompletedProcess(
                cmd, 0, b"200\ntext/html; charset=iso-8859-1"
            )

        with (
            patch("socket.gethostbyname", return_value="8.8.8.8"),
            patch("subprocess.run", side_effect=respond),
        ):
            folder = fetch(self.source)
            text = folder / "extract.txt"
            self.assertEqual(text.read_text(), "Test & café")
            text.write_text("manual")
            fetch(self.source)
            self.assertEqual(text.read_text(), "manual")
        sha = hashlib.sha256(b"manual").hexdigest()
        with self.assertRaises(ValueError):
            packet(self.source, digest, sha)
        self.source.digest = digest
        meta = packet(self.source, digest, sha)["metadata"]
        self.assertEqual(meta["final_url"], meta["original_url"])
        self.assertEqual(meta["size"], len(data))
        self.assertEqual(meta["extraction"], "html-text")
        self.assertIn("retrieved", meta)
        with self.assertRaises(ValueError):
            packet(self.source, digest, "0" * 64)
        (folder / "original").write_bytes(b"altered")
        with self.assertRaises(ValueError):
            packet(self.source, digest, sha)

    def test_non_text(self):
        for data, kind in [
            (b"%PDF", "text/plain"),
            (b"\x00", "text/html"),
            (b"x", "image/png"),
            (b"x", "text/html;charset=unknown"),
            (b"\xff", "text/plain"),
        ]:
            self.assertIsNone(extract(data, kind)[-1])

    def test_curl_size_limit(self):
        # Exercise the installed curl transport over loopback only. The public broker
        # itself rejects HTTP and loopback, so its HTTPS policy is tested separately.
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                self.send_response(200)
                if self.path == "/known":
                    self.send_header("Content-Length", "8192")
                self.end_headers()
                self.wfile.write(b"x" * 8192)

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for route in ("known", "stream"):
                    response = subprocess.run(
                        [
                            "curl",
                            "-q",
                            "--silent",
                            "--noproxy",
                            "*",
                            "--max-time",
                            "5",
                            "--max-filesize",
                            "1024",
                            f"http://127.0.0.1:{server.server_port}/{route}",
                        ],
                        capture_output=True,
                        check=False,
                    )
                    self.assertEqual(response.returncode, 63)
                    self.assertLessEqual(len(response.stdout), 1024)
            finally:
                server.shutdown()
                thread.join()

    def test_defensive_size_check(self):
        def respond(cmd, **kwargs):
            Path(cmd[cmd.index("-o") + 1]).write_bytes(b"12345")
            return subprocess.CompletedProcess(cmd, 0, b"200\ntext/plain")

        with (
            patch("scripts.source.LIMIT", 4),
            patch("subprocess.run", side_effect=respond),
            self.assertRaisesRegex(ValueError, "oversized"),
        ):
            download("https://example.invalid/", "example.invalid", "8.8.8.8")
