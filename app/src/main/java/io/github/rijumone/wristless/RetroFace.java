package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.RetroGeometry.*;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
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
 * Builds the Retro face. The widget and the in-app preview both use it.
 *
 * <p>Positions are in reference-photo pixels (see tools/gen_retro.py and RetroGeometry), scaled by
 * k dp per pixel. The static face is a vector drawable. The seconds ride on a wheel turned by an
 * AnalogClock's second hand behind a clipping window, as on World Time and Data Bank, so they run by
 * themselves in the launcher. The day, date, PM and time, and the printed text, are drawn here into
 * bitmaps, because the launcher can't load the app's fonts.
 *
 * <p>With the backlight on, the static face is the lit one, whose LCD glows light blue, and the segments are navy.
 */
public final class RetroFace {

    /** The seconds wheel's drawables are made at this many dp per pixel; AnalogClock only scales down. */
    private static final float MAX_K = SEC_UNIT_DP * 0.99f;

    private static final float FACE_CX = FACE_X + FACE_W / 2f;
    private static final float FACE_CY = FACE_Y + FACE_H / 2f;

    /** The fallback time's font: the phone's own, which the launcher can draw. */
    private static final Typeface CLOCK_FONT = Typeface.create("sans-serif-condensed", Typeface.BOLD);

    private enum Style { PRINT, GOLD, BAND, RED }

    /** A line of printed text: centre, cap height, the widest it may be, its look and its turn. */
    private static final class Label {
        final int viewId;
        final DialTexts.Slot slot;
        final Style style;
        final int font;
        final float cx, cy, cap, maxWidth, scaleX, tracking, skew, degrees;

        Label(int viewId, DialTexts.Slot slot, Style style, int font, float cx, float cy, float cap,
              float maxWidth, float scaleX, float tracking, float skew, float degrees) {
            this.viewId = viewId;
            this.slot = slot;
            this.style = style;
            this.font = font;
            this.cx = cx;
            this.cy = cy;
            this.cap = cap;
            this.maxWidth = maxWidth;
            this.scaleX = scaleX;
            this.tracking = tracking;
            this.skew = skew;
            this.degrees = degrees;
        }
    }

    private static final int BOLD = R.font.archivo_expanded_bold;
    private static final int SEMIBOLD = R.font.archivo_semibold;

    private static final Label[] LABELS = {
            new Label(R.id.text_brand, DialTexts.RETRO_BRAND, Style.PRINT, BOLD, BRAND_CX, BRAND_CY, BRAND_CAP,
                    BRAND_MAX_W, BRAND_SQUEEZE, BRAND_TRACKING, BRAND_SKEW, BRAND_DEG),
            new Label(R.id.text_alarm, DialTexts.RETRO_ALARM, Style.GOLD, BOLD, ALARM_CX, ALARM_CY, ALARM_CAP,
                    ALARM_MAX_W, ALARM_SQUEEZE, ALARM_TRACKING, ALARM_SKEW, ALARM_DEG),
            new Label(R.id.text_band, DialTexts.RETRO_BAND, Style.BAND, BOLD, BAND_CX, BAND_CY, BAND_CAP,
                    BAND_MAX_W, BAND_SQUEEZE, BAND_TRACKING, BAND_SKEW, BAND_DEG),
            new Label(R.id.text_illum, DialTexts.RETRO_ILLUM, Style.RED, BOLD, ILLUM_CX, ILLUM_CY, ILLUM_CAP,
                    ILLUM_MAX_W, ILLUM_SQUEEZE, ILLUM_TRACKING, ILLUM_SKEW, ILLUM_DEG),
            new Label(R.id.text_wr, DialTexts.RETRO_WR, Style.GOLD, BOLD, WR_CX, WR_CY, WR_CAP, WR_MAX_W,
                    WR_SQUEEZE, WR_TRACKING, WR_SKEW, WR_DEG),
            new Label(R.id.text_light, DialTexts.RETRO_LIGHT, Style.PRINT, SEMIBOLD, LIGHT_CX, LIGHT_CY, LIGHT_CAP,
                    LIGHT_MAX_W, LIGHT_SQUEEZE, LIGHT_TRACKING, LIGHT_SKEW, LIGHT_DEG),
            new Label(R.id.text_mode, DialTexts.RETRO_MODE, Style.PRINT, SEMIBOLD, MODE_CX, MODE_CY, MODE_CAP,
                    MODE_MAX_W, MODE_SQUEEZE, MODE_TRACKING, MODE_SKEW, MODE_DEG),
            new Label(R.id.text_start, DialTexts.RETRO_START, Style.PRINT, SEMIBOLD, START_CX, START_CY, START_CAP,
                    START_MAX_W, START_SQUEEZE, START_TRACKING, START_SKEW, START_DEG),
    };

