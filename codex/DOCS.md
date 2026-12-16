# Codex App documentation

Codex runs the OpenAI Codex CLI inside a Home Assistant App and exposes it through Home Assistant ingress.

## First start

1. Start the App.
2. Open **Codex** from the Home Assistant sidebar.
3. Sign in to Codex using the authentication method offered by the CLI.
4. Use `/homeassistant` as the Home Assistant configuration directory.

The App keeps Codex authentication and user configuration under `/data/codex-home` so they survive App restarts and image updates.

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

Read [the resource deployment guide](docs/LOVELACE_RESOURCE_DEPLOYMENTS.md) before making changes. The resource-management workflow remains unchanged.

## Terminal interaction and native status

Mobile sessions start in continuous scrolling mode; tap Sel for native selection. Voice and optional Files are in the lower toolbar, with native clipboard and direct upload unchanged. Native Codex /statusline, /agents and /subagents provide status and agent controls; explicit user footer presets are preserved.

Optional Visual QA: configure `visual_qa_puppet_host` (internal Puppet App hostname) and `visual_qa_policy` (auto/manual/disabled). Run `codex-visual-qa status` and after approved deployment `codex-visual-qa capture /dashboard/view`; visually inspect each JPEG, not just HTTP status. See [design, setup and gates](../docs/TERMINAL_UX_060.md). No new browser or automatic installation.

## Terminal stability and persistence

The terminal uses the same `--no-daemon` launcher at initial startup and after a manual `codex` or `codex resume` following Ctrl+C. Existing session history under `/data/codex-home` is preserved; SQLite scratch files use a private writable directory within the user state home.

If the Home Assistant sidebar briefly disconnects, the terminal retries its WebSocket automatically. With `session_persistence: true`, the existing tmux session should remain available after reconnecting. This option preserves the session; it does not prevent transport interruptions.

The optional `remote_control_enabled` setting starts the separate native Remote Control app-server and is **OFF by default**. Enabling it requires intentional configuration and independent device-pairing acceptance. It is not needed for the browser terminal.

For Home Assistant 2026.11, install this container App from **Settings → Apps → App Store**, not the integrated HACS Marketplace.

## Screenshots and uploads without leaving Codex (since 0.5.1)

**Screenshot Copy & Paste is the most important change:** Capture a screenshot on Windows with Win+Shift+S, click the running Codex prompt, press Ctrl+V and see an image attachment such as `[Image #1]`. Codex can inspect its real contents. The existing authenticated HA Ingress WebSocket handles the PNG upload; no terminal exit, no shell command, no manually saved screenshot, no new port. **Normal text paste is unchanged.** PNG maximum: 10 MiB.

**Desktop:** A slim, collapsible dock under Codex provides image, file and folder selection and drag-and-drop. **iPhone:** the **📎 paperclip** in the lower mobile toolbar opens the native Photos/Camera/Files chooser immediately with one tap—no additional drawer. Each file is limited to 10 MiB, with 24 files maximum per selection. Uploads are stored in private persistent App state and are **not automatically deleted**. Non-image files are inserted as paths, so ask Codex to open/read them.

The `clipboard_image_paste` and `direct_file_upload` options are enabled by default. The older `trzsz` shell file transfer remains available but disabled by default. Save new settings and restart Codex after changing a switch.

## Mounted paths

| Path | Access | Purpose |
| --- | --- | --- |
| `/homeassistant` | read-write | Home Assistant configuration |
| `/share` | read-write | Home Assistant shared files |
| `/media` | read-write | Home Assistant media |
| `/ssl` | read-only | Home Assistant SSL files |
| `/backup` | read-only | Home Assistant backups |
| `/addons` | Supervisor RW; Codex launch/sandbox default read-only | Local App sources |
| `/app_configs` | read-only static mount | Public configurations from other Home Assistant Apps |

Inside this App, `/homeassistant` corresponds to the Home Assistant Core `/config` directory.

