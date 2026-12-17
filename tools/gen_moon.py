#!/usr/bin/env python3
"""Generate the vector drawables for the "Moon" face.

A polished steel watch, a little taller than wide with large rounded corners: a white, vertically
brushed dial with round-ended blue batons and hands, a large 12, a weekday subdial on the left, a date
subdial on the right, and a moonphase window above 6, whose disc carries two moons and turns half a
turn per lunar month.

Geometry is measured from the hands' pivot in a 474 px reference photo, in quarters of its pixels, and
scaled by K into the 400-unit space the other analog faces use, with the pivot at (200, 200). The face
is taller than wide, so the dial drawables show just BOX of that space. The app draws the dial text,
the subdials' hands and the moon disc (MoonFace.java). Run from the repo root:

    python3 tools/gen_moon.py [--svg preview.svg]

It also writes the face's line of docs/watches-data.js.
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
FONTS = os.path.join(RES, "font")
JAVA = os.path.join(HERE, "..", "app", "src", "main", "java", "io", "github", "rijumone", "wristless")
DOCS_DATA = os.path.join(HERE, "..", "docs", "watches-data.js")
TOOL = "tools/gen_moon.py"
SIZE_DP = 600  # per 400 units: large, as AnalogClock only scales down, never up
C = 200.0
K = 0.365      # units per quarter pixel of the photo
f = dialkit.f

# The part of the space the face fills; the pivot is at its centre.
BOX = (18.5, 0.0, 363.0, 400.0)

# Default colours, sampled from the photo.
CASE = "#FFE9EDF0"
DIAL = "#FFEEF2EC"
PRINT = "#FF2B2E34"
BLUE = "#FF1E3382"
MOON = "#FFC1974A"
SKY = "#FF10306B"

DEFAULTS = {"case": CASE, "dial": DIAL, "subdial": DIAL, "indices": BLUE, "dial_print": PRINT,
            "hands": BLUE, "seconds": BLUE, "moon": MOON, "sky": SKY}
LABELS = {"case": "color_case", "dial": "color_dial", "subdial": "color_subdials",
          "indices": "color_indices_applied", "dial_print": "color_dial_print", "hands": "color_hands",
          "seconds": "color_accent", "moon": "color_moon", "sky": "color_sky"}

# Rounded rectangles: half width, half height, corner radius.
CASE_OUT = (436, 479, 190)
RIM = (428, 471, 183)           # where the steel turns from its side to its polished top
RIM_IN = (408, 449, 164)
GLASS_OUT = (397, 438, 154)     # the dark line around the glass
GLASS_TOP = (374, 416, 133)     # the glass's bevel ends
DIAL_EDGE = (341, 382, 98)

# Subdials: centre's distance from the pivot, and radius.
SUB_X, SUB_R = 174.0, 115.0
# Moonphase: the disc's centre below the pivot, and the window's radius. The moons' distance from the
# disc's centre, and their radius. The humps that hide them: centre from the middle and below the disc's
# centre, and radius; and how far the window dips between them.
MOON_Y, MOON_WIN, MOON_AT, MOON_R = 184.0, 107.0, 67.0, 38.0
HUMP_X, HUMP_Y, HUMP_R = 56.0, 16.0, 60.0
WIN_DIP = 5.0

DAY_LETTERS = "SMTWTFS"         # from Sunday at the top, clockwise
DATE_NUMBERS = {10: 73, 20: 69, 31: 72}   # and their distance from the subdial's centre


def pt(x, y):
    return C + x * K, C + y * K


def poly(points):
    return "M" + " L".join("{},{}".format(*map(f, pt(x, y))) for x, y in points) + " Z"


def rect(x0, y0, x1, y1):
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def circle(x, y, r):
    cx, cy = pt(x, y)
    r *= K
    return f"M{f(cx - r)},{f(cy)} A{f(r)},{f(r)} 0 1,0 {f(cx + r)},{f(cy)} A{f(r)},{f(r)} 0 1,0 {f(cx - r)},{f(cy)} Z"


def rounded(hw, hh, r, cx=0.0, cy=0.0):
    (x0, y0), (x1, y1) = pt(cx - hw, cy - hh), pt(cx + hw, cy + hh)
    r *= K
    arc = f"A{f(r)},{f(r)} 0 0,1 "
    return (f"M{f(x0 + r)},{f(y0)} L{f(x1 - r)},{f(y0)} {arc}{f(x1)},{f(y0 + r)} L{f(x1)},{f(y1 - r)} "
            f"{arc}{f(x1 - r)},{f(y1)} L{f(x0 + r)},{f(y1)} {arc}{f(x0)},{f(y1 - r)} L{f(x0)},{f(y0 + r)} "
            f"{arc}{f(x0 + r)},{f(y0)} Z")


def shade(colour, k):
    return colour[:3] + "".join(f"{min(255, round(int(colour[i:i + 2], 16) * k)):02X}" for i in (3, 5, 7))


def ray(deg, r, cx=0.0, cy=0.0):
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def bar(deg, r0, r1, w, cx=0.0, cy=0.0, across=0.0):
    """A bar of width w along the ray at deg (clockwise from 12) from r0 to r1, moved sideways by across."""
    a = math.radians(deg)
    ux, uy, px, py = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    return poly([(cx + (across + s) * px + r * ux, cy + (across + s) * py + r * uy)
                 for s, r in ((-w / 2, r0), (w / 2, r0), (w / 2, r1), (-w / 2, r1))])


def around(o, steps=14):
    """Points of a rounded rectangle, clockwise, each with its outward direction (degrees from 12)."""
    hw, hh, r = o
    out = []
    for q, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        for i in range(steps + 1):
            deg = q * 90 + 90 * i / steps
            x, y = ray(deg, r, sx * (hw - r), sy * (hh - r))
            out.append((x, y, deg))
    return out


def polished(L, outer, inner, light):
    """The ring between two outlines, each facet shaded by the way it faces."""
    a, b = around(outer), around(inner)
    n = len(a)
    runs = {}
    for i in range(n):
        j = (i + 1) % n
        k = round(light(a[i][2] if j else 0, a[i], a[j]), 2)
        runs.setdefault(k, []).append(poly([a[i][:2], a[j][:2], b[j][:2], b[i][:2]]))
    for k, ds in runs.items():
        colour = shade(CASE, k)
        # A hairline in the same colour closes the gaps between facets.
        L.path("case", " ".join(ds), colour, stroke=colour, stroke_w="0.3")


def facing(towards, width, low, high):
    """Brighter for facets facing towards an angle."""
    def light(deg, *_):
        d = abs((deg - towards + 180) % 360 - 180)
        return low + (high - low) * math.exp(-(d / width) ** 2)
    return light


def blend(*lights):
    return lambda *a: max(light(*a) for light in lights)


def case(L):
    def steel(d, k, **kw):
        L.path("case", d, shade(CASE, k), **kw)

    for s in (-1, 1):   # above, below
        # The bracelet's end link, cut where the lugs end, in horizontal bands, and the dark gap to the case.
        steel(rect(-243, s * 440, 243, s * 544), 0.12)
        steel(rounded(233, 24, 5, 0, s * 523), 0.3)
        y = s * 523
        for y0, y1, k in ((-23, -8, 0.88), (-8, 3, 0.78), (3, 9, 0.66), (9, 16, 0.97), (16, 23, 0.6)):
            a, b = (y0, y1) if s < 0 else (-y1, -y0)
            steel(rect(-231.5, y + a, 231.5, y + b), k if s < 0 else k * 0.94)
        # Lugs: tapering out from the link into the case's corners.
        for m in (-1, 1):
            def lug(d):
                return [(m * x, s * y) for x, y in ((242 - d, 400), (242 - d, 547 - d), (262, 547 - d), (274 - d, 543 - d),
                                                    (281 - d, 532), (300 - d, 490), (332 - d, 448), (372 - d, 400))]
            steel(poly(lug(-3)), 0.36)
            steel(poly(lug(0)), 0.9 if s < 0 else 0.84)
            steel(poly([(m * x, s * y) for x, y in ((242, 400), (242, 544), (250, 544), (252, 400))]), 0.66 if m < 0 else 1.0)
            steel(poly([(m * x, s * y) for x, y in ((279, 531), (298, 489), (330, 447), (322, 446), (290, 489), (270, 534))]),
                  1.0 if m < 0 else 0.7)

    # Crown: a plain block, its face in two facets, with a bright chamfered edge.
    steel(rounded(34, 67, 16, 460, 2), 0.28)
    steel(rounded(30, 62, 12, 459, 2), 0.5)
    steel(poly([(440, -52), (472, -52), (482, -42), (482, 48), (472, 56), (440, 56)]), 1.0)
    steel(poly([(440, -50), (464, -50), (469, -40), (464, -2), (440, -2)]), 0.72)
    steel(poly([(440, 2), (464, 2), (471, 12), (469, 50), (440, 50)]), 0.63)

    # The case: a dark edge, its side, the polished top and the step down to the glass.
    steel(rounded(CASE_OUT[0] + 2, CASE_OUT[1] + 2, CASE_OUT[2] + 2), 0.36)
    polished(L, CASE_OUT, RIM, blend(facing(290, 70, 0.42, 0.74), facing(0, 30, 0.42, 0.66)))
    steel(rounded(*RIM), 0.95)
    polished(L, RIM, RIM_IN, blend(facing(290, 60, 0.82, 1.0), facing(90, 30, 0.82, 0.97), facing(180, 35, 0.82, 0.95)))
    polished(L, RIM_IN, GLASS_OUT, blend(facing(280, 60, 0.76, 0.98), facing(90, 30, 0.76, 0.95), facing(180, 30, 0.76, 0.88)))
    L.path("fixed", rounded(*RIM_IN), stroke="#59FFFFFF", stroke_w=f(5 * K))
    steel(rounded(GLASS_OUT[0] + 3, GLASS_OUT[1] + 3, GLASS_OUT[2] + 3), 0.38)
    # The glass: a grey bevel, then a pale ring down to the dial.
    steel(rounded(GLASS_OUT[0] - 4, GLASS_OUT[1] - 4, GLASS_OUT[2] - 4), 0.78)
    polished(L, tuple(v - 4 for v in GLASS_OUT), GLASS_TOP,
             blend(facing(300, 60, 0.7, 0.8), facing(180, 40, 0.7, 0.84), facing(0, 25, 0.7, 0.8)))
    steel(rounded(*GLASS_TOP), 0.93)
    L.path("fixed", rounded(*GLASS_TOP), "#2EC4DCE8")
    L.path("fixed", rounded(GLASS_TOP[0] - 3, GLASS_TOP[1] - 3, GLASS_TOP[2] - 3), stroke="#73FFFFFF", stroke_w=f(6 * K))
    for i, alpha in enumerate(("12", "18", "20")):
        d = 9 - 4 * i
        L.path("fixed", rounded(*(v + d for v in DIAL_EDGE)), f"#{alpha}48565C")


def half_height(x, o):
    """How far up a rounded rectangle reaches at x."""
    hw, hh, r = o
    d = abs(x) - (hw - r)
    return hh if d <= 0 else hh - r + math.sqrt(max(0.0, r * r - d * d))


def window():
    """The moonphase window: a dome over two shallow humps, with a dip between them."""
    def at(x, y):
        return ",".join(map(f, pt(x, MOON_Y + y)))
    tip, low = window_ends()
    w, h = f(MOON_WIN * K), f(HUMP_R * K)
    return (f"M{at(-tip[0], tip[1])} A{w},{w} 0 0,1 {at(*tip)} A{h},{h} 0 0,0 {at(*low)} "
            f"Q{at(0, low[1] + 2 * WIN_DIP)} {at(-low[0], low[1])} A{h},{h} 0 0,0 {at(-tip[0], tip[1])} Z")


def window_ends():
    """Where the right hump meets the dome, and where it meets the dip, from the disc's centre."""
    d = math.hypot(HUMP_X, HUMP_Y)
    a = (MOON_WIN ** 2 - HUMP_R ** 2 + d * d) / (2 * d)
    h = math.sqrt(MOON_WIN ** 2 - a * a)
    tip = (a * HUMP_X / d + h * HUMP_Y / d, a * HUMP_Y / d - h * HUMP_X / d)
    x = 15.0
    return tip, (x, HUMP_Y - math.sqrt(HUMP_R ** 2 - (HUMP_X - x) ** 2))


