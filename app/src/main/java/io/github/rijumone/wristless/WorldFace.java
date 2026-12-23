package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.WorldGeometry.*;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.drawable.Drawable;
import android.view.View;
import android.widget.RemoteViews;

import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.format.TextStyle;
import java.util.Locale;

/**
 * Builds the World Time face. The widget and the in-app preview both use it.
 *
 * <p>The watch itself is a painted bitmap (tools/gen_world.py). Two AnalogClocks run by themselves in
 * the launcher: the small dial's LCD hands, and the seconds, whose digits ride on a wheel turned
 * by a second hand behind a clipping window. Everything else (time, day and date, city, map and
 * the printed text) is drawn here into bitmaps.
 *
 * <p>With the backlight on, the LCDs glow amber: the watch is the lit picture, the segments and the hands are dark
 * brown, and the ghosts of the time's unlit segments show faintly (the lit picture has the other ones).
 */
public final class WorldFace extends LcdFace {

    /** The hands' drawables are made at this many dp per pixel; AnalogClock only scales down. */
    private static final float MAX_K = Math.min(SEC_UNIT_DP, DIAL_UNIT_DP) * 0.99f;

    /** Corner radius of the map's window and of the colon's dots. */
    private static final float MAP_RADIUS = 9f, COLON_RADIUS = 2.2f;

    /** The digits each place of the time can show, for the ghosts of their segments. */
    private static final String[] TIME_GHOSTS = {"12", "0123456789", "012345", "0123456789"};

    private static final String[] HAND_TINTS = {"setHourHandTintList", "setMinuteHandTintList", "setSecondHandTintList"};

    private WorldFace(Context context, float widthDp, float heightDp) {
        super(context, R.layout.widget_world, FACE_X, FACE_Y, FACE_W, FACE_H, scaleFor(widthDp, heightDp),
                Backlight.get(context, Face.WORLD));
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
        WorldFace face = new WorldFace(context, widthDp, heightDp);
        ZonedDateTime now = displayTime(Zones.of(context, Face.WORLD));
        String zone = Zones.forViews(context, Face.WORLD);
        face.views.setString(R.id.time_text, "setTimeZone", zone);
        face.views.setString(R.id.dial, "setTimeZone", zone);
        face.setBox(R.id.face, FACE_X, FACE_Y, FACE_X + FACE_W, FACE_Y + FACE_H);
        face.showWatch(R.id.face, R.drawable.world_face_smooth, R.drawable.world_face_lit_smooth);
        for (Label label : LABELS) {
            face.drawLabel(label);
        }
        face.drawCity(now);
        face.drawMap(now);
        face.drawDayDate(now);
        if (lcdTime) {
            face.drawTime(now);
            face.views.setViewVisibility(R.id.time_text, View.GONE);
        } else {
            face.placeTextClock(TIME_BOX[0], SEC_WIN[0] - 3f, TIME_TOP, TIME_BOTTOM);
            face.setLcdColor(R.id.time_text, "setTextColor", INK, LIT_INK);
        }
        face.setBox(R.id.dial, DIAL_BOX);
        face.placeSecondsWheel(SEC_WIN, SEC_WHEEL_R, SEC_WHEEL_SIZE);
        // The hands' drawables are in INK; a tint in its place keeps their shadows' opacity.
        for (String tint : HAND_TINTS) {
            face.setLcdTint(R.id.dial, tint, INK, LIT_INK);
        }
        face.setLcdTint(R.id.sec_wheel, "setSecondHandTintList", INK, LIT_INK);
        return face.views;
    }

    /** What changes from one minute to the next; with the hour's first minutes, the offset too (DST). */
    public static RemoteViews buildMinute(Context context, float widthDp, float heightDp) {
        WorldFace face = new WorldFace(context, widthDp, heightDp);
        ZonedDateTime now = displayTime(Zones.of(context, Face.WORLD));
        face.drawTime(now);
        face.drawDayDate(now);
        if (now.getMinute() % 15 == 0) {
            face.drawCity(now);
            face.drawMap(now);
        }
        return face.views;
    }

