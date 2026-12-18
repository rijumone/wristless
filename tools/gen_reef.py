#!/usr/bin/env python3
"""Generate the vector drawables for the "Reef" face.

An automatic dive watch: a twelve-sided steel bezel round a black insert with the first 20 minutes in
red, a ridged black dial with a broad ring pressed into it, pointed lume indices, a framed day and date
at 3, broad lume hands, a red seconds hand with a lume arrowhead, and a crown between guards.

Everything is measured from a reference photo in its pixels, relative to the centre, and drawn at K units
to a pixel round (200, 200), as on the other analog faces. The bezel fills their 400 units; the crown
stands out beside it, so the drawables show a wider square, VIEW units across, round the same centre.
ReefFace.java and the website use the same square.

The dial is split into colour layers and the hands into colour parts (see dialkit.py). The dial text, day
and date are drawn by the app (ReefFace.java). Also writes the website's copy, the face's line of
docs/watches-data.js. Run from the repo root (pass --svg FILE to also write a preview):

    python3 tools/gen_reef.py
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
from gen_sports import StrokeDigits  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "app", "src", "main", "res")
OUT = os.path.join(RES, "drawable")
JAVA = os.path.join(HERE, "..", "app", "src", "main", "java", "io", "github", "rijumone", "wristless")
DOCS_DATA = os.path.join(HERE, "..", "docs", "watches-data.js")
FONTS = os.path.join(RES, "font")
TOOL = "tools/gen_reef.py"
SIZE_DP = 600  # large intrinsic size: AnalogClock only scales down, never up
C = 200.0
K = 0.99                                  # units per photo pixel
VIEW = 464.0                              # side of the square shown (ReefFace.VIEWPORT)
BOX = (C - VIEW / 2, C - VIEW / 2, VIEW, VIEW)
f = dialkit.f

# Default colours, sampled from the photo. A section's colour is its lightest shade.
STEEL = "#FFE6E8E9"
BEZEL = "#FF0D0E10"
BEZEL_QUARTER = "#FFE5383A"               # the insert's first 20 minutes
BEZEL_PRINT = "#FFE2E4E5"
DIAL = "#FF4A4C4A"                        # the ridges; the grooves between them are nearly black
PRINT = "#FFF3F5F5"
FRAME = "#FFD8DBDD"                       # steel round the indices and the window
LUME = "#FFF8FAF9"
HAND = "#FFDDE0E2"
RED = "#FFE2202B"
APERTURE, WINDOW_INK = "#FFF7F8F7", "#FF17181A"

DEFAULTS = {"case": STEEL, "bezel": BEZEL, "bezel_quarter": BEZEL_QUARTER, "bezel_print": BEZEL_PRINT, "dial": DIAL,
            "dial_print": PRINT, "indices": FRAME, "lume": LUME, "hands": HAND, "seconds": RED}
LABELS = {"case": "color_case", "bezel": "color_bezel", "bezel_quarter": "color_bezel_quarter",
          "bezel_print": "color_bezel_print", "dial": "color_dial", "dial_print": "color_dial_print",
          "indices": "color_indices", "lume": "color_lume", "hands": "color_hands", "seconds": "color_accent"}

# --- Geometry (photo pixels from the centre, y down) ------------------------------------------------

R_FACET = 201.0                           # the bezel's corners, at 15 degrees and every 30 from there
R_INSERT_OUT, R_INSERT_IN = 187.5, 155.0
R_GLASS, R_WALL, R_TRACK = 153.8, 151.6, 147.0   # the steel ring round the glass, the wall below it, the dial
R_RIDGES = 129.5
RING = (107.5, 118.5)                     # the broad ring pressed into the dial
RIDGE_PITCH, RIDGE_H = 10.4, 4.6
TICK = (135.2, 143.6)                     # the minute track
MARK = (160.8, 180.6)                     # the insert's five-minute marks
R_NUMERAL, NUMERAL_H = 171.2, 22.6
QUARTER_END = 120                         # degrees

# The day and date window (keep in sync with ReefFace.java): the frame, then the boxes of the two.
WINDOW = (41.0, -13.0, 113.0, 13.0)
DAY_CX, DAY_W, DATE_CX, DATE_W, WINDOW_H, WINDOW_CAP = 64.2, 36.0, 96.6, 23.0, 19.6, 12.4
DIVIDER_X = 83.6
DAY_SQUEEZE, DATE_SQUEEZE = 0.76, 1.2     # how the letters are narrowed, and the digits widened if there's room

# Printed text: the website's key, string, font, cap height, centre y (ReefFace.java draws the same).
TEXT = [("brand", "", "archivo_expanded_semibold", 13.4, -62.0), ("auto", "AUTOMATIC", "tinos_bold", 7.0, 48.8),
        ("wr", "WATER RESIST", "archivo_semibold", 5.8, 58.4), ("depth", "20 BAR", "archivo_expanded_bold", 8.2, 68.8)]
WEB_FONTS = {"archivo_expanded_semibold": "ArchivoExpandedSemibold", "archivo_expanded_bold": "ArchivoExpandedBold",
             "archivo_semibold": "ArchivoSemibold", "tinos_bold": "TinosBold", "michroma": "MichromaDial"}


def shade(colour, k):
    return "#FF" + "".join(f"{min(255, round(int(colour[i:i + 2], 16) * k)):02X}" for i in (3, 5, 7))


def poly(points):
    return "M" + " L".join(f"{f(C + x * K)},{f(C + y * K)}" for x, y in points) + " Z"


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


def shadow(L, r_out, r_in, a0, a1, opacity, colour="000000"):
    """Shades (or lights) a sector of a ring in any tint."""
    L.path("fixed", band(r_out, r_in, a0, a1), f"#{round(opacity * 255):02X}{colour}")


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


class BezelDigits(StrokeDigits):
    """The insert's numerals: square digits with round corners, drawn as strokes."""

    S = 0.178
    GAP = 0.13
    H = S / 2

    def __init__(self, height):
        self.height = height
        h, w = self.H, 0.72
        l, r, b, t = h, w - h, h, 1 - h
        q = 0.2                                # corner radius of the centre line

        def corner(cx, cy, a0, a1, k=1.0):
            return self.ellipse(cx, cy, q * k, q * k, a0, a1, 8)
        self.glyphs = {
            "0": (w, [corner(r - q, t - q, 0, 90) + corner(l + q, t - q, 90, 180) + corner(l + q, b + q, 180, 270)
                      + corner(r - q, b + q, 270, 360) + [(r, t - q)]]),
            "1": (0.46, [[(0.46 - h - 0.04, 0), (0.46 - h - 0.04, 1)], [(0.46 - h - 0.02, t - 0.02), (0.02, 0.72)]]),
            "2": (w, [[(l, 0.68)] + corner(l + q, t - q, 180, 90) + corner(r - q, t - q, 90, 0) + [(r, 0.62), (r - 0.04, 0.53), (l + 0.02, b + 0.07), (l + 0.02, b)],
                      [(0, b), (w, b)]]),
            "3": (w, [[(l, 0.7)] + corner(l + q, t - q, 180, 90) + corner(r - q, t - q, 90, 0) + [(r, 0.62)] + corner(r - 0.11, 0.62, 0, -90, 0.55)
                      + corner(r - 0.11, 0.4, 90, 0, 0.55) + corner(r - q, b + q, 0, -90) + corner(l + q, b + q, 270, 180) + [(l, 0.3)],
                      [(0.24, 0.51), (r - 0.1, 0.51)]]),
            "4": (0.78, [[(0.56, 0), (0.56, 1)], [(0, 0.27), (0.78, 0.27)], [(0.54, 1 - h * 0.6), (0.07, 0.27)]]),
            "5": (w, [[(w - 0.03, t), (l + 0.04, t), (l + 0.02, 0.55)] + [(l + 0.03, 0.56), (l + q, 0.6)] + corner(r - q, 0.6 - q, 90, 0)
                      + corner(r - q, b + q, 0, -90) + corner(l + q, b + q, 270, 180) + [(l, 0.31)]]),
        }


