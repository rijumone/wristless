package io.github.rijumone.wristless;

import android.content.Context;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/**
 * The device time zone as a place: its city, from the zone's name, and the coordinates the time
 * zone database gives that city (assets/zones.tsv, made by tools/gen_world.py). No location
 * permission is involved: this is where the time zone is, not where the phone is.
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

    private static Map<String, float[]> coordinates;

    private Zones() {
    }

    static Place current(Context context) {
        String id = ZoneId.systemDefault().getId();
        int slash = id.lastIndexOf('/');
        if (id.startsWith("Etc/") || slash < 0) {
            return new Place("UTC", false, 0f, 0f);  // UTC, GMT and fixed offsets: no city
        }
        String name = id.substring(slash + 1).replace('_', ' ').toUpperCase(Locale.ROOT);
        float[] at = load(context).get(id);
        return at == null ? new Place(name, false, 0f, 0f) : new Place(name, true, at[0], at[1]);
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

    private static synchronized Map<String, float[]> load(Context context) {
        if (coordinates != null) {
            return coordinates;
        }
        Map<String, float[]> map = new HashMap<>();
        try (BufferedReader in = new BufferedReader(new InputStreamReader(
                context.getAssets().open("zones.tsv"), StandardCharsets.UTF_8))) {
            String line;
            while ((line = in.readLine()) != null) {
                if (line.startsWith("#") || line.isEmpty()) {
                    continue;
                }
                String[] cols = line.split("\t");
                map.put(cols[0], new float[]{Float.parseFloat(cols[1]), Float.parseFloat(cols[2])});
            }
        } catch (IOException e) {
            // Without the table the city still shows, unmarked.
        }
        coordinates = map;
        return map;
    }
}
