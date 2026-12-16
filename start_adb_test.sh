#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -x "$ROOT/tools/android-sdk/platform-tools/adb" ]; then
  ADB="$ROOT/tools/android-sdk/platform-tools/adb"
else
  ADB="$(command -v adb)"
fi

echo "=== Checking ADB device ==="
"$ADB" devices

echo "=== Installing 64-bit Pocket Fleet APK ==="
"$ADB" install -r "$ROOT/pocket-fleet-arm64.apk"

echo "=== Forwarding ports over USB (adb reverse 8480 + match servers 8485..8490) ==="
"$ADB" reverse tcp:8480 tcp:8480
for p in 8485 8486 8487 8488 8489 8490; do
    "$ADB" reverse "tcp:$p" "tcp:$p"
done

echo "=== Starting Pocket Fleet server emulator & launching app (Ctrl+C to stop) ==="
(sleep 1 && "$ADB" shell am force-stop air.com.odcaf.pocketfleet64 && "$ADB" shell am start -n air.com.odcaf.pocketfleet64/.AIRAppEntry) &
exec python3 -u "$ROOT/server/pf_server.py"
