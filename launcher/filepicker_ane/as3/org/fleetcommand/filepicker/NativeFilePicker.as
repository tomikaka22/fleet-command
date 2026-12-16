package org.fleetcommand.filepicker {
    import flash.events.EventDispatcher;
    import flash.events.StatusEvent;
    import flash.external.ExtensionContext;

    /**
     * Native Android Storage Access Framework (ACTION_OPEN_DOCUMENT) file picker ANE.
     * Streams assets/pocketfleet.swf straight from the user's selected APK (or raw SWF)
     * into the destination path with zero storage permissions required on Android 10-16.
     */
    public class NativeFilePicker extends EventDispatcher {
        public static const EVT_IMPORTED:String  = "SWF_IMPORTED";
        public static const EVT_CANCELLED:String = "PICK_CANCELLED";
        public static const EVT_ERROR:String     = "PICK_ERROR";

        private var ctx:ExtensionContext;
        private var onDone:Function;
        private var onCancel:Function;
        private var onErr:Function;

        public function NativeFilePicker() {
            super();
            try {
                ctx = ExtensionContext.createExtensionContext("org.fleetcommand.filepicker", "");
                if (ctx) {
                    ctx.addEventListener(StatusEvent.STATUS, onStatus);
                }
            } catch (err:Error) {
                ctx = null;
            }
        }

        public function get isSupported():Boolean {
            return ctx != null;
        }

        public function pickGameApk(destSwfPath:String, doneCb:Function, cancelCb:Function, errCb:Function):Boolean {
            if (!ctx) return false;
            onDone = doneCb;
            onCancel = cancelCb;
            onErr = errCb;
            try {
                ctx.call("pickApk", destSwfPath);
                return true;
            } catch (err:Error) {
                if (errCb != null) errCb(err.message);
                return false;
            }
        }

        private function onStatus(e:StatusEvent):void {
            if (e.code == EVT_IMPORTED) {
                if (onDone != null) onDone(e.level);
            } else if (e.code == EVT_CANCELLED) {
                if (onCancel != null) onCancel();
            } else if (e.code == EVT_ERROR) {
                if (onErr != null) onErr(e.level);
            }
        }
    }
}
