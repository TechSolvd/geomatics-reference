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