def numerals(font, height, tracking=0.0, ref="H"):
    return dialkit.Numerals(os.path.join(FONTS, font), height * K, ref=ref, tracking=tracking)


def upright(n, text, x, y):
    return n.path(text, *pt(x, y), 0)


def tube(points, w):
    """A round-ended stroke of width w along points, as one filled path (every part wound the same way)."""
    out = [circle(x, y, w / 2) for x, y in points]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = math.hypot(x1 - x0, y1 - y0)
        px, py = (y1 - y0) / n * w / 2, -(x1 - x0) / n * w / 2
        out.append(poly([(x0 + px, y0 + py), (x1 + px, y1 + py), (x1 - px, y1 - py), (x0 - px, y0 - py)][::-1]))
    return " ".join(out)


def curve(start, *beziers, steps=9):
    """Points along cubic curves; a piece with one point is a straight line."""
    pts = [start]
    for b in beziers:
        if len(b) == 1:
            pts.append(b[0])
            continue
        p0, (p1, p2, p3) = pts[-1], b
        for i in range(1, steps + 1):
            t = i / steps
            pts.append(tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * p1[k] + 3 * (1 - t) * t * t * p2[k] + t ** 3 * p3[k]
                             for k in (0, 1)))
    return pts


# The applied 12, as centre lines, measured; its strokes have round ends.
TWELVE = [
    curve((-48, -330.5), [(-31.5, -347)], [(-31.5, -272.5)]),
    curve((-5, -337.5), [(3, -345.5), (12, -347.5), (33, -347.5)], [(50, -347.5), (58.5, -340), (58.5, -327)],
          [(58.5, -313), (50, -307), (34, -305.5)], [(11, -303.5), (-5, -302), (-5, -281)], [(-5, -273)], [(56, -273)]),
]
# The date subdial's light numerals, 1 high and centred on (0, 0).
DIGITS = {
    "0": curve((0, -0.5), [(0.24, -0.5), (0.34, -0.34), (0.34, 0)], [(0.34, 0.34), (0.24, 0.5), (0, 0.5)],
               [(-0.24, 0.5), (-0.34, 0.34), (-0.34, 0)], [(-0.34, -0.34), (-0.24, -0.5), (0, -0.5)], steps=5),
    "1": curve((-0.12, -0.36), [(0.06, -0.5)], [(0.06, 0.5)]),
    "2": curve((-0.28, -0.3), [(-0.24, -0.45), (-0.14, -0.5), (0, -0.5)], [(0.2, -0.5), (0.3, -0.4), (0.3, -0.24)],
               [(0.3, 0), (-0.14, 0.2), (-0.32, 0.5)], [(0.32, 0.5)], steps=5),
    "3": curve((-0.28, -0.36), [(-0.2, -0.47), (-0.1, -0.5), (0.02, -0.5)], [(0.2, -0.5), (0.28, -0.4), (0.28, -0.27)],
               [(0.28, -0.1), (0.16, -0.04), (-0.06, -0.04)], [(0.2, -0.04), (0.33, 0.06), (0.33, 0.22)],
               [(0.33, 0.4), (0.2, 0.5), (0, 0.5)], [(-0.14, 0.5), (-0.24, 0.46), (-0.32, 0.34)], steps=5),
}


