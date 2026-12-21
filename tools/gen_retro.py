#!/usr/bin/env python3
"""Generate the artwork and data for the "Retro" face.

A classic, unbranded steel digital watch seen square on: a chamfered octagonal case with polished
end faces, three pushers, a dark grey inner bevel, and a black dial with a blue border line and a thin
white line inside it. It has no bracelet. The dial carries a blue band with an arrow end, coloured
print, red dots by the pusher labels, and an LCD with the day and date on top and a big time with
smaller seconds below.

Measured from a reference photo (679 px square; the watch is about 300 px wide), in its pixels
("ref px"). The photo is slightly turned, so the case is made symmetric about CX. RetroFace.java
places the live parts (bitmaps and the seconds wheel) over the static face using the constants
written to RetroGeometry.java.

Outputs (paths relative to the repo root):
  res/drawable/retro_face.xml        static face: case, dial, fixed print, LCD icons
  res/drawable/retro_face_lit.xml    the same with the backlight on
  res/drawable/retro_sec_*.xml       seconds digits on a wheel turned by an AnalogClock (see
                                     gen_world.py for how the wheel works)
  res/drawable/retro_preview.xml     the widget picker's preview
  java/.../RetroGeometry.java        positions shared with RetroFace.java
  docs/watches-data.js               the website's copy: the static face as SVG and the places of
                                     the print and the LCD, which docs/app.js draws over it

Requires fontTools. Run from the repo root (pass --svg FILE to also write a preview SVG):

    python3 tools/gen_retro.py
"""
import math
import os
import sys

from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_world as gw  # noqa: E402
from dialkit import write_web_face  # noqa: E402
from gen_world import Drawable, Glyphs, Grad, Shape, circle, f, poly, rrect  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "app", "src", "main")
DRAWABLE = os.path.join(MAIN, "res", "drawable")
DOCS = os.path.join(HERE, "..", "docs")
JAVA = os.path.join(MAIN, "java", "io", "github", "rijumone", "wristless")
FONTS = os.path.join(MAIN, "res", "font")
FONT_FILES = {
    "bold": os.path.join(FONTS, "archivo_expanded_bold.ttf"),
    "semibold": os.path.join(FONTS, "archivo_semibold.ttf"),
}
SEG_FONT = os.path.join(FONTS, "dial_lcd_classic.ttf")    # tools/gen_lcd_font.py
SMALL_SEG_FONT = os.path.join(FONTS, "dial_lcd_classic_small.ttf")   # the day and date
TOOL = "tools/gen_retro.py"

# The face, in ref px: x, y, width, height.
FACE_BOX = (184.0, 167.0, 304.0, 312.0)
CX = 336.0


def mx(x):
    """x mirrored about the centre line."""
    return 2 * CX - x


# Colours, sampled from the photo and evened out.
OUTLINE = "#FF56616A"
END_FACE = "#FFDFE6EF"       # the polished faces at 12 and 6
RIM = "#FF8FA3AE"            # the blue-grey steel round the bezel
RIM_HI = "#FFE0E7EB"
BEVEL = "#FF646767"          # dark grey inner bevel
BLACK = "#FF07090A"
BLUE_LINE = "#FF2E5D76"
WHITE_LINE = "#FFD3D9D9"
BAND = "#FF1D5A80"
BAND_TEXT = "#FFC8DDE7"
GOLD = "#FFD3B67C"
RED = "#FFD64B44"
PRINT = "#FFE6E9EA"
LCD = "#FFBFD9D7"
LCD_INK = "#FF0D1719"
# With the backlight on: the LCD glows light blue, brightest across its middle, with dark navy segments and icons,
# as on a photo of the lit watch.
LIT_LCD = [(0, "#FF6FC0EA"), (0.5, "#FF93D8F6"), (1, "#FF58ACDD")]
LIT_INK = "#FF0B2233"

# --- Geometry (ref px) -----------------------------------------------------------------------

