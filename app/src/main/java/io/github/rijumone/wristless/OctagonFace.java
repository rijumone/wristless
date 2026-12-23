package io.github.rijumone.wristless;

import android.content.Context;
import android.graphics.Paint;
import android.widget.RemoteViews;

/**
 * Builds the Octagon face for a given dial size. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the 400-unit viewport of tools/gen_octagon.py (centre at 0, y
 * down), measured from the reference photo, and converted to dp for the dial size.
 */
public final class OctagonFace {

    private static final float VIEWPORT = 400f;
    private static final int DATE_INK = 0xFF1C1C1E;

    /** Date aperture centre and size (gen_octagon.py: DATE_CX, APERTURE_W/H). */
    private static final float DATE_CX = 94.5f;
    private static final float DATE_APERTURE_W = 23.5f;
    private static final float DATE_APERTURE_H = 20f;
    private static final float DATE_CAP_SHARE = 0.6f;
    /** The seconds cap image spans this many units (gen_octagon.py: cap extent x 2). */
    private static final float CAP_UNITS = 12f;

    private static final FaceText.Line[] LINES = {
            new FaceText.Line(R.id.text_brand, R.font.archivo_expanded_bold, DialTexts.OCTAGON_BRAND,
                    -45f, 90f, -60f, 9f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_upper, R.font.archivo_semibold, DialTexts.OCTAGON_WR,
                    -42f, 84f, 54.2f, 6.85f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_lower, R.font.archivo_semibold, DialTexts.OCTAGON_DEPTH,
                    -30f, 60f, 66.4f, 7.6f, Paint.Align.CENTER),
            // Beside the 6: right-aligned on the left, left-aligned on the right.
            new FaceText.Line(R.id.text_left6, R.font.archivo_semibold, DialTexts.OCTAGON_LEFT6,
                    -42f, 24f, 110.6f, 3.2f, Paint.Align.RIGHT),
            new FaceText.Line(R.id.text_right6, R.font.archivo_semibold, DialTexts.OCTAGON_RIGHT6,
                    20.8f, 24f, 110.6f, 3.2f, Paint.Align.LEFT),
    };

    private OctagonFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "octagon", OctagonArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_octagon);
        float u = dialDp / VIEWPORT;  // dp per viewport unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        int dialPx = FaceText.px(dialDp, density);
        AnalogFace.showCentred(views, R.id.dial,
                AnalogFace.renderDial(context, OctagonArt.LAYERS, colors, dialPx), dialDp);
        AnalogFace.tintHands(views, OctagonArt.HANDS, colors);
        AnalogFace.setTimeZone(views, OctagonArt.HANDS, Zones.forViews(context, Face.OCTAGON));
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.octagon_cap,
                colors.get("seconds"), FaceText.px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        FaceText.drawDate(context, Zones.of(context, Face.OCTAGON), views, R.id.date, R.font.archivo_semibold, DATE_INK, DATE_CX,
                DATE_APERTURE_W, DATE_APERTURE_H, DATE_CAP_SHARE, u, density);
        return views;
    }
}
