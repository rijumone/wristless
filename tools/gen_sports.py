#!/usr/bin/env python3
"""Generate the vector drawables for the "5 Sports" face.

A classic, unbranded automatic GMT sports watch: coin-edge bezel with a two-colour 24-hour insert,
a 24-hour inner ring, a sunburst dial with framed lume dots, triangle at 12 and batons at 6 and 9,
a cushion date window at 3, lume hands, a black-tailed seconds hand and an arrow-tipped GMT hand,
and a big fluted crown at 4 between its guards.

Geometry is measured from a reference photo, in units that put the dial's centre at (200, 200) and
the case's edge at 193. The crown sticks out further, so every drawable shows HALF units either side
of the centre, which keeps the dial in the middle. The dial is split into colour layers and the hands into colour parts (see
dialkit.py), so the app can recolour each section. The GMT hand turns once a day, which an
AnalogClock can't do, so it is drawn by the app (SportsFace.java) at its angle, as are the dial
text and the date. It also writes the face's line of docs/watches-data.js. Run from the repo root:

    python3 tools/gen_sports.py [--svg preview.svg]
"""
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dialkit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "app", "src", "main", "res")
OUT = os.path.join(RES, "drawable")
JAVA = os.path.join(HERE, "..", "app", "src", "main", "java", "io", "github", "rijumone", "wristless")
TOOL = "tools/gen_sports.py"
APP_FONTS = os.path.join(RES, "font")
SIZE_DP = 600  # large intrinsic size: AnalogClock only scales down, never up
C = 200.0
HALF = 220.0   # what the drawables show either side of the centre (SportsFace.VIEWPORT is twice this)
BOX = (C - HALF, C - HALF, 2 * HALF, 2 * HALF)
f = dialkit.f

# Default colours, sampled from the photo.
STEEL = "#FFBABBBD"
STEEL_DARK = "#FF7E8083"
BEZEL = "#FF17191B"        # upper half of the insert, 18 to 6 through 24
BEZEL_LOWER = "#FF274D38"  # lower half
PRINT = "#FFEFEFEA"
DIAL = "#FF2E4447"         # the sunburst's lit side; it darkens towards the lower right
DIAL_SHADE = 0.5           # how much darker its far side is
DEEPEN = (0.54, 0.58, 0.69)  # the inner ring: the dial colour times these (AnalogFace.DEEPEN)
LUME = "#FFCFCDBE"
FRAME = "#FFC3C5C8"        # applied steel around the lume
FRAME_DARK = "#FF6C6F73"
HAND = "#FFC9CBCE"
HAND_DARK = "#FF8E9196"
GOLD = "#FFBBA46C"
GOLD_DARK = "#FF8C7542"
SILVER = "#FFDADBDD"
BLACK = "#FF1C1D1F"        # the seconds hand's tail and cap
APERTURE = "#FFF0F0EC"


def scale(colour, factors):
    ch = [round(int(colour[i:i + 2], 16) * k) for i, k in zip((3, 5, 7), factors)]
    return "#FF" + "".join(f"{c:02X}" for c in ch)


def darken(colour, amount):
    return scale(colour, (1 - amount,) * 3)


REHAUT = scale(DIAL, DEEPEN)

DEFAULTS = {
    "case": STEEL, "bezel": BEZEL, "bezel_lower": BEZEL_LOWER, "bezel_print": PRINT, "dial": DIAL,
    "dial-": REHAUT, "dial_print": PRINT, "indices": FRAME, "lume": LUME, "hands": HAND, "gmt": GOLD,
    "seconds": SILVER,
}
LABELS = {
    "case": "color_case", "bezel": "color_bezel_upper", "bezel_lower": "color_bezel_lower",
    "bezel_print": "color_bezel_print", "dial": "color_dial", "dial_print": "color_dial_print",
    "indices": "color_indices", "lume": "color_lume", "hands": "color_hands", "gmt": "color_gmt",
    "seconds": "color_accent",
}

# Radii (units from the centre), from the photo.
R_CASE = 192.0
R_COIN_OUT, R_COIN_IN = 186.0, 172.0   # coin-edge grip
R_INSERT_OUT, R_INSERT_IN = 170.5, 139.5
R_NUMERAL = 155.0
R_FLANGE_IN = 131.0                    # polished flange between the insert and the inner ring
R_DIAL = 118.0                         # the inner 24-hour ring runs from here to the flange
R_DOT = 102.0                          # lume dots

