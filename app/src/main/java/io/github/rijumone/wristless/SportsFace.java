package io.github.rijumone.wristless;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BlendMode;
import android.graphics.BlendModeColorFilter;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.drawable.Drawable;
import android.view.View;
import android.widget.RemoteViews;

import java.time.DateTimeException;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.ArrayList;
import java.util.List;

/**
 * Builds the 5Sports face for a given dial size. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the 400-unit viewport of tools/gen_sports.py (centre at 0, y
 * down), measured from the reference photo, and converted to dp for the dial size.
 *
 * <p>The GMT hand turns once a day. An AnalogClock's hands can't, so it is a still image drawn
 * here at its angle, under the other hands, and redrawn every few minutes (SportsWidgetProvider).
 */
public final class SportsFace {

    private static final float VIEWPORT = 400f;
    private static final int DATE_INK = 0xFF1A1A1C;

    /** Date aperture centre and size (gen_sports.py: DATE_CX, APERTURE_W/H). */
    private static final float DATE_CX = 92f;
    private static final float DATE_APERTURE_W = 37f;
    private static final float DATE_APERTURE_H = 27f;
    private static final float DATE_CAP_SHARE = 0.62f;
    /** Spans of the GMT hand, seconds hand and seconds cap images (gen_sports.py: their extents x 2). */
    private static final float GMT_UNITS = 236f;
    private static final float SECOND_UNITS = 232f;
    private static final float CAP_UNITS = 14f;
    /** The sweeping hand's picture is this much larger than shown, so turning it doesn't blur the needle. */
    private static final float SWEEP_DETAIL = 2f;

    /** The GMT hand and the cap as grey drawables (gen_sports.py), bottom to top, with their sections. */
    private static final int[] GMT_DRAWABLES = {R.drawable.sports_gmt_gmt, R.drawable.sports_gmt_lume};
    private static final String[] GMT_SECTIONS = {"gmt", "lume"};
    private static final int[] CAP_DRAWABLES = {R.drawable.sports_cap_seconds, R.drawable.sports_cap_gmt};
    private static final String[] CAP_SECTIONS = {"seconds", "gmt"};

    private static final String PREFS = "sports_settings";
    private static final String KEY_GMT_ZONE = "gmt_zone";
    private static final String KEY_SWEEP = "sweep";
    /** The GMT hand's default zone; an empty setting means the phone's own time zone. */
    static final String DEFAULT_GMT_ZONE = "UTC";

    private static final FaceText.Line[] PRINT_LINES = {
            new FaceText.Line(R.id.text_brand, R.font.tinos_bold, DialTexts.SPORTS_BRAND,
                    -45f, 90f, -47f, 8.4f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_upper, R.font.pinyon_script, DialTexts.SPORTS_AUTO,
                    -40f, 80f, 38f, 11f, Paint.Align.CENTER),
    };
    private static final FaceText.Line[] GMT_LINES = {
            new FaceText.Line(R.id.text_lower, R.font.tinos_regular, DialTexts.SPORTS_GMT,
                    -30f, 60f, 51.3f, 7.6f, Paint.Align.CENTER),
    };

