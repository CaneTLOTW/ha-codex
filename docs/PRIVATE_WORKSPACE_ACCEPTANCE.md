# Private workspace grant protection / CDX-01

Stable 0.5.4 and Deployment 0.5.4-dev.2 share the same access helper and tests. CLI 0.172.0. No changes to HA Core, JANUS guard or project data.

## Before an App update
- Record installed version, identity, settings, boot, watchdog, auto-update, and current terminal/session behavior. Back up only the affected App; verify the restore path. No simultaneous App restarts or unrelated deployments.
- Identify the exact private roots from JANUS #38 and collect read-only stat (mode, owner/group, ctime) and ACL where available. Correlate startup logs; source-level mechanism is not live attribution. Do not include private content or credentials.
- Use an isolated disposable shared fixture with a 0755 parent, a 0700 private subtree containing ordinary-mode children, and a normal shared sibling. Snapshot modes/ACLs, including child files. Do not use existing project data as a mutation fixture.

## Developer acceptance
- Update Deployment only via Supervisor UI after publication verified. Keep existing identity, options, boot manual and state. Confirm version, CLI, ingress and MCP discovery/list readback. No Core restart.
- Verify fixture after App startup and one separately approved repeat startup: private root and children unchanged, normal workspace accessible as expected. If actual ACL access cannot be observed, record limitation and do not claim PASS.
- Record results in #65. Stop on unexpected permissions, loss of normal access or session failure. No broader grants, recursive chmod/chown or guard relaxation. Roll back the affected App only if approved.

## Inherited ACL regression (dev.2)
- Create a disposable shared parent with inherited default group ACL containing execute, create an ordinary file and chmod it to 0644 (execute masked). Verify before grant with getfacl. Run updated helper twice: expected file mode 0664, mask::rw-, no effective execute. Repeat independently with fresh fixture and chmod fallback. Executable scripts remain executable; private tree unchanged. Never alter inherited ACLs on real /share or on JANUS paths. Existing already-executable files are not automatically repaired. This is a narrow no-new-execute fix, not a general audit of all named ACL effective permissions.

## Stable and JANUS recovery
- Stable release/installation follows Developer acceptance and full publish verification. Update the existing Stable App only; verify version/identity/options, normal access and private fixture again.
- Do not restore JANUS roots until both old permission-granting Codex Apps are updated or stopped. Coordinate exactly one targeted restoration with JANUS #38; preserve owner/group and verify ACL as well as 0700. Do not alter other files or archives. JANUS operator starts its App and checks normal balance publication separately.

## Limits
The helper protects paths based on observed Unix mode and prunes private trees; it is not a general filesystem sandbox or atomic defense against concurrent directory changes. Previously broadened paths are not automatically recognizable as private. No general repair or new access permissions are granted to private paths.