def number(text, x, y, height, w):
    widths = [(0.62 if ch == "1" else 0.94) * height for ch in text]
    out = []
    for i, ch in enumerate(text):
        cx = x - sum(widths) / 2 + sum(widths[:i]) + widths[i] / 2
        out.append(tube([(cx + a * height, y + b * height) for a, b in DIGITS[ch]], w))
    return " ".join(out)


def dial(L):
    L.path("dial", rounded(*DIAL_EDGE), shade(DIAL, 0.97))
    for x in (-SUB_X, SUB_X):
        L.path("subdial", circle(x, 0, SUB_R), shade(DIAL, 0.975))
    # Vertical brushing, over the subdials too: fine lines, lighter and darker at random.
    rnd = random.Random(7)
    for alpha, colour, count in (("0B", "5F6C5F", 170), ("14", "5F6C5F", 50), ("38", "FFFFFF", 120)):
        hair = []
        for _ in range(count):
            x = rnd.uniform(-DIAL_EDGE[0] + 2, DIAL_EDGE[0] - 4)
            h = half_height(x, DIAL_EDGE) - 2
            y0 = -h if rnd.random() < 0.6 else rnd.uniform(-h, h * 0.6)
            y1 = h if rnd.random() < 0.6 else rnd.uniform(y0, h)
            hair.append(rect(x, y0, x + rnd.uniform(0.8, 2.2), y1))
        L.path("fixed", " ".join(hair), f"#{alpha}{colour}")
    # The shadow of the glass's edge along the dial's.
    for i, alpha in enumerate(("40", "26", "18", "0E", "08")):
        L.path("fixed", rounded(*(v - 2 - 4 * i for v in DIAL_EDGE)), stroke=f"#{alpha}303A36", stroke_w=f(4 * K))

    # Subdials: a blue ring each; letters turned to the dial, a tick per date, bold every fifth.
    ring = [circle(x, 0, SUB_R) for x in (-SUB_X, SUB_X)]
    L.path("indices", " ".join(ring), stroke=BLUE, stroke_w=f(6 * K))
    letters = numerals("archivo_semibold.ttf", 17.5)
    d = []
    for i, ch in enumerate(DAY_LETTERS):
        deg = i * 360 / 7
        # The letters of the lower half stand on the ring, so none is upside down.
        turn = deg if deg < 90 or deg > 270 else deg - 180
        d.append(letters.path(ch, *pt(*ray(deg, 94, -SUB_X)), turn))
    for n in range(1, 32):
        bold = n % 5 == 0 and n != 30 or n == 31
        d.append(bar(n * 360 / 31, 95, 105 if bold else 102.5, 5 if bold else 2.6, SUB_X))
    d += [number(str(n), *ray(n * 360 / 31, r, SUB_X), 18.5, 3.1) for n, r in DATE_NUMBERS.items()]
    L.path("dial_print", " ".join(d), PRINT)

    # Applied indices: round-ended batons (short ones at 3 and 9) and the 12, each with a soft shadow.
    batons = []
    for hour in range(1, 12):
        r0, r1 = {3: (306, 314), 9: (306, 314), 6: (276, 349)}.get(hour) or ((295, 355) if hour in (2, 4, 8, 10) else (305, 377))
        batons.append(([ray(hour * 30, r0), ray(hour * 30, r1)], 19 if hour % 3 == 0 else 17.5))
    batons += [(line, 14.5) for line in TWELVE]
    L.path("fixed", " ".join(tube([(x + 2.5, y + 3.5) for x, y in line], w) for line, w in batons), "#2E2A3440")
    L.path("indices", " ".join(tube(line, w) for line, w in batons), shade(BLUE, 0.78))
    L.path("indices", " ".join(tube([(x - 0.8, y - 0.8) for x, y in line], w * 0.74) for line, w in batons), BLUE)

    # The moonphase window's edge; MoonFace draws the disc in it.
    L.path("dial", window(), shade(DIAL, 0.5), stroke=shade(DIAL, 0.7), stroke_w=f(3.4 * K))


