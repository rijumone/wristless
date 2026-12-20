#!/usr/bin/env python3
"""Generate the vector drawables for the "Sunset" face.

An automatic dive watch: an angular steel case with a crown between guards, a scalloped bezel round a black
insert whose first 20 minutes are orange, a sunburst dial that fades from orange in the middle to black at its
edge, a dark minute track numbered every five minutes, framed lume dots, a trapezoid at 12 and batons at 6 and 9,
the day and date in two white boxes at 3, a lume arrow hour hand and sword minute hand with broad steel tails,
and a steel seconds hand with a lume dot, an orange tip and a counterweight.

Everything is measured from a reference photo in its pixels, relative to the pivot, and drawn at K units to a
pixel round (200, 200), as on the other analog faces. The drawables show a square VIEW units across round the
same centre, wide enough for the crown. SunsetGeometry.java (written here) gives SunsetFace.java
and the website the same square and the places of the text, day and date.

The dial is split into colour layers and the hands into colour parts (see dialkit.py). The dial text, day and
date are drawn by the app (SunsetFace.java). Also writes the website's copy, the face's line of
docs/watches-data.js. Run from the repo root (pass --svg FILE to also write a preview at 10:08:36):

    python3 tools/gen_sunset.py
"""
import math
import os
import sys

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dialkit  # noqa: E402
from gen_duo import svg  # noqa: E402
from gen_reef import BezelDigits  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "app", "src", "main", "res")
OUT = os.path.join(RES, "drawable")
JAVA = os.path.join(HERE, "..", "app", "src", "main", "java", "io", "github", "rijumone", "wristless")
DOCS_DATA = os.path.join(HERE, "..", "docs", "watches-data.js")
FONTS = os.path.join(RES, "font")
TOOL = "tools/gen_sunset.py"
SIZE_DP = 600  # large intrinsic size: AnalogClock only scales down, never up
C = 200.0
K = 1.4                                   # units per photo pixel
VIEW = 506.0                              # side of the square shown (SunsetGeometry.VIEW)
BOX = (C - VIEW / 2, C - VIEW / 2, VIEW, VIEW)
f = dialkit.f

# Default colours, sampled from the photo. A section's colour is its lightest shade.
STEEL = "#FFE4E6E7"
BEZEL = "#FF16171A"
BEZEL_QUARTER = "#FFF7B264"               # the insert's first 20 minutes
BEZEL_PRINT = "#FFF4F4F2"
DIAL = "#FFE89B3C"                        # the middle of the dial; it fades to black towards the edge
PRINT = "#FFF3F1EC"
FRAME = "#FFDCDFE1"                       # steel round the indices and the window
LUME = "#FFF9FAF8"
HAND = "#FFE6EAEA"
TIP = "#FFF39E45"                         # the seconds hand's tip
WINDOW_INK = "#FF141414"
APERTURE = "#FFF8F8F6"

DEFAULTS = {"case": STEEL, "bezel": BEZEL, "bezel_quarter": BEZEL_QUARTER, "bezel_print": BEZEL_PRINT, "dial": DIAL,
            "dial_print": PRINT, "indices": FRAME, "lume": LUME, "hands": HAND, "seconds": TIP}
LABELS = {"case": "color_case", "bezel": "color_bezel", "bezel_quarter": "color_bezel_quarter",
          "bezel_print": "color_bezel_print", "dial": "color_dial", "dial_print": "color_dial_print",
          "indices": "color_indices", "lume": "color_lume", "hands": "color_hands", "seconds": "color_seconds_tip"}

# --- Geometry (photo pixels from the pivot, y down) -------------------------------------------------

# The case has no lugs: it is round, CASE_R, where they would be, and faceted along the flank on the left, from
# 10 o'clock to 9; the rest is mirrored.
FLANK = [(-142.2, -48.0), (-145.0, -42.0), (-147.0, -36.0), (-148.2, -30.0), (-148.9, -22.0), (-149.3, -10.0),
         (-149.4, 0.0)]
CASE_R = 150.5
GUARD = [(139.0, -54.0), (142.6, -49.6), (160.6, -30.6), (160.6, -19.6), (150.0, -19.6)]   # beside the crown
CROWN = (150.6, 177.7, 19.6)              # x from, x to, half height

