package io.github.rijumone.wristless;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.Typeface;
import android.graphics.drawable.Icon;
import android.text.format.DateFormat;
import android.util.TypedValue;
import android.view.View;
import android.widget.RemoteViews;

import java.time.ZonedDateTime;
import java.util.Locale;

/**
 * What World Time, Data Bank and Retro Black share: placing views over the painted watch, and drawing print and
 * LCD segments into bitmaps, because the launcher can't load the app's fonts.
 *
 * <p>Positions are in units of the reference photo (see WorldGeometry, for one), scaled
 * by k dp per unit. A box is left, top, right, bottom.
 */
abstract class LcdFace {

    /** A line of editable print: its centre, cap height, the widest it may be, and its look. */
    static final class Label {
        final int viewId, fontId, color;
        final DialTexts.Slot slot;
        final float cx, cy, cap, maxWidth, squeeze, tracking, slant, bold;
        final boolean raised;

        /**
         * @param squeeze how much to narrow the font's letters
         * @param tracking extra space between letters
         * @param bold a line added to the letters' edges, across both sides of them
         * @param raised standing up from the metal, rather than printed
         */
        Label(int viewId, DialTexts.Slot slot, int fontId, float cx, float cy, float cap, float maxWidth,
              float squeeze, float tracking, float slant, float bold, int color, boolean raised) {
            this.viewId = viewId;
            this.slot = slot;
            this.fontId = fontId;
            this.cx = cx;
            this.cy = cy;
            this.cap = cap;
            this.maxWidth = maxWidth;
            this.squeeze = squeeze;
            this.tracking = tracking;
            this.slant = slant;
            this.bold = bold;
            this.color = color;
            this.raised = raised;
        }
    }

    /** The left ink edge of a full "8" in the LCD fonts, per unit of text size. */
    private static final float SEG_LEFT = 0.062f;

    final Context context;
    final RemoteViews views;
    private final float centerX, centerY;
    final float k;        // dp per unit
    final float density;
    /** The backlight to draw for; a face without the setting stays unlit. */
    final Backlight.Mode backlight;

    LcdFace(Context context, int layout, float x, float y, float width, float height, float k) {
        this(context, layout, x, y, width, height, k, Backlight.Mode.OFF);
    }

    LcdFace(Context context, int layout, float x, float y, float width, float height, float k, Backlight.Mode backlight) {
        this.context = context;
        this.views = new RemoteViews(context.getPackageName(), layout);
        this.centerX = x + width / 2f;
        this.centerY = y + height / 2f;
        this.k = k;
        this.density = context.getResources().getDisplayMetrics().density;
        this.backlight = backlight;
    }

    // --- Print ------------------------------------------------------------------------------------

    final void drawLabel(Label label) {
        String text = DialTexts.get(context, label.slot);
        if (text.isEmpty()) {
            views.setViewVisibility(label.viewId, View.GONE);
            return;
        }
        float h = label.cap * 2.4f;
        float margin = label.cap * 0.5f;        // for the slant, the added line and the shadow
        float[] box = {label.cx - label.maxWidth / 2f - margin, label.cy - h / 2f,
                label.cx + label.maxWidth / 2f + margin, label.cy + h / 2f};
        Bitmap bitmap = bitmap(box);
        Canvas canvas = canvas(bitmap, box);
        Paint paint = printPaint(label.fontId, label.color, label.cap, label.squeeze, label.tracking);
        paint.setTextSkewX(-label.slant);
        if (label.raised) {
            drawRaised(canvas, paint, text, label);
        }
        drawPrint(canvas, paint, text, label.cx, label.cy, label.cap, label.maxWidth, label.bold);
        showImage(label.viewId, bitmap, text, box);
    }

    /** The light and shadow around raised letters. Only Data Bank has any. */
    void drawRaised(Canvas canvas, Paint paint, String text, Label label) {
    }

    final Paint printPaint(int fontId, int color, float cap, float squeeze, float tracking) {
        Paint paint = paint(Fonts.get(context, fontId), color);
        paint.setTextSize(cap / capRatio(paint));
        paint.setTextScaleX(squeeze);
        paint.setFontFeatureSettings("'kern' off");       // the widths were fitted without it
        // Letter spacing is in ems of the squeezed text.
        paint.setLetterSpacing(tracking / paint.getTextSize() / squeeze);
        return paint;
    }