# Date window (keep in sync with SportsFace.java).
DATE_CX = 92.0
APERTURE_W, APERTURE_H = 37.0, 27.0


def pt(r, deg):
    """Point (absolute) at radius r, angle deg clockwise from 12."""
    a = math.radians(deg)
    return C + r * math.sin(a), C - r * math.cos(a)


def poly(points):
    """Polygon from centre-relative points (x right, y down)."""
    return "M" + " L".join(f"{f(C + x)},{f(C + y)}" for x, y in points) + " Z"


def circle(r, cx=0.0, cy=0.0):
    x, y = C + cx, C + cy
    return f"M{f(x - r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x + r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x - r)},{f(y)} Z"


def ring(r_out, r_in):
    """Use with fillType evenOdd."""
    return circle(r_out) + " " + circle(r_in)


def arc_band(r_out, r_in, a0, a1):
    """The part of a ring from a0 to a1 degrees, clockwise from 12."""
    steps = max(1, math.ceil((a1 - a0) / 90))
    out = [a0 + (a1 - a0) * i / steps for i in range(steps + 1)]
    x, y = pt(r_out, a0)
    d = f"M{f(x)},{f(y)}"
    for a in out[1:]:
        x, y = pt(r_out, a)
        d += f" A{f(r_out)},{f(r_out)} 0 0,1 {f(x)},{f(y)}"
    x, y = pt(r_in, a1)
    d += f" L{f(x)},{f(y)}"
    for a in reversed(out[:-1]):
        x, y = pt(r_in, a)
        d += f" A{f(r_in)},{f(r_in)} 0 0,0 {f(x)},{f(y)}"
    return d + " Z"


def along(deg, pts):
    """Points given as (across, out) along the ray at deg, to centre-relative (x, y-down)."""
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)
    px, py = math.cos(a), math.sin(a)
    return [(t * px + r * ux, t * py + r * uy) for t, r in pts]


def bar(deg, r_in, r_out, w_in, w_out=None):
    w_out = w_in if w_out is None else w_out
    return poly(along(deg, [(-w_in / 2, r_in), (-w_out / 2, r_out), (w_out / 2, r_out), (w_in / 2, r_in)]))


def rounded_rect(cx, cy, w, h, r):
    x0, x1, y0, y1 = C + cx - w / 2, C + cx + w / 2, C + cy - h / 2, C + cy + h / 2
    return (f"M{f(x0 + r)},{f(y0)} L{f(x1 - r)},{f(y0)} A{f(r)},{f(r)} 0 0,1 {f(x1)},{f(y0 + r)} "
            f"L{f(x1)},{f(y1 - r)} A{f(r)},{f(r)} 0 0,1 {f(x1 - r)},{f(y1)} L{f(x0 + r)},{f(y1)} "
            f"A{f(r)},{f(r)} 0 0,1 {f(x0)},{f(y1 - r)} L{f(x0)},{f(y0 + r)} A{f(r)},{f(r)} 0 0,1 {f(x0 + r)},{f(y0)} Z")


def capsule(deg, r_in, r_out, w):
    """A pill along the ray at deg with round ends."""
    h = w / 2
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = along(deg, [(-h, r_in + h), (-h, r_out - h), (h, r_out - h), (h, r_in + h)])
    return (f"M{f(C + ax)},{f(C + ay)} L{f(C + bx)},{f(C + by)} A{f(h)},{f(h)} 0 0,1 {f(C + cx)},{f(C + cy)} "
            f"L{f(C + dx)},{f(C + dy)} A{f(h)},{f(h)} 0 0,1 {f(C + ax)},{f(C + ay)} Z")


