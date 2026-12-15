"""Syntax checks for repository configuration, including workflow YAML."""

import json
import tomllib
from pathlib import Path

import yaml

from scripts.research import Loader

for folder in [Path("."), Path(".devcontainer"), Path(".github/workflows")]:
    for path in folder.glob("*.y*ml"):
        list(yaml.load_all(path.read_text(), Loader=Loader))
for name in [
    "package.json",
    "tsconfig.json",
    ".claude/settings.json",
    ".devcontainer/devcontainer.json",
]:
    json.loads(Path(name).read_text())
for name in ["mise.toml", "pyproject.toml", ".codex/config.toml", "uv.lock"]:
    tomllib.loads(Path(name).read_text())