# Concentric outlines: left, top, bottom (right is mirrored), and the top and bottom corners as
# (rx, ry, k): a curve from the side to the top over rx by ry, k = 0 a straight chamfer, 0.55 round
# (a quarter ellipse), 1 a square corner.
CASE = (198.0, 191.5, 451.5, (44, 70, 0.0), (46, 74, 0.1))
BEVEL_OUT = (206.0, 206.0, 437.0, (43, 70, 0.3), (36, 70, 0.2))
DIAL = (216.5, 216.5, 424.5, (54, 82, 0.6), (44, 66, 0.5))
BLUE = (225.0, 224.5, 417.5, (48, 67, 0.6), (33, 59, 0.4))
BLUE_W = 3.6
WHITE = (231.0, 230.6, 412.0, (37, 58, 0.5), (31, 56, 0.4))
WHITE_W = 1.8
TOP_FACE = ((254.0, 169.0), (243.0, 191.5))     # the end face at 12: top-left, bottom-left corners
BOTTOM_FACE = ((242.0, 451.5), (254.0, 477.0))
GUARDS = [(248.0, 300.0), (348.0, 397.0)]        # side guards round the pushers, y
GUARD_X = 194.5
PUSHERS = [(-1, 266.0, 286.0), (-1, 357.0, 379.0), (1, 357.0, 379.0)]   # side, top, bottom

LCD_BOX = (257.5, 281.5, 414.5, 360.5)
LCD_R = 6.0
BAND_BOX = (254.5, 257.0, 412.5, 275.0)      # arrow tip x, top, right end, bottom
BAND_ARROW = 10.5
RULE = (251.0, 385.4, 421.0, 387.6)
DOTS = [(245.0, 276.5), (245.0, 370.5), (mx(245.0), 370.5)]
DOT_R = 3.3
PIP = (CX, 422.5, 1.0)                        # the tiny dot at 6 on the bevel

# Live LCD content, placed by the ink box of a full "8" (the LCD font: x 62..754 of 1000, y 0..1000).
TIME_TOP, TIME_BOTTOM = 316.0, 352.0
TIME_X = (264.5, 290.0, 323.0, 349.0)
TIME_W = 17.5
COLON = (315.0, 326.0, 342.0, 2.1)           # x, upper y, lower y, radius
SEC_BOX = (375.0, 323.5, 405.5, 350.0)       # the two digits' ink box
SEC_DIGIT_PITCH = 18.0
SEC_W = 12.5
SEC_WIN_PAD = 1.8
SEC_WHEEL_R = 400.0
SEC_CELL = 34.0
SEC_UNIT_DP = 2.0
DAY_TOP, DAY_BOTTOM = 289.5, 306.0
DAY_X = (312.0, 329.0)
DAY_W = 10.5
DATE_TOP, DATE_BOTTOM = 288.5, 305.5
DATE_X = (378.5, 393.0)
DATE_W = 11.0
PM_CX, PM_CY, PM_CAP, PM_W = 274.5, 306.75, 7.5, 15.5
SIGNAL = (266.0, 292.0, 297.5)               # left x, top, bottom
BELL = (292.5, 289.5, 298.5)                 # centre x, top, bottom


def squeeze_for(w, h):
    """The horizontal squeeze that makes the LCD font's "8" w wide at height h."""
    return w / (h * 0.692)


TIME_SQUEEZE = squeeze_for(TIME_W, TIME_BOTTOM - TIME_TOP)
SEC_SQUEEZE = squeeze_for(SEC_W, SEC_BOX[3] - SEC_BOX[1])
DAY_SQUEEZE = squeeze_for(DAY_W, DAY_BOTTOM - DAY_TOP)
DATE_SQUEEZE = squeeze_for(DATE_W, DATE_BOTTOM - DATE_TOP)


def sx(side, x):
    return x if side < 0 else mx(x)


def outline(spec, inset=0.0):
    """A closed path for one of the concentric outlines, moved in by inset."""
    l, t, b, (rxt, ryt, kt), (rxb, ryb, kb) = spec
    l, t, b = l + inset, t + inset, b - inset
    r = mx(l)
    rxt, ryt, rxb, ryb = rxt - inset * 0.4, ryt - inset * 0.6, rxb - inset * 0.4, ryb - inset * 0.6
    # Control points a fraction k of the way from each end towards the corner.
    pts = [f"M{f(l + rxt)},{f(t)}", f"H{f(r - rxt)}",
           f"C{f(r - rxt * (1 - kt))},{f(t)} {f(r)},{f(t + ryt * (1 - kt))} {f(r)},{f(t + ryt)}",
           f"V{f(b - ryb)}",
           f"C{f(r)},{f(b - ryb * (1 - kb))} {f(r - rxb * (1 - kb))},{f(b)} {f(r - rxb)},{f(b)}",
           f"H{f(l + rxb)}",
           f"C{f(l + rxb * (1 - kb))},{f(b)} {f(l)},{f(b - ryb * (1 - kb))} {f(l)},{f(b - ryb)}",
           f"V{f(t + ryt)}",
           f"C{f(l)},{f(t + ryt * (1 - kt))} {f(l + rxt * (1 - kt))},{f(t)} {f(l + rxt)},{f(t)} Z"]
    return " ".join(pts)


