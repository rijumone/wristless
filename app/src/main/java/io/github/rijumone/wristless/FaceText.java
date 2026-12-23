package io.github.rijumone.wristless;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.util.TypedValue;
import android.view.View;
import android.widget.RemoteViews;

import java.time.LocalDate;
import java.time.ZoneId;

/**
 * Printed text on the analog faces. The launcher draws widgets in its own process and can't load
 * fonts bundled with the app, so each line of dial text and the date are rendered here into
 * bitmaps with the right fonts, then sized and placed over the dial.
 *
 * <p>Positions are in the faces' 400-unit viewport, relative to the dial centre (y down); u is dp
 * per unit. Every image view sits centred in a FrameLayout and is moved with margins.
 */
final class FaceText {

    /** Leave a little room in each text box so rounding never clips the last letter. */
    private static final float FIT = 0.94f;

    /** A line of dial text: its box, the cap height to match, and how it is aligned. */
    static final class Line {
        final int viewId;
        final int fontRes;
        final DialTexts.Slot slot;
        final float left;      // box left edge (units)
        final float width;     // box width (units)
        final float capCentreY;
        final float capHeight;
        final Paint.Align align;

        Line(int viewId, int fontRes, DialTexts.Slot slot, float left, float width, float capCentreY,
             float capHeight, Paint.Align align) {
            this.viewId = viewId;
            this.fontRes = fontRes;
            this.slot = slot;
            this.left = left;
            this.width = width;
            this.capCentreY = capCentreY;
            this.capHeight = capHeight;
            this.align = align;
        }
    }

    private FaceText() {
    }

    /** Draws each line in its box; an empty line hides its view. */
    static void drawLines(Context context, RemoteViews views, Line[] lines, int color, float u, float density) {
        for (Line line : lines) {
            String text = DialTexts.get(context, line.slot);
            if (text.isEmpty()) {
                views.setViewVisibility(line.viewId, View.GONE);
                continue;
            }
            Paint paint = paint(context, line.fontRes, color);
            float capRatio = capRatio(paint);

            // Match the reference cap height, shrinking the text if it is too wide for its box.
            float size = line.capHeight * u / capRatio;
            paint.setTextSize(size);
            float boxW = line.width * u;
            float textW = paint.measureText(text);
            if (textW > boxW * FIT) {
                size *= boxW * FIT / textW;
                paint.setTextSize(size);
            }

            // The image spans ascent to descent; put the caps' centre on the target line.
            Paint.FontMetrics fm = paint.getFontMetrics();
            float boxH = fm.descent - fm.ascent;
            float capH = capRatio * size;
            float boxCentreBelowCapCentre = (fm.ascent + fm.descent) / 2f + capH / 2f;

            Bitmap bitmap = Bitmap.createBitmap(px(boxW, density), px(boxH, density), Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(bitmap);
            canvas.scale(density, density);
            paint.setTextAlign(line.align);
            float x = line.align == Paint.Align.CENTER ? boxW / 2f
                    : line.align == Paint.Align.RIGHT ? boxW : 0f;
            canvas.drawText(text, x, -fm.ascent, paint);

            showImage(views, line.viewId, bitmap, text, boxW, boxH,
                    (line.left + line.width / 2f) * u, line.capCentreY * u + boxCentreBelowCapCentre);
        }
    }

    /** The day of the month, centred in a date aperture (box and centre in units). */
    static void drawDate(Context context, ZoneId zone, RemoteViews views, int viewId, int fontRes, int ink, float centreX,
                         float apertureW, float apertureH, float capShare, float u, float density) {
        String day = Integer.toString(LocalDate.now(zone).getDayOfMonth());
        float boxW = apertureW * u;
        float boxH = apertureH * u;
        Paint paint = paint(context, fontRes, ink);
        float capRatio = capRatio(paint);
        float size = capShare * boxH / capRatio;
        paint.setTextSize(size);
        float textW = paint.measureText(day);
        if (textW > boxW * 0.9f) {
            size *= boxW * 0.9f / textW;
            paint.setTextSize(size);
        }
        Bitmap bitmap = Bitmap.createBitmap(px(boxW, density), px(boxH, density), Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(density, density);
        paint.setTextAlign(Paint.Align.CENTER);
        canvas.drawText(day, boxW / 2f, boxH / 2f + capRatio * size / 2f, paint);
        showImage(views, viewId, bitmap, day, boxW, boxH, centreX * u, 0f);
    }

    /**
     * Text in a window, such as the day beside the date: squeeze narrows or widens the letters, which
     * narrow further if they don't fit (box and centre in units).
     */
    static void drawWindow(Context context, RemoteViews views, int viewId, int fontRes, int ink, String text,
                           float centreX, float w, float h, float capHeight, float squeeze, float u, float density) {
        float boxW = w * u;
        float boxH = h * u;
        Paint paint = paint(context, fontRes, ink);
        float capRatio = capRatio(paint);
        paint.setTextSize(capHeight * u / capRatio);
        paint.setTextScaleX(Math.min(squeeze, boxW * FIT / paint.measureText(text)));
        Bitmap bitmap = Bitmap.createBitmap(px(boxW, density), px(boxH, density), Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(density, density);
        paint.setTextAlign(Paint.Align.CENTER);
        canvas.drawText(text, boxW / 2f, (boxH + capHeight * u) / 2f, paint);
        showImage(views, viewId, bitmap, text, boxW, boxH, centreX * u, 0f);
    }

    static void showImage(RemoteViews views, int id, Bitmap bitmap, String description,
                          float wDp, float hDp, float centreX, float centreY) {
        views.setViewVisibility(id, View.VISIBLE);
        views.setImageViewBitmap(id, bitmap);
        views.setContentDescription(id, description);
        views.setViewLayoutWidth(id, wDp, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(id, hDp, TypedValue.COMPLEX_UNIT_DIP);
        place(views, id, centreX, centreY);
    }

    /** Moves a view centred in the frame so that its centre lands at (x, y) dp from the frame centre. */
    static void place(RemoteViews views, int id, float x, float y) {
        int dp = TypedValue.COMPLEX_UNIT_DIP;
        views.setViewLayoutMargin(id, RemoteViews.MARGIN_START, Math.max(x, 0f), dp);
        views.setViewLayoutMargin(id, RemoteViews.MARGIN_END, Math.max(-x, 0f), dp);
        views.setViewLayoutMargin(id, RemoteViews.MARGIN_TOP, Math.max(y, 0f), dp);
        views.setViewLayoutMargin(id, RemoteViews.MARGIN_BOTTOM, Math.max(-y, 0f), dp);
    }

    static Paint paint(Context context, int fontRes, int color) {
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.SUBPIXEL_TEXT_FLAG);
        paint.setTypeface(Fonts.get(context, fontRes));
        paint.setColor(color);
        return paint;
    }

    /** Cap height per unit of text size. */
    static float capRatio(Paint paint) {
        paint.setTextSize(100f);
        Rect caps = new Rect();
        paint.getTextBounds("H", 0, 1, caps);
        return caps.height() / 100f;
    }

    static int px(float dp, float density) {
        return Math.max(1, Math.round(dp * density));
    }
}
