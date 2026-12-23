# Changelog

All notable changes to this project will be documented in this file.

## [0.6.2] - 2026-12-23

### Changed
- Update bundled OpenAI Codex CLI to 0.180.0.

## [0.6.1] - 2026-12-18

### Changed
- Update bundled OpenAI Codex CLI to 0.179.0.

## [0.6.0] - 2026-12-16

### Terminal and voice
- Promote the owner-accepted Developer 0.6.0-dev.6 terminal UX: continuous mobile scrolling, existing native selection and direct upload, compact lower microphone button, and optional read-only Files browser with bounded previews/recent files/Git diff.
- Browser speech starts on explicit microphone click. Stop-and-send waits for final recognition; stop-for-editing and insert without Enter remain available. No automatic submission on recognition failure or incomplete results. HTTPS is recommended for microphone access; HTTP browser support is not guaranteed. Optional HA STT requires a configured provider and microphone access.
- Native Codex footer is the default; optional compact/extended presets preserve user-managed statusline settings. Use native /agents and /subagents.

### Optional visual QA and safeguards
- Guided or explicitly selected read-only Puppet discovery, bounded screenshots, separate configurable reviewer, manual policy by default; no unattended browser installation or port changes.
- Workspace explorer is off by default; HA STT is unconfigured by default; private local brokers share the existing authenticated terminal connection, with bounded operations and no arbitrary proxy or new TCP listener.
- Preserve Stable identity, auto boot, persistent state, existing settings, read-only App configuration mount and private workspace protection. Retain the current Stable Codex CLI 0.178.0 and model catalog; no CLI downgrade.
- Developer CI passed both architectures and five browser profiles. Owner confirmed Beta browser speech works over HTTPS on 2026-12-16. HA STT, physical-device coverage, managed reviewer invocation and historical-dialog recovery remain separately tracked; this is not a claim of full runtime acceptance on every client.

### Build validation
- Consolidate image paste, file upload, workspace and STT transport into the single canonical ttyd 1.7.7 patch. Remove the subsequent source-transforming build scripts so the patch validation covers the complete shipped ttyd source.

## [0.5.11] - 2026-12-16

### Changed
- Update bundled OpenAI Codex CLI to 0.178.0.

## [0.5.10] - 2026-12-13

### Changed
- Update bundled OpenAI Codex CLI to 0.177.4.

## [0.5.9] - 2026-12-12

### Changed
- Update bundled OpenAI Codex CLI to 0.177.3.

## [0.5.8] - 2026-12-11

### Changed
- Update bundled OpenAI Codex CLI to 0.177.1.

## [0.5.7] - 2026-12-09

### Changed
- Update bundled OpenAI Codex CLI to 0.175.0.

## [0.5.6] - 2026-12-04

### Changed
- Update bundled OpenAI Codex CLI to 0.174.0.

## [0.5.5] - 2026-12-03

### Changed
- Update bundled OpenAI Codex CLI to 0.173.0.

## [0.5.4] - 2026-11-28

### Security / fix
- Prevent inherited ACL masks from activating execute permission on non-executable regular files during access grants; explicitly constrain their mask to rw-. Regression fixture reproduces the 0644 to 0674 Developer finding and verifies 0664 under ACL and chmod fallback.
- Preserve owner-private directory trees during startup access grants in both real ACL and chmod fallback, including direct descendant targets and resolved symlinks. Ordinary shared workspaces retain existing access behavior; no automatic widening of 0700 roots.
- Do not repair already changed permissions automatically. Restore only explicitly approved exact paths after all old Codex instances capable of granting access are inactive or updated. Existing private workspaces may no longer be accessible to the unprivileged Codex user; configure a deliberately shared workspace instead of weakening private paths.
- This is a preventive fix, not proof of the live JANUS regression actor. See #65/#66 and the private-workspace acceptance checklist. No Core restart is needed.

## [0.5.3] - 2026-11-28

### Added
- Dedicated Lovelace resource MCP (`ha_lovelace_resources`), enabled by the existing `enable_mcp` option: list, set/upsert, delete and explicit rollback of local dashboard resource metadata.
- Hash-versioned URLs, normalized-path duplicate detection, idempotent no-op and ID-preserving updates; native HA WebSocket API, no direct `.storage` writes or Core restart.
- Preview/confirmation, verified readback, targeted root-owned private backup metadata and explicit rollback. Restore after deletion may assign a new ID; asset bytes are restored separately.