    /** Print centred on (cx, cy), its letters thickened by bold, narrowed if wider than maxWidth. */
    static void drawPrint(Canvas canvas, Paint source, String text, float cx, float cy, float cap, float maxWidth,
                          float bold) {
        Paint paint = new Paint(source);
        float spacing = paint.getLetterSpacing() * paint.getTextSize() * paint.getTextScaleX();
        float width = paint.measureText(text);
        if (width - spacing > maxWidth) {
            float narrower = maxWidth / (width - spacing);
            paint.setTextScaleX(paint.getTextScaleX() * narrower);
            width *= narrower;
            spacing *= narrower;
        }
        if (bold > 0f) {
            paint.setStyle(Paint.Style.FILL_AND_STROKE);
            paint.setStrokeWidth(bold);
            paint.setStrokeJoin(Paint.Join.MITER);
        }
        // Half of the spacing goes before the first letter and half after the last. Slanted letters lean about their
        // baseline, so move them back by half of what their middle leans.
        float lean = paint.getTextSkewX() * cap / 2f;
        canvas.drawText(text, cx - width / 2f + lean, cy + cap / 2f, paint);
    }

    // --- LCD segments -------------------------------------------------------------------------------

    /** Draws segments on the canvas in one colour; called again for each copy of their shadow. */
    interface Segments {
        void draw(Canvas canvas, Paint paint);
    }

    /** Segments over the soft shadow they cast on the LCD's back plate: copies of x, y, opacity. */
    static void drawLit(Canvas canvas, int ink, float[][] shadow, Segments segments) {
        Paint paint = paint(null, ink);
        for (float[] copy : shadow) {
            paint.setColor(ink);
            paint.setAlpha(Math.round(copy[2] * 255f));
            canvas.save();
            canvas.translate(copy[0], copy[1]);
            segments.draw(canvas, paint);
            canvas.restore();
        }
        paint.setColor(ink);
        segments.draw(canvas, paint);
    }

    /** LCD-font characters, each placed by where a full "8" would be inked: from xs[i], top to bottom. */
    final void drawDigits(Canvas canvas, Paint ink, int fontId, String text, float[] xs, float top, float bottom,
                          float squeeze) {
        Paint paint = new Paint(ink);
        paint.setTypeface(Fonts.get(context, fontId));
        float size = bottom - top;
        paint.setTextSize(size);
        paint.setTextScaleX(squeeze);
        for (int i = 0; i < Math.min(text.length(), xs.length); i++) {
            if (text.charAt(i) != ' ') {
                canvas.drawText(text, i, i + 1, xs[i] - SEG_LEFT * size * squeeze, bottom, paint);
            }
        }
    }

    /** The time as shown on the LCD. */
    static final class Clock {
        final String digits;      // hour and minute, four characters, a space for no leading digit
        final boolean pm;         // afternoon, in 12-hour mode
        final String spoken;

        Clock(Context context, ZonedDateTime t) {
            boolean h24 = DateFormat.is24HourFormat(context);
            int shown = h24 ? t.getHour() : (t.getHour() + 11) % 12 + 1;
            digits = String.format(Locale.ROOT, "%2d%02d", shown, t.getMinute());
            pm = !h24 && t.getHour() >= 12;
            spoken = String.format(Locale.ROOT, "%d:%02d%s", shown, t.getMinute(), pm ? " PM" : "");
        }
    }

    /** Month and day as two pairs of digits, without leading zeros. */
    static String monthDay(ZonedDateTime t) {
        return String.format(Locale.ROOT, "%2d%2d", t.getMonthValue(), t.getDayOfMonth());
    }

    // --- Clocks -----------------------------------------------------------------------------------

