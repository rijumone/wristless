#!/usr/bin/env python3
"""Generate the vector drawables for the "Chrono" face.

A quartz chronograph in rose gold: a round case with short lugs, a crown at 3 between two pushers, a dark
60-minute bezel with rose numerals, a cream sunray dial with a minute track of small open boxes, faceted
rose indices with white stripes, and three subdials with rose rings and concentric grooves: a 24-hour dial
at 3, whose hand shows the time of day, and the chronograph's 60-second dial at 6 and minute counter at 10,
whose hands rest at zero. The minute counter is a fan, cut off on its right by the dial's raised middle.
The date window at 4:30 shows the day turned with the disc. The hour and minute hands are rose with white
inlays and broad tails; the seconds hand is a rose needle with a long counterweight, and it ticks.

Everything is measured from a reference photo in its pixels, relative to the hands' pivot (y down), after
turning the photo upright, and drawn at K units to a pixel round (200, 200), as on the other analog faces.
The bezel fills their 400 units; the crown, pushers and lugs stand out beyond it, so the drawables show a
wider square, VIEW units across, round the same centre. ChronoFace.java and the website use the same square.

The dial is split into colour layers and the hands into colour parts (see dialkit.py). The upper text,
WR 100M, JAPAN and MOV'T, MINUTE on the counter's ring and the date are drawn by the app (ChronoFace.java),
from the places written to ChronoGeometry.java. The 24-hour hand is its own drawable, which ChronoFace turns.
Also writes the website's copy, the face's line of docs/watches-data.js. Run from the repo root (pass
--svg FILE to also write a preview):

    python3 tools/gen_chrono.py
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
TOOL = "tools/gen_chrono.py"
SIZE_DP = 600  # large intrinsic size: AnalogClock only scales down, never up
C = 200.0
K = 0.58                                  # units per photo pixel
VIEW = 464.0                              # side of the square shown (ChronoGeometry.VIEW)
BOX = (C - VIEW / 2, C - VIEW / 2, VIEW, VIEW)
f = dialkit.f

# Default colours, sampled from the photo. A section's colour is its lightest shade.
ROSE = "#FFF0C6AA"
BEZEL = "#FF3F3531"
BEZEL_PRINT = "#FFF0BBA0"
DIAL = "#FFF6F1E6"
PRINT = "#FF2C2826"
SUBDIAL = "#FFF4EFE4"
RINGS = "#FFF4BC98"
INDICES = "#FFF2C7AC"
LUME = "#FFF8F7F4"
HAND = "#FFEFC2A6"
SECONDS = "#FFEDBB9E"
APERTURE, DATE_INK = "#FFFAFAF8", "#FF1B1A1A"

DEFAULTS = {"case": ROSE, "bezel": BEZEL, "bezel_print": BEZEL_PRINT, "dial": DIAL, "dial_print": PRINT,
            "subdial": SUBDIAL, "rings": RINGS, "indices": INDICES, "lume": LUME, "hands": HAND, "seconds": SECONDS}
LABELS = {"case": "color_case", "bezel": "color_bezel", "bezel_print": "color_bezel_print", "dial": "color_dial",
          "dial_print": "color_dial_print", "subdial": "color_subdials", "rings": "color_subdial_rings",
          "indices": "color_indices_batons", "lume": "color_lume", "hands": "color_hands", "seconds": "color_accent"}

# --- Geometry (photo pixels from the pivot, y down) --------------------------------------------------

R_CASE = 353.0
R_RIM = 350.5                             # the polished rose rim round the insert
R_INSERT_OUT, R_INSERT_IN = 342.5, 292.0
R_CHAMFER = 276.5                         # the insert's inner slope, which reflects the dial, down to the glass
R_TRACK_OUT, R_STEP = 275.0, 247.5        # the minute track's ring, a step below the dial's middle
TICK = (256.0, 264.5)                     # minute ticks
BOXES = (260.0, 17.0, 9.6)                # the open boxes every five minutes: radius, width, height
BEZEL_BAR = (300.0, 322.0, 3.4)           # minute bars: from, to, width
BEZEL_FIVE = (299.0, 330.0, 8.4)
R_NUMERAL, NUMERAL_H = 315.5, 30.0

# Hour indices: angle, inner and outer radius, inner and outer width, share of the white stripe.
INDEX = [(h * 30, 178.0, 241.5, 16.0, 26.0, 0.42) for h in (1, 2, 4, 5, 7, 8)]
INDEX += [(0, 170.0, 241.5, 30.0, 44.0, 0.56), (270, 183.0, 241.5, 27.0, 36.0, 0.4),
          (90, 211.5, 241.5, 30.0, 36.0, 0.4), (180, 210.0, 241.5, 29.0, 35.0, 0.38),
          (300, 207.0, 241.5, 20.5, 26.0, 0.42), (330, 184.0, 241.5, 17.0, 26.0, 0.42)]

# Subdials: the 24-hour dial at 3 and the seconds counter at 6 (centre, ring from, ring to).
SUB3 = (122.0, 0.0, 64.0, 86.5)
SUB6 = (0.0, 120.0, 67.5, 85.5)
# The minute counter: its hand's pivot, and the centre and radii of its ring, which is not the pivot.
P9 = (-103.0, -62.0)
Q9 = (-80.0, -46.5)
RING9 = (89.0, 110.6)
P9_BOSS = 45.0                            # the dial's raised middle curves round the pivot at this radius
PLATEAU_X = -65.0                         # and runs straight down above it
DIAG_DIR = (-48.8, 70.2)                  # and down to the ring below it
ZERO9, STEP9 = 249.0, 12.35               # the counter's zero, and degrees per minute

# The date window at 4:30, turned with the disc: centre radius and angle, then the frame and the opening,
# along and across the radius.
DATE_R, DATE_DEG, DATE_TURN = 180.0, 135.0, 45.0
DATE_FRAME, DATE_OPEN = (61.0, 46.0), (47.0, 33.0)
DATE_CAP, DATE_SQUEEZE = 21.0, 1.25

# Printed text: the website's key, string, font, cap height, x, y, anchor (ChronoFace draws the same).
TEXT = [("brand", "", "archivo_expanded_bold", 13.6, 0.0, -103.0, "middle", 150.0),
        ("wr", "WR 100M", "archivo_expanded_semibold", 11.6, -142.5, 64.5, "middle", 104.0),
        ("left6", "JAPAN", "archivo_expanded_semibold", 6.2, -21.0, 230.5, "end", 46.0),
        ("right6", "MOV'T", "archivo_expanded_semibold", 6.2, 21.0, 230.5, "start", 46.0)]
# MINUTE on the counter's ring: radius from the ring's centre, its middle (clock degrees) and cap height.
ARC = ("minute", "MINUTE", "archivo_expanded_semibold", 7.2, 99.8, 225.5)
ARC_SPAN = 40.0                           # degrees of the ring the text may fill, between the ring's end and zero
WEB_FONTS = {"archivo_expanded_semibold": "ArchivoExpandedSemibold", "archivo_expanded_bold": "ArchivoExpandedBold",
             "archivo_semibold": "ArchivoSemibold", "tinos_bold": "TinosBold", "michroma": "MichromaDial"}

LIGHT = (-0.5, -0.866)                    # towards the light: the upper left


class Staged:
    """Collects the dial's shapes with a stage each, then writes them stage by stage. Shapes of one section in
    one stage end up in one layer, so the dial needs few layers although it is drawn part by part."""

    # The stages, bottom to top.
    CASE, BEZEL, BEZEL_LIGHT, BEZEL_PRINT, DIAL, DIAL_LIGHT, RINGS, RINGS_LIGHT, SUBDIALS, SUBDIALS_LIGHT, PRINT, \
        WINDOW, APERTURE, INDICES, LUME, LUME_LIGHT, HANDS = range(17)

    def __init__(self):
        self.stage = 0
        self.shapes = []

    def path(self, section, d, fill=None, fill_type=None, stroke=None, stroke_w=None):
        self.shapes.append((self.stage, len(self.shapes), section, d, fill, fill_type, stroke, stroke_w))

    def replay(self, layers):
        for _, _, section, d, fill, fill_type, stroke, stroke_w in sorted(self.shapes, key=lambda s: s[:2]):
            layers.path(section, d, fill, fill_type, stroke, stroke_w)


def shade(colour, k):
    return "#FF" + "".join(f"{max(0, min(255, round(int(colour[i:i + 2], 16) * k))):02X}" for i in (3, 5, 7))


def u(x, y):
    return C + x * K, C + y * K


def poly(points):
    return "M" + " L".join(f"{f(C + x * K)},{f(C + y * K)}" for x, y in points) + " Z"


def line(points):
    return "M" + " L".join(f"{f(C + x * K)},{f(C + y * K)}" for x, y in points)


def circle(r, cx=0.0, cy=0.0):
    x, y, r = C + cx * K, C + cy * K, r * K
    return f"M{f(x - r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x + r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x - r)},{f(y)} Z"


def ring(r_out, r_in, cx=0.0, cy=0.0):
    """A circle with a round hole, which is drawn the other way round."""
    x, y, r = C + cx * K, C + cy * K, r_in * K
    return (circle(r_out, cx, cy)
            + f" M{f(x - r)},{f(y)} A{f(r)},{f(r)} 0 1,1 {f(x + r)},{f(y)} A{f(r)},{f(r)} 0 1,1 {f(x - r)},{f(y)} Z")


def polar(r, deg, cx=0.0, cy=0.0):
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def along(deg, points, cx=0.0, cy=0.0):
    """(across, out) along the ray at deg from (cx, cy) -> (x, y)."""
    a = math.radians(deg)
    return [(cx + t * math.cos(a) + r * math.sin(a), cy + t * math.sin(a) - r * math.cos(a)) for t, r in points]


def bar(deg, r_in, r_out, w, cx=0.0, cy=0.0):
    return poly(along(deg, [(-w / 2, r_in), (-w / 2, r_out), (w / 2, r_out), (w / 2, r_in)], cx, cy))


def arc(r, a0, a1, step=3.0, cx=0.0, cy=0.0):
    n = max(1, math.ceil(abs(a1 - a0) / step))
    return [polar(r, a0 + (a1 - a0) * i / n, cx, cy) for i in range(n + 1)]


def band(r_out, r_in, a0, a1, cx=0.0, cy=0.0):
    return poly(arc(r_out, a0, a1, cx=cx, cy=cy) + arc(r_in, a1, a0, cx=cx, cy=cy))


def fixed_band(L, r_out, r_in, a0, a1, opacity, colour="000000"):
    """Shades (or lights) a sector of a ring in any tint."""
    L.path("fixed", band(r_out, r_in, a0, a1), f"#{round(opacity * 255):02X}{colour}")


def clock_deg(x, y):
    return math.degrees(math.atan2(x, -y)) % 360


def text_path(font, text, cx, cy, cap, squeeze=1.0, anchor="middle"):
    """Text on (cx, cy) pixels: its caps centred on cy, and centred on, ending at or starting at cx."""
    n = dialkit.Numerals(os.path.join(FONTS, font + ".ttf"), cap * K, ref="H")
    k = n.height / (n.y_max - n.y_min)
    names = [n.cmap[ord(c)] for c in text]
    total = sum(n.glyphs[g].width for g in names) * k * squeeze
    pen = SVGPathPen(n.glyphs, ntos=f)
    x = C + cx * K - {"middle": total / 2, "end": total, "start": 0}[anchor]
    for g in names:
        n.glyphs[g].draw(TransformPen(pen, Transform(k * squeeze, 0, 0, -k, x, C + cy * K + cap * K / 2)))
        x += n.glyphs[g].width * k * squeeze
    return pen.getCommands()


def arc_text_path(font, text, centre, radius, mid_deg, cap):
    """Text along the bottom of a circle, read from left to right with its tops towards the centre."""
    n = dialkit.Numerals(os.path.join(FONTS, font + ".ttf"), cap * K, ref="H")
    k = n.height / (n.y_max - n.y_min)
    names = [n.cmap[ord(c)] for c in text]
    total = sum(n.glyphs[g].width for g in names) * k           # units
    r_units = radius * K
    pen = SVGPathPen(n.glyphs, ntos=f)
    pos = -total / 2
    cx, cy = u(*centre)
    for g in names:
        w = n.glyphs[g].width * k
        deg = mid_deg - math.degrees((pos + w / 2) / r_units)      # moving left to right lowers the angle
        a = math.radians(deg)
        # The glyph's middle sits on the circle; its up points to the centre.
        gx, gy = cx + r_units * math.sin(a), cy - r_units * math.cos(a)
        t = (Transform().translate(gx, gy).rotate(math.radians(deg - 180)).scale(k, -k)
             .translate(-n.glyphs[g].width / 2, -(n.y_min + n.y_max) / 2))
        n.glyphs[g].draw(TransformPen(pen, t))
        pos += w
    return pen.getCommands()


class SquareDigits(StrokeDigits):
    """Squarish digits with round corners, drawn as strokes: the bezel's and the subdials' numerals."""

    def __init__(self, height, width=0.82, stroke=0.27, corner=0.2, gap=0.16):
        self.height = height
        self.S, self.GAP = stroke, gap
        h = self.H = stroke / 2
        w = width
        l, r, b, t, m = h, w - h, h, 1 - h, 0.5
        q = corner

        def c(cx, cy, a0, a1):
            return self.ellipse(cx, cy, q, q, a0, a1, 6)
        rect = c(r - q, t - q, 0, 90) + c(l + q, t - q, 90, 180) + c(l + q, b + q, 180, 270) + c(r - q, b + q, 270, 360)
        rect.append(rect[0])
        self.glyphs = {
            "0": (w, [rect]),
            "1": (0.3, [[(0.3 - h, 0), (0.3 - h, 1)]]),
            "2": (w, [[(l, t)] + c(r - q, t - q, 90, 0) + c(r - q, m + q, 0, -90) + c(l + q, m - q, 90, 180) + [(l, b), (w, b)]]),
            "3": (w, [[(l, t)] + c(r - q, t - q, 90, 0) + c(r - q, b + q, 0, -90) + [(l, b)], [(0.3 * w, m), (r, m)]]),
            "4": (w, [[(r - 0.1, 0), (r - 0.1, 1 - h), (l, 0.36), (w, 0.36)]]),
            "5": (w, [[(r, t), (l, t), (l, m)] + c(r - q, m - q, 90, 0) + c(r - q, b + q, 0, -90) + [(l, b)]]),
            "6": (w, [[(r, t)] + c(l + q, t - q, 90, 180) + c(l + q, b + q, 180, 270) + c(r - q, b + q, 270, 360)
                      + c(r - q, m - q, 0, 90) + [(l, m)]]),
            "8": (w, [rect, [(l, m), (r, m)]]),
        }


# --- The case, crown and pushers -------------------------------------------------------------------------

def lugs(L):
    """Short lugs at 1, 5, 7 and 11, cut off where the strap would start, each with a polished top."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            def p(pts):
                return poly([(sx * x, sy * y) for x, y in pts])
            L.path("case", p([(184, 290), (186.5, 387), (259, 387), (263, 345), (272, 290)]), shade(ROSE, 0.5))
            L.path("case", p([(188, 290), (190.5, 383), (255, 383), (258.5, 345), (266, 290)]), shade(ROSE, 0.8 if sy < 0 else 0.68))
            # A polished band down the middle, and a bevel along the outer side.
            L.path("case", p([(206, 290), (208, 383), (231, 383), (233, 290)]), shade(ROSE, 1.0 if sy < 0 else 0.88))
            L.path("case", p([(247, 290), (249.5, 383), (255, 383), (258.5, 345), (266, 290)]), shade(ROSE, 0.6 if sy < 0 else 0.52))
            L.path("case", p([(186.5, 383), (186.5, 387), (259, 387), (259, 383)]), shade(ROSE, 0.42))