# --- The case, bezel and dial ------------------------------------------------------------------------

def crown(L):
    """The crown at 3 between its guards, behind the bezel."""
    for s in (-1, 1):
        guard = [(170, 97), (178, 88), (214, 50), (216.6, 45), (218, 34), (212, 28.8), (204, 23), (197, 15), (184, 12)]
        pts = [(x, s * y) for x, y in guard]
        L.path("case", poly(pts), "#FFCDD0D2", stroke="#FF70757A", stroke_w="1")
        # The face turned away from the light, and the bright edge along its rim.
        L.path("case", poly([(x, s * y) for x, y in ((180, 80), (210, 47.5), (212.5, 42), (213.5, 35.5), (206, 29.5), (195, 22), (186, 20))]),
               "#FFDADDDE" if s < 0 else "#FFC2C6C8")
        L.path("case", poly([(x, s * y) for x, y in ((218, 34), (212, 28.8), (204, 23), (197, 15), (197, 13), (205.5, 20.5), (213, 26.5))]), "#FF5C6165")
    # A fluted cylinder, darker towards its top and bottom, with a domed end.
    hh = 26.6
    L.path("case", poly([(194, -hh + 1.5), (200, -hh), (225, -hh), (227, -hh + 1.5), (227, hh - 1.5), (225, hh), (200, hh), (194, hh - 1.5)]), "#FF868B8F",
           stroke="#FF6B7074", stroke_w="0.8")
    n = 11
    for i in range(n):
        a0, a1 = (math.radians(-90 + 180 * (i + k) / n) for k in (0.16, 0.86))
        y0, y1 = hh * math.sin(a0), hh * math.sin(a1)
        ym = y0 + (y1 - y0) * 0.5
        light = 0.72 + 0.28 * math.cos(math.radians(-90 + 180 * (i + 0.5) / n))
        L.path("case", poly([(195, y0), (225.6, y0), (225.6, y1), (195, y1)]), shade(STEEL, light * 0.84))
        L.path("case", poly([(195, y0), (225.6, y0), (225.6, ym), (195, ym)]), shade(STEEL, light))
    L.path("case", poly([(194, -hh), (199, -hh), (199, hh), (194, hh)]), "#FF8F9498")
    L.path("case", poly([(225.6, -hh + 0.8), (231, -hh + 6.5), (232, -hh + 14), (232, hh - 14), (231, hh - 6.5), (225.6, hh - 0.8)]), "#FF9EA3A6",
           stroke="#FF777C80", stroke_w="0.7")
    L.path("case", poly([(226.4, -hh + 5), (229.6, -hh + 8.5), (230.4, -hh + 15), (230.4, hh - 15), (229.6, hh - 8.5), (226.4, hh - 5)]), "#FFE1E4E5")


