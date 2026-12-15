"""Fail closed on changes to resolved Compose services and their mounts."""

import json
import sys
from pathlib import Path

COMMON_KEYS = {
    "cap_drop",
    "command",
    "entrypoint",
    "image",
    "init",
    "pull_policy",
    "security_opt",
    "volumes",
    "working_dir",
}
ROLE_KEYS = {
    "development": {"build", "networks"},
    "verify": {"network_mode", "profiles"},
}


def check_mounts(role, mounts, root):
    expected = (
        {
            "/workspace": ("bind", root, False),
            "/workspace/.venv": ("volume", None, False),
            "/workspace/node_modules": ("volume", None, False),
        }
        if role == "development"
        else {"/input": ("bind", root, True)}
    )
    for mount in mounts:
        kind = mount["type"]
        target = mount["target"]
        # Compose v2 may emit create_host_path for short syntax. Newer
        # versions normalize the same default into an empty options object.
        options = mount.get(kind, {})
        if (
            (kind, mount.get("source"), mount.get("read_only", False))
            != expected.pop(target, None)
            or set(mount) - {"type", "source", "target", "read_only", kind}
            or (
                options
                and not (kind == "bind" and options == {"create_host_path": True})
            )
        ):
            raise ValueError(f"Unexpected {role} mount")
    if expected:
        raise ValueError(f"Missing {role} mounts")


def validate(config):
    root = str(Path.cwd())
    if set(config["services"]) != ROLE_KEYS.keys():
        raise ValueError("Unexpected services")
    # Project-scoped default networking only. Reject external, host-backed
    # or explicitly attached networks even if the service calls one default.
    networks = config.get("networks", {})
    default = networks.get("default", {})
    if (
        set(networks) != {"default"}
        or set(default) - {"name", "ipam"}
        or default.get("ipam")
        or default.get("name") != config["name"] + "_default"
    ):
        raise ValueError("Unsafe Compose network")
    for role, service in config["services"].items():
        extra = set(service) - COMMON_KEYS - ROLE_KEYS[role]
        if extra:
            raise ValueError(f"Unapproved {role} keys: {sorted(extra)}")
        if (
            service.get("image") != config["name"] + "-dev:local"
            or service.get("entrypoint") is not None
            or service.get("init") is not True
            or service.get("working_dir") != "/workspace"
            or service.get("pull_policy") != "never"
            or service.get("cap_drop") != ["ALL"]
            or service.get("security_opt") != ["no-new-privileges:true"]
        ):
            raise ValueError(f"Unsafe {role} configuration")
        check_mounts(role, service["volumes"], root)

    dev = config["services"]["development"]
    build = dev["build"]
    args = build["args"]
    if (
        dev.get("command") is not None
        or dev.get("networks") not in ({"default": None}, {"default": {}})
        or set(build) != {"context", "dockerfile", "args"}
        or build["context"] != root
        or build["dockerfile"] != ".devcontainer/Dockerfile"
        or set(args) != {"USER_UID", "USER_GID"}
        or any(not str(value).isdigit() or int(value) <= 0 for value in args.values())
    ):
        raise ValueError("Unsafe development configuration")
    verify = config["services"]["verify"]
    if (
        verify.get("network_mode") != "none"
        or verify.get("profiles") != ["checks"]
        or verify.get("command") != ["bash", "/input/scripts/verify.sh"]
    ):
        raise ValueError("Unsafe verification configuration")


if __name__ == "__main__":
    try:
        validate(json.load(sys.stdin))
    except (KeyError, TypeError, ValueError) as error:
        sys.exit(f"Invalid Compose configuration: {error}")
