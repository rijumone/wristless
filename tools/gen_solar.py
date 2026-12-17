#!/usr/bin/env python3
"""Generate the vector drawables for the "Solar" face.

A classic, unbranded steel analog-digital watch: a tonneau case with short lugs, side guards and three
pushers, a polished bezel, a black minute ring, a charcoal sunray dial with applied batons and a double
12, lumed hands, a thin seconds hand with a broad counterweight, and a small dot-matrix LCD with the
day and date.

Geometry is measured in the pixels of a 906 px wide reference photo, relative to the hands' pivot
(PX turns them into units of a 400x400 viewport centred on (200, 200)); every drawable shares it. The
lugs are cut a little short so the dial stays large. The dial is split into colour layers and the
hands into colour parts (see dialkit.py), so the app can recolour each section. The printed text, the
letters on the minute ring and the LCD's dots are drawn by the app (SolarFace.java) from the positions
in SolarGeometry.java, which this script writes too. It also writes the face's line in the website's
docs/watches-data.js. Run from the repo root:

    python3 tools/gen_solar.py [--svg preview.svg]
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
DOCS_DATA = os.path.join(HERE, "..", "docs", "watches-data.js")
APP_FONTS = os.path.join(RES, "font")
TOOL = "tools/gen_solar.py"
SIZE_DP = 600  # large intrinsic size: AnalogClock only scales down, never up
C = 200.0
PX = 0.43      # units per photo pixel
f = dialkit.f

# Default colours, sampled from the photo.
STEEL = "#FFC6C8CB"
RING = "#FF17181B"         # the minute ring
DIAL = "#FF4A4B59"         # the sunray's lit side; it is nearly black at the top and bottom
PRINT = "#FFE6E8EA"
SMALL_PRINT = "#FF8DA3AB"  # the blue-grey small print
INDEX = "#FFD5D8DB"
INDEX_DARK = "#FF8B8F94"
HAND = "#FFCDD0D4"
HAND_DARK = "#FF868A90"
LUME = "#FFF1F3F0"
SECONDS = "#FFA9ADB2"
LCD = "#FFCFCDBB"
INK = "#FF1B1C1A"

DEFAULTS = {
    "case": STEEL, "ring": RING, "dial": DIAL, "dial_print": PRINT, "small_print": SMALL_PRINT,
    "indices": INDEX, "lume": LUME, "hands": HAND, "seconds": SECONDS, "lcd": LCD,
}
LABELS = {
    "case": "color_case", "ring": "color_ring", "dial": "color_dial", "dial_print": "color_dial_print",
    "small_print": "color_small_print", "indices": "color_indices_batons", "lume": "color_lume",
    "hands": "color_hands", "seconds": "color_accent", "lcd": "color_lcd",
}
WEB_LABELS = {
    "case": "Case", "ring": "Minute ring", "dial": "Dial", "dial_print": "Dial markings & text",
    "small_print": "Small print", "indices": "Indices", "lume": "Lume", "hands": "Hands",
    "seconds": "Seconds hand", "lcd": "Display",
}

# Radii in units.
R_BEZEL = 392 * PX         # polished bezel, outer edge
R_RING = 363 * PX          # minute ring, outer edge
R_DIAL = 312 * PX
R_INDEX = 301 * PX         # outer ends of the batons
R_TICK_IN, R_TICK_OUT = 326 * PX, 348 * PX
# The letters on the ring stand in for the ticks of minutes 44 to 47.
RING_FIRST, RING_LAST = 44, 47
RING_CAP = 19 * PX

# The LCD: its outline, and its dots. A character is 5 x 7 dots.
LCD_SHAPE = [(-152, 142), (157, 142), (172, 157), (172, 192), (138, 233), (-138, 233), (-170, 192), (-170, 157)]
DOT_PITCH = (9.1 * PX, 7.6 * PX)
DOT_SIZE = (8.2 * PX, 6.7 * PX)
DOT_TOP = 164 * PX
CHAR_X = [x * PX for x in (-117, -62, 28, 83)]   # left edges: two letters, two digits

DOT_CHARS = {
    "0": "01110 10001 10001 10001 10001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111",
    "3": "11111 00001 00010 00110 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "W": "10001 10001 10001 10101 10101 11011 10001",
}

# Printed text: slot, font, box left, box width, centre of the capitals, cap height (units), alignment,
# colour section and default (as in strings.xml) for the website and the picker preview.
TEXTS = [
    ("brand", "archivo_expanded_bold", -50, 100, -147 * PX, 24 * PX, "CENTER", "dial_print", ""),
    ("sub", "tinos_bold", -40, 80, -114 * PX, 17 * PX, "CENTER", "dial_print", ""),
    ("upper", "archivo_expanded_bold", -50, 100, 79 * PX, 14.5 * PX, "CENTER", "dial_print", "RADIO SYNC"),
    ("lower", "archivo_expanded_semibold", -48, 96, 101.5 * PX, 12 * PX, "CENTER", "small_print", "SOLAR POWERED"),
    ("wt", "archivo_semibold", 12, 22, 126.5 * PX, 12.5 * PX, "CENTER", "small_print", "WT"),
    ("rcvd", "archivo_semibold", 35, 36, 126.5 * PX, 12.5 * PX, "CENTER", "small_print", "RCVD"),
]
RING_TEXT = "RIMW"         # clockwise, so it reads upwards at 9
WEB_FONTS = {"archivo_expanded_bold": "ArchivoExpandedBold", "archivo_expanded_semibold": "ArchivoExpandedSemibold",
             "archivo_semibold": "ArchivoSemibold", "tinos_bold": "TinosBold"}


def shade(colour, k):
    """The colour times k, per channel."""
    return "#FF" + "".join(f"{min(255, round(int(colour[i:i + 2], 16) * k)):02X}" for i in (3, 5, 7))


def white(alpha):
    return f"#{round(alpha * 255):02X}FFFFFF"


def black(alpha):
    return f"#{round(alpha * 255):02X}000000"


def poly(points):
    """Polygon from centre-relative points (x right, y down), in units."""
    return "M" + " L".join(f"{f(C + x)},{f(C + y)}" for x, y in points) + " Z"


def px(points):
    return [(x * PX, y * PX) for x, y in points]


def mirror(points):
    return [(-x, y) for x, y in points]


def flip(points):
    return [(x, -y) for x, y in points]


def circle(r, cx=0.0, cy=0.0):
    x, y = C + cx, C + cy
    return f"M{f(x - r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x + r)},{f(y)} A{f(r)},{f(r)} 0 1,0 {f(x - r)},{f(y)} Z"


def polar(r, deg):
    a = math.radians(deg)
    return r * math.sin(a), -r * math.cos(a)


def along(deg, pts):
    """Points given as (across, out) along the ray at deg, to centre-relative (x, y-down)."""
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)
    vx, vy = math.cos(a), math.sin(a)
    return [(t * vx + r * ux, t * vy + r * uy) for t, r in pts]


def bar(deg, r_in, r_out, w_in, w_out=None):
    w_out = w_in if w_out is None else w_out
    return poly(along(deg, [(-w_in / 2, r_in), (-w_out / 2, r_out), (w_out / 2, r_out), (w_in / 2, r_in)]))


def arc_piece(r_out, r_in, a0, a1):
    (x0, y0), (x1, y1) = polar(r_out, a0), polar(r_out, a1)
    (x2, y2), (x3, y3) = polar(r_in, a1), polar(r_in, a0)
    return (f"M{f(C + x0)},{f(C + y0)} A{f(r_out)},{f(r_out)} 0 0,1 {f(C + x1)},{f(C + y1)} "
            f"L{f(C + x2)},{f(C + y2)} A{f(r_in)},{f(r_in)} 0 0,0 {f(C + x3)},{f(C + y3)} Z")


def rounded(points, r):
    """A polygon (units, relative) with its corners rounded by quadratic curves over r."""
    n, d = len(points), []
    for i, (x, y) in enumerate(points):
        ends = []
        for qx, qy in (points[i - 1], points[(i + 1) % n]):
            length = math.hypot(qx - x, qy - y)
            k = min(r, length / 2) / length
            ends.append((x + (qx - x) * k, y + (qy - y) * k))
        (ax, ay), (bx, by) = ends
        d.append(f"{'L' if d else 'M'}{f(C + ax)},{f(C + ay)} Q{f(C + x)},{f(C + y)} {f(C + bx)},{f(C + by)}")
    return " ".join(d) + " Z"


def spans(points, x):
    """The vertical stretches of the polygon at x, as (top, bottom)."""
    ys = []
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        if (x0 <= x < x1) or (x1 <= x < x0):
            ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    ys.sort()
    return list(zip(ys[::2], ys[1::2]))


def brushing(points, rnd, inset=0.8, step=(0.7, 1.7)):
    """Vertical hairlines over a polygon: (darker, lighter) path data."""
    dark, light = [], []
    x, x1 = min(p[0] for p in points) + inset, max(p[0] for p in points) - inset
    while x < x1:
        w = rnd.uniform(0.2, 0.5)
        for top, bottom in spans(points, x + w / 2):
            if bottom - top > 2 * inset + 1:
                (dark if rnd.random() < 0.5 else light).append(
                    poly([(x, top + inset), (x + w, top + inset), (x + w, bottom - inset), (x, bottom - inset)]))
        x += rnd.uniform(*step)
    return " ".join(dark), " ".join(light)


# The case's right side, top to bottom, in photo pixels from the pivot; the left side mirrors it.
CUT = 460                  # where the lugs are cut
CASE_RIGHT = [(262, -CUT), (292, -385), (340, -290), (371, -200), (388, -120), (392, 0), (388, 120),
              (371, 200), (340, 290), (292, 385), (262, CUT)]
GUARD = [(386, -150), (419, -126), (430, -60), (433, 0), (430, 60), (419, 126), (386, 150)]
GUARD_FACE = [(388, -128), (411, -110), (421, -52), (423, 0), (421, 52), (411, 110), (388, 128)]
END_LINK = 196             # half the width of the bracelet's end link, between the lugs


def pusher(L, deg, lights):
    """A round-ended button on a collar, sticking out of the case along the ray at deg."""
    r = 428 * PX
    L.path("case", poly(along(deg, [(-12.5, r - 14), (-12.5, r + 4), (12.5, r + 4), (12.5, r - 14)])), shade(STEEL, 0.34))
    L.path("case", poly(along(deg, [(-11.5, r - 14), (-11.5, r + 3), (11.5, r + 3), (11.5, r - 14)])), shade(STEEL, 0.74))
    L.path("case", rounded(along(deg, [(-9.5, r + 2), (-9.5, r + 17), (9.5, r + 17), (9.5, r + 2)]), 4), shade(STEEL, 0.36))
    L.path("case", rounded(along(deg, [(-8.7, r + 2), (-8.7, r + 16.2), (8.7, r + 16.2), (8.7, r + 2)]), 3.6), shade(STEEL, 0.86))
    L.path("case", poly(along(deg, [(-8.7, r + 4), (-8.7, r + 6.2), (8.7, r + 6.2), (8.7, r + 4)])), shade(STEEL, 0.45))
    lights.append((poly(along(deg, [(-5.5, r + 7.4), (-5.5, r + 14.8), (-1, r + 14.8), (-1, r + 7.4)])), 0.5))


def flush(L, lights):
    """Draws the highlights collected as (path data, alpha), together: every switch between steel and
    highlights starts another layer."""
    for d, alpha in lights:
        L.path("fixed", d, white(alpha))
    lights.clear()


def case(L, rnd):
    lights = []
    for deg in (61.5, 120.5, 239.5):
        pusher(L, deg, lights)
    flush(L, lights)

    right = px(CASE_RIGHT)
    outline = right + mirror(right)[::-1]
    for side in (1, -1):
        g = [(side * x, y) for x, y in px(GUARD)]
        L.path("case", rounded(g, 5), shade(STEEL, 0.34))
    L.path("case", poly(outline), shade(STEEL, 0.34))

    # Side guards: a polished chamfer round a satin face.
    for side in (1, -1):
        g = [(side * (x - 2), y * 0.985) for x, y in px(GUARD)]
        L.path("case", rounded(g, 4.5), STEEL)
        lights.append((rounded(g, 4.5), 0.5 if side < 0 else 0.3))
    flush(L, lights)
    for side in (1, -1):
        L.path("case", rounded([(side * x, y) for x, y in px(GUARD_FACE)], 4), shade(STEEL, 0.8))

    # The body, then a polished chamfer along its outer edge and the satin top of each lug.
    body = [(x - math.copysign(1.0, x), y) for x, y in outline]
    L.path("case", poly(body), shade(STEEL, 0.95))
    L.path("fixed", poly(body), white(0.28))
    for sx in (1, -1):
        for sy in (1, -1):
            def q(points):
                return [(sx * x, sy * y) for x, y in points]
            # The satin top runs from the cut lug to where the bezel swells to the case's side.
            top = q(px([(END_LINK + 4, -CUT), (247, -CUT), (276, -378), (322, -288), (353, -200), (372, -110),
                        (374, -20), (300, -20), (END_LINK + 4, -300)]))
            level = 0.83 if sx < 0 else 0.76
            L.path("case", poly(top), shade(STEEL, level))
            dark, light = brushing(top, rnd)
            L.path("case", dark, shade(STEEL, level - 0.09))
            lights.append((light, 0.16))
            # A crease where the lug turns down towards the bracelet.
            L.path("case", poly(q(px([(END_LINK + 4, -CUT), (247, -CUT), (253, -444), (END_LINK + 4, -436)]))),
                   shade(STEEL, 0.6 if sy > 0 else 0.97))
    flush(L, lights)

    # End links of the bracelet between the lugs, cut off with them.
    for sy in (1, -1):
        link = [(x, sy * y) for x, y in px([(-END_LINK, -CUT), (END_LINK, -CUT), (END_LINK, -300), (-END_LINK, -300)])]
        L.path("case", poly(link), shade(STEEL, 0.28))
        inner = [(x * 0.985, y) for x, y in link]
        L.path("case", poly(inner), shade(STEEL, 0.7))
        dark, light = brushing(inner, rnd)
        L.path("case", dark, shade(STEEL, 0.62))
        lights.append((light, 0.14))
        # The raised middle link.
        for x in (-88, 88):
            L.path("case", poly([(a * PX, sy * b * PX) for a, b in
                                 ((x - 4, -CUT), (x + 4, -CUT), (x + 4, -380), (x - 4, -380))]), shade(STEEL, 0.36))
        lights.append((poly([(a * PX, sy * b * PX) for a, b in
                             ((-82, -CUT), (82, -CUT), (82, -446), (-82, -446))]), 0.3))
    flush(L, lights)


def bezel(L):
    """A narrow polished ring: reflections run round it, brightest at the upper left and lower right."""
    L.path("case", circle(R_BEZEL + 1.3), shade(STEEL, 0.3))
    L.path("case", circle(R_BEZEL), STEEL)
    levels, lights = {}, {}
    n = 120
    for i in range(n):
        a0, a1 = i * 360 / n, (i + 1.03) * 360 / n
        mid = (a0 + a1) / 2
        k = 0.72 + 0.34 * math.cos(math.radians(2 * (mid - 315))) + 0.16 * math.cos(math.radians(5 * mid + 40))
        piece = arc_piece(R_BEZEL - 0.5, R_RING + 4.2, a0, a1)
        if k <= 1:
            levels.setdefault(round(max(k, 0.42) * 25) / 25, []).append(piece)
        else:
            lights.setdefault(round((k - 1) * 2.4 * 20) / 20, []).append(piece)
    for level in sorted(levels):
        L.path("case", " ".join(levels[level]), shade(STEEL, level))
    for level in sorted(lights):
        if level:
            L.path("fixed", " ".join(lights[level]), white(min(0.85, level)))
    # The inner lip, lit all round, and its shadow on the ring.
    L.path("case", circle(R_RING + 4.4), shade(STEEL, 0.5))
    L.path("case", circle(R_RING + 3.4), STEEL)
    L.path("fixed", circle(R_RING + 3.4), white(0.45))
    L.path("case", circle(R_RING + 1.4), shade(STEEL, 0.42))


def minute_ring(L):
    L.path("ring", circle(R_RING), shade(RING, 0.55))
    L.path("ring", circle(R_RING - 1.6), RING)
    ticks = []
    for m in range(60):
        if m % 30 == 0 or RING_FIRST <= m <= RING_LAST:
            continue
        if m % 5 == 0:
            ticks.append(bar(m * 6, R_TICK_IN - 0.4, R_TICK_OUT + 0.4, 2.5))
        else:
            ticks.append(bar(m * 6, R_TICK_IN + 1.4, R_TICK_OUT - 0.2, 1.05))
    L.path("dial_print", " ".join(ticks), PRINT)
    # Pointed plots at 12 and 6, wider towards the rim.
    L.path("lume", " ".join(bar(a, 324 * PX, 353 * PX, 7.2, 12) for a in (0, 180)), LUME)


def dial_plate(L, rnd):
    """A sunray: lit to the left and, less, to the right; nearly black above and below."""
    L.path("ring", circle(R_DIAL + 1.1), shade(RING, 0.35))
    L.path("dial", circle(R_DIAL), shade(DIAL, 0.5))
    wedges = {}
    n = 144
    for i in range(n):
        a0, a1 = i * 360 / n, (i + 1.05) * 360 / n
        mid = (a0 + a1) / 2
        left = max(0.0, math.cos(math.radians(mid - 258))) ** 2
        right = max(0.0, math.cos(math.radians(mid - 74))) ** 2
        level = round(0.36 + 0.64 * left + 0.46 * right, 2)
        level = round(level / 0.04) * 0.04
        (x0, y0), (x1, y1) = polar(R_DIAL, a0), polar(R_DIAL, a1)
        wedges.setdefault(round(min(1.0, level), 2), []).append(
            f"M{f(C)},{f(C)} L{f(C + x0)},{f(C + y0)} A{f(R_DIAL)},{f(R_DIAL)} 0 0,1 {f(C + x1)},{f(C + y1)} Z")
    for level in sorted(wedges):
        L.path("dial", " ".join(wedges[level]), shade(DIAL, level))
    dark, light = [], []
    for _ in range(300):
        a, w = rnd.uniform(0, 360), rnd.uniform(0.2, 0.55)
        (dark if rnd.random() < 0.5 else light).append(poly([(0, 0), polar(R_DIAL - 0.2, a - w / 2), polar(R_DIAL - 0.2, a + w / 2)]))
    L.path("fixed", " ".join(dark), black(0.1))
    L.path("fixed", " ".join(light), white(0.045))


def lcd(L):
    # The window's black surround, stepped up on the right behind the two labels.
    surround = [(-164, 132), (22, 132), (36, 113), (166, 113), (184, 134), (184, 197), (145, 243), (-145, 243),
                (-182, 197), (-182, 150)]
    L.path("small_print", rounded(px(surround), 3), shade(SMALL_PRINT, 0.5))
    grown = [(x * 0.988, 178 + (y - 178) * 0.975) for x, y in surround]
    L.path("ring", rounded(px(grown), 2.6), RING)
    L.path("lcd", rounded(px(LCD_SHAPE), 3.4), shade(LCD, 0.62))
    inner = [(x * 0.988, 188 + (y - 188) * 0.965) for x, y in LCD_SHAPE]
    L.path("lcd", rounded(px(inner), 3), LCD)
    # The glass is a little darker under its top edge.
    L.path("lcd", poly(px([(-150, 144), (155, 144), (167, 155), (-165, 155)])), shade(LCD, 0.88))
    # The reception mark, hanging from the top edge under its label.
    L.path("fixed", poly(px([(104, 141), (153, 141), (153, 155), (128, 155), (128, 150), (104, 150)])), INK)


def indices(L):
    lit, dark, edge, lume = [], [], [], []

    def baton(deg, r_in, r_out, w_in, w_out, shift_in=0.0, shift_out=0.0, strip=0.42):
        a, b = shift_in, shift_out
        edge.append(poly(along(deg, [(a - w_in / 2, r_in), (b - w_out / 2, r_out), (b + w_out / 2, r_out), (a + w_in / 2, r_in)])))
        halves = [along(deg, [(a - w_in / 2, r_in), (b - w_out / 2, r_out), (b, r_out), (a, r_in)]),
                  along(deg, [(a, r_in), (b, r_out), (b + w_out / 2, r_out), (a + w_in / 2, r_in)])]
        # The facet that faces up and left catches the light.
        halves.sort(key=lambda h: sum(0.4 * x + y for x, y in h))
        lit.append(poly(halves[0]))
        dark.append(poly(halves[1]))
        lume.append(poly(along(deg, [(a - w_in * strip / 2, r_in + 2.2), (b - w_out * strip / 2, r_out - 2),
                                     (b + w_out * strip / 2, r_out - 2), (a + w_in * strip / 2, r_in + 2.2)])))

    for h in (1, 2, 3, 4, 8, 9, 10, 11):
        baton(h * 30, 216 * PX, R_INDEX, 8.4, 11)
    for h in (5, 7):                       # cut short by the LCD
        baton(h * 30, 272 * PX, R_INDEX, 10, 11)
    baton(180, 246 * PX, R_INDEX, 11, 11.6)
    for side in (-1, 1):                   # the double 12
        baton(0, 209 * PX, R_INDEX, 10.6, 12.2, side * 6.4, side * 7.2)
    L.path("indices", " ".join(edge), stroke=shade(INDEX, 0.3), stroke_w="1.2")
    L.path("indices", " ".join(dark), INDEX_DARK)
    L.path("indices", " ".join(lit), INDEX)
    L.path("lume", " ".join(lume), LUME)


def dial():
    L = dialkit.Layers(DEFAULTS)
    rnd = random.Random(11)
    case(L, rnd)
    bezel(L)
    minute_ring(L)
    dial_plate(L, rnd)
    lcd(L)
    indices(L)
    return L


def rel(points):
    """Polygon from hand points (x across, y up towards the tip)."""
    return poly([(x, -y) for x, y in points])


def faceted(h, section, right_side, light, dark):
    """A symmetric shape given by its right side (tail to tip): outlined, lit, its right half shaded."""
    whole = right_side + [(-x, y) for x, y in reversed(right_side)]
    h.path(section, rel(whole), light, stroke=shade(light, 0.35), stroke_w="0.8")
    h.path(section, rel([(0, right_side[0][1])] + right_side + [(0, right_side[-1][1])]), dark)


def symmetric(right_side):
    return rel(right_side + [(-x, y) for x, y in reversed(right_side)])


def hour_hand():
    """A baton a little wider towards its blunt point, with a flared tail."""
    h = dialkit.Hand(DEFAULTS, 82)
    faceted(h, "hands", [(7.6, -29), (4.9, -3), (4.9, 4), (6.5, 66), (0.8, 79), (0, 79.2)], HAND, HAND_DARK)
    h.path("lume", symmetric([(2.3, 15), (3.5, 64.5), (0, 71)]), LUME)
    return h


def minute_hand():
    h = dialkit.Hand(DEFAULTS, 122)
    faceted(h, "hands", [(6.8, -27), (4.3, -3), (4.3, 4), (5.6, 60), (4.7, 105), (0.6, 119.8), (0, 120)], HAND, HAND_DARK)
    h.path("lume", symmetric([(2, 15), (3, 60), (2.4, 103.5), (0, 111)]), LUME)
    return h


def seconds_hand():
    """A hairline with a counterweight that widens to a slanted end."""
    h = dialkit.Hand(DEFAULTS, 122)
    h.path("seconds", rel([(1.6, -3), (5.2, -35), (0.6, -43), (-5.2, -37), (-1.6, -3)]), SECONDS,
           stroke=shade(SECONDS, 0.35), stroke_w="0.7")
    h.path("seconds", rel([(0, -3), (1.6, -3), (5.2, -35), (0.6, -43)]), shade(SECONDS, 0.72))
    h.path("seconds", symmetric([(1.5, -4), (0.95, 20), (0.45, 120.5)]), SECONDS)
    h.path("seconds", circle(5.6), SECONDS, stroke=shade(SECONDS, 0.35), stroke_w="0.7")
    return h


CAP_EXTENT = 7


def cap():
    """The hub on top of every hand: round, so it is a still image."""
    h = dialkit.Hand(DEFAULTS, CAP_EXTENT)
    h.path("seconds", circle(5.3), SECONDS, stroke=shade(SECONDS, 0.35), stroke_w="0.7")
    h.path("seconds", circle(3.4), shade(SECONDS, 0.8), stroke=shade(SECONDS, 0.55), stroke_w="0.5")
    h.path("seconds", circle(1.2), shade(SECONDS, 0.4))
    return h


def hand_parts():
    hour, minute, second = hour_hand(), minute_hand(), seconds_hand()
    return [("hour", hour, "hands"), ("hour", hour, "lume"),
            ("minute", minute, "hands"), ("minute", minute, "lume"),
            ("second", second, "seconds")]


# --- what the app draws itself, for the previews -------------------------------------------------

def numerals(font, cap_height):
    return dialkit.Numerals(os.path.join(APP_FONTS, font + ".ttf"), cap_height, ref="H")


def text_paths():
    """The default print as (path data, colour)."""
    out = []
    for _, font, left, width, y, cap_h, align, section, text in TEXTS:
        if text:
            out.append((numerals(font, cap_h).path(text, C + left + width / 2, C + y, 0), DEFAULTS[section]))
    ring = numerals("archivo_semibold", RING_CAP)
    for i, ch in enumerate(RING_TEXT):
        a = (RING_FIRST + i) * 6
        x, y = polar((R_TICK_IN + R_TICK_OUT) / 2, a)
        out.append((ring.path(ch, C + x, C + y, a), PRINT))
    return out


def dots(text):
    d = []
    for ch, x0 in zip(text, CHAR_X):
        for r, row in enumerate(DOT_CHARS.get(ch, "").split()):
            for c, on in enumerate(row):
                if on == "1":
                    x, y = x0 + c * DOT_PITCH[0], DOT_TOP + r * DOT_PITCH[1]
                    d.append(poly([(x, y), (x + DOT_SIZE[0], y), (x + DOT_SIZE[0], y + DOT_SIZE[1]), (x, y + DOT_SIZE[1])]))
    return " ".join(d)


def full_face(layers, parts, cap_hand, angles=(305.5, 50.7, 216.9), lcd_text="SU30"):
    """The whole face in its default colours, at the photo's time and date: a static picture."""
    body = "".join(r[2] for r in layers.runs)
    body += "".join(dialkit.path_xml(d, colour) for d, colour in text_paths())
    body += dialkit.path_xml(dots(lcd_text), INK)
    for part, angle in zip(("hour", "minute", "second"), angles):
        hand = next(h for p, h, _ in parts if p == part)
        body += (f'    <group android:rotation="{angle}" android:pivotX="{f(C)}" android:pivotY="{f(C)}">\n'
                 + "".join(hand.parts[s][1] for s in hand.parts) + "    </group>\n")
    return body + "".join(cap_hand.parts[s][1] for s in cap_hand.parts)


