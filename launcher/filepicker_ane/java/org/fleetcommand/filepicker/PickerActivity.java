package org.fleetcommand.filepicker;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import java.io.BufferedInputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.Locale;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/**
 * Transparent Android SAF activity that launches ACTION_OPEN_DOCUMENT and streams
 * assets/pocketfleet.swf from the user's selected APK (or raw SWF) into app storage.
 */
public class PickerActivity extends Activity {
    public static final String EXTRA_DEST_PATH = "pf_dest_swf_path";
    private static final int REQ_OPEN_DOC = 4401;

    private String destPath;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        destPath = getIntent() != null ? getIntent().getStringExtra(EXTRA_DEST_PATH) : null;
        if (destPath == null || destPath.isEmpty()) {
            destPath = new File(getFilesDir(), "stock_pocketfleet.swf").getAbsolutePath();
        }

        if (savedInstanceState == null) {
            Intent pick = new Intent(Intent.ACTION_OPEN_DOCUMENT);
            pick.addCategory(Intent.CATEGORY_OPENABLE);
            pick.setType("*/*");
            try {
                startActivityForResult(pick, REQ_OPEN_DOC);
            } catch (Throwable t) {
                FilePickerContext.emit("PICK_ERROR", "Cannot open file picker: " + t.getMessage());
                finish();
            }
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != REQ_OPEN_DOC) {
            return;
        }
        if (resultCode != RESULT_OK || data == null || data.getData() == null) {
            FilePickerContext.emit("PICK_CANCELLED", "");
            finish();
            return;
        }

        final Uri uri = data.getData();
        final String target = destPath;
        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    long written = extractSwfFromUri(uri, target);
                    FilePickerContext.emit("SWF_IMPORTED", String.valueOf(written));
                } catch (Throwable t) {
                    FilePickerContext.emit("PICK_ERROR", t.getMessage() != null ? t.getMessage() : t.toString());
                }
            }
        }).start();
        finish();
    }

    private long extractSwfFromUri(Uri uri, String outPath) throws Exception {
        File outFile = new File(outPath);
        File parent = outFile.getParentFile();
        if (parent != null && !parent.exists()) {
            parent.mkdirs();
        }
        File tmpFile = new File(outPath + ".tmp");

        try (InputStream raw = getContentResolver().openInputStream(uri)) {
            if (raw == null) {
                throw new Exception("Unable to open selected file stream.");
            }
            BufferedInputStream bis = new BufferedInputStream(raw, 65536);
            bis.mark(16);
            byte[] magic = new byte[4];
            int n = bis.read(magic);
            bis.reset();
            if (n < 4) {
                throw new Exception("Selected file is empty.");
            }

            // Case 1: User selected pocketfleet.swf directly ('CWS' or 'FWS')
            if ((magic[0] == 'C' || magic[0] == 'F') && magic[1] == 'W' && magic[2] == 'S') {
                long total = copyStream(bis, tmpFile);
                if (!tmpFile.renameTo(outFile)) {
                    throw new Exception("Failed to save SWF to storage.");
                }
                return total;
            }

            // Case 2: User selected pocket-fleet1-5-7.apk (ZIP archive)
            if (magic[0] != 'P' || magic[1] != 'K') {
                throw new Exception("File is neither a valid APK nor a Pocket Fleet SWF.");
            }

            boolean found = false;
            long total = 0;
            try (ZipInputStream zis = new ZipInputStream(bis)) {
                ZipEntry entry;
                while ((entry = zis.getNextEntry()) != null) {
                    String name = entry.getName().toLowerCase(Locale.US);
                    if (name.equals("assets/pocketfleet.swf") || name.endsWith("/pocketfleet.swf") || name.equals("pocketfleet.swf")) {
                        total = copyStream(zis, tmpFile);
                        found = true;
                        break;
                    }
                }
            }
            if (!found || total < 100000) {
                if (tmpFile.exists()) tmpFile.delete();
                throw new Exception("Could not find assets/pocketfleet.swf inside this APK.");
            }
            if (outFile.exists()) outFile.delete();
            if (!tmpFile.renameTo(outFile)) {
                throw new Exception("Failed to save extracted SWF.");
            }
            return total;
        }
    }

    private long copyStream(InputStream in, File dst) throws Exception {
        byte[] buf = new byte[65536];
        long total = 0;
        try (FileOutputStream fos = new FileOutputStream(dst)) {
            int r;
            while ((r = in.read(buf)) != -1) {
                fos.write(buf, 0, r);
                total += r;
            }
            fos.flush();
        }
        return total;
    }
}
