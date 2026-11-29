# Lovelace resource MCP — quick start

Applies to Stable 0.5.4 and Deployment 0.5.4-dev.2 (Codex CLI 0.172.0). Introduced in Stable 0.5.3. The built-in server manages the Home Assistant Lovelace resource registry, not dashboard layouts, JavaScript installation, or general HA configuration.

## Connect and verify

1. In Home Assistant, open Settings → Apps → Codex (or Codex Deployment) → Configuration. Keep `enable_mcp: true` (default).
2. If the setting was changed, save and restart only that App when authorized; no Core restart is required. Open a fresh Codex session if tool discovery is stale.
3. Use Codex's `/mcp` command or ask it to list available MCP tools. The managed local stdio server is `ha_lovelace_resources`. There is no remote MCP URL or manually entered Supervisor credential. Do not expose the Supervisor token to the shell.
4. Ask: “List dashboard resources using ha_config_list_dashboard_resources. Do not change anything.” A successful list returns count and resource metadata; sensitive query values are redacted. If unavailable, check enable_mcp and sanitized App logs. Do not create a privileged workaround or edit .storage.

## Tools and parameters

| Tool | Arguments |
| --- | --- |
| `ha_config_list_dashboard_resources` | none |
| `ha_config_set_dashboard_resource` | url; resource_type (default module); release; optional resource_id; dry_run (default true); non_atomic_confirmation |
| `ha_config_delete_dashboard_resource` | resource_id; dry_run (default true); non_atomic_confirmation |
| `ha_config_rollback_dashboard_resource` | backup_id; dry_run (default true); non_atomic_confirmation |

## Example: deploy an already installed custom card

Assume the reviewed file `/homeassistant/www/example/example-card.js` exists. Use a preview, not a real write, initially:

```json
{
  "url": "/local/example/example-card.js",
  "release": "1.2.0",
  "resource_type": "module",
  "dry_run": true
}
```

Call the set tool with these arguments. The helper computes the file SHA-256 and builds `/local/example/example-card.js?v=1.2.0-<first12hex>`. If status is unchanged, stop. Otherwise review create/update, before/after and hash; preserve the old asset separately. Pause other writers (HACS, UI, other Codex instance) and obtain explicit operator approval. Only then repeat the same arguments with dry_run false and the actual non_atomic_confirmation returned by the preview. It expires after 120 seconds, is single use, and must be used in the same MCP session. A new preview is required if state or asset changes or the token expires.

List resources again, verify ID/URL/type, and refresh the browser. Existing ID is retained on update. Record the returned backup_id for recovery. Do not publish confirmation values.

## Delete and rollback

Preview deletion with resource_id and dry_run true; keep the target asset present for verification. Review and confirm using the same short-lived protocol. For rollback, use backup_id and dry_run true; restore matching asset bytes separately when required and obtain a fresh preview after asset changes. Review the returned plan; only confirm an authorized write. A restored deleted resource may receive a new ID. The helper does not roll back the JS file itself. On ambiguous write outcomes or manual_review_required, inspect the registry; never automatically retry or compensate.

## Safety and limits

Only canonical local assets under /homeassistant/www are writable by this tool surface; symlinks, traversal, duplicates, external URLs and HACS/community mutations are rejected. Backups are targeted, root-private 0700/0600 under /data/codex-managed/lovelace-resource-backups. No direct .storage modification. The native API is not atomic across independent clients; the App lock does not cover HACS/UI/another App. Leave writes in preview if other writers cannot be paused. Operator consent is not independently authenticated by the preview token.

## Verified acceptance

- [Developer full mutation canary](https://github.com/CaneTLOTW/ha-codex/issues/65#issuecomment-7238103644): create/no-op/update/readback/rollback/delete/restore/cleanup PASS, registry returned to 36 entries.
- [Stable 0.5.4 installed readback](https://github.com/CaneTLOTW/ha-codex/issues/65#issuecomment-7242561311): actual Stable session, 36 resources listed, no writes.
- [Final acceptance](https://github.com/CaneTLOTW/ha-codex/issues/65#issuecomment-7242695045): PASS for focused permission/installation scope. No independent fresh startup trace; full mutation canary was on Developer, not repeated on Stable.

See [detailed deployment and concurrency contract](../codex/docs/LOVELACE_RESOURCE_DEPLOYMENTS.md) and [issue #61](https://github.com/CaneTLOTW/ha-codex/issues/61). Every project still needs its own asset and dashboard rendering validation.
