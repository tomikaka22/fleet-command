import os, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build64")
STUBS = os.path.join(BUILD, "ane_stubs")
APP = os.path.join(BUILD, "app")
DECOMP = os.path.join(ROOT, "decompiled_anes")

os.makedirs(STUBS, exist_ok=True)
os.makedirs(APP, exist_ok=True)

# 1. Copy game SWF and static assets (icons, splash screens)
shutil.copy2(os.path.join(ROOT, "extracted/assets/pocketfleet.swf"), os.path.join(APP, "pocketfleet.swf"))
icons_dst = os.path.join(APP, "icons")
if os.path.exists(icons_dst):
    shutil.rmtree(icons_dst)
shutil.copytree(os.path.join(ROOT, "extracted/assets/icons"), icons_dst)

# 2. Create clean pure-AS3 stub sources for all 7 ANEs
# Copy non-controller Event/Data classes from decompiled_anes so every type/field matches 100%
EXTS = [
    "com.adobe.Vibration",
    "com.milkmangames.extensions.AndroidIAB",
    "com.milkmangames.extensions.GoogleGames",
    "com.milkmangames.extensions.GoogleServices",
    "com.tapfortap.ane",
    "com.vungle.extensions.Vungle",
    "com.vungle.extensions.android.AndroidSupportLib",
]

for ext in EXTS:
    src_dir = os.path.join(STUBS, ext, "src")
    if os.path.exists(src_dir):
        shutil.rmtree(src_dir)
    os.makedirs(src_dir, exist_ok=True)
    # Copy all decompiled .as files except the generated Sprite wrapper
    dec_scripts = os.path.join(DECOMP, ext, "scripts")
    for r, ds, fs in os.walk(dec_scripts):
        for f in fs:
            if not f.endswith(".as") or "_flash_display_Sprite.as" in f:
                continue
            rel = os.path.relpath(os.path.join(r, f), dec_scripts)
            dst = os.path.join(src_dir, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(r, f), dst)

    # Write default-only extension.xml
    ext_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<extension xmlns="http://ns.adobe.com/air/extension/51.0">
  <id>{ext}</id>
  <versionNumber>1.0.0</versionNumber>
  <platforms>
    <platform name="default">
      <applicationDeployment/>
    </platform>
  </platforms>
