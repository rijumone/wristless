#!/usr/bin/env python3
"""Generate the vector drawables for the "Duo" face.

A slim rectangular watch with hands and a small LCD: gunmetal case with cut corners and short lugs,
two pushers on the left and one on the right, a sunray dial with a minute track and hour lines that
follow the dial's outline, a double index at 12, plain tapered hands and no seconds hand. The LCD
below them shows the month, day and weekday.

Geometry is measured in the pixels of a 1932 px reference photo, from the hands' pivot, and scaled
by K into the 400-unit space the other analog faces use, with the pivot at (200, 200). The face is
taller than wide and its pivot sits above its middle, so the dial drawables show just BOX of that
space. The dial text and the LCD's characters are drawn by the app (DuoFace.java). Run from the repo
root:

    python3 tools/gen_duo.py [--svg preview.svg] [--web docs/watches-data.js]

--web also writes the face into the website's artwork file.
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
TOOL = "tools/gen_duo.py"
SIZE_DP = 600  # per 400 units: large, as AnalogClock only scales down, never up
C = 200.0
K = 0.36       # units per photo pixel
f = dialkit.f

# The part of the space the face fills (keep in sync with DuoFace.java).
BOX = (30.0, 20.5, 340.0, 400.0)

# Default colours, sampled from the photo.
CASE = "#FFA2A3A8"
DIAL = "#FF057F74"         # the sunray's lit side; it darkens away from there
GOLD = "#FFBC9443"         # printed lines and text
HANDS = "#FFD0A750"
LCD = "#FFB39561"
INK = "#FF17130C"

DEFAULTS = {"case": CASE, "dial": DIAL, "indices": GOLD, "dial_print": GOLD, "hands": HANDS,
            "lcd": LCD, "lcd_ink": INK}
LABELS = {"case": "color_case", "dial": "color_dial", "indices": "color_hour_lines",
          "dial_print": "color_dial_print", "hands": "color_hands", "lcd": "color_lcd",
          "lcd_ink": "color_lcd_ink"}

# Outlines, outside in: (half width, top, bottom, corner cut across, corner cut down, corner radius).
BEZEL = (391, -357, 473, 84, 200, 16)
SLOPE = (371, -340, 456, 72, 166, 18)
GLASS = (336, -313, 426, 57, 108, 20)
REHAUT = (327, -298, 411, 51, 92, 20)
DIAL_EDGE = (318, -283, 396, 46, 78, 20)
TRACK = (297, -257, 249, 48, 48)

LCD_BOX = (-213, 261, 216, 359)     # left, top, right, bottom


def pt(x, y):
    return C + x * K, C + y * K


def poly(points):
    return "M" + " L".join("{},{}".format(*map(f, pt(x, y))) for x, y in points) + " Z"


def mirrored(points):
    return [(-x, y) for x, y in points]


def rect(x0, y0, x1, y1):
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def rounded(points, r):
    """A closed polygon with its corners rounded by r."""
    out = []
    n = len(points)
    for i in range(n):
        (px, py), (x, y), (qx, qy) = points[i - 1], points[i], points[(i + 1) % n]
        a, b = math.hypot(px - x, py - y), math.hypot(qx - x, qy - y)
        ra, rb = min(r, a / 2), min(r, b / 2)
        out.append(((x + (px - x) * ra / a, y + (py - y) * ra / a), (x, y),
                    (x + (qx - x) * rb / b, y + (qy - y) * rb / b)))
    d = ""
    for i, (a, c, b) in enumerate(out):
        a, c, b = pt(*a), pt(*c), pt(*b)
        d += f"{'L' if i else 'M'}{f(a[0])},{f(a[1])} Q{f(c[0])},{f(c[1])} {f(b[0])},{f(b[1])} "
    return d + "Z"


def corners(o):
    """The 8 corners of an outline, clockwise from the top edge's left end."""
    w, t, b, dx, dy = o[:5]
    return [(-w + dx, t), (w - dx, t), (w, t + dy), (w, b - dy), (w - dx, b), (-w + dx, b), (-w, b - dy), (-w, t + dy)]


