# Codex App for Home Assistant

Codex App puts the OpenAI Codex CLI inside Home Assistant so you can inspect, edit, and troubleshoot Home Assistant configuration from the sidebar.

For the Home Assistant App documentation shown in the App UI, see [DOCS.md](DOCS.md).

## Stable 0.6.0 — terminal, voice and optional Visual QA

- Click the microphone in the existing lower toolbar to start browser speech; use HTTPS and grant microphone access. Stop and send explicitly, or stop to edit the transcript before inserting. On unsupported browsers, use the editable field with OS dictation. Plain LAN HTTP does not guarantee microphone APIs. Browser speech may use an external service.
- Configure `voice_stt_provider` only if a Home Assistant speech-to-text provider is available. HA STT requires microphone access as well, and is not enabled by default.
- Existing native clipboard and direct uploads remain. Mobile uses continuous touch scrolling; the lower toolbar retains the existing technical keys plus Voice. Use Sel for intentional native selection.
- `workspace_explorer_enabled` (default false) exposes a read-only Files dialog for permitted source roots, recent files, previews and per-file HEAD diff; it is not a general file manager or content-secret scanner.
- `terminal_statusline: native` preserves the Codex footer. Compact/extended are optional; custom user presets take precedence. Agent visibility uses native /agents and /subagents.
- Visual QA defaults to manual. Configure an existing authorized Puppet internal hostname and use `codex-visual-qa status` / `codex-visual-qa capture /dashboard/view`. Review actual screenshots. Optional guided setup and dedicated reviewer are configurable; no automatic Puppet installation or changes to its port mappings.
- Stable retains the Codex name, slug, auto boot and access settings, with CLI 0.178.0. Operator-confirmed Beta speech over HTTPS and automated browser tests are not full real-device or HA-STT coverage. See [development history and acceptance limits](../docs/TERMINAL_UX_060.md).

## Private workspace protection

Existing private workspace grants do not widen owner-private directories. See [acceptance checklist](../docs/PRIVATE_WORKSPACE_ACCEPTANCE.md).

## Features introduced in Stable 0.5.3

The 0.5.3 feature set adds a dedicated **Lovelace resource-management MCP** alongside the existing Home Assistant MCP. With `enable_mcp: true` (the default), Codex can list local dashboard resources, preview and confirm registration/update or deletion, verify the result and explicitly roll back targeted resource metadata. This is particularly useful for deploying custom dashboard JavaScript cards without editing Home Assistant's internal storage or restarting Core.

The four tools are `ha_config_list_dashboard_resources`, `ha_config_set_dashboard_resource`, `ha_config_delete_dashboard_resource` and `ha_config_rollback_dashboard_resource`. Assets must already be installed under `/homeassistant/www`; registrations use release and SHA-256 versioning, preserve existing resource IDs on update, reject duplicate paths and protect HACS/community resources from mutation. Changes require a same-session, single-use preview confirmation within 120 seconds and explicit operator approval. Targeted backups are private; restoring deleted metadata can allocate a new ID, and restoring old asset bytes is a separate step.

**Safety boundary:** the Supervisor token stays outside the interactive shell, and the helper cannot guarantee atomic changes across independent HA clients. Pause other resource writers (including the other Codex App), keep the asset unchanged during the operation, and stop on uncertain results or conflicts; never automatically retry or compensate.

See [Lovelace resource deployment](docs/LOVELACE_RESOURCE_DEPLOYMENTS.md) for exact operation and rollback instructions. The resource-management workflow remains unchanged. The 0.5.1 terminal improvements remain available:


**Paste screenshots directly into running Codex with Ctrl+V.** After taking a Windows screenshot (for example with Win+Shift+S), press Ctrl+V in the Home Assistant terminal and see an image attachment like `[Image #1]`. Codex can read the actual screenshot without exiting to the shell, running an upload command, or manually saving an intermediate file. Ordinary text paste remains supported.

On desktop, a collapsible upload dock handles images, files, folders and drag-and-drop. On iPhone, tap the **📎 paperclip** at the original Caps Lock key position to launch Apple's native Photos/Camera/Files chooser directly. No extra custom upload panel. Files are stored privately (10 MiB per file; up to 24 per selection) and persist until manually removed. For non-image files, ask Codex to open the inserted path.