class StrokeDigits:
    """The bezel's digits, drawn as strokes to match the photo: medium weight with flat ends, a round
    bowl on the 2, a closed 4 whose bar runs past the diagonal and the stem, stacked ovals for the 8.

    Glyphs are centre lines in a box one unit tall (y up); path() scales, rotates and places them.
    """

    S = 0.155           # stroke width, in digit heights
    GAP = 0.2           # space between digits
    H = S / 2

    def __init__(self, height):
        self.height = height
        h = self.H
        self.glyphs = {}   # digit -> (advance, [polyline])
        w = 0.64
        self.glyphs["0"] = (w, [self.ellipse(w / 2, 0.5, w / 2 - h, 0.5 - h, 0, 360)])
        self.glyphs["1"] = (0.26, [[(0.13, 0), (0.13, 1)]])   # a plain bar, with room either side
        w2 = 0.7
        r = w2 / 2 - h
        bowl = self.ellipse(w2 / 2, 1 - h - r, r, r, 165, -48)
        self.glyphs["2"] = (w2, [bowl + [(h + 0.02, h + 0.01)], [(0, h), (w2, h)]])
        w4 = 0.74
        stem = w4 * 0.7
        self.glyphs["4"] = (w4, [[(stem, 0), (stem, 1 - h)], [(0, 0.3), (w4, 0.3)],
                                 [(stem, 1 - h), (0.08, 0.3)]])
        r6 = w / 2 - h
        loop = self.ellipse(w / 2, h + r6 * 1.08, r6, r6 * 1.08, 0, 360)
        top = 0.74 * w
        tail = self.ellipse(top, h + r6 * 1.08, top - h, 1 - h - (h + r6 * 1.08), 180, 78)
        self.glyphs["6"] = (w, [loop, tail])
        ryb, ryt = 0.245, 0.19
        self.glyphs["8"] = (w, [self.ellipse(w / 2, h + ryb, w / 2 - h, ryb, 0, 360),
                                self.ellipse(w / 2, 1 - h - ryt, w / 2 - h - 0.035, ryt, 0, 360)])

    @staticmethod
    def ellipse(cx, cy, rx, ry, a0, a1, n=40):
        """Points from angle a0 to a1 (degrees, counter-clockwise from +x)."""
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    def path(self, text, x, y, deg):
        """Centre-line path data for text centred on (x, y) absolute, rotated deg clockwise."""
        k = self.height
        width = sum(self.glyphs[c][0] for c in text) + self.GAP * (len(text) - 1)
        a = math.radians(deg)
        cos, sin = math.cos(a), math.sin(a)
        d = []
        pos = -width / 2
        for c in text:
            adv, lines = self.glyphs[c]
            for line in lines:
                pts = []
                for gx, gy in line:
                    u, v = (pos + gx) * k, -(gy - 0.5) * k          # centred, y down
                    pts.append((x + u * cos - v * sin, y + u * sin + v * cos))
                closed = len(line) > 2 and math.dist(line[0], line[-1]) < 1e-6
                d.append("M" + " L".join(f"{f(px)},{f(py)}" for px, py in pts) + (" Z" if closed else ""))
            pos += adv + self.GAP
        return " ".join(d)

    def stroke_width(self):
        return f(self.S * self.height)


def lit(white, base):
    """A translucent white that lifts base to the colour white, for highlights over any tint."""
    lb, lw = dialkit._lum(base), dialkit._lum(white)
    alpha = max(0.0, min(1.0, (lw - lb) / (255 - lb)))
    return f"#{round(alpha * 255):02X}FFFFFF"


CROWN_DEG = 113.3


