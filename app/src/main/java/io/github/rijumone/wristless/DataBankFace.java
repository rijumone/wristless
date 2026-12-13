package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.DataBankGeometry.*;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.Typeface;
import android.text.format.DateFormat;
import android.util.TypedValue;
import android.view.View;
import android.widget.RemoteViews;

import java.time.ZonedDateTime;
import java.time.format.TextStyle;
import java.util.Locale;

/**
 * Builds the Data Bank face. The widget and the in-app preview both use it.
 *
 * <p>Positions are in reference-photo pixels (see tools/gen_databank.py and DataBankGeometry),
 * scaled by k dp per pixel. The static face is a vector drawable. The seconds ride on a wheel
 * turned by an AnalogClock's second hand behind a clipping window, as on World Time, so they run
 * by themselves in the launcher. The day, time and date, and the printed text, are drawn here into
 * bitmaps, because the launcher can't load the app's fonts.
 */
public final class DataBankFace {

    /** The seconds wheel's drawables are made at this many dp per pixel; AnalogClock only scales down. */
    private static final float MAX_K = SEC_UNIT_DP * 0.99f;

    private static final float FACE_CX = FACE_X + FACE_W / 2f;
    private static final float FACE_CY = FACE_Y + FACE_H / 2f;

    private enum Style { ENGRAVE, PLATE_LIGHT, PLATE_DARK }

    /** A line of printed text: centre, cap height, the widest it may be, and its look. */
    private static final class Label {
        final int viewId;
        final DialTexts.Slot slot;
        final Style style;
        final float cx, cy, cap, maxWidth, scaleX, tracking, skew;

        Label(int viewId, DialTexts.Slot slot, Style style, float cx, float cy, float cap, float maxWidth,
              float scaleX, float tracking, float skew) {
            this.viewId = viewId;
            this.slot = slot;
            this.style = style;
            this.cx = cx;
            this.cy = cy;
            this.cap = cap;
            this.maxWidth = maxWidth;
            this.scaleX = scaleX;
            this.tracking = tracking;
            this.skew = skew;
        }
    }

    private static final Label[] LABELS = {
            new Label(R.id.text_top, DialTexts.DATABANK_TOP, Style.ENGRAVE, TOP_CX, TOP_CY, TOP_CAP, TOP_MAX_W,
                    TOP_SQUEEZE, TOP_TRACKING, TOP_SKEW),
            new Label(R.id.text_brand, DialTexts.DATABANK_BRAND, Style.PLATE_LIGHT, BRAND_CX, BRAND_CY, BRAND_CAP,
                    BRAND_MAX_W, BRAND_SQUEEZE, BRAND_TRACKING, BRAND_SKEW),
            new Label(R.id.text_wr, DialTexts.DATABANK_WR, Style.PLATE_LIGHT, WR_CX, WR_CY, WR_CAP, WR_MAX_W,
                    WR_SQUEEZE, WR_TRACKING, WR_SKEW),
            new Label(R.id.text_left, DialTexts.DATABANK_LEFT, Style.PLATE_DARK, LEFT_CX, LEFT_CY, LEFT_CAP,
                    LEFT_MAX_W, LEFT_SQUEEZE, LEFT_TRACKING, LEFT_SKEW),
            new Label(R.id.text_right, DialTexts.DATABANK_RIGHT, Style.PLATE_DARK, RIGHT_CX, RIGHT_CY, RIGHT_CAP,
                    RIGHT_MAX_W, RIGHT_SQUEEZE, RIGHT_TRACKING, RIGHT_SKEW),
            new Label(R.id.text_battery, DialTexts.DATABANK_BATTERY, Style.ENGRAVE, BATTERY_CX, BATTERY_CY,
                    BATTERY_CAP, BATTERY_MAX_W, BATTERY_SQUEEZE, BATTERY_TRACKING, BATTERY_SKEW),
    };

    // The live areas, in reference pixels: left, top, right, bottom.
    private static final float[] DAY_BOX = {DAY_X0 - 6f, DAY_Y0 - 6f, 712f, DAY_Y0 + 4 * DAY_PITCH_Y + DAY_DOT_H + 6f};
    private static final float[] TIME_BOX = {PM_X - 6f, TIME_TOP - 6f, SEC_WIN_L - 1f, TIME_BOTTOM + 6f};
    private static final float[] DATE_BOX = {YEAR_X0 - 6f, DATE_TOP - 5f, DOM_X1 + 45f, DATE_BOTTOM + 5f};

