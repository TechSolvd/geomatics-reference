set shell := ["bash", "-euo", "pipefail", "-c"]
set positional-arguments
export ASTRO_TELEMETRY_DISABLED := "1"
export GIT_NO_REPLACE_OBJECTS := "1"
export DEV_UID := `id -u`
export DEV_GID := `id -g`
project := "reference-" + replace_regex(sha256(justfile_directory()), "^(.{12}).*", "$1")
compose := "docker compose -p " + project + " -f .devcontainer/compose.yaml"
run := compose + " run --rm --no-deps"

default:
    @just --list

hooks:
    git config --local core.hooksPath .githooks

install:
    sfw pnpm install --frozen-lockfile
    sfw uv sync --locked

dev:
    pnpm dev

format:
    pnpm exec prettier --write '**/*.{md,mdx,ts}' --ignore-path .gitignore '!research/reports/**'

lint:
    uv run --offline --no-sync python -m scripts.config
    pnpm exec prettier --check '**/*.{md,mdx,ts}' --ignore-path .gitignore '!research/reports/**'
    shellcheck .githooks/* scripts/*.sh
    hadolint .devcontainer/Dockerfile
    actionlint .github/workflows/verify.yml
    zizmor --offline .github/workflows

validate:
    uv run --offline --no-sync python -m scripts.publication check

test:
    uv run --offline --no-sync python -m unittest discover -s tests -v

build: validate
    pnpm build
    uv run --offline --no-sync python -m scripts.links

check: lint test
    pnpm check
    just build

isolation:
    {{ compose }} --profile '*' config --format json | python3 scripts/isolation.py

image: isolation
    {{ compose }} build development

versions:
    {{ run }} -T development bash -ec 'mise --version; just --version; uv --version; pnpm --version; sfw --version; codex --version; claude --version'

verify: isolation
    python3 -m scripts.public_guard --scan
    {{ run }} -T verify

shell:
    {{ run }} development bash

agent provider revision task +paths:
    uv run --offline --no-sync python -m scripts.agent "{{ project }}-dev:local" "$@"

login provider:
    uv run --offline --no-sync python -m scripts.agent "{{ project }}-dev:local" "$1" --login

container:
    COMPOSE_PROJECT_NAME={{ project }} devcontainer up --workspace-folder .

stop:
    {{ compose }} down

fetch id:
    uv run --offline --no-sync python -m scripts.source "$1"

compare subject:
    uv run --offline --no-sync python -m scripts.compare "$1"

research provider revision source digest extract_digest task:
    uv run --offline --no-sync python -m scripts.agent "{{ project }}-dev:local" "$1" "$2" "$6" "research/sources/$3.yaml" --packet "$3" "$4" "$5"

reports:
    uv run --offline --no-sync python -m scripts.publication reports

digests:
    uv run --offline --no-sync python -m scripts.publication digests

release-build:
    MANUAL_RELEASE=1 just build

# The active Codex session dispatches the returned ready assignments.
stage +args:
    uv run --offline --no-sync python -m scripts.stage "$@"

# Run only from the independent trusted launcher checkout.
review +args:
    uv run --offline --no-sync python -m scripts.review "{{ project }}-dev:local" "$@"

deliver +args:
    uv run --offline --no-sync python -m scripts.delivery "$@"

# Host entry point for a new assignment. Never run from an untrusted candidate.
coordinate task:
    codex --sandbox workspace-write --ask-for-approval on-request --enable multi_agent_v2 "Act as the primary coordinator under AGENTS.md. Complete all applicable assignment, independent review, remediation and PR gates for: $1"
