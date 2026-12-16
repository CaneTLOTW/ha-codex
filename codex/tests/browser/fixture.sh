#!/bin/bash
# Isolated synthetic CI container, never run on an actual HA host.
set -euo pipefail
mkdir -p /homeassistant/custom_components/fixture /homeassistant/www
cd /homeassistant/custom_components/fixture
printf 'export const value = 42;\n' > card.js
git init -q
git add card.js
git -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm base
printf 'export const value = 43;\n' > card.js
printf 'secret: not-for-browser\n' > secrets.yaml
chown -R 22000:0 /homeassistant/custom_components/fixture
chmod 755 /homeassistant /homeassistant/custom_components /homeassistant/custom_components/fixture
chmod 644 card.js secrets.yaml
socket_dir="$(mktemp -d /tmp/codex-workspace.XXXXXXXX)"
chown 22000:0 "$socket_dir"
chmod 700 "$socket_dir"
export CODEX_WORKSPACE_SOCKET="$socket_dir/socket"
su-exec 22000:0 env -i PATH=/usr/local/bin:/usr/bin:/bin /usr/local/bin/python3 -I \
  /usr/local/bin/codex-workspace-server "$CODEX_WORKSPACE_SOCKET" &
for i in {1..40}; do
  [[ -S "$CODEX_WORKSPACE_SOCKET" ]] && break
  sleep .05
done
[[ -S "$CODEX_WORKSPACE_SOCKET" ]]
exec ttyd --port 7681 --writable --index /usr/share/ttyd/mobile-index.html \
  -t rendererType=canvas -t scrollback=5000 -t enableCodexWorkspace=true \
  -t enableCodexHAStt=false -t enableCodexFileUpload=false -t enableCodexImagePaste=false \
  /bin/bash -c 'for i in $(seq 1 200); do printf "fixture-line-%03d\n" "$i"; done; printf "fixture-ready\n"; exec /bin/bash --noprofile --norc -i'