Security note: `/app_configs` is a read-only Supervisor mount of other Apps' **public** configuration directories. `app_configs_visibility` controls whether guidance is shown to Codex, but it does **not** revoke this filesystem access. Review the extra visibility before upgrading.

## Included command-line tools

The App image includes common tools for troubleshooting and project work:

- Python 3.13 (`python3`), Bash, Node.js and npm;
- Git and GitHub CLI (`gh`);
- OpenSSH **client** (`ssh`, `scp`, `sftp`), `curl` and OpenSSL;
- `jq`, `ripgrep` (`rg`), `grep`, `sed`, `gawk`, `find` and core utilities;
- `nano`, `vim` and `tmux`;
- p7zip / `7z`;
- Home Assistant CLI (`ha`), authenticated read-only wrapper (`ha-readonly`) and the bundled `hass-mcp` helper;
- `bubblewrap`, ACL tooling and the customized ttyd web terminal.

The image contains an SSH client, **not an SSH server**. It does not expose a separate inbound SSH service. Commands run inside the App container and remain subject to its AppArmor profile, mounted paths and selected Codex permission mode.

## App options

### Home Assistant MCP

`enable_mcp` controls the bundled `homeassistant` and `ha_lovelace_resources` MCP servers. When enabled, Codex can use the managed MCP helper to query Home Assistant and call services.

Disabling `enable_mcp` removes the App-managed entries. Unrelated user MCP configuration is preserved; previous same-name resource-server configuration is restored where recorded.

When enabled, the App also registers the isolated `ha_lovelace_resources` MCP server. It uses the same protected Supervisor-token helper but exposes only Lovelace resource CRUD and rollback operations. The token is not written to Codex config or MCP output. See [LOVELACE_RESOURCE_DEPLOYMENTS.md](docs/LOVELACE_RESOURCE_DEPLOYMENTS.md) for the mandatory workflow for locally hosted custom cards.

### Additional MCP servers

`mcp_servers` adds remote Streamable HTTP MCP servers:

```yaml
mcp_servers:
  - name: example
    url: https://mcp.example.com/mcp
    bearer_token: your-token
```

Rules:

- `name` must be unique.
- `homeassistant` is reserved; avoid `ha_lovelace_resources`, the other App-managed server.
- `url` must start with `http://` or `https://`.
- `bearer_token` is optional.

When a bearer token is supplied, the App generates an environment-variable name such as `CODEX_MCP_EXAMPLE_BEARER_TOKEN` and references that name from Codex `config.toml`. The token value itself is supplied through the Codex process environment.

If App management later removes a remote MCP server that replaced a same-name user-defined entry, the previous user entry is restored.

### Environment variables

`environment_variables` adds explicitly configured variables to Codex sessions:

```yaml
environment_variables:
  - name: EXAMPLE_TENANT
    value: home
```

Names must use normal environment-variable syntax. Values are stored in Home Assistant App options, so only configure credentials that Codex or its MCP servers are intended to use.

### Model and permissions

- `default_model` chooses the managed startup model.
- `codex_permissions: workspace` maps to Codex `workspace-write`.
- `codex_permissions: full_access` maps to `danger-full-access`.
- `codex_approval_policy` supports `on-request`, `untrusted`, and `never`.

The App merges these managed settings into the persistent user configuration without removing unrelated Codex settings.

### Session persistence

With `session_persistence: true`, the terminal uses tmux so the terminal session can survive browser refreshes and reconnects.

Codex conversations are stored independently of tmux and can be restored with:

```text
codex resume
```

## Languages

The Home Assistant App configuration UI follows the Home Assistant language setting where a shipped translation is available. Current App option translations are English, German, Spanish, and Brazilian Portuguese.

## Terminal controls on Desktop and iOS

Desktop and mobile deliberately use different interaction paths. A narrow desktop browser window does not activate the touch toolbar; the mobile path requires actual touch capability and a mobile/touch platform signal.