def svg_paths(body, section=None):
    """Android path XML as SVG; with a section, marked so the website can tint it."""
    out = []
    for m in re.finditer(r"<path\s+(.*?)/>", body, re.S):
        a = dict(re.findall(r'android:(\w+)="([^"]*)"', m.group(1)))
        attrs = [f'd="{a["pathData"]}"']
        mark = f' data-sec="{section}"' if section and section != "fixed" else ""
        if "fillColor" not in a:
            attrs.append('fill="none"')
        for key, svg in (("fillColor", "fill"), ("strokeColor", "stroke")):
            if key in a:
                c = a[key].lower()
                attrs.append(f'{svg}="#{c[3:]}"' + (f' data-orig-{svg}="#{c[3:]}"' if mark else ""))
                if c[1:3] != "ff":
                    attrs.append(f'{svg}-opacity="{int(c[1:3], 16) / 255:.3f}"')
        if "strokeWidth" in a:
            attrs.append(f'stroke-width="{a["strokeWidth"]}" stroke-linejoin="round"')
        if a.get("fillType") == "evenOdd":
            attrs.append('fill-rule="evenodd"')
        out.append("<path " + " ".join(attrs) + mark + "/>")
    return "".join(out)


def svg_preview(path, body):
    body = re.sub(r'<group android:rotation="([^"]*)"[^>]*>', rf'<g transform="rotate(\1 {C} {C})">', body)
    parts = re.split(r"(<g transform[^>]*>|</group>)", body)
    svg = "".join(p if p.startswith("<g ") else "</g>" if p == "</group>" else svg_paths(p) for p in parts)
    with open(path, "w") as fh:
        fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="900" height="900">{svg}</svg>\n')


