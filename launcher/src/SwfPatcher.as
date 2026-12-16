package {
    import flash.utils.ByteArray;
    import flash.utils.Endian;

    /**
     * Pure ActionScript 3 in-memory SWF + DoABC binary patcher for Pocket Fleet 1.5.7.
     * Mirrors build64/patch_swf_url.py 1:1 so mobile users can switch servers, FPS,
     * and archival mode locally on-device with zero PC or APK rebuild required.
     */
    public class SwfPatcher {
        public static function patch(
            stockSwf:ByteArray,
            baseUrl:String,
            fps:int = 120,
            archival:Boolean = false,
            skipCountdown:Boolean = true
        ):ByteArray {
            if (stockSwf == null || stockSwf.length < 32) {
                throw new Error("Invalid stock SWF buffer.");
            }
            if (archival) {
                fps = 23;
                skipCountdown = false;
            }
            if (fps < 1) fps = 23;
            if (fps > 120) fps = 120;

            var cleanUrl:String = baseUrl.replace(/^\s+|\s+$/g, "");
            while (cleanUrl.length > 0 && cleanUrl.charAt(cleanUrl.length - 1) == "/") {
                cleanUrl = cleanUrl.substr(0, cleanUrl.length - 1);
            }
            if (cleanUrl.indexOf("://") < 0) {
                cleanUrl = "http://" + cleanUrl;
            }

            var replacements:Object = {};
            replacements["http://pocketfleet.odcaf.com/xml2/pocketfleet_lobby.xml"] = cleanUrl + "/xml2/pocketfleet_lobby.xml";
            replacements["http://pocketfleet.odcaf.com/wordfilter.json"] = cleanUrl + "/wordfilter.json";
            replacements["http://pocketfleet.odcaf.com/wordfilter.json?v="] = cleanUrl + "/wordfilter.json?v=";
            replacements["http://pocket.motherfleet.com/"] = cleanUrl + "/";
            replacements["http://pocket.motherfleet.com"] = cleanUrl;

            var isCompressed:Boolean = (stockSwf[0] == 0x43 && stockSwf[1] == 0x57 && stockSwf[2] == 0x53);
            var isRaw:Boolean = (stockSwf[0] == 0x46 && stockSwf[1] == 0x57 && stockSwf[2] == 0x53);
            if (!isCompressed && !isRaw) {
                throw new Error("Unsupported SWF signature (expected CWS or FWS).");
            }

            var version:uint = stockSwf[3];
            var body:ByteArray = new ByteArray();
            body.endian = Endian.LITTLE_ENDIAN;
            body.writeBytes(stockSwf, 8, stockSwf.length - 8);
            if (isCompressed) {
                body.uncompress();
            }
            body.position = 0;

            var nbits:uint = body[0] >> 3;
            var rectBytes:uint = uint((5 + 4 * nbits + 7) / 8);
            var headerEnd:uint = rectBytes + 4;

            // Update SWF header frameRate (8.8 little-endian)
            body[rectBytes] = 0;
            body[rectBytes + 1] = fps;

            var outBody:ByteArray = new ByteArray();
            outBody.endian = Endian.LITTLE_ENDIAN;
            outBody.writeBytes(body, 0, headerEnd);

            var pos:uint = headerEnd;
            var patchedUrls:int = 0;

            while (pos < body.length) {
                var tagStart:uint = pos;
                body.position = pos;
                var cl:uint = body.readUnsignedShort();
                pos += 2;
                var code:uint = cl >> 6;
                var len:uint = cl & 0x3F;
                if (len == 0x3F) {
                    len = body.readUnsignedInt();
                    pos += 4;
                }
                var dataStart:uint = pos;
                pos += len;

                if (code == 82) { // DoABC
                    var nul:uint = dataStart + 4;
                    while (nul < pos && body[nul] != 0) {
                        nul++;
                    }
                    var abcStart:uint = nul + 1;
                    var abc:ByteArray = new ByteArray();
                    abc.endian = Endian.LITTLE_ENDIAN;
                    abc.writeBytes(body, abcStart, pos - abcStart);

                    var strRes:Object = patchAbcStrings(abc, replacements);
                    abc = strRes.abc as ByteArray;
                    patchedUrls += int(strRes.count);

                    if (!archival) {
                        patchHighFps(abc, fps);
                        patchPickups(abc);
                        patchSlingshot(abc, 10, 42);
                    }
                    if (skipCountdown) {
                        patchEnterMatchDelay(abc);
                    }
                    patchShop(abc);
                    patchSelectionMenu(abc);
                    patchBackgroundAudio(abc);
                    patchBenchmark(abc);

                    var headerLen:uint = abcStart - dataStart;
                    var newTagLen:uint = headerLen + abc.length;
                    outBody.writeShort((code << 6) | 0x3F);
                    outBody.writeUnsignedInt(newTagLen);
                    outBody.writeBytes(body, dataStart, headerLen);
                    outBody.writeBytes(abc, 0, abc.length);
                } else {
                    outBody.writeBytes(body, tagStart, pos - tagStart);
                }

                if (code == 0) {
                    break;
                }
            }

            if (patchedUrls < 5) {
                throw new Error("Expected 5 Pocket Fleet server URLs in SWF, patched " + patchedUrls + ". Is this Pocket Fleet 1.5.7?");
            }

            // Return uncompressed FWS for instant Loader.loadBytes() (skips slow zlib re-compress on mobile!)
            var finalSwf:ByteArray = new ByteArray();
            finalSwf.endian = Endian.LITTLE_ENDIAN;
            finalSwf.writeByte(0x46); // 'F'
            finalSwf.writeByte(0x57); // 'W'
            finalSwf.writeByte(0x53); // 'S'
            finalSwf.writeByte(version);
            finalSwf.writeUnsignedInt(8 + outBody.length);
            finalSwf.writeBytes(outBody, 0, outBody.length);
            finalSwf.position = 0;
            return finalSwf;
        }

        private static function readU30(buf:ByteArray):uint {
            var res:uint = 0;
            var shift:uint = 0;
            while (true) {
                var b:uint = buf.readUnsignedByte();
                res |= (b & 0x7F) << shift;
                if ((b & 0x80) == 0) return res;
                shift += 7;
            }
            return res;
        }

        private static function writeU30(out:ByteArray, val:uint):void {
            while (true) {
                var b:uint = val & 0x7F;
                val >>>= 7;
                if (val != 0) {
                    out.writeByte(b | 0x80);
                } else {
                    out.writeByte(b);
                    return;
                }
            }
        }

        private static function patchAbcStrings(abc:ByteArray, replacements:Object):Object {
            abc.position = 4; // minor + major version
            var n:uint = readU30(abc);
            var i:uint;
            for (i = 1; i < n; i++) readU30(abc); // ints
            n = readU30(abc);
            for (i = 1; i < n; i++) readU30(abc); // uints
            n = readU30(abc);
            if (n > 1) abc.position += (n - 1) * 8; // doubles

            var strStart:uint = abc.position;
            n = readU30(abc);

            var newPool:ByteArray = new ByteArray();
            writeU30(newPool, n);
            var replaced:int = 0;
            var utfTmp:ByteArray = new ByteArray();

            for (i = 1; i < n; i++) {
                var slen:uint = readU30(abc);
                var sPos:uint = abc.position;
                var s:String = abc.readUTFBytes(slen);
                if (replacements.hasOwnProperty(s)) {
                    var repStr:String = replacements[s];
                    utfTmp.length = 0;
                    utfTmp.position = 0;
                    utfTmp.writeUTFBytes(repStr);
                    writeU30(newPool, utfTmp.length);
                    newPool.writeBytes(utfTmp, 0, utfTmp.length);
                    replaced++;
                } else {
                    writeU30(newPool, slen);
                    if (slen > 0) {
                        newPool.writeBytes(abc, sPos, slen);
                    }
                }
            }

            var strEnd:uint = abc.position;
            var out:ByteArray = new ByteArray();
            out.endian = Endian.LITTLE_ENDIAN;
            out.writeBytes(abc, 0, strStart);
            out.writeBytes(newPool, 0, newPool.length);
            out.writeBytes(abc, strEnd, abc.length - strEnd);
            return { abc: out, count: replaced };
        }

        private static function hexToBytes(hex:String):ByteArray {
            var b:ByteArray = new ByteArray();
            for (var i:int = 0; i < hex.length; i += 2) {
                b.writeByte(parseInt(hex.substr(i, 2), 16));
            }
            return b;
        }

        private static function padBytes(b:ByteArray, targetLen:int, fillByte:uint = 0x02):ByteArray {
            while (b.length < targetLen) {
                b.writeByte(fillByte);
            }
            return b;
        }

        private static function replaceExact(abc:ByteArray, oldPat:ByteArray, newPat:ByteArray, label:String):void {
            if (oldPat.length != newPat.length) {
                throw new Error("Patch length mismatch for " + label);
            }
            var plen:int = oldPat.length;
            var limit:int = abc.length - plen;
            var b0:uint = oldPat[0];
            var b1:uint = oldPat[1];
            var b2:uint = oldPat[2];
            var b3:uint = oldPat[3];
            var found:int = -1;

            for (var i:int = 0; i <= limit; i++) {
                if (abc[i] == b0 && abc[i + 1] == b1 && abc[i + 2] == b2 && abc[i + 3] == b3) {
                    var ok:Boolean = true;
                    for (var j:int = 4; j < plen; j++) {
                        if (abc[i + j] != oldPat[j]) {
                            ok = false;
                            break;
                        }
                    }
                    if (ok) {
                        found = i;
                        break;
                    }
                }
            }
            if (found < 0) {
                throw new Error("Pattern not found for patch: " + label);
            }
            for (var k:int = 0; k < plen; k++) {
                abc[found + k] = newPat[k];
            }
        }

        private static function patchHighFps(abc:ByteArray, fps:int):void {
            if (fps <= 23) return;
            replaceExact(abc,
                hexToBytes("d066dc302f140c7f0100d02f1468dc30"),
                hexToBytes("d066dc302f1b0c7f0100d02f1b68dc30"),
                "time_based_clamp"
            );
            var inertia:int = Math.min(120, Math.max(14, Math.round(14 * fps / 23)));
            var newIn:ByteArray = hexToBytes("d066bc0aa124");
            newIn.writeByte(inertia);
            newIn.writeBytes(hexToBytes("a2756304"));
            replaceExact(abc, hexToBytes("d066bc0aa1240ea2756304"), newIn, "inertia_divisor");
        }

        private static function patchPickups(abc:ByteArray):void {
            replaceExact(abc, hexToBytes("d0245068b23cd2124bedff"), hexToBytes("d0247d68b23cd2124bedff"), "pickup_catch_dist");
            replaceExact(abc, hexToBytes("d025904e68da2bd212330600"), hexToBytes("d025807d68da2bd212330600"), "pickup_timeout");
            replaceExact(abc, hexToBytes("d025e80768d712d212d10200"), hexToBytes("d025800168d712d212d10200"), "pickup_pause");

            var oldBp:ByteArray = hexToBytes(
                "d02c8e0cd066e616a02cb70ba066ca262400af2a120a000029d066f01c66e12f27ab12bb0000" +
                "d02c8e0cd066e616a02cb20fa066ca262c0114a5000065016c0166ef062400ab2a1221000029" +
                "65016c0166b12e5dc42f46c42f005dfb3dd066da2bd066d712a146fb3d01a0ad12710000d0d0" +
                "d066e61646f13d0166b82fd0d066e61646f13d0166d51265016c0166922566b82f65016c0166" +
                "922566d512d066b23c46ce120512380000d02c8e0cd066e616a02cb20fa065016c01669a1761" +
                "ca26d02c8b19d066e616a02cb827a0d02c8e0cd066e616a02cb20fa066ca26a068f32e"
            );
            var newBp:ByteArray = hexToBytes(
                "d02c8e0cd066e616a02cb70ba066ca262400af12ca0000" +
                "65016c0166ef06240014bd0000" +
                "d0d0d066e61646f13d0166b82fd0d066e61646f13d0166d51265016c0166922566b82f65016c0166922566d51225870146ce120512850000" +
                "65016c01d066e61661ef06" +
                "65016c015dc42f46c42f005dfb3d25882746fb3d01a061c637" +
                "d02c8b19d066e616a02cb827a065016c01669a17a068f32e"
            );
            padBytes(newBp, 225, 0x02);
            replaceExact(abc, oldBp, newBp, "run_bonus_packs");
        }

        private static function patchSlingshot(abc:ByteArray, launchMin:int, launchMaxAdd:int):void {
            var newMin:ByteArray = hexToBytes("d024");
            newMin.writeByte(launchMin);
            newMin.writeBytes(hexToBytes("68d30cd212af0a00"));
            replaceExact(abc, hexToBytes("d0240868d30cd212af0a00"), newMin, "slingshot_min");

            var newAdd:ByteArray = hexToBytes("d024");
            newAdd.writeByte(launchMaxAdd);
            newAdd.writeBytes(hexToBytes("68c43cd112850800"));
            replaceExact(abc, hexToBytes("d0240c68c43cd112850800"), newAdd, "slingshot_max_add");
        }

        private static function patchEnterMatchDelay(abc:ByteArray):void {
            replaceExact(abc, hexToBytes("d025a84668cf0c"), hexToBytes("d024010268cf0c"), "enter_match_delay");
        }

        private static function patchShop(abc:ByteArray):void {
            var newOpen:ByteArray = hexToBytes("09");
            padBytes(newOpen, 14, 0x02);
            newOpen.writeBytes(hexToBytes("d212d7ffff"));
            replaceExact(abc, hexToBytes("09d02c1a66ca2666fe162761e12fd212d7ffff"), newOpen, "shop_open");

            replaceExact(abc, hexToBytes("d05daa2c5d454a450046aa2c0168952f"), hexToBytes("d00202025d454a45000202020268952f"), "shop_f1");
            replaceExact(abc, hexToBytes("d066883c2400142c0000"), padBytes(new ByteArray(), 10, 0x02), "shop_test_purch");
            replaceExact(abc,
                hexToBytes("60f93466833b2c8b24d1a04fd93d012ceb302cff1e14b60000"),
                hexToBytes("d02ceb302c8b24d1a02ceb302ceb302ceb304ff23105020247"),
                "shop_exec_purch"
            );
            var newCons:ByteArray = hexToBytes("47");
            padBytes(newCons, 10, 0x02);
            replaceExact(abc, hexToBytes("60f93466833b4f912b00"), newCons, "shop_consume");

            var newBuy:ByteArray = hexToBytes("d030d066eb0a2ca80261b43cd066eb0a2761862cd02761862cd02761910647");
            padBytes(newBuy, 43, 0x02);
            replaceExact(abc,
                hexToBytes("d030d066eb0a60ec3066ec3066ec3066ec3066ec3066ec302ca802466f0161b43cd066eb0a2761862c4747"),
                newBuy,
                "shop_buy_btn"
            );
            replaceExact(abc, hexToBytes("5dd30b60fd1a46d30b014f801a00"), padBytes(new ByteArray(), 14, 0x02), "shop_close");
            replaceExact(abc, hexToBytes("d066a916608d3e66a039d0668e224f854502"), hexToBytes("d066a916608d3e66c019d0668e224f854502"), "shop_ret_add");
            replaceExact(abc, hexToBytes("d066a916608d3e66a039d0668e224f880702"), hexToBytes("d066a916608d3e66c019d0668e224f880702"), "shop_ret_rem");
        }

        private static function patchSelectionMenu(abc:ByteArray):void {
            var newOpenSel:ByteArray = hexToBytes("d0668f2e6694112661e12fd0d066ba0d4feb0c01");
            padBytes(newOpenSel, 37, 0x02);
            replaceExact(abc,
                hexToBytes("2ceb302c950bab962a12090000292ceb302cff1eab96120b0000d0668f2e6694112761e12f"),
                newOpenSel,
                "sel_open"
            );
            replaceExact(abc, hexToBytes("621112000000d04fed20004747"), hexToBytes("621112000000d04fb733004747"), "sel_open_end");
            replaceExact(abc, hexToBytes("d0668f2e669d0366b82fa12403a3a061b82f"), hexToBytes("d0668f2e669d0366b82fa12401a3a061b82f"), "sel_run");

            var oldSlide:ByteArray = hexToBytes(
                "d03028d628d7d066c42566cf2375d6d02cc820d0668f2e66b938a066ca2675d7" +
                "5dfb3dd346fb3d015dfb3dd146fb3d01a02400b02a1214000029" +
                "5dfb3dd346fb3d015dfb3dd146fb3d01a0d2ad12490000" +
                "d066c425d366ca2666fd1824014fd63501" +
                "d02cc820d0668f2e66b938a05dfb3dd346fb3d015dfb3dd146fb3d01a061ca26" +
                "5d06d0668f2e66b9384606012ceb1e14050000d04f9d2c004747"
            );
            var newSlide:ByteArray = hexToBytes(
                "d03028d628d7d066c42566cf2375d6d02cc820d0668f2e66b938a066ca2675d7" +
                "d3d1a02400b02a1206000029d3d1a0d2ad12600000" +
                "d066c425d366ca2666fd1824014fd63501d3d1a075d7" +
                "d02cc820d0668f2e66b938a0d361ca26" +
                "d0668f2e669d03d3d0669029a29061b82f" +
                "d066c425d366ca2666fd1824024fd63501" +
                "5d06d0668f2e66b9384606012ceb1e14050000d04f9d2c0047"
            );
            padBytes(newSlide, 155, 0x02);
            newSlide.writeByte(0x47);
            replaceExact(abc, oldSlide, newSlide, "sel_slide");

            replaceExact(abc, hexToBytes("60ce22d246d42c01240a0c090000"), hexToBytes("60ce22d246d42c01241e0c090000"), "sel_tap_thr");
            var newCloseSel:ByteArray = hexToBytes("d0d06681154feb0c01");
            padBytes(newCloseSel, 14, 0x02);
            replaceExact(abc, hexToBytes("d04fad3e00d112040000d00800d4"), newCloseSel, "sel_close");
        }

        private static function patchBackgroundAudio(abc:ByteArray):void {
            var oldDeact:ByteArray = hexToBytes(
                "d0302ceb302ceb3014370000d066ae192614200000d066eb3c4fa00600d212130000d20802d609" +
                "d04fb40b00d212120000d00800d4d026689227d312e7ffffd20802d647d31200000047"
            );
            var newDeact:ByteArray = hexToBytes(
                "d030d066ae192614080000d066eb3c4fa00600d026689227d04fb40b0060bf225dd41e24004ad41e0161ca3f47"
            );
            padBytes(newDeact, 73, 0x02);
            newDeact.writeByte(0x47);
            replaceExact(abc, oldDeact, newDeact, "audio_deact");

            var oldAct:ByteArray = hexToBytes(
                "d0302ceb302ceb3014460000d066eb3c4fde1100d3122b0000d00800d409d04ffd0200d312040000" +
                "d00800d4609e3a66d80360f43b66ce2461da12d312120000d20802d6d02668ae19d212cfffffd00800d447d21200000047"
            );
            var newAct:ByteArray = hexToBytes(
                "d030d066eb3c4fde1100d02668ae19d02768922760bf225dd41e24014ad41e0161ca3fd04ffd0200609e3a66d80360f43b66ce2461da1247"
            );
            padBytes(newAct, 88, 0x02);
            newAct.writeByte(0x47);
            replaceExact(abc, oldAct, newAct, "audio_act");
        }

        private static function patchBenchmark(abc:ByteArray):void {
            var oldBench:ByteArray = hexToBytes(
                "d030d066d7312614570000d02c8e0cd066e616a02c851ba0240061ca26d02400688f22" +
                "d066f90666e12f2614250000d066f9062761e12fd212180000d20802d609" +
                "d02f0c2588274fbd1f02d212120000d00800d4d04fb90a00d112e2ffffd00800d447d11200000047"
            );
            var newBench:ByteArray = hexToBytes(
                "d030d066c7432464144f0000d02668d7312c8e0cd066e616a0d5d0d12c851ba0240061ca26" +
                "d0d12cb92fa025e20961ca26d0d12cba2fa025e20961ca26d02400688f22d066f9062761e12f" +
                "d04fb90a00d02f1425c4134fbd1f0247d02768d73147"
            );
            padBytes(newBench, 104, 0x02);
            newBench.writeByte(0x47);
            replaceExact(abc, oldBench, newBench, "benchmark_enter");

            replaceExact(abc,
                hexToBytes("620412040000d10801d5d04f920900"),
                hexToBytes("d02768d7310202020202d04f920900"),
                "benchmark_leave"
            );
        }
    }
}
