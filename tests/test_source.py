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
from scripts.source import SourceUnavailable, download, extract, fetch, packet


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

    def test_access_vs_infrastructure(self):
        for code, status, error in (
            (22, b"403", SourceUnavailable),
            (22, b"503", SourceUnavailable),
            (28, b"000", SourceUnavailable),
            (7, b"000", SourceUnavailable),
            (6, b"000", OSError),  # curl DNS error despite address pinning.
            (23, b"200", OSError),  # Local write failure.
            (60, b"000", OSError),  # TLS trust failure.
        ):
            with (
                self.subTest(code=code, status=status),
                patch(
                    "subprocess.run",
                    return_value=subprocess.CompletedProcess([], code, status),
                ),
                self.assertRaises(error),
            ):
                download("https://example.invalid", "example.invalid", "8.8.8.8")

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
            auto_sha = hashlib.sha256(text.read_bytes()).hexdigest()
            with self.assertRaises(ValueError):
                packet(self.source, digest, auto_sha)
            self.source.digest = digest
            meta = packet(self.source, digest, auto_sha)["metadata"]
            self.assertEqual(meta["extraction"], "html-text")
            self.assertEqual(meta["automated_extract_sha256"], auto_sha)
            text.write_text("manual")
            sha = hashlib.sha256(b"manual").hexdigest()
            with self.assertRaisesRegex(ValueError, "manual.json"):
                packet(self.source, digest, sha)
            fetch(self.source)
            self.assertEqual(text.read_text(), "manual")
        latest = json.loads((folder / "retrieval.jsonl").read_text().splitlines()[-1])
        self.assertEqual(latest["automated_extract_sha256"], auto_sha)
        with self.assertRaisesRegex(ValueError, "manual.json"):
            packet(self.source, digest, sha)
        manual = {
            "author": "test-transcriber",
            "method": "Checked transcription",
            "extract_sha256": sha,
        }
        (folder / "manual.json").write_text(json.dumps(manual))
        meta = packet(self.source, digest, sha)["metadata"]
        self.assertEqual(meta["final_url"], meta["original_url"])
        self.assertEqual(meta["size"], len(data))
        self.assertEqual(meta["extraction"], "modified")
        self.assertEqual(meta["automated_extraction"], "html-text")
        self.assertEqual(meta["automated_extract_sha256"], auto_sha)
        self.assertEqual(meta["manual"], manual)
        self.assertIn("retrieved", meta)
        with self.assertRaises(ValueError):
            packet(self.source, digest, "0" * 64)
        (folder / "original").write_bytes(b"altered")
        with self.assertRaises(ValueError):
            packet(self.source, digest, sha)

    def test_manual_binary_extract(self):
        from pydantic import HttpUrl

        host = Path("docs/publishers.txt").read_text().splitlines()[0]
        self.source.url = HttpUrl("https://" + host + "/example")
        original = b"%PDF synthetic marker"
        digest = hashlib.sha256(original).hexdigest()
        self.source.digest = digest
        with (
            patch("socket.gethostbyname", return_value="8.8.8.8"),
            patch(
                "scripts.source.download", return_value=(original, "application/pdf")
            ),
        ):
            folder = fetch(self.source)
        self.assertFalse((folder / "extract.txt").exists())
        manual_file = folder / "manual.json"
        text = folder / "extract.txt"
        text.write_bytes(b"transcribed")
        sha = hashlib.sha256(text.read_bytes()).hexdigest()
        for entry in [
            {"author": "reader", "method": "", "extract_sha256": sha},
            {"method": "manual reading", "extract_sha256": sha},
            {
                "author": "reader",
                "method": "manual reading",
                "extract_sha256": "a" * 64,
            },
        ]:
            manual_file.write_text(json.dumps(entry))
            with self.assertRaises(ValueError):
                packet(self.source, digest, sha)
        manual_file.write_text(
            json.dumps(
                {"author": "reader", "method": "manual reading", "extract_sha256": sha}
            )
        )
        meta = packet(self.source, digest, sha)["metadata"]
        self.assertEqual(meta["extraction"], "manual")
        self.assertIsNone(meta["automated_extract_sha256"])
        self.assertEqual(meta["automated_extraction"], "manual-required")
        self.assertEqual(meta["manual"]["author"], "reader")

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
