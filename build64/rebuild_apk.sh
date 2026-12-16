#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: $0 <server_host_or_ip> [http_port] [output_apk]"
  echo "Example: $0 192.168.1.50 8480"
  exit 1
fi

HOST="$1"
PORT="${2:-8480}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_APK="${3:-$ROOT/pocket-fleet-arm64.apk}"
FPS="${PF_FPS:-120}"
TOOLS="$ROOT/tools"
BUILD="$ROOT/build64"

BASE_URL="http://${HOST}:${PORT}"
echo "=== Patching pocketfleet.swf -> ${BASE_URL} (${FPS} FPS) ==="
python3 "$BUILD/patch_swf_url.py" \
  "$ROOT/extracted/assets/pocketfleet.swf" \
  "$BUILD/app/pocketfleet.swf" \
  "$BASE_URL" \
  --fps "$FPS"

echo "=== Packaging 64-bit arm64-v8a APK -> ${OUT_APK} ==="
rm -f "$OUT_APK"
mkdir -p "$TOOLS/android-home"
ANDROID_USER_HOME="$TOOLS/android-home" \
GRADLE_USER_HOME="$TOOLS/gradle-home" \
JAVA_HOME="$TOOLS/jdk17" \
ANDROID_HOME="$TOOLS/android-sdk" \
PATH="$TOOLS/jdk17/bin:$TOOLS/android-sdk/platform-tools:$PATH" \
"$TOOLS/airsdk/bin/adt" -package \
  -target apk-captive-runtime \
  -arch armv8 \
  -storetype pkcs12 -keystore "$BUILD/debug_cert.p12" -storepass pocketfleet \
  "$OUT_APK" \
  "$BUILD/app/application.xml" \
  -platformsdk "$TOOLS/android-sdk" \
  -C "$BUILD/app" pocketfleet.swf icons \
  -extdir "$BUILD/anes"

echo "=== Done! ==="
ls -lh "$OUT_APK"
