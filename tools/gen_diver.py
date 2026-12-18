#!/usr/bin/env python3
"""Generate the vector drawables for the "Diver" face.

A classic, unbranded dive-watch face: black 60-minute bezel, lume dots and batons, date at 3,
arrow hour hand, sword minute hand and a red seconds hand with a lume triangle, and a fluted crown
between its guards.

Geometry is measured from a reference photo in units that put the dial's centre at (200, 200) and
the case's edge at 199. The crown sticks out further, so every drawable shows HALF units either side
of the centre: the dial stays in the middle, and AnalogClock stacks the dial and hands at one size.
Text that the user can edit, and the date, are TextViews laid over the dial (see DiverFace.java).

The bezel numerals are glyph outlines from Rajdhani Bold (SIL OFL 1.1), converted to paths, so the
app does not need to ship that font. It also writes the face's line of docs/watches-data.js. Requires
fontTools. Run from the repo root:

    python3 tools/gen_diver.py [--svg preview.svg]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dialkit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "app", "src", "main", "res", "drawable")
JAVA = os.path.join(HERE, "..", "app", "src", "main", "java", "io", "github", "rijumone", "wristless")
BEZEL_FONT = os.path.join(HERE, "fonts", "Rajdhani-Bold.ttf")
SIZE_DP = 600  # large intrinsic size: AnalogClock only scales down, never up
C = 200.0
HALF = 236.0   # what the drawables show either side of the centre (DiverFace.VIEWPORT is twice this)
BOX = (C - HALF, C - HALF, 2 * HALF, 2 * HALF)

STEEL = "#FFCDD0D3"
STEEL_DARK = "#FF7C8187"
FRAME = "#FFC8CBC5"  # applied metal around the lume
BEZEL = "#FF141517"
REHAUT = "#FF1E2023"
DIAL = "#FF0C0D0F"
PRINT = "#FFDADBDA"
LUME = "#FFE9ECE6"
PIP = "#FFF2F4F5"
RED = "#FFD9283A"

# Radii (viewport units), from the reference photo.
R_CASE, R_BEZEL, R_FLANGE, R_REHAUT, R_DIAL = 199, 188, 154, 150, 137
R_NUMERAL = 171

# Date window: keep in sync with DiverFace.java.
DATE_CX = 90          # centre, right of the dial centre
DATE_W, DATE_H = 35.4, 27
DATE_RIM, DATE_BAND = 1.6, 4


def pt(r, deg):
    """Point at radius r, angle deg clockwise from 12 o'clock."""
    a = math.radians(deg)
    return C + r * math.sin(a), C - r * math.cos(a)


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def poly(points):
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in points) + " Z"


def rel(points):
    """Polygon from points relative to the centre, (x right, y up from centre)."""
    return poly([(C + x, C - y) for x, y in points])


def rot(points, deg):
    """Rotate centre-relative (x, y-up) points clockwise by deg."""
    a = math.radians(deg)
    return [(x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)) for x, y in points]


def circle(cx, cy, r):
    return (f"M{f(cx - r)},{f(cy)} A{f(r)},{f(r)} 0 1,0 {f(cx + r)},{f(cy)} "
            f"A{f(r)},{f(r)} 0 1,0 {f(cx - r)},{f(cy)} Z")


def ring(r_out, r_in):
    # With evenOdd fill, two circles make a ring.
    return circle(C, C, r_out) + " " + circle(C, C, r_in)


def bar(deg, r_in, r_out, width):
    """A rectangle along the radius at angle deg."""
    w = width / 2
    return rel(rot([(-w, r_in), (-w, r_out), (w, r_out), (w, r_in)], deg))


def vector(body, extent=None):
    return dialkit.vector(body, SIZE_DP, viewport=2 * HALF, extent=extent, tool="tools/gen_diver.py")


# Colour sections: default colours (from the photo) and their labels in the app.
DEFAULTS = {
    "case": STEEL, "bezel": BEZEL, "bezel_print": PRINT, "dial": DIAL, "dial+": REHAUT,
    "dial_print": PRINT, "indices": FRAME, "lume": LUME, "hands": STEEL, "accent": RED,
}
LABELS = {
    "case": "color_case", "bezel": "color_bezel", "bezel_print": "color_bezel_print", "dial": "color_dial",
    "dial_print": "color_dial_print", "indices": "color_indices", "lume": "color_lume", "hands": "color_hands",
    "accent": "color_accent",
}


def white(level):
    """A translucent white, for highlights brighter than the steel itself."""
    return f"#{round(level * 255):02X}FFFFFF"