def bezel(L):
    corners = [15 + 30 * i for i in range(12)]
    flat = [0.93, 0.90, 0.94, 0.95, 0.90, 0.86, 0.84, 0.86, 0.91, 0.95, 0.98, 0.97]    # light from the upper left
    L.path("case", poly([polar(R_FACET, a) for a in corners]), "#FF84898D")
    for i, a in enumerate(corners):
        a1 = a + 30
        side = flat[(i + 1) % 12]
        L.path("case", poly([polar(R_FACET - 0.9, a), polar(R_FACET - 0.9, a1), polar(R_FACET - 5, a1), polar(R_FACET - 5, a)]), shade(STEEL, side * 0.86))
        L.path("case", poly([polar(R_FACET - 4.4, a), polar(R_FACET - 4.4, a1), polar(186, a1), polar(186, a)]), shade(STEEL, side))
    L.path("case", circle(191.6), "#FFA9AEB1")
    L.path("case", circle(190.9), STEEL)
    L.path("case", circle(189.3), "#FF9BA0A4")
    L.path("case", circle(188.4), "#FF2A2C2E")

    L.path("bezel", circle(R_INSERT_OUT), BEZEL)
    # The coloured part starts along the triangle's slanting side.
    outer = math.degrees(math.asin(27.5 / R_INSERT_OUT))
    L.path("bezel_quarter", poly(arc(R_INSERT_OUT, outer, QUARTER_END) + arc(R_INSERT_IN - 1, QUARTER_END, 1.2)), BEZEL_QUARTER)
    # The insert's gloss: the coloured part is lit in the middle and darker towards both ends, and a faint
    # light lies opposite. Overlapping sectors add up, so no seams show.
    for i in range(45):
        shadow(L, R_INSERT_OUT, R_INSERT_IN - 1, 50 + i, QUARTER_END, 0.008)
    for i in range(28):
        shadow(L, R_INSERT_OUT, R_INSERT_IN - 1, 0, 9 + i, 0.011)
    for i in range(1, 17):
        shadow(L, R_INSERT_OUT, R_INSERT_IN - 1, 214 - i * 1.5, 214 + i * 1.5, 0.008, "FFFFFF")
        shadow(L, R_INSERT_OUT, R_INSERT_IN - 1, 43 - i, 43 + i, 0.008, "FFFFFF")
    shadow(L, R_INSERT_OUT, 185.2, 14, 100, 0.18, "FFFFFF")

    marks = [bar(m * 6, *MARK, 6.0 if m % 15 == 0 else 5.6) for m in (5, 15, 25, 35, 45, 55)]
    marks += [bar(m * 6, 160.6, 170.0, 3.5) for m in (1, 2, 3, 4, 6, 7, 8, 12, 13, 14, 16, 17, 18)]
    digits = BezelDigits(NUMERAL_H * K)
    nums = " ".join(digits.path(str(m), *(C + v * K for v in polar(R_NUMERAL, m * 6)), m * 6) for m in (10, 20, 30, 40, 50))
    L.path("bezel_print", " ".join(marks), BEZEL_PRINT)
    L.path("bezel_print", nums, stroke=BEZEL_PRINT, stroke_w=digits.stroke_width())
    # The triangle at 12, its sides bent at the pip, and the pip in its ring.
    tri = [(-22.8, -184), (22.8, -184), (9.6, -168.5), (0, -160.6), (-9.6, -168.5)]
    L.path("indices", poly(tri), "#FFD3D6D8", stroke="#FF8E9397", stroke_w="0.7")
    L.path("indices", circle(10.4, 0, -175.2), "#FFB4B9BC", stroke="#FF6F7478", stroke_w="0.9")
    L.path("lume", circle(8.4, 0, -175.2), shade(LUME, 0.93))
    L.path("fixed", circle(4.2, -1.8, -177), "#66FFFFFF")


