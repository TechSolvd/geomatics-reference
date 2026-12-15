#!/usr/bin/env bash
set -euo pipefail
provider=$1
case "$provider" in
    codex|claude) ;;
    *) exit 2 ;;
esac
image=$2
volume=agentic-$provider
guard=(docker run --rm -i --pull never --network none --read-only --cap-drop ALL --security-opt no-new-privileges)
[[ "$("${guard[@]}" "$image" id -u)" == "$(id -u)" ]]
docker volume create "$volume" >/dev/null
"${guard[@]}" --mount "type=volume,src=$volume,dst=/state,readonly,volume-nocopy" "$image" sh -es 2>/dev/null <<'CHECK' || { echo "Cannot confirm volume ownership"; exit 1; }
    present=$(find /state -mindepth 1 -printf x -quit)
    [ -n "$present" ] || exit 0
    mismatch=$(find /state -xdev ! -uid "$(id -u)" -printf x -quit)
    [ -z "$mismatch" ]
CHECK
