#!/usr/bin/env python3
"""Generate the vector drawables for the "Roman" face.

A classic, unbranded gold rectangular dress watch: a brushed square frame on a polished case whose
sides curve in towards the middle and sweep out to its shoulders, four lugs, a dark polished bevel
down to the glass, a champagne sunburst dial with a railway minute track, sheared black Roman numerals
whose strokes lean towards the centre while their serifs follow the dial's edge, a fluted crown,
lance hands and a thin seconds hand with a wedge tail.

Geometry is measured from a reference photo (px) and converted to the 400x400 viewport centred on
(200, 200); the case is taller than it is wide and fits inside it. The case itself comes from a
second, larger photo, in viewport units, evened out so that it is the same on all four corners.
The dial is split into colour layers and the hands into colour parts (see dialkit.py). The dial
text is drawn by the app (RomanFace.java). The face's line of docs/watches-data.js is written too.
Run from the repo root:

    python3 tools/gen_roman.py [--svg preview.svg]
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
APP_FONTS = os.path.join(RES, "font")
TOOL = "tools/gen_roman.py"
SIZE_DP = 600
C = 200.0
f = dialkit.f
PX = 200.0 / 560.0   # viewport units per photo pixel

# Default colours, sampled from the photo.
GOLD = "#FFF2C66E"          # case colour: highlights brighter than this go on top as white
DIAL = "#FFF4E0AC"          # the sunburst's lit side
DIAL_DARK = "#FFC2A46C"     # its shaded side
PRINT = "#FF1B1915"
HAND = "#FFE0B55C"          # lit facet of the hands
HAND_DARK = "#FFA97F2A"
SECONDS = "#FFD9AE55"

DEFAULTS = {"case": GOLD, "dial": DIAL, "dial_print": PRINT, "hands": HAND, "seconds": SECONDS}
LABELS = {"case": "color_case", "dial": "color_dial", "dial_print": "color_dial_print",
          "hands": "color_hands", "seconds": "color_accent"}


def u(px):
    return px * PX


# Rectangles as half width, half height (units from the centre).
DIAL_RECT = (108.6, 119.8)
TRACK_OUT = (u(294), u(326.5))
TRACK_IN = (u(266), u(299))
TRACK_LINE = u(2.6)
BEVEL_OUT = (116.8, 136.0)
FRONT = (128.2, 152.6)                 # the brushed frame round the glass
LUG_IN, NOTCH = 94.8, 168.0            # the lugs' inner edge, and how far in the gap between them goes
# The case's silhouette, a quarter of it: distance above or below the centre -> half width.
PROFILE = [(0, 143.4), (20, 143.5), (40, 144.1), (60, 144.9), (80, 146.2), (100, 147.9), (112, 148.9), (118.5, 149.3), (121, 148.9),
           (123, 147.2), (126, 144.2), (131, 139), (136, 135), (141, 131.9), (146, 129.6), (151, 128.2), (156, 127), (166, 124.1), (176, 121.3),
           (186, 118.6), (190.5, 117.3), (192.6, 116.3), (193.8, 114.4), (194, 112)]
CROWN = (143.0, 168.4, 20.8)           # x from, x to, half height


def poly(points):
    return "M" + " L".join(f"{f(C + x)},{f(C + y)}" for x, y in points) + " Z"


def rect(hw, hh, cx=0.0, cy=0.0):
    return poly([(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)])


def frame(outer, inner):
    """The ring between two centred rectangles (even-odd)."""
    return rect(*outer) + " " + rect(*inner)


def reach(hw, hh, deg):
    """Distance from the centre to a centred rectangle's edge along the ray at deg (clockwise from 12)."""
    s, c = abs(math.sin(math.radians(deg))), abs(math.cos(math.radians(deg)))
    return min(hw / s if s > 1e-9 else 1e9, hh / c if c > 1e-9 else 1e9)


def ray(deg, r):
    a = math.radians(deg)
    return r * math.sin(a), -r * math.cos(a)


def mix(a, b, t):
    ca, cb = dialkit._channels(a), dialkit._channels(b)
    return "#FF" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ca, cb))