def dial(L):
    # The steel ring that holds the glass, bright at the top and right, and the dark wall below it.
    L.path("fixed", circle(R_INSERT_IN), "#FF060607")
    L.path("case", circle(R_GLASS), STEEL)
    for w in range(30, 166, 15):
        shadow(L, R_GLASS + 0.3, R_WALL - 0.6, 232 - w, 232 + w, 0.1, "101214")
    L.path("dial", circle(R_WALL), shade(DIAL, 0.22))
    L.path("dial", ring(150.2, 148.2), shade(DIAL, 0.72))
    L.path("dial", circle(R_TRACK), shade(DIAL, 0.2))
    for r in (145.4, 142.4, 139.4, 136.4, 133.4):
        L.path("dial", circle(r), stroke=shade(DIAL, 0.42), stroke_w="0.5")

    # Ridges: each a light strip with softer edges, and the broad ring lying over them.
    L.path("dial", circle(R_RIDGES), shade(DIAL, 0.24))
    rows = math.floor(R_RIDGES / RIDGE_PITCH)
    for grow, tone in ((0.5, 0.55), (-0.4, 0.86), (-1.7, 1.0)):
        strips = []
        for i in range(-rows, rows + 1):
            y, h = i * RIDGE_PITCH, (RIDGE_H + grow) / 2
            if abs(y) + h < R_RIDGES:
                x0, x1 = (math.sqrt(R_RIDGES ** 2 - v * v) for v in (y - h, y + h))
                strips.append(poly([(-x0, y - h), (x0, y - h), (x1, y + h), (-x1, y + h)]))
        L.path("dial", " ".join(strips), shade(DIAL, tone))
    r_in, r_out = RING
    L.path("dial", ring(r_out + 1.4, r_in - 1.4), shade(DIAL, 0.2))
    L.path("dial", ring(r_out, r_in), shade(DIAL, 0.84))
    # Light fans out from the centre, brightest at 11 and 5.
    for axis in (54, 234):
        for w in range(12, 79, 6):
            L.path("fixed", poly([(0, 0)] + arc(R_RIDGES, axis - w, axis + w)), "#09000000")

    # Minute track.
    L.path("dial_print", " ".join([bar(m * 6, *TICK, 1.7) for m in range(60) if m % 5]
                                  + [bar(m * 6, TICK[0], TICK[1] + 0.4, 6.4) for m in range(0, 60, 5)]), PRINT)

    # Pointed indices: a steel frame, its dark inner edge, and the lume.
    def baton(deg, r_out, w_out, r_in, w_in, tip):
        return along(deg, [(-w_out, r_out), (w_out, r_out), (w_in, r_in), (0, tip), (-w_in, r_in)])
    shapes = [baton(h * 30, 131.6, 7.5, 100.4, 8.3, 92.0) for h in (1, 2, 4, 5, 7, 8, 10, 11)]
    shapes += [baton(180, 131.8, 11.6, 94.6, 10.0, 85.2), baton(270, 131.4, 10.9, 94.0, 10.7, 85.2), baton(0, 132.2, 18.7, 94.0, 13.1, 84.4)]
    shapes.append([(115.8, -12), (131.6, -12), (131.6, 12), (115.8, 12)])
    L.path("fixed", " ".join(poly([(x + 0.9, y + 1.3) for x, y in s]) for s in shapes), "#73000000")
    L.path("indices", " ".join(map(poly, shapes)), FRAME)
    L.path("indices", " ".join(poly(inset(s, 1.35)) for s in shapes), "#FF55595C")
    L.path("lume", " ".join(poly(inset(s, 2.2)) for s in shapes), LUME)
    L.path("indices", poly([(-0.95, -130.6), (0.95, -130.6), (0.95, -87.4), (-0.95, -87.4)]), "#FF6C7174")

    # Day and date window.
    l, t, r, b = WINDOW
    frame = [(l, t), (r, t), (r, b), (l, b)]
    L.path("fixed", poly([(x + 0.9, y + 1.3) for x, y in frame]), "#73000000")
    L.path("indices", poly(frame), "#FFC6CACC")
    L.path("indices", poly(inset(frame, 0.7)), FRAME)
    L.path("indices", poly(inset(frame, 2.4)), "#FF4B4F52")
    L.path("fixed", poly(inset(frame, 3.2)), APERTURE)
    L.path("fixed", poly([(DIVIDER_X - 0.55, t + 3.2), (DIVIDER_X + 0.55, t + 3.2), (DIVIDER_X + 0.55, b - 3.2), (DIVIDER_X - 0.55, b - 3.2)]), WINDOW_INK)


