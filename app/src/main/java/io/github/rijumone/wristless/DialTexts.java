package io.github.rijumone.wristless;

import android.content.Context;
import android.content.SharedPreferences;

import java.util.Locale;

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

    /** The key of each face's upper text, the line a real watch prints its brand on. */
    private static final String PRIMARY = "brand";

    private static final String DIVER = "diver_dial_text";
    private static final String WORLD = "world_dial_text";
    private static final String OCTAGON = "octagon_dial_text";
    private static final String SPORTS = "sports_dial_text";
    private static final String DATABANK = "databank_dial_text";
    private static final String ROMAN = "roman_dial_text";
    private static final String RETRO = "retro_dial_text";
    private static final String RETRO_BLACK = "retroblack_dial_text";
    private static final String SOLAR = "solar_dial_text";
    private static final String DUO = "duo_dial_text";
    private static final String MOON = "moon_dial_text";
    private static final String REEF = "reef_dial_text";
    private static final String CHRONO = "chrono_dial_text";
    private static final String SUNSET = "sunset_dial_text";
    private static final String CIRCUIT = "circuit_dial_text";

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

    public static final Slot RETRO_BRAND = new Slot(RETRO, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot RETRO_ALARM = new Slot(RETRO, "alarm", R.string.retro_default_alarm, R.string.label_retro_alarm);
    public static final Slot RETRO_BAND = new Slot(RETRO, "band", R.string.retro_default_band, R.string.label_retro_band);
    public static final Slot RETRO_ILLUM = new Slot(RETRO, "illum", R.string.retro_default_illum, R.string.label_retro_illum);
    public static final Slot RETRO_WR = new Slot(RETRO, "wr", R.string.retro_default_wr, R.string.label_retro_wr);
    public static final Slot RETRO_LIGHT = new Slot(RETRO, "light", R.string.retro_default_light, R.string.label_retro_light);
    public static final Slot RETRO_MODE = new Slot(RETRO, "mode", R.string.retro_default_mode, R.string.label_retro_mode);
    public static final Slot RETRO_START = new Slot(RETRO, "start", R.string.retro_default_start, R.string.label_retro_start);
    static final Slot[] RETRO_SLOTS = {RETRO_BRAND, RETRO_ALARM, RETRO_BAND, RETRO_ILLUM, RETRO_WR, RETRO_LIGHT,
            RETRO_MODE, RETRO_START};

    public static final Slot RETRO_BLACK_BRAND = new Slot(RETRO_BLACK, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot RETRO_BLACK_BADGE = new Slot(RETRO_BLACK, "badge", R.string.retroblack_default_badge, R.string.label_retroblack_badge);
    public static final Slot RETRO_BLACK_BAND = new Slot(RETRO_BLACK, "band", R.string.retroblack_default_band, R.string.label_retroblack_band);
    public static final Slot RETRO_BLACK_ILLUM = new Slot(RETRO_BLACK, "illum", R.string.retro_default_illum, R.string.label_retroblack_illum);
    public static final Slot RETRO_BLACK_WR = new Slot(RETRO_BLACK, "wr", R.string.retro_default_wr, R.string.label_retro_wr);
    public static final Slot RETRO_BLACK_LIGHT = new Slot(RETRO_BLACK, "light", R.string.retro_default_light, R.string.label_retro_light);
    public static final Slot RETRO_BLACK_MODE = new Slot(RETRO_BLACK, "mode", R.string.retro_default_mode, R.string.label_retro_mode);
    public static final Slot RETRO_BLACK_START = new Slot(RETRO_BLACK, "start", R.string.retro_default_start, R.string.label_retro_start);
    static final Slot[] RETRO_BLACK_SLOTS = {RETRO_BLACK_BRAND, RETRO_BLACK_BADGE, RETRO_BLACK_BAND, RETRO_BLACK_ILLUM,
            RETRO_BLACK_WR, RETRO_BLACK_LIGHT, RETRO_BLACK_MODE, RETRO_BLACK_START};

    public static final Slot SOLAR_BRAND = new Slot(SOLAR, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot SOLAR_SUB = new Slot(SOLAR, "sub", R.string.default_brand, R.string.label_solar_sub);
    public static final Slot SOLAR_UPPER = new Slot(SOLAR, "upper", R.string.solar_default_upper, R.string.label_solar_upper);
    public static final Slot SOLAR_LOWER = new Slot(SOLAR, "lower", R.string.solar_default_lower, R.string.label_solar_lower);
    public static final Slot SOLAR_WT = new Slot(SOLAR, "wt", R.string.solar_default_wt, R.string.label_solar_wt);
    public static final Slot SOLAR_RCVD = new Slot(SOLAR, "rcvd", R.string.solar_default_rcvd, R.string.label_solar_rcvd);
    public static final Slot SOLAR_RING = new Slot(SOLAR, "ring", R.string.solar_default_ring, R.string.label_solar_ring);
    static final Slot[] SOLAR_SLOTS = {SOLAR_BRAND, SOLAR_SUB, SOLAR_UPPER, SOLAR_LOWER, SOLAR_WT, SOLAR_RCVD, SOLAR_RING};

    public static final Slot DUO_BRAND = new Slot(DUO, "brand", R.string.default_brand, R.string.label_world_brand);
    public static final Slot DUO_MOVEMENT = new Slot(DUO, "movement", R.string.duo_default_movement, R.string.label_duo_movement);
    public static final Slot DUO_WR = new Slot(DUO, "wr", R.string.duo_default_wr, R.string.label_duo_wr);
    static final Slot[] DUO_SLOTS = {DUO_BRAND, DUO_MOVEMENT, DUO_WR};

    public static final Slot MOON_BRAND = new Slot(MOON, "brand", R.string.default_brand, R.string.label_brand);
    public static final Slot MOON_WR = new Slot(MOON, "wr", R.string.octagon_default_wr, R.string.label_octagon_wr);
    public static final Slot MOON_DEPTH = new Slot(MOON, "depth", R.string.octagon_default_depth, R.string.label_octagon_depth);
    public static final Slot MOON_LEFT6 = new Slot(MOON, "left6", R.string.default_left6, R.string.label_left6);
    public static final Slot MOON_RIGHT6 = new Slot(MOON, "right6", R.string.default_right6, R.string.label_right6);
    static final Slot[] MOON_SLOTS = {MOON_BRAND, MOON_WR, MOON_DEPTH, MOON_LEFT6, MOON_RIGHT6};

    public static final Slot REEF_BRAND = new Slot(REEF, "brand", R.string.default_brand, R.string.label_brand);
    public static final Slot REEF_AUTO = new Slot(REEF, "auto", R.string.reef_default_auto, R.string.label_reef_auto);
    public static final Slot REEF_WR = new Slot(REEF, "wr", R.string.octagon_default_wr, R.string.label_reef_wr);
    public static final Slot REEF_DEPTH = new Slot(REEF, "depth", R.string.reef_default_depth, R.string.label_reef_depth);
    static final Slot[] REEF_SLOTS = {REEF_BRAND, REEF_AUTO, REEF_WR, REEF_DEPTH};

    public static final Slot CHRONO_BRAND = new Slot(CHRONO, "brand", R.string.default_brand, R.string.label_brand);
    public static final Slot CHRONO_WR = new Slot(CHRONO, "wr", R.string.chrono_default_wr, R.string.label_chrono_wr);
    public static final Slot CHRONO_MINUTE = new Slot(CHRONO, "minute", R.string.chrono_default_minute, R.string.label_chrono_minute);
    public static final Slot CHRONO_LEFT6 = new Slot(CHRONO, "left6", R.string.default_left6, R.string.label_left6);
    public static final Slot CHRONO_RIGHT6 = new Slot(CHRONO, "right6", R.string.default_right6, R.string.label_right6);
    static final Slot[] CHRONO_SLOTS = {CHRONO_BRAND, CHRONO_WR, CHRONO_MINUTE, CHRONO_LEFT6, CHRONO_RIGHT6};

    public static final Slot SUNSET_BRAND = new Slot(SUNSET, "brand", R.string.default_brand, R.string.label_brand);
    public static final Slot SUNSET_AUTO = new Slot(SUNSET, "auto", R.string.reef_default_auto, R.string.label_reef_auto);
    public static final Slot SUNSET_WR = new Slot(SUNSET, "wr", R.string.octagon_default_wr, R.string.label_reef_wr);
    public static final Slot SUNSET_DEPTH = new Slot(SUNSET, "depth", R.string.reef_default_depth, R.string.label_reef_depth);
    static final Slot[] SUNSET_SLOTS = {SUNSET_BRAND, SUNSET_AUTO, SUNSET_WR, SUNSET_DEPTH};

    public static final Slot CIRCUIT_BADGE = new Slot(CIRCUIT, "badge", R.string.default_brand, R.string.label_badge);
    public static final Slot CIRCUIT_BRAND = new Slot(CIRCUIT, "brand", R.string.default_brand, R.string.label_brand);
    public static final Slot CIRCUIT_SUB = new Slot(CIRCUIT, "sub", R.string.default_brand, R.string.label_solar_sub);
    public static final Slot CIRCUIT_RESET = new Slot(CIRCUIT, "reset", R.string.circuit_default_reset, R.string.label_circuit_reset);
    public static final Slot CIRCUIT_LIGHT = new Slot(CIRCUIT, "light", R.string.retro_default_light, R.string.label_circuit_light);
    public static final Slot CIRCUIT_MODE = new Slot(CIRCUIT, "mode", R.string.retro_default_mode, R.string.label_circuit_mode);
    public static final Slot CIRCUIT_START = new Slot(CIRCUIT, "start", R.string.circuit_default_start, R.string.label_circuit_start);
    public static final Slot CIRCUIT_WR = new Slot(CIRCUIT, "wr", R.string.circuit_default_wr, R.string.label_circuit_wr);
    public static final Slot CIRCUIT_SAPPHIRE = new Slot(CIRCUIT, "sapphire", R.string.circuit_default_sapphire, R.string.label_circuit_sapphire);
    public static final Slot CIRCUIT_SPL = new Slot(CIRCUIT, "spl", R.string.circuit_default_spl, R.string.label_circuit_spl);
    public static final Slot CIRCUIT_LAP = new Slot(CIRCUIT, "lap", R.string.circuit_default_lap, R.string.label_circuit_lap);
    public static final Slot CIRCUIT_DST = new Slot(CIRCUIT, "dst", R.string.circuit_default_dst, R.string.label_circuit_dst);
    public static final Slot CIRCUIT_RCVD = new Slot(CIRCUIT, "rcvd", R.string.solar_default_rcvd, R.string.label_circuit_rcvd);
    public static final Slot CIRCUIT_LEFT6 = new Slot(CIRCUIT, "left6", R.string.default_left6, R.string.label_left6);
    public static final Slot CIRCUIT_RIGHT6 = new Slot(CIRCUIT, "right6", R.string.default_right6, R.string.label_right6);
    static final Slot[] CIRCUIT_SLOTS = {CIRCUIT_BADGE, CIRCUIT_BRAND, CIRCUIT_SUB, CIRCUIT_RESET, CIRCUIT_LIGHT,
            CIRCUIT_MODE, CIRCUIT_START, CIRCUIT_WR, CIRCUIT_SAPPHIRE, CIRCUIT_SPL, CIRCUIT_LAP, CIRCUIT_DST, CIRCUIT_RCVD,
            CIRCUIT_LEFT6, CIRCUIT_RIGHT6};

    private DialTexts() {
    }

    /**
     * The text the face prints. A face's upper text (the brand line, empty by default) shows the city of the time
     * zone chosen for the face, while the user hasn't written anything there.
     */
    public static String get(Context context, Slot slot) {
        String text = stored(context, slot);
        if (text.isEmpty()) {
            String city = zoneCity(context, slot);
            if (city != null) {
                return city;
            }
        }
        return text;
    }

    /** The text as the user wrote it, without the time zone's city. */
    static String stored(Context context, Slot slot) {
        return prefs(context, slot).getString(slot.key, context.getString(slot.defaultRes));
    }

    /**
     * For a face's upper text, the city of the zone chosen for the face, in capitals; null for other lines, or if the
     * face follows the phone. World Time shows the city in its LCD window instead.
     */
    static String zoneCity(Context context, Slot slot) {
        if (!PRIMARY.equals(slot.key)) {
            return null;
        }
        for (Face face : Face.values()) {
            for (Slot s : face.slots) {
                if (s == slot) {
                    return face == Face.WORLD || Zones.chosen(context, face).isEmpty() ? null
                            : Zones.city(Zones.of(context, face)).toUpperCase(Locale.ROOT);
                }
            }
        }
        return null;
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
