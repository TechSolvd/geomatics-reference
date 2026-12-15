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
    pnpm exec prettier --write '**/*.{md,mdx,ts}' --ignore-path .gitignore

lint:
    uv run --offline --no-sync python -m scripts.config
    pnpm exec prettier --check '**/*.{md,mdx,ts}' --ignore-path .gitignore
    shellcheck .githooks/* scripts/*.sh
    hadolint .devcontainer/Dockerfile
    actionlint .github/workflows/verify.yml
    zizmor --offline .github/workflows

validate:
    uv run --offline --no-sync python -m scripts.research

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
    {{ run }} -T verify

shell:
    {{ run }} development bash

agent provider task:
    scripts/agent.sh "$1" "$2" "{{ project }}"

login provider:
    scripts/agent.sh "$1" --login "{{ project }}"

container:
    COMPOSE_PROJECT_NAME={{ project }} devcontainer up --workspace-folder .

stop:
    {{ compose }} down

fetch id:
    uv run --offline --no-sync python -m scripts.source "$1"

compare subject:
    uv run --offline --no-sync python -m scripts.compare "$1"

research provider source digest task:
    scripts/agent.sh "$1" "$4" "{{ project }}" "$2" "$3"