def crown(L):
    """The crown at 4, half sunk between two guards that flow out of the case."""
    def at(*pts):
        return poly(along(CROWN_DEG, pts))
    # The guards: the upper one sweeps out from 3 o'clock to a rounded tip, the lower one is shorter.
    upper = [(185, -62), (190.5, -32), (192.5, -10), (194, 4), (198, 17), (205, 29), (211.5, 39.5), (214.6, 45.5), (214.6, 49.5), (212, 53.5),
             (209, 54.6), (180, 42)]
    lower = [(158, 103), (183, 117), (182.4, 124), (178, 130), (170, 133.6), (158, 137), (146, 141.5), (133, 146), (118, 153.5), (112, 145), (140, 110)]
    L.path("case", poly(upper), "#FF85898D")
    L.path("case", poly([(184, -60), (189.2, -32), (191.2, -10), (192.6, 5), (196.6, 18), (203.6, 30), (210.2, 40.4), (213, 46), (213, 49),
                         (211, 52), (209, 52.8), (180, 40)]), "#FFB0B3B6")
    L.path("fixed", poly([(189.5, 8), (192.8, 6), (196.6, 18), (203.6, 30), (210.2, 40.4), (213, 46), (213, 49), (211, 52), (209, 52.8),
                          (199, 48.5)]), "#59FFFFFF")
    L.path("case", poly(lower), "#FF85898D")
    L.path("case", poly([(158, 104.5), (181.2, 117.6), (180.8, 123.4), (177, 128.6), (169.6, 132), (157.4, 135.4), (145.2, 140), (132, 144.6), (117, 152),
                         (112, 145), (140, 110)]), "#FFA3A6AA")
    L.path("fixed", poly([(160, 105.7), (181.2, 117.6), (180.8, 123.4), (177, 128.6), (169.6, 132), (157.4, 135.4), (152, 137.3)]), "#40FFFFFF")
    # The shade the crown sits in.
    L.path("case", at((-31, 182), (-31, 205), (31, 203), (31, 182)), "#FF3A3D40")
    # The smooth end, rounded at its rim, then the fluted grip.
    L.path("case", at((-25.5, 210), (-25, 219), (-21.5, 224), (-10, 225.6), (10, 225.6), (21.5, 224), (25, 219), (25.5, 210)), "#FF4C5053")
    L.path("case", at((-24.4, 210), (-23.8, 218.4), (-20.8, 222.8), (-10, 224.4), (10, 224.4), (20.8, 222.8), (23.8, 218.4), (24.4, 210)), "#FF9DA1A4")
    L.path("fixed", at((-23, 214), (-22.6, 217.6), (-10, 219.4), (10, 219.4), (12, 214)), "#A6FFFFFF")
    L.path("case", at((-29.8, 186), (-29.8, 211), (-27.6, 214.6), (27.6, 214.6), (29.8, 211), (29.8, 186)), "#FF35383B")
    # Flutes round a cylinder: closer together towards its edges.
    n = 11
    edges = [28.9 * math.sin(math.radians(-84 + 168 * i / n)) / math.sin(math.radians(84)) for i in range(n + 1)]
    light = [0.45, 0.72, 0.95, 1.0, 0.86, 0.74, 0.78, 0.9, 1.0, 0.7, 0.42]
    for (a, b), k in zip(zip(edges, edges[1:]), light):
        g = min(1.15, (b - a) * 0.24)
        L.path("case", at((a + g, 187), (a + g, 211.4), ((a + b) / 2, 213.6), (b - g, 211.4), (b - g, 187)), darken(STEEL, 1 - k))
        if k > 0.8:
            L.path("fixed", at((a + g, 188), (a + g, 211), (a + g + (b - a) * 0.3, 212), (a + g + (b - a) * 0.3, 188)), "#80FFFFFF")


