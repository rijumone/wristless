#!/usr/bin/env python3
"""Generate the artwork and data for the "Data Bank" face.

A steel databank watch: a curved top band with raised lettering, black-edged glass over a grey
print plate, a big LCD with a dot-matrix day, the time with seconds, and the year and date, four
side pushers and two large ones below the display.

Everything is measured from a reference photo and kept in its pixel
coordinates. The watch itself is painted by databank_art.py, at PAINT_SCALE pixels per photo pixel.
DataBankFace.java places the live parts over it. The photo is small, so the numbers it gets are UNITS
times larger: text sizes of a few units would be rounded.

Outputs (paths relative to the repo root):
  res/drawable-nodpi/databank_face.webp     the watch, without its editable print and live parts
  res/drawable-nodpi/databank_face_lit.webp the watch with its backlight on
  res/drawable-nodpi/databank_preview.webp  the same with everything showing, for the widget picker
  res/drawable/databank_sec_*.xml           seconds digits on a wheel turned by an AnalogClock (see
                                            gen_world.py for how the wheel works)
  res/font/dial_print.ttf                   the bold print font, with an A without its crossbar
  java/.../DataBankGeometry.java            positions shared with DataBankFace.java
  docs/watches-data.js, docs/assets/watches/databank.webp and databank_lit.webp   the website's copy

Requires fontTools, numpy, scipy, Pillow and cairocffi. Run from the repo root (pass --png FILE to
also write the preview as a PNG):

    python3 tools/gen_databank.py
"""
import copy
import os
import sys

from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import databank_art  # noqa: E402
import gen_world as gw  # noqa: E402
import paint  # noqa: E402
from dialkit import write_web_face  # noqa: E402
from gen_world import DOCS, DRAWABLE, FONTS, JAVA, f, poly  # noqa: E402

TOOL = "tools/gen_databank.py"
SEG_FONT = os.path.join(FONTS, "dial_lcd_upright_bold.ttf")    # tools/gen_lcd_font.py
DATE_FONT = os.path.join(FONTS, "dial_lcd_upright.ttf")

# The face, in photo pixels: x, y, width, height.
FACE_BOX = (136.5, 143.5, 354.0, 319.0)
PAINT_SCALE = 3.2
UNITS = 3.0

# --- Geometry (photo pixels) ----------------------------------------------------------------------

LCD_INK = "#FF11161A"
LCD_PRINT = "#FF2C302D"
SEG_SHADOW = [(0.7, 0.5, 0.08), (1.1, 0.85, 0.07), (1.5, 1.2, 0.05)]

# Raised lettering, from the bottom up: offset x and y, line width added to the letters, colour.
EMBOSS = [(1.05, 1.15, 0.9, "#401B2427"), (0.65, 0.7, 0.9, "#8C1B2427"), (-0.5, -0.55, 0.6, "#FFFFFFFF"), (0.0, 0.0, 0.7, "#E6566368")]

# Font -> its file, its Android resource and its name in docs/styles.css.
TYPES = {"bold": ("archivo_expanded_bold.ttf", "ArchivoExpandedBold"), "print": ("dial_print.ttf", "DialPrint"),
         "semibold": ("archivo_expanded_semibold.ttf", "ArchivoExpandedSemibold"), "narrow": ("archivo_semibold.ttf", "ArchivoSemibold")}

# Editable print: key, default, font, centre x and y, cap height, width on the photo, widest allowed,
# slant, tracking, boldness (a line added to the letters' edges), colour, raised.
LABELS = [
    ("top", "ILLUMINATOR", "bold", 313.5, 163.0, 10.2, 143.0, 144.0, 0.2, 1.6, 0.0, "#FFF3F6F7", True),
    ("brand", "", "semibold", 256.5, 196.6, 8.6, 0.0, 84.0, 0.0, 0.0, 0.0, "#FFE4EAE6", False),
    ("wr", "WATER RESIST", "narrow", 362.6, 196.3, 7.0, 70.5, 90.0, 0.0, 1.5, 0.0, "#FFD6DCCB", False),
    ("left", "MULTI LINGUAL", "bold", 271.6, 211.1, 5.7, 76.0, 84.0, 0.22, 0.9, 0.0, "#FF0D1013", False),
    ("right", "DATA BANK", "print", 355.8, 210.6, 7.6, 75.5, 84.0, 0.22, 0.5, 0.0, "#FF0D1013", False),
    ("battery", "10 YEAR BATTERY", "semibold", 313.5, 388.2, 7.2, 129.0, 168.0, 0.0, 1.1, 0.15, "#FFD3D8CA", False),
]
BRAND_SQUEEZE = 1.0

