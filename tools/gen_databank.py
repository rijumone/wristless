#!/usr/bin/env python3
"""Generate the artwork and data for the "Data Bank" face.

A classic, unbranded steel databank calculator-style digital watch, seen square on: brushed case
with an engraved top band, four side pushers and two large pushers below the display, a black
glass frame with printed button labels, a grey print plate, and a big LCD with a dot-matrix day,
7-segment time with seconds, and the year and date.

Measured from a reference photo (a 2x crop, "ref px"). The photo is slightly turned, so the case
is made symmetric about the display's centre, CX. DataBankFace.java places the live parts
(bitmaps and the seconds wheel) over the static face using the constants written to
DataBankGeometry.java.

Outputs (paths relative to the repo root):
  res/drawable/databank_face.xml       static face: case, frame, plate, fixed print, LCD
  res/drawable/databank_sec_*.xml      seconds digits on a wheel turned by an AnalogClock (see
                                       gen_world.py for how the wheel works)
  res/drawable/databank_preview.xml    the widget picker's preview
  java/.../DataBankGeometry.java       positions shared with DataBankFace.java

Requires fontTools. Run from the repo root (pass --svg FILE to also write a preview SVG):

    python3 tools/gen_databank.py
"""
import math
import os
import sys

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_world as gw  # noqa: E402
from gen_world import Drawable, Glyphs, Grad, Shape, circle, f, poly, rrect  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "app", "src", "main")
DRAWABLE = os.path.join(MAIN, "res", "drawable")
JAVA = os.path.join(MAIN, "java", "io", "github", "rijumone", "wristless")
FONTS = os.path.join(MAIN, "res", "font")
LABEL_FONT = os.path.join(FONTS, "archivo_expanded_bold.ttf")
SMALL_FONT = os.path.join(FONTS, "archivo_expanded_semibold.ttf")
SEG_FONT = os.path.join(FONTS, "dial_lcd_upright_bold.ttf")    # tools/gen_lcd_font.py
DATE_FONT = os.path.join(FONTS, "dial_lcd_upright.ttf")
TOOL = "tools/gen_databank.py"

# The face, in ref px: x, y, width, height.
FACE_BOX = (0.0, 140.0, 970.0, 875.0)
CX = 485.0


def mx(x):
    """x mirrored about the centre line."""
    return 2 * CX - x


# Colours, sampled from the photo and evened out.
STEEL_EDGE = "#FF7F868C"
STEEL_HI = "#FFF6F7F8"
STEEL = "#FFC9CFD3"
STEEL_MID = "#FFA6AFB5"
STEEL_LOW = "#FF8E979E"
FRAME = "#FF191D21"
PLATE_TOP = "#FF6F7878"
PLATE_MID = "#FF8C979E"
PLATE_BOTTOM = "#FF747B78"
PLATE_LIGHT = "#FFE2E6E6"   # light print on the plate
PLATE_DARK = "#FF111315"    # black print on the plate
FRAME_PRINT = "#FFE6E8E9"
LCD = "#FFA7AC9E"
LCD_EDGE = "#FF8B9084"
LCD_INK = "#FF161A1C"       # active segments
LCD_PRINT = "#FF2C302D"     # fixed print on the LCD
ENGRAVE_FILL = "#FFF3F5F6"
ENGRAVE_LINE = "#FF353B41"

# --- Geometry (ref px) -----------------------------------------------------------------------

CASE_BOX = (47, 150, 923, 1008)
FLANK = (47, 117)                         # left flank, x; the right one is mirrored
FLANK_Y = (205, 990)
PUSHERS_Y = [(418, 482), (706, 770)]
BAND_Y = (150, 256)                       # engraved top band
FRAME_BOX = (120, 255, 850, 863)          # black glass frame
PLATE_BOX = (190, 262, 780, 856)          # grey print plate
LCD_BOX = (225, 347, 745, 789)
LCD_R = 28.0
BUTTONS_Y = (867, 1004)
BUTTON_GAP = 6.0