Clipboard screenshots and direct file uploads are ON by default; legacy `trzsz` and Remote Control are optional and OFF by default. Review the additional read-only `/app_configs` mount of other Apps' public configuration folders. See the detailed [changelog](CHANGELOG.md) and [0.5.3 production upgrade checklist](../docs/STABLE_0_5_3_PRODUCTION_INSTALL.md).


## How It Works

1. Home Assistant opens Codex through ingress.
2. A customized ttyd 1.7.7 build serves the browser terminal on port `7681`.
3. The terminal starts in `/homeassistant`.
4. Codex state is persisted under `/data/codex-home/users/anonymous/.codex`.
5. Managed defaults are merged into `~/.codex/config.toml` without deleting unrelated user configuration.
6. The App generates `~/.codex/AGENTS.md` with Home Assistant path and MCP guidance.
7. The bundled `homeassistant` and `ha_lovelace_resources` MCP servers are managed when `enable_mcp` is enabled.
8. Additional remote Streamable HTTP MCP servers can be managed from App options.
9. Touch-capable mobile clients get a two-row terminal key bar, page navigation, keyboard controls and keyboard avoidance; native `Sel` selection mode is currently Apple-specific. Narrow desktop windows stay on the desktop interaction path.

OpenAI authentication stays in Codex's persistent home. Credentials explicitly configured for remote MCP servers or environment variables are stored in Home Assistant App options and supplied to the Codex process environment.

## Install

1. Add `https://github.com/CaneTLOTW/ha-codex` to **Settings → Apps → App Store → Repositories**.
2. Install **Codex**.
3. Review the App options.
4. Start the App.
5. Open **Codex** from the Home Assistant sidebar.

The App is published as prebuilt multi-architecture GHCR images.

## First Sign-In

Codex starts automatically when the terminal opens. If normal browser authentication cannot complete from the Home Assistant container, use device authentication:

```bash
codex login --device-auth
```

Codex caches the login in its persistent home.

## Paths

| Path | Purpose | Access |
| --- | --- | --- |
| `/homeassistant` | Home Assistant configuration | read-write |
| `/share` | Shared Home Assistant files | read-write |
| `/media` | Media files | read-write |
| `/ssl` | SSL certificates | read-only |
| `/backup` | Backups | read-only |
| `/addons` | Local App source trees | Supervisor RW mount; Codex launch/sandbox policy defaults to `read_only` |
| `/app_configs` | Other Apps' public configurations | static read-only; guidance switch does not revoke access |

When documentation or a prompt refers to Home Assistant Core `/config`, use `/homeassistant` inside this App.

## Bundled command-line tools

The published image includes a practical development and troubleshooting environment so Codex can do more than edit YAML:

| Area | Included tools |
| --- | --- |
| Scripting/runtime | Python 3.13 (`python3`), Bash, Node.js, npm |
| Source control | Git, GitHub CLI (`gh`) |
| Remote/network | OpenSSH **client** (`ssh`/`scp`/`sftp`), `curl`, OpenSSL |
| Data/search | `jq`, `ripgrep` (`rg`), `grep`, `sed`, `gawk`, `find` and GNU/core utilities |
| Editors/session | `nano`, `vim`, `tmux` |
| Archives | p7zip / `7z` |
| Home Assistant | Home Assistant CLI binary (`ha`), authenticated read-only wrapper (`ha-readonly`), bundled `hass-mcp` helper |
| Sandbox/support | `bubblewrap`, ACL tools, customized ttyd |

The App contains an **SSH client only**. It does not run or expose an inbound SSH server. All commands execute inside the App container and are constrained by its AppArmor profile, mounted Home Assistant paths and the selected Codex permission mode.

The interactive Codex shell intentionally does **not** receive the Supervisor token. The raw `ha` CLI is present for completeness, but authenticated Core diagnostics are exposed through the narrow `ha-readonly` wrapper instead. It permits only `ha-readonly core info`, `ha-readonly core check`, and `ha-readonly core logs`; mutations remain unavailable through that wrapper. Entity/state work should normally use the managed `homeassistant` MCP server.

## Terminal controls: Desktop vs iOS

Desktop and touch/mobile interaction are intentionally isolated from each other. Mobile activation is capability-based: a narrow desktop browser window does not suddenly receive the mobile toolbar.

