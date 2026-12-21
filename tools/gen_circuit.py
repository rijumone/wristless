#!/usr/bin/env python3
"""Generate the vector drawables for the "Circuit" face.

An analog-digital racing chronograph: a black faceted case with grey inserts on its left flank and two pushers
on the right, a black bezel numbered every five minutes over a thin red ring, a cream minute ring with fine
ticks and black hour boxes, and a black dial with a honeycomb pattern, steel "racing" panels with red edges, a
gauge-like subdial at 9 and two small displays: the day and date in dots on the right, and the seconds in
segments at the bottom. Framed lume batons (a double one at 12) and broad framed lume hands; there is no seconds
hand, as the display shows the seconds.

Everything is measured from a reference photo in its pixels, relative to the pivot, and drawn at K units to a
pixel round (200, 200), as on the other analog faces. The drawables show a square VIEW units across round the
same centre. CircuitGeometry.java (written here) gives CircuitFace.java and the website the same square, the
places of the text, the badge, the day and date dots and the seconds window.

The seconds are digits on a wheel that an AnalogClock's second hand turns behind a small window, as on World
Time (see gen_world.py), so they run with no app work. The day and date are redrawn at midnight. The dial is
split into colour layers and the hands into colour parts (see dialkit.py). Also writes the website's copy, the
face's line of docs/watches-data.js. Run from the repo root (pass --svg FILE to also write a preview at
10:08:36; --text to fill the badge and the upper lines with sample words in it, its letter upside down as the
app's setting is by default, or upright with --upright):

    python3 tools/gen_circuit.py
"""
import math
import os
import random
import sys

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dialkit  # noqa: E402
from gen_duo import svg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "app", "src", "main", "res")
OUT = os.path.join(RES, "drawable")
JAVA = os.path.join(HERE, "..", "app", "src", "main", "java", "io", "github", "rijumone", "wristless")
DOCS_DATA = os.path.join(HERE, "..", "docs", "watches-data.js")
FONTS = os.path.join(RES, "font")
TOOL = "tools/gen_circuit.py"
SIZE_DP = 600  # large intrinsic size: AnalogClock only scales down, never up
C = 200.0
K = 0.34                                  # units per photo pixel
VIEW = 404.0                              # side of the square shown (CircuitGeometry.VIEW)
BOX = (C - VIEW / 2, C - VIEW / 2, VIEW, VIEW)
UNIT_DP = SIZE_DP / VIEW                  # the seconds wheel's dp per unit, as the hands'
f = dialkit.f

# Default colours, sampled from the photo. A section's colour is its lightest shade.
CASE = "#FF2E2E32"
INSERTS = "#FF8F9298"
BEZEL = "#FF18181B"
BEZEL_PRINT = "#FFF4F4F2"
RING = "#FFF1EDE4"                        # the cream minute ring
DIAL = "#FF4A4A50"                        # the honeycomb's walls; the dial is a deep shade of it
PANELS = "#FFB9BBC0"                      # the brushed steel panels
ACCENT = "#FFE0233A"                      # the red edges, ring and gauge
PRINT = "#FFEDEDEF"
FRAME = "#FFE2E5E8"                       # steel round the indices
LUME = "#FFF4F6F8"
HAND = "#FFE2E5E8"
LCD_INK = "#FFC3C7CB"
SUB_HAND = "#FFF5D320"                    # the subdial's yellow hand
LCD_BACK = "#FF060607"

DEFAULTS = {"case": CASE, "inserts": INSERTS, "bezel": BEZEL, "bezel_print": BEZEL_PRINT, "ring": RING,
            "dial": DIAL, "panels": PANELS, "accent": ACCENT, "dial_print": PRINT, "indices": FRAME, "lume": LUME,
            "hands": HAND, "lcd_ink": LCD_INK, "subdial_hand": SUB_HAND}
LABELS = {"case": "color_case", "inserts": "color_side_inserts", "bezel": "color_bezel",
          "bezel_print": "color_bezel_print", "ring": "color_ring", "dial": "color_dial", "panels": "color_panels",
          "accent": "color_accents", "dial_print": "color_dial_print", "indices": "color_indices",
          "lume": "color_lume", "hands": "color_hands", "lcd_ink": "color_lcd_ink",
          "subdial_hand": "color_subdial_hand"}

# --- Geometry (photo pixels from the pivot, y down) -------------------------------------------------

# The case's right half, top to bottom; the left half is its mirror. No lugs: the top and bottom are flat.
CASE_HALF = [(0, -528), (306, -528), (445, -292), (468, -284), (470, -150), (522, -134), (562, -45), (578, 0)]
# The grey inserts on the left flank (the upper one; the lower is its mirror), as facets: light, front, dark.
INSERT = [(-392, -338), (-456, -338), (-549, -192), (-559, -150), (-555, -112), (-482, -104), (-440, -240)]
PUSHER_DEG, PUSHER_R = 26.0, (500, 610)   # either side of 3, the pushers' axis from the case outwards
PUSHER_HALF_W = 42

R_BEZEL_OUT, R_BEZEL_IN = 514.0, 455.0
R_RED = (509.5, 512.0)                    # the thin red ring under the bezel's edge
R_NUMERAL, NUMERAL_H, NUMERAL_SLANT = 485.0, 35.5, 12.0
R_RING_OUT, R_RING_IN = 413.0, 369.0      # the cream minute ring
R_FLANGE = 286.0                          # the dark flange inside it, where the indices stand
TICKS = ((366.0, 389.0), (372.0, 385.0))  # long (every minute) and short (every 2 degrees)
BOX_R = (389.0, 405.0)                    # the black hour boxes on the ring
INDEX_R = (290.0, 378.0)
INDEX_W = (36.0, 42.0)                    # inner and outer widths
SUB = (-218.0, 0.0)                       # the subdial at 9

STRIPE = [(-282, -172), (-165, -172), (-95, -86), (95, -86), (165, -172), (282, -172)]
# The red edges of the panels on the right (upper, above the dots display; lower, below it); the lower-left
# panel's edge is the mirror of the lower one.
EDGE_UPPER = [(120, 30), (122, -32), (215, -122), (320, -122)]
EDGE_LOWER = [(112, 236), (112, 186), (215, 83), (320, 83)]