def case_outline():
    """The case from above: PROFILE on all four corners, with the gaps between the lugs cut out."""
    lower = [(w, y) for y, w in PROFILE]
    gap = [(LUG_IN + 1, 194), (LUG_IN, 193), (LUG_IN, NOTCH + 1.5), (LUG_IN - 1.5, NOTCH)]
    quarter = lower + gap
    right_down = quarter                                                        # from 3 down to the gap at 6
    left_up = [(-x, y) for x, y in reversed(quarter)]
    left_top = [(-x, -y) for x, y in quarter[1:]]
    right_top = [(x, -y) for x, y in reversed(quarter[1:])]
    return right_down + left_up + left_top + right_top


def half_width(y):
    """The case's half width at height y."""
    y = abs(y)
    for (y0, w0), (y1, w1) in zip(PROFILE, PROFILE[1:]):
        if y <= y1:
            return w0 + (w1 - w0) * (y - y0) / (y1 - y0)
    return PROFILE[-1][1]


def rounded(hw, hh, r):
    """A centred rectangle with round corners."""
    x0, x1, y0, y1, a = C - hw, C + hw, C - hh, C + hh, f"A{f(r)},{f(r)} 0 0,1 "
    return (f"M{f(x0 + r)},{f(y0)} L{f(x1 - r)},{f(y0)} {a}{f(x1)},{f(y0 + r)} L{f(x1)},{f(y1 - r)} {a}{f(x1 - r)},{f(y1)} "
            f"L{f(x0 + r)},{f(y1)} {a}{f(x0)},{f(y1 - r)} L{f(x0)},{f(y0 + r)} {a}{f(x0 + r)},{f(y0)} Z")


def ramp(stops, t):
    """Linear interpolation in (position, value) pairs."""
    for (a, va), (b, vb) in zip(stops, stops[1:]):
        if t <= b:
            return va + (vb - va) * max(0.0, (t - a) / (b - a))
    return stops[-1][1]


# --- Roman numerals ----------------------------------------------------------------------------

NUM_H = u(81)          # cap height
STEM, HAIR = 0.122, 0.043
SERIF_H = 0.034
SERIF_THICK, SERIF_THIN = 0.15, 0.1   # serif half widths: thick and thin strokes
ADVANCE = {"I": 0.25, "V": 0.55, "X": 0.55}
LEAN = 0.75            # how far the strokes lean towards the centre: a share of the radial angle


def glyph(ch, x0):
    """Polygons for one numeral, in units of the cap height: x from the left, y up from the baseline."""
    out = []

    def bar(xc, hw, y0, y1):
        out.append([(xc - hw, y0), (xc + hw, y0), (xc + hw, y1), (xc - hw, y1)])

    def stroke(xt, xb, w):
        out.append([(xt - w / 2, 1), (xt + w / 2, 1), (xb + w / 2, 0), (xb - w / 2, 0)])

    if ch == "I":
        xc = x0 + ADVANCE["I"] / 2
        bar(xc, STEM / 2, 0, 1)
        bar(xc, STEM / 2 + 0.09, 0, SERIF_H)
        bar(xc, STEM / 2 + 0.09, 1 - SERIF_H, 1)
    elif ch == "X":
        a, b = x0 + 0.13, x0 + 0.42
        stroke(a, b, STEM * 1.12)
        stroke(b, a, HAIR * 1.15)
        bar(a, SERIF_THICK, 1 - SERIF_H, 1)
        bar(b, SERIF_THIN, 1 - SERIF_H, 1)
        bar(a, SERIF_THIN, 0, SERIF_H)
        bar(b, SERIF_THICK, 0, SERIF_H)
    elif ch == "V":
        a, m, b = x0 + 0.12, x0 + 0.3, x0 + 0.47
        w = STEM * 1.12
        out.append([(a - w / 2, 1), (a + w / 2, 1), (m + 0.02, 0), (m - 0.03, 0)])
        out.append([(b - HAIR * 0.6, 1), (b + HAIR * 0.6, 1), (m + 0.02, 0.0), (m - 0.006, 0.04)])
        bar(a, SERIF_THICK, 1 - SERIF_H, 1)
        bar(b, SERIF_THIN, 1 - SERIF_H, 1)
    return out