def star(x, y, r, turn=0.0):
    return poly([ray(turn + i * 36, r if i % 2 == 0 else r * 0.42, x, y) for i in range(10)])


def disc():
    """The disc at full moon: one moon at the top, one at the bottom, stars between."""
    L = dialkit.Layers(DEFAULTS)
    L.path("sky", circle(0, MOON_Y, MOON_WIN + 2), SKY)
    rnd = random.Random(23)
    placed, stars, dots = [], [], []
    while len(placed) < 64:
        deg, r = rnd.uniform(0, 360), math.sqrt(rnd.uniform(0.04, 1)) * (MOON_WIN - 7)
        x, y = ray(deg, r)
        big = len(placed) < 26
        if min(math.hypot(x, y - MOON_AT), math.hypot(x, y + MOON_AT)) < MOON_R + (8 if big else 4):
            continue
        if any(math.hypot(x - a, y - b) < (21 if big and c else 10) for a, b, c in placed):
            continue
        placed.append((x, y, big))
        if big:
            stars.append(star(x, MOON_Y + y, rnd.uniform(4.2, 6.2), rnd.uniform(0, 72)))
        else:
            dots.append(circle(x, MOON_Y + y, rnd.uniform(0.8, 1.6)))
    L.path("fixed", " ".join(stars), "#FFF4F6F8")
    L.path("fixed", " ".join(dots), "#D9DCE8F8")
    for s in (-1, 1):
        y = MOON_Y + s * MOON_AT
        L.path("moon", circle(0, y, MOON_R), MOON)
        craters = [(-13, -10, 8), (12, -16, 5.5), (8, 9, 10), (-14, 14, 6), (22, 1, 4.5), (-3, 25, 4.5), (-26, 0, 3.6)]
        L.path("moon", " ".join(circle(-s * cx, y - s * cy, r) for cx, cy, r in craters), shade(MOON, 0.93))
        L.path("fixed", circle(0, y, MOON_R - 1.2), stroke="#33FFF0C8", stroke_w=f(2.4 * K))
    return L