R_LOBES = 147.6                           # the bezel's scalloped grip, notched between 12 lobes
R_EDGE = 142.6                            # the knurled steel edge of the insert
R_INSERT_OUT, R_INSERT_IN = 141.0, 117.5
R_GLASS_OUT, R_GLASS_IN = 115.8, 111.5    # the steel ring round the glass
R_DIAL = 111.5
TICK = (101.3, 106.3)                     # the minute track
R_TRACK_NUM, TRACK_NUM_H = 103.8, 5.9
MARK = (122.6, 135.6)                     # the insert's five-minute marks
MINUTE_MARK = (122.6, 129.2)              # its minute marks, on the first 20 minutes
R_NUMERAL, NUMERAL_H = 128.2, 15.8
QUARTER_END = 120                         # degrees
R_DOT, DOT_LUME, DOT_FRAME = 84.6, 9.9, 11.3
BATON = (68.8, 95.8, 6.8)                 # from, to, half width
TRAPEZOID = (68.0, 96.6, 7.4, 14.6)       # from, to, half width there and there

# The day and date window (SunsetGeometry): the frame, the two openings and the gap between them.
WINDOW = (32.0, -9.1, 85.6, 9.1)
DAY_BOX, DATE_BOX, OPEN_H = (35.8, 60.3), (62.1, 82.7), 6.7
WINDOW_CAP = 9.0
DAY_SQUEEZE, DATE_SQUEEZE = 0.74, 1.0     # how the letters are narrowed, and the digits

# Printed text: the website's key, string, font, cap height, centre y, box width (SunsetGeometry has the same).
TEXT = [("brand", "", "archivo_expanded_semibold", 10.0, -48.0, 84.0),
        ("auto", "AUTOMATIC", "tinos_bold", 4.9, 34.8, 60.0),
        ("wr", "WATER RESIST", "archivo_semibold", 3.9, 42.1, 60.0),
        ("depth", "20 BAR", "archivo_expanded_bold", 6.1, 49.4, 60.0)]
WEB_FONTS = {"archivo_expanded_semibold": "ArchivoExpandedSemibold", "archivo_expanded_bold": "ArchivoExpandedBold",
             "archivo_semibold": "ArchivoSemibold", "tinos_bold": "TinosBold"}

# How much the dial is darkened towards its edge (radius in photo pixels, share of the light left), as on the photo.
FADE = [(42, 1.0), (48, 0.96), (56, 0.93), (62, 0.9), (68, 0.85), (72, 0.805), (76, 0.76), (80, 0.69),
        (84, 0.61), (88, 0.49), (92, 0.355), (96, 0.2), (100, 0.105), (104, 0.05), (108, 0.03), (111.5, 0.03)]
FADE_INK = "#0E0907"                      # the dark brown the dial fades to


def shade(colour, k):
    return "#FF" + "".join(f"{min(255, round(int(colour[i:i + 2], 16) * k)):02X}" for i in (3, 5, 7))


def pt(x, y):
    return f"{f(C + x * K)},{f(C + y * K)}"


def poly(points):
    return "M" + " L".join(pt(x, y) for x, y in points) + " Z"


def circle(r, cx=0.0, cy=0.0):
    x, y, r = C + cx * K, C + cy * K, r * K
    return f"M{f(x - r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x + r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x - r)},{f(y)} Z"


def ring(r_out, r_in):
    """A circle with a round hole, which is drawn the other way round."""
    r = r_in * K
    return circle(r_out) + f" M{f(C - r)},{f(C)} A{f(r)},{f(r)} 0 1,1 {f(C + r)},{f(C)} A{f(r)},{f(r)} 0 1,1 {f(C - r)},{f(C)} Z"


def polar(r, deg):
    a = math.radians(deg)
    return r * math.sin(a), -r * math.cos(a)


def along(deg, points):
    """(across, out) along the ray at deg -> (x, y)."""
    a = math.radians(deg)
    return [(t * math.cos(a) + r * math.sin(a), t * math.sin(a) - r * math.cos(a)) for t, r in points]


def bar(deg, r_in, r_out, w):
    return poly(along(deg, [(-w / 2, r_in), (-w / 2, r_out), (w / 2, r_out), (w / 2, r_in)]))


