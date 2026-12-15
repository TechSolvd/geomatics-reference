"""Check normalized Compose defaults without requiring Docker inside CI."""

import unittest
from pathlib import Path

from scripts.isolation import validate


def resolved():
    root = str(Path.cwd())
    base = {
        "image": "test-dev:local",
        "init": True,
        "cap_drop": ["ALL"],
        "security_opt": ["no-new-privileges:true"],
        "pull_policy": "never",
        "working_dir": "/workspace",
    }
    return {
        "name": "test",
        "networks": {"default": {"name": "test_default", "ipam": {}}},
        "services": {
            "development": base
            | {
                "build": {
                    "args": {"USER_UID": "1001", "USER_GID": "1001"},
                    "context": root,
                    "dockerfile": ".devcontainer/Dockerfile",
                },
                "networks": {"default": None},
                "volumes": [
                    {
                        "type": "bind",
                        "source": root,
                        "target": "/workspace",
                        "bind": {"create_host_path": True},
                    },
                    {"type": "volume", "target": "/workspace/.venv"},
                    {"type": "volume", "target": "/workspace/node_modules"},
                ],
            },
            "verify": base
            | {
                "profiles": ["checks"],
                "network_mode": "none",
                "command": ["bash", "/input/scripts/verify.sh"],
                "volumes": [
                    {
                        "type": "bind",
                        "source": root,
                        "target": "/input",
                        "read_only": True,
                        "bind": {},
                    }
                ],
            },
        },
    }


class Isolation(unittest.TestCase):
    def test_accepted_defaults(self):
        validate(resolved())
        config = resolved()
        config["services"]["development"]["networks"]["default"] = {}
        validate(config)

    def test_verification_command_required(self):
        for command in (
            None,
            [],
            ["true"],
            ["bash", "/input/scripts/verify.sh", "extra"],
        ):
            with self.subTest(command=command):
                config = resolved()
                service = config["services"]["verify"]
                if command is None:
                    del service["command"]
                else:
                    service["command"] = command
                with self.assertRaisesRegex(ValueError, "Unsafe verification"):
                    validate(config)

    def test_extra_service_keys(self):
        for role in ("development", "verify"):
            for key, value in {
                "pid": "host",
                "ipc": "host",
                "uts": "host",
                "userns_mode": "host",
                "devices": ["/dev/test"],
                "device_cgroup_rules": ["a *:* rwm"],
                "privileged": True,
                "cap_add": ["SYS_ADMIN"],
                "user": "0:0",
                "group_add": ["docker"],
                "volumes_from": ["other"],
                "secrets": ["private"],
                "configs": ["private"],
                "post_start": [{"command": "id"}],
                "unknown": True,
            }.items():
                with self.subTest(role=role, key=key):
                    config = resolved()
                    config["secrets"] = {"private": {"file": "/tmp/secret"}}
                    config["services"][role][key] = value
                    with self.assertRaises(ValueError):
                        validate(config)

    def test_modified_approved_keys(self):
        for path, value in [
            (("networks", "default", "driver"), "host"),
            (("services", "development", "build", "args", "USER_UID"), "0"),
            (("services", "development", "build", "secrets"), ["private"]),
            (
                ("services", "development", "volumes", 0, "bind"),
                {"propagation": "shared"},
            ),
            (("services", "verify", "network_mode"), "host"),
            (("services", "verify", "volumes", 0, "read_only"), False),
            (("services", "verify", "volumes", 0, "source"), "/var/run/docker.sock"),
            (("services", "verify", "entrypoint"), ["sh"]),
            (("services", "verify", "image"), "other"),
        ]:
            with self.subTest(path=path):
                config = resolved()
                obj = config
                for key in path[:-1]:
                    obj = obj[key]
                obj[path[-1]] = value
                with self.assertRaises(ValueError):
                    validate(config)