# Live LCD content, placed by the ink box of a full "8" (the LCD fonts: x 62..754 of 1000, y 0..1000).
DAY_X0, DAY_Y0 = 325.0, 390.0             # top-left dot of the day's dot matrix
DAY_PITCH_X, DAY_PITCH_Y = 18.8, 13.1
DAY_DOT_W, DAY_DOT_H, DAY_DOT_SPLIT = 16.2, 10.6, 1.3
DST_X, DST_CY, DST_CAP = 648.0, 447.0, 11.5
RULE_Y, RULE_X = (471.5, 474.5), (262.0, 708.0)
TIME_TOP, TIME_BOTTOM = 485.0, 635.0
TIME_X = (299.0, 372.0, 459.0, 527.0)
TIME_SQUEEZE = 0.578
COLON = ((436.5, 515.0, 450.0, 537.0), (436.5, 583.0, 450.0, 605.0))
PM_X, PM_TOP, PM_BOTTOM, PM_SQUEEZE = 263.0, 518.0, 625.0, 0.49
SEC_BOX = (600.0, 520.0, 698.0, 635.0)    # the two digits' ink box
SEC_DIGIT_PITCH = 53.0
SEC_SQUEEZE = 0.565
SEC_WIN_PAD = 4.0
SEC_WHEEL_R = 1100.0
SEC_CELL = 130.0
SEC_UNIT_DP = 0.6
DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE = 661.0, 714.0, 0.9
YEAR_X = (301.0, 346.0, 403.0, 448.0)
MONTH_X = (514.0, 559.0)
DAY_OF_MONTH_X = (618.0, 663.0)
DASH = (598.0, 684.0, 610.0, 690.0)
LIVE_BOX = (232.0, 378.0, 738.0, 722.0)   # everything live except the seconds

# 5x5 dot-matrix letters for the day, as on the watch.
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


def text(font, s, cx, cy, cap, deg=0.0, squeeze=1.0, tracking=0.0, skew=0.0):
    """Text centred on (cx, cy) at the given cap height, turned deg clockwise, slanted by skew."""
    names = [font.cmap[ord(ch)] for ch in s]
    k = cap / font.cap
    track = tracking / k
    width = sum(font.glyphs[n].width for n in names) + track * (len(names) - 1)
    pen = SVGPathPen(font.glyphs, ntos=f)
    x = 0.0
    for n in names:
        t = (Transform().translate(cx, cy).rotate(math.radians(deg)).scale(k * squeeze, -k)
             .skew(math.atan(skew), 0).translate(x - width / 2, -font.cap / 2))
        font.glyphs[n].draw(TransformPen(pen, t))
        x += font.glyphs[n].width + track
    return pen.getCommands()


def triangle(cx, cy, w, h):
    """A triangle pointing down, centred on (cx, cy)."""
    return poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx, cy + h / 2)])


def both(fn):
    """Shapes from fn(side) for the left (side -1) and right (side 1)."""
    return [fn(-1), fn(1)]


def sx(side, x):
    return x if side < 0 else mx(x)


# --- The face ----------------------------------------------------------------------------------

