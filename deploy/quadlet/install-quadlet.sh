#!/usr/bin/env bash
# Install and start Fleet Command as a rootless Podman systemd Quadlet.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
QUADLET_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/containers/systemd"

echo "=== 1. Building OCI image (localhost/fleet-command:latest) ==="
podman build -t localhost/fleet-command:latest -f "$ROOT/Containerfile" "$ROOT"

echo "=== 2. Installing Quadlet units -> $QUADLET_DIR ==="
mkdir -p "$QUADLET_DIR"
cp "$ROOT/deploy/quadlet/fleet-command-data.volume" "$QUADLET_DIR/"
if [ ! -f "$QUADLET_DIR/fleet-command.container" ]; then
  cp "$ROOT/deploy/quadlet/fleet-command.container" "$QUADLET_DIR/"
else
  echo "  Keeping existing $QUADLET_DIR/fleet-command.container (compare with deploy/quadlet/fleet-command.container for updates)"
fi

echo "=== 3. Reloading systemd user daemon & restarting fleet-command.service ==="
systemctl --user daemon-reload
systemctl --user restart fleet-command.service
systemctl --user --no-pager status fleet-command.service || true

echo ""
echo "=== Done! ==="
echo "  Admin WebUI : http://127.0.0.1:8480/admin"
echo "  Keep running after logout : loginctl enable-linger \"$USER\""
echo "  Open firewalld ports      : sudo firewall-cmd --permanent --add-port=8480/tcp --add-port=8485-8490/tcp && sudo firewall-cmd --reload"