# --- Hands ---------------------------------------------------------------------------------------------

def rel(points):
    return poly([(x, -y) for x, y in points])


def both(right):
    return rel(right + [(-x, y) for x, y in reversed(right)])


def sword(extent, right, lume):
    """A broad steel hand with a lume bar, its right half in shade; right and lume run from tail to tip."""
    h = dialkit.Hand(DEFAULTS, extent * K)
    h.path("hands", both(right), HAND, stroke="#FF5E6266", stroke_w="0.6")
    h.path("hands", rel([(0, right[0][1])] + right + [(0, right[-1][1])]), shade(HAND, 0.74))
    h.path("hands", both([(x + 0.9, y + (0.9 if i else -0.9)) for i, (x, y) in enumerate(lume)]), "#FF75797D")
    h.path("lume", both(lume), LUME)
    return h


def hour_hand():
    return sword(90, [(0, -31.5), (7, -27.5), (8.5, -23), (10, 8), (7.8, 73), (0, 87.5)], [(6.2, 20.5), (4.9, 70), (1.2, 74.5)])


def minute_hand():
    return sword(127, [(0, -32.5), (6.8, -28.5), (8, -24), (8.8, 8), (6.0, 111), (0, 124)], [(5.6, 21), (3.6, 107), (0.9, 110.5)])


