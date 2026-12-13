#!/usr/bin/env python3
"""Generate the vector drawables for the "Octagon" face.

A classic, unbranded steel octagon: faceted bezel with a brushed top, a vertically brushed dial with
a darker minute track, faceted baton indices, applied 12 and 6, a date window at 3, and skeleton
hands with lume plots and broad faceted tails.

Geometry is measured from a reference photo in a 400x400 viewport centred on (200, 200); every
drawable shares it. The dial is split into colour layers and the hands into colour parts (see
dialkit.py), so the app can recolour each section. The dial text and the date are drawn by the app
(OctagonFace.java). Run from the repo root:

    python3 tools/gen_octagon.py [--svg preview.svg]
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
TOOL = "tools/gen_octagon.py"
SIZE_DP = 600  # large intrinsic size: AnalogClock only scales down, never up
C = 200.0
f = dialkit.f

# Default colours, sampled from the photo.
STEEL = "#FFC8C8C9"        # case: the brushed top, lightened a little (highlights go on top as white)
BRUSHED = "#FFB4B4B5"
DIAL = "#FF3D435C"
TRACK_SHADE = (0.54, 0.58, 0.69)  # the minute track: the dial colour times these, per channel (AnalogFace.DEEPEN)
PRINT = "#FFE8EAEC"
POLISH = "#FFD9DBDE"       # lit facet of the indices and hands
POLISH_DARK = "#FF8E9196"  # shaded facet
POLISH_EDGE = "#FF6E7176"
HAND_LIGHT = "#FFC4C7CB"   # the hands' lit facet: mid steel, so the lume plots stand out
HAND_DARK = "#FF9A9DA2"    # their shaded facet
LUME = "#FFEEF0EE"
APERTURE = "#FFE2E1E2"


def scale(colour, factors):
    ch = [round(int(colour[i:i + 2], 16) * k) for i, k in zip((3, 5, 7), factors)]
    return "#FF" + "".join(f"{c:02X}" for c in ch)


def darken(colour, amount):
    return scale(colour, (1 - amount,) * 3)


TRACK = scale(DIAL, TRACK_SHADE)

DEFAULTS = {
    "case": STEEL, "dial": DIAL, "dial-": TRACK, "dial_print": PRINT, "indices": POLISH,
    "hands": HAND_LIGHT, "lume": LUME, "seconds": HAND_LIGHT,
}
LABELS = {
    "case": "color_case", "dial": "color_dial", "dial_print": "color_dial_print",
    "indices": "color_indices_applied", "hands": "color_hands", "lume": "color_lume",
    "seconds": "color_accent",
}

# Octagons: (half width, half height, chamfer leg), from the photo. Units from the centre.
CASE = (171.0, 174.5, 69.7)
BEVEL_W = 8.0              # polished outer bevel
BEZEL_IN = (139.5, 138.5, 54.6)
DIAL_OCT = (116.0, 116.0, 49.6)
WALL_W = 4.5               # inner wall between the bezel and the minute track

# Date window (keep in sync with OctagonFace.java).
DATE_CX = 94.5
DATE_W, DATE_H = 32.5, 26.0
APERTURE_W, APERTURE_H = 23.5, 20.0


def poly(points):
    return "M" + " L".join(f"{f(C + x)},{f(C + y)}" for x, y in points) + " Z"


def oct_points(o):
    a, b, c = o
    return [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]


def inset(o, w):
    a, b, c = o
    return (a - w, b - w, c - (2 - math.sqrt(2)) * w)


def octagon(o):
    return poly(oct_points(o))


def facets(outer, inner):
    """The 8 quads between two octagons, from the top edge clockwise."""
    p, q = oct_points(outer), oct_points(inner)
    return [poly([p[i], p[(i + 1) % 8], q[(i + 1) % 8], q[i]]) for i in range(8)]


def half_width(o, y):
    """Half the octagon's width at height y."""
    a, b, c = o
    return a - max(0.0, abs(y) - (b - c))


def reach(o, deg):
    """Distance from the centre to the octagon's edge along the ray at deg (clockwise from 12)."""
    a, b, c = o
    s, co = abs(math.sin(math.radians(deg))), abs(math.cos(math.radians(deg)))
    lims = [(a + b - c) / (s + co)]
    if s > 1e-9:
        lims.append(a / s)
    if co > 1e-9:
        lims.append(b / co)
    return min(lims)


def along(deg, pts):
    """Points given as (across, out) along the ray at deg, to (x, y-down)."""
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)      # outwards
    px, py = math.cos(a), math.sin(a)       # across, clockwise side
    return [(t * px + r * ux, t * py + r * uy) for t, r in pts]