def arc(r, a0, a1, step=3.0):
    n = max(1, math.ceil(abs(a1 - a0) / step))
    return [polar(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


def band(r_out, r_in, a0, a1):
    return poly(arc(r_out, a0, a1) + arc(r_in, a1, a0))


def inset(points, d):
    """A convex polygon, given clockwise, moved in by d on every side."""
    n, lines = len(points), []
    for i in range(n):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
        length = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / length, (x1 - x0) / length
        lines.append((nx, ny, nx * x0 + ny * y0 + d))
    out = []
    for i in range(n):
        (a, b, e), (c, g, h) = lines[i - 1], lines[i]
        det = a * g - b * c
        out.append(((e * g - b * h) / det, (a * h - e * c) / det))
    return out


def offset(chain, d):
    """An open polyline moved d to its right (seen walking along it)."""
    out = []
    for i, (x, y) in enumerate(chain):
        normals = []
        for j in (i - 1, i):
            if 0 <= j < len(chain) - 1:
                (x0, y0), (x1, y1) = chain[j], chain[j + 1]
                length = math.hypot(x1 - x0, y1 - y0)
                normals.append((-(y1 - y0) / length, (x1 - x0) / length))
        nx, ny = (sum(v[0] for v in normals) / len(normals), sum(v[1] for v in normals) / len(normals))
        k = d / max(0.5, nx * nx + ny * ny)
        out.append((x + nx * k, y + ny * k))
    return out


def text_path(font, text, cx, cy, cap, squeeze=1.0):
    """Text centred on (cx, cy) pixels, its letters narrowed by squeeze."""
    n = dialkit.Numerals(os.path.join(FONTS, font + ".ttf"), cap * K, ref="H")
    k = n.height / (n.y_max - n.y_min)
    names = [n.cmap[ord(c)] for c in text]
    total = sum(n.glyphs[g].width for g in names) * k
    pen = SVGPathPen(n.glyphs, ntos=f)
    x = C + cx * K - total * squeeze / 2
    for g in names:
        n.glyphs[g].draw(TransformPen(pen, Transform(k * squeeze, 0, 0, -k, x, C + cy * K + cap * K / 2)))
        x += n.glyphs[g].width * k * squeeze
    return pen.getCommands()


class Digits(BezelDigits):
    """The insert's numerals: Reef's square digits with round corners, wider and a little bolder."""

    S = 0.235
    GAP = 0.12
    H = S / 2

    def __init__(self, height):
        super().__init__(height)
        self.glyphs = {c: (adv * 1.1, [[(x * 1.1, y) for x, y in line] for line in lines])
                       for c, (adv, lines) in self.glyphs.items()}


def upright(deg):
    """The turn of a number at deg round the dial, so that those in the lower half read from outside."""
    return deg + 180 if 90 < deg % 360 < 270 else deg


# --- The case, bezel and dial ------------------------------------------------------------------------

def outline():
    """The case's outline, clockwise from the top of the left flank: round over the top, the crown's guards on the
    right, round under the bottom, and the left flank. The ends of the round parts follow the flanks and guards."""
    left = FLANK + [(x, -y) for x, y in reversed(FLANK[:-1])]           # top to bottom
    right = GUARD + [(x, -y) for x, y in reversed(GUARD)]                 # top to bottom
    def deg(p):
        return math.degrees(math.atan2(p[0], -p[1]))
    a_left, a_right = deg(left[0]), deg(right[0])                         # both measured from 12, clockwise
    top = arc(CASE_R, a_left, a_right, 2.0)[1:-1]
    bottom = arc(CASE_R, 180 - a_right, 180 - a_left, 2.0)[1:-1]
    return top + right + bottom + list(reversed(left))


def case(L):
    shape = outline()
    L.path("case", poly(shape), "#FF8A8F93")
    # A polished chamfer along the outer edge, then the brushed top.
    L.path("case", poly(offset_shape(shape, 0.8)), shade(STEEL, 0.97))
    L.path("case", poly(offset_shape(shape, 5.0)), shade(STEEL, 0.86))
    # Light from the right: the flanks there brighter, those on the left a little dimmer.
    L.path("fixed", poly(half(shape, 1)), "#14FFFFFF")
    L.path("fixed", poly(half(shape, -1)), "#0A000000")


def half(shape, side):
    """The part of a polygon on one side of the vertical through the pivot (side 1: the right)."""
    out = []
    for (x0, y0), (x1, y1) in zip(shape, shape[1:] + shape[:1]):
        if x0 * side >= 0:
            out.append((x0, y0))
        if (x0 * side >= 0) != (x1 * side >= 0):
            out.append((0.0, y0 + (y1 - y0) * (0 - x0) / (x1 - x0)))
    return out


def offset_shape(shape, d):
    """The case's outline moved in by d (it is drawn clockwise)."""
    return offset(shape + shape[:1], d)[:-1]


def crown(L):
    x0, x1, hh = CROWN
    L.path("fixed", poly([(x0 - 1, -hh + 2), (x0 + 3, -hh + 2), (x0 + 3, hh - 2), (x0 - 1, hh - 2)]), "#FF2A2C2E")
    body = [(x0 + 2.6, -hh), (x1 - 3.2, -hh), (x1 - 0.8, -hh + 2.2), (x1, -hh + 5.5), (x1, hh - 5.5), (x1 - 0.8, hh - 2.2),
            (x1 - 3.2, hh), (x0 + 2.6, hh)]
    L.path("case", poly(body), "#FF4A4F53")
    # Flutes: bright ridges between dark grooves, dimmer towards the crown's top and bottom.
    n = 8
    for i in range(n):
        y0 = -hh + 0.8 + (2 * hh - 1.6) * i / n
        y1 = -hh + 0.8 + (2 * hh - 1.6) * (i + 1) / n
        light = 0.8 + 0.2 * math.cos(math.radians(-75 + 150 * (i + 0.5) / n))
        L.path("case", poly([(x0 + 3.6, y0 + 0.6), (x1 - 2.2, y0 + 0.6), (x1 - 2.2, y1 - 0.6), (x0 + 3.6, y1 - 0.6)]), shade(STEEL, light * 0.78))
        L.path("case", poly([(x0 + 3.6, y0 + 0.9), (x1 - 2.2, y0 + 0.9), (x1 - 2.2, y0 + 2.9), (x0 + 3.6, y0 + 2.9)]), shade(STEEL, light))
    L.path("case", poly([(x1 - 2.4, -hh + 3.2), (x1 - 0.7, -hh + 5.6), (x1 - 0.7, hh - 5.6), (x1 - 2.4, hh - 3.2)]), shade(STEEL, 0.92))
    L.path("case", poly([(x0 + 2.6, -hh), (x0 + 4.0, -hh), (x0 + 4.0, hh), (x0 + 2.6, hh)]), shade(STEEL, 0.6))


def bezel(L):
    # The grip: 12 lobes, notched between them down to the knurled edge.
    L.path("case", circle(R_LOBES + 1.0), shade(STEEL, 0.6))
    L.path("case", circle(R_LOBES), shade(STEEL, 0.84))
    notches = []
    for k in range(12):
        mid = 15 + 30 * k
        outer = [polar(R_EDGE + 0.4 + 4.0 * (1 - abs(p) / 15) ** 2.2, mid + p) for p in range(-15, 16)]
        notches.append(poly(outer + [polar(R_EDGE - 0.2, mid + 15), polar(R_EDGE - 0.2, mid - 15)]))
    L.path("fixed", " ".join(notches), "#FF121314")
    # The knurled edge.
    L.path("case", ring(R_EDGE, R_INSERT_OUT - 0.4), shade(STEEL, 0.96))
    knurls = [poly(along(i * 1.5, [(-0.22, R_INSERT_OUT), (-0.22, R_EDGE), (0.22, R_EDGE), (0.22, R_INSERT_OUT)])) for i in range(240)]
    L.path("fixed", " ".join(knurls), "#30000000")
    L.path("fixed", ring(R_INSERT_OUT + 0.3, R_INSERT_OUT - 0.4), "#55000000")

    # The insert, its coloured part starting along the triangle's slanting side.
    L.path("bezel", circle(R_INSERT_OUT), BEZEL)
    tri_top, tri_w, tri_tip = 139.3, 17.4, 119.6
    outer = math.degrees(math.asin(tri_w * (R_INSERT_OUT - tri_tip) / (tri_top - tri_tip) / R_INSERT_OUT))
    inner = math.degrees(math.asin(tri_w * (R_INSERT_IN - tri_tip) / (tri_top - tri_tip) / R_INSERT_IN)) if R_INSERT_IN > tri_tip else 0.4
    L.path("bezel_quarter", poly(arc(R_INSERT_OUT, outer - 0.6, QUARTER_END, 2.0) + arc(R_INSERT_IN - 0.6, QUARTER_END, max(inner, 0.2), 2.0)),
           BEZEL_QUARTER)
    # A soft gloss: a little lighter towards the top left, darker at the lower right.
    for i in range(1, 13):
        L.path("fixed", band(R_INSERT_OUT, R_INSERT_IN, 315 - i * 3.5, 315 + i * 3.5), "#02FFFFFF")
        L.path("fixed", band(R_INSERT_OUT, R_INSERT_IN, 135 - i * 3.5, 135 + i * 3.5), "#04000000")

    marks = [bar(m * 6, *MARK, 3.6) for m in (5, 15, 25, 35, 45, 55)]
    marks += [bar(m * 6, *MINUTE_MARK, 2.1) for m in range(1, 20) if m % 5]
    digits = Digits(NUMERAL_H * K)
    # The numerals stand on the insert's inner edge, but the 30 is upright.
    nums = " ".join(digits.path(str(m), *(C + v * K for v in polar(R_NUMERAL, m * 6)), 0 if m == 30 else m * 6)
                    for m in (10, 20, 30, 40, 50))
    L.path("bezel_print", " ".join(marks), BEZEL_PRINT)
    L.path("bezel_print", nums, stroke=BEZEL_PRINT, stroke_w=digits.stroke_width())
    # The triangle at 12, and the lume pip in its steel ring.
    tri = [(-tri_w, -tri_top), (tri_w, -tri_top), (0, -tri_tip)]
    L.path("bezel_print", poly(tri), shade(BEZEL_PRINT, 0.97), stroke=shade(BEZEL_PRINT, 0.72), stroke_w="0.6")
    L.path("indices", circle(7.8, 0, -130.8), shade(FRAME, 0.72))
    L.path("lume", circle(7.0, 0, -130.8), LUME)
    L.path("fixed", circle(2.6, -1.4, -132.0), "#55FFFFFF")


def dial(L):
    # The steel ring that holds the glass, and the dark gap outside it.
    L.path("fixed", circle(R_INSERT_IN), "#FF0A0A0B")
    L.path("case", circle(R_GLASS_OUT - 0.6), shade(STEEL, 0.5))
    L.path("case", ring(R_GLASS_OUT - 1.4, R_GLASS_OUT - 2.6), shade(STEEL, 0.62))
    L.path("case", ring(R_GLASS_IN + 1.3, R_GLASS_IN), shade(STEEL, 0.86))
    L.path("dial", circle(R_DIAL), DIAL)

    # Sunburst: faint rays, then the fade to black, as rings of black each a little darker than the last. Each
    # ring's opacity is rounded, so the next one makes up for the error.
    rays = []
    for i in range(180):
        a = i * 2.0
        rays.append(poly([(0, 0)] + [polar(R_DIAL, a - 0.45), polar(R_DIAL, a + 0.45)]))
    L.path("fixed", " ".join(rays[0::2]), "#05000000")
    L.path("fixed", " ".join(rays[1::2]), "#04FFFFFF")

    def fade(r):
        for (r0, v0), (r1, v1) in zip(FADE, FADE[1:]):
            if r0 <= r <= r1:
                return v0 + (v1 - v0) * (r - r0) / (r1 - r0)
        return FADE[0][1] if r < FADE[0][0] else FADE[-1][1]
    base, ink = int(DIAL[3:5], 16), int(FADE_INK[1:3], 16)
    have, r = 1.0, FADE[0][0]
    while r < R_DIAL:
        want = max(0.0, (fade(r + 0.3) * base - ink) / (base - ink))
        if have <= 0:
            break
        alpha = min(255, round((1 - want / have) * 255))
        if alpha > 0:
            L.path("fixed", ring(R_DIAL + 0.2, r), f"#{alpha:02X}{FADE_INK[1:]}")
            have *= 1 - alpha / 255
        r += 1.0

    # Minute track: a triangle at 12, the minutes, and numbers every five.
    L.path("dial_print", " ".join([bar(m * 6, *TICK, 1.45) for m in range(60) if m % 5])
           + " " + poly([(-3.9, -TICK[1] - 0.8), (3.9, -TICK[1] - 0.8), (0, -TICK[0] + 0.4)]), PRINT)
    nums = dialkit.Numerals(os.path.join(FONTS, "archivo_semibold.ttf"), TRACK_NUM_H * K, tracking=0.08)
    L.path("dial_print", " ".join(nums.path(f"{m:02d}", *(C + v * K for v in polar(R_TRACK_NUM, m * 6)), upright(m * 6))
                                  for m in range(5, 60, 5)), PRINT)

    # Indices: a shadow, the steel frame, its dark inner edge, and the lume.
    dots = [polar(R_DOT, h * 30) for h in (1, 2, 4, 5, 7, 8, 10, 11)]
    lo, hi, w = BATON
    batons = [along(deg, [(-w, lo), (-w, hi), (w, hi), (w, lo)]) for deg in (180, 270)]
    lo, hi, w_in, w_out = TRAPEZOID
    batons.append(along(0, [(-w_in, lo), (-w_out, hi), (w_out, hi), (w_in, lo)]))
    L.path("fixed", " ".join([circle(DOT_FRAME, x + 0.7, y + 1.1) for x, y in dots]
                             + [poly([(x + 0.7, y + 1.1) for x, y in b]) for b in batons]), "#66000000")
    L.path("indices", " ".join([circle(DOT_FRAME, x, y) for x, y in dots] + [poly(list(reversed(b))) for b in batons]), FRAME)
    L.path("indices", " ".join([circle(DOT_FRAME - 0.8, x, y) for x, y in dots] + [poly(inset(list(reversed(b)), 0.8)) for b in batons]),
           shade(FRAME, 0.5))
    L.path("lume", " ".join([circle(DOT_LUME, x, y) for x, y in dots] + [poly(inset(list(reversed(b)), 1.4)) for b in batons]), LUME)

    # Day and date window: a polished frame round two white openings.
    l, t, r, b = WINDOW
    frame = [(l, t), (r, t), (r, b), (l, b)]
    L.path("fixed", poly([(x + 0.7, y + 1.1) for x, y in frame]), "#66000000")
    L.path("indices", poly(frame), shade(FRAME, 0.78))
    L.path("indices", poly(inset(frame, 0.5)), FRAME)
    L.path("indices", poly([(DAY_BOX[0] - 1.0, -OPEN_H - 1.0), (DATE_BOX[1] + 1.0, -OPEN_H - 1.0),
                            (DATE_BOX[1] + 1.0, OPEN_H + 1.0), (DAY_BOX[0] - 1.0, OPEN_H + 1.0)]), shade(FRAME, 0.55))
    for x0, x1 in (DAY_BOX, DATE_BOX):
        L.path("fixed", poly([(x0, -OPEN_H), (x1, -OPEN_H), (x1, OPEN_H), (x0, OPEN_H)]), APERTURE)


# --- Hands ---------------------------------------------------------------------------------------------

def rel(points):
    return poly([(x, -y) for x, y in points])


def both(right):
    return rel(right + [(-x, y) for x, y in reversed(right)])


EDGE = "#FFF4F6F6"                        # the hands' polished edges


def steel(h, right, section="hands"):
    """A steel shape, its right half a little darker; right runs from the tail to the tip."""
    h.path(section, both(right), EDGE)
    h.path(section, both([(max(0.0, x - 0.75), y) for x, y in right]), shade(HAND, 0.74))
    h.path(section, rel([(0, right[0][1] + 0.75)] + [(max(0.0, x - 0.75), y) for x, y in right] + [(0, right[-1][1] - 0.75)]), shade(HAND, 0.68))


def hour_hand():
    h = dialkit.Hand(DEFAULTS, 62.5 * K)
    steel(h, [(0, -29.6), (2.6, -26.8), (5.8, -23.0), (6.0, -9.0), (4.2, 0.0)])
    h.path("hands", circle(6.2), EDGE)
    h.path("hands", circle(5.4), shade(HAND, 0.74))
    # The arrow: barbs swept back, the head lume on either side of a steel spine.
    steel(h, [(0, -2.0), (3.9, 0.0), (3.9, 21.0), (13.3, 14.6), (0, 61.8)])
    h.path("lume", both([(10.2, 23.4), (0, 56.4)]), LUME)
    return h


def minute_hand():
    h = dialkit.Hand(DEFAULTS, 95.5 * K)
    steel(h, [(0, -30.6), (2.4, -27.4), (5.4, -24.0), (5.6, -9.0), (4.6, 0.0)])
    h.path("hands", circle(5.6), EDGE)
    h.path("hands", circle(4.8), shade(HAND, 0.74))
    steel(h, [(0, -2.0), (4.6, 0.0), (5.2, 12.0), (7.0, 15.5), (7.0, 80.5), (0, 95.2)])
    h.path("lume", both([(5.2, 18.0), (5.2, 80.0), (0, 91.0)]), LUME)
    return h


def seconds_hand():
    """Steel: a needle with a lume dot, the tip beyond it orange, and a narrow counterweight with a point."""
    h = dialkit.Hand(DEFAULTS, 92 * K)
    steel(h, [(0, -31.6), (1.6, -28.6), (3.2, -25.6), (3.2, -8.0), (1.1, -2.0), (0.72, 0.0), (0.72, 60.0), (0, 60.4)])
    h.path("seconds", both([(0.72, 57.0), (0.72, 89.2), (0.0, 91.2)]), TIP)
    h.path("seconds", rel([(0, 57.0), (0.72, 57.0), (0.72, 89.2), (0, 91.2)]), shade(TIP, 0.84))
    # The lume: a drop that points outwards.
    drop = [(3.1 * math.cos(math.radians(a)), 57.6 + 3.1 * math.sin(math.radians(a))) for a in range(-160, -19, 10)]
    h.path("lume", rel([(0, 64.6), (1.9, 61.6), (3.0, 58.4)] + drop + [(-3.0, 58.4), (-1.9, 61.6)]), shade(LUME, 0.8))
    drop = [(2.5 * math.cos(math.radians(a)), 57.8 + 2.5 * math.sin(math.radians(a))) for a in range(-160, -19, 10)]
    h.path("lume", rel([(0, 63.6), (1.5, 61.2), (2.4, 58.6)] + drop + [(-2.4, 58.6), (-1.5, 61.2)]), LUME)
    return h


CAP_EXTENT = 5.0 * K


def cap():
    h = dialkit.Hand(DEFAULTS, CAP_EXTENT)
    h.path("hands", circle(4.6), shade(HAND, 0.6))
    h.path("hands", circle(4.0), EDGE)
    h.path("hands", circle(3.2), shade(HAND, 0.8))
    h.path("hands", circle(1.3), shade(HAND, 0.3))
    return h


def hand_parts():
    hour, minute, second = hour_hand(), minute_hand(), seconds_hand()
    return [("hour", hour, "hands"), ("hour", hour, "lume"), ("minute", minute, "hands"), ("minute", minute, "lume"),
            ("second", second, "hands"), ("second", second, "seconds"), ("second", second, "lume")]


# --- Output ----------------------------------------------------------------------------------------------

def preview_body(layers, parts, cap_body, at=(306.9, 54.7, 216.0)):
    """The whole face at 10:08:36 on Monday the 8th, in the default colours, for the widget picker."""
    body = "".join(r[2] for r in layers.runs)
    body += dialkit.path_xml(" ".join(text_path(font, s, 0, y, cap) for _, s, font, cap, y, _ in TEXT if s), PRINT)
    body += dialkit.path_xml(text_path("archivo_semibold", "MON", sum(DAY_BOX) / 2, 0, WINDOW_CAP, squeeze=DAY_SQUEEZE) + " "
                             + text_path("archivo_semibold", "8", sum(DATE_BOX) / 2, 0, WINDOW_CAP, squeeze=DATE_SQUEEZE), WINDOW_INK)
    angles = {"hour": at[0], "minute": at[1], "second": at[2]}
    for part, h, section in parts:
        body += (f'    <group android:rotation="{angles[part]}" android:pivotX="{f(C)}" android:pivotY="{f(C)}">\n'
                 + h.parts[section][1] + "    </group>\n")
    return body + cap_body


def web_text(font, cap, y):
    """Size and position for the website, whose SVG text is centred on the font's ascent and descent."""
    tt = dialkit.Numerals(os.path.join(FONTS, font + ".ttf"), 1, ref="H")
    upm, hhea = tt.font["head"].unitsPerEm, tt.font["hhea"]
    size = cap * K * upm / (tt.y_max - tt.y_min)
    return {"y": round(C + (y + cap / 2) * K - (hhea.ascent + hhea.descent) / 2 / upm * size, 2), "size": round(size, 2), "font": WEB_FONTS[font]}


def web(layers, parts, cap_grey):
    labels = dialkit.web_labels(os.path.join(RES, "values", "strings.xml"), LABELS)
    hands = {}
    for part, h, section in parts:
        hands[part] = hands.get(part, "") + svg(h.parts[section][0], section)
    return {"sections": [{"key": k, "label": labels[k], "defaultColor": "#" + v[3:].lower()} for k, v in DEFAULTS.items()],
            "viewBox": " ".join(map(f, BOX)),
            "dial": "".join(svg(grey, section if section != "fixed" else False) for section, grey, _ in layers.runs),
            "hands": {**hands, "cap": svg(cap_grey, "hands")},
            "texts": [{"key": key, "x": C, "anchor": "middle", "maxW": round(w * K * 0.94, 2), **web_text(font, cap, y)}
                      for key, _, font, cap, y, w in TEXT],
            "window": [{"role": role, "x": round(C + (x0 + x1) / 2 * K, 2), **web_text("archivo_semibold", WINDOW_CAP, 0),
                        "squeeze": squeeze, "maxW": round((x1 - x0) * K * 0.94, 2), "fill": "#" + WINDOW_INK[3:]}
                       for role, (x0, x1), squeeze in (("window-day", DAY_BOX, DAY_SQUEEZE), ("window-date", DATE_BOX, DATE_SQUEEZE))]}


def java_geometry(path):
    def units(v):
        return f"{v * K:.2f}f"

    def line_java(view_id, spec, slot):
        _, _, font, cap, y, w = spec
        return (f"            new FaceText.Line(R.id.{view_id}, R.font.{font}, DialTexts.{slot},\n"
                f"                    {units(-w / 2)}, {units(w)}, {units(y)}, {units(cap)}, Paint.Align.CENTER),")
    rows = [
        "package io.github.rijumone.wristless;", "",
        "import android.graphics.Paint;", "",
        f"/** Generated by {TOOL}: do not edit. Where Sunset's text, day and date go, in units round the pivot",
        " * (y down), and the size of the square the face fills. */",
        "final class SunsetGeometry {", "",
        f"    static final float VIEW = {VIEW:.1f}f;",
        "    /** The spans of the seconds hand's and the cap's squares. */",
        f"    static final float SECOND_UNITS = {2 * seconds_hand().extent:.2f}f;",
        f"    static final float CAP_UNITS = {2 * CAP_EXTENT:.2f}f;", "",
        "    /** The day and date openings: their middles and widths, their height, and the letters' cap height. */",
        f"    static final float DAY_X = {units(sum(DAY_BOX) / 2)};",
        f"    static final float DAY_W = {units(DAY_BOX[1] - DAY_BOX[0])};",
        f"    static final float DAY_SQUEEZE = {DAY_SQUEEZE}f;",
        f"    static final float DATE_X = {units(sum(DATE_BOX) / 2)};",
        f"    static final float DATE_W = {units(DATE_BOX[1] - DATE_BOX[0])};",
        f"    static final float DATE_SQUEEZE = {DATE_SQUEEZE}f;",
        f"    static final float WINDOW_H = {units(2 * OPEN_H)};",
        f"    static final float WINDOW_CAP = {units(WINDOW_CAP)};",
        f"    static final int WINDOW_INK = 0x{WINDOW_INK[1:]};", "",
        "    static final FaceText.Line[] LINES = {",
        line_java("text_brand", TEXT[0], "SUNSET_BRAND"),
        line_java("text_auto", TEXT[1], "SUNSET_AUTO"),
        line_java("text_wr", TEXT[2], "SUNSET_WR"),
        line_java("text_depth", TEXT[3], "SUNSET_DEPTH"),
        "    };", "",
        "    private SunsetGeometry() {", "    }", "}", ""]
    with open(path, "w") as fh:
        fh.write("\n".join(rows))


def write(name, body, **kwargs):
    with open(os.path.join(OUT, name + ".xml"), "w") as fh:
        fh.write(dialkit.vector(body, SIZE_DP, VIEW, tool=TOOL, **kwargs))


def main():
    layers = dialkit.Layers(DEFAULTS)
    case(layers)
    crown(layers)
    bezel(layers)
    dial(layers)
    names = layers.write(OUT, "sunset_dial", SIZE_DP, TOOL, viewport=VIEW, box=BOX)
    dialkit.remove_stale(OUT, "sunset_dial", {n for n, _ in names})
    os.remove(os.path.join(OUT, "sunset_dial_full.xml"))   # the picker shows sunset_preview instead
    longest = max(len(p.split('"')[0]) for _, grey, _ in layers.runs for p in grey.split('android:pathData="')[1:])
    if longest > 25000:
        raise SystemExit(f"a path has {longest} characters; keep them well under aapt's 32K")

    parts, hp = [], hand_parts()
    for part, h, section in hp:
        name = f"sunset_{part}_{section}"
        write(name, h.parts[section][0], extent=h.extent)
        parts.append((part, name, section))
    cap_grey, cap_real = cap().parts["hands"]
    write("sunset_cap", cap_grey, extent=CAP_EXTENT)
    preview = preview_body(layers, hp, cap_real)
    write("sunset_preview", preview, box=BOX)
    with open(os.path.join(RES, "layout", "sunset_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "SunsetArt.java"), "SunsetArt", TOOL, names, parts, DEFAULTS, LABELS)
    java_geometry(os.path.join(JAVA, "SunsetGeometry.java"))
    dialkit.write_web_face(DOCS_DATA, "sunset", web(layers, hp, cap_grey))
    if "--svg" in sys.argv:
        at = [float(v) for v in sys.argv[sys.argv.index("--at") + 1].split(",")] if "--at" in sys.argv else (306.9, 54.7, 216.0)
        with open(sys.argv[sys.argv.index("--svg") + 1], "w") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(f, BOX))}" width="1012" height="1012">'
                     f'{svg(preview_body(layers, hp, cap_real, at))}</svg>\n')
    print("wrote", len(names), "dial layers and", len(parts), "hand parts; longest path", longest)


if __name__ == "__main__":
    main()