</extension>
'''
    with open(os.path.join(STUBS, ext, "extension.xml"), "w") as f:
        f.write(ext_xml)

# 3. Replace the 7 main ANE classes with crash-proof no-op pure-AS3 implementations
OVERRIDES = {
    "com.adobe.Vibration/src/com/adobe/nativeExtensions/Vibration.as": '''package com.adobe.nativeExtensions {
    public class Vibration {
        public function Vibration() { super(); }
        public static function get isSupported() : Boolean { return false; }
        public function vibrate(duration:Number) : void {}
    }
}
''',
    "com.milkmangames.extensions.AndroidIAB/src/com/milkmangames/nativeextensions/android/AndroidIAB.as": '''package com.milkmangames.nativeextensions.android {
    import flash.events.EventDispatcher;
    import com.milkmangames.nativeextensions.android.events.AndroidBillingEvent;
    import com.milkmangames.nativeextensions.android.events.AndroidBillingErrorEvent;
    public class AndroidIAB extends EventDispatcher {
        private static var _instance:AndroidIAB;
        public static const VERSION:String = "2.0.3";
        public static const TEST_ITEM_ID_PURCHASED:String = "android.test.purchased";
        public static const TEST_ITEM_ID_CANCELLED:String = "android.test.canceled";
        public static const TEST_ITEM_ID_REFUNDED:String = "android.test.refunded";
        public static const TEST_ITEM_ID_UNAVAILABLE:String = "android.test.item_unavailable";
        public function AndroidIAB() { super(); }
        public static function isSupported() : Boolean { return false; }
        public static function create() : AndroidIAB {
            if (_instance == null) { _instance = new AndroidIAB(); }
            return _instance;
        }
        public static function get androidIAB() : AndroidIAB {
            if (_instance == null) { _instance = new AndroidIAB(); }
            return _instance;
        }
        public function startBillingService(publicKey:String) : void {}
        public function stopBillingService() : void {}
        public function loadPlayerInventory(includeItemDetails:Boolean = false, extraItemIds:Array = null) : void {}
        public function loadItemDetails(itemIds:Array, subscriptionIds:Array = null) : void {}
        public function purchaseItem(itemId:String, developerPayload:String = "", itemType:String = "inapp") : void {}
        public function consumeItem(itemId:String) : void {}
        public function areSubscriptionsSupported() : Boolean { return false; }
        public function isBillingServiceRunning() : Boolean { return false; }
        public function dispose() : void {}
    }
}
''',
    "com.milkmangames.extensions.GoogleGames/src/com/milkmangames/nativeextensions/GoogleGames.as": '''package com.milkmangames.nativeextensions {
    import flash.events.EventDispatcher;
    import com.milkmangames.nativeextensions.events.GoogleGamesEvent;
    public class GoogleGames extends EventDispatcher {
        private static var _instance:GoogleGames;
        public static const VERSION:String = "2.9.0";
        public function GoogleGames(autoSignIn:Boolean = false, hideSignInPopup:Boolean = false, logCallback:Function = null) { super(); }
        public static function isSupported() : Boolean { return false; }
        public static function create(autoSignIn:Boolean = false, hideSignInPopup:Boolean = false, logCallback:Function = null) : GoogleGames {
            if (_instance == null) { _instance = new GoogleGames(autoSignIn, hideSignInPopup, logCallback); }
            return _instance;
        }
        public static function get games() : GoogleGames {
            if (_instance == null) { _instance = new GoogleGames(); }
            return _instance;
        }
        public function isSignedIn() : Boolean { return false; }
        public function signIn() : void {}
        public function signOut() : void {}
        public function unlockAchievement(achievementId:String) : void {}
        public function incrementAchievement(achievementId:String, numSteps:int) : void {}
        public function setAchievementSteps(achievementId:String, numSteps:int) : void {}
        public function revealAchievement(achievementId:String) : void {}
        public function showAchievements() : void {}
        public function showLeaderboard(leaderboardId:String) : void {}
        public function showAllLeaderboards() : void {}
        public function submitScore(leaderboardId:String, score:Number) : void {}
        public function loadAchievements() : void {}
        public function loadTopScores(leaderboardId:String, timeSpan:int = 2, collection:int = 0, maxResults:int = 25, forceReload:Boolean = false) : void {}
        public function loadPlayerCenteredScores(leaderboardId:String, timeSpan:int = 2, collection:int = 0, maxResults:int = 25, forceReload:Boolean = false) : void {}
        public function loadAuthToken(scopes:String = null) : void {}
        public function getCurrentPlayerId() : String { return ""; }
        public function getCurrentPlayerDisplayName() : String { return ""; }
        public function dispose() : void {}
    }
}
''',
    "com.milkmangames.extensions.GoogleServices/src/com/milkmangames/nativeextensions/GoogleServices.as": '''package com.milkmangames.nativeextensions {
    import flash.events.EventDispatcher;
    public class GoogleServices extends EventDispatcher {
        public static function isSupported() : Boolean { return false; }
        public static function isGooglePlayServicesAvailable() : Boolean { return false; }
        public function GoogleServices() { super(); }
    }
}
''',
    "com.tapfortap.ane/src/com/tapfortap/ane/TapForTap.as": '''package com.tapfortap.ane {
    import flash.events.EventDispatcher;
    public class TapForTap extends EventDispatcher {
        private static var _instance:TapForTap;
        public static var GENDER_NONE:int = -1;
        public static var GENDER_MALE:int = 0;
        public static var GENDER_FEMALE:int = 1;
        public static var TOP:int = 1;
        public static var CENTER:int = 2;
        public static var BOTTOM:int = 3;
        public static var LEFT:int = 1;
        public static var RIGHT:int = 3;
        public function TapForTap(enforcer:Object = null) { super(); }
        public static function get instance() : TapForTap {
            if (!_instance) { _instance = new TapForTap(); }
            return _instance;
        }
        public function initializeWithApiKey(apiKey:String) : void {}
        public function setYearOfBirth(age:int) : void {}
        public function setGender(gender:int) : void {}
        public function setLocation(latitude:Number, longitide:Number) : void {}
        public function setUserAccountId(userAccountId:String) : void {}
        public function getVersion() : String { return "0.0.0"; }
        public function createAdView(... args) : void {}
        public function removeAdView() : void {}
        public function prepareInterstitial() : void {}
        public function interstitialIsReady() : Boolean { return false; }
        public function showInterstitial() : void {}
        public function prepareAppWall() : void {}
        public function showAppWall() : void {}
    }
}
''',
    "com.vungle.extensions.Vungle/src/com/vungle/extensions/Vungle.as": '''package com.vungle.extensions {
    import flash.events.EventDispatcher;
    import com.vungle.extensions.events.VungleEvent;
    import com.vungle.extensions.gen.Version;
    public class Vungle extends EventDispatcher {
        private static var _instance:Vungle;
        public static const VERSION:String = "1.0.0";
        private var _demographic:VungleDemographic;
        public function Vungle(appIds:Array = null, logCallback:Function = null, endpoint:String = null) {
            super();
            _demographic = new VungleDemographic(null);
        }
        public static function isSupported() : Boolean { return false; }
        public static function create(appIds:Array = null, logCallback:Function = null, endpoint:String = null) : Vungle {
            if (_instance == null) { _instance = new Vungle(appIds, logCallback, endpoint); }
            return _instance;
        }
        public static function get vungle() : Vungle {
            if (_instance == null) { _instance = new Vungle(); }
            return _instance;
        }
        public function get demographic() : VungleDemographic { return _demographic; }
        public function isAdAvailable() : Boolean { return false; }
        public function playAd(config:VungleAdConfig = null) : void {}
        public function setSoundEnabled(enabled:Boolean) : void {}
        public function isSoundEnabled() : Boolean { return true; }
        public function dispose() : void {}
    }
}
''',
    "com.vungle.extensions.Vungle/src/com/vungle/extensions/VungleDemographic.as": '''package com.vungle.extensions {
    public class VungleDemographic {
        public var age:int = 0;
        public var gender:String = "";
        public function VungleDemographic(ctx:Object = null) { super(); }
    }
}
''',
    "com.vungle.extensions.android.AndroidSupportLib/src/AndroidSupportLib.as": '''package {
    public class AndroidSupportLib {
        public function AndroidSupportLib() { super(); }
    }
}
''',
}

for rel, content in OVERRIDES.items():
    p = os.path.join(STUBS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(content)

# 4. Write modernized application.xml (AIR 51.x, arm64-v8a friendly, cleartext HTTP allowed for local server)
app_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="no" ?>
<application xmlns="http://ns.adobe.com/air/application/51.5">
  <id>com.odcaf.pocketfleet64</id>
  <versionNumber>1.5.7</versionNumber>
  <versionLabel>1.5.7-arm64</versionLabel>
  <filename>Pocket Fleet</filename>
  <name>Pocket Fleet</name>
  <copyright>Overdose Caffeine</copyright>
  <initialWindow>
    <content>pocketfleet.swf</content>
    <systemChrome>standard</systemChrome>
    <transparent>false</transparent>
    <visible>true</visible>
    <fullScreen>true</fullScreen>
    <aspectRatio>landscape</aspectRatio>
    <renderMode>gpu</renderMode>
    <autoOrients>false</autoOrients>
    <maximizable>true</maximizable>
    <minimizable>true</minimizable>
    <resizable>true</resizable>
  </initialWindow>
  <icon>
    <image36x36>icons/icon36.png</image36x36>
    <image48x48>icons/icon48.png</image48x48>
    <image72x72>icons/icon72.png</image72x72>
  </icon>
  <android>
    <manifestAdditions><![CDATA[
      <manifest android:installLocation="auto">
        <uses-sdk android:minSdkVersion="21" android:targetSdkVersion="35"/>
        <uses-permission android:name="android.permission.INTERNET"/>
        <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
        <uses-permission android:name="android.permission.VIBRATE"/>
        <application android:usesCleartextTraffic="true" android:hardwareAccelerated="true"/>
      </manifest>
    ]]></manifestAdditions>
  </android>
  <supportedLanguages>en fr de tr</supportedLanguages>
  <extensions>
    <extensionID>com.adobe.Vibration</extensionID>
    <extensionID>com.milkmangames.extensions.AndroidIAB</extensionID>
    <extensionID>com.tapfortap.ane</extensionID>
    <extensionID>com.milkmangames.extensions.GoogleGames</extensionID>
    <extensionID>com.vungle.extensions.Vungle</extensionID>
    <extensionID>com.vungle.extensions.android.AndroidSupportLib</extensionID>
    <extensionID>com.milkmangames.extensions.GoogleServices</extensionID>
  </extensions>
</application>
'''
with open(os.path.join(APP, "application.xml"), "w") as f:
    f.write(app_xml)

# 5. Generate self-signed keystore (.p12) if not already created
cert_path = os.path.join(BUILD, "debug_cert.p12")
if not os.path.exists(cert_path):
    keytool = os.path.join(ROOT, "tools/jdk17/bin/keytool")
    subprocess.run([
        keytool, "-genkeypair", "-v",
        "-keystore", cert_path,
        "-storetype", "PKCS12",
        "-storepass", "pocketfleet",
        "-keypass", "pocketfleet",
        "-alias", "pf64",
        "-keyalg", "RSA",
        "-keysize", "2048",
        "-validity", "10000",
        "-dname", "CN=PocketFleet64, OU=Dev, O=Local, C=US"
    ], check=True)

print("Prepared build64/ successfully!")
