#!/usr/bin/env python3
"""Generate the vector drawables for the "Diver" face.

A classic, unbranded dive-watch face: black 60-minute bezel, lume dots and batons, date at 3,
arrow hour hand, sword minute hand and a red seconds hand with a lume triangle.

Geometry is measured from a reference photo and expressed in a 400x400 viewport centred on
(200, 200); every drawable shares it, so AnalogClock stacks the dial and hands at the same size.
Text that the user can edit, and the date, are TextViews laid over the dial (see DiverFace.java).

The bezel numerals are glyph outlines from Rajdhani Bold (SIL OFL 1.1), converted to paths, so the
app does not need to ship that font. Requires fontTools. Run from the repo root:

    python3 tools/gen_diver.py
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
    return dialkit.vector(body, SIZE_DP, extent=extent, tool="tools/gen_diver.py")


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


def dial():
    L = dialkit.Layers(DEFAULTS)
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
    return h.parts["hands"]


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
    names = layers.write(OUT, "diver_dial", SIZE_DP, tool)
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
        fh.write(vector(cap()[0], 8))
    with open(os.path.join(OUT, "diver_cap_full.xml"), "w") as fh:
        fh.write(vector(cap()[1], 8))
    with open(os.path.join(HERE, "..", "app", "src", "main", "res", "layout", "diver_hands.xml"), "w") as fh:
        fh.write(dialkit.hands_layout(parts, tool, "@drawable/clock_hands_only_dial"))
    dialkit.java_art(os.path.join(JAVA, "DiverArt.java"), "DiverArt", tool, names, parts,
                     DEFAULTS, LABELS)
    print("wrote", len(names), "dial layers and", len(parts), "hand parts")


if __name__ == "__main__":
    main()
