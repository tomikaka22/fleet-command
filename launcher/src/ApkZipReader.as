package {
    import flash.utils.ByteArray;
    import flash.utils.Endian;

    /**
     * Minimal, zero-dependency ZIP reader for extracting assets/pocketfleet.swf
     * directly from a user-supplied pocket-fleet1-5-7.apk on-device.
     */
    public class ApkZipReader {
        private static const SIG_EOCD:uint = 0x06054b50;
        private static const SIG_CEN:uint  = 0x02014b50;
        private static const SIG_LOC:uint  = 0x04034b50;

        /**
         * Returns raw pocketfleet.swf ByteArray from either a raw SWF or an APK/ZIP.
         * Throws an Error with a user-friendly message if not found or invalid.
         */
        public static function extractGameSwf(input:ByteArray):ByteArray {
            if (input == null || input.length < 32) {
                throw new Error("Selected file is empty or too small.");
            }
            // Allow selecting pocketfleet.swf directly as well
            if (isSwfHeader(input)) {
                var direct:ByteArray = new ByteArray();
                direct.writeBytes(input, 0, input.length);
                direct.position = 0;
                return direct;
            }

            input.endian = Endian.LITTLE_ENDIAN;
            var eocdPos:int = findEocd(input);
            if (eocdPos < 0) {
                throw new Error("File is neither a valid APK (ZIP) nor a Pocket Fleet SWF.");
            }

            input.position = eocdPos + 10;
            var totalEntries:uint = input.readUnsignedShort();
            var cdSize:uint = input.readUnsignedInt();
            var cdOffset:uint = input.readUnsignedInt();

            var pos:uint = cdOffset;
            var endPos:uint = cdOffset + cdSize;
            var bestOffset:int = -1;
            var bestMethod:uint = 0;
            var bestCompSize:uint = 0;
            var bestUncompSize:uint = 0;

            for (var i:uint = 0; i < totalEntries && pos + 46 <= endPos && pos + 46 <= input.length; i++) {
                input.position = pos;
                var sig:uint = input.readUnsignedInt();
                if (sig != SIG_CEN) {
                    break;
                }
                input.position = pos + 10;
                var method:uint = input.readUnsignedShort();
                input.position = pos + 20;
                var compSize:uint = input.readUnsignedInt();
                var uncompSize:uint = input.readUnsignedInt();
                var nameLen:uint = input.readUnsignedShort();
                var extraLen:uint = input.readUnsignedShort();
                var commentLen:uint = input.readUnsignedShort();
                input.position = pos + 42;
                var localHdrOffset:uint = input.readUnsignedInt();

                input.position = pos + 46;
                var name:String = input.readUTFBytes(nameLen);
                var lower:String = name.toLowerCase();

                if (lower == "assets/pocketfleet.swf" || lower.indexOf("pocketfleet.swf") >= 0) {
                    bestOffset = int(localHdrOffset);
                    bestMethod = method;
                    bestCompSize = compSize;
                    bestUncompSize = uncompSize;
                    if (lower == "assets/pocketfleet.swf") {
                        break;
                    }
                }
                pos += 46 + nameLen + extraLen + commentLen;
            }

            if (bestOffset < 0) {
                throw new Error("Could not find assets/pocketfleet.swf inside this APK.");
            }

            input.position = bestOffset;
            if (input.readUnsignedInt() != SIG_LOC) {
                throw new Error("Corrupt ZIP local file header.");
            }
            input.position = bestOffset + 26;
            var lNameLen:uint = input.readUnsignedShort();
            var lExtraLen:uint = input.readUnsignedShort();
            var dataOffset:uint = bestOffset + 30 + lNameLen + lExtraLen;

            if (dataOffset + bestCompSize > input.length) {
                throw new Error("Truncated APK archive.");
            }

            var out:ByteArray = new ByteArray();
            out.writeBytes(input, dataOffset, bestCompSize);
            out.position = 0;

            if (bestMethod == 8) {
                out.inflate();
                out.position = 0;
            } else if (bestMethod != 0) {
                throw new Error("Unsupported ZIP compression method: " + bestMethod);
            }

            if (!isSwfHeader(out)) {
                throw new Error("Extracted pocketfleet.swf does not have a valid CWS/FWS header.");
            }
            return out;
        }

        private static function isSwfHeader(b:ByteArray):Boolean {
            if (b.length < 8) return false;
            var b0:uint = b[0];
            var b1:uint = b[1];
            var b2:uint = b[2];
            return (b0 == 0x43 || b0 == 0x46) && b1 == 0x57 && b2 == 0x53; // 'CWS' or 'FWS'
        }

        private static function findEocd(b:ByteArray):int {
            var maxSearch:int = Math.min(b.length, 65557);
            var start:int = b.length - 22;
            var limit:int = b.length - maxSearch;
            for (var p:int = start; p >= limit; p--) {
                if (b[p] == 0x50 && b[p + 1] == 0x4b && b[p + 2] == 0x05 && b[p + 3] == 0x06) {
                    return p;
                }
            }
            return -1;
        }
    }
}