def dial():
    L = dialkit.Layers(DEFAULTS)
    rnd = random.Random(5)

    # Case: a ring of steel around the bezel, and the crown over its edge.
    L.path("case", circle(R_CASE + 1.5), STEEL_DARK)
    L.path("case", circle(R_CASE), STEEL)
    crown(L)
    # Coin-edge bezel grip: scalloped teeth with a dark groove between each pair.
    L.path("case", circle(R_COIN_OUT + 0.6), "#FF5C5E61")
    L.path("case", circle(R_COIN_OUT), STEEL)
    teeth = 90
    L.path("case", " ".join(bar((i + 0.5) * 360 / teeth, R_COIN_IN + 3, R_COIN_OUT + 0.4, 1.4, 2.8) for i in range(teeth)), "#FF606265")
    L.path("fixed", " ".join(bar(i * 360 / teeth, R_COIN_IN + 4.5, R_COIN_OUT - 2, 1.2, 1.8) for i in range(teeth)), "#66FFFFFF")
    L.path("case", ring(R_COIN_IN + 1.5, R_INSERT_OUT), STEEL, "evenOdd")

    # Insert: upper half from 18 through 24 to 6, lower half from 6 through 12 to 18.
    L.path("case", circle(R_INSERT_OUT + 0.6), "#FF3A3C3F")
    L.path("bezel", arc_band(R_INSERT_OUT, R_INSERT_IN, -90, 90), BEZEL)
    L.path("bezel_lower", arc_band(R_INSERT_OUT, R_INSERT_IN, 90, 270), BEZEL_LOWER)

    # Insert print: even hours radially, dots at odd hours, inverted triangle at 24.
    numerals = StrokeDigits(20.0)
    L.path("bezel_print", " ".join(numerals.path(str(h), *pt(R_NUMERAL, h * 15), h * 15) for h in range(2, 24, 2)),
           stroke=PRINT, stroke_w=numerals.stroke_width())
    marks = [circle(2.1, *[v - C for v in pt(R_NUMERAL, h * 15)]) for h in range(1, 24, 2)]
    marks.append(poly([(-18.5, -168.5), (18.5, -168.5), (0, -148)]))
    L.path("bezel_print", " ".join(marks), PRINT)

    # Polished flange, shaded at its foot.
    L.path("case", circle(R_INSERT_IN), "#FFD3D4D6")
    L.path("case", circle(R_INSERT_IN - 1.2), STEEL)
    L.path("case", circle(R_FLANGE_IN + 2), "#FF8F9194")
    L.path("case", circle(R_FLANGE_IN + 0.6), "#FF404245")

    # Inner 24-hour ring: minute ticks, and the even hours at the five-minute marks.
    L.path("dial-", circle(R_FLANGE_IN), REHAUT)
    ticks = [bar(m * 6, R_DIAL + 2.5, R_FLANGE_IN - 1.5, 0.9) for m in range(60) if m % 5]
    small = StrokeDigits(7.0)
    L.path("dial_print", " ".join(ticks), PRINT)
    L.path("dial_print", " ".join(small.path(str(h), *pt(R_DIAL + 6.5, h * 15), h * 15) for h in range(2, 25, 2)),
           stroke=PRINT, stroke_w=small.stroke_width())

    # Sunburst dial: wedges lit towards the upper left, with fine radial brushing.
    L.path("dial", circle(R_DIAL + 0.6), darken(DIAL, 0.6))
    wedges = {}
    n = 120
    for i in range(n):
        a0, a1 = i * 360 / n, (i + 1.04) * 360 / n
        k = (1 + math.cos(math.radians((a0 + a1) / 2 - 315))) / 2      # 1 at the lit side
        level = round((1 - k) * 10) / 10
        wedges.setdefault(level, []).append(
            poly([(0, 0), tuple(v - C for v in pt(R_DIAL, a0)), tuple(v - C for v in pt(R_DIAL, a1))]))
    for level in sorted(wedges):
        L.path("dial", " ".join(wedges[level]), darken(DIAL, DIAL_SHADE * level))
    dark, light = [], []
    for _ in range(220):
        a = rnd.uniform(0, 360)
        w = rnd.uniform(0.25, 0.6)
        (dark if rnd.random() < 0.5 else light).append(
            poly([(0, 0), tuple(v - C for v in pt(R_DIAL, a - w / 2)), tuple(v - C for v in pt(R_DIAL, a + w / 2))]))
    L.path("fixed", " ".join(dark), "#14000000")
    L.path("fixed", " ".join(light), "#0AFFFFFF")

    # Applied indices: steel frames filled with lume. Dots, triangle at 12, batons at 6 and 9.
    frames, lume, stems, edges = [], [], [], []
    for h in (1, 2, 4, 5, 7, 8, 10, 11):
        x, y = (v - C for v in pt(R_DOT, h * 30))
        frames.append(circle(9.6, x, y))
        edges.append(circle(9.6, x, y))
        lume.append(circle(7.3, x, y))
    frames.append(poly([(-21, -113.5), (21, -113.5), (0, -77.5)]))
    edges.append(frames[-1])
    lume.append(poly([(-16.8, -111), (16.8, -111), (0, -82)]))
    stems.append(poly([(-1.1, -79), (1.1, -79), (1.1, -66), (-1.1, -66)]))
    for deg in (180, 270):
        frames.append(capsule(deg, 81.6, 116.4, 16.8))
        edges.append(frames[-1])
        lume.append(capsule(deg, 84, 114, 12.4))
        stems.append(bar(deg, 66, 82.5, 2.2))

    # Date: a cushion-shaped recess with a steel rim, then a framed white aperture.
    L.path("indices", rounded_rect(DATE_CX, 0, 54, 48, 13), FRAME)
    L.path("dial-", rounded_rect(DATE_CX, 0, 51, 45, 11.5), darken(REHAUT, 0.25))
    L.path("indices", rounded_rect(DATE_CX, 0, APERTURE_W + 3.6, APERTURE_H + 3.6, 2.6), FRAME_DARK)
    L.path("indices", rounded_rect(DATE_CX, 0, APERTURE_W + 2.4, APERTURE_H + 2.4, 2.2), FRAME)
    L.path("fixed", rounded_rect(DATE_CX, 0, APERTURE_W, APERTURE_H, 1.5), APERTURE)

    L.path("indices", " ".join(stems + frames), FRAME)
    L.path("indices", " ".join(edges), stroke=FRAME_DARK, stroke_w="0.7")
    L.path("lume", " ".join(lume), LUME)
    return L


