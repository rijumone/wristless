package io.github.rijumone.wristless;

import android.annotation.TargetApi;
import android.graphics.Bitmap;
import android.os.Build;
import android.widget.RemoteViews;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.List;

/**
 * A seconds hand that sweeps in six steps a second, as an automatic's does. An AnalogClock's moves
 * once a second and apps can't change that, so this is a drawing program ("draw instructions")
 * that the launcher runs by itself: it turns a picture of the hand by the real time.
 *
 * <p>The program is a RemoteCompose document, written here byte by byte because it is tiny and the
 * library that writes them is still in alpha. It uses only operations Android 16 knows (document
 * API level 6).
 */
final class SweepHand {

    /** The document API level of the operations used. */
    private static final int API_LEVEL = 6;
    /** Most redraws a second. Without a limit the launcher redraws at the display's rate. */
    private static final int MAX_FPS = 20;
    private static final float STEPS_PER_SECOND = 6f;

    // Operations.
    private static final int HEADER = 0;
    private static final int DRAW_BITMAP = 44;
    private static final int FLOAT_EXPRESSION = 81;
    private static final int DATA_BITMAP = 101;
    private static final int ROTATE = 129;
    private static final int SAVE = 130;
    private static final int RESTORE = 131;

    // Header: the tagged kind, which can carry the frame rate, for document version 1.0.0.
    private static final int MAJOR_VERSION = 0x048C0001;
    private static final short TAG_WIDTH = 5;
    private static final short TAG_HEIGHT = 6;
    private static final short TAG_FPS = 8;
    private static final int NOMINAL_SIZE = 300;

    // Values the player provides: seconds past the hour with fractions, and the view's size.
    private static final int SECONDS = 1;
    private static final int WIDTH = 5;
    private static final int HEIGHT = 6;

    // Expression operators (the expressions are in reverse Polish notation).
    private static final int ADD = 0x310001;
    private static final int MUL = 0x310003;
    private static final int DIV = 0x310004;
    private static final int MOD = 0x310005;
    private static final int MIN = 0x310006;
    private static final int FLOOR = 0x31000E;

    // This document's own values; ids below 42 are the player's.
    private static final int IMAGE = 42;
    private static final int CENTRE_X = 43;
    private static final int CENTRE_Y = 44;
    private static final int SIZE = 45;
    private static final int LEFT = 46;
    private static final int TOP = 47;
    private static final int RIGHT = 48;
    private static final int BOTTOM = 49;
    private static final int ANGLE = 50;

    private SweepHand() {
    }

    /** Whether this phone's launcher can run the drawing. */
    static boolean isSupported() {
        return Build.VERSION.SDK_INT >= Build.VERSION_CODES.BAKLAVA
                && RemoteViews.DrawInstructions.getSupportedVersion() >= API_LEVEL;
    }

    /**
     * The sweeping hand, to fill a view the size of the dial.
     *
     * @param hand the hand pointing at 12, in a square picture with its pivot in the middle
     * @param share the picture's side as a share of the dial's
     */
    @TargetApi(Build.VERSION_CODES.BAKLAVA)
    static RemoteViews build(Bitmap hand, float share) {
        return new RemoteViews(new RemoteViews.DrawInstructions.Builder(List.of(document(hand, share))).build());
    }