def outline(o):
    return rounded(corners(o), o[5])


def facets(outer, inner):
    """The 8 quads between two outlines: top, then clockwise."""
    p, q = corners(outer), corners(inner)
    return [poly([p[i], p[(i + 1) % 8], q[(i + 1) % 8], q[i]]) for i in range(8)]


def reach(points, deg):
    """Distance from the pivot to a polygon's edge along the ray at deg (clockwise from 12)."""
    ux, uy = math.sin(math.radians(deg)), -math.cos(math.radians(deg))
    best = None
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        ex, ey = x1 - x0, y1 - y0
        den = ux * ey - uy * ex
        if abs(den) < 1e-9:
            continue
        r = (x0 * ey - y0 * ex) / den
        s = (x0 * uy - y0 * ux) / den
        if r > 0 and -1e-9 <= s <= 1 + 1e-9:
            best = r if best is None else min(best, r)
    return best


def line(deg, r0, r1, w, across=0.0):
    """A bar of width w along the ray at deg, from r0 to r1, moved sideways by across."""
    a = math.radians(deg)
    ux, uy, px, py = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    return poly([((across + s) * px + r * ux, (across + s) * py + r * uy)
                 for s, r in ((-w / 2, r0), (w / 2, r0), (w / 2, r1), (-w / 2, r1))])


def shade(colour, k):
    return colour[:3] + "".join(f"{min(255, round(int(colour[i:i + 2], 16) * k)):02X}" for i in (3, 5, 7))


def circle(x, y, r):
    cx, cy = pt(x, y)
    r *= K
    return f"M{f(cx - r)},{f(cy)} A{f(r)},{f(r)} 0 1,0 {f(cx + r)},{f(cy)} A{f(r)},{f(r)} 0 1,0 {f(cx - r)},{f(cy)} Z"


