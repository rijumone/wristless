package io.github.rijumone.wristless;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Paint;
import android.widget.RemoteViews;

import java.time.LocalDate;
import java.time.format.TextStyle;
import java.util.Locale;

/**
 * Builds the Reef face for a given dial size. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the units of tools/gen_reef.py (centre at 0, y down), measured from the
 * reference photo, and converted to dp for the dial size. The bezel is 400 units wide; the square the
 * face fills is wider, so that the crown fits while the dial stays in the middle.
 *
 * <p>The watch is an automatic, so its seconds hand sweeps wherever Android can show that, unless the
 * user turns it off.
 */
public final class ReefFace {

    /** gen_reef.py: VIEW. */
    private static final float VIEWPORT = 464f;
    /** Spans of the seconds hand and its cap (gen_reef.py: their extents x 2). */
    private static final float SECOND_UNITS = 2 * 132 * 0.99f;
    private static final float CAP_UNITS = 15f;

    /** The day and date window (gen_reef.py: DAY_CX and on). */
    private static final int WINDOW_INK = 0xFF17181A;
    private static final float DAY_CX = 63.56f;
    private static final float DAY_W = 35.64f;
    private static final float DAY_SQUEEZE = 0.76f;
    private static final float DATE_CX = 95.63f;
    private static final float DATE_W = 22.77f;
    private static final float DATE_SQUEEZE = 1.2f;
    private static final float WINDOW_H = 19.4f;
    private static final float WINDOW_CAP = 12.28f;

    private static final String PREFS = "reef_settings";
    private static final String KEY_SWEEP = "sweep";

    private static final FaceText.Line[] LINES = {
            new FaceText.Line(R.id.text_brand, R.font.archivo_expanded_semibold, DialTexts.REEF_BRAND,
                    -51.48f, 102.96f, -61.38f, 13.27f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_auto, R.font.tinos_bold, DialTexts.REEF_AUTO,
                    -42.57f, 85.14f, 48.31f, 6.93f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_wr, R.font.archivo_semibold, DialTexts.REEF_WR,
                    -43.56f, 87.12f, 57.82f, 5.74f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_depth, R.font.archivo_expanded_bold, DialTexts.REEF_DEPTH,
                    -41.58f, 83.16f, 68.11f, 8.12f, Paint.Align.CENTER),
    };

    private ReefFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "reef", ReefArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_reef);
        float u = dialDp / VIEWPORT;  // dp per unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        AnalogFace.showCentred(views, R.id.dial,
                AnalogFace.renderDial(context, ReefArt.LAYERS, colors, FaceText.px(dialDp, density)), dialDp);
        AnalogFace.tintHands(views, ReefArt.HANDS, colors);
        AnalogFace.showSweep(context, views, ReefArt.HANDS, colors, sweepSetting(context),
                FaceText.px(AnalogFace.SWEEP_DETAIL * SECOND_UNITS * u, density), SECOND_UNITS / VIEWPORT);
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.reef_cap,
                colors.get("seconds"), FaceText.px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        LocalDate today = LocalDate.now();
        // The watch's day disc is in English.
        String day = today.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.ENGLISH).toUpperCase(Locale.ENGLISH);
        FaceText.drawWindow(context, views, R.id.day, R.font.archivo_semibold, WINDOW_INK, day,
                DAY_CX, DAY_W, WINDOW_H, WINDOW_CAP, DAY_SQUEEZE, u, density);
        FaceText.drawWindow(context, views, R.id.date, R.font.michroma, WINDOW_INK, Integer.toString(today.getDayOfMonth()),
                DATE_CX, DATE_W, WINDOW_H, WINDOW_CAP, DATE_SQUEEZE, u, density);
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