def numeral(text, centre, normal, tops_out):
    """A numeral centred on centre (units), sheared so its strokes lean along the radius.

    normal is the outward normal of the dial edge it sits by; tops_out says whether the glyphs'
    tops face out (else towards the centre).
    """
    x0 = 0.0
    polys = []
    for ch in text:
        polys += glyph(ch, x0)
        x0 += ADVANCE[ch]
    width = x0
    nx, ny = normal
    a = (nx, ny) if tops_out else (-nx, -ny)            # glyph up
    e1 = (-a[1], a[0])                                   # reading direction: up turned clockwise
    cx, cy = centre
    along = cx * nx + cy * ny
    perp = (cx - along * nx, cy - along * ny)
    lean = LEAN / abs(along)
    sign = 1 if tops_out else -1
    e2 = (a[0] + sign * perp[0] * lean, a[1] + sign * perp[1] * lean)
    out = []
    for p in polys:
        pts = []
        for x, y in p:
            gx, gy = (x - width / 2) * NUM_H, (y - 0.5) * NUM_H
            pts.append((cx + gx * e1[0] + gy * e2[0], cy + gx * e1[1] + gy * e2[1]))
        # One winding for every part, so overlaps (serifs on strokes) fill rather than cancel.
        area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
        if area < 0:
            pts.reverse()
        out.append(poly(pts))
    return " ".join(out)


TOP, RIGHT, BOTTOM, LEFT = (0, -1), (1, 0), (0, 1), (-1, 0)
NUMERALS = [
    ("XII", (0, -u(245)), TOP, True), ("I", (u(138), -u(245)), TOP, True),
    ("XI", (-u(138), -u(245)), TOP, True),
    ("II", (u(213), -u(124)), RIGHT, True), ("III", (u(213), 0), RIGHT, True),
    ("IIII", (u(213), u(126)), RIGHT, False),
    ("V", (u(128), u(245)), BOTTOM, False), ("VI", (0, u(245)), BOTTOM, False),
    ("VII", (-u(130), u(245)), BOTTOM, False),
    ("VIII", (-u(213), u(128)), LEFT, False), ("IX", (-u(213), 0), LEFT, True),
    ("X", (-u(213), -u(124)), LEFT, True),
]

# The box in the bottom of the track for the two small words (RomanFace.java draws them).
BOX_HALF_W = u(68)


# --- The case ----------------------------------------------------------------------------------

def tone(k):
    """The case colour at brightness k; over 1 it needs shine() on top."""
    return mix("#FF000000", GOLD, min(1.0, k))


def crown(L):
    """A fluted cylinder at 3 with a smooth end, half behind the case."""
    x0, x1, hh = CROWN
    xc = x1 - 5.4
    L.path("case", poly([(x0 - 4, -hh), (xc, -hh), (xc + 1.6, -hh + 1.4), (x1 - 1.6, -hh + 1.8), (x1, -hh + 4.4), (x1, hh - 4.4), (x1 - 1.6, hh - 1.8),
                         (xc + 1.6, hh - 1.4), (xc, hh), (x0 - 4, hh)]), tone(0.42))
    edges = [(hh - 0.7) * math.sin(math.radians(-82 + 164 * i / 10)) / math.sin(math.radians(82)) for i in range(11)]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        k = (0.62, 0.84, 1.0, 1.0, 0.92, 0.8, 0.74, 0.8, 0.72, 0.55)[i]
        g = 0.5
        L.path("case", poly([(x0 - 4, a + g), (xc - 0.4, a + g), (xc - 0.4, b - g), (x0 - 4, b - g)]), tone(k))
        if i in (1, 2, 3):
            L.path("fixed", poly([(x0 - 4, a + g), (xc - 0.4, a + g), (xc - 0.4, (a + b) / 2), (x0 - 4, (a + b) / 2)]), "#73FFFFFF")
    L.path("case", poly([(xc + 0.9, -hh + 2.4), (x1 - 2, -hh + 2.8), (x1 - 0.8, -hh + 5), (x1 - 0.8, hh - 5), (x1 - 2, hh - 2.8),
                         (xc + 0.9, hh - 2.4)]), tone(0.86))
    L.path("fixed", poly([(xc + 1.6, -hh + 4), (x1 - 2, -hh + 4.6), (x1 - 2, 3), (xc + 1.6, 3)]), "#66FFFFFF")
    # The case's shadow across its root.
    L.path("fixed", poly([(x0 - 2, -hh), (x0 + 2.6, -hh), (x0 + 2.6, hh), (x0 - 2, hh)]), "#40000000")


