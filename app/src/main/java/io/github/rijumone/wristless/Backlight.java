package io.github.rijumone.wristless;

import android.content.Context;
import android.content.SharedPreferences;

/**
 * An LCD face's backlight, one setting per face, shared by all its widgets: Auto (lit while the phone is in dark
 * mode), On or Off. Only World Time has one so far.
 *
 * <p>For Auto the face hands the launcher both looks, with RemoteViews' day and night variants (LcdFace.showLcd), and
 * the launcher shows the one for its own dark mode, also after the mode changes, without the app.
 */
final class Backlight {

    enum Mode { AUTO, ON, OFF }

    private static final String PREFS = "backlight";

    private Backlight() {
    }

    /** Whether the face has a backlight setting. */
    static boolean has(Face face) {
        return face == Face.WORLD;
    }

    static Mode get(Context context, Face face) {
        if (!has(face)) {
            return Mode.OFF;
        }
        try {
            return Mode.valueOf(prefs(context).getString(face.name(), Mode.AUTO.name()));
        } catch (IllegalArgumentException e) {
            return Mode.AUTO;
        }
    }

    static void set(Context context, Face face, Mode mode) {
        prefs(context).edit().putString(face.name(), mode.name()).apply();
    }

    private static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }
}
