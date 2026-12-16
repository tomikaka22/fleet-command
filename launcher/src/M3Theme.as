package {
    /**
     * Material You (M3) Dynamic Color palettes matching the Pocket Fleet Admin WebUI.
     */
    public class M3Theme {
        public static const SEEDS:Array = ["teal", "indigo", "violet", "amber"];

        public var id:String;
        public var label:String;
        public var swatch:uint;
        public var bg:uint;
        public var surfaceContainerLow:uint;
        public var surfaceContainer:uint;
        public var surfaceContainerHigh:uint;
        public var primary:uint;
        public var onPrimary:uint;
        public var primaryContainer:uint;
        public var onPrimaryContainer:uint;
        public var secondaryContainer:uint;
        public var onSecondaryContainer:uint;
        public var onSurface:uint;
        public var onSurfaceVariant:uint;
        public var outline:uint;
        public var outlineVariant:uint;
        public var error:uint;
        public var errorContainer:uint;
        public var success:uint;
        public var successContainer:uint;

        public static function getTheme(seed:String):M3Theme {
            var t:M3Theme = new M3Theme();
            t.error = 0xffb4ab;
            t.errorContainer = 0x5c1a16;
            t.success = 0x4ade80;
            t.successContainer = 0x163826;

            if (seed == "indigo") {
                t.id = "indigo";
                t.label = "Nebula Indigo";
                t.swatch = 0xb5c4ff;
                t.bg = 0x11131a;
                t.surfaceContainerLow = 0x191c24;
                t.surfaceContainer = 0x1e212b;
                t.surfaceContainerHigh = 0x282c38;
                t.primary = 0xb5c4ff;
                t.onPrimary = 0x182b63;
                t.primaryContainer = 0x32447c;
                t.onPrimaryContainer = 0xdce1ff;
                t.secondaryContainer = 0x3b4156;
                t.onSecondaryContainer = 0xdde1f9;
                t.onSurface = 0xe2e2eb;
                t.onSurfaceVariant = 0xc2c6d4;
                t.outline = 0x8c909f;
                t.outlineVariant = 0x434654;
            } else if (seed == "violet") {
                t.id = "violet";
                t.label = "Aerie Violet";
                t.swatch = 0xd8b9ff;
                t.bg = 0x141218;
                t.surfaceContainerLow = 0x1c1a22;
                t.surfaceContainer = 0x221f28;
                t.surfaceContainerHigh = 0x2c2933;
                t.primary = 0xd8b9ff;
                t.onPrimary = 0x3f1b6d;
                t.primaryContainer = 0x573486;
                t.onPrimaryContainer = 0xeedcFF;
                t.secondaryContainer = 0x493f56;
                t.onSecondaryContainer = 0xeadcf9;
                t.onSurface = 0xe6e1e9;
                t.onSurfaceVariant = 0xcbc4d0;
                t.outline = 0x958f9b;
                t.outlineVariant = 0x494550;
            } else if (seed == "amber") {
                t.id = "amber";
                t.label = "Solar Amber";
                t.swatch = 0xf5bf5a;
                t.bg = 0x16130e;
                t.surfaceContainerLow = 0x1f1b15;
                t.surfaceContainer = 0x252019;
                t.surfaceContainerHigh = 0x302a22;
                t.primary = 0xf5bf5a;
                t.onPrimary = 0x422c00;
                t.primaryContainer = 0x5f4100;
                t.onPrimaryContainer = 0xffdfa8;
                t.secondaryContainer = 0x52452f;
                t.onSecondaryContainer = 0xf3e0c2;
                t.onSurface = 0xeae1d5;
                t.onSurfaceVariant = 0xd0c5b4;
                t.outline = 0x998f80;
                t.outlineVariant = 0x4d463a;
            } else {
                t.id = "teal";
                t.label = "Orbital Teal";
                t.swatch = 0x6fd7d0;
                t.bg = 0x0e1514;
                t.surfaceContainerLow = 0x161d1c;
                t.surfaceContainer = 0x1b2322;
                t.surfaceContainerHigh = 0x252d2c;
                t.primary = 0x6fd7d0;
                t.onPrimary = 0x003734;
                t.primaryContainer = 0x00504b;
                t.onPrimaryContainer = 0x95f4ec;
                t.secondaryContainer = 0x324b49;
                t.onSecondaryContainer = 0xcde8e5;
                t.onSurface = 0xdee4e2;
                t.onSurfaceVariant = 0xbfc9c7;
                t.outline = 0x899391;
                t.outlineVariant = 0x3f4947;
            }
            return t;
        }
    }
}
