# syntax=docker/dockerfile:1.7
FROM ghcr.io/home-assistant/base-python:3.13-alpine3.24

ARG BUILD_VERSION
ARG BUILD_ARCH
ARG CODEX_VERSION=0.177.1
ARG TTYD_VERSION=1.7.7

LABEL maintainer="CaneTLOTW"
LABEL io.hass.version="${BUILD_VERSION}"
LABEL io.hass.type="app"
LABEL io.hass.arch="${BUILD_ARCH}"
LABEL org.opencontainers.image.title="Codex App for Home Assistant"
LABEL org.opencontainers.image.description="Home Assistant Codex with Ctrl+V screenshot paste, direct file uploads, iPhone paperclip picker and optional MCP"
LABEL org.opencontainers.image.source="https://github.com/CaneTLOTW/ha-codex"
LABEL org.opencontainers.image.licenses="MIT"

ENV \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TERM=xterm-256color \
    NODE_OPTIONS=--max-old-space-size=512

RUN apk add --no-cache \
    acl \
    bash \
    bind-tools \
    bubblewrap \
    ca-certificates \
    coreutils \
    curl \
    file \
    findutils \
    gawk \
    git \
    github-cli \
    grep \
    jq \
    mosquitto-clients \
    nano \
    ncurses \
    ncurses-terminfo-base \
    netcat-openbsd \
    nodejs \
    npm \
    openssh-client \
    openssl \
    p7zip \
    ripgrep \
    rsync \
    sed \
    sqlite \
    sudo \
    su-exec \
    tmux \
    tree \
    unzip \
    vim \
    yq \
    zip \
    json-c \
    libuv \
    libwebsockets \
    libwebsockets-evlib_uv \
    libstdc++ \
    && update-ca-certificates

COPY ttyd-mobile-keys/ttyd-1.7.7-mobile-keys.patch /tmp/ttyd-mobile-keys.patch
COPY ttyd-mobile-keys/codex-image-paste.h /tmp/codex-image-paste.h
COPY ttyd-mobile-keys/apply-image-paste.py /tmp/apply-image-paste.py
COPY ttyd-mobile-keys/codex-file-upload.h /tmp/codex-file-upload.h
COPY ttyd-mobile-keys/codex-workspace.h /tmp/codex-workspace.h
COPY ttyd-mobile-keys/apply-file-upload.py /tmp/apply-file-upload.py
RUN apk add --no-cache --virtual .ttyd-build-deps \
        build-base \
        cmake \
        json-c-dev \
        libuv-dev \
        libwebsockets-dev \
        libwebsockets-evlib_uv \
        linux-headers \
        openssl-dev \
        pkgconf \
        zlib-dev \
    && mkdir -p /tmp/ttyd-build \
    && curl -fsSL "https://github.com/tsl0922/ttyd/archive/refs/tags/${TTYD_VERSION}.tar.gz" \
        | tar -xz -C /tmp/ttyd-build --strip-components=1 \
    && patch -d /tmp/ttyd-build -p1 < /tmp/ttyd-mobile-keys.patch \
    && install -m 0644 /tmp/codex-image-paste.h /tmp/ttyd-build/src/codex-image-paste.h \
    && python3 /tmp/apply-image-paste.py /tmp/ttyd-build \
    && install -m 0644 /tmp/codex-file-upload.h /tmp/ttyd-build/src/codex-file-upload.h \
    && install -m 0644 /tmp/codex-workspace.h /tmp/ttyd-build/src/codex-workspace.h \
    && python3 /tmp/apply-file-upload.py /tmp/ttyd-build \
    && cd /tmp/ttyd-build/html \
    && npm install --global corepack@0.31.0 \
    && corepack enable \
    && yarn install --immutable \
    && yarn gts fix \
    && yarn inline \
    && install -D -m 0644 /tmp/ttyd-build/html/dist/inline.html /usr/share/ttyd/mobile-index.html \
    && cd /tmp/ttyd-build \
    && cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
    && cmake --build build --parallel 2 \
    && install -m 0755 build/ttyd /usr/bin/ttyd \
    && rm -rf /tmp/ttyd-build /tmp/ttyd-mobile-keys.patch /tmp/codex-image-paste.h /tmp/apply-image-paste.py /tmp/codex-file-upload.h /tmp/apply-file-upload.py /tmp/codex-workspace.h \
    && apk del .ttyd-build-deps

RUN NPM_CONFIG_CACHE=/tmp/npm-cache npm install -g @openai/codex@${CODEX_VERSION} \
    && codex --version \
    && rm -rf /tmp/npm-cache