def web_texts():
    """Text positions for the website, whose SVG text is centred on the font's ascent and descent."""
    out = []
    for key, font, left, width, y, cap_h, align, section, _ in TEXTS:
        tt = numerals(font, 1).font
        upm, hhea = tt["head"].unitsPerEm, tt["hhea"]
        size = cap_h * upm / tt["OS/2"].sCapHeight
        out.append({"key": key, "x": round(C + left + width / 2, 2),
                    "y": round(C + y + cap_h / 2 - (hhea.ascent + hhea.descent) / 2 / upm * size, 2),
                    "size": round(size, 2), "font": WEB_FONTS[font], "section": section})
    return out


def web_data(layers, hp, cap_hand):
    """Writes this face's line of docs/watches-data.js; every other line stays as it is."""
    hands = {}
    for part, hand, _ in hp:
        hands[part] = "".join(svg_paths(hand.parts[s][0], s) for s in hand.parts)
    hands["cap"] = "".join(svg_paths(cap_hand.parts[s][0], s) for s in cap_hand.parts)
    ring_font = numerals("archivo_semibold", 1).font
    ring_os2 = ring_font["OS/2"]
    data = {
        "sections": [{"key": s, "label": WEB_LABELS[s], "defaultColor": "#" + c[3:].lower()} for s, c in DEFAULTS.items()],
        "dial": "".join(svg_paths(grey, section) for section, grey, _ in layers.runs),
        "hands": hands,
        "texts": web_texts(),
        "ring": {"first": RING_FIRST, "last": RING_LAST, "r": round((R_TICK_IN + R_TICK_OUT) / 2, 2),
                 "cap": round(RING_CAP, 2), "capRatio": round(ring_os2.sCapHeight / ring_font["head"].unitsPerEm, 4),
                 "tick": [round(R_TICK_IN + 1.4, 2), round(R_TICK_OUT - 0.2, 2), 1.05]},
        "lcd": {"x": [round(x, 2) for x in CHAR_X], "y": round(DOT_TOP, 2), "pitch": [round(v, 3) for v in DOT_PITCH],
                "dot": [round(v, 3) for v in DOT_SIZE], "ink": "#" + INK[3:].lower(),
                "chars": {ch: [int(row, 2) for row in rows.split()] for ch, rows in DOT_CHARS.items()}},
    }
    dialkit.write_web_face(DOCS_DATA, "solar", data)


