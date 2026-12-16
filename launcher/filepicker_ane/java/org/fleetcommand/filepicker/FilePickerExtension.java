package org.fleetcommand.filepicker;

import com.adobe.fre.FREContext;
import com.adobe.fre.FREExtension;

public class FilePickerExtension implements FREExtension {
    @Override
    public void initialize() {}

    @Override
    public FREContext createContext(String extId) {
        return new FilePickerContext();
    }

    @Override
    public void dispose() {}
}