def crown(L):
    """The crown at 3, between two guards that grow out of the case."""
    # Guards: a dark chamfer along the outer edge, a brushed face inside it.
    for s in (1, -1):
        L.path("case", rel([(172, 98 * s), (191, 80 * s), (205, 69 * s), (216, 59.5 * s), (219.5, 55.5 * s), (222, 46 * s),
                            (223.8, 34.5 * s), (222.8, 32 * s), (219.5, 30.6 * s), (203, 28.6 * s), (190, 28 * s)]), "#FF5F656B")
        L.path("case", rel([(172, 93 * s), (191, 75.4 * s), (205, 64.5 * s), (214.5, 56.5 * s), (216.8, 53.5 * s), (219.2, 44 * s),
                            (220.6, 35.5 * s), (218, 33.6 * s), (203, 31.4 * s), (190, 31 * s)]), "#FFB9BDC1" if s > 0 else "#FFA9ADB2")
        # The face curves away to the right, catching more light near the top of the upper guard.
        for x, level in ((203, 0.16), (208, 0.16), (212, 0.2)):
            top = 64.5 - (x - 205) * 8 / 9.5
            L.path("fixed", rel([(x, top * s), (214.5, 56.5 * s), (216.8, 53.5 * s), (219.2, 44 * s), (220.6, 35.5 * s), (218, 33.6 * s),
                                 (x, (31.4 + (x - 203) * 0.15) * s)]), white(level * (1 if s > 0 else 0.6)))
    # The stem's collar, in the shade between the guards.
    L.path("case", rel([(196, 28.6), (204.5, 28.6), (204.5, -28.6), (196, -28.6)]), "#FF2E3135")
    L.path("case", rel([(200, 24), (204.5, 24), (204.5, -24), (200, -24)]), "#FF8A9096")
    # The end cap behind, then the fluted grip.
    L.path("case", rel([(222, 23), (229, 22.2), (232.6, 18.5), (234.3, 9), (234.8, 0), (234.3, -9), (232.6, -18.5), (229, -22.2),
                        (222, -23)]), "#FF26292D")
    L.path("case", rel([(222, 21.6), (227.6, 20.8), (229.2, 17.6), (230.2, 8.5), (230.5, 0), (230.2, -8.5), (229.2, -17.6), (227.6, -20.8),
                        (222, -21.6)]), "#FF9AA0A5")
    L.path("fixed", rel([(225.6, 18.5), (227.6, 18), (228.6, 8.5), (228.8, 0), (228.6, -8.5), (227.6, -18), (225.6, -18.5)]), white(0.75))
    L.path("case", rel([(203.6, 24), (206, 26.4), (222.5, 26.4), (226, 23.4), (226, -23.4), (222.5, -26.4), (206, -26.4), (203.6, -24)]),
           "#FF2E3135")
    # Flutes round a cylinder: narrower and darker towards its edges.
    edges = [25.2, 22.6, 18.4, 12.6, 5.6, -2.0, -9.4, -15.8, -20.8, -24.2, -25.4]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        gap = 0.9
        d = rel([(205, a - gap), (207, a - gap / 3), (223, a - gap / 3), (224.6, a - gap), (224.6, b + gap), (223, b + gap / 3),
                 (207, b + gap / 3), (205, b + gap)])
        shade = ("#FF6C7278", "#FFC6CACD", "#FFC2C6CA", "#FF8D9399", "#FF757B81", "#FF9BA1A6", "#FFCBCED1", "#FFC2C6CA", "#FF959BA0",
                 "#FF62686E")[i]
        L.path("case", d, shade)
        if i in (1, 2, 6, 7):
            L.path("fixed", rel([(206.5, a - 1.2), (223, a - 1.2), (223, a - (a - b) * 0.62), (206.5, a - (a - b) * 0.62)]), white(0.55))