    private SportsFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "sports", SportsArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_sports);
        float u = dialDp / VIEWPORT;  // dp per viewport unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        AnalogFace.showCentred(views, R.id.dial,
                AnalogFace.renderDial(context, SportsArt.LAYERS, colors, FaceText.px(dialDp, density)), dialDp);
        AnalogFace.tintHands(views, SportsArt.HANDS, colors);
        showSweep(context, views, colors, FaceText.px(SWEEP_DETAIL * SECOND_UNITS * u, density));
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, render(context, colors, FaceText.px(capDp, density), 0f,
                CAP_DRAWABLES, CAP_SECTIONS), capDp);
        drawGmt(context, views, dialDp, colors);

        FaceText.drawLines(context, views, PRINT_LINES, colors.get("dial_print"), u, density);
        FaceText.drawLines(context, views, GMT_LINES, colors.get("gmt"), u, density);
        FaceText.drawDate(context, views, R.id.date, R.font.archivo_semibold, DATE_INK, DATE_CX,
                DATE_APERTURE_W, DATE_APERTURE_H, DATE_CAP_SHARE, u, density);
        return views;
    }

    /** Swaps the ticking seconds hand for the sweeping one, or back, as the user chose. */
    private static void showSweep(Context context, RemoteViews views, FaceColors colors, int sizePx) {
        boolean sweep = sweepSetting(context);
        List<AnalogFace.HandPart> parts = new ArrayList<>();
        for (AnalogFace.HandPart part : SportsArt.HANDS) {
            if (part.hand == AnalogFace.SECOND) {
                parts.add(part);
                views.setViewVisibility(part.viewId, sweep ? View.GONE : View.VISIBLE);
            }
        }
        views.removeAllViews(R.id.sweep);
        if (sweep) {
            int[] drawables = parts.stream().mapToInt(part -> part.drawable).toArray();
            String[] sections = parts.stream().map(part -> part.section).toArray(String[]::new);
            views.addView(R.id.sweep, SweepHand.build(
                    render(context, colors, sizePx, 0f, drawables, sections), SECOND_UNITS / VIEWPORT));
        }
    }

    /** Draws the GMT hand at the current time in its zone: on its own, for the regular redraws. */
    static void drawGmt(Context context, RemoteViews views, float dialDp, FaceColors colors) {
        float sizeDp = GMT_UNITS * dialDp / VIEWPORT;
        int sizePx = FaceText.px(sizeDp, context.getResources().getDisplayMetrics().density);
        AnalogFace.showCentred(views, R.id.gmt, render(context, colors, sizePx, gmtAngle(context),
                GMT_DRAWABLES, GMT_SECTIONS), sizeDp);
    }

    /** Degrees clockwise from 24 at the top: one turn a day. */
    static float gmtAngle(Context context) {
        ZonedDateTime now = ZonedDateTime.now(gmtZone(context));
        float minutes = now.getHour() * 60 + now.getMinute() + now.getSecond() / 60f;
        return minutes / (24 * 60) * 360f;
    }

    static ZoneId gmtZone(Context context) {
        String id = gmtZoneSetting(context);
        if (id.isEmpty()) {
            return ZoneId.systemDefault();
        }
        try {
            return ZoneId.of(id);
        } catch (DateTimeException e) {
            return ZoneId.of(DEFAULT_GMT_ZONE);
        }
    }

    /** The zone id the user chose for the GMT hand, or "" for the phone's own time zone. */
    static String gmtZoneSetting(Context context) {
        return prefs(context).getString(KEY_GMT_ZONE, DEFAULT_GMT_ZONE);
    }

    static void setGmtZone(Context context, String id) {
        prefs(context).edit().putString(KEY_GMT_ZONE, id).apply();
    }

    /** Whether the seconds hand sweeps; off by default, as it costs some battery. */
    static boolean sweepSetting(Context context) {
        return SweepHand.isSupported() && prefs(context).getBoolean(KEY_SWEEP, false);
    }

    static void setSweep(Context context, boolean sweep) {
        prefs(context).edit().putBoolean(KEY_SWEEP, sweep).apply();
    }

    private static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    /** Grey drawables, each tinted with its section's colour, stacked and turned by degrees. */
    private static Bitmap render(Context context, FaceColors colors, int sizePx, float degrees,
                                 int[] drawables, String[] sections) {
        Bitmap bitmap = Bitmap.createBitmap(sizePx, sizePx, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.rotate(degrees, sizePx / 2f, sizePx / 2f);
        for (int i = 0; i < drawables.length; i++) {
            Drawable d = context.getDrawable(drawables[i]).mutate();
            d.setBounds(0, 0, sizePx, sizePx);
            d.setColorFilter(new BlendModeColorFilter(AnalogFace.resolve(colors, sections[i]), BlendMode.MODULATE));
            d.draw(canvas);
        }
        return bitmap;
    }
}