| Interaction | Desktop / PC | iPhone / iPad |
| --- | --- | --- |
| Input | Physical keyboard and normal ttyd/xterm controls | Two-row touch toolbar plus the iOS software keyboard |
| Selection | Mouse drag | `Sel` mode, then native long-press/drag selection |
| Copy/Paste | Browser/OS context menu and normal terminal shortcuts | Native iOS Copy/Paste while `Sel` is active |
| Scrolling | Mouse wheel / terminal history | With `Sel` off (default): continuous vertical swipe scrolling. `PgUp` / `PgDn` also work while `Sel` is active. |
| Software keyboard | Not applicable | `Kbd↑` shows it and `Kbd↓` hides it |
| Keyboard avoidance | Not active | Terminal automatically moves/resizes above the software keyboard |

### iOS mobile toolbar

<img width="360" alt="Codex terminal on iOS with mobile controls and keyboard avoidance" src="../docs/assets/ios-keyboard-avoidance-0.4.8.webp" />

*Historical stable `0.4.8` runtime screenshot showing keyboard avoidance. It predates the Voice and optional Files controls in `0.6.0`.*

The current toolbar keeps the existing eight key positions in each row and adds a ninth column:

| Toolbar area | Controls |
| --- | --- |
| Upper row, first eight columns | `Enter`, `←`, `↓`, `↑`, `→`, `Sel`, `PgUp`, `Kbd↑` |
| Lower row, first eight columns | `Esc`, `Tab`, `Ctrl`, `Alt`, `Shift`, `📎`, `PgDn`, `Kbd↓` |
| Ninth column | Voice spans both rows by default. With `workspace_explorer_enabled`, Voice sits above Files. |

| Control | What it does |
| --- | --- |
| `Enter` | Sends Enter. It also follows ttyd's manual reconnect path after a disconnect. |
| `←` `↓` `↑` `→` | Sends the matching arrow key without forcing the software keyboard open. |
| `Sel` | Turns iOS-native selection mode on/off. While active, long-press or drag terminal text and use the native Copy/Paste actions. Native selection consumes the touch gesture path, so finger scrolling through history is not available until `Sel` is turned off again. |
| `PgUp` / `PgDn` | Moves by one terminal page and remains usable while `Sel` is active. With session persistence enabled, this uses tmux copy-mode navigation. |
| `Esc` | Sends Escape. |
| `Tab` | Sends Tab. |
| `Ctrl` / `Alt` / `Shift` | One-shot modifiers for the next eligible key. |
| `📎` | Opens native iOS Photos/Camera/Files selection directly, replacing the old Caps Lock key. |
| `Kbd↑` | Focuses terminal input and opens the iOS software keyboard. |
| `Kbd↓` | Hides the software keyboard and returns the terminal to its normal full-height layout. |
| `Voice` | Opens voice input. In browser mode, dictation starts when supported; stop to edit or choose Stop and send. |
| `Files` (optional) | Opens the read-only workspace explorer when `workspace_explorer_enabled` is enabled. |
| Vertical swipe | Available with `Sel` off. History scrolls during vertical finger movement; selection and horizontal/multi-touch gestures are separate. |

### iOS selection, copy and paste

On iOS, `Sel` temporarily enables a DOM-backed native-selection mode. Long-press/drag terminal output to use the native selection handles and Copy action. Native Paste at the prompt is routed through xterm and inserted once. Leaving `Sel` restores the normal renderer, swipe navigation and terminal input behavior.

While `Sel` is active, normal finger scrolling through terminal history is intentionally unavailable because the touch interaction is handed to native selection. To browse history without leaving `Sel`, use `PgUp` / `PgDn`; to use finger scrolling, turn `Sel` off first. Finger scrolling in the normal mobile mode follows the movement in terminal rows.

`Sel` and the keyboard controls are independent: `Kbd↑` / `Kbd↓` only show or hide the software keyboard and do not change selection mode.

### iOS software-keyboard avoidance

When the software keyboard opens, the usable visual viewport becomes shorter. The terminal detects that change, shortens the existing terminal host by the same amount, refits xterm and brings the active prompt into view. The terminal and toolbar therefore remain above the iOS keyboard instead of being covered by it.