| Interaction | Desktop / PC | iPhone / iPad |
| --- | --- | --- |
| Input | Physical keyboard and standard ttyd/xterm input | iOS software keyboard plus fixed touch controls |
| Selection | Plain left-drag uses xterm/browser selection | Turn on `Sel`, then use native long-press/drag selection |
| Copy/Paste | Native browser/OS context menu and standard terminal shortcuts | Native iOS Copy/Paste while `Sel` is active |
| History | Mouse wheel / terminal scrollback | With `Sel` off: continuous vertical swipe scrolling in terminal rows. `PgUp` / `PgDn` remain available even while `Sel` is active. |
| Mouse/application input | Normal desktop path; Alt can leave application mouse handling untouched | Not used for the touch toolbar path |
| Context menu | Browser/Windows context menu remains available | Native iOS selection callout while `Sel` is active |
| Software keyboard | Not applicable | `Kbd↑` opens and `Kbd↓` hides it |
| Keyboard avoidance | Not active | Terminal resizes and refits so the active prompt stays above the keyboard |

### iOS runtime

<img width="360" alt="Codex terminal on iOS with mobile controls and software-keyboard avoidance" src="../docs/assets/ios-keyboard-avoidance-0.4.8.webp" />

*Historical stable `0.4.8` runtime screenshot showing keyboard avoidance. It predates the Voice and optional Files controls in `0.6.0`.*

The current toolbar keeps the existing eight key positions in each row and adds a ninth column:

| Toolbar area | Controls |
| --- | --- |
| Upper row, first eight columns | `Enter`, `←`, `↓`, `↑`, `→`, `Sel`, `PgUp`, `Kbd↑` |
| Lower row, first eight columns | `Esc`, `Tab`, `Ctrl`, `Alt`, `Shift`, `📎`, `PgDn`, `Kbd↓` |
| Ninth column | Voice spans both rows by default. With `workspace_explorer_enabled`, Voice sits above Files. |

| Control | Detailed behavior |
| --- | --- |
| `Enter` | Sends Enter. It also follows ttyd's manual reconnect path when the WebSocket is disconnected. |
| `←` `↓` `↑` `→` | Sends the matching cursor key without forcing the software keyboard open. |
| `Sel` | Toggles the Apple-native selection path. ttyd temporarily uses DOM-rendered terminal rows so WebKit can provide native selection handles and callouts. Native Copy and Paste are available while active. Because native selection owns the touch gesture path, finger scrolling through history is unavailable until `Sel` is turned off again. |
| `PgUp` / `PgDn` | Navigates by page and remains usable while `Sel` is active. With `session_persistence: true`, the page controls integrate with tmux copy mode. |
| `Esc` | Sends Escape. |
| `Tab` | Sends Tab for normal shell/Codex completion and navigation. |
| `Ctrl` | One-shot Ctrl modifier for the next eligible key. |
| `Alt` | One-shot Alt modifier for the next eligible key. |
| `Shift` | One-shot Shift modifier for the next eligible key. |
| `📎` | Opens the native iOS Photos/Camera/Files picker directly in one tap; no extra upload panel. |
| `Kbd↑` | Focuses xterm's helper input and explicitly opens the iOS software keyboard. It does not change `Sel` mode. |
| `Kbd↓` | Blurs terminal input, hides the iOS software keyboard, removes the temporary keyboard-avoidance height and refits the terminal to full size. |
| `Voice` | Opens voice input. In browser mode, dictation starts when supported; stop to edit or choose Stop and send. |
| `Files` (optional) | Opens the read-only workspace explorer when `workspace_explorer_enabled` is enabled. |
| Vertical swipe | Available with `Sel` off. History follows vertical finger movement in terminal rows. |

### iOS selection and history navigation

`Sel` deliberately trades normal touch scrolling for native iOS text selection. While `Sel` is active, long-press/drag terminal output to select text and use native Copy/Paste. To move through history without leaving selection mode, use `PgUp` / `PgDn`. To scroll with a finger, turn `Sel` off first.

Finger scrolling in normal mobile mode updates history continuously during vertical movement in terminal-row increments. Horizontal and multi-touch gestures remain separate.

### iOS software-keyboard avoidance

When xterm's input is focused and the iOS visual viewport shrinks by the software-keyboard height, ttyd shortens the existing terminal host by the same amount and runs the normal fit path. On the opening transition it brings the active prompt into view. The toolbar therefore moves up with the usable terminal instead of being covered by the keyboard.

When the keyboard closes, or `Kbd↓` explicitly blurs terminal input, the temporary inline height is removed and xterm is fitted back to the normal Home Assistant ingress viewport. This path does not toggle `Sel`, does not alter Paste handling, and is not enabled for desktop clients.

