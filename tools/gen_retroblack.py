#!/usr/bin/env python3
"""Generate the artwork and data for the "Retro Black" face.

A gunmetal digital watch: an eight-sided shell, a clear resin middle with three
grooved pushers, black glass with a pale border, and a negative LCD (pale segments on near-black)
with the day, the date, and the time with seconds.

Everything is measured from a reference photo and kept in its pixel coordinates, but made square-on
and symmetric (see retroblack_art.py, which paints the watch at PAINT_SCALE pixels per photo pixel).
RetroBlackFace.java places the live parts over it.

Outputs (paths relative to the repo root):
  res/drawable-nodpi/retroblack_face.webp     the watch, without its editable print and live parts
  res/drawable-nodpi/retroblack_face_lit.webp the watch with its backlight on
  res/drawable-nodpi/retroblack_preview.webp  the same with everything showing, for the widget picker
  res/drawable/retroblack_sec_*.xml           seconds digits on a wheel turned by an AnalogClock (see
                                              gen_world.py for how the wheel works)
  res/drawable/retroblack_lit_sec_*.xml       the same, lit
  java/.../RetroBlackGeometry.java            positions shared with RetroBlackFace.java
  docs/watches-data.js, docs/assets/watches/retroblack.webp and retroblack_lit.webp   the website's copy

Requires fontTools, numpy, scipy, Pillow and cairocffi. Run from the repo root (pass --png FILE to
also write the preview as a PNG):

    python3 tools/gen_retroblack.py
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_world as gw  # noqa: E402
import paint  # noqa: E402
import retroblack_art as art  # noqa: E402
from dialkit import write_web_face  # noqa: E402
from gen_world import DOCS, DRAWABLE, FONTS, JAVA, f  # noqa: E402

TOOL = "tools/gen_retroblack.py"
SEG_FONT = os.path.join(FONTS, "dial_lcd_negative.ttf")          # tools/gen_lcd_font.py
DATE_FONT = os.path.join(FONTS, "dial_lcd_negative_small.ttf")

# The face, in photo pixels: x, y, width, height.
FACE_BOX = (1.0, 277.0, 598.0, 462.0)
PAINT_SCALE = 2.0

# --- Geometry (photo pixels) ----------------------------------------------------------------------

# A lit segment is a greyish shape with a pale line round it, on a dark rim (see retroblack_art.py).
LCD_INK, LCD_EDGE = "#FF" + art.INK[1:].upper(), "#FF" + art.INK_EDGE[1:].upper()
LCD_RIM = f"#{round(art.RIM_OPACITY * 255):02X}" + art.INK_RIM[1:].upper()
LIT_INK, LIT_EDGE = "#FF" + art.LIT_INK[1:].upper(), "#FF" + art.LIT_EDGE[1:].upper()      # with the backlight on
EDGE_SHARE, RIM = 0.028, 2.6             # the line's width, as a share of the digits' height; how much wider the rim is

# Font -> its Android resource and its name in docs/styles.css.
TYPES = {"bold": ("archivo_expanded_bold", "ArchivoExpandedBold"), "semibold": ("archivo_semibold", "ArchivoSemibold")}

# Editable print: key, default, font, centre x and y, cap height, width on the photo, widest allowed,
# slant, tracking, boldness (a line added to the letters' edges), colour, turn in degrees.
LABELS = [
    ("brand", "", "bold", 232.0, 362.6, 17.4, 0.0, 176.0, 0.0, 0.6, 0.0, "#FFF6F7F9", 0),
    ("badge", "WR", "bold", 403.6, 363.4, 11.6, 43.0, 46.0, 0.2, 0.5, 0.3, "#FFF3F4F6", 0),
    ("band", "ALARM CHRONOGRAPH", "bold", 300.4, 401.0, 14.2, 264.0, 276.0, 0.2, 1.0, 0.4, "#FFF1F2F4", 0),
    ("illum", "ILLUMINATOR", "bold", 299.6, 609.3, 16.2, 189.0, 192.0, 0.2, 2.2, 0.5, "#FFC9CED2", 0),
    ("wr", "WATER RESIST", "bold", 301.6, 654.4, 13.6, 217.0, 290.0, 0.0, 3.2, 0.3, "#FFF6F7F9", 0),
    ("light", "LIGHT", "semibold", 118.4, 465.0, 12.6, 58.0, 70.0, 0.0, 1.4, 0.0, "#FFCBCFD6", 90),
    ("mode", "MODE", "semibold", 118.4, 559.2, 12.6, 60.0, 64.0, 0.0, 1.4, 0.0, "#FFCBCFD6", 90),
    ("start", "START/STOP", "semibold", 481.6, 520.6, 12.6, 135.0, 144.0, 0.0, 1.4, 0.0, "#FFCBCFD6", -90),
]
BRAND_SQUEEZE = 0.95

# Segments, placed by the ink box of a full "8".
TIME_TOP, TIME_BOTTOM, TIME_X = 499.2, 570.8, (153.6, 204.8, 271.8, 322.8)
COLON = ((253.2, 515.1, 262.2, 524.1), (251.5, 547.4, 260.5, 556.4))     # round dots
SEC_TOP, SEC_BOTTOM, SEC_X = 516.7, 570.5, (374.4, 411.9)
DAY_TOP, DAY_BOTTOM, DAY_X = 447.6, 482.6, (249.6, 285.0)
DATE_TOP, DATE_BOTTOM, DATE_X = 447.0, 485.3, (380.0, 412.9)
PM_CX, PM_CY, PM_CAP, PM_W, PM_BOLD = 175.6, 479.3, 15.8, 31.6, 0.5

SEC_WIN = (371.0, 513.0, 446.0, 575.0)
SEC_WHEEL_R = 760.0
SEC_CELL = 78.0
SEC_UNIT_DP = 1.5                        # dp per photo px for the wheel's intrinsic size
EIGHT_W = 39.2 / 71.6                    # a full "8"'s ink width over its height

DAY_BOX = (246.0, 444.0, 314.0, 486.0)
DATE_BOX = (376.0, 443.0, 444.0, 489.0)
PM_BOX = (156.0, 467.0, 196.0, 491.0)
TIME_BOX = (149.0, 495.0, SEC_WIN[0], 575.0)


def squeeze(types, row):
    _, default, font, _, _, cap, width, _, _, tracking = row[:10]
    return (width - tracking * (len(default) - 1)) / types[font].width(default, cap) if default else BRAND_SQUEEZE


def edge_width(height):
    """The pale line round the segments of digits this tall. Small ones keep enough of it to show."""
    return max(height * EDGE_SHARE, 1.45)


def seconds_digits(ink=LCD_INK, line=LCD_EDGE):
    """One square drawable per digit, as gen_world.py's but with the segments' line and rim."""
    height, edge = SEC_BOTTOM - SEC_TOP, edge_width(SEC_BOTTOM - SEC_TOP)
    plain = gw.seconds_digits(SEG_FONT, height, 1.0, EIGHT_W, SEC_CELL, SEC_UNIT_DP, ink, [])
    for drawable in plain.values():
        (digit,) = drawable.shapes
        drawable.shapes = [gw.Shape(digit.d, None, LCD_RIM, edge + RIM), gw.Shape(digit.d, ink, line, edge)]
    return plain


def preview(painter, types):
    """The face showing PM 10:58 50 on SU 30, as on the photo."""
    p = copy.copy(painter)
    p.px = painter.px.copy()
    for row in LABELS:
        _, default, font, cx, cy, cap, _, _, slant, tracking, bold, colour, deg = row
        if default:
            d = types[font].path(default, cx, cy, cap, squeeze=squeeze(types, row), skew=slant, tracking=tracking, deg=deg)
            p.fill(d, "#" + colour[3:], blur=0.1)
            if bold:
                p.line(d, "#" + colour[3:], bold, join="miter")
    dots = " ".join(paint.circle((l + r) / 2, (t + b) / 2, (r - l) / 2) for l, t, r, b in COLON)
    for d, height in ((gw.seg_text(SEG_FONT, "1058", TIME_X, TIME_TOP, TIME_BOTTOM) + " " + dots, TIME_BOTTOM - TIME_TOP),
                      (gw.seg_text(SEG_FONT, "50", SEC_X, SEC_TOP, SEC_BOTTOM), SEC_BOTTOM - SEC_TOP),
                      (gw.seg_text(DATE_FONT, "SU", DAY_X, DAY_TOP, DAY_BOTTOM), DAY_BOTTOM - DAY_TOP),
                      (gw.seg_text(DATE_FONT, "30", DATE_X, DATE_TOP, DATE_BOTTOM), DATE_BOTTOM - DATE_TOP)):
        edge = edge_width(height)
        p.line(d, art.INK_RIM, edge + RIM, art.RIM_OPACITY)
        p.fill(d, art.INK)
        p.line(d, art.INK_EDGE, edge)
    pm = types["semibold"].path("PM", PM_CX, PM_CY, PM_CAP, width=PM_W)
    p.line(pm, art.INK_RIM, PM_BOLD + RIM, art.RIM_OPACITY)
    p.fill(pm, art.INK_EDGE)
    p.line(pm, art.INK_EDGE, PM_BOLD)
    return p.image()


# --- Output ------------------------------------------------------------------------------------

def java(wheel_size, types):
    x0, y0, w, h = FACE_BOX
    floats = {"FACE_X": x0, "FACE_Y": y0, "FACE_W": w, "FACE_H": h, "SEC_WHEEL_R": SEC_WHEEL_R, "SEC_WHEEL_SIZE": wheel_size, "SEC_UNIT_DP": SEC_UNIT_DP,
              "TIME_TOP": TIME_TOP, "TIME_BOTTOM": TIME_BOTTOM, "DAY_TOP": DAY_TOP, "DAY_BOTTOM": DAY_BOTTOM,
              "DATE_TOP": DATE_TOP, "DATE_BOTTOM": DATE_BOTTOM, "PM_CX": PM_CX, "PM_CY": PM_CY, "PM_CAP": PM_CAP, "PM_BOLD": PM_BOLD, "RIM": RIM, "EDGE": edge_width(TIME_BOTTOM - TIME_TOP), "EDGE_SMALL": edge_width(DATE_BOTTOM - DATE_TOP),
              "PM_SQUEEZE": PM_W / types["semibold"].width("PM", PM_CAP)}
    arrays = {"SEC_WIN": SEC_WIN, "DAY_BOX": DAY_BOX, "DATE_BOX": DATE_BOX, "PM_BOX": PM_BOX, "TIME_BOX": TIME_BOX, "TIME_X": TIME_X, "COLON": COLON,
              "DAY_X": DAY_X, "DATE_X": DATE_X}
    lines = gw.java_constants("RetroBlackGeometry", TOOL, floats, arrays, {"INK": LCD_INK, "INK_EDGE": LCD_EDGE, "INK_RIM": LCD_RIM,
                                                                           "LIT_INK": LIT_INK, "LIT_EDGE": LIT_EDGE})
    lines += ["", "    /** The editable print, in DialTexts.RETRO_BLACK_SLOTS' order. */", "    static final LcdFace.Label[] LABELS = {"]
    for row in LABELS:
        key, _, font, cx, cy, cap, _, max_w, slant, tracking, bold, colour, _ = row
        lines.append(f"            new LcdFace.Label(R.id.text_{key}, DialTexts.RETRO_BLACK_{key.upper()}, R.font.{TYPES[font][0]}, {f(cx)}f, "
                     f"{f(cy)}f, {f(cap)}f, {f(max_w)}f, {squeeze(types, row):.3f}f, {f(tracking)}f, {f(slant)}f, {f(bold)}f, 0x{colour[1:]}, false),")
    lines += ["    };", "", "    /** How far each is turned, in degrees clockwise. */",
              "    static final float[] TURNS = {" + ", ".join(f"{row[-1]}f" for row in LABELS) + "};"]
    return gw.java_end("RetroBlackGeometry", lines)


def web(types):
    """The website's copy of the numbers; docs/app.js draws the live parts from them."""
    return {
        "viewBox": " ".join(f(v) for v in FACE_BOX), "image": "./assets/watches/retroblack.webp",
        "ink": art.INK, "edge": art.INK_EDGE, "rim": {"colour": art.INK_RIM, "opacity": art.RIM_OPACITY, "width": RIM}, "shadow": [],
        "labels": [{"key": r[0], "font": TYPES[r[2]][1], "x": r[3], "y": r[4], "cap": r[5], "size": types[r[2]].size(r[5]), "maxW": r[7],
                    "squeeze": round(squeeze(types, r), 3), "slant": r[8], "tracking": r[9], "bold": r[10], "fill": "#" + r[11][3:], "deg": r[12]} for r in LABELS],
        "time": {"x": TIME_X, "top": TIME_TOP, "bottom": TIME_BOTTOM, "edge": round(edge_width(TIME_BOTTOM - TIME_TOP), 2)}, "colon": COLON,
        "sec": {"x": SEC_X, "top": SEC_TOP, "bottom": SEC_BOTTOM, "edge": round(edge_width(SEC_BOTTOM - SEC_TOP), 2)},
        "day": {"x": DAY_X, "top": DAY_TOP, "bottom": DAY_BOTTOM, "edge": round(edge_width(DAY_BOTTOM - DAY_TOP), 2)},
        "date": {"x": DATE_X, "top": DATE_TOP, "bottom": DATE_BOTTOM, "edge": round(edge_width(DATE_BOTTOM - DATE_TOP), 2)},
        "pm": {"font": TYPES["semibold"][1], "x": PM_CX, "y": PM_CY, "cap": PM_CAP, "size": types["semibold"].size(PM_CAP), "bold": PM_BOLD,
               "squeeze": round(PM_W / types["semibold"].width("PM", PM_CAP), 3)},
        # With the backlight on, as RetroBlackFace draws it: the lit picture, and the segments' and PM's colours.
        "lit": {"image": "./assets/watches/retroblack_lit.webp", "ink": art.LIT_INK, "edge": art.LIT_EDGE,
                "rim": {"colour": art.INK_RIM, "opacity": art.RIM_OPACITY, "width": RIM}, "pm": art.LIT_EDGE},
    }