# The mean new moon of 6 January 2000, in days from 1970, and the mean time from one to the next.
NEW_MOON = 2451550.09766 - 2440587.5
LUNAR_MONTH = 29.530588861


def hand(section, length, w, tail=0.0, flare=0.0):
    """A round-ended bar pointing at 12, running into the hub through a flare; a shade darker at its edge."""
    h = dialkit.Hand(DEFAULTS, (length + 4) * K)
    end = length - w / 2
    if flare:
        a, b = w / 2, flare
        h.path(section, "M{},{} C{},{} {},{} {},{} L{},{} C{},{} {},{} {},{} Z".format(*(f(v) for p in (
            (-b, 0), (-b + 3, -32), (-a, -44), (-a, -84), (a, -84), (a, -44), (b - 3, -32), (b, 0)) for v in pt(*p))),
            BLUE)
    h.path(section, tube([(0, tail), (0, -end)], w), shade(BLUE, 0.82))
    h.path(section, tube([(-w * 0.07, tail), (-w * 0.07, -end + w * 0.06)], w * 0.78), BLUE)
    return h


def seconds_hand():
    """A needle, with a round-ended bar for its counterweight."""
    h = dialkit.Hand(DEFAULTS, 334 * K)
    h.path("seconds", poly([(-2.8, 0), (2.8, 0), (1.7, -331), (-1.7, -331)]), BLUE)
    h.path("seconds", tube([(0, 0), (0, 122)], 11.5), BLUE)
    return h


