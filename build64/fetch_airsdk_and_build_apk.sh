#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOOLS="$ROOT/tools"
BUILD="$ROOT/build64"
mkdir -p "$TOOLS/downloads"
export JAVA_HOME="$TOOLS/jdk17"
export ANDROID_HOME="$TOOLS/android-sdk"
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$PATH"

AIR_SDK="$TOOLS/airsdk"

echo "=== Step 1: Download & Extract Adobe AIR SDK (Linux) ==="
if [ ! -f "$AIR_SDK/bin/adt" ]; then
  AIRSDK_ZIP="$TOOLS/downloads/AIRSDK_Linux.zip" python3 - <<'PY'
import json, urllib.request, os

out = os.environ["AIRSDK_ZIP"]
if not (os.path.exists(out) and open(out, "rb").read(2) == b"PK"):
    def get_json(url):
        req = urllib.request.Request(url, headers={"User-Agent": "AIRSDKManager/1.5.1", "Accept": "application/json"})
        return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())

    latest = get_json("https://api.airsdk.dev/releases/latest?types=production")
    print("Latest release JSON:", json.dumps(latest)[:400])
    ver = latest.get("version") or latest.get("name") or latest.get("versionName")
    if isinstance(ver, dict):
        ver = ver.get("name") or ver.get("version")
    print("Resolved version:", ver)

    urls = get_json(f"https://api.airsdk.dev/releases/{ver}/urls")
    print("URLs JSON:", json.dumps(urls)[:600])

    # Find Linux non-Flex SDK path
    sdk_path = None
    candidates = urls.get("urls", urls) if isinstance(urls, dict) else {}
    if isinstance(candidates, dict):
        for k, v in candidates.items():
            kl = k.lower()
            if "linux" in kl and "flex" not in kl and isinstance(v, str):
                sdk_path = v
                print(f"Selected {k}: {v}")
                break
        if not sdk_path:
            for k, v in candidates.items():
                if "linux" in k.lower() and isinstance(v, str):
                    sdk_path = v
                    print(f"Selected fallback {k}: {v}")
                    break
    if not sdk_path:
        raise RuntimeError(f"Could not find Linux SDK URL in: {urls}")

    dl_url = sdk_path if sdk_path.startswith("http") else f"https://assets.airsdk.dev{sdk_path}"
    sep = "&" if "?" in dl_url else "?"
    dl_url = f"{dl_url}{sep}license=accepted"
    print("Downloading:", dl_url)

    req = urllib.request.Request(dl_url, headers={"User-Agent": "AIRSDKManager/1.5.1"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        first = resp.read(4)
        if first[:2] != b"PK":
            rest = resp.read(500)
            raise RuntimeError(f"Downloaded content is not a ZIP: {first + rest!r}")
        with open(out, "wb") as f:
            f.write(first)
            total = 4
            while True:
                chunk = resp.read(2 * 1024 * 1024)
                if not chunk:
                    break
                f.write(chunk)
                total += len(chunk)
        print(f"Downloaded AIR SDK: {total / (1024*1024):.1f} MB")
PY
  mkdir -p "$AIR_SDK"
  unzip -q -o "$TOOLS/downloads/AIRSDK_Linux.zip" -d "$AIR_SDK"
  chmod +x "$AIR_SDK/bin/"* 2>/dev/null || true
fi

# Detect exact AIR SDK version (e.g., 51.5) and update XML namespaces
AIR_VER=$(python3 -c "
import xml.etree.ElementTree as ET
tree = ET.parse('$AIR_SDK/air-sdk-description.xml')
root = tree.getroot()
ver = ''
for el in root.iter():
    if el.tag.endswith('version'):
        ver = el.text.strip()
        break
parts = ver.split('.')
print(parts[0] + '.' + parts[1])
")
echo "AIR SDK version namespace: $AIR_VER"

python3 -c "
import glob, re
ver = '$AIR_VER'
for p in ['$BUILD/app/application.xml'] + glob.glob('$BUILD/ane_stubs/*/extension.xml'):
    txt = open(p).read()
    txt = re.sub(r'http://ns\.adobe\.com/air/(application|extension)/[0-9.]+', r'http://ns.adobe.com/air/\1/' + ver, txt)
    open(p, 'w').write(txt)
"

# Configure adt.cfg
cat > "$AIR_SDK/lib/adt.cfg" <<EOF
AndroidPlatformSDK=$ANDROID_HOME
JAVA_HOME=$JAVA_HOME
CreateAndroidAppBundle=false
EOF

echo "=== Step 2: Compile 7 pure-AS3 default-platform stub ANEs ==="
mkdir -p "$BUILD/anes" "$BUILD/ane_tmp"
COMPC="$AIR_SDK/bin/acompc"
if [ ! -x "$COMPC" ]; then
  COMPC="$AIR_SDK/bin/compc"
fi
AIRGLOBAL="$AIR_SDK/frameworks/libs/air/airglobal.swc"

for ext_dir in "$BUILD/ane_stubs"/*; do
  ext_id=$(basename "$ext_dir")
  echo "  Building stub ANE: $ext_id"
  tmp="$BUILD/ane_tmp/$ext_id"
  rm -rf "$tmp"
  mkdir -p "$tmp/stage"
  "$COMPC" \
    -source-path "$ext_dir/src" \
    -include-sources "$ext_dir/src" \
    -external-library-path "$AIRGLOBAL" \
    -swf-version 27 \
    -output "$tmp/$ext_id.swc"
  unzip -q -o "$tmp/$ext_id.swc" library.swf -d "$tmp/stage"
  "$AIR_SDK/bin/adt" -package -target ane "$BUILD/anes/$ext_id.ane" \
    "$ext_dir/extension.xml" \
    -swc "$tmp/$ext_id.swc" \
    -platform default -C "$tmp/stage" library.swf
done
ls -lh "$BUILD/anes"

echo "=== Step 3: Package native 64-bit arm64-v8a APK ==="
rm -f "$ROOT/pocket-fleet-arm64.apk"
"$AIR_SDK/bin/adt" -package -target apk-captive-runtime \
  -arch armv8 \
  -storetype pkcs12 -keystore "$BUILD/debug_cert.p12" -storepass pocketfleet \
  -platformsdk "$ANDROID_HOME" \
  "$ROOT/pocket-fleet-arm64.apk" \
  "$BUILD/app/application.xml" \
  -C "$BUILD/app" pocketfleet.swf icons \
  -extdir "$BUILD/anes"

echo "=== Step 4: Verify resulting APK architectures ==="
ls -lh "$ROOT/pocket-fleet-arm64.apk"
python3 -c "
import zipfile
with zipfile.ZipFile('$ROOT/pocket-fleet-arm64.apk') as z:
    libs = [n for n in z.namelist() if n.startswith('lib/')]
    print('Native libs in APK:')
    for l in libs:
        print(' ', l, z.getinfo(l).file_size, 'bytes')
"
