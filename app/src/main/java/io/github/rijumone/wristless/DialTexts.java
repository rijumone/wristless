package io.github.rijumone.wristless;

import android.content.Context;
import android.content.SharedPreferences;

/** The user-editable printed text of each face, shared by every widget of that face. */
public final class DialTexts {

    /** One line of printed text: where it is stored, its default and its label in the settings. */
    public static final class Slot {
        final String prefs;
        final String key;
        final int defaultRes;
        final int labelRes;

        Slot(String prefs, String key, int defaultRes, int labelRes) {
            this.prefs = prefs;
            this.key = key;
            this.defaultRes = defaultRes;
            this.labelRes = labelRes;
        }
    }

    private static final String DIVER = "diver_dial_text";
    private static final String WORLD = "world_dial_text";
    private static final String OCTAGON = "octagon_dial_text";
    private static final String SPORTS = "sports_dial_text";
    private static final String DATABANK = "databank_dial_text";
    private static final String ROMAN = "roman_dial_text";

    public static final Slot DIVER_BRAND = new Slot(DIVER, "brand", R.string.default_brand, R.string.label_brand);
    public static final Slot DIVER_LOWER = new Slot(DIVER, "lower", R.string.default_lower, R.string.label_lower);
    public static final Slot DIVER_LEFT6 = new Slot(DIVER, "left6", R.string.default_left6, R.string.label_left6);
    public static final Slot DIVER_RIGHT6 = new Slot(DIVER, "right6", R.string.default_right6, R.string.label_right6);
    static final Slot[] DIVER_SLOTS = {DIVER_BRAND, DIVER_LOWER, DIVER_LEFT6, DIVER_RIGHT6};

    public static final Slot WORLD_TOP = new Slot(WORLD, "top", R.string.world_default_top, R.string.label_world_top);
    public static final Slot WORLD_BRAND = new Slot(WORLD, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot WORLD_ALARMS = new Slot(WORLD, "alarms", R.string.world_default_alarms, R.string.label_world_alarms);
    public static final Slot WORLD_WR = new Slot(WORLD, "wr", R.string.world_default_wr, R.string.label_world_wr);
    public static final Slot WORLD_BATTERY = new Slot(WORLD, "battery", R.string.world_default_battery, R.string.label_world_battery);
    public static final Slot WORLD_BOTTOM = new Slot(WORLD, "bottom", R.string.world_default_bottom, R.string.label_world_bottom);
    static final Slot[] WORLD_SLOTS = {WORLD_TOP, WORLD_BRAND, WORLD_ALARMS, WORLD_WR, WORLD_BATTERY, WORLD_BOTTOM};

    public static final Slot OCTAGON_BRAND = new Slot(OCTAGON, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot OCTAGON_WR = new Slot(OCTAGON, "wr", R.string.octagon_default_wr, R.string.label_octagon_wr);
    public static final Slot OCTAGON_DEPTH = new Slot(OCTAGON, "depth", R.string.octagon_default_depth, R.string.label_octagon_depth);
    public static final Slot OCTAGON_LEFT6 = new Slot(OCTAGON, "left6", R.string.default_left6, R.string.label_left6);
    public static final Slot OCTAGON_RIGHT6 = new Slot(OCTAGON, "right6", R.string.default_right6, R.string.label_right6);
    static final Slot[] OCTAGON_SLOTS = {OCTAGON_BRAND, OCTAGON_WR, OCTAGON_DEPTH, OCTAGON_LEFT6, OCTAGON_RIGHT6};

    public static final Slot SPORTS_BRAND = new Slot(SPORTS, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot SPORTS_AUTO = new Slot(SPORTS, "auto", R.string.sports_default_auto, R.string.label_sports_auto);
    public static final Slot SPORTS_GMT = new Slot(SPORTS, "gmt", R.string.sports_default_gmt, R.string.label_sports_gmt);
    static final Slot[] SPORTS_SLOTS = {SPORTS_BRAND, SPORTS_AUTO, SPORTS_GMT};

    public static final Slot DATABANK_TOP = new Slot(DATABANK, "top", R.string.databank_default_top, R.string.label_world_top);
    public static final Slot DATABANK_BRAND = new Slot(DATABANK, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot DATABANK_WR = new Slot(DATABANK, "wr", R.string.databank_default_wr, R.string.label_databank_wr);
    public static final Slot DATABANK_LEFT = new Slot(DATABANK, "left", R.string.databank_default_left, R.string.label_databank_left);
    public static final Slot DATABANK_RIGHT = new Slot(DATABANK, "right", R.string.databank_default_right, R.string.label_databank_right);
    public static final Slot DATABANK_BATTERY = new Slot(DATABANK, "battery", R.string.databank_default_battery, R.string.label_world_battery);
    static final Slot[] DATABANK_SLOTS = {DATABANK_TOP, DATABANK_BRAND, DATABANK_WR, DATABANK_LEFT, DATABANK_RIGHT,
            DATABANK_BATTERY};

    public static final Slot ROMAN_BRAND = new Slot(ROMAN, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot ROMAN_WR = new Slot(ROMAN, "wr", R.string.roman_default_wr, R.string.label_roman_wr);
    public static final Slot ROMAN_LEFT6 = new Slot(ROMAN, "left6", R.string.default_left6, R.string.label_roman_left6);
    public static final Slot ROMAN_RIGHT6 = new Slot(ROMAN, "right6", R.string.default_right6, R.string.label_roman_right6);
    static final Slot[] ROMAN_SLOTS = {ROMAN_BRAND, ROMAN_WR, ROMAN_LEFT6, ROMAN_RIGHT6};

    private DialTexts() {
    }

    public static String get(Context context, Slot slot) {
        return prefs(context, slot).getString(slot.key, context.getString(slot.defaultRes));
    }

    public static String getDefault(Context context, Slot slot) {
        return context.getString(slot.defaultRes);
    }

    public static void set(Context context, Slot slot, String value) {
        prefs(context, slot).edit().putString(slot.key, value.trim()).apply();
    }

    private static SharedPreferences prefs(Context context, Slot slot) {
        return context.getSharedPreferences(slot.prefs, Context.MODE_PRIVATE);
    }
}