def case(L, rnd):
    fw, fh = FRONT
    L.path("case", poly(case_outline()), tone(0.97), stroke=tone(0.45), stroke_w="0.9")

    # The polished ends: light runs across the lugs, in the shade at the gap's edge and at the frame.
    for s in (-1, 1):
        def end(y0, y1):
            """The strip of an end between two distances from the centre, without the gap."""
            if y0 >= NOTCH:
                return " ".join(poly([(k * LUG_IN, s * y0), (k * half_width(y0), s * y0), (k * half_width(y1), s * y1), (k * LUG_IN, s * y1)])
                                for k in (-1, 1))
            return poly([(-half_width(y0), s * y0), (half_width(y0), s * y0), (half_width(y1), s * y1), (-half_width(y1), s * y1)])
        for y0, y1, white in ((154, 158, 0.12), (158, 163, 0.26), (163, NOTCH, 0.38), (NOTCH, 176, 0.5), (176, 185, 0.6), (185, 193, 0.5)):
            L.path("fixed", end(y0, y1), f"#{round(white * (255 if s < 0 else 215)):02X}FFFFFF")
        # The gap's rounded lip.
        L.path("case", poly([(-LUG_IN, s * (NOTCH - 1.8)), (LUG_IN, s * (NOTCH - 1.8)), (LUG_IN, s * NOTCH), (-LUG_IN, s * NOTCH)]), tone(0.62))
        for k in (-1, 1):
            L.path("case", poly([(k * LUG_IN, s * NOTCH), (k * (LUG_IN + 1.3), s * NOTCH), (k * (LUG_IN + 1.3), s * 193.4), (k * LUG_IN, s * 193)]),
                   tone(0.66))

    # The flanks, polished: bright beside the shoulders' curve, a soft shade where they face us least.
    ys = [y for y, _ in PROFILE if y <= 151]
    ys = [-y for y in reversed(ys[1:])] + ys
    for k in (-1, 1):
        def strip(i0, i1):
            """Between two shares of the way from the frame to the edge."""
            pts = [(k * (fw + (half_width(y) - fw) * i0), y) for y in ys] + [(k * (fw + (half_width(y) - fw) * i1), y) for y in reversed(ys)]
            return poly(pts)
        L.path("fixed", strip(0, 1), "#4DFFFFFF" if k < 0 else "#2EFFFFFF")
        L.path("fixed", strip(0.28, 0.8), "#40FFFFFF")
        L.path("fixed", strip(0.42, 0.66), "#33FFFFFF")
        L.path("fixed", strip(0, 0.1), "#38000000")
        L.path("fixed", strip(0.94, 1), "#24000000")
        for y0, y1 in ((118.5, 151), (-151, -118.5)):      # the shoulders curve away
            inner = [y for y in ys if y0 <= y <= y1]
            L.path("fixed", poly([(k * fw, inner[0])] + [(k * half_width(y), y) for y in inner] + [(k * fw, inner[-1])]), "#14000000")

    # The frame: brushed up and down, darkest at 12 and 6.
    stops = [(-1, 0.80), (-0.86, 0.84), (-0.5, 0.97), (-0.2, 1.04), (0.2, 1.02), (0.55, 0.95), (0.86, 0.83), (1, 0.78)]
    n = 44
    bands, bright = {}, {}
    for i in range(n):
        y0, y1 = -fh + 2 * fh * i / n, -fh + 2 * fh * (i + 1) / n
        k = round(ramp(stops, (y0 + y1) / (2 * fh)), 2)
        band = poly([(-fw, y0), (fw, y0), (fw, min(y1 + 0.3, fh)), (-fw, min(y1 + 0.3, fh))])
        bands.setdefault(min(k, 1.0), []).append(band)
        if k > 1:
            bright.setdefault(k, []).append(band)
    for k, ds in bands.items():
        L.path("case", " ".join(ds), tone(k))
    for k, ds in bright.items():
        L.path("fixed", " ".join(ds), f"#{round((k - 1) * 4 * 255):02X}FFFFFF")
    dark, light = [], []
    for i in range(420):
        x = rnd.uniform(-fw + 0.6, fw - 0.6)
        if abs(x) < BEVEL_OUT[0]:      # above and below the glass only
            y0, y1 = sorted((rnd.choice((-1, 1)) * BEVEL_OUT[1], 0))
            y0, y1 = (-fh + 0.8, -BEVEL_OUT[1]) if rnd.random() < 0.5 else (BEVEL_OUT[1], fh - 0.8)
        else:
            y0 = rnd.uniform(-fh + 1, fh * 0.6)
            y1 = min(y0 + rnd.uniform(30, 130), fh - 1)
        w = rnd.uniform(0.12, 0.3)
        (dark if rnd.random() < 0.55 else light).append(poly([(x, y0), (x + w, y0), (x + w, y1), (x, y1)]))
    L.path("fixed", " ".join(dark), "#1C000000")
    L.path("fixed", " ".join(light), "#30FFFFFF")
    # Its crisp edges.
    L.path("case", frame((fw, fh), (fw - 0.6, fh - 0.6)), tone(0.6), "evenOdd")
    L.path("fixed", frame((fw - 0.6, fh - 0.6), (fw - 1.5, fh - 1.5)), "#73FFFFFF", "evenOdd")


