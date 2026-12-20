package io.github.rijumone.wristless;

import java.util.HashMap;
import java.util.Map;

/**
 * Ready-made colour palettes for the analog faces. The website's customiser offers the same ones
 * (docs/app.js), so change both together.
 */
final class Presets {

    /** A named palette: the colours that differ from the face's defaults. */
    static final class Preset {
        final int nameRes;
        private final Map<String, Integer> colors = new HashMap<>();

        /** The colours are pairs of a section's key and its colour. */
        Preset(int nameRes, Object... colors) {
            this.nameRes = nameRes;
            for (int i = 0; i < colors.length; i += 2) {
                this.colors.put((String) colors[i], (Integer) colors[i + 1]);
            }
        }

        int color(AnalogFace.Section section) {
            return colors.getOrDefault(section.key, section.defaultColor);
        }
    }

    private static final Preset[] DIVER = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_baukasten_blue,
                    "bezel", 0xFF0581FE,
                    "dial", 0xFF08172E,
                    "accent", 0xFFEFC11B,
                    "lume", 0xFFEFFCFC),
            new Preset(R.string.preset_vermilion,
                    "bezel", 0xFF141517,
                    "dial", 0xFF161618,
                    "accent", 0xFFF54D25,
                    "bezel_print", 0xFFF54D25),
            new Preset(R.string.preset_gilt_vintage,
                    "bezel", 0xFF1E1B18,
                    "bezel_print", 0xFFE6C373,
                    "dial", 0xFF141312,
                    "dial_print", 0xFFE6C373,
                    "indices", 0xFFD9B563,
                    "hands", 0xFFE2BD6B,
                    "lume", 0xFFECE4CB,
                    "accent", 0xFFD9283A),
    };
    private static final Preset[] OCTAGON = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_baukasten_yellow,
                    "dial", 0xFFEFC11B,
                    "dial_print", 0xFF000000,
                    "indices", 0xFF222222,
                    "hands", 0xFF181818,
                    "seconds", 0xFFF54D25),
            new Preset(R.string.preset_ice_slate,
                    "case", 0xFFEFFCFC,
                    "dial", 0xFF1C2430,
                    "seconds", 0xFF0581FE),
            new Preset(R.string.preset_midnight_rose,
                    "case", 0xFFD7A58D,
                    "dial", 0xFF181A22,
                    "indices", 0xFFE3B39A,
                    "hands", 0xFFE3B39A,
                    "seconds", 0xFFE3B39A),
    };
    private static final Preset[] SPORTS = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_pepsi,
                    "bezel", 0xFF14387D,
                    "bezel_lower", 0xFFB8252A,
                    "dial", 0xFF101C33,
                    "gmt", 0xFFF54D25,
                    "seconds", 0xFFF54D25),
            new Preset(R.string.preset_baukasten_pop,
                    "bezel", 0xFF0581FE,
                    "bezel_lower", 0xFFF54D25,
                    "dial", 0xFF121316,
                    "gmt", 0xFFEFC11B),
            new Preset(R.string.preset_batman,
                    "bezel", 0xFF141517,
                    "bezel_lower", 0xFF0581FE,
                    "dial", 0xFF111317,
                    "gmt", 0xFF0581FE),
            new Preset(R.string.preset_cola,
                    "bezel", 0xFF141517,
                    "bezel_lower", 0xFFA8232B,
                    "dial", 0xFF121214,
                    "gmt", 0xFFD93A36),
            new Preset(R.string.preset_midnight,
                    "bezel", 0xFF0D1220,
                    "bezel_lower", 0xFF22365F,
                    "dial", 0xFF0E1526,
                    "gmt", 0xFF9FB4D8),
    };
    private static final Preset[] ROMAN = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_silver,
                    "case", 0xFFCFD0D2,
                    "dial", 0xFFDEDEDF,
                    "dial_print", 0xFF16171A,
                    "hands", 0xFF2A2B2E,
                    "seconds", 0xFF3C3D41),
            new Preset(R.string.preset_rose_gold,
                    "case", 0xFFEFB398,
                    "hands", 0xFFD08A6C,
                    "seconds", 0xFFD08A6C),
            new Preset(R.string.preset_steel_gold,
                    "case", 0xFFCFD0D2),
            new Preset(R.string.preset_steel_ice,
                    "case", 0xFFCDD0D3,
                    "dial", 0xFFEFFCFC,
                    "dial_print", 0xFF101418,
                    "hands", 0xFF0581FE,
                    "seconds", 0xFFF54D25),
            new Preset(R.string.preset_noir_gold,
                    "case", 0xFFEFC11B,
                    "dial", 0xFF151517,
                    "dial_print", 0xFFF4E0AC,
                    "hands", 0xFFEFC11B,
                    "seconds", 0xFFF54D25),
            new Preset(R.string.preset_salmon_dial,
                    "case", 0xFFC8C8C9,
                    "dial", 0xFFE8A88E,
                    "dial_print", 0xFF1C1816,
                    "hands", 0xFF2A2C32,
                    "seconds", 0xFF0581FE),
    };
    private static final Preset[] SOLAR = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_deep_navy,
                    "ring", 0xFF0E1526,
                    "dial", 0xFF2A4C8F,
                    "small_print", 0xFF9CC3E6),
            new Preset(R.string.preset_oxblood,
                    "ring", 0xFF1C1013,
                    "dial", 0xFF96293A,
                    "small_print", 0xFFE3BBAE),
            new Preset(R.string.preset_black_gold,
                    "case", 0xFFD9B768,
                    "dial", 0xFF34322E,
                    "dial_print", 0xFFEAD6A0,
                    "small_print", 0xFFC4A75E,
                    "indices", 0xFFE2BD6B,
                    "hands", 0xFFE2BD6B,
                    "seconds", 0xFFD9B563),
    };
    private static final Preset[] DUO = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_steel_navy,
                    "case", 0xFFD3D5D9,
                    "dial", 0xFF1F3F86,
                    "indices", 0xFFDCE0E6,
                    "dial_print", 0xFFDCE0E6,
                    "hands", 0xFFE4E7EB,
                    "lcd", 0xFFB9C0B0),
            new Preset(R.string.preset_all_gold,
                    "case", 0xFFE0B65A,
                    "dial", 0xFFE3C27A,
                    "indices", 0xFF3A2A10,
                    "dial_print", 0xFF3A2A10,
                    "hands", 0xFF4A3614,
                    "lcd", 0xFFC9BC94),
            new Preset(R.string.preset_night_display,
                    "case", 0xFF55575C,
                    "dial", 0xFF24262B,
                    "indices", 0xFFF54D25,
                    "dial_print", 0xFFC9CDD3,
                    "hands", 0xFFE4E7EB,
                    "lcd", 0xFF1B1D1A,
                    "lcd_ink", 0xFFF2A23A),
    };
    private static final Preset[] MOON = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_midnight,
                    "dial", 0xFF1B2547,
                    "subdial", 0xFF141C38,
                    "indices", 0xFFE4E7EB,
                    "dial_print", 0xFFDCE0E6,
                    "hands", 0xFFE4E7EB,
                    "seconds", 0xFFE4E7EB,
                    "moon", 0xFFE9D9A8,
                    "sky", 0xFF0B1230),
            new Preset(R.string.preset_rose_gold,
                    "case", 0xFFE9BBA4,
                    "dial", 0xFFF6ECE2,
                    "subdial", 0xFFF6ECE2,
                    "indices", 0xFFA9624A,
                    "dial_print", 0xFF4A352C,
                    "hands", 0xFFA9624A,
                    "seconds", 0xFFA9624A,
                    "moon", 0xFFE3B07A,
                    "sky", 0xFF3A2A44),
            new Preset(R.string.preset_black_gold,
                    "case", 0xFFDDBA68,
                    "dial", 0xFF23221F,
                    "subdial", 0xFF2B2A26,
                    "indices", 0xFFE2BD6B,
                    "dial_print", 0xFFEAD6A0,
                    "hands", 0xFFE2BD6B,
                    "seconds", 0xFFE2BD6B,
                    "moon", 0xFFE2BD6B,
                    "sky", 0xFF22346B),
    };

    private static final Preset[] REEF = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_lagoon,
                    "bezel", 0xFF0C1830,
                    "bezel_quarter", 0xFF2F8FD0,
                    "dial", 0xFF3A6496,
                    "seconds", 0xFFF2A21E),
            new Preset(R.string.preset_ember,
                    "bezel", 0xFF141416,
                    "bezel_quarter", 0xFFF2811D,
                    "dial", 0xFF565A60,
                    "seconds", 0xFFF2811D),
            new Preset(R.string.preset_kelp,
                    "bezel", 0xFF0E2219,
                    "bezel_quarter", 0xFFD9B45B,
                    "bezel_print", 0xFFF0E6CC,
                    "dial", 0xFF3E7355,
                    "dial_print", 0xFFF3ECD8,
                    "lume", 0xFFF1EAD2,
                    "seconds", 0xFFE3B549),
    };

    private static final Preset[] CHRONO = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_steel_black,
                    "case", 0xFFD9DCDF,
                    "bezel", 0xFF1C1C1E,
                    "bezel_print", 0xFFE9ECEF,
                    "dial", 0xFF2B2D31,
                    "dial_print", 0xFFE6E8EA,
                    "subdial", 0xFF35383D,
                    "rings", 0xFFC9CDD2,
                    "indices", 0xFFDCE0E4,
                    "hands", 0xFFDCE0E4,
                    "seconds", 0xFFE4E7EB),
            new Preset(R.string.preset_steel_navy,
                    "case", 0xFFD3D6D9,
                    "bezel", 0xFF14213D,
                    "bezel_print", 0xFFE4E8EE,
                    "dial", 0xFF233B6E,
                    "dial_print", 0xFFE8ECF2,
                    "subdial", 0xFF2C467D,
                    "rings", 0xFFC5CAD1,
                    "indices", 0xFFE2E5E9,
                    "hands", 0xFFE2E5E9,
                    "seconds", 0xFFE2E5E9),
            new Preset(R.string.preset_black_gold,
                    "case", 0xFF3A3936,
                    "bezel", 0xFF161616,
                    "bezel_print", 0xFFE2BD6B,
                    "dial", 0xFF22211F,
                    "dial_print", 0xFFE2C27A,
                    "subdial", 0xFF2A2926,
                    "rings", 0xFFD9B468,
                    "indices", 0xFFE2BD6B,
                    "lume", 0xFFF0E7CF,
                    "hands", 0xFFE2BD6B,
                    "seconds", 0xFFE2BD6B),
    };

    private static final Preset[] SUNSET = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_deep_navy,
                    "bezel", 0xFF0E1A33,
                    "bezel_quarter", 0xFF7FB2E5,
                    "dial", 0xFF4C86C8,
                    "seconds", 0xFF8CC0F0),
            new Preset(R.string.preset_oxblood,
                    "bezel", 0xFF1A1314,
                    "bezel_quarter", 0xFFC2483E,
                    "dial", 0xFFC2413A,
                    "seconds", 0xFFE0574A),
            new Preset(R.string.preset_kelp,
                    "bezel", 0xFF0E2219,
                    "bezel_quarter", 0xFFD9B45B,
                    "bezel_print", 0xFFF0E6CC,
                    "dial", 0xFF4E9468,
                    "dial_print", 0xFFF3ECD8,
                    "lume", 0xFFF1EAD2,
                    "seconds", 0xFFE3B549),
    };

    private static final Preset[] CIRCUIT = {
            new Preset(R.string.preset_default),
            new Preset(R.string.preset_blue_line,
                    "accent", 0xFF2F80E4,
                    "subdial_hand", 0xFF4FA3FF,
                    "lcd_ink", 0xFFBFD9F2),
            new Preset(R.string.preset_black_gold,
                    "bezel_print", 0xFFE6CB86,
                    "ring", 0xFFEDE0BF,
                    "accent", 0xFFD2A13A,
                    "dial_print", 0xFFEBD9A8,
                    "indices", 0xFFE2C37A,
                    "hands", 0xFFE2C37A,
                    "subdial_hand", 0xFFE2B84E,
                    "lcd_ink", 0xFFE8D3A0),
            new Preset(R.string.preset_lime,
                    "inserts", 0xFF6E7378,
                    "accent", 0xFFA6D93A,
                    "subdial_hand", 0xFFB8E84A,
                    "lcd_ink", 0xFFCFEFA0,
                    "ring", 0xFFF2F4EE),
    };

    private Presets() {
    }

    /** The face's palettes, its defaults first; none for a digital face. */
    static Preset[] of(Face face) {
        switch (face) {
            case DIVER:
                return DIVER;
            case OCTAGON:
                return OCTAGON;
            case SPORTS:
                return SPORTS;
            case ROMAN:
                return ROMAN;
            case SOLAR:
                return SOLAR;
            case DUO:
                return DUO;
            case MOON:
                return MOON;
            case REEF:
                return REEF;
            case CHRONO:
                return CHRONO;
            case SUNSET:
                return SUNSET;
            case CIRCUIT:
                return CIRCUIT;
            default:
                return new Preset[0];
        }
    }
}