# The dot-matrix day: three 5 x 5 letters. Every dot is two small bars, and the rows lean a little.
DAY_X, DAY_Y = (260.2, 300.4, 341.1), 228.8
DOT_PITCH_X, DOT_PITCH_Y, DOT_W, DOT_H, DOT_SPLIT, DOT_LEAN = 6.65, 4.72, 5.6, 3.3, 0.4, -0.2
DST_X, DST_Y, DST_CAP, DST_W = 386.1, 249.0, 4.8, 18.9

# Segments, placed by the ink box of a full "8".
TIME_TOP, TIME_BOTTOM, TIME_X = 262.7, 315.8, (251.3, 276.9, 307.2, 333.1)
COLON = ((301.2, 273.1, 305.0, 281.1), (300.0, 297.1, 304.0, 305.0))
PM_TOP, PM_BOTTOM, PM_X = 274.1, 312.4, 238.6
SEC_TOP, SEC_BOTTOM, SEC_X, SEC_SQUEEZE = 275.0, 315.9, (359.6, 379.0), 0.98
DATE_TOP, DATE_BOTTOM = 325.0, 343.9
YEAR_X = (251.9, 267.6, 288.1, 304.3)
DATE_X = (328.1, 344.3, 366.7, 382.3)    # month tens, month, day tens, day
DATE_DASH = (358.5, 333.5, 362.8, 335.2)

SEC_WIN = (357.6, 272.6, 399.4, 318.4)
SEC_WHEEL_R = 420.0
SEC_CELL = 46.0
SEC_UNIT_DP = 0.6                        # dp per Java unit for the wheel's intrinsic size

DAY_BOX = (256.0, 225.0, 398.5, 254.5)
TIME_BOX = (234.0, 259.0, SEC_WIN[0], 319.5)
DATE_BOX = (248.0, 322.0, 398.0, 347.0)
EIGHT_W = 222 / 558                      # a full "8"'s ink width over its height