def case(L):
    def steel(d, k, **kw):
        L.path("case", d, shade(CASE, k), **kw)

    # Pushers: two on the left, one on the right, each a collar and a domed button, lit in bands.
    def pusher(side, x0, x1, x2, y0, y1, inset):
        for xa, xb, ya, yb in ((x0, x1, y0, y1), (x1, x2, y0 + inset, y1 - inset)):
            steel(rounded([(side * xa, ya), (side * xb, ya), (side * xb, yb), (side * xa, yb)], 7), 0.36)
            h = yb - ya
            for a, b, k in ((0.05, 0.22, 0.62), (0.22, 0.42, 0.98), (0.42, 0.68, 0.74), (0.68, 0.88, 0.5)):
                steel(rect(side * (xa + 1), ya + a * h, side * (xb - 2), ya + b * h), k)
        steel(rect(side * x1, y0 + 5, side * (x1 + 3), y1 - 5), 0.3)

    pusher(-1, 410, 435, 464, -132, -48, 13)
    pusher(-1, 410, 435, 464, 160, 244, 13)
    pusher(1, 410, 433, 448, -46, 42, 9)

    # The whole case: straight sides, cut corners running out into the lugs.
    right = [(257, -491), (300, -491), (306, -484), (404, -226), (417, -165), (417, 285), (404, 346), (306, 599),
             (300, 606), (257, 606), (250, 536), (-250, 536)]
    whole = [(-250, -417), (250, -417)] + right[:-1] + mirrored(right[:-1][::-1])
    steel(rounded(whole, 8), 0.34)
    body = [(-248, -414), (248, -414), (260, -487), (299, -487), (401, -224), (413, -163), (413, 283), (401, 344),
            (299, 602), (260, 602), (248, 533), (-248, 533), (-260, 602), (-299, 602), (-401, 344), (-413, 283),
            (-413, -163), (-401, -224), (-299, -487), (-260, -487)]
    steel(rounded(body, 8), 0.72)
    # Corner flanks, darker towards the bezel, and the sides with their bright outer edge.
    for m in (lambda p: p, mirrored):
        steel(poly(m([(263, -480), (292, -480), (399, -215), (385, -190), (312, -357), (252, -412)])), 0.8)
        steel(poly(m([(263, 595), (292, 595), (399, 335), (385, 308), (312, 473), (252, 531)])), 0.66)
        steel(poly(m([(411, -163), (411, 283), (403, 300), (403, -180)])), 1.0)
        steel(poly(m([(403, -180), (403, 300), (394, 290), (394, -170)])), 0.56)
        # The lugs' inner walls.
        steel(poly(m([(257, -487), (268, -487), (262, -418), (249, -412)])), 1.0)
        steel(poly(m([(257, 602), (268, 602), (262, 537), (249, 531)])), 0.44)

    # The flat blocks above and below the bezel: brushed across, lit from above.
    rnd = random.Random(11)
    for y0, y1, k0, k1, w0, w1 in ((-413, -360, 0.93, 0.84, 251, 308), (476, 532, 0.94, 0.8, 308, 251)):
        steps = 8
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            wa, wb = w0 + (w1 - w0) * t0, w0 + (w1 - w0) * t1
            ya, yb = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1 + (0.6 if i < steps - 1 else 0)
            steel(poly([(-wa, ya), (wa, ya), (wb, yb), (-wb, yb)]), k0 + (k1 - k0) * (t0 + t1) / 2)
        hair = []
        for _ in range(14):
            y = rnd.uniform(y0 + 2, y1 - 3)
            w = w0 + (w1 - w0) * (y - y0) / (y1 - y0)
            hair.append(rect(-w, y, w, y + rnd.uniform(0.6, 1.2)))
        L.path("fixed", " ".join(hair), "#16FFFFFF")
    L.path("fixed", rect(-250, -415, 250, -411.5), "#66FFFFFF")

    # The bezel: a dark edge line, a polished outer step, then a deep slope down to the glass.
    steel(outline(tuple(v + d for v, d in zip(BEZEL, (3, -3, 3, 0, 0, 0)))), 0.26)
    steel(outline(BEZEL), 0.6)
    for d, k in zip(facets(BEZEL, SLOPE), (0.52, 0.66, 0.78, 0.6, 0.5, 0.56, 0.78, 0.7)):
        steel(d, k)
    steel(outline(SLOPE), 0.5)
    for d, k in zip(facets(SLOPE, GLASS), (0.6, 0.5, 0.46, 0.44, 0.52, 0.42, 0.44, 0.52)):
        steel(d, k)
    L.path("fixed", outline(SLOPE), stroke="#59FFFFFF", stroke_w=f(2.2 * K))
    # The glass edge and the wall below it.
    steel(outline(GLASS), 0.98)
    steel(outline(tuple(v + d for v, d in zip(GLASS, (-4, 4, -4, 0, 0, 0)))), 0.5)
    for d, k in zip(facets(tuple(v + d for v, d in zip(GLASS[:5], (-4, 4, -4, 0, 0))), REHAUT),
                    (0.6, 0.7, 0.8, 0.72, 0.86, 0.66, 0.74, 0.7)):
        steel(d, k)
    L.path("fixed", outline(REHAUT), stroke="#73FFFFFF", stroke_w=f(1.8 * K))
    steel(outline(REHAUT), 0.42)


def sunray(deg):
    """The dial's brightness at an angle: lit below the hands and, less, above; darker to the sides."""
    def lobe(centre, width):
        d = abs((deg - centre + 180) % 360 - 180)
        return math.exp(-(d / width) ** 2)
    return min(1.0, 0.67 + 0.33 * lobe(176, 34) + 0.12 * lobe(2, 24) + 0.08 * lobe(90, 30) - 0.05 * lobe(300, 30))


