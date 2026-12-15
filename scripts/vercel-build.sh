#!/usr/bin/env bash
set -euo pipefail

fail() {
    echo "$1" >&2
    exit 1
}

root=$PWD
mise=$root/.generated/mise/bin/mise
export GIT_NO_REPLACE_OBJECTS=1
export GIT_TERMINAL_PROMPT=0
unset MANUAL_RELEASE
case "${VERCEL_ENV:-}" in
    preview)
        target=build
        unset SITE_URL
        ;;
    production)
        target=release-build
        [[ -n ${SITE_URL:-} ]] || fail "Production needs SITE_URL"
        [[ ${VERCEL_GIT_PROVIDER:-} == github &&
           ${VERCEL_GIT_REPO_OWNER:-}/${VERCEL_GIT_REPO_SLUG:-} == TechSolvd/geomatics-reference &&
           ${VERCEL_GIT_COMMIT_REF:-} == main &&
           ${VERCEL_GIT_COMMIT_SHA:-} =~ ^([0-9a-f]{40}|[0-9a-f]{64})$ ]] ||
            fail "Expected the GitHub main revision for TechSolvd/geomatics-reference"

        # Build only the independently fetched, public main tree. Vercel's
        # checkout may lack tracking refs or contain platform-generated files.
        [[ ! -e dist && ! -L dist ]] || fail "Production output directory already exists"
        scratch=$(mktemp -d)
        trap 'rm -rf -- "$scratch"' EXIT
        git -c credential.helper= clone --depth=1 --single-branch --branch main \
            https://github.com/TechSolvd/geomatics-reference.git "$scratch/main"
        cd "$scratch/main"
        [[ $(git rev-parse HEAD) == "$VERCEL_GIT_COMMIT_SHA" ]] ||
            fail "Deployment revision differs from public main"
        ;;
    *) fail "Expected a Vercel preview or production deployment" ;;
esac

export MISE_TRUSTED_CONFIG_PATHS="$PWD"
export MISE_OVERRIDE_CONFIG_FILENAMES=mise.toml
# Keep mise exec on the named build tools, ahead of any platform shims.
export MISE_EXEC_AUTO_INSTALL=false MISE_ACTIVATE_AGGRESSIVE=true
"$mise" install node python uv just npm:pnpm npm:sfw
"$mise" exec -- just install
"$mise" exec -- just "$target"

if [[ $target == release-build ]]; then
    [[ -s dist/sitemap-index.xml ]] || fail "Missing production sitemap"
    mv -T dist "$root/dist"
fi