def pusher(L, deg):
    """A pusher on its stem, along the radius at deg: a ribbed cylinder seen from above."""
    def at(*pts):
        return poly(along(deg, pts))
    L.path("case", at((-11, 340), (-11, 362), (11, 362), (11, 340)), shade(ROSE, 0.5))
    L.path("case", at((-9, 340), (-9, 362), (9, 362), (9, 340)), shade(ROSE, 0.78))
    L.path("case", at((-16, 358), (-16.5, 384), (-13, 388), (13, 388), (16.5, 384), (16, 358)), shade(ROSE, 0.52))
    # Lit from the left of the button, a darker band towards the right, and two grooves round it.
    for t0, t1, k in ((-14.5, -6, 0.98), (-6, 3, 0.86), (3, 10, 0.72), (10, 14.5, 0.6)):
        L.path("case", at((t0, 359), (t0, 385), (t1, 385), (t1, 359)), shade(ROSE, k))
    for r in (366.5, 374.5):
        L.path("case", at((-15.5, r), (-15.5, r + 2.2), (15.5, r + 2.2), (15.5, r)), shade(ROSE, 0.42))
    L.path("case", at((-12, 385), (-12, 387.2), (12, 387.2), (12, 385)), shade(ROSE, 0.7))


def crown(L):
    """The crown at 3: a fluted cylinder with a domed end, on a short tube in a flat shoulder of the case."""
    L.path("case", poly([(345, -50), (356, -46), (358, -30), (358, 30), (356, 46), (345, 50)]), shade(ROSE, 0.62))
    L.path("case", poly([(345, -47), (354, -43.5), (355.5, -30), (355.5, 30), (354, 43.5), (345, 47)]), shade(ROSE, 0.8))
    L.path("case", poly([(354, -14), (360, -14), (360, 14), (354, 14)]), shade(ROSE, 0.6))
    hh, x0, x1 = 39.0, 358.0, 378.0
    L.path("case", poly([(x0, -hh + 2), (x0 + 2, -hh), (x1, -hh), (x1 + 1.5, -hh + 2), (x1 + 1.5, hh - 2), (x1, hh), (x0 + 2, hh), (x0, hh - 2)]),
           shade(ROSE, 0.42))
    n = 15
    for i in range(n):
        a0, a1 = (math.radians(-90 + 180 * (i + k) / n) for k in (0.18, 0.86))
        y0, y1 = hh * math.sin(a0), hh * math.sin(a1)
        light = 0.62 + 0.38 * math.cos(math.radians(-90 + 180 * (i + 0.5) / n))
        light *= 1.0 if i < n * 0.45 else 0.86          # the lower half turns away from the light
        L.path("case", poly([(x0 + 0.6, y0), (x1, y0), (x1, y1), (x0 + 0.6, y1)]), shade(ROSE, light * 0.8))
        L.path("case", poly([(x0 + 0.6, y0), (x1, y0), (x1, (y0 + y1) / 2), (x0 + 0.6, (y0 + y1) / 2)]), shade(ROSE, light))
    L.path("case", poly([(x1, -hh + 1), (x1 + 4, -hh + 7), (x1 + 5.5, -hh + 16), (x1 + 5.5, hh - 16), (x1 + 4, hh - 7), (x1, hh - 1)]),
           shade(ROSE, 0.66))
    L.path("case", poly([(x1 + 0.5, -hh + 6), (x1 + 3.5, -hh + 11), (x1 + 4.2, -hh + 17), (x1 + 4.2, -4), (x1 + 0.5, -4)]), shade(ROSE, 0.95))