def bevel(L):
    """The polished slope from the frame down to the glass, over the dial's edge: it mirrors the dark."""
    (ow, oh), (iw, ih) = BEVEL_OUT, DIAL_RECT
    r = 8.0
    ring = rounded(ow, oh, r) + " " + rounded(iw, ih, 2.2)
    L.path("case", ring, tone(0.52), "evenOdd")
    steps = 7
    for i in range(steps):                                   # lighter towards the outside
        a, b = i / steps, (i + 1) / steps
        outer = rounded(ow - (ow - iw) * a, oh - (oh - ih) * a, r - 5.8 * a)
        inner = rounded(ow - (ow - iw) * b, oh - (oh - ih) * b, r - 5.8 * b)
        L.path("case", outer + " " + inner, tone((0.78, 0.66, 0.6, 0.56, 0.52, 0.46, 0.4)[i]), "evenOdd")
    # The sides catch more light than the top.
    L.path("fixed", poly([(-ow + 1.5, -oh + 12), (-iw - 1, -ih + 6), (-iw - 1, ih - 6), (-ow + 1.5, oh - 12)]), "#24FFFFFF")
    L.path("fixed", poly([(ow - 1.5, -oh + 12), (iw + 1, -ih + 6), (iw + 1, ih - 6), (ow - 1.5, oh - 12)]), "#1AFFFFFF")
    L.path("fixed", rounded(ow - 0.9, oh - 0.9, r - 0.9) + " " + rounded(ow - 1.7, oh - 1.7, r - 1.7), "#80FFFFFF", "evenOdd")
    L.path("case", rounded(ow + 0.5, oh + 0.5, r + 0.5) + " " + rounded(ow - 0.6, oh - 0.6, r - 0.6), tone(0.36), "evenOdd")
    L.path("fixed", rounded(iw + 0.9, ih + 0.9, 3) + " " + rounded(iw, ih, 2.2), "#59FFFFFF", "evenOdd")


# --- The dial ----------------------------------------------------------------------------------