def glyph_matrix(k, squeeze, skew, x, y):
    """Font units to output: squeezed, then slanted from the baseline by skew (not squeezed),
    as Android's Paint does with setTextScaleX and setTextSkewX; the baseline origin at (x, y)."""
    return Transform(k * squeeze, 0, skew * k, -k, x, y)


def text(font, s, cx, cy, cap, deg=0.0, squeeze=1.0, tracking=0.0, skew=0.0):
    """Text centred on (cx, cy) by its advance and cap height, turned deg clockwise, slanted by skew."""
    names = [font.cmap[ord(ch)] for ch in s]
    k = cap / font.cap
    track = tracking / k
    width = sum(font.glyphs[n].width for n in names) + track * (len(names) - 1)
    pen = SVGPathPen(font.glyphs, ntos=f)
    x = 0.0
    for n in names:
        t = (Transform().translate(cx, cy).rotate(math.radians(deg))
             .transform(glyph_matrix(k, squeeze, skew, (x - width / 2) * k * squeeze, cap / 2)))
        font.glyphs[n].draw(TransformPen(pen, t))
        x += font.glyphs[n].width + track
    return pen.getCommands()


def ink_width(path_d):
    """Width of the ink of an SVG path drawn by text()."""
    from fontTools.svgLib.path import parse_path
    bp = BoundsPen(None)
    parse_path(path_d, bp)
    return bp.bounds[2] - bp.bounds[0], bp.bounds


# --- The band's mixed-size lettering ------------------------------------------------------------

def band_runs(s):
    """(char, big) for each letter: the first letter of each word is big; words run together."""
    out = []
    for word in s.upper().split():
        for i, ch in enumerate(word):
            out.append((ch, i == 0))
    return out


def band_text(font, s, cx, baseline, big, small, squeeze, tracking, skew, word_gap):
    runs = band_runs(s)
    if not runs:
        return "", 0.0
    pieces, x = [], 0.0
    prev_big = None
    for ch, is_big in runs:
        cap = big if is_big else small
        if is_big and prev_big is not None:
            x += word_gap
        k = cap / font.cap
        name = font.cmap[ord(ch)]
        pieces.append((name, x, k))
        x += font.glyphs[name].width * k * squeeze + tracking * squeeze
        prev_big = is_big
    width = x - tracking * squeeze
    pen = SVGPathPen(font.glyphs, ntos=f)
    for name, x0, k in pieces:
        t = glyph_matrix(k, squeeze, skew, cx - width / 2 + x0, baseline)
        font.glyphs[name].draw(TransformPen(pen, t))
    return pen.getCommands(), width


# --- Editable print -------------------------------------------------------------------------------

# (name, style, font, default, cx, cy, cap, measured ink width, max width, tracking, skew, deg)
# The squeeze that makes the default text as wide as on the photo is worked out below.
LABELS = [
    ("BRAND", "print", "bold", "", 290.5, 247.0, 10.0, 0.0, 66.0, 0.6, 0.0, 0.0),
    ("ALARM", "gold", "bold", "ALARM CHRONO", 369.3, 246.0, 7.0, 80.5, 84.0, 0.5, 0.0, 0.0),
    ("BAND", "band", "bold", "ELECTRO LUMINESCENCE", 335.3, 266.5, 10.0, 132.5, 142.0, 0.5, 0.2, 0.0),
    ("ILLUM", "red", "bold", "ILLUMINATOR", 336.5, 374.2, 9.6, 98.0, 136.0, 0.9, 0.25, 0.0),
    ("WR", "gold", "bold", "WATER RESIST", 337.5, 397.2, 7.8, 109.0, 165.0, 1.6, 0.0, 0.0),
    ("LIGHT", "print", "semibold", "LIGHT", 243.8, 299.2, 7.4, 28.5, 34.0, 0.7, 0.0, 90.0),
    ("MODE", "print", "semibold", "MODE", 244.0, 349.5, 7.6, 31.0, 34.0, 0.7, 0.0, 90.0),
    ("START", "print", "semibold", "START/STOP", 428.4, 326.0, 7.4, 71.0, 76.0, 0.5, 0.0, -90.0),
]
BAND_SMALL = 7.0              # the band's small letters' cap height (the big ones use the label's cap)
BAND_BASELINE = 271.5
BAND_WORD_GAP = 1.0
# The arrowheads either side of ILLUMINATOR, measured on the photo (cap height 9.6): tips at 274.6
# and 398.6, bases at 284.8 and 387.7, text ink at half height from 288.2 to 384.8. So each is
# about 10.5 long and 7.6 tall, and stands off the text by about 3.1, or 0.32 of the cap height.
# ILLUMINATOR is centred by its ink at half height, and the arrowheads follow that ink.
ARROW_W, ARROW_H = 10.5, 7.6
ARROW_GAP_CAP = 0.32
_glyphs = {}