def hand_parts():
    return [("hour", hand("hands", 206, 20, flare=26), "hands"), ("minute", hand("hands", 323, 18.5, flare=24), "hands"),
            ("second", seconds_hand(), "seconds")]


CAP_EXTENT = 31 * K
SUBHAND_EXTENT = 93 * K


def cap():
    """The hub: blue, with a steel pin."""
    h = dialkit.Hand(DEFAULTS, CAP_EXTENT)
    h.path("seconds", circle(0, 0, 29), shade(BLUE, 0.78))
    h.path("seconds", circle(0, 0, 26.5), BLUE)
    h.path("seconds", circle(0, 0, 10.5), shade(BLUE, 0.6))
    return h


def subhand():
    """The weekday's and the date's small hand, pointing at 12."""
    h = dialkit.Hand(DEFAULTS, SUBHAND_EXTENT)
    h.path("hands", tube([(0, 0), (0, -84)], 11.5), BLUE)
    h.path("hands", circle(0, 0, 16), shade(BLUE, 0.8))
    h.path("hands", circle(0, 0, 13.5), BLUE)
    h.path("hands", circle(0, 0, 6.5), shade(BLUE, 0.62))
    return h


# Printed text: key, font, centre x and width, cap centre and height, in pixels; and its default.
# MoonFace.java draws the same lines, from MoonGeometry.
TEXTS = [
    ("brand", "archivo_expanded_bold", 0, 250, -193, 27, "middle", ""),
    ("upper", "archivo_semibold", 0, 230, 198, 16.6, "middle", "WATER RESIST"),
    ("lower", "archivo_semibold", 0, 140, 226.5, 20.5, "middle", "50M"),
    ("left6", "archivo_expanded_semibold", -65, 80, 362, 8.6, "end", "JAPAN"),
    ("right6", "archivo_expanded_semibold", 65, 80, 362, 8.6, "start", "MOV'T"),
]
WEB_FONTS = {"archivo_expanded_bold": "ArchivoExpandedBold", "archivo_expanded_semibold": "ArchivoExpandedSemibold",
             "archivo_semibold": "ArchivoSemibold"}
TEXT_GAP = 25  # the words beside 6 start this far from the middle


def text_anchor(x, width, align):
    return {"middle": x, "end": -TEXT_GAP, "start": TEXT_GAP}[align]


def group(body, deg, x=0.0, y=0.0):
    px, py = pt(x, y)
    return (f'    <group android:rotation="{f(deg)}" android:pivotX="{f(px)}" android:pivotY="{f(py)}">\n'
            + body + "    </group>\n")


def preview_body(layers, sky, parts, cap_body, sub):
    """The whole face at 10:08:36 on Sunday the 31st, as in the photo, for the widget picker."""
    body = "".join(r[2] for r in layers.runs)
    turned = group("".join(r[2] for r in sky.runs), -48, 0, MOON_Y)
    body += f'    <group>\n        <clip-path android:pathData="{window()}" />\n{turned}    </group>\n'
    x, y = C, C
    for centre, deg in ((-SUB_X, 0), (SUB_X, 0)):
        px, py = pt(centre, 0)
        body += (f'    <group android:translateX="{f(px - x)}" android:translateY="{f(py - y)}">\n'
                 + group(sub, deg) + "    </group>\n")
    for _, font, cx, width, cy, cap_h, align, text in TEXTS:
        if text:
            n = numerals(font + ".ttf", cap_h, tracking=0.03)
            if align != "middle":
                cx = (1 if align == "start" else -1) * (TEXT_GAP + 28)
            body += dialkit.path_xml(upright(n, text, cx, cy), PRINT)
    for (_, h, section), deg in zip(parts, (304.2, 50.8, 217.6)):
        body += group(h.parts[section][1], deg)
    return body + cap_body