# The day and date display (right) and the seconds display (bottom).
LCD_DAY = [(176, -27), (300, -27), (311, -16), (311, 72), (296, 86), (162, 86), (162, -13)]
LCD_SEC = [(-93, 178), (86, 178), (104, 196), (104, 262), (78, 290), (-93, 290)]
# Dots: the first column's left edge of each character, the top row, the pitch, a dot's size and the lean of
# each row to the left. Two letters for the day, two digits for the date.
DOT_X = [176.0, 218.7, 248.0, 276.0]
DOT_TOP, DOT_PITCH, DOT_SIZE, DOT_LEAN = -1.0, (7.0, 9.1), (5.6, 7.2), 0.75
DOT_CHARS = {
    "S": [".####", "#....", ".###.", "....#", "####."],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "F": ["#####", "#....", "####.", "#....", "#...."],
    "U": ["...", "#.#", "#.#", "#.#", "###"],
    "O": ["...", "###", "#.#", "#.#", "###"],
    "E": ["###", "#..", "###", "#..", "###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", "###", "..#", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "###", "..#", "###"],
    "6": ["###", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", "..#", "..#", "..#"],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
}
# Seconds: two segment digits, each DIGIT_W by DIGIT_H, the first's left edge and the pitch.
DIGIT_W, DIGIT_H, DIGIT_T, DIGIT_GAP = 44.0, 66.0, 7.4, 1.6
SEC_X, SEC_PITCH, SEC_TOP = -40.0, 52.5, 208.0
SEC_WIN = (-60.0, 200.0, 74.0, 282.0)     # the window that clips the wheel: left, top, right, bottom
SEC_WHEEL_R = 1500.0                      # from the wheel's centre to the digits' middle
SEC_CELL = 76.0                           # each digit's square on the wheel

# Printed text: key, default, font, cap height, centre, widest, turn (degrees), slant (skewX), colour section.
TEXT = [("brand", "", "archivo_expanded_bold", 22.0, (0, -133), 250.0, 0.0, -0.26, "dial_print"),
        ("sub", "", "archivo_expanded_bold", 19.0, (0, -100), 150.0, 0.0, 0.0, "dial_print"),
        ("reset", "RESET", "archivo_expanded_bold", 18.0, (-200, -191), 110.0, 0.0, 0.0, "dial_print"),
        ("light", "LIGHT", "archivo_expanded_bold", 18.0, (200, -191), 110.0, 0.0, 0.0, "dial_print"),
        ("mode", "MODE", "archivo_expanded_bold", 18.0, (-212, 233), 100.0, 40.0, 0.0, "dial_print"),
        ("start", "START", "archivo_expanded_bold", 18.0, (212, 233), 100.0, -40.0, 0.0, "dial_print"),
        ("wr", "WR 10BAR", "archivo_expanded_semibold", 15.0, (-40, 126), 122.0, 0.0, 0.0, "dial_print"),
        ("sapphire", "SAPPHIRE", "archivo_expanded_semibold", 15.0, (-56, 149), 122.0, 0.0, 0.0, "dial_print"),
        ("spl", "SPL", "archivo_expanded_semibold", 14.0, (87, 104), 60.0, 0.0, 0.0, "dial_print"),
        ("lap", "LAP", "archivo_expanded_semibold", 15.0, (68, 126), 64.0, 0.0, 0.0, "dial_print"),
        ("dst", "DST", "archivo_expanded_semibold", 15.0, (47, 149), 64.0, 0.0, 0.0, "dial_print"),
        ("rcvd", "RCVD", "archivo_expanded_semibold", 15.0, (232, 67), 80.0, 0.0, 0.0, "lcd_ink"),
        ("left6", "JAPAN", "archivo_expanded_bold", 12.0, (-71, 336), 76.0, 12.0, 0.0, "dial_print"),
        ("right6", "MOV'T", "archivo_expanded_bold", 12.0, (71, 336), 76.0, -12.0, 0.0, "dial_print")]
SLOTS = {"brand": "CIRCUIT_BRAND", "sub": "CIRCUIT_SUB", "reset": "CIRCUIT_RESET", "light": "CIRCUIT_LIGHT",
         "mode": "CIRCUIT_MODE", "start": "CIRCUIT_START", "wr": "CIRCUIT_WR", "sapphire": "CIRCUIT_SAPPHIRE",
         "spl": "CIRCUIT_SPL", "lap": "CIRCUIT_LAP", "dst": "CIRCUIT_DST", "rcvd": "CIRCUIT_RCVD",
         "left6": "CIRCUIT_LEFT6", "right6": "CIRCUIT_RIGHT6"}
# The badge above the upper text, drawn only when it has text: a red rounded square with a steel rim.
BADGE = (0.0, -210.5, 121.0, 97.0, 19.0)  # centre x, y, width, height, corner radius
BADGE_RIM = 6.0
BADGE_CAP = 50.0
BADGE_FONT = "krona_one"
BADGE_THIN = 0.03   # the letter is thinned by this much of its cap height on each side of every stroke
WEB_FONTS = {"archivo_expanded_semibold": "ArchivoExpandedSemibold", "archivo_expanded_bold": "ArchivoExpandedBold",
             "archivo_semibold": "ArchivoSemibold", "krona_one": "KronaOne"}


def shade(colour, k):
    return "#FF" + "".join(f"{min(255, round(int(colour[i:i + 2], 16) * k)):02X}" for i in (3, 5, 7))


def pt(x, y):
    return f"{f(C + x * K)},{f(C + y * K)}"


def poly(points):
    return "M" + " L".join(pt(x, y) for x, y in points) + " Z"


def circle(r, cx=0.0, cy=0.0):
    x, y, r = C + cx * K, C + cy * K, r * K
    return f"M{f(x - r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x + r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x - r)},{f(y)} Z"


def ring(r_out, r_in, cx=0.0, cy=0.0):
    """A circle with a round hole, which is drawn the other way round."""
    x, y, r = C + cx * K, C + cy * K, r_in * K
    return circle(r_out, cx, cy) + f" M{f(x - r)},{f(y)} A{f(r)},{f(r)} 0 1,1 {f(x + r)},{f(y)} A{f(r)},{f(r)} 0 1,1 {f(x - r)},{f(y)} Z"


def polar(r, deg, cx=0.0, cy=0.0):
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def along(deg, points, cx=0.0, cy=0.0):
    """(across, out) along the ray at deg -> (x, y)."""
    a = math.radians(deg)
    return [(cx + t * math.cos(a) + r * math.sin(a), cy + t * math.sin(a) - r * math.cos(a)) for t, r in points]


def bar(deg, r_in, r_out, w, cx=0.0, cy=0.0):
    return poly(along(deg, [(-w / 2, r_in), (-w / 2, r_out), (w / 2, r_out), (w / 2, r_in)], cx, cy))


def taper(deg, r_in, r_out, w_in, w_out, cx=0.0, cy=0.0):
    return along(deg, [(-w_in / 2, r_in), (-w_out / 2, r_out), (w_out / 2, r_out), (w_in / 2, r_in)], cx, cy)


def arc(r, a0, a1, step=3.0, cx=0.0, cy=0.0):
    n = max(1, math.ceil(abs(a1 - a0) / step))
    return [polar(r, a0 + (a1 - a0) * i / n, cx, cy) for i in range(n + 1)]


def band(r_out, r_in, a0, a1, cx=0.0, cy=0.0):
    return poly(arc(r_out, a0, a1, 3.0, cx, cy) + arc(r_in, a1, a0, 3.0, cx, cy))


def mirror_x(points):
    return [(-x, y) for x, y in points]


def mirror_y(points):
    return [(x, -y) for x, y in points]


def inset(points, d):
    """A convex polygon, given clockwise (on screen), moved in by d on every side."""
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


def clockwise(points):
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]))
    return points if area > 0 else list(reversed(points))


def stroke_line(chain, w):
    """An open polyline as a band w wide (mitred), for the panels' edges."""
    left, right = [], []
    for i, (x, y) in enumerate(chain):
        normals = []
        for j in (i - 1, i):
            if 0 <= j < len(chain) - 1:
                (x0, y0), (x1, y1) = chain[j], chain[j + 1]
                length = math.hypot(x1 - x0, y1 - y0)
                normals.append((-(y1 - y0) / length, (x1 - x0) / length))
        nx, ny = sum(v[0] for v in normals) / len(normals), sum(v[1] for v in normals) / len(normals)
        k = (w / 2) / max(0.5, nx * nx + ny * ny)
        left.append((x + nx * k, y + ny * k))
        right.append((x - nx * k, y - ny * k))
    return poly(left + list(reversed(right)))


