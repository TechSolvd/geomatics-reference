"""Provider and Git interactions here are controlled fixtures. No real login."""

import hashlib
import json
import subprocess
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts.agent import launch
from scripts.research import read_yaml
from scripts.review import Resolution, next_cycle, originals, parse, run

OID = "a" * 64
BASE = "c" * 64
RESPONSE = {
    "task": "R1",
    "revision": OID,
    "summary": "Static fixture checked",
    "disposition": "approved",
    "findings": [],
    "examined_sources": [],
}
DEFECT = {
    "id": "H1",
    "summary": "issue",
    "evidence": "A:1 example",
    "severity": "high",
    "recommendation": "correct it",
}


def envelope(result=RESPONSE, **opts):
    return json.dumps(
        {
            "type": "result",
            "subtype": "success",
            "stop_reason": "end_turn",
            "is_error": False,
            "result": json.dumps(result),
        }
        | opts
    ).encode()


class Independent(unittest.TestCase):
    def test_transport(self):
        with (
            patch("scripts.agent.output", side_effect=["image", "cid", "[{}]"]),
            patch("scripts.agent.inspect_container") as inspect,
            patch("scripts.agent.subprocess.run") as invoke,
        ):
            invoke.return_value.stdout = envelope()
            self.assertEqual(
                launch("pinned", "claude", b"input", structured=True), envelope()
            )
            command = inspect.call_args.args[-1]
            self.assertEqual(command[-2:], ["--output-format", "json"])
            self.assertIn("--restricted", command)
            self.assertEqual(command[command.index("--tools") + 1], "")
            self.assertEqual(invoke.call_args_list[1].kwargs["input"], b"input")
            self.assertTrue(invoke.call_args_list[1].kwargs["capture_output"])
            self.assertEqual(
                invoke.call_args_list[-1].args[0], ["docker", "rm", "-f", "cid"]
            )

    def test_fail_closed(self):
        self.assertEqual(parse(envelope(), "R1", OID, {}), RESPONSE)
        for raw in [
            b"not JSON",
            envelope(stop_reason="max_tokens"),
            envelope(is_error=True),
            envelope(RESPONSE | {"revision": "d" * 64}),
            envelope(RESPONSE | {"task": "OTHER"}),
            envelope(RESPONSE | {"findings": [DEFECT]}),
            envelope(RESPONSE | {"disposition": "changes_required"}),
            envelope(
                RESPONSE
                | {"disposition": "changes_required", "findings": [DEFECT, DEFECT]}
            ),
        ]:
            with self.assertRaises(ValueError):
                parse(raw, "R1", OID, {})
        with self.assertRaisesRegex(ValueError, "partial"):
            parse(envelope(), "R1", OID, {"SRC-DEMO": {}})

    def test_history_and_remediation(self):
        args = Namespace(
            base=None,
            task="R1",
            revision=OID,
            paths=["A"],
            role="implementation",
            limit=3,
            criteria="Audit",
            decisions=None,
            image="trusted",
            source=[],
        )
        changes = RESPONSE | {"findings": [DEFECT], "disposition": "changes_required"}
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch(
                "scripts.review.git",
                side_effect=lambda *a: BASE if a[0] == "rev-parse" else "",
            ),
            patch(
                "scripts.review.snapshot",
                side_effect=lambda rev, paths: {
                    "revision": rev,
                    "files": {"A": "input"},
                },
            ),
            patch("scripts.review.launch") as provider,
            patch("scripts.review.subprocess.run"),
            patch("scripts.review.removals", return_value=["removed.txt"]),
        ):
            folder = Path(tmp)
            provider.side_effect = [
                subprocess.TimeoutExpired("mock", 1),
                envelope(changes),
                envelope(RESPONSE | {"revision": "b" * 64}),
            ]
            self.assertEqual(run(args, folder), 3)
            self.assertEqual(
                json.loads((folder / "attempt-0001.json").read_text())["status"],
                "failed",
            )
            self.assertEqual(run(args, folder), 2)
            with self.assertRaisesRegex(ValueError, "already reviewed"):
                run(args, folder)
            args.revision = "b" * 64
            with self.assertRaisesRegex(ValueError, "every prior"):
                run(args, folder)
            args.decisions = folder / "decisions.json"
            args.decisions.write_text(
                json.dumps(
                    [{"id": "H1", "decision": "fixed", "evidence": "test regression"}]
                )
            )
            self.assertEqual(run(args, folder), 0)
            outcome = json.loads((folder / "attempt-0003.json").read_text())
            self.assertEqual(outcome["cycle"], 1)
            self.assertEqual(outcome["removed"], {OID: ["removed.txt"]})
            self.assertEqual(outcome["revision"], args.revision)
            self.assertNotIn("input", outcome)
            self.assertIn(b"test regression", provider.call_args.args[2])
            self.assertEqual(provider.call_args.args[1], "claude")

    def test_yaml_failure_receipt(self):
        args = Namespace(
            task="R1",
            revision=OID,
            role="research",
            paths=["research"],
            limit=3,
            criteria="Audit",
            decisions=None,
            image="trusted",
            source=["SRC-A"],
            base=None,
        )
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("scripts.review.git", side_effect=[BASE, ""]),
            patch(
                "scripts.review.snapshot",
                return_value={
                    "revision": OID,
                    "files": {"research/sources/SRC-A.yaml": "id: ["},
                },
            ),
            patch("scripts.review.launch") as provider,
        ):
            self.assertEqual(run(args, Path(tmp)), 3)
            result = json.loads((Path(tmp) / "attempt-0001.json").read_text())
            self.assertEqual(result["status"], "failed")
            self.assertIn("Error", result["error"])
            provider.assert_not_called()

    def test_bound(self):
        history = [
            RESPONSE
            | {
                "cycle": 2,
                "status": "completed",
                "disposition": "changes_required",
                "findings": [DEFECT],
            }
        ]
        decisions = [Resolution(id="H1", decision="rejected", evidence="test proof")]
        self.assertEqual(next_cycle(history, "new", 3, decisions)[0], 3)
        history[0]["cycle"] = 3
        with self.assertRaisesRegex(ValueError, "limit"):
            next_cycle(history, "new", 3, decisions)
        history[0]["disposition"] = "blocked"
        with self.assertRaisesRegex(ValueError, "escalate blocked"):
            next_cycle(history, "new", 3, decisions)

    def test_independent_original_required(self):
        path = "research/sources/SRC-DEMO.yaml"
        raw = b"Independent official fixture"
        sha = hashlib.sha256(raw).hexdigest()
        src = read_yaml(
            Path("tests/fixtures/valid/sources/SRC-DEMO.yaml").read_text()
        ) | {"digest": sha}
        files = {path: yaml.safe_dump(src)}
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("scripts.review.fetch", return_value=Path(tmp)) as broker,
        ):
            with self.assertRaises(ValueError):
                originals(files, [])
            with self.assertRaises(ValueError):
                originals(
                    {path: yaml.safe_dump(src | {"sharing": "metadata-only"})},
                    ["SRC-DEMO"],
                )
            broker.assert_not_called()
            (Path(tmp) / "original").write_bytes(raw)
            (Path(tmp) / "extract.txt").write_text("author summary")
            (Path(tmp) / "retrieval.jsonl").write_text(
                json.dumps(
                    {"sha256": sha, "encoding": "utf-8", "extraction": "plain-text"}
                )
            )
            result = originals(files, ["SRC-DEMO"])
            broker.assert_called_once()
            self.assertEqual(result["SRC-DEMO"]["original"], raw.decode())
            (Path(tmp) / "original").write_bytes(b"altered")
            with self.assertRaisesRegex(ValueError, "changed"):
                originals(files, ["SRC-DEMO"])
