package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.WorldGeometry.*;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.text.format.DateFormat;
import android.util.TypedValue;
import android.view.View;
import android.widget.RemoteViews;

import java.time.ZonedDateTime;
import java.time.format.TextStyle;
import java.util.Locale;

/**
 * Builds the World Time face. The widget and the in-app preview both use it.
 *
 * <p>Positions are in reference-photo pixels (see tools/gen_world.py and WorldGeometry), scaled
 * by k dp per pixel. The static face is a vector drawable. Two AnalogClocks run by themselves in
 * the launcher: the small dial's LCD hands, and the seconds, whose digits ride on a wheel turned
 * by a second hand behind a clipping window. Everything else (time, day and date, city, map and
 * the printed text) is drawn here into bitmaps, because the launcher can't load the app's fonts.
 */
public final class WorldFace {

    /** The hands' drawables are made at this many dp per pixel; AnalogClock only scales down. */
    private static final float MAX_K = Math.min(SEC_UNIT_DP, DIAL_UNIT_DP) * 0.99f;

    private static final int INK = 0xFF1F2124;
    private static final int LAND = 0xFF80867F;
    private static final int PRINT = 0xFFE8E9EA;
    private static final int ENGRAVE = 0xFF17181A;
    private static final int GRID = 0x995C6058;
    private static final int LCD = 0xFFB9BCB0;

    private static final float FACE_CX = FACE_X + FACE_W / 2f;
    private static final float FACE_CY = FACE_Y + FACE_H / 2f;

    /** A line of printed text: centre, cap height, the widest it may be, and its look. */
    private static final class Label {
        final int viewId;
        final DialTexts.Slot slot;
        final float cx, cy, cap, maxWidth, scaleX, spacing;
        final int color;

        Label(int viewId, DialTexts.Slot slot, float cx, float cy, float cap, float maxWidth, float scaleX,
              float spacing, int color) {
            this.viewId = viewId;
            this.slot = slot;
            this.cx = cx;
            this.cy = cy;
            this.cap = cap;
            this.maxWidth = maxWidth;
            this.scaleX = scaleX;
            this.spacing = spacing;
            this.color = color;
        }
    }

    // Sizes and spacing measured from the reference photo.
    private static final Label[] LABELS = {
            new Label(R.id.text_top, DialTexts.WORLD_TOP, 289f, 173.5f, 14f, 200f, 1f, 0.08f, ENGRAVE),
            new Label(R.id.text_brand, DialTexts.WORLD_BRAND, 368.5f, 265f, 17.5f, 150f, 0.84f, 0f, PRINT),
            new Label(R.id.text_alarms, DialTexts.WORLD_ALARMS, 217.5f, 261f, 12f, 140f, 0.96f, 0f, PRINT),
            new Label(R.id.text_wr, DialTexts.WORLD_WR, 198f, 459f, 11.5f, 150f, 1f, 0f, PRINT),
            new Label(R.id.text_battery, DialTexts.WORLD_BATTERY, 285f, 592f, 14f, 280f, 0.76f, 0f, PRINT),
            new Label(R.id.text_bottom, DialTexts.WORLD_BOTTOM, 290f, 677.5f, 15f, 200f, 0.97f, 0f, ENGRAVE),
    };

    private final Context context;
    private final RemoteViews views;
    private final float k;        // dp per reference pixel
    private final float density;

    private WorldFace(Context context, RemoteViews views, float k) {
        this.context = context;
        this.views = views;
        this.k = k;
        this.density = context.getResources().getDisplayMetrics().density;
    }

    /** dp per reference pixel for a widget of the given size. */
    static float scaleFor(float widthDp, float heightDp) {
        return Math.min(Math.min(widthDp / FACE_W, heightDp / FACE_H), MAX_K);
    }

