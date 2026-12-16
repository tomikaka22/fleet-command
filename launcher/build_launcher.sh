#!/usr/bin/env bash
# Build the clean-room 64-bit Material You Fleet Command Launcher APK (arm64-v8a).
# Contains ZERO copyrighted game assets — users select their own APK on-device.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOOLS="$ROOT/tools"
LAUNCHER="$ROOT/launcher"
WORK="$LAUNCHER/build"
OUT_APK="${1:-$ROOT/FleetCommand-arm64.apk}"
RAW_VER="${LAUNCHER_VERSION:-1.0.1}"
LAUNCHER_VER="${RAW_VER#v}"
# AIR <versionNumber> requires numeric dot-separated components (e.g. 1.0.1)
AIR_VERSION_NUM=$(python3 -c "import re,sys; m=re.match(r'^(\d+(?:\.\d+){0,2})', sys.argv[1]); print(m.group(1) if m else '1.0.1')" "$LAUNCHER_VER")

export JAVA_HOME="${JAVA_HOME:-$TOOLS/jdk17}"
export ANDROID_HOME="${ANDROID_HOME:-$TOOLS/android-sdk}"
AIR_SDK="${AIR_SDK:-$TOOLS/airsdk}"
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$PATH"

if [ ! -x "$AIR_SDK/bin/adt" ]; then
  echo "ERROR: HARMAN AIR SDK not found at $AIR_SDK."
  echo "Download HARMAN AIR SDK for Linux into $AIR_SDK or set AIR_SDK=/path/to/airsdk."
  exit 1
fi

AIR_VER=$(python3 -c "
import xml.etree.ElementTree as ET
tree = ET.parse('$AIR_SDK/air-sdk-description.xml')
ver = next(el.text.strip() for el in tree.getroot().iter() if el.tag.endswith('version'))
parts = ver.split('.')
print(parts[0] + '.' + parts[1])
")
echo "=== AIR SDK namespace: $AIR_VER ==="

mkdir -p "$WORK/stubs" "$WORK/anes" "$WORK/ane_tmp" "$WORK/app"

echo "=== 1. Generating clean-room pure-AS3 ANE stubs ==="
python3 "$ROOT/build64/prepare_stubs.py" --stubs-only --stubs-dir "$WORK/stubs" --air-ns "$AIR_VER"

COMPC="$AIR_SDK/bin/acompc"
[ -x "$COMPC" ] || COMPC="$AIR_SDK/bin/compc"
MXMLC="$AIR_SDK/bin/amxmlc"
[ -x "$MXMLC" ] || MXMLC="$AIR_SDK/bin/mxmlc"
AIRGLOBAL="$AIR_SDK/frameworks/libs/air/airglobal.swc"

echo "=== 2. Compiling 7 clean-room stub ANEs ==="
for ext_dir in "$WORK/stubs"/*; do
  ext_id=$(basename "$ext_dir")
  tmp="$WORK/ane_tmp/$ext_id"
  rm -rf "$tmp"
  mkdir -p "$tmp/stage"
  "$COMPC" \
    -source-path "$ext_dir/src" \
    -include-sources "$ext_dir/src" \
    -external-library-path "$AIRGLOBAL" \
    -swf-version 27 \
    -output "$tmp/$ext_id.swc" >/dev/null
  unzip -q -o "$tmp/$ext_id.swc" library.swf -d "$tmp/stage"
  "$AIR_SDK/bin/adt" -package -target ane "$WORK/anes/$ext_id.ane" \
    "$ext_dir/extension.xml" \
    -swc "$tmp/$ext_id.swc" \
    -platform default -C "$tmp/stage" library.swf
done

echo "=== 2b. Building native Android 15 SAF FilePicker ANE ==="
FP_SRC="$LAUNCHER/filepicker_ane"
FP_TMP="$WORK/ane_tmp/org.fleetcommand.filepicker"
rm -rf "$FP_TMP"
mkdir -p "$FP_TMP/classes" "$FP_TMP/android" "$FP_TMP/default"

ANDROID_JAR=$(ls "$ANDROID_HOME"/platforms/android-*/android.jar | sort -V | tail -n 1)
FRE_JAR="$AIR_SDK/lib/android/FlashRuntimeExtensions.jar"
"$JAVA_HOME/bin/javac" --release 8 -cp "$ANDROID_JAR:$FRE_JAR" -d "$FP_TMP/classes" \
  "$FP_SRC/java/org/fleetcommand/filepicker/"*.java
"$JAVA_HOME/bin/jar" cf "$FP_TMP/android/libfilepicker.jar" -C "$FP_TMP/classes" .

"$COMPC" \
  -source-path "$FP_SRC/as3" \
  -include-sources "$FP_SRC/as3" \
  -external-library-path "$AIRGLOBAL" \
  -swf-version 27 \
  -output "$FP_TMP/filepicker.swc" >/dev/null
unzip -q -o "$FP_TMP/filepicker.swc" library.swf -d "$FP_TMP/android"
unzip -q -o "$FP_TMP/filepicker.swc" library.swf -d "$FP_TMP/default"