def geometry_java():
    def j(v):
        return f(v) + "f"
    lines = [
        "package io.github.rijumone.wristless;", "",
        f"/** Generated by {TOOL}: do not edit. What SolarFace draws, in units of the 400-unit viewport from its centre. */",
        "final class SolarGeometry {", "",
        "    /** The minute marks the ring's letters stand in for, the marks' middle radius and the capitals' height. */",
        f"    static final int RING_FIRST = {RING_FIRST};",
        f"    static final int RING_LAST = {RING_LAST};",
        f"    static final float RING_R = {j((R_TICK_IN + R_TICK_OUT) / 2)};",
        f"    static final float RING_CAP = {j(RING_CAP)};",
        "    /** A plain minute mark: its inner and outer radius and its width. */",
        f"    static final float TICK_IN = {j(R_TICK_IN + 1.4)};",
        f"    static final float TICK_OUT = {j(R_TICK_OUT - 0.2)};",
        "    static final float TICK_W = 1.05f;", "",
        "    /** The LCD's characters, 5 by 7 dots each: two for the day, two for the date. */",
        "    static final float[] CHAR_X = {" + ", ".join(j(x) for x in CHAR_X) + "};",
        f"    static final float DOT_TOP = {j(DOT_TOP)};",
        f"    static final float DOT_PITCH_X = {DOT_PITCH[0]:.3f}f;",
        f"    static final float DOT_PITCH_Y = {DOT_PITCH[1]:.3f}f;",
        f"    static final float DOT_W = {DOT_SIZE[0]:.3f}f;",
        f"    static final float DOT_H = {DOT_SIZE[1]:.3f}f;",
        f"    static final int INK = 0x{INK[1:]};", "",
        "    /** Rows top to bottom, bit 4 the leftmost dot. */",
        f'    static final String DOT_CHARS = "{"".join(DOT_CHARS)}";',
        "    static final int[][] DOT_ROWS = {",
    ]
    for ch, rows in DOT_CHARS.items():
        lines.append("            {" + ", ".join("0b" + r for r in rows.split()) + f"}},  // {ch}")
    lines += ["    };", "",
              f"    /** The hub's picture spans this many units. */\n    static final float CAP_UNITS = {2 * CAP_EXTENT}f;", "",
              "    private SolarGeometry() {", "    }", "}", ""]
    with open(os.path.join(JAVA, "SolarGeometry.java"), "w") as fh:
        fh.write("\n".join(lines))