When the keyboard closes or `Kbd↓` is used, the temporary height is removed and the terminal is fitted back to the normal Home Assistant ingress viewport.

The earlier iOS toolbar, native selection/copy/paste path, keyboard show/hide behavior and keyboard avoidance were accepted on-device for stable `0.4.8`. Desktop regression testing separately confirmed that the normal mouse/keyboard selection and input path remained intact. The `0.6.0` changes have a separate [acceptance record](../docs/TERMINAL_UX_060.md).

### Android status / feedback requested

The general toolbar and paging implementation uses generic browser pointer/touch events and is expected to work on Android, but it has **not yet been validated on a real Android Companion/browser runtime**.

The current native `Sel` path is intentionally gated to Apple touch devices, so native selection/copy/paste through `Sel` is **not currently claimed for Android**.

Please report Android results in [GitHub issue #6](https://github.com/CaneTLOTW/ha-codex/issues/6), including device/Android version, Companion or browser version, toolbar/modifier behavior, paging/swipe, keyboard show/hide and copy/paste behavior.

The managed web session disables Codex's alternate screen so output remains available in xterm scrollback. The mobile frontend is maintained as one source patch against clean ttyd 1.7.7; no separate xterm fork or patch-on-patch chain is used.

## Automatic Codex CLI updates

The Codex CLI is pinned into the App image. Runtime npm updates are intentionally not part of App startup.

The repository automatically checks for a newer `@openai/codex` release every day. When a new CLI version or visible model-catalog change is found, the maintenance workflow refreshes the pinned CLI/model list, increments the Home Assistant App patch version and updates the changelog. It commits and pushes the changes to `main` with `GITHUB_TOKEN`, then explicitly dispatches the publisher once because that token's push does not start another workflow. The publisher builds signed `amd64`/`aarch64` images and the generic multi-architecture manifest. Ordinary authorized pushes to `main` matching the publisher's path filters still trigger publication directly.

The resulting Codex CLI update therefore arrives as a normal Home Assistant App update instead of changing the running container in place. Enable Home Assistant **Auto update** on the App page if newly published App versions should be installed automatically.

## Migration from another repository

A matching App slug does not guarantee that two Home Assistant repositories share the same App installation identity or data directory. Read the repository-level [MIGRATION.md](../MIGRATION.md) before moving an existing installation.

## Troubleshooting

### MCP is still present after disabling it

Restart the App after saving `enable_mcp: false`. The App removes both managed bundled MCP entries during configuration merge while preserving unrelated settings.

### Additional MCP server is missing

Check that:

1. its name is unique;
2. the URL starts with `http://` or `https://`;
3. the App was restarted after editing the options.

### Project configuration is ignored

Use `/homeassistant/.codex/config.toml` and make sure `/homeassistant` is trusted by Codex before relying on project-specific configuration.

### Mobile scrolling on iOS

For finger scrolling through terminal history, first turn `Sel` off. The swipe path updates history during vertical finger movement. If you want to keep `Sel` active, use `PgUp` / `PgDn` instead; those page controls continue to work in selection mode. With session persistence enabled, page navigation enters or uses tmux copy mode.

### Mobile selection/copy/paste on iOS

Enable `Sel`, select text with the native iOS handles and use Copy/Paste. Finger scrolling is unavailable while `Sel` owns the touch interaction, so use `PgUp` / `PgDn` or disable `Sel` again when you need to move through history.

### The iOS keyboard covers the terminal

Current versions should automatically shorten/refit the terminal while the software keyboard is open. Use `Kbd↓` to close the keyboard and reset the terminal height, then `Kbd↑` to reopen it. If the prompt or toolbar is still covered, report the iOS version, Home Assistant Companion/browser version and orientation.

### Android mobile behavior

Android is still a requested test target. The generic toolbar/paging path should be tested now; the current native `Sel` path is Apple-only. Report results in [issue #6](https://github.com/CaneTLOTW/ha-codex/issues/6).
