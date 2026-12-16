package {
    import flash.desktop.NativeApplication;
    import flash.desktop.SystemIdleMode;
    import flash.display.Loader;
    import flash.display.MovieClip;
    import flash.display.Shape;
    import flash.display.Sprite;
    import flash.display.StageAlign;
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

    [SWF(width="800", height="480", backgroundColor="#0e1514", frameRate="60")]
    public class PocketFleetLauncher extends MovieClip {
        private static const CACHE_FILENAME:String = "stock_pocketfleet.swf";
        private static const PREFS_NAME:String = "pf_m3_launcher_v1";

        private var prefs:SharedObject;
        private var theme:M3Theme;
        private var serverUrl:String = "http://127.0.0.1:8480";
        private var recentUrls:Array = ["http://127.0.0.1:8480"];
        private var selectedFps:int = 120;
        private var archivalMode:Boolean = false;
        private var skipCountdown:Boolean = true;

        private var uiRoot:Sprite;
        private var urlInput:TextField;
        private var statusText:TextField;
        private var pingBadge:Sprite;
        private var pingLabel:TextField;
        private var gameLoader:Loader;
        private var isLaunching:Boolean = false;
        private var browseFile:File;

        public function PocketFleetLauncher() {
            super();
            addEventListener(Event.ADDED_TO_STAGE, onAddedToStage);
        }

        private function onAddedToStage(e:Event):void {
            removeEventListener(Event.ADDED_TO_STAGE, onAddedToStage);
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
                theme = M3Theme.getTheme(d.seed || "teal");
                if (d.serverUrl) serverUrl = String(d.serverUrl);
                if (d.recentUrls is Array && d.recentUrls.length > 0) recentUrls = d.recentUrls;
                if (d.fps) selectedFps = int(d.fps);
                if (d.archival !== undefined) archivalMode = Boolean(d.archival);
                if (d.skipCountdown !== undefined) skipCountdown = Boolean(d.skipCountdown);
            } catch (err:Error) {
                theme = M3Theme.getTheme("teal");
            }
        }

        private function savePrefs():void {
            if (!prefs) return;
            try {
                prefs.data.seed = theme.id;
                prefs.data.serverUrl = serverUrl;
                prefs.data.recentUrls = recentUrls;
                prefs.data.fps = selectedFps;
                prefs.data.archival = archivalMode;
                prefs.data.skipCountdown = skipCountdown;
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

        private function buildUI(statusMsg:String = ""):void {
            if (uiRoot && contains(uiRoot)) {
                removeChild(uiRoot);
            }
            uiRoot = new Sprite();
            addChild(uiRoot);

            var sw:Number = Math.max(640, stage.stageWidth);
            var sh:Number = Math.max(360, stage.stageHeight);
            var s:Number = Math.min(sw / 920, sh / 500);
            if (s < 0.75) s = 0.75;

            // Full-screen M3 surface backdrop
            uiRoot.graphics.beginFill(theme.bg);
            uiRoot.graphics.drawRect(0, 0, sw, sh);
            uiRoot.graphics.endFill();

            // Centered virtual 920x500 canvas scaled cleanly to device resolution
            var canvas:Sprite = new Sprite();
            canvas.scaleX = canvas.scaleY = s;
            canvas.x = Math.round((sw - 920 * s) * 0.5);
            canvas.y = Math.round((sh - 500 * s) * 0.5);
            uiRoot.addChild(canvas);

            // ===== TOP APP BAR =====
            var bar:Sprite = drawRoundRect(920, 62, 0, theme.surfaceContainerLow, 0, 0);
            canvas.addChild(bar);
            var barLine:Shape = new Shape();
            barLine.graphics.beginFill(theme.outlineVariant, 0.5);
            barLine.graphics.drawRect(0, 61, 920, 1);
            barLine.graphics.endFill();
            canvas.addChild(barLine);

            // PF Monogram pill
            var brand:Sprite = drawRoundRect(38, 38, 12, theme.primaryContainer);
            brand.x = 20;
            brand.y = 12;
            brand.addChild(makeLabel("PF", 16, theme.onPrimaryContainer, true, 38, TextFormatAlign.CENTER, 0, 9));
            canvas.addChild(brand);

            canvas.addChild(makeLabel("Pocket Fleet Launcher", 20, theme.onSurface, true, 360, TextFormatAlign.LEFT, 70, 10));
            canvas.addChild(makeLabel("v1.0.0  ·  64-bit arm64-v8a  ·  AGPL-3.0", 11, theme.onSurfaceVariant, false, 360, TextFormatAlign.LEFT, 70, 36));

            // 4 Material You Dynamic Color seed dots
            var seedBar:Sprite = drawRoundRect(130, 34, 17, theme.surfaceContainerHigh);
            seedBar.x = 770;
            seedBar.y = 14;
            canvas.addChild(seedBar);
            for (var si:int = 0; si < M3Theme.SEEDS.length; si++) {
                var sid:String = M3Theme.SEEDS[si];
                var st:M3Theme = M3Theme.getTheme(sid);
                var dot:Sprite = new Sprite();
                if (sid == theme.id) {
                    dot.graphics.lineStyle(2.5, theme.onSurface);
                }
                dot.graphics.beginFill(st.swatch);
                dot.graphics.drawCircle(0, 0, 10);
                dot.graphics.endFill();
                dot.x = 22 + si * 29;
                dot.y = 17;
                dot.buttonMode = true;
                (function(chosenSeed:String):void {
                    dot.addEventListener(MouseEvent.CLICK, function(ev:MouseEvent):void {
                        if (urlInput) serverUrl = urlInput.text;
                        theme = M3Theme.getTheme(chosenSeed);
                        savePrefs();
                        buildUI();
                    });
                })(sid);
                seedBar.addChild(dot);
            }

            // ===== LEFT CARD: GAME SOURCE & LAUNCH =====
            var leftCard:Sprite = drawRoundRect(426, 404, 24, theme.surfaceContainer, theme.outlineVariant, 1);
            leftCard.x = 22;
            leftCard.y = 78;
            canvas.addChild(leftCard);

            leftCard.addChild(makeLabel("1. Game Source", 17, theme.onSurface, true, 380, TextFormatAlign.LEFT, 22, 18));
            leftCard.addChild(makeLabel("Select your legally owned pocket-fleet1-5-7.apk once.\nPatched locally on your phone — zero files uploaded.", 12, theme.onSurfaceVariant, false, 382, TextFormatAlign.LEFT, 22, 44));

            var cached:Boolean = hasCachedSwf();
            var cacheFile:File = getCacheFile();
            var pillBg:uint = cached ? theme.successContainer : theme.primaryContainer;
            var pillFg:uint = cached ? theme.success : theme.onPrimaryContainer;
            var pillTxt:String = cached
                ? ("●  SWF Cached (" + (cacheFile.size / (1024 * 1024)).toFixed(1) + " MB) — Ready to Launch")
                : "○  No APK Imported Yet";
            var statusPill:Sprite = drawRoundRect(382, 36, 12, pillBg);
            statusPill.x = 22;
            statusPill.y = 92;
            statusPill.addChild(makeLabel(pillTxt, 12, pillFg, true, 366, TextFormatAlign.LEFT, 12, 9));
            leftCard.addChild(statusPill);

            var btnPick:Sprite = makeButton(cached ? "Replace APK / SWF" : "Select pocket-fleet1-5-7.apk", cached ? 250 : 382, 44, theme.secondaryContainer, theme.onSecondaryContainer, 0, onBrowseApk);
            btnPick.x = 22;
            btnPick.y = 142;
            leftCard.addChild(btnPick);

            if (cached) {
                var btnClear:Sprite = makeButton("Clear Cache", 120, 44, theme.surfaceContainerLow, theme.error, theme.outlineVariant, onClearCache);
                btnClear.x = 284;
                btnClear.y = 142;
                leftCard.addChild(btnClear);
            }

            // Status / Activity Box
            var logBox:Sprite = drawRoundRect(382, 108, 16, theme.surfaceContainerLow, theme.outlineVariant, 1);
            logBox.x = 22;
            logBox.y = 202;
            leftCard.addChild(logBox);
            logBox.addChild(makeLabel("STATUS", 10, theme.onSurfaceVariant, true, 120, TextFormatAlign.LEFT, 14, 10));
            statusText = makeLabel(
                statusMsg || (cached
                    ? "Ready. Tap LAUNCH to patch & start Pocket Fleet in 64-bit mode."
                    : "Tap 'Select pocket-fleet1-5-7.apk' to import your game file."),
                12, theme.onSurface, false, 354, TextFormatAlign.LEFT, 14, 28, 72
            );
            logBox.addChild(statusText);

            // Primary M3 Filled LAUNCH Button
            var launchBg:uint = cached ? theme.primary : theme.surfaceContainerHigh;
            var launchFg:uint = cached ? theme.onPrimary : theme.onSurfaceVariant;
            var btnLaunch:Sprite = makeButton(
                cached ? "LAUNCH POCKET FLEET" : "IMPORT APK TO LAUNCH",
                382, 56, launchBg, launchFg, 0, onLaunchClick
            );
            btnLaunch.x = 22;
            btnLaunch.y = 328;
            leftCard.addChild(btnLaunch);

            // ===== RIGHT CARD: SERVER & PATCH OPTIONS =====
            var rightCard:Sprite = drawRoundRect(426, 404, 24, theme.surfaceContainer, theme.outlineVariant, 1);
            rightCard.x = 472;
            rightCard.y = 78;
            canvas.addChild(rightCard);

            rightCard.addChild(makeLabel("2. Server & Patch Options", 17, theme.onSurface, true, 380, TextFormatAlign.LEFT, 22, 18));
            rightCard.addChild(makeLabel("Server URL (HTTP API & Lobby)", 12, theme.onSurfaceVariant, true, 260, TextFormatAlign.LEFT, 22, 50));

            // Outlined URL Input Box
            var inpBox:Sprite = drawRoundRect(292, 42, 12, theme.surfaceContainerLow, theme.outline, 1.5);
            inpBox.x = 22;
            inpBox.y = 72;
            rightCard.addChild(inpBox);

            urlInput = new TextField();
            urlInput.type = TextFieldType.INPUT;
            urlInput.defaultTextFormat = new TextFormat("_sans", 14, theme.onSurface, true);
            urlInput.text = serverUrl;
            urlInput.x = 12;
            urlInput.y = 9;
            urlInput.width = 268;
            urlInput.height = 26;
            urlInput.multiline = false;
            inpBox.addChild(urlInput);

            var btnPing:Sprite = makeButton("Ping", 80, 42, theme.secondaryContainer, theme.onSecondaryContainer, 0, onPingServer);
            btnPing.x = 324;
            btnPing.y = 72;
            rightCard.addChild(btnPing);

            // Live Ping Status Pill
            pingBadge = drawRoundRect(382, 28, 10, theme.surfaceContainerLow);
            pingBadge.x = 22;
            pingBadge.y = 122;
            pingLabel = makeLabel("Tap Ping to check server /health status", 11, theme.onSurfaceVariant, false, 362, TextFormatAlign.LEFT, 10, 6);
            pingBadge.addChild(pingLabel);
            rightCard.addChild(pingBadge);

            // Quick Server Preset Chips
            var chipX:Number = 22;
            var quickList:Array = ["http://127.0.0.1:8480"];
            for (var ri:int = 0; ri < recentUrls.length && quickList.length < 3; ri++) {
                if (quickList.indexOf(recentUrls[ri]) < 0) quickList.push(recentUrls[ri]);
            }
            for (var qi:int = 0; qi < quickList.length; qi++) {
                var qUrl:String = String(quickList[qi]);
                var qLbl:String = qUrl == "http://127.0.0.1:8480" ? "USB (127.0.0.1)" : qUrl.replace(/^https?:\/\//, "");
                if (qLbl.length > 20) qLbl = qLbl.substr(0, 19) + "…";
                var cw:Number = Math.min(180, Math.max(106, qLbl.length * 7.5 + 22));
                if (chipX + cw > 406) break;
                var qChip:Sprite = makeButton(qLbl, cw, 28, theme.surfaceContainerHigh, theme.onSurface, theme.outlineVariant, (function(u:String):Function {
                    return function(ev:MouseEvent):void {
                        serverUrl = u;
                        urlInput.text = u;
                        savePrefs();
                    };
                })(qUrl));
                qChip.x = chipX;
                qChip.y = 158;
                rightCard.addChild(qChip);
                chipX += cw + 8;
            }

            // Frame Rate Segmented Control
            rightCard.addChild(makeLabel("Frame Rate", 12, theme.onSurfaceVariant, true, 200, TextFormatAlign.LEFT, 22, 202));
            var fpsOpts:Array = [120, 60, 23];
            var segW:Number = 122;
            for (var fi:int = 0; fi < fpsOpts.length; fi++) {
                var fVal:int = int(fpsOpts[fi]);
                var isAct:Boolean = (!archivalMode && selectedFps == fVal) || (archivalMode && fVal == 23);
                var fLbl:String = fVal == 23 ? "23 FPS (2012)" : (fVal + " FPS");
                var fBtn:Sprite = makeButton(
                    fLbl, segW, 38,
                    isAct ? theme.secondaryContainer : theme.surfaceContainerLow,
                    isAct ? theme.onSecondaryContainer : theme.onSurfaceVariant,
                    isAct ? 0 : theme.outlineVariant,
                    (function(fv:int):Function {
                        return function(ev:MouseEvent):void {
                            serverUrl = urlInput.text;
                            selectedFps = fv;
                            if (fv > 23) archivalMode = false;
                            savePrefs();
                            buildUI();
                        };
                    })(fVal)
                );
                fBtn.x = 22 + fi * (segW + 8);
                fBtn.y = 224;
                rightCard.addChild(fBtn);
            }

            // M3 Switches
            var sw1:Sprite = makeSwitchRow(
                "Skip 9s Match Countdown",
                "Enter match rooms immediately (1ms vs 9000ms)",
                skipCountdown && !archivalMode,
                function():void {
                    serverUrl = urlInput.text;
                    skipCountdown = !skipCountdown;
                    if (skipCountdown) archivalMode = false;
                    savePrefs();
                    buildUI();
                }
            );
            sw1.x = 22;
            sw1.y = 280;
            rightCard.addChild(sw1);

            var sw2:Sprite = makeSwitchRow(
                "2012 Archival Client Mode",
                "Original 23 FPS, pickup radius & launch slingshot",
                archivalMode,
                function():void {
                    serverUrl = urlInput.text;
                    archivalMode = !archivalMode;
                    if (archivalMode) {
                        selectedFps = 23;
                        skipCountdown = false;
                    } else if (selectedFps <= 23) {
                        selectedFps = 120;
                        skipCountdown = true;
                    }
                    savePrefs();
                    buildUI();
                }
            );
            sw2.x = 22;
            sw2.y = 338;
            rightCard.addChild(sw2);
        }

        private function setStatus(msg:String):void {
            if (statusText) statusText.text = msg;
        }

        private function onBrowseApk(e:MouseEvent):void {
            if (urlInput) {
                serverUrl = urlInput.text;
                savePrefs();
            }
            try {
                browseFile = new File();
                browseFile.addEventListener(Event.SELECT, onFileSelected);
                browseFile.addEventListener(Event.CANCEL, function(ev:Event):void {
                    setStatus("File selection cancelled.");
                });
                // Pass no FileFilter so Android 14/15/HyperOS SAF uses */* and never greys out .apk files
                browseFile.browseForOpen("Select pocket-fleet1-5-7.apk");
            } catch (err:Error) {
                setStatus("File picker error: " + err.message);
            }
        }

        private function onFileSelected(e:Event):void {
            setStatus("Reading " + browseFile.name + "...");
            setTimeout(function():void {
                try {
                    var fs:FileStream = new FileStream();
                    fs.open(browseFile, FileMode.READ);
                    var raw:ByteArray = new ByteArray();
                    fs.readBytes(raw, 0, fs.bytesAvailable);
                    fs.close();

                    setStatus("Extracting assets/pocketfleet.swf...");
                    var swf:ByteArray = ApkZipReader.extractGameSwf(raw);

                    var dst:File = getCacheFile();
                    var outFs:FileStream = new FileStream();
                    outFs.open(dst, FileMode.WRITE);
                    outFs.writeBytes(swf, 0, swf.length);
                    outFs.close();

                    buildUI("Imported & cached pocketfleet.swf (" + (swf.length / (1024 * 1024)).toFixed(1) + " MB). Tap LAUNCH!");
                } catch (err:Error) {
                    setStatus("Import failed: " + err.message);
                }
            }, 40);
        }

        private function onClearCache(e:MouseEvent):void {
            try {
                var f:File = getCacheFile();
                if (f.exists) f.deleteFile();
                buildUI("Cleared cached SWF. Select your APK to import again.");
            } catch (err:Error) {
                setStatus("Clear failed: " + err.message);
            }
        }

        private function onPingServer(e:MouseEvent):void {
            serverUrl = urlInput.text.replace(/^\s+|\s+$/g, "");
            while (serverUrl.length > 0 && serverUrl.charAt(serverUrl.length - 1) == "/") {
                serverUrl = serverUrl.substr(0, serverUrl.length - 1);
            }
            if (serverUrl.indexOf("://") < 0) serverUrl = "http://" + serverUrl;
            urlInput.text = serverUrl;
            savePrefs();

            updatePingPill("Checking " + serverUrl + "/health ...", theme.surfaceContainerLow, theme.onSurfaceVariant);
            var loader:URLLoader = new URLLoader();
            loader.addEventListener(Event.COMPLETE, function(ev:Event):void {
                try {
                    var res:Object = JSON.parse(String(loader.data));
                    var ver:String = res.version ? ("v" + res.version) : "OK";
                    var cnt:int = int(res.running_servers || 0);
                    updatePingPill("● Online (" + ver + ")  ·  " + cnt + " match server" + (cnt == 1 ? "" : "s") + " active", theme.successContainer, theme.success);
                } catch (pe:Error) {
                    updatePingPill("● Server reachable (HTTP 200)", theme.successContainer, theme.success);
                }
            });
            loader.addEventListener(IOErrorEvent.IO_ERROR, function(ev:IOErrorEvent):void {
                updatePingPill("✕ Unreachable — check server IP, port & firewall", theme.errorContainer, theme.error);
            });
            loader.addEventListener(SecurityErrorEvent.SECURITY_ERROR, function(ev:SecurityErrorEvent):void {
                updatePingPill("✕ Security error connecting to server", theme.errorContainer, theme.error);
            });
            try {
                loader.load(new URLRequest(serverUrl + "/health"));
            } catch (err:Error) {
                updatePingPill("✕ Invalid URL: " + err.message, theme.errorContainer, theme.error);
            }
        }

        private function updatePingPill(txt:String, bgCol:uint, fgCol:uint):void {
            if (!pingBadge || !pingLabel) return;
            pingBadge.graphics.clear();
            pingBadge.graphics.beginFill(bgCol);
            pingBadge.graphics.drawRoundRect(0, 0, 382, 28, 20, 20);
            pingBadge.graphics.endFill();
            pingLabel.defaultTextFormat = new TextFormat("_sans", 11, fgCol, true);
            pingLabel.text = txt;
        }

        private function onLaunchClick(e:MouseEvent):void {
            if (isLaunching) return;
            if (!hasCachedSwf()) {
                onBrowseApk(e);
                return;
            }
            serverUrl = urlInput.text.replace(/^\s+|\s+$/g, "");
            if (serverUrl == "") {
                setStatus("Please enter a valid Server URL first.");
                return;
            }
            if (recentUrls.indexOf(serverUrl) < 0) {
                recentUrls.unshift(serverUrl);
                if (recentUrls.length > 4) recentUrls.length = 4;
            }
            savePrefs();

            isLaunching = true;
            setStatus("Patching SWF for " + serverUrl + " (" + (archivalMode ? "2012 Archival" : selectedFps + " FPS") + ")...");

            setTimeout(function():void {
                try {
                    var t0:int = getTimer();
                    var fs:FileStream = new FileStream();
                    fs.open(getCacheFile(), FileMode.READ);
                    var stock:ByteArray = new ByteArray();
                    fs.readBytes(stock, 0, fs.bytesAvailable);
                    fs.close();

                    var patched:ByteArray = SwfPatcher.patch(stock, serverUrl, selectedFps, archivalMode, skipCountdown);
                    var dt:int = getTimer() - t0;
                    setStatus("Patched in " + dt + "ms! Starting 64-bit runtime...");

                    setTimeout(function():void {
                        startPatchedSwf(patched);
                    }, 30);
                } catch (err:Error) {
                    isLaunching = false;
                    setStatus("Patch failed: " + err.message);
                }
            }, 40);
        }

        private function startPatchedSwf(swfBytes:ByteArray):void {
            stage.removeEventListener(Event.RESIZE, onStageResize);
            if (uiRoot && contains(uiRoot)) {
                removeChild(uiRoot);
                uiRoot = null;
            }

            // Restore native Pocket Fleet 800x480 stage scaling & target FPS
            stage.color = 0x000000;
            stage.scaleMode = StageScaleMode.SHOW_ALL;
            stage.align = "";
            stage.frameRate = archivalMode ? 23 : selectedFps;
            try {
                NativeApplication.nativeApplication.systemIdleMode = SystemIdleMode.KEEP_AWAKE;
            } catch (err:Error) {}

            gameLoader = new Loader();
            gameLoader.contentLoaderInfo.addEventListener(IOErrorEvent.IO_ERROR, function(ev:IOErrorEvent):void {
                isLaunching = false;
                stage.scaleMode = StageScaleMode.NO_SCALE;
                stage.align = StageAlign.TOP_LEFT;
                stage.addEventListener(Event.RESIZE, onStageResize);
                buildUI("Runtime load error: " + ev.text);
            });
            // Add Loader to this MovieClip BEFORE loadBytes so child stage & parent are valid immediately
            addChild(gameLoader);

            var ctx:LoaderContext = new LoaderContext(false, ApplicationDomain.currentDomain);
            ctx.allowCodeImport = true;
            gameLoader.loadBytes(swfBytes, ctx);
        }

        // ===== Material You (M3) Vector Drawing Helpers =====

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
            var sp:Sprite = drawRoundRect(w, h, h * 0.5, bg, borderCol, borderCol > 0 ? 0.9 : 0);
            sp.buttonMode = true;
            sp.mouseChildren = false;
            var tf:TextField = makeLabel(label, h >= 50 ? 15 : 12, fg, true, w - 12, TextFormatAlign.CENTER, 6, 0);
            tf.y = Math.round((h - tf.textHeight) * 0.5) - 2;
            sp.addChild(tf);
            sp.addEventListener(MouseEvent.CLICK, onClick);
            return sp;
        }

        private function makeSwitchRow(title:String, desc:String, checked:Boolean, onToggle:Function):Sprite {
            var row:Sprite = new Sprite();
            row.buttonMode = true;
            row.graphics.beginFill(0x000000, 0.001);
            row.graphics.drawRect(0, 0, 382, 48);
            row.graphics.endFill();

            row.addChild(makeLabel(title, 13, theme.onSurface, true, 315, TextFormatAlign.LEFT, 0, 4));
            row.addChild(makeLabel(desc, 11, theme.onSurfaceVariant, false, 315, TextFormatAlign.LEFT, 0, 24));

            var track:Sprite = new Sprite();
            track.x = 330;
            track.y = 8;
            if (checked) {
                track.graphics.beginFill(theme.primary);
                track.graphics.drawRoundRect(0, 0, 52, 32, 32, 32);
                track.graphics.endFill();
                track.graphics.beginFill(theme.onPrimary);
                track.graphics.drawCircle(36, 16, 12);
                track.graphics.endFill();
            } else {
                track.graphics.lineStyle(2, theme.outline);
                track.graphics.beginFill(theme.surfaceContainerHigh);
                track.graphics.drawRoundRect(0, 0, 52, 32, 32, 32);
                track.graphics.endFill();
                track.graphics.lineStyle();
                track.graphics.beginFill(theme.outline);
                track.graphics.drawCircle(16, 16, 8);
                track.graphics.endFill();
            }
            row.addChild(track);
            row.addEventListener(MouseEvent.CLICK, function(ev:MouseEvent):void { onToggle(); });
            return row;
        }
    }
}
