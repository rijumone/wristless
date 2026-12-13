package io.github.rijumone.wristless;

import android.content.Context;
import android.content.SharedPreferences;

/** The colours a user chose for one face, shared by every widget of that face. */
final class FaceColors {

    private final SharedPreferences prefs;
    private final AnalogFace.Section[] sections;

    FaceColors(Context context, String face, AnalogFace.Section[] sections) {
        this.prefs = context.getSharedPreferences(face + "_colors", Context.MODE_PRIVATE);
        this.sections = sections;
    }

    int get(String key) {
        return prefs.getInt(key, defaultOf(key));
    }

    int defaultOf(String key) {
        for (AnalogFace.Section s : sections) {
            if (s.key.equals(key)) {
                return s.defaultColor;
            }
        }
        throw new IllegalArgumentException(key);
    }

    void set(String key, int color) {
        prefs.edit().putInt(key, color | 0xFF000000).apply();
    }

    void reset() {
        prefs.edit().clear().apply();
    }

    AnalogFace.Section[] sections() {
        return sections;
    }
}