    private static byte[] document(Bitmap hand, float share) {
        // Most of the picture is empty beside the needle; leave that out to save the launcher memory.
        int size = hand.getWidth();
        int margin = emptyColumns(hand);
        Bitmap strip = Bitmap.createBitmap(hand, margin, 0, size - 2 * margin, size);
        ByteArrayOutputStream png = new ByteArrayOutputStream();
        strip.compress(Bitmap.CompressFormat.PNG, 100, png);
        float halfWidth = share * strip.getWidth() / size / 2;
        float halfHeight = share / 2;

        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (DataOutputStream out = new DataOutputStream(bytes)) {
            out.writeByte(HEADER);
            out.writeInt(MAJOR_VERSION);
            out.writeInt(0);
            out.writeInt(0);
            out.writeInt(3);
            tag(out, TAG_WIDTH, NOMINAL_SIZE);
            tag(out, TAG_HEIGHT, NOMINAL_SIZE);
            tag(out, TAG_FPS, MAX_FPS);

            out.writeByte(DATA_BITMAP);
            out.writeInt(IMAGE);
            out.writeInt(strip.getWidth());
            out.writeInt(strip.getHeight());
            out.writeInt(png.size());
            png.writeTo(out);

            // Like the AnalogClocks, the hand follows the view's shorter side.
            expression(out, CENTRE_X, ref(WIDTH), bits(2), ref(DIV));
            expression(out, CENTRE_Y, ref(HEIGHT), bits(2), ref(DIV));
            expression(out, SIZE, ref(WIDTH), ref(HEIGHT), ref(MIN));
            expression(out, LEFT, ref(SIZE), bits(-halfWidth), ref(MUL), ref(CENTRE_X), ref(ADD));
            expression(out, TOP, ref(SIZE), bits(-halfHeight), ref(MUL), ref(CENTRE_Y), ref(ADD));
            expression(out, RIGHT, ref(SIZE), bits(halfWidth), ref(MUL), ref(CENTRE_X), ref(ADD));
            expression(out, BOTTOM, ref(SIZE), bits(halfHeight), ref(MUL), ref(CENTRE_Y), ref(ADD));
            // Whole steps, then degrees.
            expression(out, ANGLE, ref(SECONDS), bits(60), ref(MOD), bits(STEPS_PER_SECOND), ref(MUL), ref(FLOOR),
                    bits(6 / STEPS_PER_SECOND), ref(MUL));

            out.writeByte(SAVE);
            out.writeByte(ROTATE);
            out.writeInt(ref(ANGLE));
            out.writeInt(ref(CENTRE_X));
            out.writeInt(ref(CENTRE_Y));
            out.writeByte(DRAW_BITMAP);
            out.writeInt(IMAGE);
            out.writeInt(ref(LEFT));
            out.writeInt(ref(TOP));
            out.writeInt(ref(RIGHT));
            out.writeInt(ref(BOTTOM));
            out.writeInt(0);  // no description
            out.writeByte(RESTORE);
        } catch (IOException e) {
            throw new UncheckedIOException(e);  // can't happen: it writes to memory
        }
        strip.recycle();
        return bytes.toByteArray();
    }

    private static void tag(DataOutputStream out, short tag, int value) throws IOException {
        out.writeShort(tag);
        out.writeShort(Integer.BYTES);
        out.writeInt(value);
    }

    private static void expression(DataOutputStream out, int id, int... terms) throws IOException {
        out.writeByte(FLOAT_EXPRESSION);
        out.writeInt(id);
        out.writeInt(terms.length);
        for (int term : terms) {
            out.writeInt(term);
        }
    }

    /** A number in an expression. */
    private static int bits(float value) {
        return Float.floatToRawIntBits(value);
    }

    /**
     * A value or an operator in an expression: a NaN with the id in its low bits. It stays an int
     * throughout, as a float conversion could change a NaN's bits.
     */
    private static int ref(int id) {
        return 0xFF800000 | id;
    }

    /** How many columns are empty on both sides, less one so the hand's edges stay smooth. */
    private static int emptyColumns(Bitmap bitmap) {
        int size = bitmap.getWidth();
        int[] row = new int[size];
        int empty = size / 2 - 1;
        for (int y = 0; y < size; y++) {
            bitmap.getPixels(row, 0, size, 0, y, size, 1);
            for (int x = 0; x < empty; x++) {
                if (row[x] != 0 || row[size - 1 - x] != 0) {
                    empty = x;
                }
            }
        }
        return Math.max(0, empty - 1);
    }
}
