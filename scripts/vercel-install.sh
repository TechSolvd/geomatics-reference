#!/usr/bin/env bash
# Bootstrap only the tool manager. Install project dependencies in the build tree.
set -euo pipefail

case "$(uname -m)" in
    x86_64)
        arch=x64
        digest=a2d323c21b4e5386fe556aef130f2268620ad0a2fc4c7aff664e4275868a749f
        ;;
    aarch64)
        arch=arm64
        digest=98442d0a565fbd25a8e1393e9a830c8f118215210713065668109bada9e507a4
        ;;
    *) echo "Unsupported Vercel build architecture" >&2; exit 1 ;;
esac

version=2026.12.7
mkdir -p .generated
cd .generated
curl -qfsSL --proto '=https' --proto-redir '=https' --max-time 120 \
    "https://github.com/jdx/mise/releases/download/v$version/mise-v$version-linux-$arch.tar.gz" \
    -o mise.tar.gz
echo "$digest  mise.tar.gz" | sha256sum -c -
tar -xzf mise.tar.gz mise/bin/mise