def svg(body, section=None):
    """VectorDrawable paths and groups as SVG; with section, marked for the website's tinting."""
    def path(m):
        a = dict(re.findall(r'android:(\w+)="([^"]*)"', m.group(1)))
        attrs = [f'd="{a["pathData"]}"']
        for key, name in (("fillColor", "fill"), ("strokeColor", "stroke")):
            if key in a:
                c = a[key]
                attrs.append(f'{name}="#{c[3:].lower()}"')
                if c[1:3] != "FF":
                    attrs.append(f'{name}-opacity="{int(c[1:3], 16) / 255:.3f}"')
                if section and section != "fixed":
                    attrs.append(f'data-orig-{name}="#{c[3:].lower()}"')
            elif key == "fillColor":
                attrs.append('fill="none"')
        if "strokeWidth" in a:
            attrs.append(f'stroke-width="{a["strokeWidth"]}" stroke-linejoin="round"')
        if section and section != "fixed":
            attrs.append(f'data-sec="{section}"')
        return "<path " + " ".join(attrs) + "/>"
    body = re.sub(r'<group>\s*<clip-path android:pathData="([^"]*)" />',
                  r'<clipPath id="window"><path d="\1"/></clipPath><g clip-path="url(#window)">', body)
    body = re.sub(r'<group android:rotation="([^"]*)" android:pivotX="([^"]*)" android:pivotY="([^"]*)">',
                  r'<g transform="rotate(\1 \2 \3)">', body)
    body = re.sub(r'<group android:translateX="([^"]*)" android:translateY="([^"]*)">',
                  r'<g transform="translate(\1 \2)">', body).replace("</group>", "</g>")
    body = re.sub(r"<path\s+(android.*?)\s*/>", path, body, flags=re.S)
    return re.sub(r"\n\s*", "", body)


def web_labels():
    with open(os.path.join(RES, "values", "strings.xml")) as fh:
        strings = dict(re.findall(r'<string name="(\w+)"[^>]*>(.*?)</string>', fh.read()))
    return {k: strings[v].replace(" and ", " & ") for k, v in LABELS.items()}


def web_texts():
    """Text positions for the website, whose SVG text is centred on the font's ascent and descent."""
    out = []
    for key, font, x, width, y, cap_h, align, _ in TEXTS:
        tt = numerals(font + ".ttf", 1).font
        upm, hhea = tt["head"].unitsPerEm, tt["hhea"]
        size = cap_h * K * upm / tt["OS/2"].sCapHeight
        out.append({"key": key, "x": round(C + text_anchor(x, width, align) * K, 2),
                    "y": round(C + (y + cap_h / 2) * K - (hhea.ascent + hhea.descent) / 2 / upm * size, 2),
                    "size": round(size, 2), "font": WEB_FONTS[font], "anchor": align})
    return out


def web_data(layers, sky, parts, cap_grey, sub_grey):
    labels = web_labels()
    dialkit.write_web_face(DOCS_DATA, "moon", {
        "sections": [{"key": k, "label": labels[k], "defaultColor": "#" + v[3:].lower()} for k, v in DEFAULTS.items()],
        "viewBox": " ".join(map(f, BOX)),
        "dial": "".join(svg(grey, section) for section, grey, _ in layers.runs),
        "hands": {**{part: svg(h.parts[s][0], s) for part, h, s in parts}, "cap": svg(cap_grey, "seconds")},
        "texts": web_texts(),
        "moon": {"disc": "".join(svg(grey, section) for section, grey, _ in sky.runs), "window": window(),
                 "pivot": [round(v, 2) for v in pt(0, MOON_Y)], "newMoon": round(NEW_MOON, 5), "month": LUNAR_MONTH},
        "subdials": {"hand": svg(sub_grey, "hands"), "day": round(-SUB_X * K, 2), "date": round(SUB_X * K, 2)},
    })


