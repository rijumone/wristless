package io.github.rijumone.wristless;

import static io.github.rijumone.wristless.CircuitGeometry.*;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.PorterDuff;
import android.graphics.PorterDuffXfermode;
import android.graphics.Shader;
import android.util.TypedValue;
import android.view.View;
import android.widget.RemoteViews;

import java.time.LocalDate;

/**
 * Builds the Circuit face for a given dial size. The widget and the in-app preview both use it.
 *
 * <p>Positions and sizes are in the units of tools/gen_circuit.py (centre at 0, y down), measured from the
 * reference photo, and converted to dp for the dial size (CircuitGeometry).
 *
 * <p>The seconds display needs no app work: its digits ride on a wheel, the second hand of an AnalogClock far
 * larger than the face, behind a small window that clips the rest (as on World Time). The day and date are dots
 * drawn here and, like the analog faces' date windows, redrawn at midnight, so the face needs no exact alarms.
 * The badge is drawn only when it has text, its letters thinned and, unless the user turns it off, upside down.
 */
public final class CircuitFace {

    /** A line of printed text: its centre, cap height and widest, its turn in degrees and its slant. */
    static final class Label {
        final int viewId, fontRes;
        final DialTexts.Slot slot;
        final float x, y, cap, width, turn, skew;
        final String section;

        Label(int viewId, int fontRes, DialTexts.Slot slot, float x, float y, float cap, float width, float turn,
              float skew, String section) {
            this.viewId = viewId;
            this.fontRes = fontRes;
            this.slot = slot;
            this.x = x;
            this.y = y;
            this.cap = cap;
            this.width = width;
            this.turn = turn;
            this.skew = skew;
            this.section = section;
        }
    }

    /** Two-letter days from Monday, in English like the watch. */
    private static final String[] DAYS = {"MO", "TU", "WE", "TH", "FR", "SA", "SU"};
    /** Leave a little room in each text box so rounding never clips the last letter. */
    private static final float FIT = 0.94f;

    private static final String PREFS = "circuit_settings";
    private static final String KEY_BADGE_FLIP = "badge_flip";

    private CircuitFace() {
    }

    static FaceColors colors(Context context) {
        return new FaceColors(context, "circuit", CircuitArt.SECTIONS);
    }

    public static RemoteViews build(Context context, float dialDp) {
        RemoteViews views = new RemoteViews(context.getPackageName(), R.layout.widget_circuit);
        float u = dialDp / VIEW;  // dp per unit
        float density = context.getResources().getDisplayMetrics().density;
        FaceColors colors = colors(context);

        AnalogFace.showCentred(views, R.id.dial,
                AnalogFace.renderDial(context, CircuitArt.LAYERS, colors, FaceText.px(dialDp, density)), dialDp);
        AnalogFace.tintHands(views, CircuitArt.HANDS, colors);
        AnalogFace.setTimeZone(views, CircuitArt.HANDS, Zones.forViews(context, Face.CIRCUIT));
        float capDp = CAP_UNITS * u;
        AnalogFace.showCentred(views, R.id.cap, AnalogFace.renderTinted(context, R.drawable.circuit_cap,
                colors.get("hands"), FaceText.px(capDp, density)), capDp);

        for (Label label : LABELS) {
            drawLabel(context, views, label, colors.get(label.section), u, density);
        }
        drawBadge(context, views, colors.get("accent"), u, density);
        showDate(views, LocalDate.now(Zones.of(context, Face.CIRCUIT)), colors.get("lcd_ink"), u, density);
        showSeconds(views, colors.get("lcd_ink"), u);
        return views;
    }

