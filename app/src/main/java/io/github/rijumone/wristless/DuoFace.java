package io.github.rijumone.wristless;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.util.TypedValue;
import android.widget.RemoteViews;

import java.time.LocalDate;

/**
 * Builds the Duo face, hands over a small date LCD, at a given width. The widget and the in-app
 * preview both use it.
 *
 * <p>Positions are in the units of tools/gen_duo.py, relative to the hands' pivot (y down). The face
 * is taller than wide and its pivot sits above its middle, so the hands get their own square frame,
 * moved up by PIVOT_UP.
 *
 * <p>The LCD shows only the date, so AnalogWidgetProvider's redraw at midnight keeps it right and
 * it needs no exact alarms.
 */
public final class DuoFace {

    /** The face's size (gen_duo.py: BOX). */
    static final float FACE_W = 340f;
    static final float FACE_H = 400f;
    /** How far the pivot sits above the face's middle. */
    private static final float PIVOT_UP = 20.5f;
    /** The units an AnalogClock's hands are drawn for. */
    private static final float HANDS_UNITS = 400f;
    /** The hub image spans this many units (gen_duo.py: CAP_EXTENT x 2). */
    private static final float CAP_UNITS = 21.16f;

    /** Units per pixel of the reference photo, in which the LCD was measured (gen_duo.py: K). */
    private static final float K = 0.36f;
    /** The LCD's characters: image box, baseline, and for each field its right edge and height. */
    private static final float LCD_LEFT = -213f * K;
    private static final float LCD_RIGHT = 170f * K;
    private static final float LCD_TOP = 261f * K;
    private static final float LCD_BOTTOM = 359f * K;
    private static final float LCD_BASE = 339f * K;
    private static final float DIGIT_H = 64f * K;
    private static final float DAY_H = 57f * K;
    private static final float MONTH_RIGHT = -72f * K;
    private static final float DATE_RIGHT = 54f * K;
    private static final float WEEKDAY_RIGHT = 161f * K;
    private static final float SQUEEZE = 0.85f;
    /** Blank space right of a character's ink, per unit of height (gen_lcd_font.py). */
    private static final float SIDE = 0.062f;
    /** Monday first, as DayOfWeek counts. English, like the watch. */
    private static final String[] WEEKDAYS = {"MO", "TU", "WE", "TH", "FR", "SA", "SU"};

    /** Text lines, relative to the face's middle, where FaceText counts from. */
    private static final FaceText.Line[] LINES = {
            new FaceText.Line(R.id.text_brand, R.font.archivo_expanded_bold, DialTexts.DUO_BRAND,
                    -50f, 100f, -155f * K - PIVOT_UP, 9.4f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_upper, R.font.archivo_semibold, DialTexts.DUO_MOVEMENT,
                    -50f, 100f, -123f * K - PIVOT_UP, 6.66f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_lower, R.font.archivo_semibold, DialTexts.DUO_WR,
                    -60f, 120f, 136f * K - PIVOT_UP, 6.12f, Paint.Align.CENTER),
    };

    private DuoFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "duo", DuoArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float widthDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_duo);
        float u = widthDp / FACE_W;  // dp per unit
        float heightDp = FACE_H * u;
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        views.setImageViewBitmap(R.id.dial, AnalogFace.renderDial(context, DuoArt.LAYERS, colors,
                FaceText.px(widthDp, density), FaceText.px(heightDp, density)));
        size(views, R.id.dial, widthDp, heightDp);

        size(views, R.id.hands, HANDS_UNITS * u, HANDS_UNITS * u);
        FaceText.place(views, R.id.hands, 0f, -PIVOT_UP * u);
        AnalogFace.tintHands(views, DuoArt.HANDS, colors);
        AnalogFace.setTimeZone(views, DuoArt.HANDS, Zones.forViews(context, Face.DUO));
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.duo_cap,
                colors.get("hands"), FaceText.px(capDp, density)), capDp);
        FaceText.place(views, R.id.cap, 0f, -PIVOT_UP * u);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        drawLcd(context, views, colors.get("lcd_ink"), u, density);
        return views;
    }

    /** Today's month, day and weekday. */
    private static void drawLcd(Context context, RemoteViews views, int ink, float u, float density) {
        LocalDate today = LocalDate.now(Zones.of(context, Face.DUO));
        String month = Integer.toString(today.getMonthValue());
        String date = Integer.toString(today.getDayOfMonth());
        String weekday = WEEKDAYS[today.getDayOfWeek().getValue() - 1];
        float boxW = LCD_RIGHT - LCD_LEFT;
        float boxH = LCD_BOTTOM - LCD_TOP;
        Bitmap bitmap = Bitmap.createBitmap(FaceText.px(boxW * u, density), FaceText.px(boxH * u, density),
                Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(bitmap.getWidth() / boxW, bitmap.getHeight() / boxH);
        canvas.translate(-LCD_LEFT, -LCD_TOP);
        Paint paint = FaceText.paint(context, R.font.dial_lcd_classic_small, ink);
        paint.setTextAlign(Paint.Align.RIGHT);
        paint.setTextScaleX(SQUEEZE);
        drawField(canvas, paint, month, MONTH_RIGHT, DIGIT_H);
        drawField(canvas, paint, date, DATE_RIGHT, DIGIT_H);
        drawField(canvas, paint, weekday, WEEKDAY_RIGHT, DAY_H);
        FaceText.showImage(views, R.id.lcd, bitmap, month + "/" + date + " " + weekday, boxW * u, boxH * u,
                (LCD_LEFT + LCD_RIGHT) / 2f * u, ((LCD_TOP + LCD_BOTTOM) / 2f - PIVOT_UP) * u);
    }

    /** Text whose last character's ink ends at right; the font's characters are as tall as its size. */
    private static void drawField(Canvas canvas, Paint paint, String text, float right, float height) {
        paint.setTextSize(height);
        canvas.drawText(text, right + SIDE * height * SQUEEZE, LCD_BASE, paint);
    }

    private static void size(RemoteViews views, int id, float wDp, float hDp) {
        views.setViewLayoutWidth(id, wDp, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(id, hDp, TypedValue.COMPLEX_UNIT_DIP);
    }
}