def lit(white, base):
    """A translucent white that lifts base to the colour white, for highlights over any tint."""
    lb, lw = dialkit._lum(base), dialkit._lum(white)
    alpha = max(0.0, min(1.0, (lw - lb) / (255 - lb)))
    return f"#{round(alpha * 255):02X}FFFFFF"


TRACK_OUT = None  # set below, once inset() exists


def dial():
    L = dialkit.Layers(DEFAULTS)
    rnd = random.Random(7)

    # Crown at 3: collar, fluted body.
    L.path("case", poly([(169, -15), (176.5, -15), (176.5, 15), (169, 15)]), "#FF8E8E90")
    L.path("case", poly([(176, -25), (194, -25), (197.5, -21), (197.5, 21), (194, 25), (176, 25)]), "#FFB8B8B9")
    flutes = [poly([(176, y - 0.8), (197.5, y - 0.8), (197.5, y + 0.8), (176, y + 0.8)]) for y in range(-21, 22, 6)]
    L.path("case", " ".join(flutes), "#FF7E7E80")

    # Case: outer bevel facets (top lit), a dark line, then the brushed top.
    bevel_shades = ["#FFF6F6F6", "#FFADADAD", "#FFD0D0D0", "#FFD7D7D9",
                    "#FFF7F6F9", "#FF7B7B7B", "#FFA1A1A1", "#FF818282"]
    L.path("case", octagon(CASE), "#FF6E6E70")
    outer, inner = inset(CASE, 0.8), inset(CASE, BEVEL_W)
    for d, shade in zip(facets(outer, inner), bevel_shades):
        L.path("case", d, shade if dialkit._lum(shade) <= dialkit._lum(STEEL) else STEEL)
    top = inset(CASE, BEVEL_W + 0.9)
    L.path("case", octagon(inner), "#FF5E5E60")
    L.path("case", octagon(top), BRUSHED)
    # Horizontal brushing: hairlines across the top, clipped to it (the dial covers the middle).
    dark, light = [], []
    y = -top[1] + 0.6
    while y < top[1] - 0.6:
        w = half_width(top, y)
        h = rnd.uniform(0.25, 0.7)
        (dark if rnd.random() < 0.5 else light).append(
            poly([(-w, y), (w, y), (w - 0.01, y + h), (-w + 0.01, y + h)]))
        y += rnd.uniform(1.2, 3.2)
    L.path("case", " ".join(dark), "#FFA4A4A5")
    # Highlights brighter than the case colour: translucent white over the tinted case.
    for d, shade in zip(facets(outer, inner), bevel_shades):
        if dialkit._lum(shade) > dialkit._lum(STEEL):
            L.path("fixed", d, lit(shade, STEEL))
    L.path("fixed", " ".join(light), "#30FFFFFF")

    # Inner wall from the bezel down to the minute track: in shadow except the right side.
    wall_shades = ["#FF4A4A4C", "#FF505052", "#FF9D9D9F", "#FF59595B",
                   "#FF5E5E60", "#FF505052", "#FF6A6A6A", "#FF464648"]
    for d, shade in zip(facets(BEZEL_IN, TRACK_OUT), wall_shades):
        L.path("case", d, shade)
    L.path("case", " ".join(facets(BEZEL_IN, inset(BEZEL_IN, 0.7))[i] for i in (2, 6)), "#FFD8D8D9")

    # Minute track with radial ticks (none at the hours, nor beside the 12 and 6).
    L.path("case", octagon(TRACK_OUT), "#FF1E1E20")
    L.path("dial-", octagon(inset(TRACK_OUT, 0.8)), TRACK)
    mid = inset(DIAL_OCT, -9)
    ticks = []
    for m in range(60):
        if m % 5 == 0 or m in (1, 29, 31, 59):
            continue
        r = reach(mid, m * 6)
        ticks.append(poly(along(m * 6, [(-0.6, r - 2.9), (0.6, r - 2.9), (0.6, r + 2.9), (-0.6, r + 2.9)])))
    L.path("dial_print", " ".join(ticks), PRINT)

    # Dial: vertical brushing, lighter and darker hairlines.
    L.path("dial", octagon(inset(DIAL_OCT, -0.6)), "#FF262B3E")
    L.path("dial", octagon(DIAL_OCT), DIAL)
    dark, light = [], []
    x = -DIAL_OCT[0]
    while x < DIAL_OCT[0]:
        w = rnd.uniform(0.3, 0.6)
        x1 = min(x + w, DIAL_OCT[0])
        h0 = DIAL_OCT[1] - max(0.0, abs(x) - (DIAL_OCT[0] - DIAL_OCT[2]))
        h1 = DIAL_OCT[1] - max(0.0, abs(x1) - (DIAL_OCT[0] - DIAL_OCT[2]))
        (dark if rnd.random() < 0.55 else light).append(poly([(x, -h0), (x1, -h1), (x1, h1), (x, h0)]))
        x += rnd.uniform(0.8, 1.8)
    L.path("dial", " ".join(dark), darken(DIAL, 0.25))
    L.path("fixed", " ".join(light), "#16FFFFFF")

    # Indices: faceted batons, lit on the upper side.
    lit_facets, shade_facets, edges = [], [], []

    def baton(deg, r_in, r_out, w_in, w_out, point=0.0):
        """A trapezoid along the ray; point > 0 narrows the inner end to a blunt tip over that length."""
        hw_in, hw_out = w_in / 2, w_out / 2
        if point:
            left = [(-hw_out, r_out), (-hw_in, r_in + point), (-2, r_in)]
            right = [(2, r_in), (hw_in, r_in + point), (hw_out, r_out)]
        else:
            left = [(-hw_out, r_out), (-hw_in, r_in)]
            right = [(hw_in, r_in), (hw_out, r_out)]
        outline = along(deg, left + right)
        half_a = along(deg, left + [(0, r_in), (0, r_out)])
        half_b = along(deg, [(0, r_out), (0, r_in)] + right)
        ya = sum(p[1] for p in half_a) / len(half_a)
        yb = sum(p[1] for p in half_b) / len(half_b)
        (lit_a, lit_b) = (half_a, half_b) if ya < yb or (abs(ya - yb) < 1e-6 and deg > 180) else (half_b, half_a)
        edges.append(poly(outline))
        lit_facets.append(poly(lit_a))
        shade_facets.append(poly(lit_b))

    for h in (1, 2, 4, 5, 7, 8, 10, 11):
        r_out = reach(DIAL_OCT, h * 30) + 2
        baton(h * 30, r_out - 35, r_out, 7.5, 11, point=3)
    baton(270, 86, 119, 8.5, 12)
    baton(90, 113.5, 122, 11.5, 12)

    # Applied 12 and 6: square-cut steel numerals with a shaded inward bevel.
    one = [(-20, -119), (-13, -119), (-13, -93), (-20, -93)]
    two = [(-9.5, -119), (20, -119), (20, -102.5), (-2.5, -102.5), (-2.5, -97.5), (20, -97.5), (20, -93),
           (-9.5, -93), (-9.5, -109.5), (13, -109.5), (13, -114), (-9.5, -114)]
    six = [(-16, 94), (16, 94), (16, 98.5), (-8.5, 98.5), (-8.5, 103), (16, 103), (16, 120), (-16, 120)]
    six_hole = [(-8.5, 110.5), (10, 110.5), (10, 115.5), (-8.5, 115.5)]

    numerals = " ".join(poly(p) for p in (one, two, six, six_hole))
    # The facet along each numeral's edge nearest the centre, in shade.
    bevel = " ".join(poly(p) for p in (
        [(-20, -93), (-13, -93), (-13.6, -88.5), (-19.4, -88.5)],
        [(-9.5, -93), (20, -93), (19.4, -88.5), (-8.9, -88.5)],
        [(-15.4, 89.5), (15.4, 89.5), (16, 94), (-16, 94)]))

    # Date window: steel frame, shaded inner bevel, light aperture (the app draws the digit).
    def rect(w, h):
        return poly([(DATE_CX - w / 2, -h / 2), (DATE_CX + w / 2, -h / 2), (DATE_CX + w / 2, h / 2),
                     (DATE_CX - w / 2, h / 2)])

    L.path("indices", " ".join(shade_facets), POLISH_DARK)
    L.path("indices", bevel, POLISH_DARK)
    L.path("indices", rect(DATE_W, DATE_H), POLISH)
    L.path("indices", rect(DATE_W - 3, DATE_H - 3), POLISH_DARK)
    L.path("indices", " ".join(lit_facets), POLISH)
    L.path("indices", numerals, POLISH, "evenOdd")
    L.path("indices", " ".join(edges) + " " + rect(DATE_W, DATE_H), stroke=POLISH_EDGE, stroke_w="0.5")
    L.path("fixed", rect(APERTURE_W, APERTURE_H), APERTURE)
    return L


