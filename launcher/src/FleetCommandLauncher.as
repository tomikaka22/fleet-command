package {
    import flash.desktop.NativeApplication;
    import flash.desktop.SystemIdleMode;
    import flash.display.Bitmap;
    import flash.display.Loader;
    import flash.display.MovieClip;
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
    import org.fleetcommand.filepicker.NativeFilePicker;

    [SWF(width="800", height="480", backgroundColor="#13100d", frameRate="60")]
    public class FleetCommandLauncher extends MovieClip {
        [Embed(source="../build/app/icons/icon96_ui.png")]
        private static const LogoIconClass:Class;

        private static const CACHE_FILENAME:String = "stock_pocketfleet.swf";
        private static const PREFS_NAME:String = "fleet_command_v1";
        private static const GAME_SO_NAME:String = "pfleet_data";
        private static const VW:Number = 412;
        private static const VH:Number = 860;

        private static const DEFAULT_SERVER_URL:String = "http://fleet.tomikaka.hu";

        private var prefs:SharedObject;
        private var serverUrl:String = DEFAULT_SERVER_URL;
        private var savedUrls:Array = [DEFAULT_SERVER_URL, "http://127.0.0.1:8480"];
        private var selectedFps:int = 120;
        private var skipCountdown:Boolean = true;
        private var joystickDefault:Boolean = true;
        private var enableBenchmark:Boolean = true;

        private var pingState:String = "idle"; // idle | checking | ok | err
        private var pingMessage:String = "Tap Ping to check server";

        private var uiRoot:Sprite;
        private var urlInput:TextField;
        private var statusLine:TextField;
        private var patchLogText:TextField;
        private var gameLoader:Loader;
        private var isLaunching:Boolean = false;
        private var browseFile:File;
        private var nativePicker:NativeFilePicker;

        public function FleetCommandLauncher() {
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
            nativePicker = new NativeFilePicker();
            setupBackgroundAudioGuard();
            buildUI();
        }

        private function loadPrefs():void {
            try {
                prefs = SharedObject.getLocal(PREFS_NAME);
                var d:Object = prefs.data;
                if (d.serverUrl) serverUrl = String(d.serverUrl);
                if (d.savedUrls is Array && d.savedUrls.length > 0) {
                    savedUrls = d.savedUrls.concat();
                    if (savedUrls.indexOf(DEFAULT_SERVER_URL) < 0) {
                        savedUrls.push(DEFAULT_SERVER_URL);
                        if (savedUrls.length > 4) savedUrls.length = 4;
                    }
                }
                if (d.fps) selectedFps = int(d.fps);
                if (d.skipCountdown !== undefined) skipCountdown = Boolean(d.skipCountdown);
                if (d.joystickDefault !== undefined) joystickDefault = Boolean(d.joystickDefault);
                if (d.enableBenchmark !== undefined) enableBenchmark = Boolean(d.enableBenchmark);
            } catch (err:Error) {}
        }

        private function savePrefs():void {
            if (!prefs) return;
            try {
                prefs.data.serverUrl = serverUrl;
                prefs.data.savedUrls = savedUrls;
                prefs.data.fps = selectedFps;
                prefs.data.skipCountdown = skipCountdown;
                prefs.data.joystickDefault = joystickDefault;
                prefs.data.enableBenchmark = enableBenchmark;
                prefs.flush();
            } catch (err:Error) {}
        }

        private function rememberUrl(u:String):void {
            var clean:String = normalizeUrl(u);
            if (clean == "") return;
            var idx:int = savedUrls.indexOf(clean);
            if (idx >= 0) {
                savedUrls.splice(idx, 1);
            }
            savedUrls.unshift(clean);
            if (savedUrls.length > 4) {
                savedUrls.length = 4;
            }
        }

        private function applyJoystickPreference(force:Boolean):void {
            try {
                var gameSo:SharedObject = SharedObject.getLocal(GAME_SO_NAME);
                if (force || !gameSo.data.setting_control_mode) {
                    gameSo.data.setting_control_mode = joystickDefault ? "joystick" : "normal";
                    gameSo.flush();
                }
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

        private function syncUrlInput():void {
            if (urlInput) {
                var u:String = normalizeUrl(urlInput.text);
                if (u != "") serverUrl = u;
            }
        }

        private function buildUI(notice:String = ""):void {
            if (uiRoot && contains(uiRoot)) {
                removeChild(uiRoot);
            }
            uiRoot = new Sprite();
            addChild(uiRoot);

            var sw:Number = Math.max(360, stage.stageWidth);
            var sh:Number = Math.max(560, stage.stageHeight);
            var scale:Number = Math.min(sw / VW, sh / VH);

            // Fullscreen M3 obsidian background
            uiRoot.graphics.beginFill(M3Theme.BG);
            uiRoot.graphics.drawRect(0, 0, sw, sh);
            uiRoot.graphics.endFill();

            // Centered single-screen M3 container
            var app:Sprite = new Sprite();
            app.scaleX = app.scaleY = scale;
            app.x = Math.round((sw - VW * scale) * 0.5);
            app.y = Math.round((sh - VH * scale) * 0.5);
            uiRoot.addChild(app);

            // ===== HEADER =====
            var logoBmp:Bitmap = new LogoIconClass() as Bitmap;
            if (logoBmp) {
                logoBmp.smoothing = true;
                logoBmp.width = 44;
                logoBmp.height = 44;
                logoBmp.x = 20;
                logoBmp.y = 15;
                app.addChild(logoBmp);
            } else {
                var logo:Sprite = drawRoundRect(42, 42, 13, M3Theme.PRIMARY_CONTAINER);
                logo.x = 20;
                logo.y = 16;
                logo.addChild(makeLabel("FC", 17, M3Theme.ON_PRIMARY_CONTAINER, true, 42, TextFormatAlign.CENTER, 0, 10));
                app.addChild(logo);
            }

            app.addChild(makeLabel("Fleet Command", 20, M3Theme.ON_SURFACE, true, 310, TextFormatAlign.LEFT, 74, 15));
            app.addChild(makeLabel("v1.0.1  ·  64-bit arm64-v8a  ·  AGPL-3.0", 11, M3Theme.ON_SURFACE_VARIANT, false, 310, TextFormatAlign.LEFT, 74, 42));

            var cached:Boolean = hasCachedSwf();
            var cf:File = getCacheFile();

            // ===== CARD 1: STOCK APK =====
            var cApk:Sprite = drawRoundRect(372, 118, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            cApk.x = 20;
            cApk.y = 72;
            app.addChild(cApk);

            cApk.addChild(makeLabel("Game APK", 15, M3Theme.ON_SURFACE, true, 160, TextFormatAlign.LEFT, 18, 14));
            var stBg:uint = cached ? M3Theme.SUCCESS_CONTAINER : M3Theme.PRIMARY_CONTAINER;
            var stFg:uint = cached ? M3Theme.SUCCESS : M3Theme.ON_PRIMARY_CONTAINER;
            var stPill:Sprite = drawRoundRect(160, 24, 12, stBg);
            stPill.x = 194;
            stPill.y = 13;
            stPill.addChild(makeLabel(
                cached ? ("● Cached (" + (cf.size / (1024 * 1024)).toFixed(1) + " MB)") : "○ Not Selected",
                11, stFg, true, 160, TextFormatAlign.CENTER, 0, 4
            ));
            cApk.addChild(stPill);

            cApk.addChild(makeLabel("Select pocket-fleet1-5-7.apk once (stays local).", 11, M3Theme.ON_SURFACE_VARIANT, false, 336, TextFormatAlign.LEFT, 18, 40));

            var btnPick:Sprite = makeButton(
                cached ? "Replace APK" : "Select pocket-fleet1-5-7.apk",
                cached ? 216 : 336, 40, M3Theme.SECONDARY_CONTAINER, M3Theme.ON_SECONDARY_CONTAINER, 0, onBrowseApk
            );
            btnPick.x = 18;
            btnPick.y = 64;
            cApk.addChild(btnPick);

            if (cached) {
                var btnClr:Sprite = makeButton("Clear", 110, 40, M3Theme.SURFACE_LOW, M3Theme.ERROR, M3Theme.OUTLINE_VARIANT, onClearCache);
                btnClr.x = 244;
                btnClr.y = 64;
                cApk.addChild(btnClr);
            }

            // ===== CARD 2: SERVER URL + REMEMBERED HISTORY =====
            var cSrv:Sprite = drawRoundRect(372, 184, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            cSrv.x = 20;
            cSrv.y = 202;
            app.addChild(cSrv);

            cSrv.addChild(makeLabel("Server URL", 15, M3Theme.ON_SURFACE, true, 200, TextFormatAlign.LEFT, 18, 14));

            var inpBox:Sprite = drawRoundRect(246, 42, 12, M3Theme.SURFACE_LOW, M3Theme.OUTLINE, 1.5);
            inpBox.x = 18;
            inpBox.y = 42;
            cSrv.addChild(inpBox);

            urlInput = new TextField();
            urlInput.type = TextFieldType.INPUT;
            urlInput.defaultTextFormat = new TextFormat("_sans", 13, M3Theme.ON_SURFACE, true);
            urlInput.text = serverUrl;
            urlInput.x = 12;
            urlInput.y = 10;
            urlInput.width = 222;
            urlInput.height = 24;
            urlInput.multiline = false;
            inpBox.addChild(urlInput);

            var btnPing:Sprite = makeButton("Ping", 80, 42, M3Theme.SECONDARY_CONTAINER, M3Theme.ON_SECONDARY_CONTAINER, 0, onPingServer);
            btnPing.x = 274;
            btnPing.y = 42;
            cSrv.addChild(btnPing);

            // Remembered URL Chips (wrap cleanly up to 2 rows)
            var cx:Number = 18;
            var cy:Number = 94;
            for (var ui:int = 0; ui < savedUrls.length; ui++) {
                var uVal:String = String(savedUrls[ui]);
                var shortLbl:String = (uVal == "http://127.0.0.1:8480") ? "USB 127.0.0.1" : uVal.replace(/^https?:\/\//, "");
                if (shortLbl.length > 20) shortLbl = shortLbl.substr(0, 19) + "…";
                var isCur:Boolean = (uVal == serverUrl);
                var hasDel:Boolean = (savedUrls.length > 1);
                var chipW:Number = Math.min(165, Math.max(92, shortLbl.length * 7 + (hasDel ? 34 : 18)));
                if (cx + chipW > 356) {
                    cx = 18;
                    cy += 30;
                    if (cy > 124) break;
                }
                var chip:Sprite = drawRoundRect(
                    chipW, 25, 12,
                    isCur ? M3Theme.PRIMARY_CONTAINER : M3Theme.SURFACE_HIGH,
                    isCur ? M3Theme.PRIMARY : M3Theme.OUTLINE_VARIANT,
                    isCur ? 1.2 : 0.7
                );
                chip.x = cx;
                chip.y = cy;
                chip.buttonMode = true;
                chip.addChild(makeLabel(
                    shortLbl, 10, isCur ? M3Theme.ON_PRIMARY_CONTAINER : M3Theme.ON_SURFACE,
                    isCur, chipW - (hasDel ? 24 : 10), TextFormatAlign.LEFT, 9, 5
                ));
                (function(targetU:String):void {
                    chip.addEventListener(MouseEvent.MOUSE_UP, function(ev:MouseEvent):void {
                        serverUrl = targetU;
                        pingState = "idle";
                        pingMessage = "Tap Ping to check server";
                        savePrefs();
                        buildUI();
                    });
                })(uVal);

                if (hasDel) {
                    var xBtn:Sprite = new Sprite();
                    xBtn.x = chipW - 22;
                    xBtn.y = 2;
                    xBtn.buttonMode = true;
                    xBtn.graphics.beginFill(0x000000, 0.001);
                    xBtn.graphics.drawRect(0, 0, 20, 21);
                    xBtn.graphics.endFill();
                    xBtn.addChild(makeLabel("×", 12, M3Theme.ON_SURFACE_VARIANT, true, 20, TextFormatAlign.CENTER, 0, 2));
                    (function(idx:int):void {
                        xBtn.addEventListener(MouseEvent.MOUSE_UP, function(ev:MouseEvent):void {
                            ev.stopPropagation();
                            savedUrls.splice(idx, 1);
                            if (savedUrls.indexOf(serverUrl) < 0 && savedUrls.length > 0) {
                                serverUrl = savedUrls[0];
                            }
                            savePrefs();
                            buildUI();
                        });
                    })(ui);
                    chip.addChild(xBtn);
                }

                cSrv.addChild(chip);
                cx += chipW + 6;
            }

            var pBg:uint = pingState == "ok" ? M3Theme.SUCCESS_CONTAINER : (pingState == "err" ? M3Theme.ERROR_CONTAINER : M3Theme.SURFACE_LOW);
            var pFg:uint = pingState == "ok" ? M3Theme.SUCCESS : (pingState == "err" ? M3Theme.ERROR : M3Theme.ON_SURFACE_VARIANT);
            var pBar:Sprite = drawRoundRect(336, 26, 10, pBg);
            pBar.x = 18;
            pBar.y = 148;
            pBar.addChild(makeLabel(pingMessage, 11, pFg, true, 316, TextFormatAlign.LEFT, 10, 5));
            cSrv.addChild(pBar);

            // ===== CARD 3: OPTIONS =====
            var cOpt:Sprite = drawRoundRect(372, 294, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            cOpt.x = 20;
            cOpt.y = 398;
            app.addChild(cOpt);

            cOpt.addChild(makeLabel("Options", 15, M3Theme.ON_SURFACE, true, 200, TextFormatAlign.LEFT, 18, 14));
            cOpt.addChild(makeLabel("Frame Rate", 12, M3Theme.ON_SURFACE_VARIANT, true, 160, TextFormatAlign.LEFT, 18, 42));

            var fpsVals:Array = [120, 60, 23];
            for (var fi:int = 0; fi < fpsVals.length; fi++) {
                var fv:int = int(fpsVals[fi]);
                var isSel:Boolean = (selectedFps == fv);
                var fLbl:String = fv == 23 ? "23 FPS (2012)" : (fv + " FPS");
                var fb:Sprite = makeButton(
                    fLbl, 106, 34,
                    isSel ? M3Theme.PRIMARY : M3Theme.SURFACE_LOW,
                    isSel ? M3Theme.ON_PRIMARY : M3Theme.ON_SURFACE_VARIANT,
                    isSel ? 0 : M3Theme.OUTLINE_VARIANT,
                    (function(val:int):Function {
                        return function(ev:MouseEvent):void {
                            syncUrlInput();
                            selectedFps = val;
                            savePrefs();
                            buildUI();
                        };
                    })(fv)
                );
                fb.x = 18 + fi * 115;
                fb.y = 64;
                cOpt.addChild(fb);
            }

            var swJoy:Sprite = makeSwitchRow("Joystick Controls by Default", "Use virtual joystick instead of tilt steering", joystickDefault, 336, function():void {
                syncUrlInput();
                joystickDefault = !joystickDefault;
                applyJoystickPreference(true);
                savePrefs();
                buildUI();
            });
            swJoy.x = 18;
            swJoy.y = 114;
            cOpt.addChild(swJoy);

            var sw1:Sprite = makeSwitchRow("Skip 9s Match Countdown", "Enter match rooms immediately", skipCountdown, 336, function():void {
                syncUrlInput();
                skipCountdown = !skipCountdown;
                savePrefs();
                buildUI();
            });
            sw1.x = 18;
            sw1.y = 172;
            cOpt.addChild(sw1);

            var sw2:Sprite = makeSwitchRow("Unlock Benchmark Arena", "Auto-run 7-stage benchmark in Test Room", enableBenchmark, 336, function():void {
                syncUrlInput();
                enableBenchmark = !enableBenchmark;
                savePrefs();
                buildUI();
            });
            sw2.x = 18;
            sw2.y = 230;
            cOpt.addChild(sw2);

            // ===== STATUS LINE + PRIMARY LAUNCH CTA =====
            statusLine = makeLabel(
                notice || (cached ? "Includes URL redirect, shop, carousel, pickups & audio fixes." : "Step 1: Select your pocket-fleet1-5-7.apk above."),
                11, M3Theme.ON_SURFACE_VARIANT, false, 372, TextFormatAlign.CENTER, 20, 706, 32
            );
            app.addChild(statusLine);

            var launchBtn:Sprite = makeButton(
                cached ? "LAUNCH GAME" : "SELECT APK TO START",
                372, 58, M3Theme.PRIMARY, M3Theme.ON_PRIMARY, 0,
                cached ? onLaunchClick : onBrowseApk
            );
            launchBtn.x = 20;
            launchBtn.y = 746;
            app.addChild(launchBtn);

            app.addChild(makeLabel(
                "Zero game files bundled · Patched locally on-device",
                10, M3Theme.ON_SURFACE_VARIANT, false, 372, TextFormatAlign.CENTER, 20, 816
            ));
        }

        private function onBrowseApk(e:MouseEvent):void {
            syncUrlInput();
            savePrefs();
            if (statusLine) statusLine.text = "Opening Android file picker...";
            var destPath:String = getCacheFile().nativePath;

            if (nativePicker && nativePicker.isSupported) {
                var started:Boolean = nativePicker.pickGameApk(
                    destPath,
                    function(bytesWritten:String):void {
                        var mb:String = (Number(bytesWritten) / (1024 * 1024)).toFixed(1);
                        buildUI("Imported pocketfleet.swf (" + mb + " MB). Tap LAUNCH!");
                    },
                    function():void {
                        if (statusLine) statusLine.text = "File selection cancelled.";
                    },
                    function(errMsg:String):void {
                        buildUI("Import failed: " + errMsg);
                    }
                );
                if (started) return;
            }

            try {
                browseFile = File.documentsDirectory;
                browseFile.addEventListener(Event.SELECT, onFileSelected);
                browseFile.addEventListener(Event.CANCEL, function(ev:Event):void {
                    if (statusLine) statusLine.text = "File selection cancelled.";
                });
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

                    buildUI("Imported pocketfleet.swf (" + (swf.length / (1024 * 1024)).toFixed(1) + " MB). Tap LAUNCH!");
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

        private function onPingServer(e:MouseEvent):void {
            syncUrlInput();
            if (serverUrl == "") return;
            rememberUrl(serverUrl);
            savePrefs();
            pingState = "checking";
            pingMessage = "Checking " + serverUrl + "/health ...";
            buildUI();

            var loader:URLLoader = new URLLoader();
            loader.addEventListener(Event.COMPLETE, function(ev:Event):void {
                pingState = "ok";
                try {
                    var res:Object = JSON.parse(String(loader.data));
                    var ver:String = res.version ? ("v" + res.version) : "OK";
                    var cnt:int = int(res.running_servers || 0);
                    pingMessage = "● Online (" + ver + ")  ·  " + cnt + " match server" + (cnt == 1 ? "" : "s");
                } catch (pe:Error) {
                    pingMessage = "● Server reachable (HTTP 200)";
                }
                buildUI();
            });
            loader.addEventListener(IOErrorEvent.IO_ERROR, function(ev:IOErrorEvent):void {
                pingState = "err";
                pingMessage = "✕ Unreachable — check IP, port & firewall";
                buildUI();
            });
            loader.addEventListener(SecurityErrorEvent.SECURITY_ERROR, function(ev:SecurityErrorEvent):void {
                pingState = "err";
                pingMessage = "✕ Security error";
                buildUI();
            });
            try {
                loader.load(new URLRequest(serverUrl + "/health"));
            } catch (err:Error) {
                pingState = "err";
                pingMessage = "✕ Invalid URL";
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

            var dlg:Sprite = drawRoundRect(364, 320, 24, M3Theme.SURFACE_HIGH, M3Theme.PRIMARY, 1);
            dlg.scaleX = dlg.scaleY = scale;
            dlg.x = Math.round((sw - 364 * scale) * 0.5);
            dlg.y = Math.round((sh - 320 * scale) * 0.5);
            scrim.addChild(dlg);

            dlg.addChild(makeLabel("Launching Fleet Command...", 18, M3Theme.PRIMARY, true, 324, TextFormatAlign.LEFT, 20, 18));
            var logBox:Sprite = drawRoundRect(324, 240, 14, M3Theme.SURFACE_LOW);
            logBox.x = 20;
            logBox.y = 56;
            dlg.addChild(logBox);

            patchLogText = makeLabel("Reading cached stock SWF...\n", 11, M3Theme.ON_SURFACE, false, 300, TextFormatAlign.LEFT, 12, 10, 220);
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
                buildUI("Please enter a Server URL first.");
                return;
            }
            rememberUrl(serverUrl);
            savePrefs();
            applyJoystickPreference(false);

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
                    if (patchLogText) patchLogText.appendText("✓ Patched in " + dt + "ms — Launching...");

                    setTimeout(function():void {
                        startPatchedSwf(patched);
                    }, 160);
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

            var doLoad:Function = function():void {
                stage.scaleMode = StageScaleMode.SHOW_ALL;
                stage.align = "";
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
            };
            setTimeout(doLoad, 220);
        }

        // ===== M3 Vector Helpers =====
        private function drawRoundRect(w:Number, h:Number, r:Number, fillCol:uint, strokeCol:uint = 0, strokeAlpha:Number = 0):Sprite {
            var sp:Sprite = new Sprite();
            if (strokeAlpha > 0) sp.graphics.lineStyle(1, strokeCol, strokeAlpha);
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
            var tf:TextField = makeLabel(label, h >= 50 ? 15 : 12, fg, true, w - 10, TextFormatAlign.CENTER, 5, 0);
            tf.y = Math.round((h - tf.textHeight) * 0.5) - 2;
            sp.addChild(tf);
            sp.addEventListener(MouseEvent.MOUSE_UP, onClick);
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
            row.addEventListener(MouseEvent.MOUSE_UP, function(ev:MouseEvent):void { onToggle(); });
            return row;
        }
    }
}