def glyphs(name):
    if name not in _glyphs:
        _glyphs[name] = Glyphs(FONT_FILES[name])
    return _glyphs[name]


def squeezes():
    """Per label: the squeeze that matches the photo, from the default text's ink width."""
    out = {}
    for name, style, font, default, cx, cy, cap, ink_w, max_w, tracking, skew, deg in LABELS:
        g = glyphs(font)
        if not default:
            out[name] = 1.0
            continue
        if style == "band":
            d, _ = band_text(g, default, 0, 0, cap, BAND_SMALL, 1.0, tracking, skew, BAND_WORD_GAP)
        else:
            d = text(g, default, 0, 0, cap, 0, 1.0, tracking, skew)
        w, _ = ink_width(d)
        out[name] = round(ink_w / w, 3)
    return out


SQUEEZE = None


def label_paths(lbl):
    """The label at its default text, as paths (and the ILLUMINATOR arrows)."""
    name, style, font, default, cx, cy, cap, ink_w, max_w, tracking, skew, deg = lbl
    if not default:
        return ""
    g = glyphs(font)
    sq = SQUEEZE[name]
    if style == "band":
        d, _ = band_text(g, default, cx, BAND_BASELINE, cap, BAND_SMALL, sq, tracking, skew, BAND_WORD_GAP)
        return d
    if style == "red":
        left, right = mid_ink(g, default, cap, sq, tracking, skew)
        d = text(g, default, cx - (left + right) / 2, cy, cap, deg, sq, tracking, skew)
        return d + " " + illum_arrows(cx, cy, right - left, cap)
    return text(g, default, cx, cy, cap, deg, sq, tracking, skew)


def mid_ink(g, s, cap, squeeze, tracking, skew):
    """Left and right of the ink at half the cap height, for text centred by advance on x = 0.

    The upright ink, moved right by the slant at half height (as RetroFace works it out)."""
    _, (l, _, r, _) = ink_width(text(g, s, 0, 0, cap, 0, squeeze, tracking, 0.0))
    return l + skew * cap / 2, r + skew * cap / 2


def illum_arrows(cx, cy, ink_w, cap):
    gap = ARROW_GAP_CAP * cap
    lb = cx - ink_w / 2 - gap
    rb = cx + ink_w / 2 + gap
    h = ARROW_H / 2
    return " ".join([poly([(lb - ARROW_W, cy), (lb, cy - h), (lb, cy + h)]),
                     poly([(rb + ARROW_W, cy), (rb, cy - h), (rb, cy + h)])])


# --- The face ----------------------------------------------------------------------------------

