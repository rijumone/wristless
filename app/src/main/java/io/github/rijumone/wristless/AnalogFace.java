package io.github.rijumone.wristless;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.BlendMode;
import android.graphics.BlendModeColorFilter;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.drawable.Drawable;
import android.util.TypedValue;
import android.view.View;
import android.widget.RemoteViews;

import java.util.ArrayList;
import java.util.List;

/**
 * Colouring for the analog faces. The generators split each dial into layers, one colour section
 * each, drawn in grey; here they are tinted (multiplied) with the user's colours and flattened into
 * one bitmap. Hands are split the same way, one AnalogClock per part, and the launcher tints them.
 */
final class AnalogFace {

    static final int HOUR = 0;
    static final int MINUTE = 1;
    static final int SECOND = 2;
    /** A sweeping hand's picture is this much larger than shown, so turning it doesn't blur the needle. */
    static final float SWEEP_DETAIL = 2f;
    private static final String[] TINT_METHODS = {"setHourHandTintList", "setMinuteHandTintList", "setSecondHandTintList"};

    /** A colour the user can choose. */
    static final class Section {
        final String key;
        final int labelRes;
        final int defaultColor;

        Section(String key, int labelRes, int defaultColor) {
            this.key = key;
            this.labelRes = labelRes;
            this.defaultColor = defaultColor;
        }
    }

    /** One layer of the dial, in one section (see resolve). */
    static final class Layer {
        final int drawable;
        final String section;

        Layer(int drawable, String section) {
            this.drawable = drawable;
            this.section = section;
        }
    }

    /** One hand part: an AnalogClock in the layout showing one hand's drawable in one section. */
    static final class HandPart {
        final int viewId;
        final int hand;
        final int drawable;
        final String section;

        HandPart(int viewId, int hand, int drawable, String section) {
            this.viewId = viewId;
            this.hand = hand;
            this.drawable = drawable;
            this.section = section;
        }
    }

    private AnalogFace() {
    }

    /** Per-channel factors for a deeper shade of a colour, e.g. a minute track a little darker than the dial. */
    private static final float[] DEEPEN = {0.54f, 0.58f, 0.69f};

    /** The colour for a layer's section: "x+" is x lifted a little, "x-" a deeper shade of x. */
    static int resolve(FaceColors colors, String section) {
        if (section.endsWith("+")) {
            return lift(colors.get(section.substring(0, section.length() - 1)), 0.07f);
        }
        if (section.endsWith("-")) {
            int c = colors.get(section.substring(0, section.length() - 1));
            return Color.rgb(Math.round(Color.red(c) * DEEPEN[0]), Math.round(Color.green(c) * DEEPEN[1]),
                    Math.round(Color.blue(c) * DEEPEN[2]));
        }
        return colors.get(section);
    }

    /** The dial layers, tinted and drawn into one square bitmap. */
    static Bitmap renderDial(Context context, Layer[] layers, FaceColors colors, int sizePx) {
        return renderDial(context, layers, colors, sizePx, sizePx);
    }

    /** The same for a dial that isn't square. */
    static Bitmap renderDial(Context context, Layer[] layers, FaceColors colors, int widthPx, int heightPx) {
        Bitmap bitmap = Bitmap.createBitmap(widthPx, heightPx, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        for (Layer layer : layers) {
            Drawable d = context.getDrawable(layer.drawable).mutate();
            d.setBounds(0, 0, widthPx, heightPx);
            if (!"fixed".equals(layer.section)) {
                d.setColorFilter(new BlendModeColorFilter(resolve(colors, layer.section), BlendMode.MODULATE));
            }
            d.draw(canvas);
        }
        return bitmap;
    }

    /** A single grey drawable, tinted, as a bitmap of the given size. */
    static Bitmap renderTinted(Context context, int drawable, int color, int sizePx) {
        Bitmap bitmap = Bitmap.createBitmap(sizePx, sizePx, Bitmap.Config.ARGB_8888);
        Drawable d = context.getDrawable(drawable).mutate();
        d.setBounds(0, 0, sizePx, sizePx);
        d.setColorFilter(new BlendModeColorFilter(color, BlendMode.MODULATE));
        d.draw(new Canvas(bitmap));
        return bitmap;
    }

    /** Grey drawables, each tinted with its section's colour, stacked and turned by degrees. */
    static Bitmap renderStack(Context context, FaceColors colors, int sizePx, float degrees, int[] drawables,
                              String[] sections) {
        Bitmap bitmap = Bitmap.createBitmap(sizePx, sizePx, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(bitmap);
        canvas.rotate(degrees, sizePx / 2f, sizePx / 2f);
        for (int i = 0; i < drawables.length; i++) {
            Drawable d = context.getDrawable(drawables[i]).mutate();
            d.setBounds(0, 0, sizePx, sizePx);
            d.setColorFilter(new BlendModeColorFilter(resolve(colors, sections[i]), BlendMode.MODULATE));
            d.draw(canvas);
        }
        return bitmap;
    }

    /**
     * Swaps the ticking seconds hand for the sweeping one in R.id.sweep, or back, as the user chose.
     *
     * @param sizePx the side of the hand's picture
     * @param share the same as a share of the dial's side
     */
    static void showSweep(Context context, RemoteViews views, HandPart[] hands, FaceColors colors, boolean sweep,
                          int sizePx, float share) {
        List<HandPart> parts = new ArrayList<>();
        for (HandPart part : hands) {
            if (part.hand == SECOND) {
                parts.add(part);
                views.setViewVisibility(part.viewId, sweep ? View.GONE : View.VISIBLE);
            }
        }
        views.removeAllViews(R.id.sweep);
        if (sweep) {
            int[] drawables = parts.stream().mapToInt(part -> part.drawable).toArray();
            String[] sections = parts.stream().map(part -> part.section).toArray(String[]::new);
            views.addView(R.id.sweep, SweepHand.build(
                    renderStack(context, colors, sizePx, 0f, drawables, sections), share));
        }
    }

    /** Tints every hand part; the layout's AnalogClocks multiply the tint into the grey hands. */
    static void tintHands(RemoteViews views, HandPart[] parts, FaceColors colors) {
        for (HandPart part : parts) {
            views.setColorStateList(part.viewId, TINT_METHODS[part.hand],
                    ColorStateList.valueOf(resolve(colors, part.section)));
        }
    }

    /**
     * Sets the time zone every hand part shows: the face's chosen zone, or null to follow the phone. Set each
     * time, as a launcher may apply new views to the old ones.
     */
    static void setTimeZone(RemoteViews views, HandPart[] parts, String zone) {
        for (HandPart part : parts) {
            views.setString(part.viewId, "setTimeZone", zone);
        }
    }

    /** Sizes and shows a still image centred in the frame. */
    static void showCentred(RemoteViews views, int id, Bitmap bitmap, float sizeDp) {
        views.setImageViewBitmap(id, bitmap);
        views.setViewLayoutWidth(id, sizeDp, TypedValue.COMPLEX_UNIT_DIP);
        views.setViewLayoutHeight(id, sizeDp, TypedValue.COMPLEX_UNIT_DIP);
    }

    static int lift(int color, float amount) {
        return Color.rgb(
                Math.round(Color.red(color) + (255 - Color.red(color)) * amount),
                Math.round(Color.green(color) + (255 - Color.green(color)) * amount),
                Math.round(Color.blue(color) + (255 - Color.blue(color)) * amount));
    }
}
