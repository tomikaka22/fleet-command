#!/usr/bin/env bash
# Install and start Pocket Fleet Server Emulator as a rootless Podman systemd Quadlet.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
QUADLET_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/containers/systemd"

echo "=== 1. Building OCI image (localhost/pocketfleet-server:latest) ==="
podman build -t localhost/pocketfleet-server:latest -f "$ROOT/Containerfile" "$ROOT"

echo "=== 2. Installing Quadlet units -> $QUADLET_DIR ==="
mkdir -p "$QUADLET_DIR"
cp "$ROOT/deploy/quadlet/pocketfleet-data.volume" "$QUADLET_DIR/"
if [ ! -f "$QUADLET_DIR/pocketfleet.container" ]; then
  cp "$ROOT/deploy/quadlet/pocketfleet.container" "$QUADLET_DIR/"
else
  echo "  Keeping existing $QUADLET_DIR/pocketfleet.container (compare with deploy/quadlet/pocketfleet.container for updates)"
fi

echo "=== 3. Reloading systemd user daemon & restarting pocketfleet.service ==="
systemctl --user daemon-reload
systemctl --user restart pocketfleet.service
systemctl --user --no-pager status pocketfleet.service || true

echo ""
echo "=== Done! ==="
echo "  Admin WebUI : http://127.0.0.1:8480/admin"
echo "  Keep running after logout : loginctl enable-linger \"$USER\""
echo "  Open firewalld ports      : sudo firewall-cmd --permanent --add-port=8480/tcp --add-port=8485-8490/tcp && sudo firewall-cmd --reload"