def rounded_rect(cx, cy, w, h, r, n=5):
    pts = []
    for (qx, qy, a0) in ((cx + w / 2 - r, cy - h / 2 + r, -90), (cx + w / 2 - r, cy + h / 2 - r, 0),
                         (cx - w / 2 + r, cy + h / 2 - r, 90), (cx - w / 2 + r, cy - h / 2 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((qx + r * math.cos(a), qy + r * math.sin(a)))
    return pts


_fonts = {}


def font(name):
    if name not in _fonts:
        _fonts[name] = dialkit.Numerals(os.path.join(FONTS, name + ".ttf"), 1, ref="H")
    return _fonts[name]


def text_path(name, text, cx, cy, cap, rot=0.0, skew=0.0, squeeze=1.0, width=None, flip=False):
    """Text centred on (cx, cy) pixels at a cap height, turned rot degrees and slanted by skew (as Paint's
    setTextSkewX), narrowed to fit width; with flip, mirrored top to bottom round its middle."""
    n = font(name)
    k = cap * K / (n.y_max - n.y_min)
    names = [n.cmap[ord(c)] for c in text]
    total = sum(n.glyphs[g].width for g in names) * k
    if width and total * squeeze > width * K * 0.94:
        squeeze = width * K * 0.94 / total
    pen = SVGPathPen(n.glyphs, ntos=f)
    base = Transform().translate(C + cx * K, C + cy * K).rotate(math.radians(rot)).transform((1, 0, skew, 1, 0, 0))
    x = -total * squeeze / 2
    for g in names:
        n.glyphs[g].draw(TransformPen(pen, base.translate(x, -cap * K / 2).scale(k * squeeze, k) if flip
                                      else base.translate(x, cap * K / 2).scale(k * squeeze, -k)))
        x += n.glyphs[g].width * k * squeeze
    return pen.getCommands()


# --- The case ----------------------------------------------------------------------------------------------

def case_outline():
    right = CASE_HALF[1:] + [(x, -y) for x, y in reversed(CASE_HALF[1:-1])]     # top to bottom
    return right + [(-x, y) for x, y in reversed(right)]


def case(L):
    shape = case_outline()
    L.path("case", poly(shape), shade(CASE, 0.55))
    L.path("case", poly(inset(clockwise(shape), 3.0)), shade(CASE, 0.86))
    # Facets: the flanks' bevels catch a little light, the top and bottom faces less.
    for s in (1, -1):
        for t in (1, -1):
            flank = [(s * x, t * y) for x, y in ((306, -528), (445, -292), (468, -284), (470, -150), (522, -134), (562, -45),
                                                 (578, 0), (540, 0), (528, -40), (492, -112), (448, -128), (420, -262), (292, -496))]
            L.path("case", poly(flank), shade(CASE, 1.0 if s > 0 else 0.92))
    # The forged-carbon grain: soft blotches, a little lighter and darker.
    rnd = random.Random(7)
    light, dark = [], []
    for _ in range(110):
        while True:
            x, y = rnd.uniform(-578, 578), rnd.uniform(-528, 528)
            if math.hypot(x, y) > R_BEZEL_OUT + 6 and inside(shape, x, y):
                break
        r1, r2, a = rnd.uniform(4, 11), rnd.uniform(1.5, 4), rnd.uniform(0, math.pi)
        pts = [(x + r1 * math.cos(t) * math.cos(a) - r2 * math.sin(t) * math.sin(a),
                y + r1 * math.cos(t) * math.sin(a) + r2 * math.sin(t) * math.cos(a)) for t in
               [i * math.pi / 3 for i in range(6)]]
        (light if rnd.random() < 0.5 else dark).append(poly(pts))
    L.path("fixed", " ".join(light), "#0BFFFFFF")
    L.path("fixed", " ".join(dark), "#18000000")


def inside(shape, x, y):
    hit = False
    for (x0, y0), (x1, y1) in zip(shape, shape[1:] + shape[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            hit = not hit
    return hit


def inserts(L):
    """The two grey blocks on the left flank, behind the case's edge."""
    for t in (1, -1):
        pts = [(x, t * y) for x, y in INSERT]
        L.path("inserts", poly(pts), shade(INSERTS, 0.62))
        top = [(x, t * y) for x, y in ((-396, -332), (-452, -332), (-540, -194), (-492, -198), (-430, -292))]
        front = [(x, t * y) for x, y in ((-540, -194), (-552, -152), (-549, -118), (-500, -112), (-492, -198))]
        L.path("inserts", poly(top), INSERTS if t > 0 else shade(INSERTS, 0.8))
        L.path("inserts", poly(front), shade(INSERTS, 0.72 if t > 0 else 0.9))


def pushers(L):
    """Two pushers on the right, square to the case: the upper with a dark slot, the lower with a red ring."""
    r0, r1 = PUSHER_R
    w = PUSHER_HALF_W
    for k, deg in enumerate((90 - PUSHER_DEG, 90 + PUSHER_DEG)):
        def part(a, b, half, round_end=False):
            pts = [(-half, a), (-half, b), (half, b), (half, a)]
            if round_end:
                pts = [(-half, a), (-half, b - 9), (-half + 5, b - 2.5), (-half + 14, b), (half - 14, b),
                       (half - 5, b - 2.5), (half, b - 9), (half, a)]
            return poly(along(deg, pts))
        L.path("case", part(r0, r0 + 40, w - 3), shade(CASE, 0.5))
        L.path("fixed", part(r0 + 34, r1, w, True), "#FF4E5256")
        L.path("fixed", part(r0 + 36, r1 - 2, w - 2.5, True), "#FF9DA2A7")
        # Light along the cylinder, brightest a little off its middle, and dark at its sides.
        for a, b, c in ((-w + 8, w - 10, "#FFD9DDE0"), (-w + 14, 4, "#FFF3F5F6"), (-w + 18, -6, "#FFFFFFFF")):
            L.path("fixed", poly(along(deg, [(a, r0 + 38), (a, r1 - 4), (b, r1 - 4), (b, r0 + 38)])), c)
        if k == 0:
            L.path("fixed", part(r0 + 60, r0 + 76, w - 1), "#FF1A1B1D")
            L.path("fixed", poly(along(deg, [(-w + 10, r0 + 62), (-w + 10, r0 + 74), (8, r0 + 74), (8, r0 + 62)])), "#FF000000")
        else:
            L.path("accent", part(r0 + 52, r0 + 76, w - 0.5), shade(ACCENT, 0.6))
            L.path("accent", part(r0 + 55, r0 + 73, w - 0.5), ACCENT)
            L.path("fixed", poly(along(deg, [(-w + 12, r0 + 55), (-w + 12, r0 + 73), (-2, r0 + 73), (-2, r0 + 55)])), "#40FFFFFF")
        L.path("fixed", part(r1 - 5, r1 - 2, w - 6), "#55000000")


# --- Bezel ---------------------------------------------------------------------------------------------------

def bezel(L):
    L.path("accent", circle(R_RED[1]), shade(ACCENT, 0.8))
    L.path("bezel", circle(R_RED[0]), shade(BEZEL, 0.7))
    L.path("bezel", circle(R_RED[0] - 1.5), BEZEL)
    # The bevel's bright line near the edge, and a soft gloss on the upper left.
    L.path("fixed", ring(R_RED[0] - 4.0, R_RED[0] - 6.5), "#B0E8EAEC")
    for i in range(1, 12):
        L.path("fixed", band(R_RED[0] - 6, R_BEZEL_IN + 2, 300 - i * 4, 300 + i * 4), "#04FFFFFF")
        L.path("fixed", band(R_RED[0] - 6, R_BEZEL_IN + 2, 140 - i * 4, 140 + i * 4), "#04FFFFFF")
    nums = font("archivo_expanded_bold")
    k = NUMERAL_H * K / (nums.y_max - nums.y_min)
    pen = SVGPathPen(nums.glyphs, ntos=f)
    for m in range(5, 61, 5):
        deg = m * 6
        turn = deg + 180 if 90 < deg % 360 < 270 else deg
        text = f"{m % 60 if m != 60 else 60:02d}"
        names = [nums.cmap[ord(c)] for c in text]
        gap = 0.06 * NUMERAL_H * K / k
        total = sum(nums.glyphs[g].width for g in names) + gap
        x, y = polar(R_NUMERAL, deg)
        base = (Transform().translate(C + x * K, C + y * K).rotate(math.radians(turn))
                .transform((1, 0, -math.tan(math.radians(NUMERAL_SLANT)), 1, 0, 0)).scale(k, -k)
                .translate(-total / 2, -(nums.y_min + nums.y_max) / 2))
        pos = 0
        for g in names:
            nums.glyphs[g].draw(TransformPen(pen, base.translate(pos, 0)))
            pos += nums.glyphs[g].width + gap
    L.path("bezel_print", pen.getCommands(), BEZEL_PRINT, stroke=BEZEL_PRINT, stroke_w=f(3.6 * K))
    # Inside the bezel: its dark inner wall, then the edge of the glass.
    L.path("fixed", circle(R_BEZEL_IN), "#FF0A0A0C")
    L.path("fixed", ring(R_BEZEL_IN, R_BEZEL_IN - 2.5), "#FF2A2B2E")
    L.path("fixed", ring(R_RING_OUT + 7, R_RING_OUT + 4), "#FF55595F")
    L.path("fixed", band(R_RING_OUT + 6.5, R_RING_OUT + 4.5, 285, 345), "#AAD8E0EA")


# --- Dial ----------------------------------------------------------------------------------------------------

def honeycomb():
    """The cells of the honeycomb where it shows: above the steel stripe, and between the lower panels."""
    a, b = 16.5, 21.6                       # half a cell's width, a row's height
    wall = 2.8
    cells_top, cells_bottom = [], []
    for i in range(-14, 15):
        for j in range(-16, 17):
            x, y = i * 1.5 * a, j * b + (b / 2 if i % 2 else 0)
            if math.hypot(x, y) > R_FLANGE + 14:
                continue
            if not (y < -70 or (y > 70 and abs(x) < 150)):
                continue
            ha, hb = a - wall * 0.6, b / 2 - wall / 2
            cell = [(x - ha, y), (x - ha / 2, y - hb), (x + ha / 2, y - hb), (x + ha, y), (x + ha / 2, y + hb), (x - ha / 2, y + hb)]
            (cells_top if y < 0 else cells_bottom).append(
                f"M{pt(*cell[0])}l{f(ha / 2 * K)},{f(-hb * K)}h{f(ha * K)}l{f(ha / 2 * K)},{f(hb * K)}"
                f"l{f(-ha / 2 * K)},{f(hb * K)}h{f(-ha * K)}z")
    return " ".join(cells_top), " ".join(cells_bottom)


def lower_panel(edge):
    """A steel panel below a red edge, out to the flange."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = edge
    s = 1 if x3 > 0 else -1
    return [(x0, y0), (x1, y1), (x2, y2), (x3, y3), (s * 330, y3 + 30), (s * 300, y3 + 150), (s * 220, 300), (x0, 300)]


def dial(L):
    L.path("dial", circle(R_RING_IN), DIAL)
    top, bottom = honeycomb()
    L.path("dial", top, shade(DIAL, 0.52))
    L.path("dial", bottom, shade(DIAL, 0.52))
    # A light from the top left over the honeycomb.
    L.path("fixed", band(R_FLANGE, 0, 290, 360) + " " + band(R_FLANGE, 0, 0, 30), "#0CFFFFFF")

    # The flat black middle below the stripe, round the pivot.
    middle = STRIPE + [(300, -172), (300, 83), (-300, 83), (-300, -172)]
    L.path("dial", poly(middle), shade(DIAL, 0.34))
    L.path("fixed", poly([(-95, -78), (95, -78), (150, -10), (150, 83), (-150, 83), (-150, -10)]), "#1A000000")

    # The steel panels: lower left and right (mirrored), and upper right over the day and date.
    for edge in (EDGE_LOWER, mirror_x(EDGE_LOWER)):
        panel = lower_panel(edge)
        L.path("panels", poly(panel), shade(PANELS, 0.62))
        L.path("panels", poly([(x, y + 6) if i < 4 else (x, y) for i, (x, y) in enumerate(panel)]), shade(PANELS, 0.78))
        brushed(L, panel)
    upper = [(120, 30), (122, -32), (215, -122), (320, -122), (330, -30), (186, -30), (162, -8), (160, 30)]
    L.path("panels", poly(upper), shade(PANELS, 0.62))
    L.path("panels", poly([(126, 30), (128, -28), (219, -116), (322, -116), (326, -34), (184, -34), (156, -8), (155, 30)]), shade(PANELS, 0.8))
    brushed(L, upper)
    # Dark bands below the lower panels where the corner words sit.
    for s in (1, -1):
        L.path("dial", poly([(s * x, y) for x, y in ((112, 236), (150, 236), (300, 150), (330, 160), (300, 300), (112, 300))]),
               shade(DIAL, 0.42))
    # The red edges, each a bright line over a darker one.
    for edge in (EDGE_UPPER, EDGE_LOWER, mirror_x(EDGE_LOWER)):
        L.path("accent", stroke_line(edge, 9.0), shade(ACCENT, 0.62))
        L.path("accent", stroke_line([(x, y - 1.2) for x, y in edge], 4.6), ACCENT)

    # The steel stripe under the upper text.
    L.path("panels", stroke_line(STRIPE, 11.0), shade(PANELS, 0.5))
    L.path("panels", stroke_line([(x, y - 1) for x, y in STRIPE], 6.5), shade(PANELS, 0.92))

    # The displays.
    for shape in (LCD_DAY, LCD_SEC):
        L.path("fixed", poly(shape), "#FF2A2B2E")
        L.path("fixed", poly(inset(clockwise(shape), 3.0)), LCD_BACK)
    # The bottom display's fixed marks: four bars of a signal and a bell.
    bars = [poly([(x, 198 - h), (x + 3.6, 198 - h), (x + 3.6, 198), (x, 198)]) for x, h in ((20, 8), (28, 9.5), (36, 11), (44, 12.5))]
    bell = poly([(66, 199), (66, 196), (69, 194), (69.5, 188), (72, 185), (74, 184), (76, 185), (78.5, 188), (79, 194), (82, 196), (82, 199)])
    L.path("lcd_ink", " ".join(bars) + " " + bell + " " + circle(1.6, 74, 201), shade(LCD_INK, 0.75))


def brushed(L, panel):
    """Fine lines of brushing across a panel."""
    xs = [x for x, _ in panel]
    ys = [y for _, y in panel]
    rnd = random.Random(int(abs(xs[0]) + abs(ys[0])))
    lines = []
    y = min(ys) + 3
    while y < max(ys) - 2:
        x0 = min(xs) + rnd.uniform(0, 20)
        while x0 < max(xs):
            x1 = x0 + rnd.uniform(20, 70)
            mx, my = (x0 + x1) / 2, y
            if inside(panel, x0, y) and inside(panel, x1, y):
                lines.append(f"M{pt(x0, y)}h{f((x1 - x0) * K)}v{f(0.9 * K)}h{f(-(x1 - x0) * K)}z")
            x0 = x1 + rnd.uniform(5, 30)
        y += rnd.uniform(2.2, 4.5)
    L.path("fixed", " ".join(lines), "#14000000")


def subdial(L):
    sx, sy = SUB
    # The housing, cut flat at the bottom where the panel below runs under it.
    housing = [(x, min(y, 140.0)) for x, y in arc(152, 0, 360, 4.0, sx, sy)]
    L.path("dial", poly(housing), shade(DIAL, 0.2))
    L.path("dial", poly([(x, y) for x, y in arc(152, 100, 172, 4.0, sx, sy)] + [(sx - 30, 140), (sx + 40, 140)]), shade(DIAL, 0.32))
    # The gauge at the top: white marks growing towards 12, and red blocks growing towards the bottom.
    marks = []
    for i in range(12):
        t = i / 11
        deg = 285 + 7.5 * i
        w = 4.2 + 1.8 * t
        lo, hi = 124 - 8 * t, 136 + 4 * t
        if i == 10:
            lo -= 6
        marks.append(bar(deg, lo, hi, w, sx, sy))
    L.path("dial_print", " ".join(marks), PRINT)
    blocks = []
    for i in range(6):
        t = i / 5
        deg = 262 - 11.5 * i
        lo, hi = 128 - 6 * t, 142 + 12 * t
        half = 2.6 + 3.2 * t
        blocks.append(poly(arc(hi, deg - half, deg + half, 1.0, sx, sy) + arc(lo, deg + half, deg - half, 1.0, sx, sy)))
    L.path("accent", " ".join(blocks), ACCENT)
    # The inner disc with its rings.
    L.path("fixed", circle(92, sx, sy), "#FF101012")
    L.path("dial", circle(86, sx, sy), shade(DIAL, 0.38))
    grooves = " ".join(ring(r + 0.9, r - 0.9, sx, sy) for r in range(18, 86, 8))
    L.path("fixed", grooves, "#40000000")
    L.path("fixed", " ".join(ring(r + 2.6, r + 1.2, sx, sy) for r in range(18, 86, 8)), "#10FFFFFF")
    # Its scale: a white arc on the left with a red stretch, a few marks on the lower right, and a steel rim.
    L.path("dial_print", band(87.5, 84.5, 214, 296, sx, sy), PRINT)
    L.path("accent", band(84.5, 80.0, 215, 240, sx, sy), ACCENT)
    L.path("dial_print", " ".join(bar(d, 80, 94, 3.4, sx, sy) for d in (123, 152)), PRINT)
    L.path("accent", bar(180, 78, 92, 3.8, sx, sy), ACCENT)
    L.path("panels", band(97, 93, 20, 125, sx, sy), shade(PANELS, 0.95))
    nums = []
    for text, (dx, dy), cap in (("10", (-32, -66), 19.0), ("30", (41, -66), 19.0), ("5", (-83, 2), 19.0),
                                ("L", (2, 126), 15.0), ("M", (64, 110), 15.0), ("H", (109, 63), 15.0)):
        nums.append(text_path("archivo_semibold", text, sx + dx, sy + dy, cap))
    L.path("dial_print", " ".join(nums), PRINT)
    L.path("accent", text_path("archivo_semibold", "0", sx - 36, sy + 74, 18.0), ACCENT)
    # The yellow hand, at rest pointing at the 10, over a small steel cap.
    hand = along(330, [(0, -44), (4.2, -40), (3.4, 40), (1.6, 86), (-1.6, 86), (-3.4, 40), (-4.2, -40)], sx, sy)
    L.path("subdial_hand", poly(hand), SUB_HAND)
    L.path("fixed", circle(10.5, sx, sy), "#FF2C2D30")
    L.path("fixed", circle(8.0, sx, sy), "#FF8C9096")
    L.path("fixed", circle(3.5, sx, sy), "#FF2C2D30")


def flange(L):
    """The dark flange the indices stand on."""
    L.path("dial", ring(R_RING_IN + 1, R_FLANGE), shade(DIAL, 0.2))
    L.path("fixed", ring(R_FLANGE + 3, R_FLANGE), "#30FFFFFF")


def minute_ring(L):
    # The cream ring, with a soft shadow at its inner edge.
    L.path("ring", ring(R_RING_OUT, R_RING_IN), RING)
    L.path("fixed", ring(R_RING_IN + 3.5, R_RING_IN), "#24000000")
    ticks = []
    gaps = {0: 9.5, 6: 7.5, 3: 6.0, 9: 6.0}
    for i in range(180):
        deg = i * 2
        hour = round(deg / 30) % 12
        if abs((deg + 15) % 30 - 15) < gaps.get(hour, 6.0):
            continue
        lo, hi = TICKS[0] if deg % 6 == 0 else TICKS[1]
        ticks.append(bar(deg, lo, hi, 2.6 if deg % 6 == 0 else 2.0))
    L.path("ring", " ".join(ticks), shade(RING, 0.24))
    boxes = []
    for h in range(12):
        w, lo = {0: (76, 384), 6: (56, BOX_R[0])}.get(h, (46, BOX_R[0]))
        boxes.append(bar(h * 30, lo, BOX_R[1], w))
    L.path("fixed", " ".join(boxes), "#FF1A1614")


def index_shape(h):
    """An hour index's outline (clockwise on screen) and its kind."""
    lo, hi = INDEX_R
    if h == 0:
        return taper(0, 277, 382, 100, 112)
    if h == 6:
        return taper(180, lo, hi, 46, 60)
    if h == 3:
        return taper(90, 318, 382, 46, 46)
    return taper(h * 30, lo, hi, *INDEX_W)


def indices(L):
    shapes = {h: clockwise(index_shape(h)) for h in range(12) if h != 9}
    # Where an index meets the cream ring, the ring is cut away round it.
    L.path("fixed", " ".join(poly(along(h * 30, [(-w, 358), (-w, 386 if h else 386), (w, 386), (w, 358)]))
                             for h, w in ((h, {0: 62, 6: 36, 3: 29}.get(h, 27)) for h in shapes)), "#FF0E0E10")
    L.path("fixed", " ".join(poly([(x + 3, y + 4) for x, y in s]) for s in shapes.values()), "#70000000")
    L.path("indices", " ".join(poly(s) for s in shapes.values()), shade(FRAME, 0.62))
    L.path("indices", " ".join(poly(inset(s, 1.2)) for s in shapes.values()), FRAME)
    # The frames' inner bevel, darker on one side, then the lume.
    L.path("indices", " ".join(poly(inset(s, 4.5)) for s in shapes.values()), shade(FRAME, 0.45))
    lume = []
    for h, s in shapes.items():
        if h == 0:
            for side in (-1, 1):
                lume.append(poly(clockwise(along(0, [(side * 9, 282), (side * 9, 377), (side * 48, 377), (side * 43, 282)]))))
        else:
            lume.append(poly(inset(s, 6.0)))
    L.path("lume", " ".join(lume), LUME)
    # The double index's dark middle bar, with steel edges.
    L.path("indices", poly(clockwise(along(0, [(-12, 282), (-12, 377), (12, 377), (12, 282)]))), FRAME)
    L.path("fixed", poly(clockwise(along(0, [(-9, 284), (-9, 375), (9, 375), (9, 284)]))), "#FF15171A")
    # A shine along one side of each lume bar.
    L.path("fixed", " ".join(poly(clockwise(along(h * 30, [(-w / 2 + 6, INDEX_R[0] + 7), (-w / 2 + 6, INDEX_R[1] - 7),
                                                           (-w / 2 + 11, INDEX_R[1] - 7), (-w / 2 + 11, INDEX_R[0] + 7)])))
                             for h, w in ((h, INDEX_W[0]) for h in shapes if h not in (0, 3, 6))), "#30FFFFFF")


# --- Hands ---------------------------------------------------------------------------------------------

def rel(points):
    return poly([(x, -y) for x, y in points])


def both(right):
    return rel(right + [(-x, y) for x, y in reversed(right)])


EDGE = "#FFF6F7F8"


def framed(h, outline, lume_outline):
    """Steel with a polished rim (lighter on the left) round a lume inlay."""
    h.path("hands", both([(x + 1.4, y) for x, y in outline]), shade(HAND, 0.55))
    h.path("hands", both(outline), EDGE)
    h.path("hands", rel([(0, outline[0][1])] + outline + [(0, outline[-1][1])]), shade(HAND, 0.8))
    h.path("lume", both(lume_outline), LUME)


def hour_hand():
    h = dialkit.Hand(DEFAULTS, 216 * K)
    # The tail, with its lume block.
    framed(h, [(0, -104), (20, -100), (25, -52), (10, -16)], [(0, -96), (16, -93), (19, -58), (0, -58)])
    framed(h, [(0, -14), (10, -16), (13, 40), (17, 52), (15, 194), (0, 214)], [(0, 58), (11.5, 58), (11, 190), (0, 206)])
    h.path("hands", circle(22), shade(HAND, 0.5))
    h.path("hands", circle(20), shade(HAND, 0.78))
    return h


def minute_hand():
    h = dialkit.Hand(DEFAULTS, 300 * K)
    framed(h, [(0, -108), (18, -104), (23, -56), (9, -20)], [(0, -100), (14, -97), (17, -62), (0, -62)])
    framed(h, [(0, -18), (9, -20), (12, 50), (14, 62), (11.5, 280), (0, 299)], [(0, 68), (9, 68), (8, 276), (0, 291)])
    h.path("hands", circle(16), shade(HAND, 0.55))
    h.path("hands", circle(14), shade(HAND, 0.8))
    return h


CAP_EXTENT = 27 * K


def cap():
    h = dialkit.Hand(DEFAULTS, CAP_EXTENT)
    h.path("hands", circle(26), shade(HAND, 0.22))
    h.path("hands", circle(24), shade(HAND, 0.36))
    h.path("hands", circle(13), shade(HAND, 0.5))
    h.path("hands", circle(10), shade(HAND, 0.3))
    h.path("hands", circle(4), shade(HAND, 0.5))
    return h


def hand_parts():
    hour, minute = hour_hand(), minute_hand()
    return [("hour", hour, "hands"), ("hour", hour, "lume"), ("minute", minute, "hands"), ("minute", minute, "lume")]


# --- The displays' characters --------------------------------------------------------------------------------

def dot_rows(ch):
    """A character's rows as 5-bit masks, bit 4 the leftmost column."""
    return [int(row.ljust(5, ".").replace("#", "1").replace(".", "0"), 2) for row in DOT_CHARS[ch]]


def dots(text):
    out = []
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        for r, row in enumerate(dot_rows(ch)):
            for c in range(5):
                if row & (1 << (4 - c)):
                    x = DOT_X[i] + c * DOT_PITCH[0] - r * DOT_LEAN
                    y = DOT_TOP + r * DOT_PITCH[1]
                    out.append(poly([(x, y), (x + DOT_SIZE[0], y), (x + DOT_SIZE[0], y + DOT_SIZE[1]), (x, y + DOT_SIZE[1])]))
    return " ".join(out)


SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
            "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def segment_digit(ch, x0, y0, scale=1.0):
    """A segment digit with its box's top left at (x0, y0), in photo pixels (scaled for the wheel)."""
    w, h, t, g = DIGIT_W * scale, DIGIT_H * scale, DIGIT_T * scale, DIGIT_GAP * scale
    m = t / 2

    def horiz(y):
        return [(x0 + g, y), (x0 + g + m, y - m), (x0 + w - g - m, y - m), (x0 + w - g, y), (x0 + w - g - m, y + m), (x0 + g + m, y + m)]

    def vert(x, ya, yb):
        return [(x, ya + g), (x + m, ya + g + m), (x + m, yb - g - m), (x, yb - g), (x - m, yb - g - m), (x - m, ya + g + m)]
    segs = {"a": horiz(y0 + m), "g": horiz(y0 + h / 2), "d": horiz(y0 + h - m),
            "f": vert(x0 + m, y0 + m, y0 + h / 2), "e": vert(x0 + m, y0 + h / 2, y0 + h - m),
            "b": vert(x0 + w - m, y0 + m, y0 + h / 2), "c": vert(x0 + w - m, y0 + h / 2, y0 + h - m)}
    return [segs[s] for s in SEGMENTS[ch]]


def seconds_digits():
    """One square drawable per digit, white, centred in its cell, for the wheel; the app tints the wheel."""
    out = {}
    s = K * UNIT_DP                                   # dp per photo pixel at the hands' scale
    cell = SEC_CELL
    for n in range(10):
        shapes = segment_digit(str(n), (cell - DIGIT_W) / 2, (cell - DIGIT_H) / 2)
        d = " ".join("M" + " L".join(f"{f(x)},{f(y)}" for x, y in p) + " Z" for p in shapes)
        out[n] = ('<?xml version="1.0" encoding="utf-8"?>\n'
                  f"<!-- Generated by {TOOL}. Do not edit by hand. -->\n"
                  '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
                  f'    android:width="{f(cell * s)}dp"\n    android:height="{f(cell * s)}dp"\n'
                  f'    android:viewportWidth="{f(cell)}"\n    android:viewportHeight="{f(cell)}">\n'
                  + dialkit.path_xml(d, "#FFFFFFFF") + "</vector>\n")
    return out


def seconds_wheel():
    """Layer-list XML: every second's two digits at their place on the wheel (see gen_world.seconds_wheel).

    In photo pixels, the wheel's centre is SEC_WHEEL_R above the digits' middle, and the hand turns 6 degrees a
    second, so each second's digits are turned back by as much to stand upright in the window."""
    s = K * UNIT_DP
    size = 2 * (SEC_WHEEL_R + SEC_CELL)
    c = size / 2
    items = [f'    <item android:width="{round(size * s)}dp" android:height="{round(size * s)}dp" '
             f'android:drawable="@android:color/transparent" />']
    mid_x = SEC_X + SEC_PITCH / 2 + DIGIT_W / 2
    for sec in range(60):
        turn = -6 * sec
        a = math.radians(turn)
        for digit, left in ((sec // 10, SEC_X), (sec % 10, SEC_X + SEC_PITCH)):
            x, y = left + DIGIT_W / 2 - mid_x, SEC_WHEEL_R
            px = x * math.cos(a) - y * math.sin(a)
            py = x * math.sin(a) + y * math.cos(a)
            items.append(
                f'    <item android:left="{f((c + px - SEC_CELL / 2) * s)}dp" android:top="{f((c + py - SEC_CELL / 2) * s)}dp" '
                f'android:width="{f(SEC_CELL * s)}dp" android:height="{f(SEC_CELL * s)}dp">'
                f'<rotate android:drawable="@drawable/circuit_sec_{digit}" android:fromDegrees="{turn}" '
                f'android:toDegrees="{turn}" android:pivotX="50%" android:pivotY="50%" /></item>')
    xml = (f'<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by {TOOL}: do not edit. -->\n'
           '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n'
           + "\n".join(items) + "\n</layer-list>\n")
    return xml, size


def frame_shape(size_dp):
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            f"<!-- Generated by {TOOL}: do not edit. -->\n"
            '<!-- Transparent AnalogClock dial: fixes the size the wheel is scaled from. -->\n'
            '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">\n'
            '    <solid android:color="@android:color/transparent" />\n'
            f'    <size android:width="{f(size_dp)}dp" android:height="{f(size_dp)}dp" />\n</shape>\n')


def sec_digits_path(text):
    return " ".join(poly(p) for i, ch in enumerate(text) for p in segment_digit(ch, SEC_X + i * SEC_PITCH, SEC_TOP))


# --- Badge (only drawn by the app and the website when it has text; here for the sample preview) -------------

def badge_body(letter, flip=True):
    """The badge with its letter upside down (the app's default) or upright. The letter is thinned by stroking its
    edges in the badge's red, which is close enough for a preview; the app and the website cut the edges away."""
    cx, cy, w, h, r = BADGE
    body = dialkit.path_xml(poly(rounded_rect(cx + 2, cy + 4, w, h, r)), "#66000000")
    body += dialkit.path_xml(poly(rounded_rect(cx, cy, w, h, r)), "#FF7D8288")
    body += dialkit.path_xml(poly(rounded_rect(cx, cy - 1, w - 3, h - 3, r - 1.5)), "#FFE8EBEE")
    body += dialkit.path_xml(poly(rounded_rect(cx, cy, w - 2 * BADGE_RIM, h - 2 * BADGE_RIM, r - BADGE_RIM)), "#FF8E1220")
    body += dialkit.path_xml(poly(rounded_rect(cx, cy - 1.5, w - 2 * BADGE_RIM - 3, h - 2 * BADGE_RIM - 5, r - BADGE_RIM - 1)),
                             ACCENT)
    thin = f(2 * BADGE_THIN * BADGE_CAP * K)
    shadow = text_path(BADGE_FONT, letter, cx + 1.5, cy + 2, BADGE_CAP, flip=flip)
    body += dialkit.path_xml(shadow, "#88000000") + dialkit.path_xml(shadow, stroke=ACCENT, stroke_w=thin, join_round=False)
    face = text_path(BADGE_FONT, letter, cx, cy, BADGE_CAP, flip=flip)
    body += dialkit.path_xml(face, "#FFF4F6F8") + dialkit.path_xml(face, stroke=ACCENT, stroke_w=thin, join_round=False)
    return body


# --- Output ----------------------------------------------------------------------------------------------

SAMPLE = {"badge": "H", "brand": "VELOCITY", "sub": "GRAND PRIX"}


def preview_body(layers, parts, cap_body, at=(304.3, 51.6), day="SU30", sec="36", sample=False):
    """The whole face at 10:08:36, in the default colours, for the widget picker."""
    body = "".join(r[2] for r in layers.runs)
    texts = {k: v for k, v, *_ in TEXT}
    if sample:
        texts.update(SAMPLE)
        body += badge_body(SAMPLE["badge"], flip="--upright" not in sys.argv)
    for key, _, name, capv, (x, y), width, rot, skew, section in TEXT:
        if texts[key]:
            body += dialkit.path_xml(text_path(name, texts[key], x, y, capv, rot, skew, width=width), DEFAULTS[section])
    body += dialkit.path_xml(dots(day) + " " + sec_digits_path(sec), LCD_INK)
    angles = {"hour": at[0], "minute": at[1]}
    for part, h, section in parts:
        body += (f'    <group android:rotation="{angles[part]}" android:pivotX="{f(C)}" android:pivotY="{f(C)}">\n'
                 + h.parts[section][1] + "    </group>\n")
    return body + cap_body


def web_text(name, capv, y):
    """Size and baseline offset for the website, whose SVG text is centred on the font's ascent and descent."""
    tt = font(name)
    upm, hhea = tt.font["head"].unitsPerEm, tt.font["hhea"]
    size = capv * K * upm / (tt.y_max - tt.y_min)
    return {"y": round(C + y * K + capv * K / 2 - (hhea.ascent + hhea.descent) / 2 / upm * size, 2), "size": round(size, 2),
            "font": WEB_FONTS[name]}


def cap_ratio(name):
    tt = font(name)
    return (tt.y_max - tt.y_min) / tt.font["head"].unitsPerEm


def web(layers, parts, cap_grey):
    labels = dialkit.web_labels(os.path.join(RES, "values", "strings.xml"), LABELS)
    hands = {}
    for part, h, section in parts:
        hands[part] = hands.get(part, "") + svg(h.parts[section][0], section)
    texts = []
    for key, _, name, capv, (x, y), width, rot, skew, section in TEXT:
        t = {"key": key, "x": round(C + x * K, 2), "anchor": "middle", "maxW": round(width * K * 0.94, 2), **web_text(name, capv, y),
             "section": section}
        cx, cy = round(C + x * K, 2), round(C + y * K, 2)
        transform = []
        if rot:
            transform.append(f"rotate({f(rot)} {f(cx)} {f(cy)})")
        if skew:
            transform.append(f"translate({f(cx)} {f(cy)}) skewX({f(math.degrees(math.atan(skew)))}) translate({f(-cx)} {f(-cy)})")
        if transform:
            t["transform"] = " ".join(transform)
        texts.append(t)
    cx, cy, w, h, r = BADGE
    digits = {str(n): " ".join("M" + " L".join(f"{f(x * K)},{f(y * K)}" for x, y in p) + " Z" for p in segment_digit(str(n), 0, 0))
              for n in range(10)}
    return {"sections": [{"key": k, "label": labels[k], "defaultColor": "#" + v[3:].lower()} for k, v in DEFAULTS.items()],
            "viewBox": " ".join(map(f, BOX)),
            "dial": "".join(svg(grey, section if section != "fixed" else False) for section, grey, _ in layers.runs),
            "hands": {**hands, "cap": svg(cap_grey, "hands")},
            "texts": texts,
            "badge": {"x": round(C + cx * K, 2), "y": round(C + cy * K, 2), "w": round(w * K, 2), "h": round(h * K, 2),
                      "r": round(r * K, 2), "rim": round(BADGE_RIM * K, 2), "font": WEB_FONTS[BADGE_FONT],
                      "size": round(BADGE_CAP * K / cap_ratio(BADGE_FONT), 2), "cap": round(BADGE_CAP * K, 2),
                      "thin": round(BADGE_THIN * BADGE_CAP * K, 3)},
            "lcd": {"x": [round(x * K, 2) for x in DOT_X], "y": round(DOT_TOP * K, 2),
                    "pitch": [round(v * K, 3) for v in DOT_PITCH], "dot": [round(v * K, 3) for v in DOT_SIZE],
                    "lean": round(DOT_LEAN * K, 3), "section": "lcd_ink", "ink": "#" + LCD_INK[3:].lower(),
                    "chars": {ch: dot_rows(ch) for ch in DOT_CHARS}},
            "seg": {"x": [round(C + (SEC_X + i * SEC_PITCH) * K, 2) for i in range(2)], "y": round(C + SEC_TOP * K, 2),
                    "digits": digits, "section": "lcd_ink"}}


def java_geometry(path, wheel_size):
    def units(v):
        return f"{v * K:.2f}f"

    rows = [
        "package io.github.rijumone.wristless;", "",
        f"/** Generated by {TOOL}: do not edit. Where Circuit's text, badge, day and date and seconds go, in units",
        " * round the pivot (y down), and the size of the square the face fills. */",
        "final class CircuitGeometry {", "",
        f"    static final float VIEW = {VIEW:.1f}f;",
        f"    static final float CAP_UNITS = {2 * CAP_EXTENT:.2f}f;", "",
        "    /** The printed lines: where, how large, the widest, and their turn and slant. */",
        "    static final CircuitFace.Label[] LABELS = {"]
    ids = {"left6": "text_left6", "right6": "text_right6"}
    for key, _, name, capv, (x, y), width, rot, skew, section in TEXT:
        rows.append(f"            new CircuitFace.Label(R.id.{ids.get(key, 'text_' + key)}, R.font.{name}, "
                    f"DialTexts.{SLOTS[key]}, {units(x)}, {units(y)},")
        rows.append(f"                    {units(capv)}, {units(width)}, {rot:.1f}f, {skew}f, \"{section}\"),")
    cx, cy, w, h, r = BADGE
    rows += ["    };", "",
             "    /** The badge: its middle, size, corner radius, rim and letter height, and how much of the letter's",
             "     * cap height is cut from each side of its strokes. */",
             f"    static final float BADGE_X = {units(cx)};", f"    static final float BADGE_Y = {units(cy)};",
             f"    static final float BADGE_W = {units(w)};", f"    static final float BADGE_H = {units(h)};",
             f"    static final float BADGE_R = {units(r)};", f"    static final float BADGE_RIM = {units(BADGE_RIM)};",
             f"    static final float BADGE_CAP = {units(BADGE_CAP)};",
             f"    static final float BADGE_THIN = {BADGE_THIN}f;", "",
             "    /** The day and date in dots: each character's first column, the top row, pitch, dot size and lean. */",
             "    static final float[] DOT_X = {" + ", ".join(units(x) for x in DOT_X) + "};",
             f"    static final float DOT_TOP = {units(DOT_TOP)};",
             f"    static final float DOT_PITCH_X = {DOT_PITCH[0] * K:.3f}f;", f"    static final float DOT_PITCH_Y = {DOT_PITCH[1] * K:.3f}f;",
             f"    static final float DOT_W = {DOT_SIZE[0] * K:.3f}f;", f"    static final float DOT_H = {DOT_SIZE[1] * K:.3f}f;",
             f"    static final float DOT_LEAN = {DOT_LEAN * K:.3f}f;",
             "    /** Rows top to bottom, bit 4 the leftmost dot. */",
             f'    static final String DOT_CHARS = "{"".join(DOT_CHARS)}";',
             "    static final int[][] DOT_ROWS = {"]
    for ch in DOT_CHARS:
        rows.append("            {" + ", ".join(f"0b{v:05b}" for v in dot_rows(ch)) + f"}},  // {ch}")
    l, t, rr, b = SEC_WIN
    rows += ["    };", "",
             "    /** The seconds: the window clipping the wheel (left, top, right, bottom), where the wheel's centre is from",
             "     * the window's, the wheel's size, and the dp per unit its drawables are made at. */",
             "    static final float[] SEC_WIN = {" + ", ".join(units(v) for v in (l, t, rr, b)) + "};",
             f"    static final float SEC_WHEEL_DX = {units(SEC_X + SEC_PITCH / 2 + DIGIT_W / 2 - (l + rr) / 2)};",
             f"    static final float SEC_WHEEL_DY = {units(SEC_TOP + DIGIT_H / 2 - SEC_WHEEL_R - (t + b) / 2)};",
             f"    static final float SEC_WHEEL_SIZE = {units(wheel_size)};",
             f"    static final float SEC_UNIT_DP = {UNIT_DP:.4f}f;", "",
             "    private CircuitGeometry() {", "    }", "}", ""]
    with open(path, "w") as fh:
        fh.write("\n".join(rows))


def write(name, body, **kwargs):
    with open(os.path.join(OUT, name + ".xml"), "w") as fh:
        fh.write(dialkit.vector(body, SIZE_DP, VIEW, tool=TOOL, **kwargs))


def main():
    layers = dialkit.Layers(DEFAULTS)
    pushers(layers)
    case(layers)
    inserts(layers)
    bezel(layers)
    dial(layers)
    flange(layers)
    subdial(layers)
    minute_ring(layers)
    indices(layers)
    names = layers.write(OUT, "circuit_dial", SIZE_DP, TOOL, viewport=VIEW, box=BOX)
    dialkit.remove_stale(OUT, "circuit_dial", {n for n, _ in names})
    os.remove(os.path.join(OUT, "circuit_dial_full.xml"))   # the picker shows circuit_preview instead
    longest = max(len(p.split('"')[0]) for _, grey, _ in layers.runs for p in grey.split('android:pathData="')[1:])
    if longest > 25000:
        raise SystemExit(f"a path has {longest} characters; keep them well under aapt's 32K")

    parts, hp = [], hand_parts()
    for part, h, section in hp:
        name = f"circuit_{part}_{section}"
        write(name, h.parts[section][0], extent=h.extent)
        parts.append((part, name, section))
    cap_grey, cap_real = cap().parts["hands"]
    write("circuit_cap", cap_grey, extent=CAP_EXTENT)
    write("circuit_preview", preview_body(layers, hp, cap_real), box=BOX)
    for n, xml in seconds_digits().items():
        with open(os.path.join(OUT, f"circuit_sec_{n}.xml"), "w") as fh:
            fh.write(xml)
    wheel, wheel_size = seconds_wheel()
    with open(os.path.join(OUT, "circuit_sec_wheel.xml"), "w") as fh:
        fh.write(wheel)
    with open(os.path.join(OUT, "circuit_sec_frame.xml"), "w") as fh:
        fh.write(frame_shape(wheel_size * K * UNIT_DP))
    with open(os.path.join(RES, "layout", "circuit_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "CircuitArt.java"), "CircuitArt", TOOL, names, parts, DEFAULTS, LABELS)
    java_geometry(os.path.join(JAVA, "CircuitGeometry.java"), wheel_size)
    dialkit.write_web_face(DOCS_DATA, "circuit", web(layers, hp, cap_grey))
    if "--svg" in sys.argv:
        with open(sys.argv[sys.argv.index("--svg") + 1], "w") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(f, BOX))}" width="1212" height="1212">'
                     f'{svg(preview_body(layers, hp, cap_real, sample="--text" in sys.argv))}</svg>\n')
    print("wrote", len(names), "dial layers and", len(parts), "hand parts; longest path", longest)


if __name__ == "__main__":
    main()