def case(L):
    L.stage = L.CASE
    lugs(L)
    for deg in (60, 120):
        pusher(L, deg)
    crown(L)
    L.path("case", circle(R_CASE), shade(ROSE, 0.5))
    L.path("case", circle(R_CASE - 1.2), shade(ROSE, 0.7))
    # The rose rim round the insert: polished, bright towards the upper left and darker below right.
    L.path("case", circle(R_RIM), shade(ROSE, 0.78))
    L.stage = L.BEZEL_LIGHT
    for i in range(1, 12):
        fixed_band(L, R_RIM, R_RIM - 5.5, 300 - i * 6, 300 + i * 6, 0.05, "FFFFFF")
        fixed_band(L, R_RIM, R_RIM - 5.5, 130 - i * 6, 130 + i * 6, 0.04)


# --- The bezel ---------------------------------------------------------------------------------------------

def bezel(L):
    L.stage = L.BEZEL
    L.path("bezel", circle(R_INSERT_OUT), shade(BEZEL, 0.7))
    L.path("bezel", circle(R_INSERT_OUT - 1.5), shade(BEZEL, 0.86))
    L.stage = L.BEZEL_LIGHT
    # Gloss: a broad soft light along the right side and a fainter one at the upper left.
    for i in range(1, 20):
        fixed_band(L, R_INSERT_OUT - 1.5, R_INSERT_IN, 75 - i * 2.2, 75 + i * 2.2, 0.012, "FFFFFF")
        fixed_band(L, R_INSERT_OUT - 1.5, R_INSERT_IN, 300 - i * 1.6, 300 + i * 1.6, 0.008, "FFFFFF")
    fixed_band(L, R_INSERT_OUT - 1.5, R_INSERT_OUT - 4.5, 0, 360, 0.18)

    marks = []
    for m in range(60):
        if m % 10 in (9, 0, 1):
            continue
        if m % 5 == 0:
            marks.append(bar(m * 6, BEZEL_FIVE[0], BEZEL_FIVE[1], BEZEL_FIVE[2]))
        else:
            marks.append(bar(m * 6, *BEZEL_BAR))
    digits = SquareDigits(NUMERAL_H * K)
    nums = []
    for m in (10, 20, 30, 40, 50, 60):
        x, y = u(*polar(R_NUMERAL, m * 6))
        turn = m * 6 % 360 if m in (10, 50, 60) else m * 6 - 180    # the lower half reads from the centre
        nums.append(digits.path(str(m), x, y, turn))
    L.stage = L.BEZEL_PRINT
    L.path("bezel_print", " ".join(marks), BEZEL_PRINT)
    L.path("bezel_print", " ".join(nums), stroke=BEZEL_PRINT, stroke_w=digits.stroke_width())