def dial(L):
    L.path("dial", outline(tuple(v + d for v, d in zip(DIAL_EDGE, (2, -2, 2, 0, 0, 0)))), shade(DIAL, 0.3))
    L.path("dial", outline(DIAL_EDGE), shade(DIAL, 0.66))
    # Rays from the pivot, each a little brighter or darker than its neighbours; they stop short of
    # the dial's rounded corners, which keep the flat colour.
    rnd = random.Random(5)
    w, t, b, dx, dy, _ = DIAL_EDGE
    rim = corners((w - 1.5, t + 1.5, b - 1.5, dx + 2, dy + 3))
    step = 2
    for i in range(0, 360, step):
        a0, a1 = i, i + step + 0.5
        pts = [(0, 0)]
        for a in (a0, (a0 + a1) / 2, a1):
            r = reach(rim, a)
            pts.append((r * math.sin(math.radians(a)), -r * math.cos(math.radians(a))))
        L.path("dial", poly(pts), shade(DIAL, sunray(i + step / 2) * rnd.uniform(0.965, 1.0)))
    # A soft glow below the pivot, and the glass's shadow along the top.
    for r in range(190, 20, -20):
        L.path("fixed", circle(0, 0.4 * r, r), "#02FFFFFF")
    L.path("fixed", poly([(-w + dx, t), (w - dx, t), (w - dx + 3, t + 5), (-w + dx - 3, t + 5)]), "#40000000")

    # The minute track and the hour lines end on one outline, so they follow the dial's shape.
    track = corners(TRACK)
    ticks, hours = [], []
    for m in range(60):
        r = reach(track, m * 6)
        if m % 5:
            ticks.append(line(m * 6, r - 13.5, r, 3.4))
        elif m:
            inner = r - (57 if m == 30 else 64 if m % 15 == 0 else 72)
            hours.append(line(m * 6, inner, r, 6.6))
    L.path("dial_print", " ".join(ticks), shade(GOLD, 0.96))
    L.path("indices", " ".join(hours), GOLD)
    # 12: two polished bars side by side.
    L.path("indices", rect(-12.5, -257, 12.5, -193), shade(GOLD, 0.4))
    L.path("indices", " ".join(rect(x - 4.6, -257, x + 4.6, -193) for x in (-7.8, 7.8)), GOLD)
    L.path("fixed", " ".join(rect(x - 1.6, -257, x + 1.6, -193) for x in (-9, 6.6)), "#80FFF3C8")

    # The LCD: a window cut into the dial, its top and left edges in shadow.
    x0, y0, x1, y1 = LCD_BOX

    def window(d, r=11):
        return rounded([(x0 - d, y0 - d), (x1 + d, y0 - d), (x1 + d, y1 + d), (x0 - d, y1 + d)], r + d)

    L.path("dial", window(5), shade(DIAL, 0.5))
    L.path("fixed", window(5), stroke="#38FFFFFF", stroke_w=f(1.5 * K))
    L.path("lcd", window(0), LCD)
    for i, alpha in enumerate(("38", "2C", "20", "14", "0C")):
        d = 3.2 * i
        L.path("fixed", poly([(x0 + 4, y0 + d), (x1 - 4, y0 + d), (x1 - 4, y0 + d + 3.4), (x0 + 4, y0 + d + 3.4)]),
               f"#{alpha}000000")
        L.path("fixed", poly([(x0 + d, y0 + 4), (x0 + d + 3.4, y0 + 4), (x0 + d + 3.4, y1 - 4), (x0 + d, y1 - 4)]),
               f"#{alpha}000000")

    # The time-signal and alarm marks, always on: a source with four waves, and a bell.
    waves = [rounded([(170, 296), (179, 296), (182, 304), (179, 312), (170, 312)], 2)]
    for i in range(4):
        x = 184 + i * 6.6
        waves.append("M{},{} Q{},{} {},{} L{},{} Q{},{} {},{} Z".format(*map(f, (
            *pt(x, 294), *pt(x + 4.6, 304), *pt(x, 314), *pt(x + 3.4, 314), *pt(x + 8, 304), *pt(x + 3.4, 294)))))
    L.path("lcd_ink", " ".join(waves), INK)
    bell = ("M{},{} C{},{} {},{} {},{} C{},{} {},{} {},{} C{},{} {},{} {},{} C{},{} {},{} {},{} Z".format(*map(f, (
        *pt(176, 339), *pt(184, 333), *pt(177, 322), *pt(187, 321.5), *pt(187, 317), *pt(191, 317), *pt(191, 321.5),
        *pt(201, 322), *pt(194, 333), *pt(202, 339), *pt(200, 339.5), *pt(178, 339.5), *pt(176, 339)))))
    L.path("lcd_ink", bell, stroke=INK, stroke_w=f(3 * K))
    L.path("lcd_ink", rect(185, 341, 193, 346), INK)