### Security
- Isolated privileged launcher and root-owned backup trust boundary; preserve unmanaged user MCP settings.
- Serialize cooperating helper sessions, bind every mutation to a short-lived preview and refuse observed conflicts. No automatic compensating write.
- Native HA resource API is non-atomic across independent clients. Only perform confirmed mutations in a controlled maintenance window; pause all other resource writers and keep asset bytes unchanged. HACS/community paths, unsafe paths and symlinks are protected against mutation.
- Confirmation is single-use, bound to operation/preimage/postimage/hash and expires after 120 seconds. Stop on uncertain results and retain the backup ID.

### Validation and upgrade
- Deployment dev.13 isolated MCP canary: all four tools discovered; create/no-op/update/readback/rollback/delete/restore/cleanup passed, 36 resources before and after. See [acceptance report](https://github.com/CaneTLOTW/ha-codex/issues/65#issuecomment-7238103644). This is Developer acceptance, not a claim of Stable installation.
- Retains Codex CLI 0.172.0, the 0.5.1 screenshot/direct upload features, existing identity, persistent state and access settings. See [resource workflow](docs/LOVELACE_RESOURCE_DEPLOYMENTS.md) and [0.5.3 upgrade checklist](../docs/STABLE_0_5_3_PRODUCTION_INSTALL.md).

## [0.5.2] - 2026-11-24

### Changed
- Update bundled OpenAI Codex CLI to 0.172.0.

## [0.5.1] - 2026-11-24

### Highlight: Screenshot Copy & Paste directly in Codex (Screenshots per Strg+V)
- **Major usability improvement:** Capture a screenshot using Windows **Win+Shift+S** and paste it with **Ctrl+V** into the running Codex terminal in Home Assistant. The screenshot appears as a real image attachment such as `[Image #1]` and Codex can interpret its content. **No Ctrl+C to exit, no shell command, no manual screenshot saving and no extra upload server.**
- Uses the existing authenticated Home Assistant Ingress WebSocket with a private bounded PNG upload (10 MiB limit), secure file permissions, and correct bracketed-paste/ACK handling. Avoids the failed X11 clipboard lookup in the headless Home Assistant container.
- Normal text Ctrl+V and context-menu paste remain supported. Screenshot insertion does not auto-submit the message.

### New: Direct image, file and folder uploads
- **Desktop:** Slim collapsible toolbar beneath Codex for Bild/Datei/Ordner, drag-and-drop and attachment/progress indicators while Codex remains running.
- **iPhone:** Single **📎 paperclip** in the old CapsLock slot of the original two-row (2×8) mobile key bar. Tap once to open Apple's native Photos/Camera/Files chooser, **without** an additional custom drawer. Original selection, paging, modifier and keyboard show/hide keys remain.
- File transfer through the existing authenticated ttyd WebSocket into private persistent Codex storage; random batch folders, 0700 directories, 0600 files, exclusive creation, no symlink traversal. **10 MiB/file, 24 files/selection.** The path of non-image files is inserted in the running prompt; ask Codex to read the contents.
- New configuration options `clipboard_image_paste: true` and `direct_file_upload: true` are ON by default. The older `trzsz` shell-based transfer remains available but opt-in (`file_transfer_enabled: false`). **Uploaded files are not automatically deleted**; monitor App storage.

### Stability, compatibility and security
- Preserves the existing Stable **Codex** identity, slug, automatic start, user settings, login and persistent state. Keeps the previously released 0.5.0 SQLite, Codex launcher and reconnect fixes. Bundled Codex CLI remains pinned to **0.171.0**.
- Public configuration directories of other Home Assistant Apps are mounted read-only at `/app_configs`. **Important:** the `app_configs_visibility` switch only changes Codex instructions, not access to that statically mounted path. Review this additional read-only visibility before updating.
- Remote Control remains optional and OFF by default. No additional exposed upload port. Windows Firefox/HAOS screenshot paste and iPhone image/file selection were verified during Developer testing. Android and optional Remote Control pairing are not claimed as accepted.
- The separate Developer App `Codex Deployment` remains unchanged; no production App is installed automatically by this GitHub publication.

### Upgrade
- Install the Stable **Codex** update through **Home Assistant Settings → Apps → App Store**, not the HACS Marketplace. Preserve and back up existing auth, Codex history, App options and user state; see [the 0.5.1 upgrade checklist](../docs/STABLE_0_5_1_PRODUCTION_INSTALL.md).
- Stable images are published as signed amd64/aarch64 multiarch manifests.

## [0.5.0] - 2026-11-23

### Fixed
- Restore the Home Assistant ingress terminal automatically after transient WebSocket closures (including normal close code 1000). Retain Enter as a fallback and protect against runaway reconnection loops (#34).
- Initialize and validate a writable, private SQLite temporary directory for the interactive Codex process; preserve existing state_5.sqlite and session history after the migration-64 error 14 (#43).
- Avoid the false permission error caused by the Python /usr/local/bin/test executable shadowing the shell builtin. Verify the SQLite temp directory using a dedicated unprivileged shell helper (#45).
- Run the terminal UI through the supported --no-daemon mode without granting execute permission to arbitrary files under /data. Apply the same launch and addons_access sandbox constraints to manual codex, resume and fork invocations after Ctrl+C (#45, #47).
- Avoid walking into different external filesystems during access preparation; retain the existing SSH key ACL exclusions and fail safely when ACL/chmod is unsupported (#32).
- Enforce canonical /addons workspace access checks for explicit read_only and read_write policies.

### Added
- Optional Remote Control app-server with a Home Assistant option (default OFF), independent of the web terminal (#24).
- Developer acceptance regression tests, updated model/agent/dependency guidance, and Home Assistant 2026.11 App Store information.

### Compatibility and release
- Stable App name remains Codex; boot remains auto and normal ingress remains unchanged.
- Existing configured options, session_persistence, Codex login/state and user data must be preserved. No automatic enabling of Remote Control, filesystem mounts or auto-updates.
- Developer image 0.5.0-dev.4 was operator-reported PASS on real Home Assistant OS on 2026-11-23. The Stable image requires separate CI, signed AMD64/AARCH64 publication and a controlled production installation with rollback.

## [0.4.36] - 2026-11-20

### Changed
- Update bundled OpenAI Codex CLI to 0.171.0.

## [0.4.35] - 2026-11-18

### Changed
- Update bundled OpenAI Codex CLI to 0.170.0.

## [0.4.34] - 2026-11-13

### Changed
- Update bundled OpenAI Codex CLI to 0.169.0.

## [0.4.33] - 2026-11-12

### Changed
- Update bundled OpenAI Codex CLI to 0.167.2.

## [0.4.32] - 2026-11-11

### Changed
- Update bundled OpenAI Codex CLI to 0.167.1.

## [0.4.31] - 2026-11-06

### Changed
- Update bundled OpenAI Codex CLI to 0.167.0.

## [0.4.30] - 2026-10-30

### Changed
- Update bundled OpenAI Codex CLI to 0.166.0.

## [0.4.29] - 2026-10-30

### Fixed
- Avoid changing SSH private-key and owner-only file permissions when preparing Codex workspace access (Issue #26).
- Prune protected SSH and other key directories, skip common private-key filenames, and avoid following symlinked workspaces into protected paths.
- Stop creating recursive default group ACLs that could otherwise be inherited by newly created SSH keys; preserve the filtered chmod fallback.

### Notes
- Existing unwanted ACLs are not automatically repaired. Refer to `docs/SSH_KEY_PERMISSIONS.md` for targeted manual checks.
- The existing Codex runtime UID and Supervisor/MCP integration remain unchanged; the broader permissions architecture will be reviewed separately.

## [0.4.28] - 2026-10-28

### Changed
- Update bundled OpenAI Codex CLI to 0.165.0.

## [0.4.27] - 2026-10-23

### Changed
- Update bundled OpenAI Codex CLI to 0.164.0.

## [0.4.26] - 2026-10-16

### Changed
- Update bundled OpenAI Codex CLI to 0.163.0.

## [0.4.25] - 2026-10-10

### Changed
- Update bundled OpenAI Codex CLI to 0.162.1.

## [0.4.24] - 2026-10-09

### Changed
- Update bundled OpenAI Codex CLI to 0.162.0.

## [0.4.23] - 2026-10-08

### Changed
- Update bundled OpenAI Codex CLI to 0.161.0.

## [0.4.22] - 2026-10-06

### Changed
- Update bundled OpenAI Codex CLI to 0.160.1.

## [0.4.21] - 2026-10-02

### Changed
- Update bundled OpenAI Codex CLI to 0.160.0.

## [0.4.20] - 2026-10-01

### Changed
- Update bundled OpenAI Codex CLI to 0.159.3.

## [0.4.19] - 2026-09-30

### Changed
- Update bundled OpenAI Codex CLI to 0.159.2.

## [0.4.18] - 2026-09-29

### Changed
- Update bundled OpenAI Codex CLI to 0.159.0.

## [0.4.17] - 2026-09-28

### Changed
- Update bundled OpenAI Codex CLI to 0.158.0.

## [0.4.16] - 2026-09-26

### Changed
- Update bundled OpenAI Codex CLI to 0.157.1.

## [0.4.15] - 2026-09-25

### Changed
- Update bundled OpenAI Codex CLI to 0.157.0.

## [0.4.14] - 2026-09-23

### Changed
- Update bundled OpenAI Codex CLI to 0.156.1.

## [0.4.13] - 2026-09-19

### Changed
- Update bundled OpenAI Codex CLI to 0.155.1.

## [0.4.12] - 2026-09-18

### Changed
- Update bundled OpenAI Codex CLI to 0.155.0.

## [0.4.11] - 2026-09-10

### Changed
- Update bundled OpenAI Codex CLI to 0.154.0.

## [0.4.9] - 2026-09-05

### Changed
- Update bundled OpenAI Codex CLI to 0.153.4.

## [0.4.8] - 2026-09-04

### Added
- Add hardened iOS native terminal selection/paste handling and touch-only mobile terminal controls.
- Add software-keyboard avoidance so the active terminal prompt remains visible above the iPhone/iPad keyboard in Home Assistant ingress.
- Add read-only Home Assistant diagnostic helpers and expanded in-container troubleshooting tooling for Codex sessions.

### Fixed
- Preserve the accepted Desktop wheel, text-selection, clipboard, right-click, and reconnect behavior while keeping mobile-only handling isolated.
- Canonicalize the ttyd 1.7.7 mobile patch with typed Visual Viewport handling and remove the temporary dev.12 Gate 5 build workaround.

### Changed
- Promote the iPhone- and Desktop-accepted `0.4.4-dev.12` deployment state to stable while retaining the newer stable Codex CLI version.

## [0.4.7] - 2026-09-04

### Changed
- Update bundled OpenAI Codex CLI to 0.153.2.

## [0.4.6] - 2026-09-03

### Changed
- Update bundled OpenAI Codex CLI to 0.153.0.

## [0.4.5] - 2026-09-02

### Changed
- Update bundled OpenAI Codex CLI to 0.152.1.

## [0.4.4] - 2026-09-01

### Changed
- Update bundled OpenAI Codex CLI to 0.152.0.

## [0.4.3] - 2026-08-31

### Changed
- Add dedicated project branding for the Home Assistant App with separate 128×128 icon and 250×100 horizontal logo assets.
- Keep editable SVG masters and a reproducible renderer for the presentation assets.
- Adjust horizontal logo typography so `HA CODEX` and `TERMINAL AUTOMATION` remain fully inside the 250×100 canvas.

## [0.4.2] - 2026-08-31

### Changed
- Document Android mobile-terminal status explicitly: the generic toolbar/paging path is expected to work but still needs real-device feedback, while native `Sel` selection/copy/paste remains Apple-only for now.
- Add a dedicated Android runtime feedback tracker and link it from repository and App documentation.
- Document the command-line toolset included in the App image, including Python 3.13, Git/GitHub CLI, OpenSSH client, Home Assistant CLI, editors, search/data utilities, Node/npm, tmux and archive tooling.
- Clarify that the image contains an outbound SSH client but does not expose an inbound SSH server.

## [0.4.1] - 2026-08-31

### Changed
- Align App image packaging with current Home Assistant BuildKit guidance: use the supported multi-arch `base-python:3.13-alpine3.24` base directly from the Dockerfile and remove the legacy `build.yaml` path.
- Update the composable Home Assistant builder actions to `2026.06.0`, publish current `io.hass.type=app` metadata, and keep signed `amd64`/`aarch64` images plus the generic multi-arch manifest.
- Expand CI to reject legacy `build.yaml`, validate all App translation files against the current configuration schema, and build directly from the Dockerfile.
- Document the automatic Codex CLI/model-catalog update pipeline, supported App UI languages, and the distinction between Home Assistant Apps and HACS.

## [0.4.0] - 2026-08-30

### Added
- Add touch-friendly mobile terminal controls based on the upstream ttyd 1.7.7 mobile-controls work: `Esc`, `Tab`, one-shot `Ctrl`/`Alt`, arrow keys, `PgUp`, `PgDn`, and vertical swipe navigation.
- Add tmux page-navigation bindings and keep managed web-session output in xterm scrollback by disabling Codex's alternate screen for the App session.
- Add managed remote Streamable HTTP MCP servers with reversible merge behavior for pre-existing same-name user configuration.
- Add explicit Codex session environment variables and bearer-token environment indirection so bearer values are not written directly into `config.toml`.
- Add German Home Assistant App translations and current English translations for all managed options.
- Add `DOCS.md` for Home Assistant App documentation and a pull-request validation workflow covering Python tests, shell syntax, YAML parsing, ttyd patch applicability, and an amd64 image build.

### Fixed
- Preserve an explicit `enable_mcp: false` option instead of treating `false` as the default `true`; disabling the bundled MCP server now reliably removes the App-managed `homeassistant` entry.

### Changed
- Replace the earlier mixed touch/automatic-selection-copy ttyd patch with a clean ttyd 1.7.7 mobile-controls patch; desktop clipboard and selection behavior are left to ttyd/xterm rather than coupled to mobile gestures.
- Use the current structured Home Assistant App mount schema and explicitly map `homeassistant_config` to `/homeassistant`; remove the unused `addon_config` mount.
- Document this repository as independently maintained rather than claiming cross-repository drop-in compatibility based on the shared `codex` slug.
- Rewrite migration guidance around actual Home Assistant repository/App data identities instead of assuming an in-place repository switch.

## [0.3.15] - 2026-08-29

### Changed
- Update bundled OpenAI Codex CLI to 0.151.0.

## [0.3.14] - 2026-08-27

### Changed
- Update bundled OpenAI Codex CLI to 0.150.1.

## [0.3.13] - 2026-08-24

### Changed
- Update bundled OpenAI Codex CLI to 0.149.1.

## [0.3.12] - 2026-08-21

### Changed
- Update bundled OpenAI Codex CLI to 0.149.0.

## [0.3.11] - 2026-08-19

### Changed
- Update bundled OpenAI Codex CLI to 0.148.0.

## [0.3.10] - 2026-08-13

### Fixed
- Capture iOS touch gestures from their first movement so Home Assistant does
  not take over terminal scrolling.
- Do not trigger selected-text copying after an intentional touch scroll.

## [0.3.9] - 2026-08-13

### Fixed
- Copy selected terminal text directly on mouse or touch release.
- Keep touch scrolling inside the terminal on iOS instead of scrolling the parent view.

## [0.3.8] - 2026-08-13

### Fixed
- Include ttyd's libwebsockets UV event-loop module in the final App image.

## [0.3.7] - 2026-08-13

### Added
- Add a Home Assistant model dropdown populated from the current Codex CLI catalog.
- Refresh the dropdown automatically when the CLI update workflow detects new models.

## [0.3.6] - 2026-08-13

### Fixed
- Include ttyd's libwebsockets runtime dependencies in the final App image.

### Note
- The Codex update workflow refreshes the model dropdown from the CLI's bundled model catalog.

## [0.3.5] - 2026-08-13

### Changed
- Removed obsolete runtime Codex CLI update options from the App configuration.
- Documented Home Assistant Add-on Store updates as the supported update path.

## [0.3.4] - 2026-08-13

### Added
- Automatically copy selected terminal text through the browser Clipboard API.

### Fixed
- Keep the legacy copy fallback for browsers and Home Assistant WebViews that deny direct clipboard access.

## [0.3.3] - 2026-08-13

### Fixed
- Avoid overriding the browser's right-click behavior, improving native Windows text selection and clipboard access.

## [0.3.2] - 2026-08-07

### Changed
- Update bundled OpenAI Codex CLI to 0.147.0.
### Fixed
- Improve iOS terminal scrolling and selection behavior through documented ttyd/xterm client options.
- Use the canvas renderer for more reliable Safari and iOS rendering.

## [0.3.1] - 2026-08-06

### Changed
- Update bundled OpenAI Codex CLI to 0.146.1.

## [0.3.0] - 2026-08-06

### Fixed
- Pin the Codex CLI in the image build instead of updating it at App startup.
- Prefer the executable image-installed CLI over stale user-level npm launchers.
- Keep the existing add-on slug, options, and persistent state paths for a compatible upgrade.
- Retain `auto_update_codex` only for configuration compatibility; runtime npm updates are disabled.

## [0.2.15] - 2026-05-31

### Fixed
- Stopped exposing `/root/.npm` as the runtime npm cache so Codex CLI updates no longer fail with `EACCES` after the terminal drops to the unprivileged `codex` user
- Gave interactive Codex sessions a persistent user-owned npm cache and global prefix under the persistent Codex user home so `npm install -g @openai/codex@latest` works from the terminal and stays on `PATH`
- Isolated optional startup-time root CLI updates to a temporary root-owned npm cache instead of reusing the interactive session cache

## [0.2.14] - 2026-05-24

### Added
- Installed `bubblewrap` so Codex workspace sandbox mode has the Linux sandbox runtime it expects

### Fixed
- Added a default `BUILD_FROM` value to silence Docker's invalid default build-arg warning while preserving Home Assistant's per-architecture build argument override

## [0.2.13] - 2026-05-24

### Fixed
- Repair saved Codex UI state when `tui.model_availability_nux` is stored as a table/map instead of the integer expected by current Codex CLI versions
- Back up semantically repaired config files as `config.toml.repaired.bak`

## [0.2.12] - 2026-05-24

### Fixed
- Quote TOML table keys for project paths such as `/homeassistant` so generated `config.toml` remains valid after Codex records trusted projects
- Repair legacy invalid `[projects./homeassistant]` config sections by backing up the bad file and rewriting them as `[projects."/homeassistant"]`
- Re-run Codex config merge and repair before every Codex launch from the terminal shell, including retries after Codex exits

## [0.2.11] - 2026-05-24

### Added
- Added a `codex_approval_policy` App option with `on-request`, `untrusted`, and `never` choices
- Documented autonomous mode using `codex_permissions: full_access` together with `codex_approval_policy: never`

### Changed
- Generate Codex `approval_policy` from the App option so users can disable per-action approval prompts when they explicitly choose autonomous mode

## [0.2.10] - 2026-05-24

### Added
- Added a GitHub Actions workflow to publish prebuilt `amd64` and `aarch64` Codex App images to GitHub Container Registry
- Added the `image` field so Home Assistant pulls `ghcr.io/kecksdigital/codex-hass:<version>` instead of building locally

### Fixed
- Passed the per-architecture Home Assistant base image into the GHCR build workflow so Docker builds do not rely on local Supervisor build arguments

### Changed
- Documented the difference between Home Assistant App updates and optional Codex CLI startup updates

## [0.2.9] - 2026-05-24

### Changed
- Rewrote the Codex documentation as a standalone Home Assistant App guide with first-run authentication, model, access, MCP, persistence, and update guidance
- Changed new installs to start with `session_persistence` disabled for a cleaner first sign-in flow
- Reduced tmux history, ttyd client count, and ttyd scrollback for safer startup on smaller Home Assistant systems
- Increased healthcheck startup grace and capped Node heap usage to improve reliability during heavier Codex CLI starts

### Added
- Added optional bounded Codex CLI startup updates with `auto_update_codex` and `codex_update_timeout`
- Added startup validation for the generated Codex config when the installed CLI exposes `codex debug prompt-input`
- Added SHA256 verification for downloaded `ttyd` binaries

### Fixed
- Sanitized terminal font size and update timeout values before using them in startup commands
- Prevented optional Codex CLI runtime updates from inheriting the Home Assistant Supervisor token
- Removed unnecessary `net_admin` from the AppArmor profile

## [0.2.8] - 2026-05-24

### Changed
- Set the starter `default_model` add-on option to `gpt-5.4` instead of leaving Codex to choose its current default
- Added a `codex_permissions` add-on option with `workspace` and `full_access` choices
- Generate Codex `sandbox_mode` from the add-on option, mapping `full_access` to `danger-full-access`
- Documented how to change the model and access level from Home Assistant options

## [0.2.7] - 2026-05-24

### Fixed
- Pre-created the unprivileged Codex runtime user at image build time instead of trying to run `adduser` inside Home Assistant AppArmor at terminal connection time
- Kept the terminal open with an unprivileged diagnostic shell if session startup fails, instead of letting ttyd fall back to its restart prompt
- Made direct-ttyd mode explicitly use the shared `anonymous` Codex home instead of partially emulating per-user runtime accounts
- Moved the tmux socket into the managed Codex state directory and made generated Codex config writable by the runtime user
- Serialized startup config generation and atomically replaced `config.toml` to avoid races when multiple terminals connect
- Added base terminfo data for tmux compatibility with `xterm-256color`

## [0.2.6] - 2026-05-24

### Fixed
- Restored direct ttyd ingress serving on port 7681 so the WebSocket console works behind Home Assistant ingress
- Removed the nginx proxy and ttyd auth-header mode that caused `/ws` 502 responses and ttyd restart prompts
- Updated the healthcheck to probe ttyd directly after removing nginx from the runtime path
- Updated documentation to describe the current shared direct-ttyd ingress identity accurately

### Changed
- Start Codex automatically when the Web UI opens so unauthenticated users are taken directly into the Codex sign-in flow
- Retry Codex by default when startup exits before completion, with an explicit diagnostic shell escape

## [0.2.5] - 2026-05-24

### Fixed
- Fixed the per-user tmux launcher so ttyd opens an interactive shell instead of falling back to its restart prompt
- Added visible session startup errors in the browser terminal when the shell wrapper fails before bash starts

## [0.2.4] - 2026-05-24

### Changed
- Reduced nginx health-check log noise so Web UI proxy errors are easier to see

## [0.2.3] - 2026-05-24

### Fixed
- Switched the nginx upstream from a Unix socket to `127.0.0.1:7682` so ttyd no longer depends on socket permission compatibility
- Expanded the ingress allowlist from a single hard-coded Supervisor IP to private network ranges used by Home Assistant installations

## [0.2.2] - 2026-05-24

### Fixed
- Allowed AppArmor execution of `/usr/sbin/nginx` so the hardened ingress proxy can start correctly
- Moved Codex startup validation out of `/tmp` to avoid Codex helper-binary warnings during MCP config checks

## [0.2.1] - 2026-05-24

### Changed
- Rewrote the Codex documentation to explain installation, per-user sessions, MCP wiring, persistence, and everyday usage more clearly
- Replaced upstream repository links and metadata with the `kecksdigital/codex-hass` repository
- Updated the add-on branding, description, and panel icon so the Codex add-on no longer ships with Claude-oriented presentation

## [0.2.0] - 2026-05-23

### Added
- Per-user Codex homes under `/data/codex-home/users/<ha-user-id>/.codex`
- Dedicated Unix users for each Home Assistant ingress user before the shell starts
- Per-user tmux session isolation keyed by the Home Assistant ingress user id
- Reverse-proxied ingress terminal with nginx in front of ttyd and ttyd bound to a local Unix socket
- `hass-mcp-wrapper` and a privileged root helper so the Supervisor token stays out of the interactive shell
- Non-destructive merging of add-on-managed Codex defaults into each user's `~/.codex/config.toml`
- One-time backup of legacy shared Codex state from `/homeassistant/.codex-home` without auto-assigning it to a user

### Changed
- Moved persistent Codex state out of `/homeassistant` and into `/data/codex-home`
- Removed the shared global ttyd/tmux session model in favor of per-user sessions
- Added startup validation for the generated per-user Codex MCP configuration
- Removed inherited `docker_api` and `full_access` privileges from the Codex add-on

## [0.1.0] - 2026-05-23

### Added
- Initial Codex add-on release alongside the existing Claude Code add-on
- OpenAI Codex CLI installed during image build with `codex --version` validation
- Home Assistant ingress terminal powered by ttyd on port 7681
- Persistent Codex home directory at `/homeassistant/.codex-home`
- Generated `~/.codex/AGENTS.md` with Home Assistant path mapping, log guidance, and MCP notes
- Generated `~/.codex/config.toml` with optional default model selection and Home Assistant MCP wiring
- Session persistence via tmux with the `codex` session name
- Initial architecture support for amd64 and aarch64

### Changed
- Removed Playwright MCP and Claude-specific runtime behavior from the new Codex add-on
- Removed inherited Modbus/serial tooling and UART access from the Codex v1 scope