def face(lit=False):
    """The static face, with its LCD unlit or backlit."""
    x0, y0, w, h = FACE_BOX
    d = Drawable(w, h, w, h, (-x0, -y0))

    # Pushers: a stem and a knurled cap.
    for side, top, bottom in PUSHERS:
        cy = (top + bottom) / 2
        l, r = sorted((sx(side, 189.5), sx(side, 197.0)))
        d.add(Shape(rrect(l, cy - 6, r, cy + 6, 1.5),
                    Grad(0, cy - 6, 0, cy + 6, [(0, "#FF7A848B"), (0.4, "#FFE6EBEE"), (1, "#FF7A848B")]),
                    OUTLINE, 0.6))
        l, r = sorted((sx(side, 186.0), sx(side, 192.5)))
        d.add(Shape(rrect(l, top, r, bottom, 2.2),
                    Grad(0, top, 0, bottom, [(0, "#FF8C969D"), (0.3, "#FFF0F3F5"), (0.6, "#FFBAC3C9"),
                                             (1, "#FF7D878E")]), OUTLINE, 0.7))
        grooves = []
        n = 4
        for i in range(n):
            y = top + (bottom - top) * (i + 1) / (n + 1)
            grooves.append(poly([(l + 0.6, y - 0.5), (r - 0.6, y - 0.5), (r - 0.6, y + 0.5), (l + 0.6, y + 0.5)]))
        d.add(Shape(" ".join(grooves), "#FF59636A"))

    # Side guards round the pushers.
    for side in (-1, 1):
        for top, bottom in GUARDS:
            g = [(203.0, top), (GUARD_X + 1.5, top + 6), (GUARD_X, top + 9), (GUARD_X, bottom - 9),
                 (GUARD_X + 1.5, bottom - 6), (203.0, bottom)]
            pts = [(sx(side, x), y) for x, y in g]
            outer, inner = sx(side, GUARD_X), sx(side, 203.0)
            d.add(Shape(poly(pts), Grad(outer, 0, inner, 0, [(0, "#FF9AABB4"), (0.35, "#FFDDE4E8"),
                                                             (1, "#FF9DAEB7")]), OUTLINE, 0.8))

    # The polished end faces at 12 and 6.
    (tl, tt), (bl, bt) = TOP_FACE
    d.add(Shape(poly([(tl, tt), (mx(tl), tt), (mx(bl), bt), (bl, bt)]),
                Grad(0, tt, 0, bt, [(0, "#FFD4DCE6"), (0.15, END_FACE), (0.85, "#FFE3EAF2"), (1, "#FFEDF2F8")]),
                OUTLINE, 0.9))
    (tl, tt), (bl, bt) = BOTTOM_FACE
    d.add(Shape(poly([(tl, tt), (mx(tl), tt), (mx(bl), bt), (bl, bt)]),
                Grad(0, tt, 0, bt, [(0, "#FFE9EEF4"), (0.2, END_FACE), (0.9, "#FFDCE3EC"), (1, "#FFC9D1DA")]),
                OUTLINE, 0.9))

    # The steel round the bezel, a bright edge along its inside, then the bevel and the dial.
    l, t, b = CASE[:3]
    d.add(Shape(outline(CASE), Grad(0, t, 0, b, [(0, "#FF8A9EA9"), (0.04, "#FF9DB1BC"), (0.5, RIM),
                                                 (0.96, "#FF91A6B1"), (1, "#FF7F949F")]), OUTLINE, 1.0))
    d.add(Shape(outline(CASE, 1.6), None, "#99F4F8FA", 0.9))
    d.add(Shape(poly([(TOP_FACE[1][0] + 1, 191.0), (mx(TOP_FACE[1][0]) - 1, 191.0),
                      (mx(TOP_FACE[1][0]) - 1, 192.3), (TOP_FACE[1][0] + 1, 192.3)]), "#FF27323B"))
    d.add(Shape(poly([(BOTTOM_FACE[0][0] + 1, 450.8), (mx(BOTTOM_FACE[0][0]) - 1, 450.8),
                      (mx(BOTTOM_FACE[0][0]) - 1, 452.0), (BOTTOM_FACE[0][0] + 1, 452.0)]), "#FF27323B"))
    d.add(Shape(outline(BEVEL_OUT, -1.2), None, RIM_HI, 2.6))
    l, t, b = BEVEL_OUT[:3]
    d.add(Shape(outline(BEVEL_OUT), Grad(0, t, 0, b, [(0, "#FF5E6161"), (0.06, "#FF6B6D6D"), (0.5, BEVEL),
                                                      (0.95, "#FF5F6262"), (1, "#FF575A5A")])))
    d.add(Shape(outline(DIAL), BLACK))
    d.add(Shape(circle(*PIP), "#FFC9CFD1"))
    d.add(Shape(outline(BLUE), None, BLUE_LINE, BLUE_W))
    d.add(Shape(outline(WHITE), None, WHITE_LINE, WHITE_W))

    # The blue band with its arrow end, the red dots and the rule above WATER RESIST.
    tip, bt_, br, bb = BAND_BOX
    cy = (bt_ + bb) / 2
    d.add(Shape(poly([(tip, cy), (tip + BAND_ARROW, bt_), (br, bt_), (br, bb), (tip + BAND_ARROW, bb)]), BAND))
    d.add(Shape(" ".join(circle(x, y, DOT_R) for x, y in DOTS), RED))
    d.add(Shape(poly([(RULE[0], RULE[1]), (RULE[2], RULE[1]), (RULE[2], RULE[3]), (RULE[0], RULE[3])]),
                WHITE_LINE))

    # The LCD and its fixed icons.
    l, t, r, b = LCD_BOX
    d.add(Shape(rrect(l - 0.8, t - 0.8, r + 0.8, b + 0.8, LCD_R + 0.8), "#FF55676A"))
    d.add(Shape(rrect(l, t, r, b, LCD_R), Grad(l, t, r, b, LIT_LCD if lit else [(0, "#FFC6DFDD"), (0.5, LCD), (1, "#FFB6D0CE")])))
    ink = LIT_INK if lit else LCD_INK
    d.add(Shape(icons(), ink))
    bell_ring, clapper = bell()
    d.add(Shape(bell_ring, ink, even_odd=True))
    d.add(Shape(clapper, ink))
    return d