The earlier touch toolbar, native iOS selection/copy/paste path, keyboard show/hide controls and keyboard avoidance were accepted on-device on iPhone for stable `0.4.8`. Desktop regression acceptance confirmed that wheel scrolling, mouse selection, clipboard/context-menu behavior and normal desktop input remained intact. The `0.6.0` changes have a separate [acceptance record](../docs/TERMINAL_UX_060.md).

### Android status

The toolbar itself uses generic pointer/touch events and the scrolling path is not gated to Apple devices. Toolbar buttons, modifiers, page navigation, keyboard show/hide, touch scrolling and tmux integration are therefore **expected to work on Android**, but this has not yet been verified on a real Android Home Assistant Companion/browser runtime.

Native `Sel` mode is intentionally different: the maintained ttyd patch currently enables its native-touch selection path only for Apple touch devices. Android native selection/copy/paste through `Sel` is **not currently supported or claimed**.

Android runtime feedback is requested in [issue #6](https://github.com/CaneTLOTW/ha-codex/issues/6). A useful test report includes Android/device version, Home Assistant Companion or browser version, orientation, toolbar/modifier results, paging/swipe behavior, keyboard show/hide and copy/paste behavior.

The managed web session starts Codex with `tui.alternate_screen="never"` so previous output remains available in xterm scrollback. Embedded Home Assistant ingress avoids adding a duplicate iOS bottom safe-area inset.

The mobile implementation is kept in `ttyd-mobile-keys/ttyd-1.7.7-mobile-keys.patch`, applied directly to clean ttyd 1.7.7. There is no patch-on-patch chain or separate xterm fork. Desktop text selection, native browser context menus, and normal ttyd/xterm clipboard shortcuts remain separate from the mobile selection mode.

## App Options

| Option | Default | Purpose |
| --- | --- | --- |
| `enable_mcp` | `true` | Manage both bundled MCP servers |
| `remote_control_enabled` | `false` | Optional native Remote Control app-server; pairing acceptance pending |
| `file_transfer_enabled` | `false` | Legacy trzsz shell transfer |
| `clipboard_image_paste` | `true` | Direct PNG clipboard screenshot paste |
| `direct_file_upload` | `true` | Desktop and mobile upload controls |
| `app_configs_visibility` | `hidden_from_guidance` | Guidance only, not filesystem access control |
| `addons_access` | `read_only` | Local App source sandbox/launch policy |
| `terminal_font_size` | `14` | Web-terminal font size, clamped to `10-24` |
| `terminal_theme` | `dark` | Dark or light terminal theme |
| `working_directory` | `/homeassistant` | Starting directory |
| `session_persistence` | `false` | Reattach the terminal through tmux |
| `default_model` | `gpt-5.6-sol` | Managed startup model; choices follow the bundled CLI catalog |
| `codex_permissions` | `workspace` | Codex sandbox profile |
| `codex_approval_policy` | `on-request` | Codex action-approval policy |
| `mcp_servers` | `[]` | Additional remote Streamable HTTP MCP servers |
| `environment_variables` | `[]` | Additional variables supplied to Codex sessions |

## Home Assistant MCP

When `enable_mcp` is `true`, the App manages a `homeassistant` MCP entry using `/usr/local/bin/hass-mcp-wrapper`.

The Home Assistant Supervisor token is not exported into the interactive shell. It is written to a protected runtime file and used only through the privileged helper path for the bundled Home Assistant MCP server.

The dedicated `ha_lovelace_resources` server is also managed through this option. An explicit `enable_mcp: false` is preserved; disabling removes the managed entries and preserves unrelated user configuration, including restoration of a previous same-name resource server where recorded. Avoid both managed names for additional MCP servers.

## Additional MCP Servers

Remote Streamable HTTP MCP servers can be configured in App options:

```yaml
mcp_servers:
  - name: example
    url: https://mcp.example.com/mcp
    bearer_token: your-token
```

Rules:

- names must be unique;
- `homeassistant` is reserved; do not reuse `ha_lovelace_resources` (managed resource server);
- URLs must begin with `http://` or `https://`;
- bearer tokens are optional.

A supplied bearer token is placed in a generated runtime environment variable and Codex receives only the variable name through `bearer_token_env_var` in `config.toml`.

Managed MCP entries are reversible. If App management replaces a same-name user-defined server, the previous user configuration is restored when App management for that server is removed.

## Environment Variables

Additional environment variables can be configured explicitly:

```yaml
environment_variables:
  - name: EXAMPLE_TENANT
    value: home
```

Variable names are validated. Values are available to the Codex runtime, so only configure credentials intended for Codex or its MCP servers.

## Models and Access

`default_model` controls only the startup default. Use `/model` inside Codex to switch during a session.

`codex_permissions` maps as follows:

| Option | Codex setting |
| --- | --- |
| `workspace` | `workspace-write` |
| `full_access` | `danger-full-access` |

`codex_approval_policy` supports `on-request`, `untrusted`, and `never`.

For autonomous operation you may deliberately combine:

```yaml
codex_permissions: full_access
codex_approval_policy: never
```

This removes the local Codex sandbox and per-action approval prompts inside the resources exposed to the App.

## Persistence

Codex user state is stored under:

```text
/data/codex-home/users/anonymous/.codex
```

Project-specific Codex configuration belongs in:

```text
/homeassistant/.codex/config.toml
```

Project instructions belong in:

```text
/homeassistant/AGENTS.md
```

Codex project configuration is loaded only for trusted projects.

## Session Persistence

With `session_persistence: true`, ttyd attaches to a tmux session. Browser refreshes and disconnects can then reattach to the same terminal process.

Codex conversations themselves survive independently and can be reopened with:

```bash
codex resume
```

Useful tmux controls include `Ctrl+b [` for copy mode and `q` to leave copy mode. The mobile `PgUp` and `PgDn` controls are also mapped to tmux copy-mode navigation.

## Codex CLI Updates

The Codex CLI is pinned during image build. Runtime npm updates are intentionally disabled.

A scheduled GitHub Actions workflow checks for new `@openai/codex` releases, updates the image pin and model catalog, increments the App version, and publishes a new GHCR image. Home Assistant **Auto update** can install those App releases automatically.

## Migration

This repository is maintained independently from the repository it originally derived from. A matching `codex` slug does not guarantee that Home Assistant treats two repository entries as one installation or assigns them the same data directory.

Read [../MIGRATION.md](../MIGRATION.md) before moving an existing installation between repositories.

## Troubleshooting

### MCP remains enabled after switching it off

Save `enable_mcp: false` and restart the App. Both managed bundled entries are disabled; unrelated user MCP entries are preserved.

### An additional MCP server does not appear

Check that its name is unique, its URL begins with `http://` or `https://`, and the App was restarted after changing options.

### Project config is ignored

Confirm the file is `/homeassistant/.codex/config.toml` and that `/homeassistant` is trusted by Codex.

### Terminal output disappears when Codex redraws

The managed web session disables the alternate screen. If the behavior persists, verify that you are using the Codex session opened automatically by the App rather than a separately launched CLI with custom TUI settings.

### Mobile scrolling on iOS

Turn `Sel` off before finger-scrolling through terminal history. History updates during vertical finger movement in terminal-row increments. If you want to keep selection mode active, use `PgUp` / `PgDn`; page navigation continues to work while `Sel` is on.

### Mobile copy/paste is awkward on iOS

Enable `Sel`, long-press terminal text for the native selection handles, then use the native Copy action. For Paste, use the native iOS Paste action at the prompt while `Sel` is active. Finger scrolling is unavailable in this mode, so use `PgUp` / `PgDn` or turn `Sel` off when you need to move through history.

### The iOS keyboard covers the prompt or toolbar

Current versions should automatically reduce the terminal height while the software keyboard is open. Use `Kbd↓` to close the keyboard and reset the terminal height. If the prompt or toolbar is still covered after reopening with `Kbd↑`, report the iOS version, Home Assistant Companion/browser version and orientation.

### What about Android copy/paste?

Android is still an explicit feedback/test area. The generic toolbar should be testable now, but the current native `Sel` path is Apple-only. Please report Android behavior in [issue #6](https://github.com/CaneTLOTW/ha-codex/issues/6).

## References

- [Codex CLI](https://developers.openai.com/codex/cli)
- [Codex authentication](https://developers.openai.com/codex/auth)
- [Codex configuration](https://developers.openai.com/codex/config-basic)
- [Codex configuration reference](https://developers.openai.com/codex/config-reference)
- [Codex MCP](https://developers.openai.com/codex/mcp)

## Support

- [Repository](https://github.com/CaneTLOTW/ha-codex)
- [Issues](https://github.com/CaneTLOTW/ha-codex/issues)