def dial():
    L = dialkit.Layers(DEFAULTS)
    rnd = random.Random(11)

    crown(L)
    case(L, rnd)

    # Dial: a sunburst, light from the left, clipped to the dial's rectangle.
    hw, hh = DIAL_RECT
    L.path("dial", rect(hw, hh), mix(DIAL, DIAL_DARK, 0.4))
    n = 180
    wedges = {}
    for i in range(n):
        a0, a1 = i * 360 / n, (i + 1) * 360 / n
        mid = math.radians((a0 + a1) / 2)
        light = 0.5 + 0.35 * math.cos(mid - math.radians(285)) + 0.15 * math.cos(2 * (mid - math.radians(315)))
        light += rnd.uniform(-0.02, 0.02)
        shade = mix(DIAL_DARK, DIAL, max(0.0, min(1.0, light)))
        pts = [(0, 0), ray(a0, reach(hw, hh, a0))]
        # Include a corner if the wedge spans one.
        for corner in (math.degrees(math.atan2(hw, hh)), 180 - math.degrees(math.atan2(hw, hh)),
                       180 + math.degrees(math.atan2(hw, hh)), 360 - math.degrees(math.atan2(hw, hh))):
            if a0 < corner < a1:
                pts.append(ray(corner, reach(hw, hh, corner)))
        pts.append(ray(a1, reach(hw, hh, a1)))
        wedges.setdefault(shade, []).append(poly(pts))
    for shade, ds in sorted(wedges.items(), key=lambda kv: dialkit._lum(kv[0])):
        L.path("dial", " ".join(ds), shade)
    # Fine radial hairlines.
    hair = []
    for i in range(240):
        a = rnd.uniform(0, 360)
        r1 = reach(hw, hh, a)
        w = rnd.uniform(0.08, 0.2)
        (x0_, y0_), (x1_, y1_) = ray(a - w, r1), ray(a + w, r1)
        hair.append(poly([(0, 0), (x0_, y0_), (x1_, y1_)]))
    L.path("fixed", " ".join(hair[:120]), "#08000000")
    L.path("fixed", " ".join(hair[120:]), "#0AFFFFFF")

    bevel(L)

    # Minute track: two lines and a tick per minute along the radius, a box for the words at 6.
    lw = TRACK_LINE / 2
    lines = [frame((TRACK_OUT[0] + lw, TRACK_OUT[1] + lw), (TRACK_OUT[0] - lw, TRACK_OUT[1] - lw)),
             frame((TRACK_IN[0] + lw, TRACK_IN[1] + lw), (TRACK_IN[0] - lw, TRACK_IN[1] - lw))]
    ticks = []
    for m in range(60):
        deg = m * 6
        r0, r1 = reach(*TRACK_IN, deg), reach(*TRACK_OUT, deg)
        x_end, _ = ray(deg, r1)
        if 150 < deg < 210 and abs(x_end) < BOX_HALF_W + u(4):
            continue
        w = u(3.2) if m % 5 == 0 else u(2.2)
        a = math.radians(deg)
        px_, py_ = math.cos(a) * w / 2, math.sin(a) * w / 2
        (ax, ay), (bx, by) = ray(deg, r0), ray(deg, r1)
        ticks.append(poly([(ax - px_, ay - py_), (bx - px_, by - py_), (bx + px_, by + py_), (ax + px_, ay + py_)]))
    yb0, yb1 = TRACK_IN[1], TRACK_OUT[1]
    box = [poly([(x - lw, yb0), (x + lw, yb0), (x + lw, yb1), (x - lw, yb1)]) for x in (-BOX_HALF_W, 0, BOX_HALF_W)]
    L.path("dial_print", " ".join(lines), PRINT, "evenOdd")
    L.path("dial_print", " ".join(ticks + box), PRINT)
    L.path("dial_print", " ".join(numeral(*n_) for n_ in NUMERALS), PRINT)
    return L


# --- Hands -------------------------------------------------------------------------------------

def rel(points):
    return poly([(x, -y) for x, y in points])


def faceted(h, section, right_side, light, dark):
    """A symmetric hand: the whole outline lit, its right half shaded."""
    left_side = [(-x, y) for x, y in reversed(right_side)]
    h.path(section, rel(right_side + left_side), light)
    h.path(section, rel([(0, right_side[0][1])] + right_side + [(0, right_side[-1][1])]), dark)


def hour_hand():
    """A lance: a slowly widening shaft, a small step out to the point (measured)."""
    h = dialkit.Hand(DEFAULTS, 60)
    faceted(h, "hands", [(u(7.5), -u(10)), (u(7.5), u(15)), (u(11), u(128)), (u(11.3), u(135)), (u(9), u(141)), (u(6), u(150)),
                              (0, u(161))],
            HAND, HAND_DARK)
    return h


def minute_hand():
    h = dialkit.Hand(DEFAULTS, 99)
    faceted(h, "hands", [(u(6), -u(10)), (u(6), u(20)), (u(8.5), u(230)), (u(9.2), u(244)), (u(8), u(252)), (u(5.5), u(260)),
                              (0, u(270))],
            HAND, HAND_DARK)
    return h


def seconds_hand():
    """Thin, with a squared wedge tail."""
    h = dialkit.Hand(DEFAULTS, 97)
    faceted(h, "seconds", [(u(6), -u(102)), (u(2.6), -u(10)), (u(1.5), 0), (u(0.9), u(200)), (0, u(266))],
            SECONDS, mix(SECONDS, "#FF6B4E18", 0.45))
    return h