TRACK_OUT = inset(BEZEL_IN, WALL_W)


def rel(points):
    """Polygon from hand points (x across, y up towards the tip)."""
    return poly([(x, -y) for x, y in points])


def mirror_half(points):
    """The right half (x >= 0) of a symmetric outline given as its right side, tail to tip."""
    return rel([(0, points[0][1])] + points + [(0, points[-1][1])])


def faceted(h, section, right_side, hole=None):
    """A symmetric hand part: the whole outline lit, its right half shaded, a window cut through both."""
    left_side = [(-x, y) for x, y in reversed(right_side)]
    whole = rel(right_side + left_side)
    half = mirror_half(right_side)
    if hole:
        whole += " " + rel(hole)
        half += " " + rel([(max(0.0, x), y) for x, y in hole])
    light, dark = h.defaults[section], HAND_DARK
    h.path(section, whole, light, fill_type="evenOdd")
    h.path(section, half, dark, fill_type="evenOdd")


def hour_hand():
    """A plank 16 wide end to end (measured): skeleton window near the hub, lume plot, pointed tip."""
    h = dialkit.Hand(DEFAULTS, 78)
    right = [(4.5, -39), (8, -34.5), (8, 65), (0, 76)]
    faceted(h, "hands", right, hole=[(-5.2, 19), (5.2, 19), (5.2, 34), (-5.2, 34)])
    h.path("lume", rel([(-4.3, 36), (4.3, 36), (4.3, 63), (0, 70), (-4.3, 63)]), LUME)
    return h


