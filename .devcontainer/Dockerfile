FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0

ARG DEV_USER=developer
ARG USER_UID=1000
ARG USER_GID=1000
ARG MISE_VERSION=2026.12.7

ENV DEBIAN_FRONTEND=noninteractive

# Use security updates from Debian stable. Exact apt revisions rotate out of the archive.
# hadolint ignore=DL3008
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        bash \
        build-essential \
        ca-certificates \
        curl \
        git \
        jq \
        openssh-client \
        pkg-config \
        ripgrep \
        unzip \
        xz-utils \
    && rm -rf /var/lib/apt/lists/*

# Create an unprivileged development user.
RUN groupadd --non-unique --gid "${USER_GID}" "${DEV_USER}" \
    && useradd \
        --uid "${USER_UID}" \
        --gid "${USER_GID}" \
        --create-home \
        --shell /bin/bash \
        "${DEV_USER}"

# Docker copies directory ownership into new, empty authentication volumes.
RUN install -d -o "$DEV_USER" -g "$DEV_USER" /workspace /claude-state \
    /home/$DEV_USER/.codex

USER ${DEV_USER}
ENV HOME=/home/${DEV_USER}
ENV PATH="${HOME}/.local/bin:${HOME}/.local/share/mise/shims:${PATH}"

RUN curl -fsSL https://mise.run -o /tmp/mise-install \
    && MISE_VERSION="${MISE_VERSION}" sh /tmp/mise-install \
    && rm /tmp/mise-install

# Provider tools are installed separately from publication dependencies.
RUN mise use --global node@26.14 just@1.59.0 uv@0.13.13 npm:sfw@2.0.6 \
    && mise exec -- sfw npm install --global --prefix "$HOME/.local" \
        @openai/codex@0.177.4 @anthropic-ai/claude-code@2.1.346 \
    && mise reshim

WORKDIR /workspace
ENV MISE_TRUSTED_CONFIG_PATHS=/workspace
ENV MISE_OVERRIDE_CONFIG_FILENAMES=mise.toml GIT_NO_REPLACE_OBJECTS=1
COPY --chown=${USER_UID}:${USER_GID} mise.toml ./
# Login shells reset PATH on Debian.
RUN mise install \
    && echo "export PATH=\"\$HOME/.local/share/mise/shims:\$PATH\"" >> "$HOME/.profile"
COPY --chown=${USER_UID}:${USER_GID} package.json pnpm*.yaml pyproject.toml uv.lock ./
RUN sfw pnpm install --frozen-lockfile && sfw uv sync --locked
CMD ["sleep", "infinity"]