    /** A line of print, turned and slanted, narrowed if it is wider than its room; an empty one is hidden. */
    private static void drawLabel(Context context, RemoteViews views, Label label, int color, float u, float density) {
        String text = DialTexts.get(context, label.slot);
        if (text.isEmpty()) {
            views.setViewVisibility(label.viewId, View.GONE);
            return;
        }
        Paint paint = FaceText.paint(context, label.fontRes, color);
        float capRatio = FaceText.capRatio(paint);
        paint.setTextSize(label.cap / capRatio);
        paint.setTextSkewX(label.skew);
        paint.setTextAlign(Paint.Align.CENTER);
        float width = paint.measureText(text);
        if (width > label.width * FIT) {
            paint.setTextScaleX(label.width * FIT / width);
            width = label.width * FIT;
        }
        // The text's box round its middle, with room for the slant, then the box it needs once turned.
        float w = width + label.cap * (Math.abs(label.skew) + 0.4f);
        float h = label.cap * 1.8f;
        double a = Math.toRadians(label.turn);
        float boxW = (float) (Math.abs(w * Math.cos(a)) + Math.abs(h * Math.sin(a)));
        float boxH = (float) (Math.abs(w * Math.sin(a)) + Math.abs(h * Math.cos(a)));
        Bitmap bitmap = Bitmap.createBitmap(FaceText.px(boxW * u, density), FaceText.px(boxH * u, density),
                Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(bitmap.getWidth() / boxW, bitmap.getHeight() / boxH);
        canvas.translate(boxW / 2f, boxH / 2f);
        canvas.rotate(label.turn);
        canvas.drawText(text, 0f, label.cap / 2f, paint);
        FaceText.showImage(views, label.viewId, bitmap, text, boxW * u, boxH * u, label.x * u, label.y * u);
    }

    /** The badge: a red rounded square in a steel rim, with the text in white letters. */
    private static void drawBadge(Context context, RemoteViews views, int red, float u, float density) {
        String text = DialTexts.get(context, DialTexts.CIRCUIT_BADGE);
        if (text.isEmpty()) {
            views.setViewVisibility(R.id.badge, View.GONE);
            return;
        }
        float margin = BADGE_RIM;
        float boxW = BADGE_W + 2 * margin;
        float boxH = BADGE_H + 2 * margin;
        Bitmap bitmap = Bitmap.createBitmap(FaceText.px(boxW * u, density), FaceText.px(boxH * u, density),
                Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(bitmap.getWidth() / boxW, bitmap.getHeight() / boxH);
        canvas.translate(boxW / 2f, boxH / 2f);
        float w = BADGE_W / 2f, h = BADGE_H / 2f, r = BADGE_R, rim = BADGE_RIM;

        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        paint.setColor(0x66000000);
        canvas.drawRoundRect(-w + rim * 0.2f, -h + rim * 0.5f, w + rim * 0.2f, h + rim * 0.5f, r, r, paint);
        // The steel rim: bright above, darker at the sides, bright again below.
        paint.setColor(Color.WHITE);
        paint.setShader(new LinearGradient(0, -h, 0, h, new int[]{0xFFF4F6F8, 0xFF8A9097, 0xFF5E646A, 0xFFDDE1E4},
                new float[]{0f, 0.45f, 0.6f, 1f}, Shader.TileMode.CLAMP));
        canvas.drawRoundRect(-w, -h, w, h, r, r, paint);
        // The red face, lighter at the top, with a gloss over its upper half.
        float rf = Math.max(0f, r - rim);
        paint.setShader(new LinearGradient(0, -h + rim, 0, h - rim,
                new int[]{AnalogFace.lift(red, 0.22f), red, darken(red, 0.55f)}, null, Shader.TileMode.CLAMP));
        canvas.drawRoundRect(-w + rim, -h + rim, w - rim, h - rim, rf, rf, paint);
        paint.setShader(null);
        paint.setColor(0x26FFFFFF);
        canvas.drawRoundRect(-w + rim + 1f, -h + rim + 0.6f, w - rim - 1f, -h * 0.05f, rf, rf, paint);

        // The letters: white to pale steel, over a soft dark shadow, narrowed to fit, thinned, and mirrored top to
        // bottom round the badge's middle unless the user turned that off. The light still comes from above.
        Paint letter = FaceText.paint(context, R.font.krona_one, Color.WHITE);
        float capRatio = FaceText.capRatio(letter);
        letter.setTextSize(BADGE_CAP / capRatio);
        letter.setTextAlign(Paint.Align.CENTER);
        float room = (BADGE_W - 2 * rim) * 0.82f;
        float textW = letter.measureText(text);
        if (textW > room) {
            letter.setTextScaleX(room / textW);
        }
        float base = BADGE_CAP / 2f;
        Path glyphs = new Path();
        letter.getTextPath(text, 0, text.length(), 0f, base, glyphs);
        if (badgeFlipSetting(context)) {
            Matrix flip = new Matrix();
            flip.setScale(1f, -1f);
            glyphs.transform(flip);
        }
        float thin = 2 * BADGE_THIN * BADGE_CAP;
        Path shadow = new Path(glyphs);
        shadow.offset(0.5f, 1.2f);
        letter.setColor(0x80000000);
        drawThinned(canvas, shadow, letter, thin);
        letter.setShader(new LinearGradient(0, -base, 0, base, new int[]{0xFFFFFFFF, 0xFFE9ECEF, 0xFFB9BEC4},
                new float[]{0f, 0.55f, 1f}, Shader.TileMode.CLAMP));
        drawThinned(canvas, glyphs, letter, thin);
        FaceText.showImage(views, R.id.badge, bitmap, text, boxW * u, boxH * u, BADGE_X * u, BADGE_Y * u);
    }

    /** Fills the outline on a layer of its own, then cuts away a band of half the stroke width inside its edges. */
    private static void drawThinned(Canvas canvas, Path outline, Paint fill, float stroke) {
        int layer = canvas.saveLayer(null, null);
        canvas.drawPath(outline, fill);
        Paint cut = new Paint(Paint.ANTI_ALIAS_FLAG);
        cut.setStyle(Paint.Style.STROKE);
        cut.setStrokeWidth(stroke);
        cut.setStrokeJoin(Paint.Join.MITER);
        cut.setXfermode(new PorterDuffXfermode(PorterDuff.Mode.DST_OUT));
        canvas.drawPath(outline, cut);
        canvas.restoreToCount(layer);
    }

    /** Whether the badge's letters are drawn upside down: on by default. */
    static boolean badgeFlipSetting(Context context) {
        return prefs(context).getBoolean(KEY_BADGE_FLIP, true);
    }

    static void setBadgeFlip(Context context, boolean flip) {
        prefs(context).edit().putBoolean(KEY_BADGE_FLIP, flip).apply();
    }

    private static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    private static int darken(int color, float k) {
        return Color.rgb(Math.round(Color.red(color) * k), Math.round(Color.green(color) * k),
                Math.round(Color.blue(color) * k));
    }

    /** The day in two letters and the day of the month, in slanted dots. */
    private static void showDate(RemoteViews views, LocalDate today, int ink, float u, float density) {
        int day = today.getDayOfMonth();
        String text = DAYS[today.getDayOfWeek().getValue() - 1] + (day < 10 ? " " : "") + day;

        float left = DOT_X[0] - 4 * DOT_LEAN;
        float width = DOT_X[3] + 4 * DOT_PITCH_X + DOT_W - left;
        float height = 4 * DOT_PITCH_Y + DOT_H;
        Bitmap bitmap = Bitmap.createBitmap(FaceText.px(width * u, density), FaceText.px(height * u, density),
                Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.scale(bitmap.getWidth() / width, bitmap.getHeight() / height);
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        paint.setColor(ink);
        for (int i = 0; i < text.length(); i++) {
            int index = DOT_CHARS.indexOf(text.charAt(i));
            if (index < 0) {
                continue;
            }
            for (int row = 0; row < 5; row++) {
                for (int col = 0; col < 5; col++) {
                    if ((DOT_ROWS[index][row] & (1 << (4 - col))) != 0) {
                        float x = DOT_X[i] - left + col * DOT_PITCH_X - row * DOT_LEAN;
                        float y = row * DOT_PITCH_Y;
                        canvas.drawRect(x, y, x + DOT_W, y + DOT_H, paint);
                    }
                }
            }
        }
        FaceText.showImage(views, R.id.date, bitmap, text, width * u, height * u, (left + width / 2f) * u,
                (DOT_TOP + height / 2f) * u);
    }

    /** Sizes and places the window and the wheel of digits behind it, and tints the digits. */
    private static void showSeconds(RemoteViews views, int ink, float u) {
        int dp = TypedValue.COMPLEX_UNIT_DIP;
        float l = SEC_WIN[0], t = SEC_WIN[1], r = SEC_WIN[2], b = SEC_WIN[3];
        views.setViewLayoutWidth(R.id.sec_window, (r - l) * u, dp);
        views.setViewLayoutHeight(R.id.sec_window, (b - t) * u, dp);
        FaceText.place(views, R.id.sec_window, (l + r) / 2f * u, (t + b) / 2f * u);
        views.setViewLayoutWidth(R.id.sec_wheel, SEC_WHEEL_SIZE * u, dp);
        views.setViewLayoutHeight(R.id.sec_wheel, SEC_WHEEL_SIZE * u, dp);
        FaceText.place(views, R.id.sec_wheel, SEC_WHEEL_DX * u, SEC_WHEEL_DY * u);
        views.setColorStateList(R.id.sec_wheel, "setSecondHandTintList", ColorStateList.valueOf(ink));
    }
}
