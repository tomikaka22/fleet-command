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
    import org.pocketfleet.filepicker.NativeFilePicker;

    [SWF(width="800", height="480", backgroundColor="#13100d", frameRate="60")]
    public class PocketFleetLauncher extends MovieClip {
        private static const CACHE_FILENAME:String = "stock_pocketfleet.swf";
        private static const PREFS_NAME:String = "pf_manager_v1";
        private static const VW:Number = 412;
        private static const VH:Number = 840;

        private var prefs:SharedObject;
        private var serverUrl:String = "http://127.0.0.1:8480";
        private var selectedFps:int = 120;
        private var skipCountdown:Boolean = true;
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
            nativePicker = new NativeFilePicker();
            setupBackgroundAudioGuard();
            buildUI();
        }

        private function loadPrefs():void {
            try {
                prefs = SharedObject.getLocal(PREFS_NAME);
                var d:Object = prefs.data;
                if (d.serverUrl) serverUrl = String(d.serverUrl);
                if (d.fps) selectedFps = int(d.fps);
                if (d.skipCountdown !== undefined) skipCountdown = Boolean(d.skipCountdown);
                if (d.enableBenchmark !== undefined) enableBenchmark = Boolean(d.enableBenchmark);
            } catch (err:Error) {}
        }

        private function savePrefs():void {
            if (!prefs) return;
            try {
                prefs.data.serverUrl = serverUrl;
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
            var logo:Sprite = drawRoundRect(44, 44, 14, M3Theme.PRIMARY_CONTAINER);
            logo.x = 20;
            logo.y = 22;
            logo.addChild(makeLabel("PF", 18, M3Theme.ON_PRIMARY_CONTAINER, true, 44, TextFormatAlign.CENTER, 0, 10));
            app.addChild(logo);

            app.addChild(makeLabel("Pocket Fleet Manager", 21, M3Theme.ON_SURFACE, true, 310, TextFormatAlign.LEFT, 76, 20));
            app.addChild(makeLabel("v1.0.0  ·  64-bit arm64-v8a  ·  AGPL-3.0", 11, M3Theme.ON_SURFACE_VARIANT, false, 310, TextFormatAlign.LEFT, 76, 48));

            var cached:Boolean = hasCachedSwf();
            var cf:File = getCacheFile();

            // ===== CARD 1: STOCK APK =====
            var cApk:Sprite = drawRoundRect(372, 134, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            cApk.x = 20;
            cApk.y = 86;
            app.addChild(cApk);

            cApk.addChild(makeLabel("Game APK", 15, M3Theme.ON_SURFACE, true, 160, TextFormatAlign.LEFT, 18, 16));
            var stBg:uint = cached ? M3Theme.SUCCESS_CONTAINER : M3Theme.PRIMARY_CONTAINER;
            var stFg:uint = cached ? M3Theme.SUCCESS : M3Theme.ON_PRIMARY_CONTAINER;
            var stPill:Sprite = drawRoundRect(160, 26, 13, stBg);
            stPill.x = 194;
            stPill.y = 14;
            stPill.addChild(makeLabel(
                cached ? ("● Cached (" + (cf.size / (1024 * 1024)).toFixed(1) + " MB)") : "○ Not Selected",
                11, stFg, true, 160, TextFormatAlign.CENTER, 0, 5
            ));
            cApk.addChild(stPill);

            cApk.addChild(makeLabel("Select your own pocket-fleet1-5-7.apk once (stays local).", 11, M3Theme.ON_SURFACE_VARIANT, false, 336, TextFormatAlign.LEFT, 18, 46));

            var btnPick:Sprite = makeButton(
                cached ? "Replace APK" : "Select pocket-fleet1-5-7.apk",
                cached ? 216 : 336, 42, M3Theme.SECONDARY_CONTAINER, M3Theme.ON_SECONDARY_CONTAINER, 0, onBrowseApk
            );
            btnPick.x = 18;
            btnPick.y = 74;
            cApk.addChild(btnPick);

            if (cached) {
                var btnClr:Sprite = makeButton("Clear", 110, 42, M3Theme.SURFACE_LOW, M3Theme.ERROR, M3Theme.OUTLINE_VARIANT, onClearCache);
                btnClr.x = 244;
                btnClr.y = 74;
                cApk.addChild(btnClr);
            }

            // ===== CARD 2: SERVER =====
            var cSrv:Sprite = drawRoundRect(372, 148, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            cSrv.x = 20;
            cSrv.y = 236;
            app.addChild(cSrv);

            cSrv.addChild(makeLabel("Server URL", 15, M3Theme.ON_SURFACE, true, 200, TextFormatAlign.LEFT, 18, 16));

            var inpBox:Sprite = drawRoundRect(246, 44, 12, M3Theme.SURFACE_LOW, M3Theme.OUTLINE, 1.5);
            inpBox.x = 18;
            inpBox.y = 48;
            cSrv.addChild(inpBox);

            urlInput = new TextField();
            urlInput.type = TextFieldType.INPUT;
            urlInput.defaultTextFormat = new TextFormat("_sans", 14, M3Theme.ON_SURFACE, true);
            urlInput.text = serverUrl;
            urlInput.x = 12;
            urlInput.y = 10;
            urlInput.width = 222;
            urlInput.height = 26;
            urlInput.multiline = false;
            inpBox.addChild(urlInput);

            var btnPing:Sprite = makeButton("Ping", 80, 44, M3Theme.SECONDARY_CONTAINER, M3Theme.ON_SECONDARY_CONTAINER, 0, onPingServer);
            btnPing.x = 274;
            btnPing.y = 48;
            cSrv.addChild(btnPing);

            var pBg:uint = pingState == "ok" ? M3Theme.SUCCESS_CONTAINER : (pingState == "err" ? M3Theme.ERROR_CONTAINER : M3Theme.SURFACE_LOW);
            var pFg:uint = pingState == "ok" ? M3Theme.SUCCESS : (pingState == "err" ? M3Theme.ERROR : M3Theme.ON_SURFACE_VARIANT);
            var pBar:Sprite = drawRoundRect(336, 30, 10, pBg);
            pBar.x = 18;
            pBar.y = 104;
            pBar.addChild(makeLabel(pingMessage, 11, pFg, true, 316, TextFormatAlign.LEFT, 10, 7));
            cSrv.addChild(pBar);

            // ===== CARD 3: PATCH OPTIONS =====
            var cOpt:Sprite = drawRoundRect(372, 248, 22, M3Theme.SURFACE, M3Theme.OUTLINE_VARIANT, 0.55);
            cOpt.x = 20;
            cOpt.y = 400;
            app.addChild(cOpt);

            cOpt.addChild(makeLabel("Patch Options", 15, M3Theme.ON_SURFACE, true, 200, TextFormatAlign.LEFT, 18, 16));
            cOpt.addChild(makeLabel("Frame Rate", 12, M3Theme.ON_SURFACE_VARIANT, true, 160, TextFormatAlign.LEFT, 18, 46));

            var fpsVals:Array = [120, 60, 23];
            for (var fi:int = 0; fi < fpsVals.length; fi++) {
                var fv:int = int(fpsVals[fi]);
                var isSel:Boolean = (selectedFps == fv);
                var fLbl:String = fv == 23 ? "23 FPS (2012)" : (fv + " FPS");
                var fb:Sprite = makeButton(
                    fLbl, 106, 36,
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
                fb.y = 68;
                cOpt.addChild(fb);
            }

            var sw1:Sprite = makeSwitchRow("Skip 9s Match Countdown", "Enter match rooms immediately", skipCountdown, 336, function():void {
                syncUrlInput();
                skipCountdown = !skipCountdown;
                savePrefs();
                buildUI();
            });
            sw1.x = 18;
            sw1.y = 122;
            cOpt.addChild(sw1);

            var sw2:Sprite = makeSwitchRow("Unlock Benchmark Arena", "Auto-run 7-stage benchmark in Test Room", enableBenchmark, 336, function():void {
                syncUrlInput();
                enableBenchmark = !enableBenchmark;
                savePrefs();
                buildUI();
            });
            sw2.x = 18;
            sw2.y = 182;
            cOpt.addChild(sw2);

            // ===== STATUS LINE + PRIMARY LAUNCH CTA =====
            statusLine = makeLabel(
                notice || (cached ? "Includes URL redirect, shop, carousel, pickups & audio fixes." : "Step 1: Select your pocket-fleet1-5-7.apk above."),
                11, M3Theme.ON_SURFACE_VARIANT, false, 372, TextFormatAlign.CENTER, 20, 672, 34
            );
            app.addChild(statusLine);

            var launchBtn:Sprite = makeButton(
                cached ? "PATCH & LAUNCH" : "SELECT APK TO START",
                372, 58, M3Theme.PRIMARY, M3Theme.ON_PRIMARY, 0,
                cached ? onLaunchClick : onBrowseApk
            );
            launchBtn.x = 20;
            launchBtn.y = 720;
            app.addChild(launchBtn);

            app.addChild(makeLabel(
                "Zero game files bundled · Patched locally on-device",
                10, M3Theme.ON_SURFACE_VARIANT, false, 372, TextFormatAlign.CENTER, 20, 792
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
                        buildUI("Imported pocketfleet.swf (" + mb + " MB). Tap PATCH & LAUNCH!");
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

            // Desktop / fallback path using File.documentsDirectory (non-null path)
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

                    buildUI("Imported pocketfleet.swf (" + (swf.length / (1024 * 1024)).toFixed(1) + " MB). Tap PATCH & LAUNCH!");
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

            dlg.addChild(makeLabel("Patching Pocket Fleet...", 18, M3Theme.PRIMARY, true, 324, TextFormatAlign.LEFT, 20, 18));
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

            // Rotate to landscape first and wait briefly so Android finishes orientation switch
            // before Pocket Fleet initializes on its native 800x480 SHOW_ALL stage.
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