def write(path, s):
    gw.write(path, s.replace("tools/gen_world.py", TOOL))


def main():
    types = {k: paint.Type(os.path.join(FONTS, v[0] + ".ttf")) for k, v in TYPES.items()}
    for n, v in seconds_digits().items():
        write(os.path.join(DRAWABLE, f"retroblack_sec_{n}.xml"), v.xml())
    wheel, size = gw.seconds_wheel("retroblack", SEC_X, EIGHT_W * (SEC_BOTTOM - SEC_TOP), SEC_WIN, (SEC_TOP + SEC_BOTTOM) / 2, SEC_WHEEL_R, SEC_CELL, SEC_UNIT_DP, TOOL)
    write(os.path.join(DRAWABLE, "retroblack_sec_wheel.xml"), wheel)
    # The same wheel lit, a second hand the face swaps in (a tint can't recolour the segments' two colours).
    for n, v in seconds_digits(LIT_INK, LIT_EDGE).items():
        write(os.path.join(DRAWABLE, f"retroblack_lit_sec_{n}.xml"), v.xml())
    wheel, _ = gw.seconds_wheel("retroblack_lit", SEC_X, EIGHT_W * (SEC_BOTTOM - SEC_TOP), SEC_WIN, (SEC_TOP + SEC_BOTTOM) / 2, SEC_WHEEL_R, SEC_CELL, SEC_UNIT_DP,
                                TOOL)
    write(os.path.join(DRAWABLE, "retroblack_lit_sec_wheel.xml"), wheel)
    write(os.path.join(DRAWABLE, "retroblack_sec_frame.xml"), gw.frame_shape(round(size * SEC_UNIT_DP)))
    write(os.path.join(JAVA, "RetroBlackGeometry.java"), java(size, types))
    write_web_face(os.path.join(DOCS, "watches-data.js"), "retroblack", web(types), kind="digital")

    painter = art.paint_face(FACE_BOX, PAINT_SCALE)
    full = preview(painter, types)
    gw.save_bitmaps("retroblack", painter.image(), full)
    lit = art.paint_face(FACE_BOX, PAINT_SCALE, lit=True).image()
    lit.save(os.path.join(gw.BITMAPS, "retroblack_face_lit.webp"), quality=92, method=6)
    lit.save(os.path.join(DOCS, "assets", "watches", "retroblack_lit.webp"), quality=92, method=6)
    if "--png" in sys.argv:
        full.save(sys.argv[sys.argv.index("--png") + 1])


if __name__ == "__main__":
    main()