def icons():
    """The time-signal mark (a D and four bars) and the alarm bell, fixed print on the LCD."""
    x, t, b = SIGNAL
    cy = (t + b) / 2
    parts = [f"M{f(x)},{f(t)} H{f(x + 1.9)} Q{f(x + 4.0)},{f(t + 0.2)} {f(x + 4.0)},{f(cy)} "
             f"Q{f(x + 4.0)},{f(b - 0.2)} {f(x + 1.9)},{f(b)} H{f(x)} Z"]
    for i in range(4):
        ax = x + 5.2 + i * 3.4
        parts.append(f"M{f(ax)},{f(t)} H{f(ax + 1.5)} Q{f(ax + 2.5)},{f(cy)} {f(ax + 1.5)},{f(b)} H{f(ax)} "
                     f"Q{f(ax + 1.0)},{f(cy)} {f(ax)},{f(t)} Z")
    return " ".join(parts)


def bell():
    """The alarm bell: an outline with a clapper (even-odd fill)."""
    bx, bt, bb = BELL
    out = [(0, 0.0), (0.9, 0.6), (2.2, 1.8), (2.7, 3.6), (2.9, 5.4), (3.9, 6.6), (3.9, 7.7)]
    inn = [(0, 1.7), (0.8, 2.2), (1.3, 3.4), (1.5, 5.4), (2.0, 6.3)]

    def shape(pts, y_close):
        right = [(bx + dx, bt + dy) for dx, dy in pts]
        left = [(bx - dx, bt + dy) for dx, dy in reversed(pts)]
        return poly(right + [(bx + pts[-1][0], bt + y_close), (bx - pts[-1][0], bt + y_close)] + left)

    return " ".join([shape(out, 7.7), shape(inn, 6.3)]), circle(bx, bb - 0.9, 1.05)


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
        dr = Drawable(SEC_CELL, SEC_CELL, SEC_CELL * SEC_UNIT_DP, SEC_CELL * SEC_UNIT_DP)
        dr.add(Shape(pen.getCommands(), LCD_INK))
        out[n] = dr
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
                f'<rotate android:drawable="@drawable/retro_sec_{digit}" android:fromDegrees="{turn}" '
                f'android:toDegrees="{turn}" android:pivotX="50%" android:pivotY="50%" /></item>')
    xml = (f'<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by {TOOL}: do not edit. -->\n'
           '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n'
           + "\n".join(items) + "\n</layer-list>\n")
    return xml, size


# --- Picker preview ------------------------------------------------------------------------------

def seg_text(s, xs, top, bottom, squeeze, font=SEG_FONT):
    g = Glyphs(font)
    k = (bottom - top) / 1000.0
    pen = SVGPathPen(g.glyphs, ntos=f)
    for ch, x in zip(s, xs):
        if ch == " ":
            continue
        t = Transform().translate(x - 62 * k * squeeze, bottom).scale(k * squeeze, -k)
        g.glyphs[g.cmap[ord(ch)]].draw(TransformPen(pen, t))
    return pen.getCommands()


def pm_path():
    g = glyphs("semibold")
    return text(g, "PM", PM_CX, PM_CY, PM_CAP, 0, pm_squeeze(), 0.4)


def pm_squeeze():
    w, _ = ink_width(text(glyphs("semibold"), "PM", 0, 0, PM_CAP, 0, 1.0, 0.4))
    return round(PM_W / w, 3)