    // The live areas, in reference pixels: left, top, right, bottom.
    private static final float[] DAY_BOX = {DAY_X0 - 3f, DAY_TOP - 3f, DAY_X1 + DAY_W + 3f, DAY_BOTTOM + 3f};
    private static final float[] DATE_BOX = {DATE_X0 - 3f, DATE_TOP - 3f, DATE_X1 + DATE_W + 3f, DATE_BOTTOM + 3f};
    private static final float[] PM_BOX = {PM_CX - PM_W / 2f - 3f, PM_CY - PM_CAP / 2f - 3f, PM_CX + PM_W / 2f + 3f,
            PM_CY + PM_CAP / 2f + 3f};
    private static final float[] TIME_BOX = {TIME_X0 - 3f, TIME_TOP - 3f, TIME_X3 + TIME_W + 3f, TIME_BOTTOM + 3f};

    private final Context context;
    private final RemoteViews views;
    private final float k;        // dp per reference pixel
    private final float density;
    private final Backlight.Mode backlight;

    private RetroFace(Context context, RemoteViews views, float k) {
        this.context = context;
        this.views = views;
        this.k = k;
        this.density = context.getResources().getDisplayMetrics().density;
        this.backlight = Backlight.get(context, Face.RETRO);
    }

    static float scaleFor(float widthDp, float heightDp) {
        return Math.min(Math.min(widthDp / FACE_W, heightDp / FACE_H), MAX_K);
    }