def write(name, body, extent=None):
    with open(os.path.join(OUT, name + ".xml"), "w") as fh:
        fh.write(dialkit.vector(body, SIZE_DP, extent=extent, tool=TOOL))


def main():
    layers = dial()
    names = layers.write(OUT, "solar_dial", SIZE_DP, TOOL)
    os.remove(os.path.join(OUT, "solar_dial_full.xml"))   # the static preview holds the whole face
    dialkit.remove_stale(OUT, "solar_dial", {n for n, _ in names})

    parts = []
    hp = hand_parts()
    for part, hand, section in hp:
        name = f"solar_{part}_{section}"
        write(name, hand.parts[section][0], hand.extent)
        parts.append((part, name, section))
    cap_hand = cap()
    write("solar_cap", cap_hand.parts["seconds"][0], CAP_EXTENT)
    face = full_face(layers, hp, cap_hand)
    write("solar_preview", face)

    with open(os.path.join(RES, "layout", "solar_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "SolarArt.java"), "SolarArt", TOOL, names, parts, DEFAULTS, LABELS)
    geometry_java()
    web_data(layers, hp, cap_hand)
    longest = max(len(d) for _, body, _ in layers.runs for d in re.findall(r'pathData="([^"]*)"', body))
    if longest > 32000:
        raise SystemExit(f"a path has {longest} characters; aapt allows 32K")
    if "--svg" in sys.argv:
        svg_preview(sys.argv[sys.argv.index("--svg") + 1], face)
    print("wrote", len(names), "dial layers and", len(parts), "hand parts; longest path", longest)


if __name__ == "__main__":
    main()
