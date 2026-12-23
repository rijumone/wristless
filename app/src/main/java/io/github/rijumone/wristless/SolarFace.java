package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.SolarGeometry.*;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.widget.RemoteViews;

import java.time.LocalDate;

/**
 * Builds the Solar face for a given dial size. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the 400-unit viewport of tools/gen_solar.py (centre at 0, y down),
 * measured from the reference photo, and converted to dp for the dial size. The LCD shows only the
 * day and date, so it changes at midnight like the other faces' date windows and needs no exact alarm.
 */
public final class SolarFace {

    private static final float VIEWPORT = 400f;
    /** Two-letter days from Monday, in English like the watch. */
    private static final String[] DAYS = {"MO", "TU", "WE", "TH", "FR", "SA", "SU"};

    private static final FaceText.Line[] LINES = {
            new FaceText.Line(R.id.text_brand, R.font.archivo_expanded_bold, DialTexts.SOLAR_BRAND,
                    -50f, 100f, -63.2f, 10.3f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_sub, R.font.tinos_bold, DialTexts.SOLAR_SUB,
                    -40f, 80f, -49f, 7.3f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_upper, R.font.archivo_expanded_bold, DialTexts.SOLAR_UPPER,
                    -50f, 100f, 34f, 6.2f, Paint.Align.CENTER),
    };
    /** In the small print's colour; the last two are beside each other above the LCD. */
    private static final FaceText.Line[] SMALL_LINES = {
            new FaceText.Line(R.id.text_lower, R.font.archivo_expanded_semibold, DialTexts.SOLAR_LOWER,
                    -48f, 96f, 43.6f, 5.2f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_wt, R.font.archivo_semibold, DialTexts.SOLAR_WT,
                    12f, 22f, 54.4f, 5.4f, Paint.Align.CENTER),
            new FaceText.Line(R.id.text_rcvd, R.font.archivo_semibold, DialTexts.SOLAR_RCVD,
                    35f, 36f, 54.4f, 5.4f, Paint.Align.CENTER),
    };

    private SolarFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "solar", SolarArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_solar);
        float u = dialDp / VIEWPORT;  // dp per viewport unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        Bitmap dial = AnalogFace.renderDial(context, SolarArt.LAYERS, colors, FaceText.px(dialDp, density));
        drawRing(context, dial, colors.get("dial_print"));
        AnalogFace.showCentred(views, R.id.dial, dial, dialDp);
        AnalogFace.tintHands(views, SolarArt.HANDS, colors);
        AnalogFace.setTimeZone(views, SolarArt.HANDS, Zones.forViews(context, Face.SOLAR));
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.solar_cap,
                colors.get("seconds"), FaceText.px(capDp, density)), capDp);

        FaceText.drawLines(context, views, LINES, colors.get("dial_print"), u, density);
        FaceText.drawLines(context, views, SMALL_LINES, colors.get("small_print"), u, density);
        showDate(views, LocalDate.now(Zones.of(context, Face.SOLAR)), u, density);
        return views;
    }

    /** The letters on the minute ring, one per minute mark; a mark without a letter stays a mark. */
    private static void drawRing(Context context, Bitmap dial, int color) {
        String text = DialTexts.get(context, DialTexts.SOLAR_RING);
        Canvas canvas = new Canvas(dial);
        canvas.scale(dial.getWidth() / VIEWPORT, dial.getHeight() / VIEWPORT);
        canvas.translate(VIEWPORT / 2, VIEWPORT / 2);
        Paint paint = FaceText.paint(context, R.font.archivo_semibold, color);
        float capRatio = FaceText.capRatio(paint);
        paint.setTextAlign(Paint.Align.CENTER);

        // More letters than marks share the same arc.
        int marks = RING_LAST - RING_FIRST + 1;
        int count = Math.max(marks, text.length());
        float squeeze = (float) marks / count;
        paint.setTextSize(RING_CAP / capRatio * squeeze);
        for (int i = 0; i < count; i++) {
            canvas.save();
            canvas.rotate((RING_FIRST + (RING_LAST - RING_FIRST) * (float) i / (count - 1)) * 6f);
            if (i < text.length() && text.charAt(i) != ' ') {
                canvas.drawText(text, i, i + 1, 0f, -RING_R + RING_CAP * squeeze / 2f, paint);
            } else if (count == marks) {
                canvas.drawRect(-TICK_W / 2f, -TICK_OUT, TICK_W / 2f, -TICK_IN, paint);
            }
            canvas.restore();
        }
    }

    /** The LCD: the day in two letters and the day of the month, in dots. */
    private static void showDate(RemoteViews views, LocalDate today, float u, float density) {
        int day = today.getDayOfMonth();
        String text = DAYS[today.getDayOfWeek().getValue() - 1] + (day < 10 ? " " : "") + day;

        float left = CHAR_X[0];
        float width = CHAR_X[3] + 4 * DOT_PITCH_X + DOT_W - left;
        float height = 6 * DOT_PITCH_Y + DOT_H;
        Bitmap bitmap = Bitmap.createBitmap(FaceText.px(width * u, density), FaceText.px(height * u, density),
                Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(bitmap.getWidth() / width, bitmap.getHeight() / height);
        Paint ink = new Paint(Paint.ANTI_ALIAS_FLAG);
        ink.setColor(INK);
        for (int i = 0; i < text.length(); i++) {
            int index = DOT_CHARS.indexOf(text.charAt(i));
            if (index < 0) {
                continue;
            }
            for (int row = 0; row < 7; row++) {
                for (int col = 0; col < 5; col++) {
                    if ((DOT_ROWS[index][row] & (1 << (4 - col))) != 0) {
                        float x = CHAR_X[i] - left + col * DOT_PITCH_X;
                        float y = row * DOT_PITCH_Y;
                        canvas.drawRect(x, y, x + DOT_W, y + DOT_H, ink);
                    }
                }
            }
        }
        FaceText.showImage(views, R.id.date, bitmap, text, width * u, height * u, (left + width / 2f) * u,
                (DOT_TOP + height / 2f) * u);
    }
}