python3 -c "
p = '$FP_SRC/extension.xml'
txt = open(p).read()
import re
txt = re.sub(r'http://ns\.adobe\.com/air/extension/[0-9.]+', 'http://ns.adobe.com/air/extension/$AIR_VER', txt)
open('$FP_TMP/extension.xml', 'w').write(txt)
"
"$AIR_SDK/bin/adt" -package -target ane "$WORK/anes/org.fleetcommand.filepicker.ane" \
  "$FP_TMP/extension.xml" \
  -swc "$FP_TMP/filepicker.swc" \
  -platform Android-ARM64 -C "$FP_TMP/android" library.swf libfilepicker.jar \
  -platform default -C "$FP_TMP/default" library.swf

echo "=== 3. Generating original Fleet Command M3 icons (+ Android Adaptive Icon) ==="
rm -rf "$WORK/app/android_res"
python3 "$LAUNCHER/generate_icons.py" "$WORK/app/icons" "$WORK/app/android_res"

echo "=== 4. Compiling FleetCommandLauncher.swf ==="
"$MXMLC" \
  -source-path "$LAUNCHER/src" \
  -external-library-path+="$FP_TMP/filepicker.swc" \
  -swf-version 27 \
  -output "$WORK/app/FleetCommandLauncher.swf" \
  "$LAUNCHER/src/FleetCommandLauncher.as"

echo "=== 5. Writing application.xml ==="
cat > "$WORK/app/application.xml" <<EOF
<?xml version="1.0" encoding="UTF-8" standalone="no" ?>
<application xmlns="http://ns.adobe.com/air/application/${AIR_VER}">
  <id>org.fleetcommand.launcher</id>
  <versionNumber>${AIR_VERSION_NUM}</versionNumber>
  <versionLabel>${LAUNCHER_VER}-arm64</versionLabel>
  <filename>Fleet Command</filename>
  <name>Fleet Command</name>
  <initialWindow>
    <content>FleetCommandLauncher.swf</content>
    <systemChrome>standard</systemChrome>
    <transparent>false</transparent>
    <visible>true</visible>
    <fullScreen>true</fullScreen>
    <renderMode>gpu</renderMode>
    <autoOrients>true</autoOrients>
    <maximizable>true</maximizable>
    <minimizable>true</minimizable>
    <resizable>true</resizable>
  </initialWindow>
  <icon>
    <image36x36>icons/icon36.png</image36x36>
    <image48x48>icons/icon48.png</image48x48>
    <image72x72>icons/icon72.png</image72x72>
    <image96x96>icons/icon96.png</image96x96>
    <image144x144>icons/icon144.png</image144x144>
    <image192x192>icons/icon192.png</image192x192>
  </icon>
  <android>
    <manifestAdditions><![CDATA[
      <manifest android:installLocation="auto">
        <uses-sdk android:minSdkVersion="21" android:targetSdkVersion="35"/>
        <uses-permission android:name="android.permission.INTERNET"/>
        <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
        <uses-permission android:name="android.permission.VIBRATE"/>
        <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"/>
        <application android:usesCleartextTraffic="true" android:hardwareAccelerated="true" android:roundIcon="@mipmap/icon">
          <activity android:name="org.fleetcommand.filepicker.PickerActivity" android:theme="@android:style/Theme.Translucent.NoTitleBar" android:exported="false"/>
        </application>
      </manifest>
    ]]></manifestAdditions>
  </android>
  <extensions>
    <extensionID>org.fleetcommand.filepicker</extensionID>
    <extensionID>com.adobe.Vibration</extensionID>
    <extensionID>com.milkmangames.extensions.AndroidIAB</extensionID>
    <extensionID>com.tapfortap.ane</extensionID>
    <extensionID>com.milkmangames.extensions.GoogleGames</extensionID>
    <extensionID>com.vungle.extensions.Vungle</extensionID>
    <extensionID>com.vungle.extensions.android.AndroidSupportLib</extensionID>
    <extensionID>com.milkmangames.extensions.GoogleServices</extensionID>
  </extensions>
</application>
EOF

CERT="${KEYSTORE_PATH:-$WORK/launcher_cert.p12}"
CERT_PASS="${KEYSTORE_PASS:-pocketfleet}"
if [ ! -f "$CERT" ]; then
  python3 -c "import sys; sys.path.insert(0, '$ROOT/build64'); from prepare_stubs import ensure_keystore; ensure_keystore('$CERT')"
fi

echo "=== 6. Packaging 64-bit arm64-v8a Launcher APK (v${LAUNCHER_VER}) -> $OUT_APK ==="
rm -f "$OUT_APK"
mkdir -p "$TOOLS/android-home" "$TOOLS/gradle-home"
ANDROID_USER_HOME="$TOOLS/android-home" \
GRADLE_USER_HOME="$TOOLS/gradle-home" \
"$AIR_SDK/bin/adt" -package \
  -target apk-captive-runtime \
  -arch armv8 \
  -storetype pkcs12 -keystore "$CERT" -storepass "$CERT_PASS" \
  "$OUT_APK" \
  "$WORK/app/application.xml" \
  -platformsdk "$ANDROID_HOME" \
  -resdir "$WORK/app/android_res" \
  -C "$WORK/app" FleetCommandLauncher.swf icons \
  -extdir "$WORK/anes"

echo "=== Built clean-room 64-bit Fleet Command APK ==="
ls -lh "$OUT_APK"