def circle(r):
    return f"M{f(C - r)},{f(C)} A{f(r)},{f(r)} 0 1,0 {f(C + r)},{f(C)} A{f(r)},{f(r)} 0 1,0 {f(C - r)},{f(C)} Z"


def cap():
    """Stepped round cap: a flange, a raised ring and the pin."""
    h = dialkit.Hand(DEFAULTS, 11)
    s = "seconds"
    h.path(s, circle(u(29)), "#FFC9A35A", stroke="#FF7A5A1E", stroke_w="0.4")
    h.path(s, circle(u(24)), stroke="#FF9C7630", stroke_w="0.5")
    h.path(s, circle(u(16.5)), "#FFD8B468", stroke="#FF8A6524", stroke_w="0.5")
    h.path(s, circle(u(11)), "#FFB08A40")
    h.path(s, circle(u(6)), "#FFD8B468", stroke="#FF8A6524", stroke_w="0.3")
    return h


def hand_parts():
    return [("hour", hour_hand(), "hands"), ("minute", minute_hand(), "hands"), ("second", seconds_hand(), "seconds")]


# --- Picker preview and output ---------------------------------------------------------------------

def preview_text():
    """The default dial text as paths, for the widget picker, which can't use the app's fonts."""
    wr = dialkit.Numerals(os.path.join(APP_FONTS, "tinos_bold.ttf"), u(22), ref="H")
    small = dialkit.Numerals(os.path.join(APP_FONTS, "archivo_semibold.ttf"), u(9), ref="H")
    d = " ".join([wr.path("WR 50M", C, C + WR_Y, 0), small.path("JAPAN", C - BOX_HALF_W / 2, C + SMALL_Y, 0),
                  small.path("MOV'T", C + BOX_HALF_W / 2, C + SMALL_Y, 0)])
    return dialkit.path_xml(d, PRINT)


WR_Y = u(128.5)
SMALL_Y = (TRACK_IN[1] + TRACK_OUT[1]) / 2


def write(name, body, extent=None):
    with open(os.path.join(OUT, name + ".xml"), "w") as fh:
        fh.write(dialkit.vector(body, SIZE_DP, extent=extent, tool=TOOL))


def svg_preview(path, layers, parts, cap_body, text, angles=(305.5, 49.3, 216)):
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
    body = conv("".join(r[2] for r in layers.runs)) + conv(text)
    for (part, hand, section), angle in zip(parts, angles):
        body += f'\n<g transform="rotate({angle} {C} {C})">' + conv(hand.parts[section][1]) + "</g>"
    body += conv(cap_body)
    with open(path, "w") as fh:
        fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">\n'
                 + body + "\n</svg>\n")


def main():
    layers = dial()
    names = layers.write(OUT, "roman_dial", SIZE_DP, TOOL)
    dialkit.remove_stale(OUT, "roman_dial", {n for n, _ in names})
    parts = []
    hp = hand_parts()
    for part, hand, section in hp:
        name = f"roman_{part}_{section}"
        write(name, hand.parts[section][0], hand.extent)
        write(f"roman_{part}_full", hand.parts[section][1], hand.extent)
        parts.append((part, name, section))
    grey, real = cap().parts["seconds"]
    write("roman_cap", grey, 11)
    write("roman_cap_full", real, 11)
    write("roman_preview_cap", real)   # full size, for the picker preview
    text = preview_text()
    write("roman_preview_text", text)
    with open(os.path.join(RES, "layout", "roman_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "RomanArt.java"), "RomanArt", TOOL, names, parts, DEFAULTS, LABELS)
    dialkit.write_web_analog(
        os.path.join(HERE, "..", "docs", "watches-data.js"), "roman", layers,
        {**{part: hand for part, hand, _ in hp}, "cap": cap()}, DEFAULTS,
        dialkit.web_labels(os.path.join(RES, "values", "strings.xml"), LABELS), (0, 0, 400, 400))
    if "--svg" in sys.argv:
        svg_preview(sys.argv[sys.argv.index("--svg") + 1], layers, hp, real, text)
    print("wrote", len(names), "dial layers and", len(parts), "hand parts")


if __name__ == "__main__":
    main()
