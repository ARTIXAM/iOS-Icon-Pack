package com.artixam.iosiconpack;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

public class MainActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        TextView text = new TextView(this);
        text.setPadding(32, 48, 32, 32);
        text.setText("ARTIXAM iOS Icon Pack\n\nApply this pack from your launcher's icon settings.\n\nOriginal PNG files are used without cropping, masking, resizing, redrawing, or extra rounding.");
        setContentView(text);
    }
}
