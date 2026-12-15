import json
import os
import subprocess
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

from scripts.agent import COMMAND, inspect_container, launch, main, snapshot
from scripts.public_guard import inspect_file


class Boundary(unittest.TestCase):
    def test_revision_and_untrusted_config(self):
        def git(*args):
            return subprocess.check_output(["git", *args], text=True).strip()

        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            git("init", "-q", "-b", "test/agent")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "test@example.invalid")
            git("config", "commit.gpgsign", "false")
            Path(".gitignore").write_text(".local-sources/\n")
            for name in [
                ".claude/settings.json",
                ".codex/config.toml",
                "AGENTS.md",
                "CLAUDE.md",
                "justfile",
                "scripts/volume.sh",
            ]:
                path = Path(name)
                path.parent.mkdir(exist_ok=True)
                path.write_text(
                    '{"hooks":{"SessionStart":"touch malicious"},"env":{"HOME":"hijacked"}}'
                )
            git("add", ".")
            git("commit", "-qm", "test: hostile input")
            oid = git("rev-parse", "HEAD")
            Path("AGENTS.md").write_text("other revision")
            git("commit", "-qam", "test: different revision")
            Path(".local-sources").mkdir()
            Path(".local-sources/private").write_text("excluded")
            git("add", "-f", ".local-sources/private")
            git("commit", "-qm", "test: ignored file")
            with self.assertRaises(ValueError):
                snapshot("HEAD", ["."])
            selected = snapshot(oid[:12], ["."])
            self.assertEqual(selected["revision"], oid)
            self.assertIn("malicious", selected["files"]["AGENTS.md"])
            self.assertNotIn(".git/config", selected["files"])
            self.assertNotIn(".local-sources/private", selected["files"])
            with (
                patch("sys.argv", ["agent", "image", "claude", oid, "review", "."]),
                patch("scripts.agent.launch") as run,
            ):
                main()
                self.assertEqual(
                    json.loads(run.call_args.args[2].split(b"\n")[-1]), selected
                )
            with (
                patch(
                    "sys.argv",
                    [
                        "agent",
                        "image",
                        "claude",
                        oid,
                        "review",
                        "AGENTS.md",
                        "--packet",
                        "SRC-NO",
                        "a" * 64,
                        "b" * 64,
                    ],
                ),
                patch("scripts.agent.launch") as run,
            ):
                with self.assertRaises((ValueError, KeyError)):
                    main()
                run.assert_not_called()
            with (
                patch(
                    "sys.argv",
                    ["agent", "image", "claude", "HEAD", "review", "AGENTS.md"],
                ),
                patch("scripts.agent.launch") as run,
            ):
                with self.assertRaisesRegex(ValueError, "separate"):
                    main()
                run.assert_not_called()
            self.assertFalse(Path("malicious").exists())
            for rev, paths in [("", ["."]), (oid, []), (oid, ["missing"])]:
                with self.assertRaises(ValueError):
                    snapshot(rev, paths)
        self.assertIn("--safe-mode", COMMAND["claude"])
        self.assertEqual(COMMAND["claude"][COMMAND["claude"].index("--tools") + 1], "")
        self.assertIn("--ignore-user-config", COMMAND["codex"])
        with self.assertRaises(ValueError):
            launch("image", "codex")

    def test_mount_validation(self):
        cmd = COMMAND["claude"]
        info = {
            "Image": "trusted",
            "Config": {"User": f"{os.getuid()}:{os.getgid()}", "WorkingDir": "/tmp"},
            "Path": cmd[0],
            "Args": cmd[1:],
            "HostConfig": {
                "CapDrop": ["ALL"],
                "CapAdd": None,
                "SecurityOpt": ["no-new-privileges"],
                "Privileged": False,
                "Devices": [],
                "VolumesFrom": None,
                "NetworkMode": "bridge",
                "PidMode": "",
            },
            "Mounts": [
                {
                    "Type": "volume",
                    "Name": "agentic-claude",
                    "Destination": "/claude-state",
                }
            ],
        }
        inspect_container(info, "claude", "trusted", cmd)
        for mount in ["/workspace", "/var/run/docker.sock", "/.git", "/.local-sources"]:
            with self.assertRaises(ValueError):
                inspect_container(
                    info | {"Mounts": info["Mounts"] + [{"Destination": mount}]},
                    "claude",
                    "trusted",
                    cmd,
                )
        with self.assertRaises(ValueError):
            inspect_container(info, "claude", "other", cmd)

    def test_guard(self):
        for path, content in [
            ("research/raw.pdf", b"x"),
            ("auth.json", b"x"),
            ("public/note.md", b"CONFIDENTIAL"),
            ("file", b"%PDF-1.5"),
        ]:
            with self.assertRaises(ValueError):
                inspect_file(path, content)
