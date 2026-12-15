"""Fail closed on changes to effective Compose mounts and privileges."""

import json
import sys
from pathlib import Path

config = json.load(sys.stdin)
root = str(Path.cwd())
roles = {
    "development": [
        (root, "/workspace", False),
        ("", "/workspace/.venv", False),
        ("", "/workspace/node_modules", False),
    ],
    "verify": [(root, "/input", True)],
    "codex": [
        (root, "/workspace", True),
        ("codex-state", "/home/developer/.codex", False),
    ],
    "claude": [(root, "/workspace", True), ("claude-state", "/claude-state", False)],
}
if set(config["services"]) != roles.keys():
    sys.exit("Unexpected services")
for role, mounts in roles.items():
    service = config["services"][role]
    actual = [
        (m.get("source", ""), m["target"], m.get("read_only", False))
        for m in service["volumes"]
    ]
    if (
        sorted(actual) != sorted(mounts)
        or service.get("privileged")
        or service.get("cap_add")
        or service.get("network_mode") != ("none" if role == "verify" else None)
        or service.get("cap_drop") != ["ALL"]
        or service.get("security_opt") != ["no-new-privileges:true"]
    ):
        sys.exit(f"Unsafe {role} configuration")
for provider in ("codex", "claude"):
    volume = config["volumes"][provider + "-state"]
    if not volume.get("external") or volume["name"] != "agentic-" + provider:
        sys.exit("Unexpected authentication volume")