    /**
     * The minute to show. Minute redraws are asked for a moment before the minute turns, and the
     * seconds wheel rounds to the nearest second, so look a second ahead.
     */
    static ZonedDateTime displayTime(ZoneId zone) {
        return ZonedDateTime.now(zone).plusSeconds(1);
    }

    // --- Live text ------------------------------------------------------------------------------

    private void drawTime(ZonedDateTime t) {
        Clock clock = new Clock(context, t);
        showLcd(R.id.time, lit -> timeBitmap(clock, lit), clock.spoken, TIME_BOX);
    }

    private Bitmap timeBitmap(Clock clock, boolean lit) {
        int ink = lit ? LIT_INK : INK;
        Bitmap bitmap = bitmap(TIME_BOX);
        Canvas canvas = canvas(bitmap, TIME_BOX);
        Paint pm = printPaint(R.font.michroma, ink, PM_CAP, PM_SQUEEZE, 0f);
        if (lit) {
            // Every segment once, in a layer that is faint as a whole.
            canvas.saveLayerAlpha(null, Math.round(GHOST * 255f));
            Paint ghost = paint(null, ink);
            for (int i = 0; i < TIME_GHOSTS.length; i++) {
                for (char digit : TIME_GHOSTS[i].toCharArray()) {
                    drawDigits(canvas, ghost, R.font.dial_lcd_bold, String.valueOf(digit), new float[]{TIME_X[i]},
                            TIME_TOP, TIME_BOTTOM, 1f);
                }
            }
            drawPrint(canvas, pm, "PM", PM_CX, PM_CY, PM_CAP, TIME_BOX[2], PM_BOLD);
            canvas.restore();
        }
        drawLit(canvas, ink, SEG_SHADOW, (c, paint) -> {
            drawDigits(c, paint, R.font.dial_lcd_bold, clock.digits, TIME_X, TIME_TOP, TIME_BOTTOM, 1f);
            for (float[] dot : COLON) {
                c.drawRoundRect(dot[0], dot[1], dot[2], dot[3], COLON_RADIUS, COLON_RADIUS, paint);
            }
        });
        if (clock.pm) {
            drawPrint(canvas, pm, "PM", PM_CX, PM_CY, PM_CAP, TIME_BOX[2], PM_BOLD);
        }
        return bitmap;
    }

