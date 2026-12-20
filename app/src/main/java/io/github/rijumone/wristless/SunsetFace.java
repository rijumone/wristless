package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.SunsetGeometry.*;

import android.content.Context;
import android.content.SharedPreferences;
import android.widget.RemoteViews;

import java.time.LocalDate;
import java.time.format.TextStyle;
import java.util.Locale;

/**
 * Builds the Sunset face for a given dial size. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the units of tools/gen_sunset.py (centre at 0, y down), measured from the
 * reference photo, and converted to dp for the dial size (SunsetGeometry). The square the face fills is wider
 * than the bezel, so that the crown fits while the dial stays in the middle.
 *
 * <p>The watch is an automatic, so its seconds hand sweeps wherever Android can show that, unless the
 * user turns it off. The day and date are redrawn at midnight.
 */
public final class SunsetFace {

    private static final String PREFS = "sunset_settings";
    private static final String KEY_SWEEP = "sweep";

    private SunsetFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "sunset", SunsetArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_sunset);
        float u = dialDp / VIEW;  // dp per unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        AnalogFace.showCentred(views, R.id.dial,
                AnalogFace.renderDial(context, SunsetArt.LAYERS, colors, FaceText.px(dialDp, density)), dialDp);
        AnalogFace.tintHands(views, SunsetArt.HANDS, colors);
        AnalogFace.showSweep(context, views, SunsetArt.HANDS, colors, sweepSetting(context),
                FaceText.px(AnalogFace.SWEEP_DETAIL * SECOND_UNITS * u, density), SECOND_UNITS / VIEW);
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.sunset_cap,
                colors.get("hands"), FaceText.px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        LocalDate today = LocalDate.now();
        // The watch's day disc is in English.
        String day = today.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.ENGLISH).toUpperCase(Locale.ENGLISH);
        FaceText.drawWindow(context, views, R.id.day, R.font.archivo_semibold, WINDOW_INK, day,
                DAY_X, DAY_W, WINDOW_H, WINDOW_CAP, DAY_SQUEEZE, u, density);
        FaceText.drawWindow(context, views, R.id.date, R.font.archivo_semibold, WINDOW_INK,
                Integer.toString(today.getDayOfMonth()), DATE_X, DATE_W, WINDOW_H, WINDOW_CAP, DATE_SQUEEZE, u, density);
        return views;
    }

    /** Whether the seconds hand sweeps: on by default, where the phone can show it. */
    static boolean sweepSetting(Context context) {
        return SweepHand.isSupported() && prefs(context).getBoolean(KEY_SWEEP, true);
    }

    static void setSweep(Context context, boolean sweep) {
        prefs(context).edit().putBoolean(KEY_SWEEP, sweep).apply();
    }

    private static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }
}
