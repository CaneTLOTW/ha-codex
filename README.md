# Codex App for Home Assistant

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Update Codex CLI](https://github.com/CaneTLOTW/ha-codex/actions/workflows/propose-codex-cli-update.yml/badge.svg)](https://github.com/CaneTLOTW/ha-codex/actions/workflows/propose-codex-cli-update.yml)
[![Publish Codex App](https://github.com/CaneTLOTW/ha-codex/actions/workflows/publish-codex.yml/badge.svg)](https://github.com/CaneTLOTW/ha-codex/actions/workflows/publish-codex.yml)

Run OpenAI Codex from the Home Assistant sidebar with a maintained, image-pinned Home Assistant App.

This repository publishes one Home Assistant App: **Codex**. It provides a browser terminal inside Home Assistant, starts in the Home Assistant configuration directory, and can connect Codex to Home Assistant and additional services through MCP.

## Stable 0.6.0 — voice and terminal workflow

Click the microphone in the lower terminal toolbar for browser dictation over HTTPS. Stop and send explicitly or stop to review/edit the text. Existing clipboard, direct upload and mobile technical keys remain. Optional read-only workspace explorer, Home Assistant STT and guided Visual QA are configured separately; no extra browser installation is performed automatically. The native Codex status footer remains the default. See [App documentation](codex/DOCS.md) and [changelog](codex/CHANGELOG.md).

## Stable 0.5.4 — private workspace protection

Startup grants now preserve owner-private directories and descendants, including direct targets and symlinks. No automatic repair of existing permissions; use a deliberately shared workspace for Codex access. See [private workspace acceptance](docs/PRIVATE_WORKSPACE_ACCEPTANCE.md).

## Stable 0.5.3 — Lovelace resource MCP and direct uploads

Stable 0.5.3 adds a dedicated **Lovelace resource-management MCP** alongside the existing Home Assistant MCP. With `enable_mcp: true` (the default), Codex can list local dashboard resources, preview and confirm registration/update or deletion, verify the result and explicitly roll back targeted resource metadata. This is particularly useful for deploying custom dashboard JavaScript cards without editing Home Assistant's internal storage or restarting Core.

The four tools are `ha_config_list_dashboard_resources`, `ha_config_set_dashboard_resource`, `ha_config_delete_dashboard_resource` and `ha_config_rollback_dashboard_resource`. Assets must already be installed under `/homeassistant/www`; registrations use release and SHA-256 versioning, preserve existing resource IDs on update, reject duplicate paths and protect HACS/community resources from mutation. Changes require a same-session, single-use preview confirmation within 120 seconds and explicit operator approval. Targeted backups are private; restoring deleted metadata can allocate a new ID, and restoring old asset bytes is a separate step.

**Safety boundary:** the Supervisor token stays outside the interactive shell, and the helper cannot guarantee atomic changes across independent HA clients. Pause other resource writers (including the other Codex App), keep the asset unchanged during the operation, and stop on uncertain results or conflicts; never automatically retry or compensate.

See the [resource deployment guide](codex/docs/LOVELACE_RESOURCE_DEPLOYMENTS.md) and [changelog](codex/CHANGELOG.md). The 0.5.3 release retained Codex CLI 0.172.0 from 0.5.2; subsequent CLI updates are recorded in the changelog. The terminal improvements below remain available.

### Screenshot Copy & Paste and file uploads (introduced in 0.5.1)

**Paste screenshots via Ctrl+V directly into a running Codex session.** Take a Windows screenshot with **Win+Shift+S**, click the active Home Assistant Codex terminal and press **Ctrl+V**. The screenshot is sent over the already authenticated Home Assistant Ingress WebSocket, appears as a real image attachment such as `[Image #1]`, and Codex can analyze its contents. **No Ctrl+C, no shell upload command, no manual file saving and no extra server.** Normal text Ctrl+V is unchanged.

**Files and folders are equally easy:** on desktop, the slim collapsible Upload bar offers images, files, folders and drag-and-drop. On iPhone, a **📎 paperclip** in the lower mobile toolbar replaces Caps Lock and opens Apple's native Photos/Camera/Files chooser in one tap—without an extra mobile drawer. Terminal selection, paging and keyboard show/hide remain.

Uploads are stored privately in the App's persistent `.codex/uploads` directory (10 MiB per file, 24 files per selection); they **are not automatically removed**. Ordinary files are added as paths for Codex to read on request. New screenshot paste and direct upload switches default ON; legacy `trzsz` remains optional and OFF by default.

The Stable App stays named **Codex**, preserves its slug, boot, auth and persistent state, and retains the earlier SQLite, reconnect and launcher fixes. **Security visibility since 0.5.1:** public configuration folders of other Home Assistant Apps are mounted read-only as `/app_configs`; `app_configs_visibility` affects Codex guidance only, not mount access. Review before updating. Remote Control remains optional and OFF by default.

Update through **Settings → Apps → App Store** (not the HACS Marketplace). The separate **Codex Deployment** App is unaffected. See [release notes](codex/CHANGELOG.md) and the [0.5.3 upgrade checklist](docs/STABLE_0_5_3_PRODUCTION_INSTALL.md).

## Automatic Codex CLI updates

**Codex CLI updates are automated at the repository/image level.** This is a core architectural difference from the original project.

A scheduled GitHub Actions workflow checks `@openai/codex` every day at **04:17 UTC**. When a newer Codex CLI release or a changed visible model catalog is detected, the repository automatically:

1. reads the current model catalog from the new Codex CLI;
2. updates the pinned `CODEX_VERSION` in the image build;
3. refreshes the Home Assistant model dropdown from that catalog;
4. increments the Home Assistant App patch version;
5. adds the CLI update to the changelog;
6. commits and pushes the update to `main` with the workflow's `GITHUB_TOKEN`;
7. explicitly dispatches the image-publish workflow once for the changed update, which builds and publishes signed `amd64` and `aarch64` images plus the generic multi-architecture manifest.

A `GITHUB_TOKEN` push does not start push-triggered workflows, so the updater uses `workflow_dispatch` for publication. Ordinary authorized pushes to `main` that change `codex/**` or the publish workflow continue to trigger publication directly.

Home Assistant then sees the new App version through the normal App Store update mechanism. If **Auto update** is enabled for the Codex App, Home Assistant can install that newly published version automatically.

This deliberately replaces runtime `npm install` updates. The running App does **not** modify its own Codex CLI installation; each Codex version is reproducibly built into a published container image and goes through the normal Home Assistant App release path.

## Desktop vs iOS terminal behavior

The maintained ttyd frontend deliberately uses separate desktop and touch/mobile interaction paths. A narrow desktop browser window does **not** activate the mobile toolbar; the mobile UI requires real touch capability plus a mobile/touch platform signal.

| Interaction | Desktop / PC | iPhone / iPad |
| --- | --- | --- |
| Terminal controls | Normal physical keyboard and ttyd/xterm interaction | Fixed two-row touch toolbar plus the software keyboard |
| Text selection | Normal mouse drag selection | Enable `Sel`, then long-press/drag with native iOS selection handles |
| Copy / Paste | Native browser/context-menu and normal terminal shortcuts | Native iOS Copy/Paste while `Sel` is active |
| Scrolling | Mouse wheel / normal terminal history | With `Sel` off: continuous vertical swipe scrolling in terminal rows. `PgUp` / `PgDn` also work while `Sel` is active. |
| Software keyboard | Not applicable | `Kbd↑` shows it, `Kbd↓` hides it |
| Keyboard opening | No mobile viewport handling | Terminal automatically shortens so the active prompt remains above the keyboard |
| Context menu | Native browser/OS context menu remains available | Native iOS selection/callout behavior in `Sel` mode |

### iOS mobile console

<img width="360" alt="Codex terminal on iOS with the mobile toolbar and software-keyboard avoidance active" src="docs/assets/ios-keyboard-avoidance-0.4.8.webp" />

*Historical stable `0.4.8` runtime screenshot showing keyboard avoidance. It predates the Voice and optional Files controls in `0.6.0`.*

The current iOS toolbar keeps the existing eight key positions in each row and adds a ninth column:

| Toolbar area | Controls |
| --- | --- |
| Upper row, first eight columns | `Enter`, `←`, `↓`, `↑`, `→`, `Sel`, `PgUp`, `Kbd↑` |
| Lower row, first eight columns | `Esc`, `Tab`, `Ctrl`, `Alt`, `Shift`, `📎`, `PgDn`, `Kbd↓` |
| Ninth column | Voice spans both rows by default. With `workspace_explorer_enabled`, Voice sits above Files. |

| Control | Function |
| --- | --- |
| `Enter` | Sends Enter to the terminal. If ttyd is disconnected, it also follows the manual reconnect path. |
| `←` `↓` `↑` `→` | Sends the corresponding arrow key without forcing the iOS software keyboard open. |
| `Sel` | Toggles iOS-native selection mode. While active, long-press/drag terminal output and use the native Copy/Paste actions. Native selection owns the touch gesture path, so finger scrolling is unavailable until `Sel` is turned off again. |
| `PgUp` / `PgDn` | Moves by terminal pages and remains usable while `Sel` is active. With `session_persistence` enabled, page navigation integrates with tmux copy mode. |
| `Esc` | Sends Escape. |
| `Tab` | Sends Tab, including normal shell/Codex completion behavior. |
| `Ctrl` / `Alt` / `Shift` | One-shot modifiers: the modifier applies to the next eligible key and then releases. |
| `📎` | Opens the native iOS Photos/Camera/Files picker directly in one tap; no extra upload panel. |
| `Kbd↑` | Focuses terminal input and explicitly opens the iOS software keyboard. |
| `Kbd↓` | Hides the software keyboard and restores the terminal to its normal full-height layout. |
| `Voice` | Opens voice input. In browser mode, dictation starts when supported; stop to edit or choose Stop and send. |
| `Files` (optional) | Opens the read-only workspace explorer when `workspace_explorer_enabled` is enabled. |
| Vertical swipe | Available with `Sel` off. History follows vertical finger movement in terminal rows. |

On iOS, `Sel` deliberately trades normal touch scrolling for native text selection. If you need to move through history while keeping `Sel` active, use `PgUp` / `PgDn`. For finger scrolling, turn `Sel` off first. History updates continuously during vertical movement in terminal-row increments; horizontal and multi-touch gestures remain separate.

When the iOS keyboard opens, the terminal watches the visual viewport, reduces the existing terminal host by the keyboard height, refits xterm, and brings the active prompt into view. When the keyboard closes or `Kbd↓` is used, the temporary height is removed and the terminal returns to its normal size. This keyboard-avoidance behavior was accepted on iPhone together with the desktop regression path for stable `0.4.8`.

### Android status

The general mobile toolbar, pointer/touch buttons, modifiers, page navigation, keyboard controls, touch scrolling and tmux integration are not Apple-specific and are **expected to work on Android**, but they have not yet been validated on a real Android Companion/browser runtime.

The current native `Sel` selection/copy/paste path is different: it is intentionally enabled only for Apple touch devices in the maintained ttyd patch. Native `Sel` behavior is therefore **not currently claimed for Android**.

Android testing and feedback are welcome in [issue #6](https://github.com/CaneTLOTW/ha-codex/issues/6). Please include Android/device version, Companion or browser version and results for the toolbar, modifiers, paging/swipe, keyboard controls and copy/paste.

## Project Status

This project started from the original [`kecksdigital/codex-hass`](https://github.com/kecksdigital/codex-hass) codebase but is now maintained as an **independent repository**.

The original upstream `main` has not received a commit since **May 30, 2026**, while fixes and feature pull requests remain open. It currently appears to be unmaintained. Useful upstream contributions are reviewed and selectively ported here rather than treating upstream `main` as the release source.

This repository does **not** claim repository-level or installation-level drop-in compatibility merely because both Apps use the `codex` slug. Home Assistant can assign different repository/App data identities. If you are moving an existing installation from another repository, read [MIGRATION.md](MIGRATION.md) and verify the actual App data directories before copying anything.

## Why This Repository

The original App could become unusable after a runtime npm update because writable Home Assistant mounts are not executable under the App security model, while the unprivileged terminal user cannot safely replace the image-installed CLI.

This repository therefore:

- pins the Codex CLI into the published container image;
- **automatically detects new Codex CLI releases and publishes them as normal Home Assistant App versions**;
- keeps runtime npm updates out of the startup path;
- builds and tests a customized ttyd frontend for Home Assistant mobile use;
- maintains the Home Assistant MCP configuration without overwriting unrelated user settings;
- supports additional remote Streamable HTTP MCP servers and explicit Codex environment variables.

## Install

[![Add Repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FCaneTLOTW%2Fha-codex)

Manual installation:

1. Open **Settings → Apps → App Store** in Home Assistant.
2. Open **Repositories** from the three-dot menu.
3. Add `https://github.com/CaneTLOTW/ha-codex`.
4. Install **Codex**.
5. Start the App and open it from the sidebar.

### HACS

This project is a **Home Assistant App** (formerly called an add-on), not a custom integration. HACS does not manage Home Assistant Apps/add-ons, so this repository should be installed through the Home Assistant **App Store → Repositories** flow above, not through HACS.

## What You Get

- OpenAI Codex CLI running in Home Assistant.
- Prebuilt `amd64` and `aarch64` GHCR images with a generic multi-architecture manifest.
- Automated Codex CLI/model-catalog tracking and image publishing.
- Direct access to `/homeassistant`, `/share`, and `/media`.
- Read-only access to `/ssl` and `/backup`.
- Bundled Home Assistant MCP for entity lookup and service calls, plus the dedicated local Lovelace resource MCP with preview, confirmation, readback and rollback.
- Direct PNG screenshot paste, desktop file/folder upload and iOS native paperclip picker over authenticated ingress.
- Automatic WebSocket reconnect, optional tmux session persistence and private SQLite scratch space.
- Static read-only `/app_configs` visibility and separate local `/addons` sandbox policy; see the security notes above.
- Optional additional remote Streamable HTTP MCP servers.
- Optional environment variables for Codex/MCP sessions.
- Persistent Codex authentication and settings under `/data/codex-home`.
- Model, sandbox, approval, MCP, terminal theme, and session-persistence controls in the Home Assistant UI.
- Touch-friendly two-row mobile terminal controls with `Enter`, `Esc`, `Tab`, one-shot modifiers, paperclip upload, arrows, `Sel`, page navigation, and keyboard controls.
- Native iOS text selection/copy/paste through the opt-in `Sel` mode, while normal terminal input remains optimized for touch.
- iOS software-keyboard avoidance that keeps the active terminal prompt and toolbar above the keyboard.
- Continuous mobile touch scrolling and tmux copy-mode page navigation.
- Web-terminal Codex sessions that preserve output in xterm scrollback.

## Bundled command-line tools

The image intentionally includes a practical Home Assistant troubleshooting/development toolset alongside Codex:

| Area | Included tools |
| --- | --- |
| Scripting/runtime | Python 3.13 (`python3`), Bash, Node.js, npm |
| Source control | Git, GitHub CLI (`gh`) |
| Remote/network | OpenSSH **client** (`ssh`/`scp`/`sftp`), `curl`, OpenSSL |
| Data/search | `jq`, `ripgrep` (`rg`), `grep`, `sed`, `gawk`, `find`/coreutils |
| Editors/session | `nano`, `vim`, `tmux` |
| Archives | `7z`/p7zip |
| Home Assistant | Home Assistant CLI (`ha`), authenticated read-only wrapper (`ha-readonly`), bundled `hass-mcp` helper |
| Codex sandbox/support | `bubblewrap`, ACL tools and the customized ttyd terminal |

The App includes an **SSH client, not an SSH server**; it does not expose a separate inbound SSH service. Tools run inside the App container and remain subject to the App's mounted paths, AppArmor profile and Codex permission mode.

## Languages

The Home Assistant App configuration UI currently ships translations for:

- English (`en`)
- German (`de`)
- Spanish (`es`)
- Brazilian Portuguese (`pt-BR`)

These files cover the current App configuration schema, including MCP servers and environment variables. They localize the Home Assistant App options UI; the Codex CLI itself keeps its own upstream language behavior.

## Home Assistant packaging

The repository follows the current Home Assistant **App** repository model rather than HACS packaging. It provides `repository.yaml`, per-App `config.yaml`, `DOCS.md`, `CHANGELOG.md`, translations, AppArmor policy, prebuilt GHCR images, and a multi-architecture BuildKit publishing workflow.

The build/release setup is intentionally maintained against current Home Assistant App guidance. In particular, the App uses the generic multi-architecture image reference in `config.yaml` and the current composable Home Assistant builder actions instead of the retired legacy builder action.

## Authentication

Codex authentication happens inside the terminal. Home Assistant does not need to store your OpenAI API key, ChatGPT session, or Codex access token in App options.

Credentials that you explicitly configure for an additional MCP server or as an environment variable are stored in Home Assistant App options and made available only to the Codex runtime environment. MCP bearer-token values are referenced from Codex configuration through generated environment-variable names rather than being written directly into `config.toml`.

## Defaults

- Model: `gpt-5.6-sol`; the selectable model list is maintained from the bundled Codex CLI catalog.
- Access: `workspace`.
- Approval policy: `on-request`.
- Session persistence: off by default; previous Codex conversations remain available through `codex resume`.
- Bundled Home Assistant and Lovelace resource MCP: on.
- Screenshot paste and direct file upload: on; legacy trzsz and Remote Control: off.
- Local App source access: `read_only`; `/app_configs` guidance hidden by default (not an access control).
- Codex CLI updates: automatically delivered through Home Assistant App versions, not runtime npm updates.

Use `full_access` only when broad local access inside the App container is intended. Use `codex_approval_policy: never` only when autonomous execution without per-action approval prompts is intended.

## Updates

The scheduled **Update Codex CLI** workflow is the source of automated Codex releases. It checks npm for the newest `@openai/codex`, keeps the model dropdown synchronized with the bundled CLI catalog, increments the App version when needed, and pushes the changed `codex/**` files to `main`. Because its `GITHUB_TOKEN` push does not start another workflow, the updater then dispatches **Publish Codex App** once when changes were made. Ordinary authorized pushes to `main` matching the publisher's path filters still trigger publication directly.

The publish workflow creates the versioned and `latest` images at:

```text
ghcr.io/canetlotw/ha-codex:<version>
```

Enable **Auto update** on the Codex App page if Home Assistant should install newly published App versions automatically.

## Adoption statistics

[Download and repository activity report](stats/adoption/README.md) — daily aggregate GitHub registry counters and trends, not unique installations. No Home Assistant telemetry. See [methodology](docs/ADOPTION_STATISTICS.md).

![GHCR downloads (shared package)](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FCaneTLOTW%2Fha-codex%2Fmain%2Fstats%2Fadoption%2Fbadge.json)

## Documentation

- [Home Assistant App documentation](codex/DOCS.md)
- [Detailed repository guide](codex/README.md)
- [Lovelace resource deployment](codex/docs/LOVELACE_RESOURCE_DEPLOYMENTS.md)
- [Stable 0.5.3 upgrade and rollback](docs/STABLE_0_5_3_PRODUCTION_INSTALL.md)
- [Agent workflow](docs/AGENT_WORKFLOW.md)
- [Migration notes](MIGRATION.md)
- [ttyd mobile-control implementation notes](codex/ttyd-mobile-keys/README.md)

Useful Codex documentation:

- [Codex CLI](https://developers.openai.com/codex/cli)
- [Codex authentication](https://developers.openai.com/codex/auth)
- [Codex configuration](https://developers.openai.com/codex/config-basic)
- [Codex configuration reference](https://developers.openai.com/codex/config-reference)
- [Codex MCP configuration](https://developers.openai.com/codex/mcp)

## Support and Contributions

- [Issues](https://github.com/CaneTLOTW/ha-codex/issues)
- [Pull requests](https://github.com/CaneTLOTW/ha-codex/pulls)

Bug fixes and focused improvements are welcome. Contributions from the original repository are reviewed for compatibility with this repository's image-pinned update model and current Home Assistant App architecture.

## License

MIT License


## Current user guides

- [Lovelace MCP quick start and examples](docs/LOVELACE_MCP_QUICKSTART.md)
- [Browser upload acceptance checklist](docs/BROWSER_UPLOAD_ACCEPTANCE.md)