def preview():
    """The face showing PM 10:58 50, SU 30, as in the reference, with the default print."""
    d = face()
    l, t, r, b = SEC_BOX
    x, y0, y1, rad = COLON
    parts = [pm_path(),
             seg_text("SU", DAY_X, DAY_TOP, DAY_BOTTOM, DAY_SQUEEZE, SMALL_SEG_FONT),
             seg_text("30", DATE_X, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE, SMALL_SEG_FONT),
             seg_text("1058", TIME_X, TIME_TOP, TIME_BOTTOM, TIME_SQUEEZE),
             seg_text("50", (l, l + SEC_DIGIT_PITCH), t, b, SEC_SQUEEZE),
             circle(x, y0, rad), circle(x, y1, rad)]
    d.add(Shape(" ".join(parts), LCD_INK))
    colours = {"print": PRINT, "gold": GOLD, "band": BAND_TEXT, "red": RED}
    for style, colour in colours.items():
        paths = [label_paths(lbl) for lbl in LABELS if lbl[1] == style]
        paths = [p for p in paths if p]
        if paths:
            d.add(Shape(" ".join(paths), colour))
    return d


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
        "TIME_TOP": TIME_TOP, "TIME_BOTTOM": TIME_BOTTOM, "TIME_SQUEEZE": TIME_SQUEEZE,
        "TIME_X0": TIME_X[0], "TIME_X1": TIME_X[1], "TIME_X2": TIME_X[2], "TIME_X3": TIME_X[3],
        "TIME_W": TIME_W,
        "COLON_X": COLON[0], "COLON_Y0": COLON[1], "COLON_Y1": COLON[2], "COLON_R": COLON[3],
        "DAY_TOP": DAY_TOP, "DAY_BOTTOM": DAY_BOTTOM, "DAY_SQUEEZE": DAY_SQUEEZE,
        "DAY_X0": DAY_X[0], "DAY_X1": DAY_X[1], "DAY_W": DAY_W,
        "DATE_TOP": DATE_TOP, "DATE_BOTTOM": DATE_BOTTOM, "DATE_SQUEEZE": DATE_SQUEEZE,
        "DATE_X0": DATE_X[0], "DATE_X1": DATE_X[1], "DATE_W": DATE_W,
        "PM_CX": PM_CX, "PM_CY": PM_CY, "PM_CAP": PM_CAP, "PM_SQUEEZE": pm_squeeze(), "PM_W": PM_W,
        "TEXTCLOCK_L": TIME_X[0] - 4, "TEXTCLOCK_R": TIME_X[3] + TIME_W + 1,
        "BAND_SMALL": BAND_SMALL, "BAND_BASELINE": BAND_BASELINE, "BAND_WORD_GAP": BAND_WORD_GAP,
        "ARROW_W": ARROW_W, "ARROW_H": ARROW_H, "ARROW_GAP_CAP": ARROW_GAP_CAP,
    }
    for name, style, font, default, cx, cy, cap, ink_w, max_w, tracking, skew, deg in LABELS:
        vals.update({f"{name}_CX": cx, f"{name}_CY": cy, f"{name}_CAP": cap, f"{name}_MAX_W": max_w,
                     f"{name}_SQUEEZE": SQUEEZE[name], f"{name}_TRACKING": tracking, f"{name}_SKEW": skew,
                     f"{name}_DEG": deg})
    colours = {"LCD_INK": LCD_INK, "LIT_INK": LIT_INK, "PRINT": PRINT, "GOLD": GOLD, "BAND_TEXT": BAND_TEXT, "RED": RED}
    lines = ["package io.github.rijumone.wristless;", "",
             f"/** Generated by {TOOL}: do not edit. Reference-photo pixels. */",
             "final class RetroGeometry {", ""]
    for k, v in vals.items():
        lines.append(f"    static final float {k} = {f(v) if abs(v) >= 0.005 else '0'}f;")
    lines.append("")
    for k, v in colours.items():
        lines.append(f"    static final int {k} = 0x{v[1:]};")
    lines += ["", "    private RetroGeometry() {", "    }", "}", ""]
    return "\n".join(lines)


# Font -> its name in docs/styles.css.
WEB_FONTS = {"bold": "ArchivoExpandedBold", "semibold": "ArchivoSemibold"}


