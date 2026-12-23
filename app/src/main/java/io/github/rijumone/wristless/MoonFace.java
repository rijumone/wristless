package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.MoonGeometry.*;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapShader;
import android.graphics.Canvas;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Shader;
import android.util.TypedValue;
import android.widget.RemoteViews;

import java.time.LocalDate;
import java.time.ZoneId;

/**
 * Builds the Moon face, with weekday and date subdials and a moonphase, at a given width. The widget
 * and the in-app preview both use it.
 *
 * <p>Positions are in the units of tools/gen_moon.py, relative to the hands' pivot (y down), which is
 * also the face's middle. The face is taller than wide.
 *
 * <p>The subdials' hands and the moon disc are drawn into the dial. They change once a day, so
 * AnalogWidgetProvider's redraw at midnight keeps them right and no exact alarms are needed.
 */
public final class MoonFace {

    /** The units an AnalogClock's hands are drawn for. */
    private static final float HANDS_UNITS = 400f;
    private static final long DAY_MS = 24 * 60 * 60 * 1000L;

    private static final FaceText.Line[] LINES = {
            new FaceText.Line(R.id.text_brand, R.font.archivo_expanded_bold, DialTexts.MOON_BRAND,
                    -45.6f, 91.2f, -70.4f, 9.86f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_upper, R.font.archivo_semibold, DialTexts.MOON_WR,
                    -42f, 84f, 72.3f, 6.06f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_lower, R.font.archivo_semibold, DialTexts.MOON_DEPTH,
                    -25.5f, 51f, 82.7f, 7.48f, Paint.Align.CENTER),
            // Beside the 6: right-aligned on the left, left-aligned on the right.
            new FaceText.Line(R.id.text_left6, R.font.archivo_expanded_semibold, DialTexts.MOON_LEFT6,
                    -38.3f, 29.2f, 132.1f, 3.14f, Paint.Align.RIGHT),
            new FaceText.Line(R.id.text_right6, R.font.archivo_expanded_semibold, DialTexts.MOON_RIGHT6,
                    9.1f, 29.2f, 132.1f, 3.14f, Paint.Align.LEFT),
    };

    private MoonFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "moon", MoonArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float widthDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_moon);
        float u = widthDp / FACE_W;  // dp per unit
        float heightDp = FACE_H * u;
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);
        ZoneId zone = Zones.of(context, Face.MOON);
        LocalDate today = LocalDate.now(zone);

        Bitmap dial = AnalogFace.renderDial(context, MoonArt.LAYERS, colors,
                FaceText.px(widthDp, density), FaceText.px(heightDp, density));
        Canvas canvas = new Canvas(dial);
        canvas.scale(dial.getWidth() / FACE_W, dial.getHeight() / FACE_H);
        canvas.translate(FACE_W / 2f, FACE_H / 2f);
        float pxPerUnit = dial.getWidth() / FACE_W;
        drawMoon(context, canvas, colors, moonAngle(today, zone), pxPerUnit);
        Bitmap hand = AnalogFace.renderTinted(context, R.drawable.moon_subhand, colors.get("hands"),
                Math.max(1, Math.round(SUBHAND_UNITS * pxPerUnit)));
        drawSubHand(canvas, hand, DAY_X, today.getDayOfWeek().getValue() % 7 * 360f / 7f);  // Sunday at the top
        drawSubHand(canvas, hand, DATE_X, today.getDayOfMonth() * 360f / 31f);
        views.setImageViewBitmap(R.id.dial, dial);
        size(views, R.id.dial, widthDp, heightDp);

        size(views, R.id.hands, HANDS_UNITS * u, HANDS_UNITS * u);
        AnalogFace.tintHands(views, MoonArt.HANDS, colors);
        AnalogFace.setTimeZone(views, MoonArt.HANDS, Zones.forViews(context, Face.MOON));
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.moon_cap,
                colors.get("seconds"), FaceText.px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        return views;
    }

    /**
     * The moon disc's turn for a date, in degrees from full moon at the top: half a turn per lunar
     * month, from -90 (new, the moon behind the left hump) to 90. It counts mean lunar months from a
     * known new moon to noon of that day, so it can be about half a day from the true phase.
     */
    static float moonAngle(LocalDate date, ZoneId zone) {
        long noon = date.atTime(12, 0).atZone(zone).toInstant().toEpochMilli();
        double months = ((double) noon / DAY_MS - NEW_MOON) / LUNAR_MONTH;
        return (float) ((months - Math.floor(months) - 0.5) * 180);
    }

    /** The disc, turned, seen through its window. */
    private static void drawMoon(Context context, Canvas canvas, FaceColors colors, float angle, float pxPerUnit) {
        Bitmap disc = AnalogFace.renderDial(context, DISC, colors, Math.max(1, Math.round(DISC_UNITS * pxPerUnit)));
        BitmapShader shader = new BitmapShader(disc, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP);
        Matrix matrix = new Matrix();
        matrix.setScale(DISC_UNITS / disc.getWidth(), DISC_UNITS / disc.getHeight());
        matrix.postTranslate(-DISC_UNITS / 2f, -DISC_UNITS / 2f);
        matrix.postRotate(angle);
        shader.setLocalMatrix(matrix);
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
        paint.setShader(shader);

        canvas.save();
        canvas.translate(0f, MOON_Y);
        canvas.drawPath(window(), paint);
        canvas.restore();
    }

    /** The window's outline from the disc's centre: the dome, the right hump, the dip and the left hump. */
    private static Path window() {
        float right = degrees(TIP_X, TIP_Y);
        float tip = degrees(TIP_X - HUMP_X, TIP_Y - HUMP_Y);
        float low = degrees(LOW_X - HUMP_X, LOW_Y - HUMP_Y);
        Path path = new Path();
        path.arcTo(-WINDOW_R, -WINDOW_R, WINDOW_R, WINDOW_R, -180f - right, 180f + 2f * right, true);
        path.arcTo(HUMP_X - HUMP_R, HUMP_Y - HUMP_R, HUMP_X + HUMP_R, HUMP_Y + HUMP_R, tip, low - tip, false);
        path.quadTo(0f, LOW_Y + DIP, -LOW_X, LOW_Y);
        path.arcTo(-HUMP_X - HUMP_R, HUMP_Y - HUMP_R, -HUMP_X + HUMP_R, HUMP_Y + HUMP_R, -180f - low, low - tip, false);
        path.close();
        return path;
    }

    /** A direction as Path counts it: clockwise from 3 o'clock. */
    private static float degrees(float x, float y) {
        return (float) Math.toDegrees(Math.atan2(y, x));
    }

    private static void drawSubHand(Canvas canvas, Bitmap hand, float x, float angle) {
        canvas.save();
        canvas.translate(x, 0f);
        canvas.rotate(angle);
        canvas.scale(SUBHAND_UNITS / hand.getWidth(), SUBHAND_UNITS / hand.getHeight());
        canvas.drawBitmap(hand, -hand.getWidth() / 2f, -hand.getHeight() / 2f, new Paint(Paint.FILTER_BITMAP_FLAG));
        canvas.restore();
    }

    private static void size(RemoteViews views, int id, float wDp, float hDp) {
        views.setViewLayoutWidth(id, wDp, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(id, hDp, TypedValue.COMPLEX_UNIT_DIP);
    }
}