def face():
    x0, y0, w, h = FACE_BOX
    d = Drawable(w, h, w, h, (-x0, -y0))
    bold = Glyphs(LABEL_FONT)
    small = Glyphs(SMALL_FONT)

    # Side pushers: a knurled stem and a domed cap.
    for side in (-1, 1):
        for top, bottom in PUSHERS_Y:
            l, r = sorted((sx(side, 22), sx(side, 50)))
            d.add(Shape(rrect(l, top + 8, r, bottom - 8, 3),
                        Grad(0, top, 0, bottom, [(0, "#FF6F767C"), (0.3, "#FFE4E8EB"), (0.55, "#FFA9B1B7"),
                                                 (0.8, "#FFE9ECEE"), (1, "#FF6F767C")]), STEEL_EDGE, 0.9))
            l, r = sorted((sx(side, 7), sx(side, 28)))
            d.add(Shape(rrect(l, top, r, bottom, 9),
                        Grad(0, top, 0, bottom, [(0, "#FF80878D"), (0.25, "#FFF4F6F7"), (0.5, "#FFB9C0C5"),
                                                 (0.78, "#FFF6F7F8"), (1, "#FF7A8187")]), STEEL_EDGE, 0.9))

    # Case: a rounded block, then the flanks down each side.
    l, t, r, b = CASE_BOX
    d.add(Shape(rrect(l, t, r, b, 46), Grad(0, t, 0, b, [(0, STEEL_MID), (0.5, STEEL), (1, STEEL_LOW)]),
                STEEL_EDGE, 1.4))
    for side in (-1, 1):
        fl, fr = sorted((sx(side, FLANK[0]), sx(side, FLANK[1])))
        ft, fb = FLANK_Y
        outer, inner = (fl, fr) if side < 0 else (fr, fl)
        d.add(Shape(rrect(fl, ft, fr, fb, 26),
                    Grad(outer, 0, inner, 0, [(0, "#FF9AA2A8"), (0.18, "#FFE9EDEF"), (0.45, STEEL_HI),
                                              (0.8, "#FFE2E6E8"), (1, "#FFB3BBC0")]), STEEL_EDGE, 1.2))
        # A polished groove between the flank and the front.
        gx = sx(side, FLANK[1] + 2)
        d.add(Shape(poly([(gx - 1.5, ft + 30), (gx + 1.5, ft + 30), (gx + 1.5, fb - 30), (gx - 1.5, fb - 30)]),
                    "#FF838B91"))

    # Top band: brushed, darker at the top, with a bright lip where it meets the frame.
    bt, bb = BAND_Y
    fl_, fr_ = FRAME_BOX[0] - 6, FRAME_BOX[2] + 6
    d.add(Shape(poly([(fl_ + 18, bt), (fr_ - 18, bt), (fr_, bt + 18), (fr_, bb), (fl_, bb), (fl_, bt + 18)]),
                Grad(0, bt, 0, bb, [(0, "#FFB9C1C7"), (0.12, "#FF8D979F"), (0.4, "#FFB3BCC2"),
                                    (0.78, "#FFDCE1E5"), (0.93, "#FFF4F6F7"), (1, "#FF9CA5AB")]),
                STEEL_EDGE, 1.0))
    d.add(Shape(poly([(fl_ + 26, bt + 9), (fr_ - 26, bt + 9), (fr_ - 26, bt + 11), (fl_ + 26, bt + 11)]),
                "#66FFFFFF"))
    # The engraved plaque around the band's text: a long lens with leaf points at each end.
    plaque = lens(CX, 210.0, 258.0, 15.5)
    d.add(Shape(plaque, None, ENGRAVE_LINE, 1.6))
    leaves = []
    for side in (-1, 1):
        tip = CX + side * 252
        root = CX + side * 205
        leaves.append(poly([(tip, 210), (root + side * 8, 203.5), (root, 205.5), (root - side * 3, 210),
                            (root, 214.5), (root + side * 8, 216.5)]))
    d.add(Shape(" ".join(leaves), ENGRAVE_FILL, ENGRAVE_LINE, 1.3))

    # Black glass frame, its printed button labels, and the plate.
    l, t, r, b = FRAME_BOX
    d.add(Shape(rrect(l - 5, t - 3, r + 5, b + 3, 16), "#FFE9ECEE", STEEL_EDGE, 1.0))   # polished rim
    d.add(Shape(rrect(l, t, r, b, 13), FRAME))
    pl, pt_, pr, pb = PLATE_BOX
    d.add(Shape(rrect(pl - 2.5, pt_, pr + 2.5, pb, 6), "#FF5E7A8A"))    # thin blue edge
    d.add(Shape(rrect(pl, pt_, pr, pb, 5),
                Grad(0, pt_, 0, pb, [(0, PLATE_TOP), (0.3, PLATE_MID), (0.7, PLATE_MID), (1, PLATE_BOTTOM)])))
    strip_l = (l + pl) / 2
    strip_r = mx(strip_l)
    labels = [
        triangle(strip_l, 341.5, 19, 17), bold.path("SET", strip_l, 398, 14.5, 90, 1.0, 2.0),
        bold.path("LEFT", strip_l, 728, 14.5, 90, 1.0, 2.0), triangle(strip_l, 795.5, 19, 17),
        triangle(strip_r, 341.5, 19, 17), bold.path("LED BACK LIGHT", strip_r, 462, 14.5, -90, 0.82, 0.6),
        bold.path("RIGHT", strip_r, 716, 14.5, -90, 1.0, 1.4), triangle(strip_r, 795.5, 19, 17),
    ]
    d.add(Shape(" ".join(labels), FRAME_PRINT))

    # LCD with its fixed print: the rule under the day, SNZ, the alarm bars and SIG.
    l, t, r, b = LCD_BOX
    d.add(Shape(rrect(l - 1.5, t - 1.5, r + 1.5, b + 1.5, LCD_R + 1.5), LCD_EDGE))
    d.add(Shape(rrect(l, t, r, b, LCD_R), Grad(l, t, r, b, [(0, "#FFABB0A2"), (0.5, LCD), (1, "#FFA3A89A")])))
    print_ = [poly([(RULE_X[0], RULE_Y[0]), (RULE_X[1], RULE_Y[0]), (RULE_X[1], RULE_Y[1]),
                    (RULE_X[0], RULE_Y[1])]),
              small.path("SNZ", 295, 752.5, 11, 0, 1.0, 1.0), small.path("SIG", 665, 752.5, 11, 0, 1.0, 1.0)]
    d.add(Shape(" ".join(print_), LCD_PRINT))
    bars = []
    for x in (336, 396, 457, 518, 579):
        bars.append(poly([(x + 2, 748), (x + 44, 748), (x + 42, 757.5), (x, 757.5)]))
    d.add(Shape(" ".join(bars), LCD_INK))

    # Below the LCD: the alarm number boxes.
    boxes = [rrect(228, 788, 369, 812, 3)] + [rrect(x, 789, x + 49, 812.5, 3) for x in (381.5, 442.5, 503.5, 565)]
    d.add(Shape(" ".join(boxes), PLATE_DARK))
    nums = [bold.path("ALARM", 279, 800.5, 10.5, 0, 1.0, 1.4), bold.path("1", 349, 800.5, 10.5)]
    nums += [bold.path(str(n), x + 24.5, 801, 10.5) for n, x in zip((2, 3, 4, 5), (381.5, 442.5, 503.5, 565))]
    d.add(Shape(" ".join(nums), PLATE_LIGHT))

    # Two big pushers below the display, with engraved names in recessed plaques.
    bt, bb = BUTTONS_Y
    names = []
    for side in (-1, 1):
        outer = sx(side, FRAME_BOX[0])
        inner = CX + side * BUTTON_GAP / 2
        o, i = outer, inner
        top_face = poly([(o, bt), (i, bt), (i, bb), (sx(side, 178), bb), (sx(side, 138), bb - 22),
                         (o, bb - 58)])
        d.add(Shape(top_face, Grad(0, bt, 0, bb, [(0, "#FFE2E6E8"), (0.05, "#FF242A30"), (0.2, "#FF4F5961"),
                                                   (0.3, "#FFB5C0C6"), (0.62, "#FFD9DFE2"), (0.86, "#FFAAB5BB"),
                                                   (1, "#FF8C969C")]), STEEL_EDGE, 1.2))
        cx = sx(side, 310)
        d.add(Shape(rrect(cx - 91, 912, cx + 91, 957, 9),
                    Grad(0, 912, 0, 957, [(0, "#FF8F999F"), (0.5, "#FFB9C3C8"), (1, "#FFD5DBDE")]),
                    "#FF6E777D", 1.0))
        names.append(bold.path("REVERSE" if side < 0 else "FORWARD", cx, 934.5, 20, 0, 1.0, 1.0))
    d.add(Shape(" ".join(names), ENGRAVE_FILL, ENGRAVE_LINE, 1.9))

    # Engraved names on the flanks, by the pushers; their tops face the display.
    flank_l = (FLANK[0] + FLANK[1]) / 2
    side_text = [bold.path("ADJUST", flank_l, 448, 23, 90, 0.95, 2.0),
                 bold.path("MODE", flank_l, 740, 23, 90, 0.95, 2.0),
                 bold.path("LIGHT", mx(flank_l), 448, 23, -90, 0.95, 2.0),
                 bold.path("12/24H", mx(flank_l), 740, 23, -90, 0.95, 1.0)]
    d.add(Shape(" ".join(side_text), ENGRAVE_FILL, ENGRAVE_LINE, 1.9))
    return d