def rel(points):
    """Polygon from hand points (x across, y up towards the tip)."""
    return poly([(x, -y) for x, y in points])


def faceted(h, section, right_side, light, dark):
    """A symmetric shape given by its right side (tail to tip): all lit, its right half shaded."""
    left_side = [(-x, y) for x, y in reversed(right_side)]
    h.path(section, rel(right_side + left_side), light)
    h.path(section, rel([(0, right_side[0][1])] + right_side + [(0, right_side[-1][1])]), dark)


def symmetric(right_side):
    return rel(right_side + [(-x, y) for x, y in reversed(right_side)])


def hour_hand():
    """A plank with parallel sides and a pointed tip ending in a short needle, on a broad collar."""
    h = dialkit.Hand(DEFAULTS, 80)
    h.path("hands", circle(11), HAND_DARK)
    faceted(h, "hands", [(5.5, -2), (5.5, 10), (9.25, 15), (9.25, 59), (1.5, 68.8), (1.2, 76.5), (0, 77.2)],
            HAND, HAND_DARK)
    h.path("lume", symmetric([(4.8, 19.5), (6.5, 22), (6.5, 58.5), (0, 65.5)]), LUME)
    return h


def minute_hand():
    """A lume base widening from the hub, a narrower lume shaft running on into a broad arrowhead, and a
    needle tip."""
    h = dialkit.Hand(DEFAULTS, 112)
    h.path("hands", circle(8), HAND_DARK)
    faceted(h, "hands", [(4.5, -2), (4.5, 8), (8.6, 33), (6.25, 35.8), (6.25, 75.5), (14.3, 75.5), (2, 101),
                         (1.6, 101.5), (1.2, 109.8), (0, 110.5)], HAND, HAND_DARK)
    h.path("lume", symmetric([(1.6, 11.2), (3.8, 13), (6.4, 32.6), (3.5, 35.4), (3.5, 77.6), (10.2, 77.6),
                              (0, 97.5)]), LUME)
    return h


def seconds_hand():
    """A long silver needle; a black tail with a lume dot near its end."""
    h = dialkit.Hand(DEFAULTS, 116)
    h.path("seconds", symmetric([(1.5, -47), (1.1, 0), (0.45, 115)]), SILVER)
    h.path("seconds", symmetric([(1.6, -1), (1.6, -47)]) + " " + circle(6.4, 0, 53), BLACK)
    h.path("lume", circle(4.6, 0, 53), LUME)
    return h


def gmt_hand():
    """Gold: a tapering shaft and a long arrowhead, a thick gold frame round a lume triangle, reaching the
    24-hour ring."""
    h = dialkit.Hand(DEFAULTS, 121)
    h.path("gmt", circle(6), GOLD_DARK)
    faceted(h, "gmt", [(4.6, 0), (4.4, 18), (3.0, 68), (13.2, 69.6), (13.8, 71.2), (5.4, 100), (0, 119.5)],
            GOLD, GOLD_DARK)
    h.path("lume", symmetric([(9.7, 74.2), (0, 101)]), LUME)
    return h


def cap():
    """The seconds hand's cap, black with a steel rim, and the gold pin in its middle."""
    h = dialkit.Hand(DEFAULTS, 7)
    h.path("seconds", circle(5.4), BLACK, stroke=SILVER, stroke_w="0.8")
    h.path("gmt", circle(1.3), GOLD)
    return h


def hand_parts():
    hour, minute, second = hour_hand(), minute_hand(), seconds_hand()
    return [("hour", hour, "hands"), ("hour", hour, "lume"),
            ("minute", minute, "hands"), ("minute", minute, "lume"),
            ("second", second, "seconds"), ("second", second, "lume")]