def hand(length, w_hub, w_wide, tip):
    """A plain bar that widens a little towards its pointed end; its left half is lit."""
    h = dialkit.Hand(DEFAULTS, length * K + 2)
    right = [(w_hub / 2, 0), (w_wide / 2, -length + tip), (0.8, -length)]
    h.path("hands", poly(right + mirrored(right[::-1])), HANDS)
    h.path("hands", poly([(0, 0)] + right + [(0, -length)]), shade(HANDS, 0.78))
    return h


def hand_parts():
    return [("hour", hand(153, 11, 16, 17), "hands"), ("minute", hand(243, 10, 14.5, 16), "hands")]


def cap():
    """The hub: a flat gold disc with a turned ring and a steel pin."""
    h = dialkit.Hand(DEFAULTS, 28 * K + 0.5)
    h.path("hands", circle(0, 0, 27.5), shade(HANDS, 0.6))
    h.path("hands", circle(0, 0, 26), HANDS)
    h.path("hands", circle(0, 0, 18.5), stroke=shade(HANDS, 0.66), stroke_w=f(2.4 * K))
    h.path("hands", circle(0, 0, 12.5), shade(HANDS, 0.42))
    h.path("hands", circle(0, 0, 10.5), shade(HANDS, 0.6))
    return h


CAP_EXTENT = 28 * K + 0.5

# Printed text: string, font, cap height and centre (DuoFace.java draws the same).
TEXT = [("QUARTZ", "archivo_semibold.ttf", 18.5, -123), ("WATER RESIST", "archivo_semibold.ttf", 17, 136)]
# LCD characters: right edge of each field's last digit, baseline, height, and squeeze.
LCD_SAMPLE = [("6", -72, 339, 64, 0.85), ("30", 54, 339, 64, 0.85), ("SU", 161, 339, 57, 0.85)]


def lcd_path(text, right, base, height, squeeze):
    """Text in the LCD font, its last character's ink ending at right (ink 62..754 of an 816 advance)."""
    from fontTools.misc.transform import Transform
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    font = TTFont(os.path.join(FONTS, "dial_lcd_classic_small.ttf"))
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    s = height / 1000
    pen = SVGPathPen(glyphs, ntos=f)
    x = right - (816 * len(text) - 62) * s * squeeze
    for ch in text:
        px, py = pt(x, base)
        glyphs[cmap[ord(ch)]].draw(TransformPen(pen, Transform(s * squeeze * K, 0, 0, -s * K, px, py)))
        x += 816 * s * squeeze
    return pen.getCommands()


def preview_body(layers, parts, cap_body):
    """The whole face at 10:08 on Sunday 30 June, in the default colours, for the widget picker."""
    body = "".join(r[2] for r in layers.runs)
    for text, font, height, y in TEXT:
        n = dialkit.Numerals(os.path.join(FONTS, font), height * K, ref="H", tracking=0.02)
        body += dialkit.path_xml(n.path(text, C, C + y * K, 0), GOLD)
    body += dialkit.path_xml(" ".join(lcd_path(*s) for s in LCD_SAMPLE), INK)
    for (_, h, section), angle in zip(parts, (304, 51)):
        body += (f'    <group android:rotation="{angle}" android:pivotX="{f(C)}" android:pivotY="{f(C)}">\n'
                 + h.parts[section][1] + "    </group>\n")
    return body + cap_body