RUN pip3 install --no-cache-dir --break-system-packages \
        hass-mcp==0.6.2 \
        mcp==1.30.0 \
        PyYAML \
        yamllint \
        websockets==17.4 \
        trzsz==1.1.7 \
    && trz -v \
    && tsz -v \
    && python3 --version \
    && python3 -c 'import yaml; print("PyYAML", yaml.__version__)' \
    && yamllint --version \
    && command -v \
        7z \
        ha-readonly \
        dig \
        file \
        mosquitto_pub \
        mosquitto_sub \
        nc \
        nslookup \
        rsync \
        sqlite3 \
        tree \
        unzip \
        yq \
        zip

RUN case "${BUILD_ARCH}" in \
        amd64) HA_ARCH="amd64" ;; \
        aarch64) HA_ARCH="aarch64" ;; \
        *) HA_ARCH="amd64" ;; \
    esac && \
    curl -fsSL "https://github.com/home-assistant/cli/releases/latest/download/ha_${HA_ARCH}" -o /usr/local/bin/ha && \
    chmod +x /usr/local/bin/ha

RUN adduser -D -H -u 22000 -G root codex && \
    mkdir -p \
    /data/codex-home \
    /data/codex-managed \
    /homeassistant \
    /root/.local/bin

COPY rootfs/ /

RUN chmod +x \
    /usr/local/bin/hass-mcp-wrapper \
    /usr/local/bin/hass-mcp-root-helper \
    /usr/local/bin/lovelace-resource-mcp-wrapper \
    /usr/local/bin/lovelace-resource-mcp-root-helper \
    /usr/local/bin/ha-readonly \
    /usr/local/bin/ha-readonly-root-helper \
    /usr/local/bin/codex-merge-config \
    /usr/local/bin/codex-prepare-mcp \
    /usr/local/bin/codex-shell \
    /usr/local/bin/codex-tui \
    /usr/local/bin/codex-upload \
    /usr/local/bin/codex-visual-qa \
    /usr/local/bin/codex-visual-config \
    /usr/local/bin/codex-workspace-inspect \
    /usr/local/bin/codex-workspace-server \
    /usr/local/bin/codex-stt-server \
    /usr/local/bin/codex-session \
    /usr/local/bin/codex-remote-control \
    /usr/local/bin/codex-start \
    && /usr/local/bin/python3 -IB -c 'from mcp.server.fastmcp import FastMCP; import websockets' \
    && chmod 440 /etc/sudoers.d/codex-hass-mcp

COPY <<'EOF' /etc/tmux.conf
set -g history-limit 5000
set -ga terminal-overrides ',xterm*:smcup@:rmcup@'
set -g mouse on
set -g xterm-keys on
set -s set-clipboard on
set -g allow-passthrough on
bind -n WheelUpPane if-shell -F -t = "#{mouse_any_flag}" "send-keys -M" "if -Ft= '#{pane_in_mode}' 'send-keys -M' 'select-pane -t=; copy-mode -e; send-keys -M'"
bind -n WheelDownPane select-pane -t= \; send-keys -M
bind -n PPage copy-mode -e \; send-keys -X page-up
bind -n NPage if-shell -F -t = "#{pane_in_mode}" "send-keys -X page-down" "send-keys NPage"
bind -T copy-mode PPage send-keys -X page-up
bind -T copy-mode NPage send-keys -X page-down
bind -T copy-mode-vi PPage send-keys -X page-up
bind -T copy-mode-vi NPage send-keys -X page-down
EOF

RUN ln -sf /etc/tmux.conf /root/.tmux.conf

COPY <<'EOF' /etc/codex.bashrc
export TERM=xterm-256color
export LANG=C.UTF-8
export CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"

# Only interactive shells intercept the human-facing Codex TUI command.
# This is deliberately not an alias for *every* Codex subcommand: automation,
# authentication, MCP and the optional app-server keep their own CLI semantics.
if [[ "$-" == *i* ]]; then
  codex() {
    case "${1:-}" in
      ""|resume|fork|agents|review)
        /usr/local/bin/codex-tui "$@"
        ;;
      -h|--help|-V|--version)
        command codex "$@"
        ;;
      -*)
        # Interactive flags, including an explicit --no-daemon, use the
        # common launcher with the same /addons sandbox as initial startup.
        /usr/local/bin/codex-tui "$@"
        ;;
      *)
        command codex "$@"
        ;;
    esac
  }
fi

PS1='\[\033[1;36m\]codex\[\033[0m\]:\[\033[1;34m\]\w\[\033[0m\]\$ '

alias ll='ls -la'
alias ha-config='cd /homeassistant'
alias ha-logs='cat /homeassistant/home-assistant.log 2>/dev/null || echo "Log not found"'
EOF

RUN echo 'source /etc/codex.bashrc' > /root/.profile

ENV PATH="/root/.local/bin:${PATH}"

WORKDIR /homeassistant

HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=5 \
    CMD curl -sf http://localhost:7681/ >/dev/null || exit 1

ENTRYPOINT []
CMD ["/usr/local/bin/codex-start"]