def web():
    """The website's copy of the face, drawn as RetroFace draws it (docs/app.js).

    Tracking is in reference px at the label's own squeeze, as docs/app.js's printText takes it
    (RetroFace's letter spacing is squeezed with the letters). maxW is the width RetroFace fits the
    text to (98% of the room)."""
    def svg(d, prefix):
        defs, body = d.svg_body()
        art = ("<defs>" + "".join(defs) + "</defs>" + "".join(body)).replace(f'g{id(d)}_', prefix)
        return art.replace(' fill-opacity="1.000"', "").replace(' stroke-opacity="1.000"', "")
    art = svg(face(), "retroG")

    def size(font, cap):
        g = glyphs(font)
        return round(cap * g.font["head"].unitsPerEm / g.cap, 3)

    colours = {"print": PRINT, "gold": GOLD, "band": BAND_TEXT, "red": RED}
    styles = {"band": "band", "red": "arrows"}
    labels = []
    for name, style, font, default, cx, cy, cap, ink_w, max_w, tracking, skew, deg in LABELS:
        sq = SQUEEZE[name]
        lbl = {"key": name.lower(), "font": WEB_FONTS[font], "x": cx, "y": cy, "cap": cap, "size": size(font, cap),
               "maxW": round(max_w * 0.98, 2), "squeeze": sq, "slant": skew, "tracking": round(tracking * sq, 3),
               "fill": "#" + colours[style][3:], "deg": deg}
        if style in styles:
            lbl["style"] = styles[style]
        labels.append(lbl)
    l, t, r, b = SEC_BOX
    pm_sq = pm_squeeze()
    return {
        "viewBox": " ".join(f(v) for v in FACE_BOX), "art": art, "ink": "#" + LCD_INK[3:], "shadow": [],
        "labels": labels,
        "band": {"small": BAND_SMALL, "smallSize": size("bold", BAND_SMALL), "baseline": BAND_BASELINE,
                 "gap": BAND_WORD_GAP},
        "arrows": {"w": ARROW_W, "h": ARROW_H, "gapCap": ARROW_GAP_CAP},
        "time": {"x": TIME_X, "top": TIME_TOP, "bottom": TIME_BOTTOM, "squeeze": round(TIME_SQUEEZE, 4)},
        "colon": {"x": COLON[0], "y": COLON[1:3], "r": COLON[3]},
        "sec": {"x": (l, l + SEC_DIGIT_PITCH), "top": t, "bottom": b, "squeeze": round(SEC_SQUEEZE, 4)},
        "day": {"x": DAY_X, "top": DAY_TOP, "bottom": DAY_BOTTOM, "squeeze": round(DAY_SQUEEZE, 4)},
        "date": {"x": DATE_X, "top": DATE_TOP, "bottom": DATE_BOTTOM, "squeeze": round(DATE_SQUEEZE, 4)},
        "pm": {"font": WEB_FONTS["semibold"], "x": PM_CX, "y": PM_CY, "cap": PM_CAP, "size": size("semibold", PM_CAP),
               "squeeze": pm_sq, "tracking": round(0.4 * pm_sq, 3)},
        # With the backlight on, as RetroFace draws it: the lit face (its gradients' ids start retroL, so that it can
        # sit beside the unlit one) and the segments' colour.
        "lit": {"art": svg(face(lit=True), "retroL"), "ink": "#" + LIT_INK[3:]},
    }


def write(path, s):
    with open(path, "w") as fh:
        fh.write(s.replace("tools/gen_world.py", TOOL))


def main():
    global SQUEEZE
    SQUEEZE = squeezes()
    write(os.path.join(DRAWABLE, "retro_face.xml"), face().xml())
    write(os.path.join(DRAWABLE, "retro_face_lit.xml"), face(lit=True).xml())
    for n, v in seconds_digits().items():
        write(os.path.join(DRAWABLE, f"retro_sec_{n}.xml"), v.xml())
    wheel, wheel_size = seconds_wheel()
    write(os.path.join(DRAWABLE, "retro_sec_wheel.xml"), wheel)
    write(os.path.join(DRAWABLE, "retro_sec_frame.xml"), gw.frame_shape(round(wheel_size * SEC_UNIT_DP)))
    write(os.path.join(JAVA, "RetroGeometry.java"), java(wheel_size))
    pv = preview()
    write(os.path.join(DRAWABLE, "retro_preview.xml"), pv.xml())
    write_web_face(os.path.join(DOCS, "watches-data.js"), "retro", web(), kind="digital")

    if "--svg" in sys.argv:
        x0, y0, w, h = FACE_BOX
        defs, body = pv.svg_body()
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" '
               f'width="{w}" height="{h}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>')
        write(sys.argv[sys.argv.index("--svg") + 1], svg)


if __name__ == "__main__":
    main()