    /**
     * The whole face. With lcdTime false the time is a TextClock in a system font, for when the
     * app may not redraw it every minute.
     */
    public static RemoteViews build(Context context, float widthDp, float heightDp, boolean lcdTime) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_world);
        WorldFace face = new WorldFace(context, views, scaleFor(widthDp, heightDp));
        ZonedDateTime now = displayTime();
        face.setBox(R.id.face, FACE_X, FACE_Y, FACE_X + FACE_W, FACE_Y + FACE_H);
        for (Label label : LABELS) {
            face.drawLabel(label);
        }
        face.drawCity(now);
        face.drawMap(now);
        face.drawDayDate(now);
        if (lcdTime) {
            face.drawTime(now);
            views.setViewVisibility(R.id.time_text, View.GONE);
        } else {
            views.setViewVisibility(R.id.time, View.GONE);
            face.placeTextClock();
        }
        float r = DIAL_SIZE / 2f;
        face.setBox(R.id.dial, DIAL_CX - r, DIAL_CY - r, DIAL_CX + r, DIAL_CY + r);
        face.placeSecondsWheel();
        return views;
    }

    /** What changes from one minute to the next; with the hour's first minutes, the offset too (DST). */
    public static RemoteViews buildMinute(Context context, float widthDp, float heightDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_world);
        WorldFace face = new WorldFace(context, views, scaleFor(widthDp, heightDp));
        ZonedDateTime now = displayTime();
        face.drawTime(now);
        face.drawDayDate(now);
        if (now.getMinute() % 15 == 0) {
            face.drawCity(now);
            face.drawMap(now);
        }
        return views;
    }

    /**
     * The minute to show. Minute redraws are asked for a moment before the minute turns, and the
     * seconds wheel rounds to the nearest second, so look a second ahead.
     */
    static ZonedDateTime displayTime() {
        return ZonedDateTime.now().plusSeconds(1);
    }

    // --- Live text ------------------------------------------------------------------------------

    private void drawTime(ZonedDateTime t) {
        boolean h24 = DateFormat.is24HourFormat(context);
        int hour = t.getHour();
        int shown = h24 ? hour : (hour % 12 == 0 ? 12 : hour % 12);
        String digits = (shown < 10 ? " " : Integer.toString(shown / 10)) + shown % 10
                + t.getMinute() / 10 + t.getMinute() % 10;

        float l = MAIN_L, top = MAIN_T, r = SEC_WIN_L, b = MAIN_B;
        Bitmap bitmap = bitmap(l, top, r, b);
        Canvas canvas = canvas(bitmap, l, top);
        Paint seg = paint(Fonts.get(context, R.font.dial_lcd_bold), INK);
        float size = TIME_BOTTOM - TIME_TOP;
        seg.setTextSize(size);
        seg.setTextScaleX(TIME_SQUEEZE);
        float[] xs = {TIME_X0, TIME_X1, TIME_X2, TIME_X3};
        for (int i = 0; i < 4; i++) {
            char c = digits.charAt(i);
            if (c != ' ') {
                canvas.drawText(String.valueOf(c), xs[i] - 62f / 1000f * size * TIME_SQUEEZE, TIME_BOTTOM, seg);
            }
        }
        canvas.drawText(":", COLON_CX - 100f / 1000f * size * TIME_SQUEEZE, TIME_BOTTOM, seg);

        if (!h24 && hour >= 12) {
            Paint pm = paint(Fonts.get(context, R.font.archivo_expanded_semibold), INK);
            pm.setTextSize(PM_CAP / capRatio(pm));
            pm.setTextScaleX(1.06f);
            pm.setTextAlign(Paint.Align.CENTER);
            canvas.drawText("PM", PM_CX, PM_CY + PM_CAP / 2f, pm);
        }
        String spoken = String.format(Locale.ROOT, "%d:%02d%s", shown, t.getMinute(), !h24 && hour >= 12 ? " PM" : "");
        showImage(R.id.time, bitmap, spoken, l, top, r, b);
    }

    private void drawDayDate(ZonedDateTime t) {
        float l = DAY_L, top = DAY_T, r = DAY_R, b = DAY_B;
        Bitmap bitmap = bitmap(l, top, r, b);
        Canvas canvas = canvas(bitmap, l, top);

        // The watch shows the day in English and the date month first, as here.
        String day = t.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.US).toUpperCase(Locale.US);
        Paint dayPaint = paint(Fonts.get(context, R.font.dial_lcd), INK);
        float size = DAY_BOTTOM - DAY_TOP;
        dayPaint.setTextSize(size);
        dayPaint.setTextScaleX(DAY_SQUEEZE);
        for (int i = 0; i < Math.min(3, day.length()); i++) {
            canvas.drawText(day.substring(i, i + 1), DAY_X + i * DAY_PITCH - 62f / 1000f * size * DAY_SQUEEZE,
                    DAY_BOTTOM, dayPaint);
        }

        Paint datePaint = paint(Fonts.get(context, R.font.dial_lcd), INK);
        float dsize = DATE_BOTTOM - DATE_TOP;
        datePaint.setTextSize(dsize);
        datePaint.setTextScaleX(DATE_SQUEEZE);
        int month = t.getMonthValue(), dom = t.getDayOfMonth();
        float inkOffset = 62f / 1000f * dsize * DATE_SQUEEZE;
        if (month >= 10) {
            canvas.drawText("1", DATE_X0 - inkOffset, DATE_BOTTOM, datePaint);
        }
        canvas.drawText(Integer.toString(month % 10), DATE_X1 - inkOffset, DATE_BOTTOM, datePaint);
        if (dom >= 10) {
            canvas.drawText(Integer.toString(dom / 10), DATE_X3 - inkOffset, DATE_BOTTOM, datePaint);
        }
        canvas.drawText(Integer.toString(dom % 10), DATE_X4 - inkOffset, DATE_BOTTOM, datePaint);
        // A short dash between the month and the day.
        float inkW = 692f / 1000f * dsize * DATE_SQUEEZE;
        float dashCx = (DATE_X1 + inkW + DATE_X3) / 2f;
        float dashScale = 0.6f;
        datePaint.setTextScaleX(dashScale);
        canvas.drawText("-", dashCx - 407.5f / 1000f * dsize * dashScale, DATE_BOTTOM, datePaint);

        showImage(R.id.day_date, bitmap, day + " " + month + "-" + dom, l, top, r, b);
    }

    /** City of the device's time zone and its UTC offset, in the window above the map. */
    private void drawCity(ZonedDateTime t) {
        Zones.Place place = Zones.current(context);
        float l = CITY_L, top = CITY_T, r = CITY_R, b = CITY_B;
        Bitmap bitmap = bitmap(l, top, r, b);
        Canvas canvas = canvas(bitmap, l, top);
        Paint paint = paint(Fonts.get(context, R.font.michroma), INK);
        paint.setTextAlign(Paint.Align.CENTER);
        float mid = (top + b) / 2f;
        String offset = Zones.offsetLabel(t.getOffset());
        drawFitted(canvas, paint, place.name, (l + r) / 2f, (top + mid) / 2f, CITY_LINE_CAP, r - l - 10f);
        drawFitted(canvas, paint, offset, (l + r) / 2f, (mid + b) / 2f, CITY_LINE_CAP, r - l - 10f);
        showImage(R.id.city, bitmap, place.name + ", " + offset, l, top, r, b);
    }

    /** Land in grey, the time zone's band of it dark, a dotted grid, and the city marked. */
    private void drawMap(ZonedDateTime t) {
        float l = MAP_L, top = MAP_T, r = MAP_R, b = MAP_B;
        Bitmap bitmap = bitmap(l, top, r, b);
        Canvas canvas = canvas(bitmap, l, top);
        Path window = new Path();
        window.addRoundRect(new RectF(l, top, r, b), 7f, 7f, Path.Direction.CW);
        canvas.clipPath(window);

        Drawable land = context.getDrawable(R.drawable.world_land).mutate();
        // The drawable spans the whole globe in degrees: lon -180..180, lat 90..-90. Draw it in
        // device pixels so its integer bounds stay exact enough.
        float s = k * density;
        canvas.save();
        canvas.scale(1f / s, 1f / s);
        Rect globe = new Rect(Math.round((MAP_X0 - 180f * MAP_K) * s), Math.round((MAP_Y0 - 90f * MAP_KY) * s),
                Math.round((MAP_X0 + 180f * MAP_K) * s), Math.round((MAP_Y0 + 90f * MAP_KY) * s));
        land.setBounds(globe);
        land.setTint(LAND);
        land.draw(canvas);
        float offsetHours = t.getOffset().getTotalSeconds() / 3600f;
        float bandL = (MAP_X0 + (offsetHours * 15f - 7.5f) * MAP_K) * s;
        float bandR = (MAP_X0 + (offsetHours * 15f + 7.5f) * MAP_K) * s;
        canvas.save();
        canvas.clipRect(bandL, top * s, bandR, b * s);
        land.setTint(INK);
        land.draw(canvas);
        canvas.restore();
        canvas.restore();

        Paint grid = paint(null, GRID);
        for (int lon = -150; lon <= 150; lon += 30) {
            float x = MAP_X0 + lon * MAP_K;
            for (float y = top + 1.5f; y < b; y += 2.6f) {
                canvas.drawRect(x - 0.45f, y, x + 0.45f, y + 0.9f, grid);
            }
        }
        for (int lat = -30; lat <= 60; lat += 30) {
            float y = MAP_Y0 - lat * MAP_KY;
            if (lat == 0) {
                canvas.drawRect(l, y - 0.45f, r, y + 0.45f, grid);
                continue;
            }
            for (float x = l + 1.5f; x < r; x += 2.6f) {
                canvas.drawRect(x, y - 0.45f, x + 0.9f, y + 0.45f, grid);
            }
        }

        Zones.Place place = Zones.current(context);
        if (place.hasLocation) {
            float x = MAP_X0 + place.lon * MAP_K, y = MAP_Y0 - place.lat * MAP_KY;
            Paint ring = paint(null, INK);
            canvas.drawRect(x - 2.6f, y - 2.6f, x + 2.6f, y + 2.6f, ring);
            canvas.drawRect(x - 1.3f, y - 1.3f, x + 1.3f, y + 1.3f, paint(null, LCD));
        }
        showImage(R.id.map, bitmap, context.getString(R.string.world_map_description, place.name), l, top, r, b);
    }

    private void drawLabel(Label label) {
        String text = DialTexts.get(context, label.slot);
        if (text.isEmpty()) {
            views.setViewVisibility(label.viewId, View.GONE);
            return;
        }
        float h = label.cap * 2.4f;
        float l = label.cx - label.maxWidth / 2f, top = label.cy - h / 2f;
        float r = label.cx + label.maxWidth / 2f, b = label.cy + h / 2f;
        Bitmap bitmap = bitmap(l, top, r, b);
        Canvas canvas = canvas(bitmap, l, top);
        Paint paint = paint(Fonts.get(context, R.font.archivo_expanded_bold), label.color);
        paint.setTextScaleX(label.scaleX);
        paint.setLetterSpacing(label.spacing);
        paint.setTextAlign(Paint.Align.CENTER);
        drawFitted(canvas, paint, text, label.cx, label.cy, label.cap, label.maxWidth * 0.96f);
        showImage(label.viewId, bitmap, text, l, top, r, b);
    }

    /** Text centred on (cx, cy) at the given cap height, narrowed if it is wider than maxWidth. */
    private static void drawFitted(Canvas canvas, Paint paint, String text, float cx, float cy, float cap,
                                   float maxWidth) {
        float size = cap / capRatio(paint);
        paint.setTextSize(size);
        float w = paint.measureText(text);
        if (w > maxWidth) {
            paint.setTextScaleX(paint.getTextScaleX() * maxWidth / w);
        }
        canvas.drawText(text, cx, cy + cap / 2f, paint);
    }

    // --- Clocks -----------------------------------------------------------------------------------

    /**
     * The seconds window is a small frame that clips its child: an AnalogClock far larger than the
     * face, centred above the window, whose second hand is the wheel of digits.
     */
    private void placeSecondsWheel() {
        setBox(R.id.sec_window, SEC_WIN_L, SEC_WIN_T, SEC_WIN_R, SEC_WIN_B);
        float wcx = (SEC_WIN_L + SEC_WIN_R) / 2f, wcy = (SEC_WIN_T + SEC_WIN_B) / 2f;
        float size = SEC_WHEEL_SIZE * k;
        views.setViewLayoutWidth(R.id.sec_wheel, size, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(R.id.sec_wheel, size, TypedValue.COMPLEX_UNIT_DIP);
        place(R.id.sec_wheel, (SEC_WHEEL_CX - wcx) * k, (SEC_WHEEL_CY - wcy) * k);
    }

    /** Without minute redraws: a TextClock in a condensed system font, right-aligned like the digits. */
    private void placeTextClock() {
        float l = MAIN_L + 30f, top = MAIN_T, r = SEC_WIN_L - 2f, b = MAIN_B;
        views.setViewVisibility(R.id.time_text, View.VISIBLE);
        setBox(R.id.time_text, l, top, r, b);
        views.setTextViewTextSize(R.id.time_text, TypedValue.COMPLEX_UNIT_DIP, (TIME_BOTTOM - TIME_TOP) * 1.2f * k);
    }

    // --- Helpers ----------------------------------------------------------------------------------

    private Bitmap bitmap(float l, float t, float r, float b) {
        return Bitmap.createBitmap(px(r - l), px(b - t), Bitmap.Config.ARGB_8888);
    }

    /** A canvas that draws in reference pixels, with (l, t) at the bitmap's corner. */
    private Canvas canvas(Bitmap bitmap, float l, float t) {
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(k * density, k * density);
        canvas.translate(-l, -t);
        return canvas;
    }

    private void showImage(int id, Bitmap bitmap, String description, float l, float t, float r, float b) {
        views.setViewVisibility(id, View.VISIBLE);
        views.setImageViewBitmap(id, bitmap);
        views.setContentDescription(id, description);
        setBox(id, l, t, r, b);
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