    /**
     * The whole face. With lcdTime false the time is a TextClock in a system font, for when the
     * app may not redraw it every minute.
     */
    public static RemoteViews build(Context context, float widthDp, float heightDp, boolean lcdTime) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_retro);
        RetroFace face = new RetroFace(context, views, scaleFor(widthDp, heightDp));
        ZonedDateTime now = WorldFace.displayTime(Zones.of(context, Face.RETRO));
        views.setString(R.id.time_text, "setTimeZone", Zones.forViews(context, Face.RETRO));
        face.setBox(R.id.face, FACE_X, FACE_Y, FACE_X + FACE_W, FACE_Y + FACE_H);
        Backlight.setDrawable(context, views, face.backlight, R.id.face, "setImageIcon", R.drawable.retro_face,
                R.drawable.retro_face_lit);
        for (Label label : LABELS) {
            face.drawLabel(label);
        }
        face.drawDay(now);
        face.drawDate(now);
        face.drawPm(now);
        if (lcdTime) {
            face.drawTime(now);
            views.setViewVisibility(R.id.time_text, View.GONE);
        } else {
            views.setViewVisibility(R.id.time, View.GONE);
            face.placeTextClock();
            Backlight.setColor(views, face.backlight, R.id.time_text, "setTextColor", LCD_INK, LIT_INK);
        }
        face.placeSecondsWheel();
        // The digits' drawables are in LCD_INK; a tint in its place keeps them as they are.
        Backlight.setTint(views, face.backlight, R.id.sec_wheel, "setSecondHandTintList", LCD_INK, LIT_INK);
        return views;
    }

    /** What changes from one minute to the next. */
    public static RemoteViews buildMinute(Context context, float widthDp, float heightDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_retro);
        RetroFace face = new RetroFace(context, views, scaleFor(widthDp, heightDp));
        ZonedDateTime now = WorldFace.displayTime(Zones.of(context, Face.RETRO));
        face.drawTime(now);
        face.drawPm(now);
        face.drawDay(now);
        face.drawDate(now);
        return views;
    }

    // --- Live text ------------------------------------------------------------------------------

    /** The day as two segment letters, in English as on the watch: SU, MO, TU, WE, TH, FR, SA. */
    private void drawDay(ZonedDateTime t) {
        float[] box = DAY_BOX;
        String day = t.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.US).toUpperCase(Locale.US);
        showLcd(R.id.day, lit -> {
            Bitmap bitmap = bitmap(box);
            Canvas canvas = canvas(bitmap, box);
            Paint seg = paint(Fonts.get(context, R.font.dial_lcd_classic_small), ink(lit));
            float[] xs = {DAY_X0, DAY_X1};
            for (int i = 0; i < 2 && i < day.length(); i++) {
                drawSeg(canvas, seg, day.substring(i, i + 1), xs[i], DAY_TOP, DAY_BOTTOM, DAY_SQUEEZE);
            }
            return bitmap;
        }, t.getDayOfWeek().getDisplayName(TextStyle.FULL, Locale.getDefault()), box);
    }

    /** The day of the month, with no leading zero. */
    private void drawDate(ZonedDateTime t) {
        float[] box = DATE_BOX;
        int dom = t.getDayOfMonth();
        showLcd(R.id.date, lit -> {
            Bitmap bitmap = bitmap(box);
            Canvas canvas = canvas(bitmap, box);
            Paint seg = paint(Fonts.get(context, R.font.dial_lcd_classic_small), ink(lit));
            if (dom >= 10) {
                drawSeg(canvas, seg, Integer.toString(dom / 10), DATE_X0, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE);
            }
            drawSeg(canvas, seg, Integer.toString(dom % 10), DATE_X1, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE);
            return bitmap;
        }, Integer.toString(dom), box);
    }

    /** PM in the afternoon in 12-hour mode; nothing in the morning, as on the watch. */
    private void drawPm(ZonedDateTime t) {
        if (DateFormat.is24HourFormat(context) || t.getHour() < 12) {
            views.setViewVisibility(R.id.pm, View.GONE);
            return;
        }
        float[] box = PM_BOX;
        showLcd(R.id.pm, lit -> {
            Bitmap bitmap = bitmap(box);
            Canvas canvas = canvas(bitmap, box);
            Paint p = paint(Fonts.get(context, R.font.archivo_semibold), ink(lit));
            p.setTextAlign(Paint.Align.CENTER);
            float size = PM_CAP / capRatio(p);
            p.setTextSize(size);
            p.setLetterSpacing(0.4f / size);
            p.setTextScaleX(PM_SQUEEZE);
            canvas.drawText("PM", PM_CX, PM_CY + PM_CAP / 2f, p);
            return bitmap;
        }, "PM", box);
    }

    /** Hours and minutes, and the colon. */
    private void drawTime(ZonedDateTime t) {
        boolean h24 = DateFormat.is24HourFormat(context);
        int hour = t.getHour();
        int shown = h24 ? hour : (hour % 12 == 0 ? 12 : hour % 12);
        String digits = (shown < 10 ? " " : Integer.toString(shown / 10)) + shown % 10
                + t.getMinute() / 10 + t.getMinute() % 10;
        float[] box = TIME_BOX;
        String spoken = String.format(Locale.ROOT, "%d:%02d%s", shown, t.getMinute(),
                !h24 && hour >= 12 ? " PM" : "");
        showLcd(R.id.time, lit -> {
            Bitmap bitmap = bitmap(box);
            Canvas canvas = canvas(bitmap, box);
            Paint seg = paint(Fonts.get(context, R.font.dial_lcd_classic), ink(lit));
            float[] xs = {TIME_X0, TIME_X1, TIME_X2, TIME_X3};
            for (int i = 0; i < 4; i++) {
                char c = digits.charAt(i);
                if (c != ' ') {
                    drawSeg(canvas, seg, String.valueOf(c), xs[i], TIME_TOP, TIME_BOTTOM, TIME_SQUEEZE);
                }
            }
            Paint ink = paint(null, ink(lit));
            canvas.drawCircle(COLON_X, COLON_Y0, COLON_R, ink);
            canvas.drawCircle(COLON_X, COLON_Y1, COLON_R, ink);
            return bitmap;
        }, spoken, box);
    }

    /** A segment-font character whose full "8" would be inked from x to the given top and bottom. */
    private static void drawSeg(Canvas canvas, Paint paint, String s, float x, float top, float bottom, float squeeze) {
        float size = bottom - top;
        paint.setTextSize(size);
        paint.setTextScaleX(squeeze);
        canvas.drawText(s, x - 62f / 1000f * size * squeeze, bottom, paint);
    }

    // --- Printed text -----------------------------------------------------------------------------

    private void drawLabel(Label label) {
        String text = DialTexts.get(context, label.slot);
        if (label.style == Style.BAND) {
            text = text.toUpperCase(Locale.ROOT);
        }
        if (text.trim().isEmpty()) {
            views.setViewVisibility(label.viewId, View.GONE);
            return;
        }
        float h = label.cap * 2.4f;
        float w = label.maxWidth + (label.style == Style.RED ? 2f * (ARROW_W + ARROW_GAP_CAP * label.cap) + 4f : 0f);
        boolean turned = label.degrees != 0f;
        float[] box = turned
                ? new float[]{label.cx - h / 2f, label.cy - w / 2f, label.cx + h / 2f, label.cy + w / 2f}
                : new float[]{label.cx - w / 2f, label.cy - h / 2f, label.cx + w / 2f, label.cy + h / 2f};
        Bitmap bitmap = bitmap(box);
        Canvas canvas = canvas(bitmap, box);
        int color = label.style == Style.GOLD ? GOLD : label.style == Style.RED ? RED
                : label.style == Style.BAND ? BAND_TEXT : PRINT;
        Paint paint = paint(Fonts.get(context, label.font), color);
        paint.setTextSkewX(-label.skew);
        if (label.style == Style.BAND) {
            drawBandText(canvas, paint, label, text);
        } else {
            if (turned) {
                canvas.rotate(label.degrees, label.cx, label.cy);
            }
            float size = label.cap / capRatio(paint);
            paint.setTextSize(size);
            paint.setLetterSpacing(label.tracking / size);
            paint.setTextScaleX(label.scaleX);
            float width = paint.measureText(text);
            float max = label.maxWidth * 0.98f;
            if (width > max) {
                paint.setTextScaleX(label.scaleX * max / width);
            }
            float baseline = label.cy + label.cap / 2f;
            if (label.style == Style.RED) {
                drawWithArrows(canvas, paint, label, text, baseline);
            } else {
                paint.setTextAlign(Paint.Align.CENTER);
                canvas.drawText(text, label.cx, baseline, paint);
            }
        }
        showImage(label.viewId, bitmap, text, box);
    }

    /**
     * The band's lettering: the first letter of each word large, the rest small, words run
     * together with a hair of space, all slanted.
     */
    private void drawBandText(Canvas canvas, Paint paint, Label label, String text) {
        float ratio = capRatio(paint);
        float big = label.cap / ratio, small = BAND_SMALL / ratio;
        String[] words = text.trim().split("\\s+");
        float scale = label.scaleX;
        float width = bandWidth(paint, words, big, small, scale, label.tracking);
        float max = label.maxWidth * 0.98f;
        if (width > max) {
            scale *= max / width;
            width = max;
        }
        float x = label.cx - width / 2f;
        paint.setTextAlign(Paint.Align.LEFT);
        paint.setTextScaleX(scale);
        for (int w = 0; w < words.length; w++) {
            if (w > 0) {
                x += BAND_WORD_GAP;
            }
            String word = words[w];
            for (int i = 0; i < word.length(); i++) {
                paint.setTextSize(i == 0 ? big : small);
                String ch = word.substring(i, i + 1);
                canvas.drawText(ch, x, BAND_BASELINE, paint);
                x += paint.measureText(ch) + label.tracking * scale;
            }
        }
    }

    private static float bandWidth(Paint paint, String[] words, float big, float small, float scale, float tracking) {
        paint.setTextScaleX(scale);
        float x = 0f;
        int letters = 0;
        for (int w = 0; w < words.length; w++) {
            if (w > 0) {
                x += BAND_WORD_GAP;
            }
            for (int i = 0; i < words[w].length(); i++) {
                paint.setTextSize(i == 0 ? big : small);
                x += paint.measureText(words[w], i, i + 1) + tracking * scale;
                letters++;
            }
        }
        return letters > 0 ? x - tracking * scale : 0f;
    }

    /**
     * The red line of print between arrowheads that point outwards. The text is centred by its
     * ink at half the cap height (the upright ink moved by the slant there), and each arrowhead
     * stands off that ink by the same share of the cap height as on the photo, whatever the text
     * and however much it was squeezed to fit.
     */
    private static void drawWithArrows(Canvas canvas, Paint paint, Label label, String text, float baseline) {
        paint.setTextAlign(Paint.Align.LEFT);
        paint.setTextSkewX(0f);
        Rect ink = new Rect();
        paint.getTextBounds(text, 0, text.length(), ink);
        paint.setTextSkewX(-label.skew);
        float lean = label.skew * label.cap / 2f;
        float left = ink.left + lean, right = ink.right + lean;     // from the drawing origin
        float x = label.cx - (left + right) / 2f;
        canvas.drawText(text, x, baseline, paint);

        Paint fill = new Paint(Paint.ANTI_ALIAS_FLAG);
        fill.setColor(paint.getColor());
        float gap = ARROW_GAP_CAP * label.cap;
        float half = (right - left) / 2f;
        float leftBase = label.cx - half - gap, rightBase = label.cx + half + gap;
        float cy = label.cy, h = ARROW_H / 2f;
        Path path = new Path();
        path.moveTo(leftBase - ARROW_W, cy);
        path.lineTo(leftBase, cy - h);
        path.lineTo(leftBase, cy + h);
        path.close();
        path.moveTo(rightBase + ARROW_W, cy);
        path.lineTo(rightBase, cy - h);
        path.lineTo(rightBase, cy + h);
        path.close();
        canvas.drawPath(path, fill);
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
     * Without minute redraws: a TextClock in the phone's condensed font, right-aligned like the
     * digits. The size makes its figures as tall as the LCD digits, or less if "00:00" would not fit
     * between the left of the LCD and the seconds; the box is the font's line, with a margin, placed
     * so the figures sit on the digits' baseline.
     */
    private void placeTextClock() {
        views.setViewVisibility(R.id.time_text, View.VISIBLE);
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setTypeface(CLOCK_FONT);
        p.setTextSize(100f);
        Rect figure = new Rect();
        p.getTextBounds("0", 0, 1, figure);
        float height = TIME_BOTTOM - TIME_TOP;
        float size = 100f * height / figure.height();               // reference pixels
        float room = (TEXTCLOCK_R - TEXTCLOCK_L) * 0.94f;
        float wide = p.measureText("00:00") * size / 100f;
        if (wide > room) {
            size *= room / wide;
        }
        float figureH = figure.height() * size / 100f;
        float baseline = (TIME_TOP + TIME_BOTTOM) / 2f + figureH / 2f;
        Paint.FontMetrics fm = p.getFontMetrics();
        float ascent = fm.ascent * size / 100f, descent = fm.descent * size / 100f;
        float margin = 0.1f * height;
        setBox(R.id.time_text, TEXTCLOCK_L, baseline + ascent - margin, TEXTCLOCK_R, baseline + descent + margin);
        views.setTextViewTextSize(R.id.time_text, TypedValue.COMPLEX_UNIT_DIP, size * k);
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

    /** An LCD picture, unlit or lit as the backlight asks (both for Auto). */
    private void showLcd(int id, Backlight.Picture picture, String description, float[] box) {
        views.setViewVisibility(id, View.VISIBLE);
        Backlight.setBitmap(views, backlight, id, picture);
        views.setContentDescription(id, description);
        setBox(id, box[0], box[1], box[2], box[3]);
    }

    private static int ink(boolean lit) {
        return lit ? LIT_INK : LCD_INK;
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