    private void drawDayDate(ZonedDateTime t) {
        // The watch shows the day in English and the date month first, as here.
        String day = t.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.US).toUpperCase(Locale.US);
        showLcd(R.id.day_date, lit -> dayDateBitmap(t, day, lit),
                day + " " + t.getMonthValue() + "-" + t.getDayOfMonth(), DAY_BOX);
    }

    private Bitmap dayDateBitmap(ZonedDateTime t, String day, boolean lit) {
        Bitmap bitmap = bitmap(DAY_BOX);
        Canvas canvas = canvas(bitmap, DAY_BOX);
        Paint ink = paint(null, lit ? LIT_INK : INK);
        float[] xs = {DAY_X, DAY_X + DAY_PITCH, DAY_X + 2 * DAY_PITCH};
        drawDigits(canvas, ink, R.font.dial_lcd, day, xs, DAY_TOP, DAY_BOTTOM, 1f);
        drawDigits(canvas, ink, R.font.dial_lcd_bold, monthDay(t), DATE_X, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE);
        canvas.drawRect(DATE_DASH[0], DATE_DASH[1], DATE_DASH[2], DATE_DASH[3], ink);
        return bitmap;
    }

    /** City of the face's time zone and its UTC offset, in the window above the map. */
    private void drawCity(ZonedDateTime t) {
        Zones.Place place = Zones.place(context, t.getZone());
        String offset = Zones.offsetLabel(t.getOffset());
        showLcd(R.id.city, lit -> cityBitmap(place, offset, lit), place.name + ", " + offset, CITY_WIN);
    }

    private Bitmap cityBitmap(Zones.Place place, String offset, boolean lit) {
        Bitmap bitmap = bitmap(CITY_WIN);
        Canvas canvas = canvas(bitmap, CITY_WIN);
        Paint paint = printPaint(R.font.michroma, lit ? LIT_INK : INK, CITY_CAP, CITY_SQUEEZE, CITY_TRACKING);
        float cx = (CITY_WIN[0] + CITY_WIN[2]) / 2f;
        drawPrint(canvas, paint, place.name.toUpperCase(Locale.ROOT), cx, CITY_Y[0], CITY_CAP, CITY_MAX_W, CITY_BOLD);
        drawPrint(canvas, paint, offset, cx, CITY_Y[1], CITY_CAP, CITY_MAX_W, CITY_BOLD);
        return bitmap;
    }

    /** Land in grey, the time zone's band of it dark, a dotted grid, and the city marked. */
    private void drawMap(ZonedDateTime t) {
        Zones.Place place = Zones.place(context, t.getZone());
        showLcd(R.id.map, lit -> mapBitmap(t, place, lit), context.getString(R.string.world_map_description, place.name),
                MAP_WIN);
    }

    private Bitmap mapBitmap(ZonedDateTime t, Zones.Place place, boolean lit) {
        int ink = lit ? LIT_INK : INK;
        float l = MAP_WIN[0], top = MAP_WIN[1], r = MAP_WIN[2], b = MAP_WIN[3];
        Bitmap bitmap = bitmap(MAP_WIN);
        Canvas canvas = canvas(bitmap, MAP_WIN);
        Path window = new Path();
        window.addRoundRect(new RectF(l, top, r, b), MAP_RADIUS, MAP_RADIUS, Path.Direction.CW);
        canvas.clipPath(window);

        // The drawable is as large as the window. Draw it in device pixels, so that its integer bounds are exact.
        Drawable land = context.getDrawable(R.drawable.world_land).mutate();
        land.setBounds(new Rect(0, 0, bitmap.getWidth(), bitmap.getHeight()));
        float zone = t.getOffset().getTotalSeconds() / 240f;        // degrees
        drawLand(canvas, land, lit ? LIT_LAND : LAND, l, r);
        drawLand(canvas, land, ink, along(MAP_LON, zone - 7.5f), along(MAP_LON, zone + 7.5f));

        Paint grid = paint(null, lit ? LIT_GRID : GRID);
        for (float x : MAP_GRID_X) {
            for (float y = top + 2f; y < b - 1f; y += 2.1f) {
                canvas.drawRect(x - 0.4f, y, x + 0.4f, y + 0.9f, grid);
            }
        }
        for (float y : MAP_GRID_Y) {
            for (float x = l + 2f; x < r - 1f; x += 2.1f) {
                canvas.drawRect(x, y - 0.4f, x + 0.9f, y + 0.4f, grid);
            }
        }
        canvas.drawRect(l, EQUATOR_Y - 0.5f, r, EQUATOR_Y + 0.5f, grid);

        if (place.hasLocation) {
            float x = along(MAP_LON, place.lon), y = along(MAP_LAT, place.lat);
            canvas.drawRect(x - 2f, y - 2f, x + 2f, y + 2f, paint(null, ink));
            canvas.drawRect(x - 1f, y - 1f, x + 1f, y + 1f, paint(null, lit ? LIT_LCD : LCD));
        }
        return bitmap;
    }

    private void drawLand(Canvas canvas, Drawable land, int color, float left, float right) {
        canvas.save();
        canvas.clipRect(left, MAP_WIN[1], right, MAP_WIN[3]);
        canvas.translate(MAP_WIN[0], MAP_WIN[1]);
        canvas.scale(1f / (k * density), 1f / (k * density));
        land.setTint(color);
        land.draw(canvas);
        canvas.restore();
    }

    /** The map is stylised: interpolates between pairs of (degrees, position). */
    private static float along(float[][] anchors, float degrees) {
        int last = anchors.length - 1;
        float v = Math.max(anchors[0][0], Math.min(anchors[last][0], degrees));
        int i = 1;
        while (i < last && v > anchors[i][0]) {
            i++;
        }
        float[] a = anchors[i - 1], b = anchors[i];
        return a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]);
    }
}
