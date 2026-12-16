#!/usr/bin/env python3
"""Generate 100% clean-room pure-AS3 stub ANE sources and Android AIR build files.

Contains zero copyrighted or decompiled assets; only minimal no-op ActionScript 3
interfaces required so the 2012 SWF links cleanly on modern 64-bit arm64-v8a AIR runtimes.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXT_IDS = [
    "com.adobe.Vibration",
    "com.milkmangames.extensions.AndroidIAB",
    "com.milkmangames.extensions.GoogleGames",
    "com.milkmangames.extensions.GoogleServices",
    "com.tapfortap.ane",
    "com.vungle.extensions.Vungle",
    "com.vungle.extensions.android.AndroidSupportLib",
]

CLEANROOM_STUBS: dict[str, str] = {
    "com.adobe.Vibration/src/com/adobe/nativeExtensions/Vibration.as": """package com.adobe.nativeExtensions {
    public class Vibration {
        public function Vibration() { super(); }
        public static function get isSupported() : Boolean { return false; }
        public function vibrate(duration:Number) : void {}
    }
}
""",
    "com.milkmangames.extensions.AndroidIAB/src/com/milkmangames/nativeextensions/android/AndroidPurchase.as": """package com.milkmangames.nativeextensions.android {
    public class AndroidPurchase {
        public var itemId:String = "";
        public var orderId:String = "";
        public var packageName:String = "";
        public var purchaseTime:Number = 0;
        public var purchaseState:int = 0;
        public var developerPayload:String = "";
        public var token:String = "";
        public var signature:String = "";
        public var json:String = "";
        public function AndroidPurchase() { super(); }
    }
}
""",
    "com.milkmangames.extensions.AndroidIAB/src/com/milkmangames/nativeextensions/android/AndroidItemType.as": """package com.milkmangames.nativeextensions.android {
    public class AndroidItemType {
        public static const INAPP:String = "inapp";
        public static const SUBSCRIPTION:String = "subs";
    }
}
""",
    "com.milkmangames.extensions.AndroidIAB/src/com/milkmangames/nativeextensions/android/AndroidItemDetails.as": """package com.milkmangames.nativeextensions.android {
    public class AndroidItemDetails {
        public var itemId:String = "";
        public var type:String = "inapp";
        public var price:String = "FREE";
        public var title:String = "";
        public var description:String = "";
        public function AndroidItemDetails() { super(); }
    }
}
""",
    "com.milkmangames.extensions.AndroidIAB/src/com/milkmangames/nativeextensions/android/events/AndroidBillingEvent.as": """package com.milkmangames.nativeextensions.android.events {
    import flash.events.Event;
    public class AndroidBillingEvent extends Event {
        public static const SERVICE_READY:String = "SERVICE_READY";
        public static const SERVICE_NOT_SUPPORTED:String = "SERVICE_NOT_SUPPORTED";
        public static const PURCHASE_SUCCEEDED:String = "PURCHASE_SUCCEEDED";
        public static const CONSUME_SUCCEEDED:String = "CONSUME_SUCCEEDED";
        public static const INVENTORY_LOADED:String = "INVENTORY_LOADED";
        public static const ITEM_DETAILS_LOADED:String = "ITEM_DETAILS_LOADED";
        public var itemId:String = "";
        public var jsonData:String = "";
        public var signature:String = "";
        public var purchases:Array = [];
        public var details:Array = [];
        public function AndroidBillingEvent(type:String, bubbles:Boolean = false, cancelable:Boolean = false) {
            super(type, bubbles, cancelable);
        }
    }
}
""",
    "com.milkmangames.extensions.AndroidIAB/src/com/milkmangames/nativeextensions/android/events/AndroidBillingErrorEvent.as": """package com.milkmangames.nativeextensions.android.events {
    import flash.events.ErrorEvent;
    public class AndroidBillingErrorEvent extends ErrorEvent {
        public static const PURCHASE_FAILED:String = "PURCHASE_FAILED";
        public static const CONSUME_FAILED:String = "CONSUME_FAILED";
        public static const LOAD_INVENTORY_FAILED:String = "LOAD_INVENTORY_FAILED";
        public static const LOAD_ITEM_DETAILS_FAILED:String = "LOAD_ITEM_DETAILS_FAILED";
        public var itemId:String = "";
        public function AndroidBillingErrorEvent(type:String, bubbles:Boolean = false, cancelable:Boolean = false, text:String = "", id:int = 0) {
            super(type, bubbles, cancelable, text, id);
        }
    }
}
""",
    "com.milkmangames.extensions.AndroidIAB/src/com/milkmangames/nativeextensions/android/AndroidIAB.as": """package com.milkmangames.nativeextensions.android {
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
""",
    "com.milkmangames.extensions.GoogleGames/src/com/milkmangames/nativeextensions/events/GoogleGamesEvent.as": """package com.milkmangames.nativeextensions.events {
    import flash.events.Event;
    public class GoogleGamesEvent extends Event {
        public static const SIGN_IN_SUCCEEDED:String = "SIGN_IN_SUCCEEDED";
        public static const SIGN_IN_FAILED:String = "SIGN_IN_FAILED";
        public static const SIGN_OUT_SUCCEEDED:String = "SIGN_OUT_SUCCEEDED";
        public static const SUBMIT_SCORE_SUCCEEDED:String = "SUBMIT_SCORE_SUCCEEDED";
        public static const SUBMIT_SCORE_FAILED:String = "SUBMIT_SCORE_FAILED";
        public static const UNLOCK_ACHIEVEMENT_SUCCEEDED:String = "UNLOCK_ACHIEVEMENT_SUCCEEDED";
        public static const UNLOCK_ACHIEVEMENT_FAILED:String = "UNLOCK_ACHIEVEMENT_FAILED";
        public var leaderboardId:String = "";
        public var achievementId:String = "";
        public var scores:Array = [];
        public var achievements:Array = [];
        public function GoogleGamesEvent(type:String, bubbles:Boolean = false, cancelable:Boolean = false) {
            super(type, bubbles, cancelable);
        }
    }
}
""",
    "com.milkmangames.extensions.GoogleGames/src/com/milkmangames/nativeextensions/GoogleGames.as": """package com.milkmangames.nativeextensions {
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
""",
    "com.milkmangames.extensions.GoogleServices/src/com/milkmangames/nativeextensions/GoogleServices.as": """package com.milkmangames.nativeextensions {
    import flash.events.EventDispatcher;
    public class GoogleServices extends EventDispatcher {
        public static function isSupported() : Boolean { return false; }
        public static function isGooglePlayServicesAvailable() : Boolean { return false; }
        public function GoogleServices() { super(); }
    }
}
""",
    "com.tapfortap.ane/src/com/tapfortap/ane/TapForTap.as": """package com.tapfortap.ane {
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
        public function setLocation(latitude:Number, longitude:Number) : void {}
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
""",
    "com.vungle.extensions.Vungle/src/com/vungle/extensions/events/VungleEvent.as": """package com.vungle.extensions.events {
    import flash.events.Event;
    public class VungleEvent extends Event {
        public static const AD_VIEWED:String = "adViewed";
        public static const AD_FINISHED:String = "adFinished";
        public static const AD_STARTED:String = "adStarted";
        public var watched:Number = 0;
        public var length:Number = 1;
        public function VungleEvent(type:String, bubbles:Boolean = false, cancelable:Boolean = false) {
            super(type, bubbles, cancelable);
        }
    }
}
""",
    "com.vungle.extensions.Vungle/src/com/vungle/extensions/VungleAdConfig.as": """package com.vungle.extensions {
    public class VungleAdConfig {
        public var incentivized:Boolean = false;
        public var soundEnabled:Boolean = true;
        public var immersive:Boolean = false;
        public var orientation:int = 0;
        public var placement:String = "";
        public var user:String = "";
        public var backButtonImmediatelyEnabled:Boolean = true;
        public var incentivizedCancelDialogTitle:String = "";
        public var incentivizedCancelDialogBodyText:String = "";
        public var incentivizedCancelDialogCloseButtonText:String = "";
        public var incentivizedCancelDialogKeepWatchingButtonText:String = "";
        public function VungleAdConfig() { super(); }
    }
}
""",
    "com.vungle.extensions.Vungle/src/com/vungle/extensions/VungleDemographic.as": """package com.vungle.extensions {
    public class VungleDemographic {
        public var age:int = 0;
        public var gender:String = "";
        public function VungleDemographic(ctx:Object = null) { super(); }
    }
}
""",
    "com.vungle.extensions.Vungle/src/com/vungle/extensions/Vungle.as": """package com.vungle.extensions {
    import flash.events.EventDispatcher;
    import com.vungle.extensions.events.VungleEvent;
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
""",
    "com.vungle.extensions.android.AndroidSupportLib/src/AndroidSupportLib.as": """package {
    public class AndroidSupportLib {
        public function AndroidSupportLib() { super(); }
    }
}
""",
}


def write_cleanroom_stubs(stubs_dir: str, air_ns: str = "51.5") -> None:
    if os.path.exists(stubs_dir):
        shutil.rmtree(stubs_dir)
    os.makedirs(stubs_dir, exist_ok=True)
    for ext in EXT_IDS:
        ext_dir = os.path.join(stubs_dir, ext)
        os.makedirs(os.path.join(ext_dir, "src"), exist_ok=True)
        ext_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<extension xmlns="http://ns.adobe.com/air/extension/{air_ns}">\n'
            f"  <id>{ext}</id>\n"
            "  <versionNumber>1.0.0</versionNumber>\n"
            "  <platforms>\n"
            '    <platform name="default">\n'
            "      <applicationDeployment/>\n"
            "    </platform>\n"
            "  </platforms>\n"
            "</extension>\n"
        )
        with open(os.path.join(ext_dir, "extension.xml"), "w", encoding="utf-8") as f:
            f.write(ext_xml)
    for rel, content in CLEANROOM_STUBS.items():
        dst = os.path.join(stubs_dir, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "w", encoding="utf-8") as f:
            f.write(content)


def ensure_keystore(cert_path: str) -> None:
    if os.path.exists(cert_path):
        return
    keytool = os.path.join(ROOT, "tools/jdk17/bin/keytool")
    if not os.path.exists(keytool):
        keytool = shutil.which("keytool") or "keytool"
    subprocess.run(
        [
            keytool, "-genkeypair", "-v",
            "-keystore", cert_path,
            "-storetype", "PKCS12",
            "-storepass", "pocketfleet",
            "-keypass", "pocketfleet",
            "-alias", "pf64",
            "-keyalg", "RSA",
            "-keysize", "2048",
            "-validity", "10000",
            "-dname", "CN=PocketFleet64, OU=Community, O=OpenSource, C=US",
        ],
        check=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate clean-room pure-AS3 ANE stubs for 64-bit AIR builds.")
    ap.add_argument("--stubs-only", action="store_true", help="Only generate ANE stub sources (for Launcher build)")
    ap.add_argument("--stubs-dir", default=os.path.join(ROOT, "build64", "ane_stubs"))
    ap.add_argument("--air-ns", default="51.5")
    args = ap.parse_args()

    write_cleanroom_stubs(args.stubs_dir, air_ns=args.air_ns)
    if args.stubs_only:
        print(f"Generated clean-room ANE stubs -> {args.stubs_dir}")
        return

    build_dir = os.path.join(ROOT, "build64")
    app_dir = os.path.join(build_dir, "app")
    os.makedirs(app_dir, exist_ok=True)

    src_swf = os.path.join(ROOT, "extracted/assets/pocketfleet.swf")
    src_icons = os.path.join(ROOT, "extracted/assets/icons")
    if os.path.exists(src_swf):
        shutil.copy2(src_swf, os.path.join(app_dir, "pocketfleet.swf"))
    if os.path.exists(src_icons):
        icons_dst = os.path.join(app_dir, "icons")
        if os.path.exists(icons_dst):
            shutil.rmtree(icons_dst)
        shutil.copytree(src_icons, icons_dst)

    app_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="no" ?>
<application xmlns="http://ns.adobe.com/air/application/{args.air_ns}">
  <id>com.odcaf.pocketfleet64</id>
  <versionNumber>1.5.7</versionNumber>
  <versionLabel>1.5.7-arm64</versionLabel>
  <filename>Pocket Fleet</filename>
  <name>Pocket Fleet</name>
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
    with open(os.path.join(app_dir, "application.xml"), "w", encoding="utf-8") as f:
        f.write(app_xml)

    ensure_keystore(os.path.join(build_dir, "debug_cert.p12"))
    print("Prepared clean-room build64/ successfully!")


if __name__ == "__main__":
    main()