def dial():
    L = dialkit.Layers(DEFAULTS)
    crown(L)
    # Steel case edge with a coin-edge grip.
    L.path("case", circle(C, C, R_CASE), STEEL_DARK)
    L.path("case", circle(C, C, R_CASE - 2.5), STEEL)
    L.path("case", " ".join(bar(i * 3, R_BEZEL + 2.5, R_CASE - 2.5, 1.5) for i in range(120)), STEEL_DARK)

    # Bezel insert.
    L.path("bezel", circle(C, C, R_BEZEL), BEZEL)
    marks = []
    for m in range(1, 60):
        if m % 10 == 0:
            continue
        if m % 5 == 0:
            marks.append(bar(m * 6, 159, 183, 4.4))
        elif m < 15:
            marks.append(bar(m * 6, 165, 177, 2.8))
    L.path("bezel_print", " ".join(marks), PRINT)
    # The reference's "1" is a plain bar with no flag: use the font's "I".
    numerals = dialkit.Numerals(BEZEL_FONT, 23.0, swap={"1": "I"})
    L.path("bezel_print", " ".join(numerals.path(str(m), *pt(R_NUMERAL, m * 6), m * 6)
                                   for m in (10, 20, 30, 40, 50)), PRINT)
    # Inverted trapezium at 12 with a raised lume pip.
    L.path("indices", rel([(-27, 186.5), (27, 186.5), (11.5, 161), (-11.5, 161)]), "#FFC2C5C6",
           stroke="#FF9A9EA2", stroke_w="1")
    L.path("lume", circle(C, C - 175, 9.2), PIP)
    L.path("indices", circle(C, C - 175, 9.2), stroke="#FFA9ADB1", stroke_w="1.2")

    # Flange, chapter ring (rehaut) with minute ticks, dial.
    L.path("case", ring(R_FLANGE, R_REHAUT), STEEL_DARK, "evenOdd")
    L.path("dial+", circle(C, C, R_REHAUT), REHAUT)
    ticks = [bar(m * 6, 141, 147.5, 3.6 if m % 5 == 0 else 1.7) for m in range(60)]
    L.path("dial_print", " ".join(ticks), PRINT)
    L.path("dial", circle(C, C, R_DIAL), DIAL)

    # Hour indices (outer dimensions; the frame stroke straddles the outline, hence the 1.7 insets).
    k = 1.7
    shapes = []
    # 12: two batons, tapering towards the centre.
    shapes.append(rel([(-20.5 + k, 130 - k), (-1.2 - k, 130 - k), (-1.8 - k, 93 + k), (-12 + k, 93 + k)]))
    shapes.append(rel([(1.2 + k, 130 - k), (20.5 - k, 130 - k), (12 - k, 93 + k), (1.8 + k, 93 + k)]))
    # 6 and 9: single batons. 3: a short baton beside the date window.
    shapes.append(bar(180, 93 + k, 130 - k, 18 - 2 * k))
    shapes.append(bar(270, 93 + k, 128 - k, 18 - 2 * k))
    shapes.append(bar(90, 115 + k, 136 - k, 19 - 2 * k))
    for h in (1, 2, 4, 5, 7, 8, 10, 11):
        x, y = pt(113.6, h * 30)
        shapes.append(circle(x, y, 9.5 - k))
    L.path("lume", " ".join(shapes), LUME)
    L.path("indices", " ".join(shapes), stroke=FRAME, stroke_w="3.4")

    # Date window: metal rim, black band, light aperture. The digit is drawn on top by the app.
    def rect(w, h):
        x0, y0 = C + DATE_CX - w / 2, C - h / 2
        return poly([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)])
    L.path("indices", rect(DATE_W, DATE_H), FRAME)
    L.path("fixed", rect(DATE_W - 2 * DATE_RIM, DATE_H - 2 * DATE_RIM), "#FF0E0F10")
    inset = 2 * (DATE_RIM + DATE_BAND)
    L.path("fixed", rect(DATE_W - inset, DATE_H - inset), "#FFE3E3DF")
    return L


def hour_hand():
    """Arrow hour hand: framed shaft with lume, broad swept-back arrowhead, round boss."""
    frame = [(-5, -8), (-5, 52), (-13, 45), (0, 78), (13, 45), (5, 52), (5, -8)]
    lume = [(-2.4, 20), (-2.4, 54), (-8.2, 49.5), (0, 71), (8.2, 49.5), (2.4, 54), (2.4, 20)]
    h = dialkit.Hand(DEFAULTS, 82)
    h.path("hands", rel(frame), STEEL, stroke=STEEL_DARK, stroke_w="0.8")
    h.path("hands", circle(C, C, 10), STEEL, stroke=STEEL_DARK, stroke_w="0.8")
    h.path("lume", rel(lume), LUME)
    return h


def minute_hand():
    """Sword minute hand with a lume insert."""
    frame = [(-4.5, -10), (-4.5, 108), (0, 122), (4.5, 108), (4.5, -10)]
    lume = [(-2.3, 18), (-2.3, 107), (0, 114), (2.3, 107), (2.3, 18)]
    h = dialkit.Hand(DEFAULTS, 126)
    h.path("hands", rel(frame), STEEL, stroke=STEEL_DARK, stroke_w="0.8")
    h.path("hands", circle(C, C, 7), STEEL, stroke=STEEL_DARK, stroke_w="0.8")
    h.path("lume", rel(lume), LUME)
    return h


