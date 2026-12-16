package org.fleetcommand.filepicker;

import android.app.Activity;
import android.content.Intent;
import com.adobe.fre.FREContext;
import com.adobe.fre.FREFunction;
import com.adobe.fre.FREObject;
import java.util.HashMap;
import java.util.Map;

public class FilePickerContext extends FREContext {
    private static volatile FilePickerContext sActive;

    public FilePickerContext() {
        sActive = this;
    }

    public static void emit(String code, String level) {
        FilePickerContext ctx = sActive;
        if (ctx != null) {
            try {
                ctx.dispatchStatusEventAsync(code, level != null ? level : "");
            } catch (Throwable ignored) {}
        }
    }

    @Override
    public Map<String, FREFunction> getFunctions() {
        Map<String, FREFunction> map = new HashMap<>();
        map.put("pickApk", new FREFunction() {
            @Override
            public FREObject call(FREContext ctx, FREObject[] args) {
                sActive = FilePickerContext.this;
                try {
                    String destPath = (args != null && args.length > 0 && args[0] != null)
                        ? args[0].getAsString()
                        : "";
                    Activity act = ctx.getActivity();
                    if (act == null) {
                        emit("PICK_ERROR", "No active Android Activity.");
                        return null;
                    }
                    Intent intent = new Intent(act, PickerActivity.class);
                    intent.putExtra(PickerActivity.EXTRA_DEST_PATH, destPath);
                    act.startActivity(intent);
                } catch (Throwable t) {
                    emit("PICK_ERROR", t.getClass().getSimpleName() + ": " + t.getMessage());
                }
                return null;
            }
        });
        return map;
    }

    @Override
    public void dispose() {
        if (sActive == this) {
            sActive = null;
        }
    }
}
