package io.github.rijumone.wristless;

import android.content.Context;
import android.graphics.Paint;
import android.widget.RemoteViews;

/**
 * Builds the Diver face for a given dial diameter. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the units of tools/gen_diver.py (centre at 0, y down), measured from
 * the reference photo, and converted to dp for the dial size. The case is 398 units across; the
 * drawables show more, so that the crown fits with the dial in the middle.
 *
 * <p>Dial text and the date are drawn into bitmaps by FaceText, since the launcher can't load
 * the app's fonts.
 */
public final class DiverFace {

    private static final float VIEWPORT = 472f;
    private static final int DATE_INK = 0xFF1A1A1A;

    /** Date aperture centre and size (gen_diver.py: DATE_CX, DATE_W/H minus rim and band). */
    private static final float DATE_CX = 90f;
    private static final float DATE_APERTURE_W = 35.4f - 2 * (1.6f + 4f);
    private static final float DATE_APERTURE_H = 27f - 2 * (1.6f + 4f);
    /** Digit height as a share of the aperture height, from the reference photo. */
    private static final float DATE_CAP_SHARE = 0.66f;

    private static final FaceText.Line[] LINES = {
            new FaceText.Line(R.id.text_brand, R.font.archivo_expanded_bold, DialTexts.DIVER_BRAND,
                    -65f, 130f, -62f, 10.5f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_lower, R.font.tinos_bold, DialTexts.DIVER_LOWER,
                    -60f, 120f, 63f, 8.7f, Paint.Align.CENTER),
            // Beside the 6 baton: right-aligned on the left, left-aligned on the right.
            new FaceText.Line(R.id.text_left6, R.font.archivo_expanded_semibold, DialTexts.DIVER_LEFT6,
                    -36.2f, 24f, 125.5f, 4f, Paint.Align.RIGHT),
            new FaceText.Line(R.id.text_right6, R.font.archivo_expanded_semibold, DialTexts.DIVER_RIGHT6,
                    12.2f, 24f, 125.5f, 4f, Paint.Align.LEFT),
    };

    private DiverFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "diver", DiverArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_diver);
        float u = dialDp / VIEWPORT;  // dp per viewport unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);
        int print = colors.get("dial_print");

        // Dial in the chosen colours; hands tinted to match; the seconds cap on top.
        int dialPx = px(dialDp, density);
        AnalogFace.showCentred(views, R.id.dial, AnalogFace.renderDial(context, DiverArt.LAYERS, colors, dialPx), dialDp);
        AnalogFace.tintHands(views, DiverArt.HANDS, colors);
        AnalogFace.setTimeZone(views, DiverArt.HANDS, Zones.forViews(context, Face.DIVER));
        float capDp = 16f * u;
        AnalogFace.showCentred(views, R.id.cap,
                AnalogFace.renderTinted(context, R.drawable.diver_cap, colors.get("hands"), px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, print, u, density);
        FaceText.drawDate(context, Zones.of(context, Face.DIVER), views, R.id.date, R.font.michroma, DATE_INK, DATE_CX,
                DATE_APERTURE_W, DATE_APERTURE_H, DATE_CAP_SHARE, u, density);
        return views;
    }

    private static int px(float dp, float density) {
        return FaceText.px(dp, density);
    }
}