# --- The dial ------------------------------------------------------------------------------------------------

def light_of(nx, ny, base=0.68, gain=0.26):
    return base + gain * (nx * LIGHT[0] + ny * LIGHT[1])


def index(L, deg, r_in, r_out, w_in, w_out, white):
    """A faceted rose baton with a white stripe down its middle."""
    a = math.radians(deg)
    tx, ty = math.cos(a), math.sin(a)                       # across the baton, to its right
    outline = [(-w_out / 2, r_out), (w_out / 2, r_out), (w_in / 2, r_in), (-w_in / 2, r_in)]
    L.stage = L.DIAL_LIGHT
    L.path("fixed", poly([(x + 1.1, y + 1.8) for x, y in along(deg, outline)]), "#47000000")
    L.stage = L.INDICES
    L.path("indices", poly(along(deg, outline)), shade(INDICES, 0.42))
    e = 0.9
    so, si = white * w_out / 2, white * w_in / 2
    ao, ai = w_out / 2 - e, w_in / 2 - e
    for side in (-1, 1):
        k = light_of(side * tx, side * ty)
        outer = [(side * ao, r_out - e), (side * so, r_out - e), (side * si, r_in + e), (side * ai, r_in + e)]
        L.path("indices", poly(along(deg, outer)), shade(INDICES, k))
        mo, mi = (ao + so) / 2, (ai + si) / 2
        inner = [(side * mo, r_out - e), (side * so, r_out - e), (side * si, r_in + e), (side * mi, r_in + e)]
        L.path("indices", poly(along(deg, inner)), shade(INDICES, min(1.0, k + 0.12)))
    L.stage = L.LUME
    L.path("lume", poly(along(deg, [(-so + 0.4, r_out - 1.6), (so - 0.4, r_out - 1.6), (si - 0.4, r_in + 1.6), (-si + 0.4, r_in + 1.6)])),
           shade(LUME, 0.97))
    L.stage = L.LUME_LIGHT
    L.path("fixed", poly(along(deg, [(-so + 0.4, r_out - 1.6), (-so * 0.15, r_out - 1.6), (-si * 0.15, r_in + 1.6), (-si + 0.4, r_in + 1.6)])),
           "#14000000" if light_of(tx, ty) > 0.74 else "#1FFFFFFF")


def recess9():
    """The minute counter's sunken field: inside its ring, left of the dial's raised middle."""
    qx, qy = Q9
    r = RING9[0]
    top = (PLATEAU_X, qy - math.sqrt(r * r - (PLATEAU_X - qx) ** 2))
    px, py = P9
    dy = math.sqrt(P9_BOSS ** 2 - (PLATEAU_X - px) ** 2)
    a0 = clock_deg(PLATEAU_X - px, -dy)
    boss = arc(P9_BOSS, a0, 135.0, 5.0, px, py)
    start = boss[-1]
    bottom = ray_circle(start, DIAG_DIR, Q9, r)
    edge = [top, (PLATEAU_X, py - dy)] + boss + [bottom]
    a_bot = clock_deg(bottom[0] - qx, bottom[1] - qy)
    a_top = clock_deg(top[0] - qx, top[1] - qy) + 360
    rim = arc(r, a_bot, a_top, 3.0, qx, qy)
    return edge, edge + rim[1:-1]


def ray_circle(p, d, c, r):
    """Where the ray from p along d leaves the circle (c, r)."""
    dl = math.hypot(*d)
    dx, dy = d[0] / dl, d[1] / dl
    ox, oy = p[0] - c[0], p[1] - c[1]
    b = ox * dx + oy * dy
    s = -b + math.sqrt(b * b - (ox * ox + oy * oy - r * r))
    return p[0] + s * dx, p[1] + s * dy