def minute_hand():
    """Broad tail, then a gently tapering blade (14 wide at the hub, 10 near the tip, measured)."""
    h = dialkit.Hand(DEFAULTS, 116)
    right = [(4.5, -38), (8, -33.5), (8, -2), (7, 14), (5, 105), (0, 114.5)]
    faceted(h, "hands", right, hole=[(-4, 38), (4, 38), (3.8, 48), (-3.8, 48)])
    h.path("lume", rel([(-3.4, 50), (3.4, 50), (2.4, 104), (0, 109.5), (-2.4, 104)]), LUME)
    return h


def seconds_hand():
    h = dialkit.Hand(DEFAULTS, 113)
    faceted(h, "seconds", [(0, -42), (2.6, -20), (1.1, 0), (0.45, 60), (0.3, 111)])
    h.path("seconds", circle(4.4), HAND_LIGHT)
    return h


def circle(r):
    return f"M{f(C - r)},{f(C)} A{f(r)},{f(r)} 0 1,0 {f(C + r)},{f(C)} A{f(r)},{f(r)} 0 1,0 {f(C - r)},{f(C)} Z"


def cap():
    """The seconds hand's cap: round, so it is a still image on top of every hand."""
    h = dialkit.Hand(DEFAULTS, 6)
    h.path("seconds", circle(3.9), HAND_LIGHT, stroke=POLISH_EDGE, stroke_w="0.6")
    h.path("seconds", circle(2.2), stroke=POLISH_DARK, stroke_w="0.5")
    h.path("seconds", circle(0.9), POLISH_EDGE)
    return h.parts["seconds"]


def hand_parts():
    hour, minute, second = hour_hand(), minute_hand(), seconds_hand()
    return [("hour", hour, "hands"), ("hour", hour, "lume"),
            ("minute", minute, "hands"), ("minute", minute, "lume"),
            ("second", second, "seconds")]


def svg_preview(path, layers, parts, cap_body, angles=(304.3, 51.6, 216)):
    """The face in its default colours at 10:08:36, for comparing with the photo."""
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
    body = conv("".join(r[2] for r in layers.runs))
    for part, angle in zip(("hour", "minute", "second"), angles):
        real = "".join(hand.parts[section][1] for p, hand, section in parts if p == part)
        body += f'\n<g transform="rotate({angle} {C} {C})">' + conv(real) + "</g>"
    body += conv(cap_body)
    with open(path, "w") as fh:
        fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">\n'
                 + body + "\n</svg>\n")


def main():
    layers = dial()
    names = layers.write(OUT, "octagon_dial", SIZE_DP, TOOL)
    dialkit.remove_stale(OUT, "octagon_dial", {n for n, _ in names})

    parts = []
    full = {}
    hp = hand_parts()
    for part, hand, section in hp:
        name = f"octagon_{part}_{section}"
        with open(os.path.join(OUT, name + ".xml"), "w") as fh:
            fh.write(dialkit.vector(hand.parts[section][0], SIZE_DP, extent=hand.extent, tool=TOOL))
        parts.append((part, name, section))
        full.setdefault(part, [hand, ""])
        full[part][1] += hand.parts[section][1]
    for part, (hand, body) in full.items():
        with open(os.path.join(OUT, f"octagon_{part}_full.xml"), "w") as fh:
            fh.write(dialkit.vector(body, SIZE_DP, extent=hand.extent, tool=TOOL))
    grey, real = cap()
    for name, body in (("octagon_cap", grey), ("octagon_cap_full", real)):
        with open(os.path.join(OUT, name + ".xml"), "w") as fh:
            fh.write(dialkit.vector(body, SIZE_DP, extent=6, tool=TOOL))
    with open(os.path.join(RES, "layout", "octagon_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "OctagonArt.java"), "OctagonArt", TOOL, names, parts, DEFAULTS, LABELS)
    if "--svg" in sys.argv:
        svg_preview(sys.argv[sys.argv.index("--svg") + 1], layers, hp, real)
    print("wrote", len(names), "dial layers and", len(parts), "hand parts")


if __name__ == "__main__":
    main()
