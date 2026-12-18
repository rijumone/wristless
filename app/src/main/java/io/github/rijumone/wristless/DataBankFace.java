package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.DataBankGeometry.*;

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
 * Builds the Data Bank face. The widget and the in-app preview both use it.
 *
 * <p>The watch itself is a painted bitmap (tools/gen_databank.py). The seconds ride on a wheel turned
 * by an AnalogClock's second hand behind a clipping window, as on World Time, so they run by
 * themselves in the launcher. The day, time and date, and the printed text, are drawn here into
 * bitmaps.
 */
public final class DataBankFace extends LcdFace {

    /** The seconds wheel's drawables are made at this many dp per unit; AnalogClock only scales down. */
    private static final float MAX_K = SEC_UNIT_DP * 0.99f;

    private DataBankFace(Context context, float widthDp, float heightDp) {
        super(context, R.layout.widget_databank, FACE_X, FACE_Y, FACE_W, FACE_H, scaleFor(widthDp, heightDp));
    }

    static float scaleFor(float widthDp, float heightDp) {
        return Math.min(Math.min(widthDp / FACE_W, heightDp / FACE_H), MAX_K);
    }

    /**
     * The whole face. With lcdTime false the time is a TextClock in a system font, for when the
     * app may not redraw it every minute.
     */
    public static RemoteViews build(Context context, float widthDp, float heightDp, boolean lcdTime) {
        DataBankFace face = new DataBankFace(context, widthDp, heightDp);
        ZonedDateTime now = WorldFace.displayTime();
        face.setBox(R.id.face, FACE_X, FACE_Y, FACE_X + FACE_W, FACE_Y + FACE_H);
        for (Label label : LABELS) {
            face.drawLabel(label);
        }
        face.drawDay(now);
        face.drawDate(now);
        if (lcdTime) {
            face.drawTime(now);
            face.views.setViewVisibility(R.id.time_text, View.GONE);
        } else {
            face.placeTextClock(TIME_BOX[0], SEC_WIN[0] - 4f, TIME_TOP, TIME_BOTTOM);
        }
        face.placeSecondsWheel(SEC_WIN, SEC_WHEEL_R, SEC_WHEEL_SIZE);
        return face.views;
    }

    /** What changes from one minute to the next. */
    public static RemoteViews buildMinute(Context context, float widthDp, float heightDp) {
        DataBankFace face = new DataBankFace(context, widthDp, heightDp);
        ZonedDateTime now = WorldFace.displayTime();
        face.drawTime(now);
        face.drawDay(now);
        face.drawDate(now);
        return face.views;
    }

    // --- Live text ------------------------------------------------------------------------------

    /** The day in dot-matrix letters, and DST while daylight saving time is on. */
    private void drawDay(ZonedDateTime t) {
        Bitmap bitmap = bitmap(DAY_BOX);
        Canvas canvas = canvas(bitmap, DAY_BOX);
        // The watch shows the day in English.
        String day = t.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.US).toUpperCase(Locale.US);
        drawLit(canvas, INK, SEG_SHADOW, (c, ink) -> {
            for (int i = 0; i < Math.min(DAY_X.length, day.length()); i++) {
                drawDots(c, ink, day.charAt(i), DAY_X[i]);
            }
        });
        boolean dst = t.getZone().getRules().isDaylightSavings(t.toInstant());
        if (dst) {
            Paint print = printPaint(R.font.archivo_expanded_semibold, LCD_PRINT, DST_CAP, DST_SQUEEZE, DST_TRACKING);
            drawPrint(canvas, print, "DST", DST_X, DST_Y, DST_CAP, DAY_BOX[2] - DAY_BOX[0], 0f);
        }
        showImage(R.id.day, bitmap, day + (dst ? " DST" : ""), DAY_BOX);
    }

    /** One letter of five rows of five dots, each split into two small bars. */
    private static void drawDots(Canvas canvas, Paint ink, char letter, float left) {
        int index = DOT_LETTERS.indexOf(letter);
        if (index < 0) {
            return;
        }
        float half = (DOT_W - DOT_SPLIT) / 2f;
        for (int row = 0; row < 5; row++) {
            for (int col = 0; col < 5; col++) {
                if ((DOT_ROWS[index][row] & (1 << (4 - col))) != 0) {
                    float x = left + col * DOT_PITCH_X + row * DOT_LEAN, y = DAY_Y + row * DOT_PITCH_Y;
                    canvas.drawRect(x, y, x + half, y + DOT_H, ink);
                    canvas.drawRect(x + half + DOT_SPLIT, y, x + DOT_W, y + DOT_H, ink);
                }
            }
        }
    }

    /** P (afternoon, in 12-hour mode), hours and minutes, and the colon. */
    private void drawTime(ZonedDateTime t) {
        Clock clock = new Clock(context, t);
        Bitmap bitmap = bitmap(TIME_BOX);
        drawLit(canvas(bitmap, TIME_BOX), INK, SEG_SHADOW, (c, ink) -> {
            drawDigits(c, ink, R.font.dial_lcd_upright_bold, clock.digits, TIME_X, TIME_TOP, TIME_BOTTOM, 1f);
            for (float[] dot : COLON) {
                c.drawRect(dot[0], dot[1], dot[2], dot[3], ink);
            }
            if (clock.pm) {
                drawDigits(c, ink, R.font.dial_lcd_upright_bold, "P", new float[]{PM_X}, PM_TOP, PM_BOTTOM, 1f);
            }
        });
        showImage(R.id.time, bitmap, clock.spoken, TIME_BOX);
    }

    /** The year, then month-day. */
    private void drawDate(ZonedDateTime t) {
        Bitmap bitmap = bitmap(DATE_BOX);
        String year = String.format(Locale.ROOT, "%04d", t.getYear() % 10000);
        drawLit(canvas(bitmap, DATE_BOX), INK, SEG_SHADOW, (c, ink) -> {
            drawDigits(c, ink, R.font.dial_lcd_upright, year, YEAR_X, DATE_TOP, DATE_BOTTOM, 1f);
            drawDigits(c, ink, R.font.dial_lcd_upright, monthDay(t), DATE_X, DATE_TOP, DATE_BOTTOM, 1f);
            c.drawRect(DATE_DASH[0], DATE_DASH[1], DATE_DASH[2], DATE_DASH[3], ink);
        });
        showImage(R.id.date, bitmap, t.getYear() + " " + t.getMonthValue() + "-" + t.getDayOfMonth(), DATE_BOX);
    }

    /** Raised lettering's shadow on its lower right and light on its upper left. */
    @Override
    void drawRaised(Canvas canvas, Paint paint, String text, Label label) {
        for (int i = 0; i < EMBOSS.length; i++) {
            float[] copy = EMBOSS[i];
            paint.setColor(EMBOSS_COLORS[i]);
            drawPrint(canvas, paint, text, label.cx + copy[0], label.cy + copy[1], label.cap, label.maxWidth, copy[2]);
        }
        paint.setColor(label.color);
    }
}
