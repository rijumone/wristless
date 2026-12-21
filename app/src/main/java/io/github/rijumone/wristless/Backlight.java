package io.github.rijumone.wristless;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.drawable.Icon;
import android.widget.RemoteViews;

/**
 * An LCD face's backlight, one setting per face, shared by all its widgets: Auto (lit while the phone is in dark
 * mode), On or Off.
 *
 * <p>For Auto the face hands the launcher both looks, with RemoteViews' day and night variants, and the launcher shows
 * the one for its own dark mode, also after the mode changes, without the app. The helpers below set a view either
 * way.
 */
final class Backlight {

    enum Mode { AUTO, ON, OFF }

    /** A picture drawn unlit or lit. */
    interface Picture {
        Bitmap draw(boolean lit);
    }

    private static final String PREFS = "backlight";

    private Backlight() {
    }

    /** Whether the face has a backlight setting. */
    static boolean has(Face face) {
        switch (face) {
            case WORLD:
            case DATABANK:
            case RETRO:
            case RETRO_BLACK:
                return true;
            default:
                return false;
        }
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

    // --- Setting views ------------------------------------------------------------------------------

    /** An ImageView's bitmap. */
    static void setBitmap(RemoteViews views, Mode mode, int id, Picture picture) {
        if (mode == Mode.AUTO) {
            views.setIcon(id, "setImageIcon", Icon.createWithBitmap(picture.draw(false)), Icon.createWithBitmap(picture.draw(true)));
        } else {
            views.setImageViewBitmap(id, picture.draw(mode == Mode.ON));
        }
    }

    /** A drawable resource, set with a view's method that takes an Icon, such as setImageIcon or setSecondHand. */
    static void setDrawable(Context context, RemoteViews views, Mode mode, int id, String method, int unlit, int lit) {
        if (mode == Mode.AUTO) {
            views.setIcon(id, method, Icon.createWithResource(context, unlit), Icon.createWithResource(context, lit));
        } else {
            views.setIcon(id, method, Icon.createWithResource(context, mode == Mode.ON ? lit : unlit));
        }
    }

    /** A colour set with a view's method that takes one, such as setTextColor. */
    static void setColor(RemoteViews views, Mode mode, int id, String method, int unlit, int lit) {
        if (mode == Mode.AUTO) {
            views.setColorInt(id, method, unlit, lit);
        } else {
            views.setInt(id, method, mode == Mode.ON ? lit : unlit);
        }
    }

    /** A tint set with a view's method that takes a ColorStateList, such as an AnalogClock's hand tints. */
    static void setTint(RemoteViews views, Mode mode, int id, String method, int unlit, int lit) {
        if (mode == Mode.AUTO) {
            views.setColorStateList(id, method, ColorStateList.valueOf(unlit), ColorStateList.valueOf(lit));
        } else {
            views.setColorStateList(id, method, ColorStateList.valueOf(mode == Mode.ON ? lit : unlit));
        }
    }
}
