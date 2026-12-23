package io.github.rijumone.wristless;

import android.content.Context;
import android.graphics.Paint;
import android.widget.RemoteViews;

/**
 * Builds the Roman face for a given dial size. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the 400-unit viewport of tools/gen_roman.py (centre at 0, y down),
 * measured from the reference photo, and converted to dp for the dial size. The case is taller
 * than it is wide and sits inside the square.
 */
public final class RomanFace {

    private static final float VIEWPORT = 400f;
    /** The cap image spans this many units (gen_roman.py: cap extent x 2). */
    private static final float CAP_UNITS = 22f;

    private static final FaceText.Line[] LINES = {
            new FaceText.Line(R.id.text_brand, R.font.archivo_expanded_bold, DialTexts.ROMAN_BRAND,
                    -45f, 90f, -53.75f, 10f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_upper, R.font.tinos_bold, DialTexts.ROMAN_WR,
                    -36f, 72f, 45.9f, 7.86f, Paint.Align.CENTER),
            // The two small words in the box at the bottom of the minute track.
            new FaceText.Line(R.id.text_left6, R.font.archivo_semibold, DialTexts.ROMAN_LEFT6,
                    -23.7f, 23.1f, 111.7f, 3.2f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_right6, R.font.archivo_semibold, DialTexts.ROMAN_RIGHT6,
                    0.6f, 23.1f, 111.7f, 3.2f, Paint.Align.CENTER),
    };

    private RomanFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "roman", RomanArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_roman);
        float u = dialDp / VIEWPORT;  // dp per viewport unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        int dialPx = FaceText.px(dialDp, density);
        AnalogFace.showCentred(views, R.id.dial,
                AnalogFace.renderDial(context, RomanArt.LAYERS, colors, dialPx), dialDp);
        AnalogFace.tintHands(views, RomanArt.HANDS, colors);
        AnalogFace.setTimeZone(views, RomanArt.HANDS, Zones.forViews(context, Face.ROMAN));
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.roman_cap,
                colors.get("seconds"), FaceText.px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        return views;
    }
}
