package io.github.rijumone.wristless;

import android.content.Context;
import android.content.SharedPreferences;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.text.Collator;
import java.time.DateTimeException;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * Time zones as places: each face's chosen zone, the city it is named after, and the coordinates the
 * time zone database gives that city (assets/zones.tsv, made by tools/gen_world.py). No location
 * permission is involved: this is where the time zone is, not where the phone is.
 *
 * <p>A face either follows the phone's time zone (the default, stored as "") or shows the time in a
 * zone the user chose for it, for all its widgets.
 */
final class Zones {

    static final class Place {
        final String name;
        final boolean hasLocation;
        final float lat;
        final float lon;

        Place(String name, boolean hasLocation, float lat, float lon) {
            this.name = name;
            this.hasLocation = hasLocation;
            this.lat = lat;
            this.lon = lon;
        }
    }

    private static final String PREFS = "face_zones";

    /** Zone id to latitude and longitude. */
    private static Map<String, float[]> coordinates;
    /** The cities the database lists, one per zone, without the other names some of them have. */
    private static List<String> cities;

    private Zones() {
    }

    // --- Each face's zone -------------------------------------------------------------------------

    /** The zone chosen for the face, or "" when it follows the phone. */
    static String chosen(Context context, Face face) {
        String id = prefs(context).getString(face.name(), "");
        return id.isEmpty() || parse(id) == null ? "" : id;
    }

    static void set(Context context, Face face, String id) {
        prefs(context).edit().putString(face.name(), id).apply();
    }

    /** The zone the face shows the time in. */
    static ZoneId of(Context context, Face face) {
        String id = chosen(context, face);
        return id.isEmpty() ? ZoneId.systemDefault() : ZoneId.of(id);
    }

    /** For a clock view's setTimeZone: the chosen zone, or null to follow the phone. */
    static String forViews(Context context, Face face) {
        String id = chosen(context, face);
        return id.isEmpty() ? null : id;
    }

    // --- Names ------------------------------------------------------------------------------------

    /** The city a zone is named after, e.g. "Buenos Aires"; "UTC" for UTC, GMT and fixed offsets. */
    static String city(ZoneId zone) {
        String id = zone.getId();
        int slash = id.lastIndexOf('/');
        if (id.startsWith("Etc/") || slash < 0) {
            return "UTC";
        }
        return id.substring(slash + 1).replace('_', ' ');
    }

    /** "Kolkata  (UTC+5:30)", with the zone's offset now. */
    static String label(ZoneId zone) {
        String city = city(zone);
        String offset = offsetLabel(zone.getRules().getOffset(Instant.now()));
        return "UTC".equals(city) ? offset : city + "  (" + offset + ")";
    }

    /** "UTC", "UTC+5:30", "UTC-4". */
    static String offsetLabel(ZoneOffset offset) {
        int total = offset.getTotalSeconds();
        if (total == 0) {
            return "UTC";
        }
        int abs = Math.abs(total);
        int hours = abs / 3600, minutes = abs % 3600 / 60;
        return "UTC" + (total < 0 ? "-" : "+") + hours + (minutes == 0 ? "" : String.format(Locale.ROOT, ":%02d", minutes));
    }

    /** The zones to choose from: UTC, then one per city in the time zone database, by city name. */
    static List<String> choices(Context context) {
        Set<String> known = ZoneId.getAvailableZoneIds();
        List<String> ids = new ArrayList<>();
        load(context);
        for (String id : cities) {
            if (known.contains(id)) {
                ids.add(id);
            }
        }
        Collator collator = Collator.getInstance();
        ids.sort((a, b) -> collator.compare(city(ZoneId.of(a)), city(ZoneId.of(b))));
        ids.add(0, "UTC");
        return ids;
    }

    // --- Places -----------------------------------------------------------------------------------

    /** The zone's city in capitals, and where it is, if the table knows. */
    static Place place(Context context, ZoneId zone) {
        String name = city(zone).toUpperCase(Locale.ROOT);
        if ("UTC".equals(name)) {
            return new Place(name, false, 0f, 0f);
        }
        float[] at = load(context).get(zone.getId());
        return at == null ? new Place(name, false, 0f, 0f) : new Place(name, true, at[0], at[1]);
    }

    private static ZoneId parse(String id) {
        try {
            return ZoneId.of(id);
        } catch (DateTimeException e) {
            return null;      // e.g. a zone this phone's database doesn't have
        }
    }

    private static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    private static synchronized Map<String, float[]> load(Context context) {
        if (coordinates != null) {
            return coordinates;
        }
        Map<String, float[]> map = new HashMap<>();
        List<String> listed = new ArrayList<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(
                context.getAssets().open("zones.tsv"), StandardCharsets.UTF_8))) {
            String line;
            while ((line = in.readLine()) != null) {
                if (line.startsWith("#") || line.isEmpty()) {
                    continue;
                }
                String[] cols = line.split("\t");
                map.put(cols[0], new float[]{Float.parseFloat(cols[1]), Float.parseFloat(cols[2])});
                if (cols.length > 3 && "1".equals(cols[3])) {
                    listed.add(cols[0]);
                }
            }
        } catch (IOException e) {
            // Without the table the city still shows, unmarked.
        }
        coordinates = map;
        cities = listed;
        return map;
    }
}