def svg_preview(path, layers, parts, gmt, cap_hand, angles=(300, 52.4, 254, 152)):
    """The face in its default colours at 10:08:42 with the GMT hand on local time, to compare with the photo."""
    def conv(body):
        out = []
        for m in re.finditer(r"<path\s+(.*?)/>", body, re.S):
            a = dict(re.findall(r'android:(\w+)="([^"]*)"', m.group(1)))
            attrs = [f'd="{a["pathData"]}"']
            for key, svg in (("fillColor", "fill"), ("strokeColor", "stroke")):
                if key in a:
                    c = a[key]
                    attrs.append(f'{svg}="#{c[3:]}" {svg}-opacity="{int(c[1:3], 16) / 255:.3f}"')
                elif key == "fillColor":
                    attrs.append('fill="none"')
            if "strokeWidth" in a:
                attrs.append(f'stroke-width="{a["strokeWidth"]}" stroke-linejoin="round"')
            if a.get("fillType") == "evenOdd":
                attrs.append('fill-rule="evenodd"')
            out.append("<path " + " ".join(attrs) + "/>")
        return "\n".join(out)

    def real(hand):
        return "".join(hand.parts[s][1] for s in hand.parts)
    body = conv("".join(r[2] for r in layers.runs))
    body += f'\n<g transform="rotate({angles[3]} {C} {C})">' + conv(real(gmt)) + "</g>"
    for part, angle in zip(("hour", "minute", "second"), angles):
        hand = next(h for p, h, _ in parts if p == part)
        body += f'\n<g transform="rotate({angle} {C} {C})">' + conv(real(hand)) + "</g>"
    body += conv(real(cap_hand))
    with open(path, "w") as fh:
        fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(f, BOX))}">\n'
                 + body + "\n</svg>\n")


def preview_overlays(gmt, cap_hand, gmt_deg=150):
    """For the widget picker, which can't use the app's fonts or draw the GMT hand: the default dial
    text and the GMT hand (under the hands), and the cap (over them), as full-size drawables."""
    auto = dialkit.Numerals(os.path.join(APP_FONTS, "pinyon_script.ttf"), 11.0, ref="H")
    gmt_text = dialkit.Numerals(os.path.join(APP_FONTS, "tinos_regular.ttf"), 7.6, ref="H")
    under = (dialkit.path_xml(auto.path("Automatic", C, C + 38, 0), PRINT)
             + dialkit.path_xml(gmt_text.path("GMT", C, C + 51.3, 0), GOLD)
             + f'    <group android:rotation="{gmt_deg}" android:pivotX="{f(C)}" android:pivotY="{f(C)}">\n'
             + "".join(gmt.parts[s][1] for s in ("gmt", "lume")) + "    </group>\n")
    write("sports_preview_under", under)
    write("sports_preview_cap", "".join(cap_hand.parts[s][1] for s in ("seconds", "gmt")))


def write(name, body, extent=None):
    with open(os.path.join(OUT, name + ".xml"), "w") as fh:
        fh.write(dialkit.vector(body, SIZE_DP, viewport=2 * HALF, extent=extent, tool=TOOL, box=None if extent else BOX))


def main():
    layers = dial()
    names = layers.write(OUT, "sports_dial", SIZE_DP, TOOL, viewport=2 * HALF, box=BOX)
    dialkit.remove_stale(OUT, "sports_dial", {n for n, _ in names})

    parts = []
    full = {}
    hp = hand_parts()
    for part, hand, section in hp:
        name = f"sports_{part}_{section}"
        write(name, hand.parts[section][0], hand.extent)
        parts.append((part, name, section))
        full.setdefault(part, [hand, ""])
        full[part][1] += hand.parts[section][1]
    for part, (hand, body) in full.items():
        write(f"sports_{part}_full", body, hand.extent)

    # The GMT hand and the cap are drawn by the app: one grey drawable per section, plus a full one.
    gmt, cap_hand = gmt_hand(), cap()
    for prefix, hand, sections in (("sports_gmt", gmt, ("gmt", "lume")), ("sports_cap", cap_hand, ("seconds", "gmt"))):
        for section in sections:
            write(f"{prefix}_{section}", hand.parts[section][0], hand.extent)
        write(f"{prefix}_full", "".join(hand.parts[s][1] for s in sections), hand.extent)

    preview_overlays(gmt, cap_hand)
    with open(os.path.join(RES, "layout", "sports_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "SportsArt.java"), "SportsArt", TOOL, names, parts, DEFAULTS, LABELS)
    dialkit.write_web_analog(
        os.path.join(HERE, "..", "docs", "watches-data.js"), "sports", layers,
        {"gmt": gmt, "hour": hour_hand(), "minute": minute_hand(), "second": seconds_hand(), "cap": cap_hand}, DEFAULTS,
        dialkit.web_labels(os.path.join(RES, "values", "strings.xml"), LABELS), BOX)
    if "--svg" in sys.argv:
        svg_preview(sys.argv[sys.argv.index("--svg") + 1], layers, hp, gmt, cap_hand)
    print("wrote", len(names), "dial layers and", len(parts), "hand parts")


if __name__ == "__main__":
    main()
