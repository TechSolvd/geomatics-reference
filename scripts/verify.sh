#!/usr/bin/env bash
set -euo pipefail

# Verify the baked environment before copying sources into disposable storage.
for file in package.json uv.lock pyproject.toml mise.toml pnpm-lock.yaml pnpm-workspace.yaml; do
    cmp "$file" "/input/$file"
done

tar -C /input --exclude=.git --exclude=node_modules --exclude=.venv \
    --exclude=.generated --exclude=.astro --exclude=dist --exclude=.worktrees \
    --exclude=.local-sources --exclude=.env --exclude='.env.*' -cf - . | tar -xf -
just check
test -s dist/index.html