DOTS = {
    "A": [".###.", "#...#", "#####", "#...#", "#...#"],
    "D": ["####.", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "####.", "#....", "#####"],
    "F": ["#####", "#....", "####.", "#....", "#...."],
    "H": ["#...#", "#...#", "#####", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", ".###."],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", ".###."],
    "R": ["####.", "#...#", "####.", "#..#.", "#...#"],
    "S": [".####", "#....", ".###.", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", ".###."],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
}


def print_font():
    """Archivo's expanded bold with its A replaced by a V turned upside down."""
    out = os.path.join(FONTS, "dial_print.ttf")
    font = TTFont(os.path.join(FONTS, TYPES["bold"][0]), recalcTimestamp=False)
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    v = cmap[ord("V")]
    bounds = BoundsPen(glyphs)
    glyphs[v].draw(bounds)
    x0, _, x1, y1 = bounds.bounds
    pen = TTGlyphPen(None)
    glyphs[v].draw(TransformPen(pen, Transform(-1, 0, 0, -1, x0 + x1, y1)))
    font["glyf"][cmap[ord("A")]] = pen.glyph()
    font["hmtx"][cmap[ord("A")]] = font["hmtx"][v]
    for table in ("GPOS", "GSUB", "kern", "GDEF", "DSIG"):
        if table in font:
            del font[table]
    for record in font["name"].names:
        if record.nameID in (1, 4, 6, 16):
            record.string = "DialPrint-Bold" if record.nameID == 6 else "Dial Print"
    font.save(out)


def day_dots(day):
    """The day's letters, as one path."""
    return " ".join(day_dots_from(day, DOTS))


def day_dots_from(day, letters):
    half = (DOT_W - DOT_SPLIT) / 2
    out = []
    for ch, x0 in zip(day, DAY_X):
        for row, line in enumerate(letters[ch]):
            for col, on in enumerate(line):
                if on == "#":
                    x, y = x0 + col * DOT_PITCH_X + row * DOT_LEAN, DAY_Y + row * DOT_PITCH_Y
                    for l in (x, x + half + DOT_SPLIT):
                        out.append(poly([(l, y), (l + half, y), (l + half, y + DOT_H), (l, y + DOT_H)]))
    return out


def all_dots():
    """Every dot of the day's three letters, for their faint ghosts on the lit face."""
    full = {"8": ["#####"] * 5}
    return " ".join(day_dots_from("888", full))


def ghosts(types):
    """The segments of the seconds, day, DST, year and date, for their faint ghosts on the lit face. DataBankFace adds
    the time's and P's."""
    digits = "0123456789"
    parts = [gw.ghost(SEG_FONT, chars, x, SEC_TOP, SEC_BOTTOM, SEC_SQUEEZE) for chars, x in zip(("012345", digits), SEC_X)]
    parts += [gw.ghost(DATE_FONT, digits, x, DATE_TOP, DATE_BOTTOM) for x in YEAR_X]
    parts += [gw.ghost(DATE_FONT, chars, x, DATE_TOP, DATE_BOTTOM) for chars, x in zip(("1", digits, "0123", digits), DATE_X)]
    l, t, r, b = DATE_DASH
    parts.append(poly([(l, t), (r, t), (r, b), (l, b)]))
    parts.append(all_dots())
    parts.append(types["semibold"].path("DST", DST_X, DST_Y, DST_CAP, width=DST_W, tracking=0.9))
    return " ".join(parts)


def squeeze(types, row):
    _, default, font, _, _, cap, width, _, _, tracking = row[:10]
    return (width - tracking * (len(default) - 1)) / types[font].width(default, cap) if default else BRAND_SQUEEZE


def preview(painter, types):
    """The face showing P 10:58 50 on MON 2008 6-30, as on the photo."""
    p = copy.copy(painter)
    p.px = painter.px.copy()

    def ink(c):
        return "#" + c[3:], int(c[1:3], 16) / 255
    for row in LABELS:
        _, default, font, cx, cy, cap, _, _, slant, tracking, bold, colour, raised = row
        if not default:
            continue

        def at(dx, dy):
            return types[font].path(default, cx + dx, cy + dy, cap, squeeze=squeeze(types, row), skew=slant, tracking=tracking)
        for dx, dy, w, c in EMBOSS if raised else ():
            m = paint.np.maximum(p.mask(at(dx, dy)), p.mask(at(dx, dy), stroke=w))
            p.lay(m, *ink(c))
        p.fill(at(0, 0), *ink(colour))
        if bold:
            p.line(at(0, 0), ink(colour)[0], bold)
    segments = [day_dots("MON"), gw.seg_text(SEG_FONT, "1058", TIME_X, TIME_TOP, TIME_BOTTOM), gw.seg_text(SEG_FONT, "P", (PM_X,), PM_TOP, PM_BOTTOM),
                gw.seg_text(SEG_FONT, "50", SEC_X, SEC_TOP, SEC_BOTTOM, SEC_SQUEEZE), gw.seg_text(DATE_FONT, "2008", YEAR_X, DATE_TOP, DATE_BOTTOM),
                gw.seg_text(DATE_FONT, " 630", DATE_X, DATE_TOP, DATE_BOTTOM)]
    segments += [poly([(l, t), (r, t), (r, b), (l, b)]) for l, t, r, b in (*COLON, DATE_DASH)]
    gw.shadowed(p, " ".join(segments), LCD_INK, SEG_SHADOW)
    p.fill(types["semibold"].path("DST", DST_X, DST_Y, DST_CAP, width=DST_W, tracking=0.9), "#" + LCD_PRINT[3:])
    return p.image()


# --- Output ------------------------------------------------------------------------------------

def up(v):
    """Photo pixels to Java units."""
    return [up(x) for x in v] if isinstance(v, (list, tuple)) else v * UNITS


def lit_colour(c):
    return "#FF" + c[1:].upper()


def java(wheel_size, types):
    x0, y0, w, h = FACE_BOX
    floats = {k: up(v) for k, v in {
        "FACE_X": x0, "FACE_Y": y0, "FACE_W": w, "FACE_H": h, "SEC_WHEEL_R": SEC_WHEEL_R,
        "DAY_Y": DAY_Y, "DOT_PITCH_X": DOT_PITCH_X, "DOT_PITCH_Y": DOT_PITCH_Y, "DOT_W": DOT_W, "DOT_H": DOT_H, "DOT_SPLIT": DOT_SPLIT, "DOT_LEAN": DOT_LEAN,
        "DST_X": DST_X, "DST_Y": DST_Y, "DST_CAP": DST_CAP, "DST_TRACKING": 0.9,
        "TIME_TOP": TIME_TOP, "TIME_BOTTOM": TIME_BOTTOM, "PM_X": PM_X, "PM_TOP": PM_TOP, "PM_BOTTOM": PM_BOTTOM,
        "DATE_TOP": DATE_TOP, "DATE_BOTTOM": DATE_BOTTOM}.items()}
    floats["DST_SQUEEZE"] = (DST_W - 0.9 * 2) / types["semibold"].width("DST", DST_CAP)
    floats["SEC_WHEEL_SIZE"], floats["SEC_UNIT_DP"] = wheel_size, SEC_UNIT_DP
    floats["GHOST"] = databank_art.GHOST
    arrays = {k: up(v) for k, v in {
        "SEC_WIN": SEC_WIN, "DAY_BOX": DAY_BOX, "TIME_BOX": TIME_BOX, "DATE_BOX": DATE_BOX, "DAY_X": DAY_X, "TIME_X": TIME_X, "COLON": COLON,
        "YEAR_X": YEAR_X, "DATE_X": DATE_X, "DATE_DASH": DATE_DASH}.items()}
    arrays["SEG_SHADOW"] = [(x * UNITS, y * UNITS, op) for x, y, op in SEG_SHADOW]
    arrays["EMBOSS"] = [(x * UNITS, y * UNITS, line * UNITS) for x, y, line, _ in EMBOSS]
    lines = gw.java_constants("DataBankGeometry", TOOL, floats, arrays, {"INK": LCD_INK, "LCD_PRINT": LCD_PRINT,
                                                                         "LIT_INK": lit_colour(databank_art.LIT_INK), "LIT_PRINT": lit_colour(databank_art.LIT_PRINT)})
    lines[2] = f"/** Generated by {TOOL}: do not edit. Reference-photo pixels, times {f(UNITS)}. */"
    lines += ["    static final int[] EMBOSS_COLORS = {" + ", ".join("0x" + c[1:] for *_, c in EMBOSS) + "};", "",
              "    /** The day's letters, and for each its five rows of five dots as bits, leftmost highest. */",
              f'    static final String DOT_LETTERS = "{"".join(DOTS)}";',
              "    static final int[][] DOT_ROWS = {"]
    lines += ["            {" + ", ".join(str(int(r.replace("#", "1").replace(".", "0"), 2)) for r in rows) + f"}},    // {ch}" for ch, rows in DOTS.items()]
    lines += ["    };", "", "    /** The editable print, in DialTexts.DATABANK_SLOTS' order. */", "    static final LcdFace.Label[] LABELS = {"]
    for row in LABELS:
        key, _, font, cx, cy, cap, _, max_w, slant, tracking, bold, colour, raised = row
        lines.append(f"            new LcdFace.Label(R.id.text_{key}, DialTexts.DATABANK_{key.upper()}, R.font.{TYPES[font][0][:-4]}, {f(up(cx))}f, "
                     f"{f(up(cy))}f, {f(up(cap))}f, {f(up(max_w))}f, {squeeze(types, row):.3f}f, {f(up(tracking))}f, {f(slant)}f, {f(up(bold))}f, "
                     f"0x{colour[1:]}, {str(raised).lower()}),")
    lines.append("    };")
    return gw.java_end("DataBankGeometry", lines)


def web(types):
    """The website's copy of the numbers, in photo pixels; docs/app.js draws the live parts from them."""
    return {
        "viewBox": " ".join(f(v) for v in FACE_BOX), "image": "./assets/watches/databank.webp",
        "ink": "#" + LCD_INK[3:], "shadow": SEG_SHADOW,
        "emboss": [(x, y, w, "#" + c[3:], round(int(c[1:3], 16) / 255, 2)) for x, y, w, c in EMBOSS],
        "labels": [{"key": r[0], "font": TYPES[r[2]][1], "x": r[3], "y": r[4], "cap": r[5], "size": types[r[2]].size(r[5]), "maxW": r[7], "squeeze": round(squeeze(types, r), 3), "slant": r[8],
                    "tracking": r[9], "bold": r[10], "fill": "#" + r[11][3:], "raised": r[12]} for r in LABELS],
        "dots": {"x": DAY_X, "y": DAY_Y, "pitch": (DOT_PITCH_X, DOT_PITCH_Y), "size": (DOT_W, DOT_H), "split": DOT_SPLIT, "lean": DOT_LEAN, "letters": DOTS},
        "dst": {"font": TYPES["semibold"][1], "x": DST_X, "y": DST_Y, "cap": DST_CAP, "size": types["semibold"].size(DST_CAP), "tracking": 0.9, "fill": "#" + LCD_PRINT[3:],
                "squeeze": round((DST_W - 1.8) / types["semibold"].width("DST", DST_CAP), 3)},
        "time": {"x": TIME_X, "top": TIME_TOP, "bottom": TIME_BOTTOM}, "colon": COLON,
        "pm": {"x": PM_X, "top": PM_TOP, "bottom": PM_BOTTOM},
        "sec": {"x": SEC_X, "top": SEC_TOP, "bottom": SEC_BOTTOM, "squeeze": SEC_SQUEEZE},
        "year": {"x": YEAR_X, "top": DATE_TOP, "bottom": DATE_BOTTOM},
        "date": {"x": DATE_X, "top": DATE_TOP, "bottom": DATE_BOTTOM, "dash": DATE_DASH},
        # With the backlight on, as DataBankFace draws it: the lit picture (with the ghosts of the seconds, day, DST,
        # year and date), the segments' and DST's colours, and how faintly the time's and P's ghosts show.
        "lit": {"image": "./assets/watches/databank_lit.webp", "ink": databank_art.LIT_INK.upper(), "ghost": databank_art.GHOST,
                "print": databank_art.LIT_PRINT.upper()},
    }


def write(path, s):
    gw.write(path, s.replace("tools/gen_world.py", TOOL))


def main():
    print_font()
    types = {k: paint.Type(os.path.join(FONTS, v[0])) for k, v in TYPES.items()}
    digit_h = (SEC_BOTTOM - SEC_TOP) * UNITS
    digits = gw.seconds_digits(SEG_FONT, digit_h, SEC_SQUEEZE, EIGHT_W, SEC_CELL * UNITS, SEC_UNIT_DP, LCD_INK,
                               [(x * UNITS, y * UNITS, op) for x, y, op in SEG_SHADOW])
    for n, v in digits.items():
        write(os.path.join(DRAWABLE, f"databank_sec_{n}.xml"), v.xml())
    wheel, size = gw.seconds_wheel("databank", up(SEC_X), EIGHT_W * digit_h * SEC_SQUEEZE, up(SEC_WIN), up((SEC_TOP + SEC_BOTTOM) / 2), SEC_WHEEL_R * UNITS,
                                   SEC_CELL * UNITS, SEC_UNIT_DP, TOOL)
    write(os.path.join(DRAWABLE, "databank_sec_wheel.xml"), wheel)
    write(os.path.join(DRAWABLE, "databank_sec_frame.xml"), gw.frame_shape(round(size * SEC_UNIT_DP)))
    write(os.path.join(JAVA, "DataBankGeometry.java"), java(size, types))
    write_web_face(os.path.join(DOCS, "watches-data.js"), "databank", web(types), kind="digital")

    painter = databank_art.paint_face(FACE_BOX, PAINT_SCALE, types["bold"], types["narrow"], paint.Type(gw.LABEL_FONT))
    full = preview(painter, types)
    gw.save_bitmaps("databank", painter.image(), full)
    lit = databank_art.paint_face(FACE_BOX, PAINT_SCALE, types["bold"], types["narrow"], paint.Type(gw.LABEL_FONT), lit=True, ghosts=ghosts(types))
    lit_face = lit.image()
    lit_face.save(os.path.join(gw.BITMAPS, "databank_face_lit.webp"), quality=92, method=6)
    lit_face.save(os.path.join(DOCS, "assets", "watches", "databank_lit.webp"), quality=92, method=6)
    if "--png" in sys.argv:
        full.save(sys.argv[sys.argv.index("--png") + 1])


if __name__ == "__main__":
    main()
