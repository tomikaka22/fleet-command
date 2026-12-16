package {
    import flash.desktop.NativeApplication;
    import flash.desktop.SystemIdleMode;
    import flash.display.Loader;
    import flash.display.MovieClip;
    import flash.display.Shape;
    import flash.display.Sprite;
    import flash.display.StageAlign;
    import flash.display.StageAspectRatio;
    import flash.display.StageScaleMode;
    import flash.events.Event;
    import flash.events.IOErrorEvent;
    import flash.events.MouseEvent;
    import flash.events.SecurityErrorEvent;
    import flash.filesystem.File;
    import flash.filesystem.FileMode;
    import flash.filesystem.FileStream;
    import flash.media.SoundMixer;
    import flash.media.SoundTransform;
    import flash.net.SharedObject;
    import flash.net.URLLoader;
    import flash.net.URLRequest;
    import flash.system.ApplicationDomain;
    import flash.system.LoaderContext;
    import flash.text.TextField;
    import flash.text.TextFieldType;
    import flash.text.TextFormat;
    import flash.text.TextFormatAlign;
    import flash.utils.ByteArray;
    import flash.utils.getTimer;
    import flash.utils.setTimeout;

    [SWF(width="412", height="860", backgroundColor="#13100d", frameRate="60")]
    public class PocketFleetLauncher extends MovieClip {
        private static const CACHE_FILENAME:String = "stock_pocketfleet.swf";
        private static const PREFS_NAME:String = "pf_manager_v1";
        private static const VW:Number = 412;
        private static const VH:Number = 860;

        private var prefs:SharedObject;
        private var activeTab:String = "dashboard"; // dashboard | patcher | servers | info
        private var serverUrl:String = "http://127.0.0.1:8480";
        private var savedServers:Array = ["http://127.0.0.1:8480"];
        private var selectedFps:int = 120;
        private var skipCountdown:Boolean = true;
        private var enableBenchmark:Boolean = true;

        private var pingState:String = "idle"; // idle | checking | ok | err
        private var pingMessage:String = "Tap Ping to check server status";

        private var uiRoot:Sprite;
        private var urlInput:TextField;
        private var toastText:TextField;
        private var patchLogText:TextField;
        private var gameLoader:Loader;
        private var isLaunching:Boolean = false;
        private var browseFile:File;

        public function PocketFleetLauncher() {
            super();
            addEventListener(Event.ADDED_TO_STAGE, onAddedToStage);
        }

        private function onAddedToStage(e:Event):void {
            removeEventListener(Event.ADDED_TO_STAGE, onAddedToStage);
            try {
                stage.setAspectRatio(StageAspectRatio.PORTRAIT);
            } catch (err:Error) {}
            stage.scaleMode = StageScaleMode.NO_SCALE;
            stage.align = StageAlign.TOP_LEFT;
            stage.addEventListener(Event.RESIZE, onStageResize);

            loadPrefs();
            setupBackgroundAudioGuard();
            buildUI();
        }

        private function loadPrefs():void {
            try {
                prefs = SharedObject.getLocal(PREFS_NAME);
                var d:Object = prefs.data;
                if (d.serverUrl) serverUrl = String(d.serverUrl);
                if (d.savedServers is Array && d.savedServers.length > 0) savedServers = d.savedServers;
                if (d.fps) selectedFps = int(d.fps);
                if (d.skipCountdown !== undefined) skipCountdown = Boolean(d.skipCountdown);
                if (d.enableBenchmark !== undefined) enableBenchmark = Boolean(d.enableBenchmark);
            } catch (err:Error) {}
        }

        private function savePrefs():void {
            if (!prefs) return;
            try {
                prefs.data.serverUrl = serverUrl;
                prefs.data.savedServers = savedServers;
                prefs.data.fps = selectedFps;
                prefs.data.skipCountdown = skipCountdown;
                prefs.data.enableBenchmark = enableBenchmark;
                prefs.flush();
            } catch (err:Error) {}
        }

        private function setupBackgroundAudioGuard():void {
            try {
                NativeApplication.nativeApplication.addEventListener(Event.DEACTIVATE, function(ev:Event):void {
                    SoundMixer.soundTransform = new SoundTransform(0);
                });
                NativeApplication.nativeApplication.addEventListener(Event.ACTIVATE, function(ev:Event):void {
                    SoundMixer.soundTransform = new SoundTransform(1);
                    try {
                        NativeApplication.nativeApplication.systemIdleMode = SystemIdleMode.KEEP_AWAKE;
                    } catch (e2:Error) {}
                });
            } catch (err:Error) {}
        }

        private function onStageResize(e:Event):void {
            if (uiRoot != null && !isLaunching) {
                buildUI();
            }
        }

        private function getCacheFile():File {
            return File.applicationStorageDirectory.resolvePath(CACHE_FILENAME);
        }

        private function hasCachedSwf():Boolean {
            var f:File = getCacheFile();
            return f.exists && f.size > 100000;
        }

        private function enabledPatchCount():int {
            var c:int = 4; // URL Redirect, Pickups, Shop+Carousel, Audio Suspend
            if (selectedFps > 23) c++;
            if (skipCountdown) c++;
            if (enableBenchmark) c++;
            return c;
        }

        private function syncUrlInput():void {
            if (urlInput) {
                var u:String = normalizeUrl(urlInput.text);
                if (u != "") serverUrl = u;
            }
        }

        private function normalizeUrl(raw:String):String {
            var u:String = raw.replace(/^\s+|\s+$/g, "");
            while (u.length > 0 && u.charAt(u.length - 1) == "/") {
                u = u.substr(0, u.length - 1);
            }
            if (u != "" && u.indexOf("://") < 0) {
                u = "http://" + u;
            }
            return u;
        }

        private function buildUI(notice:String = ""):void {
            if (uiRoot && contains(uiRoot)) {
                removeChild(uiRoot);
            }
            urlInput = null;
            patchLogText = null;
            uiRoot = new Sprite();
            addChild(uiRoot);

            var sw:Number = Math.max(360, stage.stageWidth);
            var sh:Number = Math.max(560, stage.stageHeight);
            var scale:Number = Math.min(sw / VW, sh / VH);

            // Fullscreen obsidian M3 backdrop
            uiRoot.graphics.beginFill(M3Theme.BG);
            uiRoot.graphics.drawRect(0, 0, sw, sh);
            uiRoot.graphics.endFill();

            // Responsive centered portrait app frame
            var app:Sprite = new Sprite();
            app.scaleX = app.scaleY = scale;
            app.x = Math.round((sw - VW * scale) * 0.5);
            app.y = Math.round((sh - VH * scale) * 0.5);
            uiRoot.addChild(app);

            // ===== TOP APP BAR =====
            var topBar:Sprite = drawRoundRect(VW, 76, 0, M3Theme.SURFACE_LOW);
            app.addChild(topBar);
            var div:Shape = new Shape();
            div.graphics.beginFill(M3Theme.OUTLINE_VARIANT, 0.45);
            div.graphics.drawRect(0, 75, VW, 1);
            div.graphics.endFill();
            app.addChild(div);

            var logo:Sprite = drawRoundRect(42, 42, 13, M3Theme.PRIMARY_CONTAINER);
            logo.x = 18;
            logo.y = 18;
            logo.addChild(makeLabel("PF", 17, M3Theme.ON_PRIMARY_CONTAINER, true, 42, TextFormatAlign.CENTER, 0, 10));
            app.addChild(logo);

            app.addChild(makeLabel("Pocket Fleet Manager", 20, M3Theme.ON_SURFACE, true, 310, TextFormatAlign.LEFT, 72, 16));
            app.addChild(makeLabel("v1.0.0  ·  64-bit arm64-v8a", 12, M3Theme.ON_SURFACE_VARIANT, false, 300, TextFormatAlign.LEFT, 72, 43));

            // ===== ACTIVE TAB BODY (y = 88 .. 776) =====
            var body:Sprite = new Sprite();
            body.y = 88;
            app.addChild(body);

            if (activeTab == "dashboard") {
                renderDashboard(body, notice);
            } else if (activeTab == "patcher") {
                renderPatcher(body);
            } else if (activeTab == "servers") {
                renderServers(body, notice);
            } else {
                renderInfo(body, notice);
            }

            // ===== M3 BOTTOM NAVIGATION BAR (y = 782 .. 860) =====
            var nav:Sprite = drawRoundRect(VW, 78, 0, M3Theme.SURFACE);
            nav.y = VH - 78;
            app.addChild(nav);
            var navLine:Shape = new Shape();
            navLine.graphics.beginFill(M3Theme.OUTLINE_VARIANT, 0.45);
            navLine.graphics.drawRect(0, 0, VW, 1);
            navLine.graphics.endFill();
            nav.addChild(navLine);

            var tabs:Array = [
                { id: "dashboard", label: "Dashboard", glyph: "⌂" },
                { id: "patcher",   label: "Patcher",   glyph: "⚙" },
                { id: "servers",   label: "Servers",   glyph: "◈" },
                { id: "info",      label: "Settings",  glyph: "☰" }
            ];
            var tw:Number = VW / tabs.length;
            for (var ti:int = 0; ti < tabs.length; ti++) {
                var item:Object = tabs[ti];
                var active:Boolean = (activeTab == item.id);
                var btn:Sprite = new Sprite();
                btn.x = ti * tw;
                btn.buttonMode = true;
                btn.graphics.beginFill(0x000000, 0.001);
                btn.graphics.drawRect(0, 0, tw, 78);
                btn.graphics.endFill();

                if (active) {
                    var pill:Sprite = drawRoundRect(64, 32, 16, M3Theme.SECONDARY_CONTAINER);
                    pill.x = Math.round((tw - 64) * 0.5);
                    pill.y = 12;
                    btn.addChild(pill);
                }
                btn.addChild(makeLabel(item.glyph, 18, active ? M3Theme.PRIMARY : M3Theme.ON_SURFACE_VARIANT, true, tw, TextFormatAlign.CENTER, 0, 15));
                btn.addChild(makeLabel(item.label, 11, active ? M3Theme.ON_SURFACE : M3Theme.ON_SURFACE_VARIANT, active, tw, TextFormatAlign.CENTER, 0, 48));

                (function(tid:String):void {
                    btn.addEventListener(MouseEvent.CLICK, function(ev:MouseEvent):void {
                        syncUrlInput();
                        activeTab = tid;
                        buildUI();
                    });
                })(item.id);
                nav.addChild(btn);
            }
        }

        // ============================================================
        // TAB 1: DASHBOARD (ReVanced / Morphe Home Screen)
        // ============================================================
        private function renderDashboard(parent:Sprite, notice:String):void {
            var cached:Boolean = hasCachedSwf();
            var cacheFile:File = getCacheFile();

            // Hero Game Card
            var hero:Sprite = drawRoundRect(376, 252, 24, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.65);
            hero.x = 18;
            hero.y = 4;
            parent.addChild(hero);

            // Top row: Title + Status Pill
            hero.addChild(makeLabel("Pocket Fleet 1.5.7", 19, M3Theme.ON_SURFACE, true, 220, TextFormatAlign.LEFT, 20, 20));
            var stBg:uint = cached ? M3Theme.SUCCESS_CONTAINER : M3Theme.PRIMARY_CONTAINER;
            var stFg:uint = cached ? M3Theme.SUCCESS : M3Theme.ON_PRIMARY_CONTAINER;
            var stPill:Sprite = drawRoundRect(118, 28, 14, stBg);
            stPill.x = 238;
            stPill.y = 18;
            stPill.addChild(makeLabel(cached ? "● Ready" : "○ Import APK", 11, stFg, true, 118, TextFormatAlign.CENTER, 0, 6));
            hero.addChild(stPill);

            var subInfo:String = cached
                ? ("Cached SWF: " + (cacheFile.size / (1024 * 1024)).toFixed(1) + " MB  ·  " + enabledPatchCount() + " patches active")
                : "Select your stock pocket-fleet1-5-7.apk once to patch locally on-device.";
            hero.addChild(makeLabel(subInfo, 12, M3Theme.ON_SURFACE_VARIANT, false, 336, TextFormatAlign.LEFT, 20, 52));

            // Server chip inside Hero
            var srvChip:Sprite = drawRoundRect(336, 44, 14, M3Theme.SURFACE_LOW, M3Theme.OUTLINE_VARIANT, 0.55);
            srvChip.x = 20;
            srvChip.y = 96;
            var srvDotCol:uint = pingState == "ok" ? M3Theme.SUCCESS : (pingState == "err" ? M3Theme.ERROR : M3Theme.PRIMARY);
            srvChip.graphics.beginFill(srvDotCol);
            srvChip.graphics.drawCircle(18, 22, 5);
            srvChip.graphics.endFill();
            srvChip.addChild(makeLabel(serverUrl, 13, M3Theme.ON_SURFACE, true, 240, TextFormatAlign.LEFT, 32, 13));
            var btnSwSrv:Sprite = makeButton("Change", 66, 28, M3Theme.SURFACE_HIGH, M3Theme.PRIMARY, 0, function(ev:MouseEvent):void {
                activeTab = "servers";
                buildUI();
            });
            btnSwSrv.x = 260;
            btnSwSrv.y = 8;
            srvChip.addChild(btnSwSrv);
            hero.addChild(srvChip);

            // Big Pocket Fleet Orange Primary Action Button
            var playBtn:Sprite = makeButton(
                cached ? "PATCH & LAUNCH" : "SELECT STOCK APK",
                336, 56, M3Theme.PRIMARY, M3Theme.ON_PRIMARY, 0,
                cached ? onLaunchClick : onBrowseApk
            );
            playBtn.x = 20;
            playBtn.y = 156;
            hero.addChild(playBtn);

            hero.addChild(makeLabel(
                cached ? "Patches in-memory and launches native 64-bit landscape" : "Zero files uploaded — stays 100% local on your phone",
                11, M3Theme.ON_SURFACE_VARIANT, false, 336, TextFormatAlign.CENTER, 20, 220
            ));

            // Two-Column Summary Cards
            var cardW:Number = 182;
            var c1:Sprite = drawRoundRect(cardW, 114, 20, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            c1.x = 18;
            c1.y = 272;
            c1.addChild(makeLabel("PATCH PROFILE", 10, M3Theme.PRIMARY, true, 150, TextFormatAlign.LEFT, 16, 14));
            c1.addChild(makeLabel(selectedFps + " FPS", 22, M3Theme.ON_SURFACE, true, 150, TextFormatAlign.LEFT, 16, 34));
            c1.addChild(makeLabel(enabledPatchCount() + " patches · " + (skipCountdown ? "Instant join" : "9s timer"), 11, M3Theme.ON_SURFACE_VARIANT, false, 150, TextFormatAlign.LEFT, 16, 68));
            c1.buttonMode = true;
            c1.addEventListener(MouseEvent.CLICK, function(ev:MouseEvent):void { activeTab = "patcher"; buildUI(); });
            parent.addChild(c1);

            var c2:Sprite = drawRoundRect(cardW, 114, 20, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            c2.x = 212;
            c2.y = 272;
            c2.addChild(makeLabel("SERVER HEALTH", 10, M3Theme.PRIMARY, true, 150, TextFormatAlign.LEFT, 16, 14));
            var pTitle:String = pingState == "ok" ? "Online" : (pingState == "err" ? "Offline" : (pingState == "checking" ? "Checking..." : "Tap to Ping"));
            var pCol:uint = pingState == "ok" ? M3Theme.SUCCESS : (pingState == "err" ? M3Theme.ERROR : M3Theme.ON_SURFACE);
            c2.addChild(makeLabel(pTitle, 20, pCol, true, 150, TextFormatAlign.LEFT, 16, 36));
            c2.addChild(makeLabel(pingMessage, 11, M3Theme.ON_SURFACE_VARIANT, false, 150, TextFormatAlign.LEFT, 16, 68, 36));
            c2.buttonMode = true;
            c2.addEventListener(MouseEvent.CLICK, onPingServer);
            parent.addChild(c2);

            // Quick Manager Actions Card
            var qa:Sprite = drawRoundRect(376, 156, 20, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            qa.x = 18;
            qa.y = 402;
            qa.addChild(makeLabel("Quick Actions", 14, M3Theme.ON_SURFACE, true, 200, TextFormatAlign.LEFT, 18, 16));

            var b1:Sprite = makeButton(cached ? "Replace Stock APK" : "Import pocket-fleet1-5-7.apk", 340, 42, M3Theme.SECONDARY_CONTAINER, M3Theme.ON_SECONDARY_CONTAINER, 0, onBrowseApk);
            b1.x = 18;
            b1.y = 48;
            qa.addChild(b1);

            var b2:Sprite = makeButton("Configure Patches (" + enabledPatchCount() + ")", 165, 42, M3Theme.SURFACE_HIGH, M3Theme.ON_SURFACE, M3Theme.OUTLINE_VARIANT, function(ev:MouseEvent):void {
                activeTab = "patcher";
                buildUI();
            });
            b2.x = 18;
            b2.y = 100;
            qa.addChild(b2);

            var b3:Sprite = makeButton("Manage Servers", 165, 42, M3Theme.SURFACE_HIGH, M3Theme.ON_SURFACE, M3Theme.OUTLINE_VARIANT, function(ev:MouseEvent):void {
                activeTab = "servers";
                buildUI();
            });
            b3.x = 193;
            b3.y = 100;
            qa.addChild(b3);
            parent.addChild(qa);

            // Status / Toast Banner
            var toast:Sprite = drawRoundRect(376, 86, 18, M3Theme.SURFACE_LOW, M3Theme.OUTLINE_VARIANT, 0.45);
            toast.x = 18;
            toast.y = 574;
            toast.addChild(makeLabel("ACTIVITY", 10, M3Theme.PRIMARY, true, 120, TextFormatAlign.LEFT, 16, 12));
            toastText = makeLabel(
                notice || (cached ? "Ready. Select a server and tap PATCH & LAUNCH." : "Step 1: Tap 'Select Stock APK' to import pocket-fleet1-5-7.apk."),
                12, M3Theme.ON_SURFACE, false, 344, TextFormatAlign.LEFT, 16, 30, 48
            );
            toast.addChild(toastText);
            parent.addChild(toast);
        }

        // ============================================================
        // TAB 2: PATCHER (Morphe / ReVanced Patch Selection Screen)
        // ============================================================
        private function renderPatcher(parent:Sprite):void {
            var cached:Boolean = hasCachedSwf();

            // Target App Card
            var appCard:Sprite = drawRoundRect(376, 74, 20, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            appCard.x = 18;
            appCard.y = 4;
            appCard.addChild(makeLabel("Target Application", 11, M3Theme.PRIMARY, true, 200, TextFormatAlign.LEFT, 16, 12));
            appCard.addChild(makeLabel(cached ? "pocket-fleet1-5-7.apk (Cached)" : "No APK Selected", 14, M3Theme.ON_SURFACE, true, 235, TextFormatAlign.LEFT, 16, 34));
            var pickBtn:Sprite = makeButton(cached ? "Change" : "Select", 92, 36, M3Theme.SECONDARY_CONTAINER, M3Theme.ON_SECONDARY_CONTAINER, 0, onBrowseApk);
            pickBtn.x = 268;
            pickBtn.y = 19;
            appCard.addChild(pickBtn);
            parent.addChild(appCard);

            // Section Heading
            parent.addChild(makeLabel("PATCHES  (" + enabledPatchCount() + " SELECTED)", 11, M3Theme.ON_SURFACE_VARIANT, true, 300, TextFormatAlign.LEFT, 24, 92));

            // Frame Rate Patch Card (with 120 / 60 / 23 FPS pills)
            var fpsCard:Sprite = drawRoundRect(376, 98, 18, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            fpsCard.x = 18;
            fpsCard.y = 114;
            fpsCard.addChild(makeLabel("High Frame Rate & Inertia Scaling", 13, M3Theme.ON_SURFACE, true, 340, TextFormatAlign.LEFT, 16, 12));
            fpsCard.addChild(makeLabel("Smooth 60/120 FPS rendering with scaled ship drift", 11, M3Theme.ON_SURFACE_VARIANT, false, 340, TextFormatAlign.LEFT, 16, 32));
            var fpsVals:Array = [120, 60, 23];
            for (var fi:int = 0; fi < fpsVals.length; fi++) {
                var fv:int = int(fpsVals[fi]);
                var isSel:Boolean = (selectedFps == fv);
                var lbl:String = fv == 23 ? "23 FPS (2012)" : (fv + " FPS");
                var fb:Sprite = makeButton(
                    lbl, 110, 32,
                    isSel ? M3Theme.PRIMARY : M3Theme.SURFACE_LOW,
                    isSel ? M3Theme.ON_PRIMARY : M3Theme.ON_SURFACE_VARIANT,
                    isSel ? 0 : M3Theme.OUTLINE_VARIANT,
                    (function(val:int):Function {
                        return function(ev:MouseEvent):void {
                            selectedFps = val;
                            savePrefs();
                            buildUI();
                        };
                    })(fv)
                );
                fb.x = 16 + fi * 117;
                fb.y = 54;
                fpsCard.addChild(fb);
            }
            parent.addChild(fpsCard);

            // Toggleable Patches Card
            var optCard:Sprite = drawRoundRect(376, 122, 18, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            optCard.x = 18;
            optCard.y = 222;
            var sw1:Sprite = makeSwitchRow("Instant Match Entry", "Skip 9-second countdown on room join", skipCountdown, 344, function():void {
                skipCountdown = !skipCountdown;
                savePrefs();
                buildUI();
            });
            sw1.x = 16;
            sw1.y = 10;
            optCard.addChild(sw1);

            var sw2:Sprite = makeSwitchRow("Unlock Benchmark Arena", "Auto-run 7-stage benchmark in Test Room", enableBenchmark, 344, function():void {
                enableBenchmark = !enableBenchmark;
                savePrefs();
                buildUI();
            });
            sw2.x = 16;
            sw2.y = 66;
            optCard.addChild(sw2);
            parent.addChild(optCard);

            // Core Compatibility Patches Card (Always Enabled)
            var coreCard:Sprite = drawRoundRect(376, 224, 18, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            coreCard.x = 18;
            coreCard.y = 354;
            coreCard.addChild(makeLabel("CORE COMPATIBILITY PATCHES (REQUIRED)", 10, M3Theme.PRIMARY, true, 340, TextFormatAlign.LEFT, 16, 14));

            var corePatches:Array = [
                { t: "Server URL Redirect",      d: "Routes API & Lobby XML to " + serverUrl },
                { t: "Shop & Carousel Fixes",    d: "CLOSE button, BUY taps, arrows & Back key" },
                { t: "Pickup Magnet Fix",        d: "Working bonus pack pulls (original 80px radius)" },
                { t: "Background Audio Suspend", d: "Mutes SFX & music cleanly on app minimize" }
            ];
            for (var ci:int = 0; ci < corePatches.length; ci++) {
                var py:Number = 38 + ci * 45;
                coreCard.addChild(makeLabel("✓", 14, M3Theme.SUCCESS, true, 24, TextFormatAlign.CENTER, 12, py + 4));
                coreCard.addChild(makeLabel(corePatches[ci].t, 13, M3Theme.ON_SURFACE, true, 290, TextFormatAlign.LEFT, 40, py));
                coreCard.addChild(makeLabel(corePatches[ci].d, 11, M3Theme.ON_SURFACE_VARIANT, false, 316, TextFormatAlign.LEFT, 40, py + 19));
            }
            parent.addChild(coreCard);

            // Bottom Patch & Launch Button
            var patchBtn:Sprite = makeButton(
                cached ? ("PATCH & LAUNCH (" + enabledPatchCount() + " PATCHES)") : "SELECT APK TO PATCH",
                376, 54, M3Theme.PRIMARY, M3Theme.ON_PRIMARY, 0,
                cached ? onLaunchClick : onBrowseApk
            );
            patchBtn.x = 18;
            patchBtn.y = 598;
            parent.addChild(patchBtn);
        }

        // ============================================================
        // TAB 3: SERVERS (Multi-Server Profile & Ping Manager)
        // ============================================================
        private function renderServers(parent:Sprite, notice:String):void {
            // Active Server Input Card
            var card:Sprite = drawRoundRect(376, 198, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            card.x = 18;
            card.y = 4;
            card.addChild(makeLabel("Active Server Endpoint", 16, M3Theme.ON_SURFACE, true, 300, TextFormatAlign.LEFT, 18, 16));
            card.addChild(makeLabel("Enter your private server HTTP URL (LAN, domain, or USB).", 11, M3Theme.ON_SURFACE_VARIANT, false, 340, TextFormatAlign.LEFT, 18, 40));

            var inpBox:Sprite = drawRoundRect(340, 44, 12, M3Theme.SURFACE_LOW, M3Theme.OUTLINE, 1.5);
            inpBox.x = 18;
            inpBox.y = 66;
            card.addChild(inpBox);

            urlInput = new TextField();
            urlInput.type = TextFieldType.INPUT;
            urlInput.defaultTextFormat = new TextFormat("_sans", 14, M3Theme.ON_SURFACE, true);
            urlInput.text = serverUrl;
            urlInput.x = 12;
            urlInput.y = 10;
            urlInput.width = 316;
            urlInput.height = 26;
            urlInput.multiline = false;
            inpBox.addChild(urlInput);

            var btnPing:Sprite = makeButton("Ping /health", 165, 38, M3Theme.SECONDARY_CONTAINER, M3Theme.ON_SECONDARY_CONTAINER, 0, onPingServer);
            btnPing.x = 18;
            btnPing.y = 120;
            card.addChild(btnPing);

            var btnSave:Sprite = makeButton("+ Save Server", 165, 38, M3Theme.PRIMARY, M3Theme.ON_PRIMARY, 0, onSaveServerProfile);
            btnSave.x = 193;
            btnSave.y = 120;
            card.addChild(btnSave);

            var pBg:uint = pingState == "ok" ? M3Theme.SUCCESS_CONTAINER : (pingState == "err" ? M3Theme.ERROR_CONTAINER : M3Theme.SURFACE_LOW);
            var pFg:uint = pingState == "ok" ? M3Theme.SUCCESS : (pingState == "err" ? M3Theme.ERROR : M3Theme.ON_SURFACE_VARIANT);
            var pBar:Sprite = drawRoundRect(340, 26, 10, pBg);
            pBar.x = 18;
            pBar.y = 164;
            pBar.addChild(makeLabel(notice || pingMessage, 11, pFg, true, 324, TextFormatAlign.LEFT, 10, 5));
            card.addChild(pBar);
            parent.addChild(card);

            // Saved Servers List
            parent.addChild(makeLabel("SAVED SERVERS", 11, M3Theme.ON_SURFACE_VARIANT, true, 200, TextFormatAlign.LEFT, 24, 218));
            for (var i:int = 0; i < savedServers.length && i < 6; i++) {
                var u:String = String(savedServers[i]);
                var isCur:Boolean = (u == serverUrl);
                var row:Sprite = drawRoundRect(376, 56, 16, isCur ? M3Theme.SURFACE_HIGH : M3Theme.SURFACE, isCur ? M3Theme.PRIMARY : M3Theme.OUTLINE_VARIANT, isCur ? 1.5 : 0.55);
                row.x = 18;
                row.y = 240 + i * 64;
                row.buttonMode = true;

                // Radio dot
                row.graphics.lineStyle(2, isCur ? M3Theme.PRIMARY : M3Theme.OUTLINE);
                row.graphics.drawCircle(24, 28, 8);
                if (isCur) {
                    row.graphics.lineStyle();
                    row.graphics.beginFill(M3Theme.PRIMARY);
                    row.graphics.drawCircle(24, 28, 4.5);
                    row.graphics.endFill();
                }

                var titleStr:String = (u == "http://127.0.0.1:8480") ? "Local USB (adb reverse)" : u.replace(/^https?:\/\//, "");
                row.addChild(makeLabel(titleStr, 13, M3Theme.ON_SURFACE, true, 260, TextFormatAlign.LEFT, 44, 10));
                row.addChild(makeLabel(u, 11, M3Theme.ON_SURFACE_VARIANT, false, 260, TextFormatAlign.LEFT, 44, 30));

                (function(targetUrl:String):void {
                    row.addEventListener(MouseEvent.CLICK, function(ev:MouseEvent):void {
                        serverUrl = targetUrl;
                        pingState = "idle";
                        pingMessage = "Tap Ping to check " + targetUrl;
                        savePrefs();
                        buildUI();
                    });
                })(u);

                if (savedServers.length > 1) {
                    var delBtn:Sprite = makeButton("×", 32, 32, M3Theme.SURFACE_LOW, M3Theme.ERROR, 0, (function(idx:int):Function {
                        return function(ev:MouseEvent):void {
                            ev.stopPropagation();
                            savedServers.splice(idx, 1);
                            if (savedServers.indexOf(serverUrl) < 0 && savedServers.length > 0) {
                                serverUrl = savedServers[0];
                            }
                            savePrefs();
                            buildUI("Removed server profile.");
                        };
                    })(i));
                    delBtn.x = 332;
                    delBtn.y = 12;
                    row.addChild(delBtn);
                }
                parent.addChild(row);
            }
        }

        // ============================================================
        // TAB 4: SETTINGS & ABOUT
        // ============================================================
        private function renderInfo(parent:Sprite, notice:String):void {
            var cached:Boolean = hasCachedSwf();
            var cf:File = getCacheFile();

            var stCard:Sprite = drawRoundRect(376, 152, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            stCard.x = 18;
            stCard.y = 4;
            stCard.addChild(makeLabel("Local Storage", 16, M3Theme.ON_SURFACE, true, 300, TextFormatAlign.LEFT, 18, 16));
            stCard.addChild(makeLabel(
                cached ? ("Cached stock SWF: " + (cf.size / (1024 * 1024)).toFixed(1) + " MB") : "No cached SWF stored.",
                13, M3Theme.ON_SURFACE_VARIANT, false, 340, TextFormatAlign.LEFT, 18, 46
            ));
            var btnClr:Sprite = makeButton("Clear Cached SWF", 165, 42, M3Theme.SURFACE_LOW, M3Theme.ERROR, M3Theme.OUTLINE_VARIANT, onClearCache);
            btnClr.x = 18;
            btnClr.y = 90;
            stCard.addChild(btnClr);

            var btnRst:Sprite = makeButton("Reset Preferences", 165, 42, M3Theme.SURFACE_LOW, M3Theme.ON_SURFACE, M3Theme.OUTLINE_VARIANT, function(ev:MouseEvent):void {
                selectedFps = 120;
                skipCountdown = true;
                enableBenchmark = true;
                serverUrl = "http://127.0.0.1:8480";
                savedServers = ["http://127.0.0.1:8480"];
                savePrefs();
                buildUI("Reset manager preferences to defaults.");
            });
            btnRst.x = 193;
            btnRst.y = 90;
            stCard.addChild(btnRst);
            parent.addChild(stCard);

            var about:Sprite = drawRoundRect(376, 264, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            about.x = 18;
            about.y = 172;
            about.addChild(makeLabel("About Pocket Fleet Manager", 16, M3Theme.ON_SURFACE, true, 340, TextFormatAlign.LEFT, 18, 18));
            about.addChild(makeLabel(
                "Version: 1.0.0 (arm64-v8a)\n" +
                "License: GNU AGPL-3.0-only\n\n" +
                "Clean-room community preservation manager & on-device SWF patcher for Pocket Fleet 1.5.7.\n\n" +
                "Contains zero copyrighted game assets. Users supply their own legally obtained APK, which is extracted and patched locally on this device.",
                12, M3Theme.ON_SURFACE_VARIANT, false, 340, TextFormatAlign.LEFT, 18, 52, 200
            ));
            parent.addChild(about);

            if (notice) {
                var nBar:Sprite = drawRoundRect(376, 44, 14, M3Theme.PRIMARY_CONTAINER);
                nBar.x = 18;
                nBar.y = 452;
                nBar.addChild(makeLabel(notice, 12, M3Theme.ON_PRIMARY_CONTAINER, true, 348, TextFormatAlign.LEFT, 14, 13));
                parent.addChild(nBar);
            }
        }

        // ============================================================
        // ACTIONS: APK IMPORT, PING, PATCH & LAUNCH
        // ============================================================
        private function onBrowseApk(e:MouseEvent):void {
            syncUrlInput();
            savePrefs();
            try {
                browseFile = new File();
                browseFile.addEventListener(Event.SELECT, onFileSelected);
                browseFile.addEventListener(Event.CANCEL, function(ev:Event):void {
                    if (toastText) toastText.text = "File selection cancelled.";
                });
                // No FileFilter -> Android 14/15/HyperOS uses */* and never greys out .apk
                browseFile.browseForOpen("Select pocket-fleet1-5-7.apk");
            } catch (err:Error) {
                buildUI("File picker error: " + err.message);
            }
        }

        private function onFileSelected(e:Event):void {
            buildUI("Extracting assets/pocketfleet.swf from " + browseFile.name + "...");
            setTimeout(function():void {
                try {
                    var fs:FileStream = new FileStream();
                    fs.open(browseFile, FileMode.READ);
                    var raw:ByteArray = new ByteArray();
                    fs.readBytes(raw, 0, fs.bytesAvailable);
                    fs.close();

                    var swf:ByteArray = ApkZipReader.extractGameSwf(raw);
                    var dst:File = getCacheFile();
                    var outFs:FileStream = new FileStream();
                    outFs.open(dst, FileMode.WRITE);
                    outFs.writeBytes(swf, 0, swf.length);
                    outFs.close();

                    buildUI("Imported pocketfleet.swf (" + (swf.length / (1024 * 1024)).toFixed(1) + " MB). Ready to launch!");
                } catch (err:Error) {
                    buildUI("Import failed: " + err.message);
                }
            }, 40);
        }

        private function onClearCache(e:MouseEvent):void {
            try {
                var f:File = getCacheFile();
                if (f.exists) f.deleteFile();
                buildUI("Cleared cached SWF.");
            } catch (err:Error) {
                buildUI("Clear failed: " + err.message);
            }
        }

        private function onSaveServerProfile(e:MouseEvent):void {
            syncUrlInput();
            if (serverUrl == "") {
                buildUI("Enter a valid server URL first.");
                return;
            }
            if (savedServers.indexOf(serverUrl) < 0) {
                savedServers.unshift(serverUrl);
            }
            savePrefs();
            buildUI("Saved " + serverUrl);
        }

        private function onPingServer(e:MouseEvent):void {
            syncUrlInput();
            if (serverUrl == "") return;
            savePrefs();
            pingState = "checking";
            pingMessage = "Pinging " + serverUrl + "/health ...";
            buildUI();

            var loader:URLLoader = new URLLoader();
            loader.addEventListener(Event.COMPLETE, function(ev:Event):void {
                pingState = "ok";
                try {
                    var res:Object = JSON.parse(String(loader.data));
                    var ver:String = res.version ? ("v" + res.version) : "OK";
                    var cnt:int = int(res.running_servers || 0);
                    pingMessage = ver + " · " + cnt + " server" + (cnt == 1 ? "" : "s") + " up";
                } catch (pe:Error) {
                    pingMessage = "Reachable (HTTP 200)";
                }
                buildUI();
            });
            loader.addEventListener(IOErrorEvent.IO_ERROR, function(ev:IOErrorEvent):void {
                pingState = "err";
                pingMessage = "Unreachable — check IP & port";
                buildUI();
            });
            loader.addEventListener(SecurityErrorEvent.SECURITY_ERROR, function(ev:SecurityErrorEvent):void {
                pingState = "err";
                pingMessage = "Security error";
                buildUI();
            });
            try {
                loader.load(new URLRequest(serverUrl + "/health"));
            } catch (err:Error) {
                pingState = "err";
                pingMessage = "Invalid URL";
                buildUI();
            }
        }

        private function showPatchingOverlay():void {
            if (!uiRoot) return;
            var sw:Number = Math.max(360, stage.stageWidth);
            var sh:Number = Math.max(560, stage.stageHeight);
            var scale:Number = Math.min(sw / VW, sh / VH);

            var scrim:Sprite = new Sprite();
            scrim.graphics.beginFill(0x000000, 0.72);
            scrim.graphics.drawRect(0, 0, sw, sh);
            scrim.graphics.endFill();
            uiRoot.addChild(scrim);

            var dlg:Sprite = drawRoundRect(364, 340, 26, M3Theme.SURFACE_HIGH, M3Theme.PRIMARY, 1);
            dlg.scaleX = dlg.scaleY = scale;
            dlg.x = Math.round((sw - 364 * scale) * 0.5);
            dlg.y = Math.round((sh - 340 * scale) * 0.5);
            scrim.addChild(dlg);

            dlg.addChild(makeLabel("Patching Pocket Fleet...", 18, M3Theme.PRIMARY, true, 324, TextFormatAlign.LEFT, 20, 20));
            var logBox:Sprite = drawRoundRect(324, 256, 16, M3Theme.SURFACE_LOW);
            logBox.x = 20;
            logBox.y = 58;
            dlg.addChild(logBox);

            patchLogText = makeLabel("Reading cached stock SWF...\n", 11, M3Theme.ON_SURFACE, false, 300, TextFormatAlign.LEFT, 12, 10, 236);
            logBox.addChild(patchLogText);
        }

        private function onLaunchClick(e:MouseEvent):void {
            if (isLaunching) return;
            if (!hasCachedSwf()) {
                onBrowseApk(e);
                return;
            }
            syncUrlInput();
            if (serverUrl == "") {
                activeTab = "servers";
                buildUI("Please enter a Server URL first.");
                return;
            }
            if (savedServers.indexOf(serverUrl) < 0) {
                savedServers.unshift(serverUrl);
                if (savedServers.length > 6) savedServers.length = 6;
            }
            savePrefs();

            isLaunching = true;
            showPatchingOverlay();

            setTimeout(function():void {
                try {
                    var t0:int = getTimer();
                    var fs:FileStream = new FileStream();
                    fs.open(getCacheFile(), FileMode.READ);
                    var stock:ByteArray = new ByteArray();
                    fs.readBytes(stock, 0, fs.bytesAvailable);
                    fs.close();

                    var patched:ByteArray = SwfPatcher.patch(
                        stock, serverUrl, selectedFps, skipCountdown, enableBenchmark,
                        function(line:String):void {
                            if (patchLogText) patchLogText.appendText(line + "\n");
                        }
                    );
                    var dt:int = getTimer() - t0;
                    if (patchLogText) patchLogText.appendText("✓ Patched in " + dt + "ms — Starting 64-bit runtime...");

                    setTimeout(function():void {
                        startPatchedSwf(patched);
                    }, 180);
                } catch (err:Error) {
                    isLaunching = false;
                    buildUI("Patch failed: " + err.message);
                }
            }, 60);
        }

        private function startPatchedSwf(swfBytes:ByteArray):void {
            stage.removeEventListener(Event.RESIZE, onStageResize);
            if (uiRoot && contains(uiRoot)) {
                removeChild(uiRoot);
                uiRoot = null;
            }

            // Switch Android device cleanly from Portrait Manager -> Landscape Game
            try {
                stage.setAspectRatio(StageAspectRatio.LANDSCAPE);
            } catch (err:Error) {}
            stage.color = 0x000000;
            stage.scaleMode = StageScaleMode.SHOW_ALL;
            stage.align = "";
            stage.frameRate = selectedFps;
            try {
                NativeApplication.nativeApplication.systemIdleMode = SystemIdleMode.KEEP_AWAKE;
            } catch (err2:Error) {}

            gameLoader = new Loader();
            gameLoader.contentLoaderInfo.addEventListener(IOErrorEvent.IO_ERROR, function(ev:IOErrorEvent):void {
                isLaunching = false;
                try { stage.setAspectRatio(StageAspectRatio.PORTRAIT); } catch (e3:Error) {}
                stage.scaleMode = StageScaleMode.NO_SCALE;
                stage.align = StageAlign.TOP_LEFT;
                stage.addEventListener(Event.RESIZE, onStageResize);
                buildUI("Runtime load error: " + ev.text);
            });
            addChild(gameLoader);

            var ctx:LoaderContext = new LoaderContext(false, ApplicationDomain.currentDomain);
            ctx.allowCodeImport = true;
            gameLoader.loadBytes(swfBytes, ctx);
        }

        // ============================================================
        // MATERIAL 3 VECTOR UI HELPERS
        // ============================================================
        private function drawRoundRect(w:Number, h:Number, r:Number, fillCol:uint, strokeCol:uint = 0, strokeAlpha:Number = 0):Sprite {
            var sp:Sprite = new Sprite();
            if (strokeAlpha > 0) {
                sp.graphics.lineStyle(1, strokeCol, strokeAlpha);
            }
            sp.graphics.beginFill(fillCol);
            if (r > 0) sp.graphics.drawRoundRect(0, 0, w, h, r * 2, r * 2);
            else sp.graphics.drawRect(0, 0, w, h);
            sp.graphics.endFill();
            return sp;
        }

        private function makeLabel(
            txt:String, size:int, col:uint, bold:Boolean, w:Number,
            align:String = "left", xPos:Number = 0, yPos:Number = 0, h:Number = 0
        ):TextField {
            var tf:TextField = new TextField();
            tf.defaultTextFormat = new TextFormat("_sans", size, col, bold, false, false, null, null, align);
            tf.text = txt;
            tf.x = xPos;
            tf.y = yPos;
            tf.width = w;
            tf.multiline = true;
            tf.wordWrap = true;
            tf.selectable = false;
            tf.mouseEnabled = false;
            tf.height = h > 0 ? h : (tf.textHeight + 8);
            return tf;
        }

        private function makeButton(
            label:String, w:Number, h:Number, bg:uint, fg:uint, borderCol:uint, onClick:Function
        ):Sprite {
            var sp:Sprite = drawRoundRect(w, h, h * 0.5, bg, borderCol, borderCol > 0 ? 0.85 : 0);
            sp.buttonMode = true;
            sp.mouseChildren = false;
            var tf:TextField = makeLabel(label, h >= 50 ? 14 : 12, fg, true, w - 10, TextFormatAlign.CENTER, 5, 0);
            tf.y = Math.round((h - tf.textHeight) * 0.5) - 2;
            sp.addChild(tf);
            sp.addEventListener(MouseEvent.CLICK, onClick);
            return sp;
        }

        private function makeSwitchRow(title:String, desc:String, checked:Boolean, rowW:Number, onToggle:Function):Sprite {
            var row:Sprite = new Sprite();
            row.buttonMode = true;
            row.graphics.beginFill(0x000000, 0.001);
            row.graphics.drawRect(0, 0, rowW, 48);
            row.graphics.endFill();

            row.addChild(makeLabel(title, 13, M3Theme.ON_SURFACE, true, rowW - 64, TextFormatAlign.LEFT, 0, 4));
            row.addChild(makeLabel(desc, 11, M3Theme.ON_SURFACE_VARIANT, false, rowW - 64, TextFormatAlign.LEFT, 0, 24));

            var track:Sprite = new Sprite();
            track.x = rowW - 52;
            track.y = 8;
            if (checked) {
                track.graphics.beginFill(M3Theme.PRIMARY);
                track.graphics.drawRoundRect(0, 0, 52, 32, 32, 32);
                track.graphics.endFill();
                track.graphics.beginFill(M3Theme.ON_PRIMARY);
                track.graphics.drawCircle(36, 16, 12);
                track.graphics.endFill();
            } else {
                track.graphics.lineStyle(2, M3Theme.OUTLINE);
                track.graphics.beginFill(M3Theme.SURFACE_HIGH);
                track.graphics.drawRoundRect(0, 0, 52, 32, 32, 32);
                track.graphics.endFill();
                track.graphics.lineStyle();
                track.graphics.beginFill(M3Theme.OUTLINE);
                track.graphics.drawCircle(16, 16, 8);
                track.graphics.endFill();
            }
            row.addChild(track);
            row.addEventListener(MouseEvent.CLICK, function(ev:MouseEvent):void { onToggle(); });
            return row;
        }
    }
}