def seconds_hand():
    """Red: a thin needle with a lume arrowhead, and a tail that swells to a round end."""
    h = dialkit.Hand(DEFAULTS, 132 * K)
    end = [(4.8 * math.cos(math.radians(a)), -42.8 - 4.8 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    h.path("seconds", rel([(2.2, 0)] + end + [(-2.2, 0)]), RED)
    h.path("seconds", both([(1.35, 0), (1.25, 81), (5.9, 87), (1.5, 105), (0.95, 130)]), RED)
    h.path("seconds", rel([(0, 81), (1.25, 81), (5.9, 87), (1.5, 105), (0.95, 130), (0, 130)]), shade(RED, 0.82))
    h.path("lume", both([(3.4, 88.4), (0, 101.5)]), LUME)
    return h


CAP_EXTENT = 7.5


def cap():
    h = dialkit.Hand(DEFAULTS, CAP_EXTENT)
    h.path("seconds", circle(6.6), shade(RED, 0.72))
    h.path("seconds", circle(6.1), RED)
    h.path("seconds", circle(1.7), shade(RED, 0.72))
    return h


def hand_parts():
    hour, minute, second = hour_hand(), minute_hand(), seconds_hand()
    return [("hour", hour, "hands"), ("hour", hour, "lume"), ("minute", minute, "hands"), ("minute", minute, "lume"),
            ("second", second, "seconds"), ("second", second, "lume")]


# --- Output ----------------------------------------------------------------------------------------------

def preview_body(layers, parts, cap_body):
    """The whole face at 10:08:36 on Monday the 8th, in the default colours, for the widget picker."""
    body = "".join(r[2] for r in layers.runs)
    body += dialkit.path_xml(" ".join(text_path(font, s, 0, y, cap) for _, s, font, cap, y in TEXT if s), PRINT)
    body += dialkit.path_xml(text_path("archivo_semibold", "MON", DAY_CX, 0, WINDOW_CAP, squeeze=DAY_SQUEEZE) + " "
                             + text_path("michroma", "8", DATE_CX, 0, WINDOW_CAP, squeeze=DATE_SQUEEZE), WINDOW_INK)
    for (_, h, section), angle in zip(parts, (306.9, 306.9, 54.7, 54.7, 217, 217)):
        body += (f'    <group android:rotation="{angle}" android:pivotX="{f(C)}" android:pivotY="{f(C)}">\n'
                 + h.parts[section][1] + "    </group>\n")
    return body + cap_body


def web_text(font, cap, y):
    """Size and position for the website, whose SVG text is centred on the font's ascent and descent."""
    tt = dialkit.Numerals(os.path.join(FONTS, font + ".ttf"), 1, ref="H")
    upm, hhea = tt.font["head"].unitsPerEm, tt.font["hhea"]
    size = cap * K * upm / (tt.y_max - tt.y_min)
    return {"y": round(C + (y + cap / 2) * K - (hhea.ascent + hhea.descent) / 2 / upm * size, 2), "size": round(size, 2), "font": WEB_FONTS[font]}


def web(layers, parts, cap_grey):
    strings = {}
    with open(os.path.join(RES, "values", "strings.xml")) as fh:
        for line in fh:
            if '<string name="color_' in line:
                strings[line.split('"')[1]] = line.split(">", 1)[1].split("<")[0]
    hands = {}
    for part, h, section in parts:
        hands[part] = hands.get(part, "") + svg(h.parts[section][0], section)
    return {"sections": [{"key": k, "label": strings[LABELS[k]].replace(" and ", " & "), "defaultColor": "#" + v[3:].lower()} for k, v in DEFAULTS.items()],
            "viewBox": " ".join(map(f, BOX)),
            "dial": "".join(svg(grey, section if section != "fixed" else False) for section, grey, _ in layers.runs),
            "hands": {**hands, "cap": svg(cap_grey, "seconds")},
            "texts": [{"key": key, "x": C, "anchor": "middle", **web_text(font, cap, y)} for key, _, font, cap, y in TEXT],
            "window": [{"role": role, "x": round(C + cx * K, 2), **web_text(font, WINDOW_CAP, 0), "squeeze": squeeze, "maxW": round(w * K * 0.94, 2), "fill": "#" + WINDOW_INK[3:]}
                       for role, cx, w, font, squeeze in (("window-day", DAY_CX, DAY_W, "archivo_semibold", DAY_SQUEEZE), ("window-date", DATE_CX, DATE_W, "michroma", DATE_SQUEEZE))]}


def write(name, body, **kwargs):
    with open(os.path.join(OUT, name + ".xml"), "w") as fh:
        fh.write(dialkit.vector(body, SIZE_DP, VIEW, tool=TOOL, **kwargs))


def main():
    layers = dialkit.Layers(DEFAULTS)
    crown(layers)
    bezel(layers)
    dial(layers)
    names = layers.write(OUT, "reef_dial", SIZE_DP, TOOL, viewport=VIEW, box=BOX)
    dialkit.remove_stale(OUT, "reef_dial", {n for n, _ in names})
    os.remove(os.path.join(OUT, "reef_dial_full.xml"))   # the picker shows reef_preview instead

    parts, hp = [], hand_parts()
    for part, h, section in hp:
        name = f"reef_{part}_{section}"
        write(name, h.parts[section][0], extent=h.extent)
        parts.append((part, name, section))
    cap_grey, cap_real = cap().parts["seconds"]
    write("reef_cap", cap_grey, extent=CAP_EXTENT)
    preview = preview_body(layers, hp, cap_real)
    write("reef_preview", preview, box=BOX)
    with open(os.path.join(RES, "layout", "reef_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "ReefArt.java"), "ReefArt", TOOL, names, parts, DEFAULTS, LABELS)
    dialkit.write_web_face(DOCS_DATA, "reef", web(layers, hp, cap_grey))
    if "--svg" in sys.argv:
        with open(sys.argv[sys.argv.index("--svg") + 1], "w") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(f, BOX))}" width="928" height="928">{svg(preview)}</svg>\n')
    print("wrote", len(names), "dial layers and", len(parts), "hand parts")


if __name__ == "__main__":
    main()