def lens(cx, cy, half_w, half_h):
    """A long shape with pointed ends and gently curved sides."""
    l, r = cx - half_w, cx + half_w
    return (f"M{f(l)},{f(cy)} Q{f(l + 40)},{f(cy - half_h)} {f(l + 70)},{f(cy - half_h)} "
            f"H{f(r - 70)} Q{f(r - 40)},{f(cy - half_h)} {f(r)},{f(cy)} "
            f"Q{f(r - 40)},{f(cy + half_h)} {f(r - 70)},{f(cy + half_h)} "
            f"H{f(l + 70)} Q{f(l + 40)},{f(cy + half_h)} {f(l)},{f(cy)} Z")


# --- Seconds wheel ------------------------------------------------------------------------------

def seconds_digits():
    """One square drawable per digit, the digit upright and centred."""
    seg = Glyphs(SEG_FONT)
    l, t, r, b = SEC_BOX
    s = (b - t) / 1000.0
    out = {}
    for n in range(10):
        pen = SVGPathPen(seg.glyphs, ntos=f)
        tr = (Transform().translate(SEC_CELL / 2, SEC_CELL / 2).scale(s * SEC_SQUEEZE, -s).translate(-408, -500))
        seg.glyphs[seg.cmap[ord(str(n))]].draw(TransformPen(pen, tr))
        d = Drawable(SEC_CELL, SEC_CELL, SEC_CELL * SEC_UNIT_DP, SEC_CELL * SEC_UNIT_DP)
        d.add(Shape(pen.getCommands(), LCD_INK))
        out[n] = d
    return out