def inside(pt, polygon):
    x, y = pt
    hit = False
    for (x0, y0), (x1, y1) in zip(polygon, polygon[1:] + polygon[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def grooves(radii, cx, cy, keep=None, step=4.0):
    """Concentric circles round (cx, cy), only where keep(pt) holds."""
    paths = []
    for r in radii:
        if keep is None:
            paths.append(circle(r, cx, cy))
            continue
        n = max(24, int(360 / step * min(1.0, r / 40 + 0.3)))
        pts = [polar(r, 360 * i / n, cx, cy) for i in range(n + 1)]
        if keep is None:
            paths.append(circle(r, cx, cy))
            continue
        run = []
        for p in pts:
            if keep(p):
                run.append(p)
            else:
                if len(run) > 1:
                    paths.append(line(run))
                run = []
        if len(run) > 1:
            paths.append(line(run))
    return " ".join(paths)


def draw_subhand(L, deg, cx, cy, length, tail):
    right = [(0, -tail), (4.0, -tail + 1.0), (3.9, 0), (3.0, length - 8), (0, length)]
    full = right + [(-x, y) for x, y in reversed(right)]
    L.stage = L.SUBDIALS_LIGHT
    L.path("fixed", poly([(x + 0.9, y + 1.4) for x, y in along(deg, full, cx, cy)]), "#4D000000")
    L.stage = L.HANDS
    L.path("hands", poly(along(deg, full, cx, cy)), shade(HAND, 0.8))
    L.path("hands", poly(along(deg, [(0, -tail)] + right[1:], cx, cy)), shade(HAND, 0.56))
    L.path("hands", circle(5.0, cx, cy), shade(HAND, 0.82))
    L.path("hands", circle(1.8, cx, cy), shade(HAND, 0.5))


def subdial_round(L, centre, labels, ring_ticks, inner_bars, r_num, num_h):
    cx, cy, r_in, r_out = centre
    L.stage = L.DIAL_LIGHT
    L.path("fixed", circle(r_out + 1.6, cx, cy), "#3D000000")
    L.stage = L.RINGS
    L.path("rings", circle(r_out, cx, cy), shade(RINGS, 0.6))
    L.path("rings", circle(r_out - 0.8, cx, cy), shade(RINGS, 0.84))
    L.path("rings", grooves([r_in + 1.2 + i * 1.6 for i in range(int((r_out - r_in - 2) / 1.6))], cx, cy),
           stroke=shade(RINGS, 0.64), stroke_w=f(0.45 * K))
    # The ring is lit on its upper left and lower right like a cone.
    L.stage = L.RINGS_LIGHT
    for i in range(1, 10):
        L.path("fixed", band(r_out - 0.8, r_in, 300 - i * 5, 300 + i * 5, cx, cy), "#0CFFFFFF")
        L.path("fixed", band(r_out - 0.8, r_in, 120 - i * 4, 120 + i * 4, cx, cy), "#08FFFFFF")
        L.path("fixed", band(r_out - 0.8, r_in, 210 - i * 4, 210 + i * 4, cx, cy), "#08000000")
    L.stage = L.SUBDIALS
    L.path("subdial", circle(r_in, cx, cy), shade(SUBDIAL, 0.86))
    L.path("subdial", circle(r_in - 0.9, cx, cy), shade(SUBDIAL, 0.97))
    L.path("subdial", grooves([3.5 + i * 2.6 for i in range(int((r_in - 4.5) / 2.6))], cx, cy),
           stroke=shade(SUBDIAL, 0.83), stroke_w=f(0.5 * K))
    L.stage = L.SUBDIALS_LIGHT
    L.path("fixed", band(r_in, r_in - 3, 0, 360, cx, cy), "#14000000")
    L.stage = L.PRINT
    L.path("dial_print", " ".join(ring_ticks), PRINT)
    L.path("dial_print", " ".join(inner_bars), PRINT)
    digits = SquareDigits(num_h * K, width=0.98, stroke=0.18, corner=0.24, gap=0.16)
    L.path("dial_print", " ".join(digits.path(s, *u(*polar(r_num, deg, cx, cy)), 0) for s, deg in labels),
           stroke=PRINT, stroke_w=digits.stroke_width())


def subdials(L):
    # 24 hours at 3.
    cx, cy, r_in, r_out = SUB3
    ticks = [bar(a, 70.0, 82.0, 2.0, cx, cy) for a in range(0, 360, 30)]
    bars = [bar(a, 50.0, 57.5, 2.0, cx, cy) for a in range(30, 360, 60)]
    labels = [("24", 0), ("04", 60), ("08", 120), ("12", 180), ("16", 240), ("20", 300)]
    subdial_round(L, SUB3, labels, ticks, bars, 40.0, 10.0)

    # 60 seconds at 6, with its dark arc over the first quarter.
    cx, cy, r_in, r_out = SUB6
    ticks = [bar(a, 69.5, 81.5, 2.3, cx, cy) if a % 30 == 0 else bar(a, 71.5, 79.5, 0.9, cx, cy) for a in range(0, 360, 6)]
    bars = [bar(a, 51.0, 62.5, 2.2, cx, cy) for a in (150, 210, 270, 330)] + [bar(30, 51.0, 57.0, 2.2, cx, cy)]
    labels = [("60", 0), ("10", 60), ("20", 120), ("30", 180), ("40", 240), ("50", 300)]
    subdial_round(L, SUB6, labels, ticks, bars, 46.5, 10.5)
    L.stage = L.SUBDIALS_LIGHT
    L.path("fixed", band(62.2, 58.6, 0.0, 90.0, cx, cy) + " " + bar(90, 51.0, 62.2, 2.4, cx, cy), "#CC4E5559")
    L.path("fixed", " ".join(bar(a, 58.2, 62.6, 1.3, cx, cy) for a in (30, 60)), "#E6F4F2EC")

    # The minute counter at 10: its ring, cut short at the top and along the dial's raised middle below.
    qx, qy = Q9
    r_in, r_out = RING9
    edge, field = recess9()
    top_out = (PLATEAU_X + 3, qy - math.sqrt(r_out ** 2 - (PLATEAU_X + 3 - qx) ** 2))
    top_in = (PLATEAU_X + 3, qy - math.sqrt(r_in ** 2 - (PLATEAU_X + 3 - qx) ** 2))
    bot_in = ray_circle(edge[-2], DIAG_DIR, Q9, r_in)
    bot_out = ray_circle(edge[-2], DIAG_DIR, Q9, r_out)
    a_bi, a_bo = (clock_deg(p[0] - qx, p[1] - qy) for p in (bot_in, bot_out))
    a_ti, a_to = (clock_deg(p[0] - qx, p[1] - qy) + 360 for p in (top_in, top_out))
    sector = arc(r_out, a_bo, a_to, 3.0, qx, qy) + arc(r_in, a_ti, a_bi, 3.0, qx, qy)
    L.stage = L.DIAL_LIGHT
    L.path("fixed", poly([(x + 1.2, y + 1.6) for x, y in sector]), "#3D000000")
    L.stage = L.RINGS
    L.path("rings", poly(sector), shade(RINGS, 0.84))
    keep_ring = lambda p: inside(p, sector)                    # noqa: E731
    L.path("rings", grooves([r_in + 1.2 + i * 1.6 for i in range(int((r_out - r_in - 2) / 1.6))], qx, qy, keep_ring, 3.0),
           stroke=shade(RINGS, 0.64), stroke_w=f(0.45 * K))
    L.stage = L.RINGS_LIGHT
    for i in range(1, 9):
        L.path("fixed", band(r_out, r_in, 300 - i * 5, 300 + i * 5, qx, qy), "#0CFFFFFF")
        L.path("fixed", band(r_out, r_in, max(a_bi, a_bo) + 1, 205 + i * 3, qx, qy), "#08000000")
    L.stage = L.SUBDIALS
    L.path("subdial", poly(field), shade(SUBDIAL, 0.97))
    keep = lambda p: inside(p, field)                          # noqa: E731
    radii = [3.5 + i * 2.6 for i in range(int(88 / 2.6))]
    for part in (radii[:len(radii) // 2], radii[len(radii) // 2:]):      # two paths, each under aapt's limit
        L.path("subdial", grooves(part, *P9, keep, 3.0), stroke=shade(SUBDIAL, 0.83), stroke_w=f(0.5 * K))
    # The raised middle's wall: lit along its edge, with a shadow at its foot.
    L.stage = L.SUBDIALS_LIGHT
    L.path("fixed", line(edge), stroke="#26000000", stroke_w=f(3.4 * K))
    L.path("fixed", line([(x + 1.6, y + 0.4) for x, y in edge]), stroke="#E6FFFFFF", stroke_w=f(2.4 * K))
    # Minute ticks, from the zero round to 10, radial from the hand's pivot across the ring.
    L.stage = L.PRINT
    ticks = []
    for i in range(11):
        deg = ZERO9 + STEP9 * i
        a = math.radians(deg)
        d = (math.sin(a), -math.cos(a))
        p0 = ray_circle(P9, d, Q9, r_in + 1.2)
        p1 = ray_circle(P9, d, Q9, r_in + 15.5)
        hw = 1.3
        ticks.append(poly([(p0[0] - d[1] * hw, p0[1] + d[0] * hw), (p1[0] - d[1] * hw, p1[1] + d[0] * hw),
                           (p1[0] + d[1] * hw, p1[1] - d[0] * hw), (p0[0] + d[1] * hw, p0[1] - d[0] * hw)]))
    L.path("dial_print", " ".join(ticks), PRINT)
    digits = SquareDigits(10.5 * K, width=0.98, stroke=0.18, corner=0.24, gap=0.16)
    nums = [digits.path("5", *u(*polar(45.0, ZERO9 + 5 * STEP9, *P9)), 0),
            digits.path("10", *u(*polar(55.0, ZERO9 + 10 * STEP9, *P9)), 0)]
    L.path("dial_print", " ".join(nums), stroke=PRINT, stroke_w=digits.stroke_width())
    bx, by = polar(52.5, ZERO9, *P9)
    box = along(ZERO9 - 270, [(-4.6, -4.6), (4.6, -4.6), (4.6, 4.6), (-4.6, 4.6)], bx, by)
    L.path("dial_print", poly(box), stroke=PRINT, stroke_w=f(1.8 * K))

    # The chronograph hands at rest at zero.
    draw_subhand(L, 0, SUB6[0], SUB6[1], 51.0, 20.0)
    draw_subhand(L, ZERO9, P9[0], P9[1], 50.0, 19.0)


def date_window(L):
    cx, cy = polar(DATE_R, DATE_DEG)
    turn = DATE_TURN

    def box(w, h, dx=0.0, dy=0.0):
        a = math.radians(turn)
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        return [(cx + dx + x * math.cos(a) - y * math.sin(a), cy + dy + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
    fw, fh = DATE_FRAME
    ow, oh = DATE_OPEN
    L.stage = L.DIAL_LIGHT
    L.path("fixed", poly(box(fw, fh, 1.0, 1.6)), "#33000000")
    L.stage = L.WINDOW
    L.path("dial", poly(box(fw, fh)), shade(DIAL, 0.8))
    # A bevel: four sloping sides, lit from the upper left.
    outer, inner = box(fw - 1.2, fh - 1.2), box(ow + 2.0, oh + 2.0)
    for i in range(4):
        side = [outer[i], outer[(i + 1) % 4], inner[(i + 1) % 4], inner[i]]
        mx, my = (side[0][0] + side[1][0]) / 2 - cx, (side[0][1] + side[1][1]) / 2 - cy
        ml = math.hypot(mx, my)
        L.path("dial", poly(side), shade(DIAL, light_of(mx / ml, my / ml, 0.82, 0.16)))
    L.stage = L.APERTURE
    L.path("fixed", poly(box(ow + 2.0, oh + 2.0)), "#FF6E6C68")
    L.path("fixed", poly(box(ow, oh)), APERTURE)


def dial(L):
    # The insert's inner slope down to the glass, lighter than its top as it reflects the dial, a dark line
    # where the two meet, and the glass's bright edge.
    L.stage = L.BEZEL_LIGHT
    fixed_band(L, R_INSERT_IN + 0.6, R_INSERT_IN - 0.8, 0, 360, 0.35)
    fixed_band(L, R_INSERT_IN - 0.8, R_CHAMFER, 0, 360, 0.36, "FFFFFF")
    fixed_band(L, R_INSERT_IN - 5, R_CHAMFER, 0, 360, 0.2, "FFFFFF")
    fixed_band(L, R_INSERT_IN - 10, R_CHAMFER, 0, 360, 0.2, "FFFFFF")
    for i in range(1, 9):
        fixed_band(L, R_INSERT_IN - 0.8, R_CHAMFER, 120 - i * 8, 120 + i * 8, 0.03, "FFFFFF")
    L.stage = L.DIAL
    L.path("dial", circle(R_CHAMFER), shade(DIAL, 0.5))
    L.path("dial", circle(R_CHAMFER - 0.6), shade(DIAL, 0.97))
    L.path("dial", circle(R_TRACK_OUT), shade(DIAL, 0.86))
    L.path("dial", circle(R_STEP + 1.2), shade(DIAL, 0.98))
    L.path("dial", circle(R_STEP), shade(DIAL, 0.74))
    L.path("dial", circle(R_STEP - 0.8), shade(DIAL, 0.94))
    # Fine rings on the outer dial, and a sunray: light in a broad band from the upper right to the lower
    # left, with faint radial lines everywhere.
    L.path("dial", grooves([150 + i * 3.0 for i in range(32)], 0, 0, step=2.0), stroke=shade(DIAL, 0.9), stroke_w=f(0.4 * K))
    L.stage = L.DIAL_LIGHT
    rays = [poly([(0, 0), polar(R_STEP - 1, a), polar(R_STEP - 1, a + 1.0)]) for a in range(0, 360, 2)]
    L.path("fixed", " ".join(rays), "#07000000")
    for axis in (60, 240):
        for w in range(6, 61, 6):
            L.path("fixed", poly([(0, 0)] + arc(R_STEP - 1, axis - w, axis + w)), "#06FFFFFF")
    for axis in (150, 330):
        for w in range(8, 49, 8):
            L.path("fixed", poly([(0, 0)] + arc(R_STEP - 1, axis - w, axis + w)), "#05000000")

    # Minute track: ticks, and an open box every five minutes.
    L.stage = L.PRINT
    L.path("dial_print", " ".join(bar(m * 6, *TICK, 2.2) for m in range(60) if m % 5), PRINT)
    r, w, h = BOXES
    boxes = [poly(along(m * 6, [(-w / 2, r - h / 2), (w / 2, r - h / 2), (w / 2, r + h / 2), (-w / 2, r + h / 2)]))
             for m in range(0, 60, 5)]
    L.path("dial_print", " ".join(boxes), stroke=PRINT, stroke_w=f(1.5 * K))
    L.stage = L.DIAL_LIGHT
    L.path("fixed", " ".join(poly(along(m * 6, [(-w / 2 + 1, r - h / 2 + 1), (w / 2 - 1, r - h / 2 + 1), (w / 2 - 1, r + h / 2 - 1),
                                                 (-w / 2 + 1, r + h / 2 - 1)])) for m in range(0, 60, 5)), "#40FFFFFF")

    subdials(L)
    date_window(L)
    for spec in INDEX:
        index(L, *spec)


# --- Hands ---------------------------------------------------------------------------------------------

def rel(points):
    return poly([(x, -y) for x, y in points])


def both(right):
    return rel(right + [(-x, y) for x, y in reversed(right)])


def sword(extent, right, lume, boss):
    """A rose hand with a white inlay, its right half in shade; right and lume run from tail to tip."""
    h = dialkit.Hand(DEFAULTS, extent * K)
    h.path("hands", both([(x + 0.6, y) for x, y in right]), shade(HAND, 0.45))
    h.path("hands", both(right), HAND)
    h.path("hands", rel([(0, right[0][1])] + right + [(0, right[-1][1])]), shade(HAND, 0.7))
    h.path("hands", both([(x + 0.9, y + (-0.9 if i == 0 else 0.9)) for i, (x, y) in enumerate(lume)]), shade(HAND, 0.42))
    h.path("lume", both(lume), LUME)
    h.path("lume", rel([(0, lume[0][1])] + lume + [(0, lume[-1][1])]), shade(LUME, 0.9))
    h.path("hands", circle(boss), shade(HAND, 0.8))
    h.path("hands", circle(boss - 1.6), HAND)
    return h


def hour_hand():
    return sword(130, [(0, -56), (11.5, -52), (13.5, -42), (12.0, -10), (12.6, 12), (10.0, 104), (7.4, 110), (0, 129)],
                 [(9.8, 24), (7.4, 101)], 10.5)


def minute_hand():
    return sword(214, [(0, -66), (10.5, -62), (12.4, -52), (11.0, -10), (10.8, 12), (7.6, 182), (5.6, 189), (0, 213)],
                 [(8.6, 24), (5.6, 179)], 9.0)


def seconds_hand():
    """A thin rose needle with a long counterweight."""
    h = dialkit.Hand(DEFAULTS, 226 * K)
    h.path("seconds", both([(2.0, 0), (1.3, 150), (0.65, 224)]), SECONDS)
    h.path("seconds", rel([(0, 0), (2.0, 0), (1.3, 150), (0.65, 224), (0, 224)]), shade(SECONDS, 0.72))
    tail = [(0, -73), (3.2, -73), (6.4, -67), (5.4, -12), (2.4, -6)]
    h.path("seconds", both(tail), shade(SECONDS, 0.9))
    h.path("seconds", rel(tail), shade(SECONDS, 0.62))
    return h


CAP_EXTENT = 7.5


def cap():
    h = dialkit.Hand(DEFAULTS, CAP_EXTENT)
    h.path("seconds", circle(6.6), shade(SECONDS, 0.6))
    h.path("seconds", circle(5.8), SECONDS)
    h.path("seconds", circle(2.2), shade(SECONDS, 0.55))
    return h


SUB_EXTENT = 52.0


def sub24_shapes(deg=0.0, cx=0.0, cy=0.0):
    """The 24-hour hand at 3 as (path, colour), turned deg round its pivot at (cx, cy)."""
    right = [(0, -20), (4.0, -19), (3.9, 0), (3.0, 42), (0, 50)]
    full = right + [(-x, y) for x, y in reversed(right)]
    return [(poly(along(deg, [(x + 0.5, y) for x, y in full], cx, cy)), shade(HAND, 0.45)),
            (poly(along(deg, full, cx, cy)), shade(HAND, 0.8)),
            (poly(along(deg, right, cx, cy)), shade(HAND, 0.56)),
            (circle(5.0, cx, cy), shade(HAND, 0.82)),
            (circle(1.8, cx, cy), shade(HAND, 0.5))]


def sub24_hand():
    """The 24-hour hand, drawn round its own pivot at the centre of its square."""
    h = dialkit.Hand(DEFAULTS, SUB_EXTENT * K)
    for d, colour in sub24_shapes():
        h.path("hands", d, colour)
    return h


def hand_parts():
    hour, minute, second = hour_hand(), minute_hand(), seconds_hand()
    return [("hour", hour, "hands"), ("hour", hour, "lume"), ("minute", minute, "hands"), ("minute", minute, "lume"),
            ("second", second, "seconds")]


# --- Output ----------------------------------------------------------------------------------------------

PREVIEW = {"hour": 304.3, "minute": 51.6, "second": 216.0, "sub24": 152.0, "date": "8"}


def date_path(text):
    """The date's digits turned with the disc (preview only; the app and the website draw their own)."""
    n = dialkit.Numerals(os.path.join(FONTS, "michroma.ttf"), DATE_CAP * K, ref="H")
    k = n.height / (n.y_max - n.y_min)
    names = [n.cmap[ord(c)] for c in text]
    width = sum(n.glyphs[g].width for g in names) * k
    squeeze = min(DATE_SQUEEZE, DATE_OPEN[0] * K * 0.94 / width)
    cx, cy = u(*polar(DATE_R, DATE_DEG))
    pen = SVGPathPen(n.glyphs, ntos=f)
    pos = -width * squeeze / 2
    for g in names:
        t = (Transform().translate(cx, cy).rotate(math.radians(DATE_TURN)).translate(pos, DATE_CAP * K / 2)
             .scale(k * squeeze, -k))
        n.glyphs[g].draw(TransformPen(pen, t))
        pos += n.glyphs[g].width * k * squeeze
    return pen.getCommands()


def preview_body(layers, parts, cap_body):
    """The whole face at 10:08:36 on the 8th, in the default colours, for the widget picker."""
    body = "".join(r[2] for r in layers.runs)
    texts = [text_path(font, s, x, y, cap, anchor=anchor) for _, s, font, cap, x, y, anchor, _ in TEXT if s]
    texts.append(arc_text_path(ARC[2], ARC[1], Q9, ARC[4], ARC[5], ARC[3]))
    body += dialkit.path_xml(" ".join(texts), PRINT)
    body += dialkit.path_xml(date_path(PREVIEW["date"]), DATE_INK)
    body += "".join(dialkit.path_xml(d, colour) for d, colour in sub24_shapes(PREVIEW["sub24"], *SUB3[:2]))
    angles = {"hour": PREVIEW["hour"], "minute": PREVIEW["minute"], "second": PREVIEW["second"]}
    for part, h, section in parts:
        body += (f'    <group android:rotation="{angles[part]}" android:pivotX="{f(C)}" android:pivotY="{f(C)}">\n'
                 + h.parts[section][1] + "    </group>\n")
    return body + cap_body


def web_text(font, cap, y):
    """Size and position for the website, whose SVG text is centred on the font's ascent and descent."""
    tt = dialkit.Numerals(os.path.join(FONTS, font + ".ttf"), 1, ref="H")
    upm, hhea = tt.font["head"].unitsPerEm, tt.font["hhea"]
    size = cap * K * upm / (tt.y_max - tt.y_min)
    return {"y": round(C + (y + cap / 2) * K - (hhea.ascent + hhea.descent) / 2 / upm * size, 2), "size": round(size, 2),
            "font": WEB_FONTS[font]}


def web(layers, parts, cap_grey, sub_grey):
    strings = {}
    with open(os.path.join(RES, "values", "strings.xml")) as fh:
        for row in fh:
            if '<string name="color_' in row:
                strings[row.split('"')[1]] = row.split(">", 1)[1].split("<")[0]
    hands = {}
    for part, h, section in parts:
        hands[part] = hands.get(part, "") + svg(h.parts[section][0], section)
    qx, qy = u(*Q9)
    # The arc for MINUTE runs from left to right along the bottom (anticlockwise on the page), at the
    # letters' baseline, half the cap height further out than their middle.
    rb = (ARC[4] + ARC[3] / 2) * K
    a0, a1 = math.radians(ARC[5] + 30), math.radians(ARC[5] - 30)
    p0 = (qx + rb * math.sin(a0), qy - rb * math.cos(a0))
    p1 = (qx + rb * math.sin(a1), qy - rb * math.cos(a1))
    arc_d = f"M{f(p0[0])},{f(p0[1])} A{f(rb)},{f(rb)} 0 0,0 {f(p1[0])},{f(p1[1])}"
    font = ARC[2]
    tt = dialkit.Numerals(os.path.join(FONTS, font + ".ttf"), 1, ref="H")
    dx, dy = u(*polar(DATE_R, DATE_DEG))
    sx, sy = u(*SUB3[:2])
    return {"sections": [{"key": k, "label": strings[LABELS[k]].replace(" and ", " & "), "defaultColor": "#" + v[3:].lower()}
                         for k, v in DEFAULTS.items()],
            "viewBox": " ".join(map(f, BOX)),
            "dial": "".join(svg(grey, section if section != "fixed" else False) for section, grey, _ in layers.runs),
            "hands": {**hands, "cap": svg(cap_grey, "seconds")},
            "sub24": {"x": round(sx - C, 2), "y": round(sy - C, 2), "hand": svg(sub_grey, "hands")},
            "texts": [{"key": key, "x": round(C + x * K, 2), "anchor": anchor, "maxW": round(w * K, 2), **web_text(fnt, cap, y)}
                      for key, _, fnt, cap, x, y, anchor, w in TEXT]
            + [{"key": ARC[0], "arc": arc_d, "maxW": round(math.radians(ARC_SPAN) * rb, 2),
                "size": round(ARC[3] * K * tt.font["head"].unitsPerEm / (tt.y_max - tt.y_min), 2),
                "font": WEB_FONTS[font]}],
            "window": [{"role": "window-date", "x": round(dx, 2), "y": round(dy, 2), "rotate": DATE_TURN,
                        **{k: v for k, v in web_text("michroma", DATE_CAP, 0).items() if k != "y"},
                        "dy": round(web_text("michroma", DATE_CAP, 0)["y"] - C, 2), "squeeze": DATE_SQUEEZE,
                        "maxW": round(DATE_OPEN[0] * K * 0.94, 2), "fill": "#" + DATE_INK[3:]}]}


def java_geometry(path):
    def units(v):
        return f"{v * K:.2f}f"
    dx, dy = polar(DATE_R, DATE_DEG)
    brand, wr, left6, right6 = TEXT

    def line_java(view_id, spec, slot, align):
        _, _, font, cap, x, y, anchor, w = spec
        left = {"middle": x - w / 2, "end": x - w, "start": x}[anchor]
        return (f"            new FaceText.Line(R.id.{view_id}, R.font.{font}, DialTexts.{slot},\n"
                f"                    {units(left)}, {units(w)}, {units(y)}, {units(cap)}, Paint.Align.{align}),")
    rows = [
        "package io.github.rijumone.wristless;", "",
        "import android.graphics.Paint;", "",
        f"/** Generated by {TOOL}: do not edit. Where Chrono's text, date and 24-hour hand go, in units round the",
        " * pivot (y down), and the size of the square the face fills. */",
        "final class ChronoGeometry {", "",
        f"    static final float VIEW = {VIEW:.1f}f;",
        f"    /** The spans of the seconds cap's and the 24-hour hand's squares. */",
        f"    static final float CAP_UNITS = {2 * CAP_EXTENT:.2f}f;",
        f"    static final float SUB24_UNITS = {2 * SUB_EXTENT * K:.2f}f;",
        f"    static final float SUB24_X = {units(SUB3[0])};",
        f"    static final float SUB24_Y = {units(SUB3[1])};", "",
        "    /** The date window: its centre, its turn, the opening (along and across) and the digits' cap height. */",
        f"    static final float DATE_X = {units(dx)};",
        f"    static final float DATE_Y = {units(dy)};",
        f"    static final float DATE_TURN = {DATE_TURN:.1f}f;",
        f"    static final float DATE_W = {units(DATE_OPEN[0])};",
        f"    static final float DATE_H = {units(DATE_OPEN[1])};",
        f"    static final float DATE_CAP = {units(DATE_CAP)};",
        f"    static final float DATE_SQUEEZE = {DATE_SQUEEZE}f;",
        f"    static final int DATE_INK = 0x{DATE_INK[1:]};", "",
        "    /** The text on the minute counter's ring: the ring's centre, the radius of the letters' middle,",
        "     * the middle's angle (clockwise from 12), the most degrees it may fill and the cap height. */",
        f"    static final float ARC_X = {units(Q9[0])};",
        f"    static final float ARC_Y = {units(Q9[1])};",
        f"    static final float ARC_R = {units(ARC[4])};",
        f"    static final float ARC_DEG = {ARC[5]:.1f}f;",
        f"    static final float ARC_SPAN = {ARC_SPAN:.1f}f;",
        f"    static final float ARC_CAP = {units(ARC[3])};", "",
        "    static final FaceText.Line[] LINES = {",
        line_java("text_brand", brand, "CHRONO_BRAND", "CENTER"),
        line_java("text_wr", wr, "CHRONO_WR", "CENTER"),
        line_java("text_left6", left6, "CHRONO_LEFT6", "RIGHT"),
        line_java("text_right6", right6, "CHRONO_RIGHT6", "LEFT"),
        "    };", "",
        "    private ChronoGeometry() {", "    }", "}", ""]
    with open(path, "w") as fh:
        fh.write("\n".join(rows))


def write(name, body, **kwargs):
    with open(os.path.join(OUT, name + ".xml"), "w") as fh:
        fh.write(dialkit.vector(body, SIZE_DP, VIEW, tool=TOOL, **kwargs))


def main():
    staged = Staged()
    case(staged)
    bezel(staged)
    dial(staged)
    layers = dialkit.Layers(DEFAULTS)
    staged.replay(layers)
    names = layers.write(OUT, "chrono_dial", SIZE_DP, TOOL, viewport=VIEW, box=BOX)
    dialkit.remove_stale(OUT, "chrono_dial", {n for n, _ in names})
    os.remove(os.path.join(OUT, "chrono_dial_full.xml"))   # the picker shows chrono_preview instead
    longest = max(len(p) for _, grey, _ in layers.runs for p in grey.split('android:pathData="')[1:])

    parts, hp = [], hand_parts()
    for part, h, section in hp:
        name = f"chrono_{part}_{section}"
        write(name, h.parts[section][0], extent=h.extent)
        parts.append((part, name, section))
    cap_grey, cap_real = cap().parts["seconds"]
    write("chrono_cap", cap_grey, extent=CAP_EXTENT)
    sub = sub24_hand()
    sub_grey = sub.parts["hands"][0]
    write("chrono_sub24", sub_grey, extent=sub.extent)
    preview = preview_body(layers, hp, cap_real)
    write("chrono_preview", preview, box=BOX)
    with open(os.path.join(RES, "layout", "chrono_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "ChronoArt.java"), "ChronoArt", TOOL, names, parts, DEFAULTS, LABELS)
    java_geometry(os.path.join(JAVA, "ChronoGeometry.java"))
    dialkit.write_web_face(DOCS_DATA, "chrono", web(layers, hp, cap_grey, sub_grey))
    if "--svg" in sys.argv:
        with open(sys.argv[sys.argv.index("--svg") + 1], "w") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(f, BOX))}" width="928" height="928">'
                     f'{svg(preview)}</svg>\n')
    print("wrote", len(names), "dial layers and", len(parts), "hand parts; longest path", longest)


if __name__ == "__main__":
    main()