    private final Context context;
    private final RemoteViews views;
    private final float k;        // dp per reference pixel
    private final float density;

    private DataBankFace(Context context, RemoteViews views, float k) {
        this.context = context;
        this.views = views;
        this.k = k;
        this.density = context.getResources().getDisplayMetrics().density;
    }

    static float scaleFor(float widthDp, float heightDp) {
        return Math.min(Math.min(widthDp / FACE_W, heightDp / FACE_H), MAX_K);
    }

    /**
     * The whole face. With lcdTime false the time is a TextClock in a system font, for when the
     * app may not redraw it every minute.
     */
    public static RemoteViews build(Context context, float widthDp, float heightDp, boolean lcdTime) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_databank);
        DataBankFace face = new DataBankFace(context, views, scaleFor(widthDp, heightDp));
        ZonedDateTime now = WorldFace.displayTime();
        face.setBox(R.id.face, FACE_X, FACE_Y, FACE_X + FACE_W, FACE_Y + FACE_H);
        for (Label label : LABELS) {
            face.drawLabel(label);
        }
        face.drawDay(now);
        face.drawDate(now);
        if (lcdTime) {
            face.drawTime(now);
            views.setViewVisibility(R.id.time_text, View.GONE);
        } else {
            views.setViewVisibility(R.id.time, View.GONE);
            face.placeTextClock();
        }
        face.placeSecondsWheel();
        return views;
    }

    /** What changes from one minute to the next. */
    public static RemoteViews buildMinute(Context context, float widthDp, float heightDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_databank);
        DataBankFace face = new DataBankFace(context, views, scaleFor(widthDp, heightDp));
        ZonedDateTime now = WorldFace.displayTime();
        face.drawTime(now);
        face.drawDay(now);
        face.drawDate(now);
        return views;
    }

    // --- Live text ------------------------------------------------------------------------------

    /** The day in dot-matrix letters, and DST while daylight saving time is on. */
    private void drawDay(ZonedDateTime t) {
        float[] box = DAY_BOX;
        Bitmap bitmap = bitmap(box);
        Canvas canvas = canvas(bitmap, box);
        Paint ink = paint(null, LCD_INK);
        // The watch shows the day in English.
        String day = t.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.US).toUpperCase(Locale.US);
        float half = (DAY_DOT_W - DAY_DOT_SPLIT) / 2f;
        for (int i = 0; i < Math.min(3, day.length()); i++) {
            int index = DOT_LETTERS.indexOf(day.charAt(i));
            if (index < 0) {
                continue;
            }
            int[] rows = DOT_ROWS[index];
            for (int row = 0; row < 5; row++) {
                for (int col = 0; col < 5; col++) {
                    if ((rows[row] & (1 << (4 - col))) == 0) {
                        continue;
                    }
                    float x = DAY_X0 + (i * 6 + col) * DAY_PITCH_X;
                    float y = DAY_Y0 + row * DAY_PITCH_Y;
                    canvas.drawRect(x, y, x + half, y + DAY_DOT_H, ink);
                    canvas.drawRect(x + half + DAY_DOT_SPLIT, y, x + DAY_DOT_W, y + DAY_DOT_H, ink);
                }
            }
        }
        boolean dst = t.getZone().getRules().isDaylightSavings(t.toInstant());
        if (dst) {
            Paint p = paint(Fonts.get(context, R.font.archivo_expanded_semibold), LCD_INK);
            p.setTextSize(DST_CAP / capRatio(p));
            p.setLetterSpacing(0.08f);
            canvas.drawText("DST", DST_X, DST_CY + DST_CAP / 2f, p);
        }
        showImage(R.id.day, bitmap, day + (dst ? " DST" : ""), box);
    }

    /** P (afternoon, in 12-hour mode), hours and minutes, and the colon. */
    private void drawTime(ZonedDateTime t) {
        boolean h24 = DateFormat.is24HourFormat(context);
        int hour = t.getHour();
        int shown = h24 ? hour : (hour % 12 == 0 ? 12 : hour % 12);
        String digits = (shown < 10 ? " " : Integer.toString(shown / 10)) + shown % 10
                + t.getMinute() / 10 + t.getMinute() % 10;
        float[] box = TIME_BOX;
        Bitmap bitmap = bitmap(box);
        Canvas canvas = canvas(bitmap, box);
        Paint seg = paint(Fonts.get(context, R.font.dial_lcd_upright_bold), LCD_INK);
        float[] xs = {TIME_X0, TIME_X1, TIME_X2, TIME_X3};
        for (int i = 0; i < 4; i++) {
            char c = digits.charAt(i);
            if (c != ' ') {
                drawSeg(canvas, seg, String.valueOf(c), xs[i], TIME_TOP, TIME_BOTTOM, TIME_SQUEEZE);
            }
        }
        Paint ink = paint(null, LCD_INK);
        canvas.drawRect(COLON_L, COLON_T0, COLON_R, COLON_B0, ink);
        canvas.drawRect(COLON_L, COLON_T1, COLON_R, COLON_B1, ink);
        boolean pm = !h24 && hour >= 12;
        if (pm) {
            drawSeg(canvas, seg, "P", PM_X, PM_TOP, PM_BOTTOM, PM_SQUEEZE);
        }
        String spoken = String.format(Locale.ROOT, "%d:%02d%s", shown, t.getMinute(), pm ? " PM" : "");
        showImage(R.id.time, bitmap, spoken, box);
    }

    /** The year, then month-day. */
    private void drawDate(ZonedDateTime t) {
        float[] box = DATE_BOX;
        Bitmap bitmap = bitmap(box);
        Canvas canvas = canvas(bitmap, box);
        Paint seg = paint(Fonts.get(context, R.font.dial_lcd_upright), LCD_INK);
        String year = String.format(Locale.ROOT, "%04d", t.getYear() % 10000);
        float[] yx = {YEAR_X0, YEAR_X1, YEAR_X2, YEAR_X3};
        for (int i = 0; i < 4; i++) {
            drawSeg(canvas, seg, year.substring(i, i + 1), yx[i], DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE);
        }
        int month = t.getMonthValue(), dom = t.getDayOfMonth();
        if (month >= 10) {
            drawSeg(canvas, seg, "1", MONTH_X0, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE);
        }
        drawSeg(canvas, seg, Integer.toString(month % 10), MONTH_X1, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE);
        if (dom >= 10) {
            drawSeg(canvas, seg, Integer.toString(dom / 10), DOM_X0, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE);
        }
        drawSeg(canvas, seg, Integer.toString(dom % 10), DOM_X1, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE);
        canvas.drawRect(DASH_L, DASH_T, DASH_R, DASH_B, paint(null, LCD_INK));
        showImage(R.id.date, bitmap, t.getYear() + " " + month + "-" + dom, box);
    }

    /** A segment-font character whose full "8" would be inked from x to the given top and bottom. */
    private static void drawSeg(Canvas canvas, Paint paint, String s, float x, float top, float bottom, float squeeze) {
        float size = bottom - top;
        paint.setTextSize(size);
        paint.setTextScaleX(squeeze);
        canvas.drawText(s, x - 62f / 1000f * size * squeeze, bottom, paint);
    }

    private void drawLabel(Label label) {
        String text = DialTexts.get(context, label.slot);
        if (text.isEmpty()) {
            views.setViewVisibility(label.viewId, View.GONE);
            return;
        }
        float h = label.cap * 2.4f;
        float[] box = {label.cx - label.maxWidth / 2f, label.cy - h / 2f, label.cx + label.maxWidth / 2f,
                label.cy + h / 2f};
        Bitmap bitmap = bitmap(box);
        Canvas canvas = canvas(bitmap, box);
        Typeface font = Fonts.get(context, R.font.archivo_expanded_bold);
        int fill = label.style == Style.PLATE_DARK ? PLATE_DARK
                : label.style == Style.PLATE_LIGHT ? PLATE_LIGHT : ENGRAVE_FILL;
        Paint paint = paint(font, fill);
        paint.setTextAlign(Paint.Align.CENTER);
        paint.setTextSkewX(-label.skew);
        float size = label.cap / capRatio(paint);
        paint.setTextSize(size);
        paint.setLetterSpacing(label.tracking / size);
        paint.setTextScaleX(label.scaleX);
        float w = paint.measureText(text);
        float max = label.maxWidth * 0.96f;
        if (w > max) {
            paint.setTextScaleX(label.scaleX * max / w);
        }
        float baseline = label.cy + label.cap / 2f;
        if (label.style == Style.ENGRAVE) {
            // Engraved: a light fill inside a dark cut line.
            Paint line = new Paint(paint);
            line.setColor(ENGRAVE_LINE);
            line.setStyle(Paint.Style.STROKE);
            line.setStrokeWidth(1.9f);
            line.setStrokeJoin(Paint.Join.ROUND);
            canvas.drawText(text, label.cx, baseline, line);
        }
        canvas.drawText(text, label.cx, baseline, paint);
        showImage(label.viewId, bitmap, text, box);
    }

    // --- Clocks -----------------------------------------------------------------------------------

    private void placeSecondsWheel() {
        setBox(R.id.sec_window, SEC_WIN_L, SEC_WIN_T, SEC_WIN_R, SEC_WIN_B);
        float wcx = (SEC_WIN_L + SEC_WIN_R) / 2f, wcy = (SEC_WIN_T + SEC_WIN_B) / 2f;
        float size = SEC_WHEEL_SIZE * k;
        views.setViewLayoutWidth(R.id.sec_wheel, size, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(R.id.sec_wheel, size, TypedValue.COMPLEX_UNIT_DIP);
        place(R.id.sec_wheel, (SEC_WHEEL_CX - wcx) * k, (SEC_WHEEL_CY - wcy) * k);
    }

    /**
     * Without minute redraws: a TextClock in a condensed system font, right-aligned like the digits.
     * Its box is taller than the digits so the font's ascent and descent fit, and the text size puts
     * the figures' tops and baseline about where the LCD digits' are.
     */
    private void placeTextClock() {
        views.setViewVisibility(R.id.time_text, View.VISIBLE);
        float h = TIME_BOTTOM - TIME_TOP;
        setBox(R.id.time_text, TEXTCLOCK_L, TIME_TOP - 0.3f * h, TEXTCLOCK_R, TIME_BOTTOM + 0.33f * h);
        views.setTextViewTextSize(R.id.time_text, TypedValue.COMPLEX_UNIT_DIP, h * 1.36f * k);
    }

    // --- Helpers ----------------------------------------------------------------------------------

    private Bitmap bitmap(float[] box) {
        return Bitmap.createBitmap(px(box[2] - box[0]), px(box[3] - box[1]), Bitmap.Config.ARGB_8888);
    }

    /** A canvas that draws in reference pixels, with the box's corner at the bitmap's. */
    private Canvas canvas(Bitmap bitmap, float[] box) {
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(k * density, k * density);
        canvas.translate(-box[0], -box[1]);
        return canvas;
    }

    private void showImage(int id, Bitmap bitmap, String description, float[] box) {
        views.setViewVisibility(id, View.VISIBLE);
        views.setImageViewBitmap(id, bitmap);
        views.setContentDescription(id, description);
        setBox(id, box[0], box[1], box[2], box[3]);
    }

    /** Sizes a view to the box and centres it there. */
    private void setBox(int id, float l, float t, float r, float b) {
        views.setViewLayoutWidth(id, (r - l) * k, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(id, (b - t) * k, TypedValue.COMPLEX_UNIT_DIP);
        place(id, ((l + r) / 2f - FACE_CX) * k, ((t + b) / 2f - FACE_CY) * k);
    }

    /** Moves a view centred in its frame so that its centre lands at (x, y) dp from the frame's. */
    private void place(int id, float x, float y) {
        int dp = TypedValue.COMPLEX_UNIT_DIP;
        views.setViewLayoutMargin(id, RemoteViews.MARGIN_START, Math.max(x, 0f), dp);
        views.setViewLayoutMargin(id, RemoteViews.MARGIN_END, Math.max(-x, 0f), dp);
        views.setViewLayoutMargin(id, RemoteViews.MARGIN_TOP, Math.max(y, 0f), dp);
        views.setViewLayoutMargin(id, RemoteViews.MARGIN_BOTTOM, Math.max(-y, 0f), dp);
    }

    private int px(float units) {
        return Math.max(1, Math.round(units * k * density));
    }

    private static Paint paint(Typeface typeface, int color) {
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG);
        if (typeface != null) {
            paint.setTypeface(typeface);
        }
        paint.setColor(color);
        return paint;
    }

    /** Cap height per unit of text size. */
    private static float capRatio(Paint paint) {
        float old = paint.getTextSize();
        paint.setTextSize(100f);
        Rect caps = new Rect();
        paint.getTextBounds("H", 0, 1, caps);
        paint.setTextSize(old);
        return caps.height() / 100f;
    }
}