def seconds_wheel():
    """Layer-list XML: every second's two digits at their place on the wheel."""
    radius = SEC_WHEEL_R
    size = 2 * (radius + SEC_CELL)
    c = size / 2
    unit = SEC_UNIT_DP
    items = [f'    <item android:width="{round(size * unit)}dp" android:height="{round(size * unit)}dp" '
             f'android:drawable="@android:color/transparent" />']
    for sec in range(60):
        turn = -6 * sec
        for digit, dx in ((sec // 10, -SEC_DIGIT_PITCH / 2), (sec % 10, SEC_DIGIT_PITCH / 2)):
            a = math.radians(turn)
            x, y = dx, radius
            px = x * math.cos(a) - y * math.sin(a)
            py = x * math.sin(a) + y * math.cos(a)
            left = (c + px - SEC_CELL / 2) * unit
            top = (c + py - SEC_CELL / 2) * unit
            items.append(
                f'    <item android:left="{round(left)}dp" android:top="{round(top)}dp" '
                f'android:width="{round(SEC_CELL * unit)}dp" android:height="{round(SEC_CELL * unit)}dp">'
                f'<rotate android:drawable="@drawable/databank_sec_{digit}" android:fromDegrees="{turn}" '
                f'android:toDegrees="{turn}" android:pivotX="50%" android:pivotY="50%" /></item>')
    xml = (f'<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by {TOOL}: do not edit. -->\n'
           '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n'
           + "\n".join(items) + "\n</layer-list>\n")
    return xml, size


# --- Picker preview ------------------------------------------------------------------------------

def seg_text(font_path, s, xs, top, bottom, squeeze):
    g = Glyphs(font_path)
    k = (bottom - top) / 1000.0
    pen = SVGPathPen(g.glyphs, ntos=f)
    for ch, x in zip(s, xs):
        if ch == " ":
            continue
        t = Transform().translate(x - 62 * k * squeeze, bottom).scale(k * squeeze, -k)
        g.glyphs[g.cmap[ord(ch)]].draw(TransformPen(pen, t))
    return pen.getCommands()


def dot_day(day):
    parts = []
    for i, ch in enumerate(day):
        for row, line in enumerate(DOTS[ch]):
            for col, on in enumerate(line):
                if on != "#":
                    continue
                x = DAY_X0 + (i * 6 + col) * DAY_PITCH_X
                y = DAY_Y0 + row * DAY_PITCH_Y
                half = (DAY_DOT_W - DAY_DOT_SPLIT) / 2
                for x_ in (x, x + half + DAY_DOT_SPLIT):
                    parts.append(poly([(x_, y), (x_ + half, y), (x_ + half, y + DAY_DOT_H), (x_, y + DAY_DOT_H)]))
    return " ".join(parts)


def preview():
    """The face showing P 10:58 50, MON 6-30, as in the reference."""
    d = face()
    small = Glyphs(SMALL_FONT)
    sec_l = SEC_BOX[0]
    parts = [dot_day("MON"),
             small.path("DST", DST_X + 27, DST_CY, DST_CAP, 0, 1.0, 1.0),
             seg_text(SEG_FONT, "P", (PM_X,), PM_TOP, PM_BOTTOM, PM_SQUEEZE),
             seg_text(SEG_FONT, "1058", TIME_X, TIME_TOP, TIME_BOTTOM, TIME_SQUEEZE),
             seg_text(SEG_FONT, "50", (sec_l, sec_l + SEC_DIGIT_PITCH), SEC_BOX[1], SEC_BOX[3], SEC_SQUEEZE),
             seg_text(DATE_FONT, "2026", YEAR_X, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE),
             seg_text(DATE_FONT, " 630", MONTH_X + DAY_OF_MONTH_X, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE),
             poly([(DASH[0], DASH[1]), (DASH[2], DASH[1]), (DASH[2], DASH[3]), (DASH[0], DASH[3])])]
    parts += [poly([(l, t), (r, t), (r, b), (l, b)]) for l, t, r, b in COLON]
    d.add(Shape(" ".join(parts), LCD_INK))
    # The editable print, at its defaults (the logo is empty).
    bold = Glyphs(LABEL_FONT)
    d.add(Shape(" ".join(label_paths(bold, lbl) for lbl in LABELS if lbl[1] in ("plate_light",)), PLATE_LIGHT))
    d.add(Shape(" ".join(label_paths(bold, lbl) for lbl in LABELS if lbl[1] == "plate_dark"), PLATE_DARK))
    d.add(Shape(" ".join(label_paths(bold, lbl) for lbl in LABELS if lbl[1] == "engrave"),
                ENGRAVE_FILL, ENGRAVE_LINE, 1.9))
    return d


# Editable print: (name, style, default text, cx, cy, cap, max width, squeeze, tracking, skew).
# DataBankFace.java draws these from the same table, in DataBankGeometry.
LABELS = [
    ("TOP", "engrave", "ILLUMINATOR", CX, 210.0, 24.0, 400.0, 1.0, 4.0, 0.22),
    ("BRAND", "plate_light", "", 315.0, 298.5, 24.0, 200.0, 1.0, 0.0, 0.0),
    ("WR", "plate_light", "WATER RESIST", 606.0, 297.5, 15.0, 230.0, 0.97, 0.6, 0.0),
    ("LEFT", "plate_dark", "MULTI LINGUAL", 357.0, 340.0, 13.0, 225.0, 1.0, 0.5, 0.2),
    ("RIGHT", "plate_dark", "DATA BANK", 590.0, 338.0, 19.0, 230.0, 0.92, 0.0, 0.2),
    ("BATTERY", "engrave", "10 YEAR BATTERY", CX - 15, 842.0, 19.0, 380.0, 1.0, 2.0, 0.0),
]


def label_paths(font, lbl):
    name, style, default, cx, cy, cap, max_w, squeeze, tracking, skew = lbl
    if not default:
        return ""
    return text(font, default, cx, cy, cap, 0, squeeze, tracking, skew)


# --- Output ------------------------------------------------------------------------------------

def java(wheel_size):
    x0, y0, w, h = FACE_BOX
    l, t, r, b = SEC_BOX
    win = (l - SEC_WIN_PAD, t - SEC_WIN_PAD, r + SEC_WIN_PAD, b + SEC_WIN_PAD)
    wcx = (win[0] + win[2]) / 2
    wcy = (t + b) / 2
    vals = {
        "FACE_X": x0, "FACE_Y": y0, "FACE_W": w, "FACE_H": h,
        "SEC_WIN_L": win[0], "SEC_WIN_T": win[1], "SEC_WIN_R": win[2], "SEC_WIN_B": win[3],
        "SEC_WHEEL_CX": wcx, "SEC_WHEEL_CY": wcy - SEC_WHEEL_R, "SEC_WHEEL_SIZE": wheel_size,
        "SEC_UNIT_DP": SEC_UNIT_DP,
        "LIVE_L": LIVE_BOX[0], "LIVE_T": LIVE_BOX[1], "LIVE_R": LIVE_BOX[2], "LIVE_B": LIVE_BOX[3],
        "DAY_X0": DAY_X0, "DAY_Y0": DAY_Y0, "DAY_PITCH_X": DAY_PITCH_X, "DAY_PITCH_Y": DAY_PITCH_Y,
        "DAY_DOT_W": DAY_DOT_W, "DAY_DOT_H": DAY_DOT_H, "DAY_DOT_SPLIT": DAY_DOT_SPLIT,
        "DST_X": DST_X, "DST_CY": DST_CY, "DST_CAP": DST_CAP,
        "TIME_TOP": TIME_TOP, "TIME_BOTTOM": TIME_BOTTOM, "TIME_SQUEEZE": TIME_SQUEEZE,
        "TIME_X0": TIME_X[0], "TIME_X1": TIME_X[1], "TIME_X2": TIME_X[2], "TIME_X3": TIME_X[3],
        "COLON_L": COLON[0][0], "COLON_R": COLON[0][2], "COLON_T0": COLON[0][1], "COLON_B0": COLON[0][3],
        "COLON_T1": COLON[1][1], "COLON_B1": COLON[1][3],
        "PM_X": PM_X, "PM_TOP": PM_TOP, "PM_BOTTOM": PM_BOTTOM, "PM_SQUEEZE": PM_SQUEEZE,
        "DATE_TOP": DATE_TOP, "DATE_BOTTOM": DATE_BOTTOM, "DATE_SQUEEZE": DATE_SQUEEZE,
        "YEAR_X0": YEAR_X[0], "YEAR_X1": YEAR_X[1], "YEAR_X2": YEAR_X[2], "YEAR_X3": YEAR_X[3],
        "MONTH_X0": MONTH_X[0], "MONTH_X1": MONTH_X[1], "DOM_X0": DAY_OF_MONTH_X[0], "DOM_X1": DAY_OF_MONTH_X[1],
        "DASH_L": DASH[0], "DASH_T": DASH[1], "DASH_R": DASH[2], "DASH_B": DASH[3],
        "TEXTCLOCK_L": TIME_X[0] - 10, "TEXTCLOCK_R": SEC_BOX[0] - 6,
    }
    for name, style, default, cx, cy, cap, max_w, squeeze, tracking, skew in LABELS:
        vals.update({f"{name}_CX": cx, f"{name}_CY": cy, f"{name}_CAP": cap, f"{name}_MAX_W": max_w,
                     f"{name}_SQUEEZE": squeeze, f"{name}_TRACKING": tracking, f"{name}_SKEW": skew})
    colours = {"LCD_INK": LCD_INK, "PLATE_LIGHT": PLATE_LIGHT, "PLATE_DARK": PLATE_DARK,
               "ENGRAVE_FILL": ENGRAVE_FILL, "ENGRAVE_LINE": ENGRAVE_LINE}
    lines = ["package io.github.rijumone.wristless;", "",
             f"/** Generated by {TOOL}: do not edit. Reference-photo pixels. */",
             "final class DataBankGeometry {", ""]
    for k, v in vals.items():
        lines.append(f"    static final float {k} = {f(v)}f;")
    lines.append("")
    for k, v in colours.items():
        lines.append(f"    static final int {k} = 0x{v[1:]};")
    lines.append("")
    lines.append("    /** 5x5 dot-matrix letters for the day: rows top to bottom, bit 4 the leftmost dot. */")
    lines.append("    static final String DOT_LETTERS = \"" + "".join(DOTS) + "\";")
    lines.append("    static final int[][] DOT_ROWS = {")
    for ch, rows in DOTS.items():
        bits = [int(row.replace("#", "1").replace(".", "0"), 2) for row in rows]
        lines.append("            {" + ", ".join(f"0b{b:05b}" for b in bits) + "},  // " + ch)
    lines.append("    };")
    lines += ["", "    private DataBankGeometry() {", "    }", "}", ""]
    return "\n".join(lines)


def write(path, s):
    with open(path, "w") as fh:
        fh.write(s.replace("tools/gen_world.py", TOOL))


def main():
    write(os.path.join(DRAWABLE, "databank_face.xml"), face().xml())
    for n, v in seconds_digits().items():
        write(os.path.join(DRAWABLE, f"databank_sec_{n}.xml"), v.xml())
    wheel, wheel_size = seconds_wheel()
    write(os.path.join(DRAWABLE, "databank_sec_wheel.xml"), wheel)
    write(os.path.join(DRAWABLE, "databank_sec_frame.xml"), gw.frame_shape(round(wheel_size * SEC_UNIT_DP)))
    write(os.path.join(JAVA, "DataBankGeometry.java"), java(wheel_size))
    pv = preview()
    write(os.path.join(DRAWABLE, "databank_preview.xml"), pv.xml())

    if "--svg" in sys.argv:
        x0, y0, w, h = FACE_BOX
        defs, body = pv.svg_body()
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" '
               f'width="{w}" height="{h}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>')
        write(sys.argv[sys.argv.index("--svg") + 1], svg)


if __name__ == "__main__":
    main()