    /**
     * The seconds window is a small frame that clips its child: an AnalogClock far larger than the
     * face, centred above the window, whose second hand is the wheel of digits.
     */
    final void placeSecondsWheel(float[] window, float radius, float wheelSize) {
        setBox(R.id.sec_window, window);
        float size = wheelSize * k;
        views.setViewLayoutWidth(R.id.sec_wheel, size, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(R.id.sec_wheel, size, TypedValue.COMPLEX_UNIT_DIP);
        place(R.id.sec_wheel, 0f, -radius * k);
    }

    /**
     * Without minute redraws: a TextClock in a condensed system font, right-aligned like the digits.
     * Its box is taller than the digits so the font's ascent and descent fit, and the text size puts
     * the figures' tops and baseline about where the LCD digits' are.
     */
    final void placeTextClock(float left, float right, float top, float bottom) {
        views.setViewVisibility(R.id.time, View.GONE);
        views.setViewVisibility(R.id.time_text, View.VISIBLE);
        float h = bottom - top;
        setBox(R.id.time_text, left, top - 0.3f * h, right, bottom + 0.33f * h);
        views.setTextViewTextSize(R.id.time_text, TypedValue.COMPLEX_UNIT_DIP, h * 1.36f * k);
    }

    // --- Backlight --------------------------------------------------------------------------------
    //
    // Lit or unlit as the setting asks. For Auto the views get both, as RemoteViews' day and night variants, and
    // whoever shows them (the launcher, the app's preview) picks by its own dark mode when it applies them.

    /** An LCD picture, drawn unlit or lit. */
    interface Lcd {
        Bitmap draw(boolean lit);
    }

    final void showLcd(int id, Lcd lcd, String description, float[] box) {
        if (backlight == Backlight.Mode.AUTO) {
            views.setViewVisibility(id, View.VISIBLE);
            views.setIcon(id, "setImageIcon", Icon.createWithBitmap(lcd.draw(false)), Icon.createWithBitmap(lcd.draw(true)));
            views.setContentDescription(id, description);
            setBox(id, box);
        } else {
            showImage(id, lcd.draw(backlight == Backlight.Mode.ON), description, box);
        }
    }

    /** The painted watch, unlit or lit. */
    final void showWatch(int id, int unlit, int lit) {
        if (backlight == Backlight.Mode.AUTO) {
            views.setIcon(id, "setImageIcon", Icon.createWithResource(context, unlit), Icon.createWithResource(context, lit));
        } else {
            views.setImageViewResource(id, backlight == Backlight.Mode.ON ? lit : unlit);
        }
    }

    /** A colour set with a view's method that takes one, such as setTextColor. */
    final void setLcdColor(int id, String method, int unlit, int lit) {
        if (backlight == Backlight.Mode.AUTO) {
            views.setColorInt(id, method, unlit, lit);
        } else {
            views.setInt(id, method, backlight == Backlight.Mode.ON ? lit : unlit);
        }
    }

    /** A tint set with a view's method that takes a ColorStateList, such as an AnalogClock's hand tints. */
    final void setLcdTint(int id, String method, int unlit, int lit) {
        if (backlight == Backlight.Mode.AUTO) {
            views.setColorStateList(id, method, ColorStateList.valueOf(unlit), ColorStateList.valueOf(lit));
        } else {
            views.setColorStateList(id, method, ColorStateList.valueOf(backlight == Backlight.Mode.ON ? lit : unlit));
        }
    }

    // --- Helpers ----------------------------------------------------------------------------------

    final Bitmap bitmap(float[] box) {
        return Bitmap.createBitmap(px(box[2] - box[0]), px(box[3] - box[1]), Bitmap.Config.ARGB_8888);
    }

    /** A canvas that draws in the geometry's units, with the box's corner at the bitmap's. */
    final Canvas canvas(Bitmap bitmap, float[] box) {
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(k * density, k * density);
        canvas.translate(-box[0], -box[1]);
        return canvas;
    }

    final void showImage(int id, Bitmap bitmap, String description, float[] box) {
        views.setViewVisibility(id, View.VISIBLE);
        views.setImageViewBitmap(id, bitmap);
        views.setContentDescription(id, description);
        setBox(id, box);
    }

    final void setBox(int id, float[] box) {
        setBox(id, box[0], box[1], box[2], box[3]);
    }

    /** Sizes a view to the box and centres it there. */
    final void setBox(int id, float l, float t, float r, float b) {
        views.setViewLayoutWidth(id, (r - l) * k, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(id, (b - t) * k, TypedValue.COMPLEX_UNIT_DIP);
        place(id, ((l + r) / 2f - centerX) * k, ((t + b) / 2f - centerY) * k);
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

    static Paint paint(Typeface typeface, int color) {
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG | Paint.LINEAR_TEXT_FLAG);
        if (typeface != null) {
            paint.setTypeface(typeface);
        }
        paint.setColor(color);
        return paint;
    }

    /** Cap height per unit of text size. */
    private static float capRatio(Paint paint) {
        float old = paint.getTextSize();
        paint.setTextSize(1000f);
        Rect caps = new Rect();
        paint.getTextBounds("H", 0, 1, caps);
        paint.setTextSize(old);
        return caps.height() / 1000f;
    }
}