def geometry_java(disc_layers):
    def j(v):
        return f(v) + "f"
    lines = [
        "package io.github.rijumone.wristless;", "",
        f"/** Generated by {TOOL}: do not edit. The Moon face's measures, in units from the pivot (y down). */",
        "final class MoonGeometry {", "",
        f"    static final float FACE_W = {j(BOX[2])};",
        f"    static final float FACE_H = {j(BOX[3])};",
        "    /** What the hub's and the small hands' images span. */",
        f"    static final float CAP_UNITS = {j(2 * CAP_EXTENT)};",
        f"    static final float SUBHAND_UNITS = {j(2 * SUBHAND_EXTENT)};",
        "    /** The subdials' centres: weekday left, date right. */",
        f"    static final float DAY_X = {j(-SUB_X * K)};",
        f"    static final float DATE_X = {j(SUB_X * K)};", "",
        "    /** The moon disc's centre and image size, and its window: a dome over two humps. */",
        f"    static final float MOON_Y = {j(MOON_Y * K)};",
        f"    static final float DISC_UNITS = {j(2 * (MOON_WIN + 2) * K)};",
        f"    static final float WINDOW_R = {j(MOON_WIN * K)};",
        "    /** The window's right tip and dip, from the disc's centre; the left ones mirror them. */",
        f"    static final float TIP_X = {j(window_ends()[0][0] * K)};",
        f"    static final float TIP_Y = {j(window_ends()[0][1] * K)};",
        f"    static final float LOW_X = {j(window_ends()[1][0] * K)};",
        f"    static final float LOW_Y = {j(window_ends()[1][1] * K)};",
        f"    static final float DIP = {j(2 * WIN_DIP * K)};",
        f"    static final float HUMP_X = {j(HUMP_X * K)};",
        f"    static final float HUMP_Y = {j(HUMP_Y * K)};",
        f"    static final float HUMP_R = {j(HUMP_R * K)};",
        "    /** The mean new moon of 6 January 2000, in days from 1970, and the mean lunar month in days. */",
        f"    static final double NEW_MOON = {NEW_MOON:.5f};",
        f"    static final double LUNAR_MONTH = {LUNAR_MONTH};", "",
        "    /** The disc at full moon. */",
        "    static final AnalogFace.Layer[] DISC = {",
    ]
    lines += [f'            new AnalogFace.Layer(R.drawable.{n}, "{s}"),' for n, s in disc_layers]
    lines += ["    };", "", "    private MoonGeometry() {", "    }", "}", ""]
    with open(os.path.join(JAVA, "MoonGeometry.java"), "w") as fh:
        fh.write("\n".join(lines))


def main():
    layers = dialkit.Layers(DEFAULTS)
    case(layers)
    dial(layers)
    names = layers.write(OUT, "moon_dial", SIZE_DP, TOOL, box=BOX)
    dialkit.remove_stale(OUT, "moon_dial", {n for n, _ in names})
    sky = disc()
    x, y = pt(0, MOON_Y)
    r = (MOON_WIN + 2) * K
    disc_names = sky.write(OUT, "moon_disc", SIZE_DP, TOOL, box=(x - r, y - r, 2 * r, 2 * r))
    dialkit.remove_stale(OUT, "moon_disc", {n for n, _ in disc_names})
    for name in ("moon_dial_full", "moon_disc_full"):   # the picker shows moon_preview instead
        os.remove(os.path.join(OUT, name + ".xml"))

    parts = []
    hp = hand_parts()
    for part, h, section in hp:
        name = f"moon_{part}_{section}"
        with open(os.path.join(OUT, name + ".xml"), "w") as fh:
            fh.write(dialkit.vector(h.parts[section][0], SIZE_DP, extent=h.extent, tool=TOOL))
        parts.append((part, name, section))
    cap_grey, cap_real = cap().parts["seconds"]
    sub_grey, sub_real = subhand().parts["hands"]
    for name, body, extent in (("moon_cap", cap_grey, CAP_EXTENT), ("moon_subhand", sub_grey, SUBHAND_EXTENT)):
        with open(os.path.join(OUT, name + ".xml"), "w") as fh:
            fh.write(dialkit.vector(body, SIZE_DP, extent=extent, tool=TOOL))
    preview = preview_body(layers, sky, hp, cap_real, sub_real)
    with open(os.path.join(OUT, "moon_preview.xml"), "w") as fh:
        fh.write(dialkit.vector(preview, SIZE_DP, tool=TOOL, box=BOX))
    with open(os.path.join(RES, "layout", "moon_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "MoonArt.java"), "MoonArt", TOOL, names, parts, DEFAULTS, LABELS)
    geometry_java(disc_names)
    web_data(layers, sky, hp, cap_grey, sub_grey)
    if "--svg" in sys.argv:
        with open(sys.argv[sys.argv.index("--svg") + 1], "w") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(f, BOX))}" '
                     f'width="{f(BOX[2])}" height="{f(BOX[3])}">{svg(preview)}</svg>\n')
    longest = max(len(d) for body in [r[1] for r in layers.runs] + [preview] for d in re.findall(r'pathData="([^"]*)"', body))
    print("wrote", len(names), "dial layers,", len(disc_names), "disc layers and", len(parts), "hand parts; longest path", longest)


if __name__ == "__main__":
    main()