def svg(body, data_attrs=False):
    """VectorDrawable paths (and rotation groups) as SVG."""
    def path(m):
        a = dict(re.findall(r'android:(\w+)="([^"]*)"', m.group(1)))
        attrs = [f'd="{a["pathData"]}"']
        for key, name in (("fillColor", "fill"), ("strokeColor", "stroke")):
            if key in a:
                c = a[key]
                attrs.append(f'{name}="#{c[3:].lower()}"')
                if c[1:3] != "FF":
                    attrs.append(f'{name}-opacity="{int(c[1:3], 16) / 255:.3f}"')
            elif key == "fillColor":
                attrs.append('fill="none"')
        if "strokeWidth" in a:
            attrs.append(f'stroke-width="{a["strokeWidth"]}" stroke-linejoin="round"')
        if data_attrs:
            attrs.append(f'data-sec="{data_attrs}"')
            attrs += [f'data-orig-{n}="#{a[k][3:].lower()}"' for k, n in (("fillColor", "fill"), ("strokeColor", "stroke"))
                      if k in a]
        return "<path " + " ".join(attrs) + "/>"
    body = re.sub(r'<group android:rotation="([^"]*)" android:pivotX="([^"]*)" android:pivotY="([^"]*)">',
                  r'<g transform="rotate(\1 \2 \3)">', body).replace("</group>", "</g>")
    body = re.sub(r"<path\s+(.*?)\s*/>", path, body, flags=re.S)
    return re.sub(r"\n\s*", "", body)


def write_web(path, layers, parts, cap_grey, sections_labels):
    """Adds (or replaces) the face in the website's artwork, in the same form as the others."""
    dial_svg = "".join(svg(grey, section if section != "fixed" else False) for section, grey, _ in layers.runs)
    dialkit.write_web_face(path, "duo", {
        "sections": [{"key": k, "label": sections_labels[k], "defaultColor": "#" + v[3:].lower()}
                     for k, v in DEFAULTS.items()],
        "viewBox": " ".join(map(f, BOX)),
        "dial": dial_svg,
        "hands": {**{part: svg(h.parts[s][0], s) for part, h, s in parts}, "cap": svg(cap_grey, "hands")},
    })


def web_labels():
    with open(os.path.join(RES, "values", "strings.xml")) as fh:
        strings = dict(re.findall(r'<string name="(\w+)"[^>]*>(.*?)</string>', fh.read()))
    return {k: strings[v].replace(" and ", " & ") for k, v in LABELS.items()}


def main():
    layers = dialkit.Layers(DEFAULTS)
    case(layers)
    dial(layers)
    names = layers.write(OUT, "duo_dial", SIZE_DP, TOOL, box=BOX)
    dialkit.remove_stale(OUT, "duo_dial", {n for n, _ in names})
    os.remove(os.path.join(OUT, "duo_dial_full.xml"))   # the picker shows duo_preview instead

    parts = []
    hp = hand_parts()
    for part, h, section in hp:
        name = f"duo_{part}_{section}"
        with open(os.path.join(OUT, name + ".xml"), "w") as fh:
            fh.write(dialkit.vector(h.parts[section][0], SIZE_DP, extent=h.extent, tool=TOOL))
        parts.append((part, name, section))
    cap_grey, cap_real = cap().parts["hands"]
    with open(os.path.join(OUT, "duo_cap.xml"), "w") as fh:
        fh.write(dialkit.vector(cap_grey, SIZE_DP, extent=CAP_EXTENT, tool=TOOL))
    preview = preview_body(layers, hp, cap_real)
    with open(os.path.join(OUT, "duo_preview.xml"), "w") as fh:
        fh.write(dialkit.vector(preview, SIZE_DP, tool=TOOL, box=BOX))
    with open(os.path.join(RES, "layout", "duo_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, TOOL, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "DuoArt.java"), "DuoArt", TOOL, names, parts, DEFAULTS, LABELS)
    if "--svg" in sys.argv:
        with open(sys.argv[sys.argv.index("--svg") + 1], "w") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(f, BOX))}" '
                     f'width="{f(BOX[2])}" height="{f(BOX[3])}">{svg(preview)}</svg>\n')
    if "--web" in sys.argv:
        write_web(sys.argv[sys.argv.index("--web") + 1], layers, hp, cap_grey, web_labels())
    print("wrote", len(names), "dial layers and", len(parts), "hand parts")


if __name__ == "__main__":
    main()
