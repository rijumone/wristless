package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.RetroBlackGeometry.*;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.view.View;
import android.widget.RemoteViews;

import java.time.ZonedDateTime;
import java.time.format.TextStyle;
import java.util.Locale;

/**
 * Builds the Retro Black face. The widget and the in-app preview both use it.
 *
 * <p>The watch itself is a painted bitmap (tools/gen_retroblack.py). The seconds ride on a wheel
 * turned by an AnalogClock's second hand behind a clipping window, as on World Time, so they run by
 * themselves in the launcher. The day, date, PM and time, and the printed text, are drawn here into
 * bitmaps.
 */
public final class RetroBlackFace extends LcdFace {

    /** The seconds wheel's drawables are made at this many dp per unit; AnalogClock only scales down. */
    private static final float MAX_K = SEC_UNIT_DP * 0.99f;

    private RetroBlackFace(Context context, float widthDp, float heightDp) {
        super(context, R.layout.widget_retroblack, FACE_X, FACE_Y, FACE_W, FACE_H, scaleFor(widthDp, heightDp));
    }

    static float scaleFor(float widthDp, float heightDp) {
        return Math.min(Math.min(widthDp / FACE_W, heightDp / FACE_H), MAX_K);
    }

    /**
     * The whole face. With lcdTime false the time is a TextClock in a system font, for when the
     * app may not redraw it every minute.
     */
    public static RemoteViews build(Context context, float widthDp, float heightDp, boolean lcdTime) {
        RetroBlackFace face = new RetroBlackFace(context, widthDp, heightDp);
        ZonedDateTime now = WorldFace.displayTime();
        face.setBox(R.id.face, FACE_X, FACE_Y, FACE_X + FACE_W, FACE_Y + FACE_H);
        for (int i = 0; i < LABELS.length; i++) {
            if (TURNS[i] == 0f) {
                face.drawLabel(LABELS[i]);
            } else {
                face.drawTurned(LABELS[i], TURNS[i]);
            }
        }
        face.drawDate(now);
        if (lcdTime) {
            face.drawTime(now);
            face.views.setViewVisibility(R.id.time_text, View.GONE);
        } else {
            // A little smaller than the digits, so that a wide system font keeps clear of the seconds.
            face.placeTextClock(TIME_BOX[0], SEC_WIN[0] - 13f, TIME_TOP + 6f, TIME_BOTTOM);
        }
        face.placeSecondsWheel(SEC_WIN, SEC_WHEEL_R, SEC_WHEEL_SIZE);
        return face.views;
    }

    /** What changes from one minute to the next. */
    public static RemoteViews buildMinute(Context context, float widthDp, float heightDp) {
        RetroBlackFace face = new RetroBlackFace(context, widthDp, heightDp);
        ZonedDateTime now = WorldFace.displayTime();
        face.drawTime(now);
        face.drawDate(now);
        return face.views;
    }

    // --- Live text ------------------------------------------------------------------------------

    /** The day in two letters, the day of the month and PM. */
    private void drawDate(ZonedDateTime t) {
        Bitmap bitmap = bitmap(DAY_BOX);
        // The watch shows the day in English: SU, MO, TU, WE, TH, FR, SA.
        String day = t.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.US).toUpperCase(Locale.US).substring(0, 2);
        drawNegative(canvas(bitmap, DAY_BOX), EDGE_SMALL,
                (c, ink) -> drawDigits(c, ink, R.font.dial_lcd_negative_small, day, DAY_X, DAY_TOP, DAY_BOTTOM, 1f));
        showImage(R.id.day, bitmap, t.getDayOfWeek().getDisplayName(TextStyle.FULL, Locale.getDefault()), DAY_BOX);

        bitmap = bitmap(DATE_BOX);
        String date = String.format(Locale.ROOT, "%2d", t.getDayOfMonth());
        drawNegative(canvas(bitmap, DATE_BOX), EDGE_SMALL,
                (c, ink) -> drawDigits(c, ink, R.font.dial_lcd_negative_small, date, DATE_X, DATE_TOP, DATE_BOTTOM, 1f));
        showImage(R.id.date, bitmap, date.trim(), DATE_BOX);

        if (!new Clock(context, t).pm) {
            views.setViewVisibility(R.id.pm, View.GONE);
            return;
        }
        bitmap = bitmap(PM_BOX);
        Canvas canvas = canvas(bitmap, PM_BOX);
        Paint print = printPaint(R.font.archivo_semibold, INK_RIM, PM_CAP, PM_SQUEEZE, 0f);
        drawPrint(canvas, print, "PM", PM_CX, PM_CY, PM_CAP, PM_BOX[2] - PM_BOX[0], PM_BOLD + RIM);
        print.setColor(INK_EDGE);
        drawPrint(canvas, print, "PM", PM_CX, PM_CY, PM_CAP, PM_BOX[2] - PM_BOX[0], PM_BOLD);
        showImage(R.id.pm, bitmap, "PM", PM_BOX);
    }

    /** Hours and minutes, and the colon's round dots. */
    private void drawTime(ZonedDateTime t) {
        Clock clock = new Clock(context, t);
        Bitmap bitmap = bitmap(TIME_BOX);
        drawNegative(canvas(bitmap, TIME_BOX), EDGE, (c, ink) -> {
            drawDigits(c, ink, R.font.dial_lcd_negative, clock.digits, TIME_X, TIME_TOP, TIME_BOTTOM, 1f);
            for (float[] dot : COLON) {
                c.drawOval(dot[0], dot[1], dot[2], dot[3], ink);
            }
        });
        showImage(R.id.time, bitmap, clock.spoken, TIME_BOX);
    }

    /** Segments of a negative display: a greyish middle with a pale line of the given width round it, on a dark rim. */
    private static void drawNegative(Canvas canvas, float edge, Segments segments) {
        Paint paint = paint(null, INK_RIM);
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeJoin(Paint.Join.ROUND);
        paint.setStrokeWidth(edge + RIM);
        segments.draw(canvas, paint);
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(INK);
        segments.draw(canvas, paint);
        paint.setStyle(Paint.Style.STROKE);
        paint.setColor(INK_EDGE);
        paint.setStrokeWidth(edge);
        segments.draw(canvas, paint);
    }

    // --- Print ----------------------------------------------------------------------------------

    /** A label that runs up or down the side of the dial, turned by a quarter. */
    private void drawTurned(Label label, float degrees) {
        String text = DialTexts.get(context, label.slot);
        if (text.isEmpty()) {
            views.setViewVisibility(label.viewId, View.GONE);
            return;
        }
        float half = label.cap * 1.2f, length = label.maxWidth / 2f + label.cap * 0.5f;
        float[] box = {label.cx - half, label.cy - length, label.cx + half, label.cy + length};
        Bitmap bitmap = bitmap(box);
        Canvas canvas = canvas(bitmap, box);
        canvas.rotate(degrees, label.cx, label.cy);
        Paint paint = printPaint(label.fontId, label.color, label.cap, label.squeeze, label.tracking);
        drawPrint(canvas, paint, text, label.cx, label.cy, label.cap, label.maxWidth, label.bold);
        showImage(label.viewId, bitmap, text, box);
    }
}
