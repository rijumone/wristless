package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.SunsetGeometry.*;

import android.content.Context;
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
 * <p>The watch is an automatic, so its seconds hand sweeps wherever Android can show that. The day and
 * date are redrawn at midnight.
 */
public final class SunsetFace {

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
        AnalogFace.setTimeZone(views, SunsetArt.HANDS, Zones.forViews(context, Face.SUNSET));
        AnalogFace.showSweep(context, views, SunsetArt.HANDS, colors, SweepHand.isSupported(),
                FaceText.px(AnalogFace.SWEEP_DETAIL * SECOND_UNITS * u, density), SECOND_UNITS / VIEW);
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.sunset_cap,
                colors.get("hands"), FaceText.px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        LocalDate today = LocalDate.now(Zones.of(context, Face.SUNSET));
        // The watch's day disc is in English.
        String day = today.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.ENGLISH).toUpperCase(Locale.ENGLISH);
        FaceText.drawWindow(context, views, R.id.day, R.font.archivo_semibold, WINDOW_INK, day,
                DAY_X, DAY_W, WINDOW_H, WINDOW_CAP, DAY_SQUEEZE, u, density);
        FaceText.drawWindow(context, views, R.id.date, R.font.archivo_semibold, WINDOW_INK,
                Integer.toString(today.getDayOfMonth()), DATE_X, DATE_W, WINDOW_H, WINDOW_CAP, DATE_SQUEEZE, u, density);
        return views;
    }
}