def seconds_hand():
    """Red seconds hand with a lume triangle near the tip and a steel counterweight."""
    h = dialkit.Hand(DEFAULTS, 125)
    h.path("hands", rel([(-3.2, 0), (-2.5, -31), (2.5, -36), (3.2, 0)]), STEEL, stroke=STEEL_DARK, stroke_w="0.6")
    h.path("hands", rel([(-1.3, 0), (-1.3, 22), (1.3, 22), (1.3, 0)]), STEEL)
    h.path("lume", rel([(-5, 79), (0, 94), (5, 79)]), LUME)
    h.path("accent", rel([(-1, 22), (-0.9, 118), (0, 121), (0.9, 118), (1, 22)]), RED)
    h.path("accent", rel([(-5, 79), (0, 94), (5, 79)]), stroke=RED, stroke_w="1.3")
    return h


def cap():
    """The seconds hand's cap: round, so it is drawn as a still image on top of every hand."""
    h = dialkit.Hand(DEFAULTS, 8)
    h.path("hands", circle(C, C, 5), STEEL, stroke=STEEL_DARK, stroke_w="0.8")
    h.path("hands", circle(C, C, 1.6), STEEL_DARK)
    return h


# Hand parts bottom to top: (part, hand, section). Each becomes one AnalogClock.
def hand_parts():
    hour, minute, second = hour_hand(), minute_hand(), seconds_hand()
    return [("hour", hour, "hands"), ("hour", hour, "lume"),
            ("minute", minute, "hands"), ("minute", minute, "lume"),
            ("second", second, "hands"), ("second", second, "lume"), ("second", second, "accent")]


def main():
    os.makedirs(OUT, exist_ok=True)
    tool = "tools/gen_diver.py"
    for old in ("diver_dial.xml", "diver_hour.xml", "diver_minute.xml", "diver_second.xml"):
        if os.path.exists(os.path.join(OUT, old)):
            os.remove(os.path.join(OUT, old))
    layers = dial()
    names = layers.write(OUT, "diver_dial", SIZE_DP, tool, viewport=2 * HALF, box=BOX)
    dialkit.remove_stale(OUT, "diver_dial", {n for n, _ in names})

    parts = []
    full_hands = {}
    for part, hand, section in hand_parts():
        name = f"diver_{part}_{section}"
        with open(os.path.join(OUT, name + ".xml"), "w") as fh:
            fh.write(vector(hand.parts[section][0], hand.extent))
        parts.append((part, name, section))
        full_hands.setdefault(part, [hand, ""])
        full_hands[part][1] += hand.parts[section][1]
    for part, (hand, body) in full_hands.items():
        # Real colours, for the widget picker's preview.
        with open(os.path.join(OUT, f"diver_{part}_full.xml"), "w") as fh:
            fh.write(vector(body, hand.extent))
    with open(os.path.join(OUT, "diver_cap.xml"), "w") as fh:
        fh.write(vector(cap().parts["hands"][0], 8))
    with open(os.path.join(OUT, "diver_cap_full.xml"), "w") as fh:
        fh.write(vector(cap().parts["hands"][1], 8))
    with open(os.path.join(HERE, "..", "app", "src", "main", "res", "layout", "diver_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, tool, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "DiverArt.java"), "DiverArt", tool, names, parts,
                     DEFAULTS, LABELS)
    dialkit.write_web_analog(
        os.path.join(HERE, "..", "docs", "watches-data.js"), "diver", layers,
        {"hour": hour_hand(), "minute": minute_hand(), "second": seconds_hand(), "cap": cap()}, DEFAULTS,
        dialkit.web_labels(os.path.join(HERE, "..", "app", "src", "main", "res", "values", "strings.xml"), LABELS), BOX)
    if "--svg" in sys.argv:
        body = "".join(r[2] for r in layers.runs) + "".join(
            f'<group android:rotation="{deg}" android:pivotX="200" android:pivotY="200">' + full_hands[part][1] + "</group>"
            for part, deg in (("hour", 305), ("minute", 48), ("second", 216))) + cap().parts["hands"][1]
        with open(sys.argv[sys.argv.index("--svg") + 1], "w") as fh:
            fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(f, BOX))}">{dialkit.web_svg(body)}</svg>\n')
    print("wrote", len(names), "dial layers and", len(parts), "hand parts")


if __name__ == "__main__":
    main()
