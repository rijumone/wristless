package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.ChronoGeometry.*;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.widget.RemoteViews;

import java.time.LocalDate;
import java.time.LocalTime;

/**
 * Builds the Chrono face for a given dial size. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the units of tools/gen_chrono.py (centre at 0, y down), measured from the
 * reference photo, and converted to dp for the dial size (ChronoGeometry). The bezel is 400 units wide; the
 * square the face fills is wider, so that the crown, pushers and lugs fit while the dial stays in the middle.
 *
 * <p>The watch is a quartz chronograph, so its seconds hand ticks. The chronograph's own hands, at 6 and on
 * the minute counter, rest at zero in the dial. The 24-hour hand at 3 shows the time of day: it turns once
 * a day, which an AnalogClock can't do, so it is a still image drawn at its angle and redrawn every few
 * minutes (ChronoWidgetProvider), as 5 Sports' GMT hand is. The date and the text on the counter's ring are
 * drawn into the dial, which is redrawn at midnight.
 */
public final class ChronoFace {

    private static final int[] SUB24_DRAWABLES = {R.drawable.chrono_sub24};
    private static final String[] SUB24_SECTIONS = {"hands"};

    private ChronoFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "chrono", ChronoArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_chrono);
        float u = dialDp / VIEW;  // dp per unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        Bitmap dial = AnalogFace.renderDial(context, ChronoArt.LAYERS, colors, FaceText.px(dialDp, density));
        Canvas canvas = new Canvas(dial);
        canvas.scale(dial.getWidth() / VIEW, dial.getHeight() / VIEW);
        canvas.translate(VIEW / 2f, VIEW / 2f);
        drawRingText(context, canvas, colors.get("dial_print"));
        drawDate(context, canvas);
        AnalogFace.showCentred(views, R.id.dial, dial, dialDp);

        drawSub24(context, views, dialDp, colors);
        AnalogFace.tintHands(views, ChronoArt.HANDS, colors);
        AnalogFace.setTimeZone(views, ChronoArt.HANDS, Zones.forViews(context, Face.CHRONO));
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.chrono_cap,
                colors.get("seconds"), FaceText.px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        return views;
    }

    /** Draws the 24-hour hand at the time of day: on its own, for the regular redraws. */
    static void drawSub24(Context context, RemoteViews views, float dialDp, FaceColors colors) {
        float u = dialDp / VIEW;
        float sizeDp = SUB24_UNITS * u;
        int sizePx = FaceText.px(sizeDp, context.getResources().getDisplayMetrics().density);
        AnalogFace.showCentred(views, R.id.sub24, AnalogFace.renderStack(context, colors, sizePx, sub24Angle(context),
                SUB24_DRAWABLES, SUB24_SECTIONS), sizeDp);
        FaceText.place(views, R.id.sub24, SUB24_X * u, SUB24_Y * u);
    }

    /** Degrees clockwise from 24 at the top: one turn a day, in the watch's time zone. */
    static float sub24Angle(Context context) {
        LocalTime now = LocalTime.now(Zones.of(context, Face.CHRONO));
        float minutes = now.getHour() * 60 + now.getMinute() + now.getSecond() / 60f;
        return minutes / (24 * 60) * 360f;
    }

    /** The text on the minute counter's ring, along its lower left, its tops towards the ring's centre. */
    private static void drawRingText(Context context, Canvas canvas, int color) {
        String text = DialTexts.get(context, DialTexts.CHRONO_MINUTE);
        if (text.isEmpty()) {
            return;
        }
        Paint paint = FaceText.paint(context, R.font.archivo_expanded_semibold, color);
        paint.setTextSize(ARC_CAP / FaceText.capRatio(paint));
        float radius = ARC_R + ARC_CAP / 2f;  // the baseline, outside the letters' middle
        float room = (float) Math.toRadians(ARC_SPAN) * radius;
        float width = paint.measureText(text);
        if (width > room) {
            paint.setTextScaleX(room / width);
            width = room;
        }
        float sweep = (float) Math.toDegrees(width / radius);
        // Path angles run clockwise from 3 o'clock. Left to right along the bottom is anticlockwise.
        float middle = ARC_DEG - 90f;
        Path path = new Path();
        path.addArc(new RectF(ARC_X - radius, ARC_Y - radius, ARC_X + radius, ARC_Y + radius),
                middle + sweep / 2f, -sweep);
        paint.setTextAlign(Paint.Align.LEFT);
        canvas.drawTextOnPath(text, path, 0f, 0f, paint);
    }

    /** The day of the month in the window at 4:30, turned with the disc as on the watch. */
    private static void drawDate(Context context, Canvas canvas) {
        String day = Integer.toString(LocalDate.now(Zones.of(context, Face.CHRONO)).getDayOfMonth());
        Paint paint = FaceText.paint(context, R.font.michroma, DATE_INK);
        paint.setTextSize(DATE_CAP / FaceText.capRatio(paint));
        paint.setTextScaleX(Math.min(DATE_SQUEEZE, DATE_W * 0.94f / paint.measureText(day)));
        paint.setTextAlign(Paint.Align.CENTER);
        canvas.save();
        canvas.translate(DATE_X, DATE_Y);
        canvas.rotate(DATE_TURN);
        canvas.drawText(day, 0f, DATE_CAP / 2f, paint);
        canvas.restore();
    }
}
