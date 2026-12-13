#!/usr/bin/env python3
"""Generate the artwork and data for the "World Time" face.

A classic, unbranded digital world-time watch: steel case with four pushers, black bezel, a small
LCD analog dial with a 60-second ring, a world map, a day/date row and a large 7-segment time.

Everything is measured from a reference photo and kept in its pixel coordinates ("ref px"). The
face spans FACE_BOX; WorldFace.java places the live parts (bitmaps and clocks) over it using the
constants this script writes to WorldGeometry.java.

Outputs (paths relative to the repo root):
  res/drawable/world_face.xml        static face: case, bezel, panels, printed labels, dial ring
  res/drawable/world_dial_*.xml      LCD hands for the small dial (an AnalogClock)
  res/drawable/world_sec_*.xml       seconds digits on a wheel turned by an AnalogClock's second hand
  res/drawable/world_land.xml        land outlines for the map (Natural Earth, public domain)
  assets/zones.tsv                   time-zone id -> city name, latitude, longitude (tzdata)
  java/.../WorldGeometry.java        positions shared with WorldFace.java

The seconds wheel: AnalogClock turns its second hand in whole-second steps. The wheel carries the
60 two-digit numbers on a large circle, each pre-rotated so that the one turned into the seconds
window is upright. The window is a small clipping frame, so only that number shows.

Requires fontTools. Run from the repo root (pass --svg FILE to also write a preview SVG):

    python3 tools/gen_world.py
"""
import json
import math
import os
import sys

from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "..", "app", "src", "main")
DRAWABLE = os.path.join(MAIN, "res", "drawable")
ASSETS = os.path.join(MAIN, "assets")
JAVA = os.path.join(MAIN, "java", "io", "github", "rijumone", "wristless")
LABEL_FONT = os.path.join(MAIN, "res", "font", "archivo_expanded_bold.ttf")
SEG_FONT = os.path.join(MAIN, "res", "font", "dial_lcd_bold.ttf")   # tools/gen_lcd_font.py
DAY_FONT = os.path.join(MAIN, "res", "font", "dial_lcd.ttf")
DATE_FONT = DAY_FONT
LAND = os.path.join(HERE, "ne_110m_land.geojson")
ZONEINFO = "/usr/share/zoneinfo"

# The face, in reference-photo pixels: x, y, width, height.
FACE_BOX = (5.0, 125.0, 570.0, 595.0)
CX = 290.0  # vertical axis of symmetry

# Colours, sampled from the photo and evened out.
STEEL_EDGE = "#FF8E9297"
STEEL_HI = "#FFF0F2F4"
STEEL = "#FFC4C8CC"
STEEL_MID = "#FFA3A8AD"
STEEL_LOW = "#FFA9ADB2"
ENGRAVE = "#FF17181A"
BEZEL = "#FF1A1B1F"
BEZEL_STEP = "#FF25272C"
BEZEL_LINE = "#FFA4A8AE"
FACE = "#FF101114"
PLATE = "#FF16171A"
PLATE_EDGE = "#FF2C2E33"
WINDOW = "#FF050506"
LCD = "#FFB9BCB0"
LCD_PRINT = "#FF5C6058"   # fixed LCD print: crosshair, lines
LCD_INK = "#FF1F2124"     # active segments
RING = "#FF0B0B0D"
PRINT = "#FFE8E9EA"

# --- Geometry (ref px) -----------------------------------------------------------------------

CASE = [(128, 125), (452, 125), (528, 272), (548, 284), (548, 566), (528, 578), (452, 720),
        (128, 720), (52, 578), (32, 566), (32, 284), (52, 272)]
BEZEL_BOX = (53, 200, 527, 650)          # left, top, right, bottom
BEZEL_CHAMFER = (58, 64)                 # top, bottom corners
LINE_BOX = (93, 242, 487, 613)           # the thin bright line inside the bezel
LINE_CHAMFER = (50, 36)

SCREWS = [(167, 169), (413, 169), (166, 678), (414, 678)]
PUSHERS_Y = [(302, 356), (500, 556)]

DIAL_C = (200.0, 357.5)                  # small dial centre
DIAL_LCD_R = 60.0
DIAL_RING_R = 86.0

# LCD windows: (left, top, right, bottom) of the LCD itself; the black frame sits around it.
CITY_WIN = (301, 288, 443, 318)
MAP_WIN = (304, 339, 443, 416)
DAY_TAB = (287, 436, 443, 474)
MAIN_WIN = (136, 474, 443, 565)
DAY_DIVIDER_X = 365
FRAME = 4.5

# Map projection: x = MAP_X0 + lon * MAP_K, y = MAP_Y0 - lat * MAP_KY (from the photo's land).
MAP_X0, MAP_K = 372.0, 0.4
MAP_Y0, MAP_KY = 388.0, 0.64

# Live LCD text, placed by the ink box of a full "8" (the LCD fonts: x 62..754 of 1000, y 0..1000).
TIME_TOP, TIME_BOTTOM = 488.0, 560.0
TIME_X = (151.6, 200.0, 268.3, 316.7)    # left ink edge of each hour/minute digit
TIME_SQUEEZE = 0.94
COLON_CX = 259.5
PM_CX, PM_CY, PM_CAP = 155.5, 507.5, 11.5
DAY_TOP, DAY_BOTTOM, DAY_X, DAY_PITCH, DAY_SQUEEZE = 440.0, 470.0, 290.0, 21.0, 0.88
DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE = 440.0, 468.0, 0.72
DATE_X = (360.5, 377.0, 389.5, 401.0, 419.0)  # month tens (a narrow "1"), month, dash, day tens, day
CITY_LINE_CAP = 8.4

# Seconds: the two digits' ink box in the photo, and the wheel.
SEC_BOX = (373.0, 507.0, 433.0, 560.0)
SEC_WIN_PAD = 3.0
SEC_WHEEL_R = 690.0                      # centre of the wheel is this far above the window
SEC_DIGIT_PITCH = 31.5                   # tens to units, centre to centre
SEC_UNIT_DP = 1.5                        # dp per ref px for the wheel's intrinsic size
DIAL_UNIT_DP = 2.0                       # dp per ref px for the small dial's hands


# --- Path helpers ------------------------------------------------------------------------------

def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def poly(points):
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in points) + " Z"


def circle(cx, cy, r):
    return (f"M{f(cx - r)},{f(cy)} A{f(r)},{f(r)} 0 1,0 {f(cx + r)},{f(cy)} "
            f"A{f(r)},{f(r)} 0 1,0 {f(cx - r)},{f(cy)} Z")


def octagon(box, chamfer_top, chamfer_bottom, inset=0.0):
    l, t, r, b = box
    l, t, r, b = l + inset, t + inset, r - inset, b - inset
    ct, cb = chamfer_top - inset * 0.41, chamfer_bottom - inset * 0.41
    return [(l + ct, t), (r - ct, t), (r, t + ct), (r, b - cb), (r - cb, b), (l + cb, b), (l, b - cb), (l, t + ct)]


def rrect(l, t, r, b, rad):
    rad = min(rad, (r - l) / 2, (b - t) / 2)
    return (f"M{f(l + rad)},{f(t)} H{f(r - rad)} A{f(rad)},{f(rad)} 0 0,1 {f(r)},{f(t + rad)} "
            f"V{f(b - rad)} A{f(rad)},{f(rad)} 0 0,1 {f(r - rad)},{f(b)} H{f(l + rad)} "
            f"A{f(rad)},{f(rad)} 0 0,1 {f(l)},{f(b - rad)} V{f(t + rad)} "
            f"A{f(rad)},{f(rad)} 0 0,1 {f(l + rad)},{f(t)} Z")


def pt(c, r, deg):
    a = math.radians(deg)
    return c[0] + r * math.sin(a), c[1] - r * math.cos(a)


def bar(c, deg, r_in, r_out, w):
    """A radial bar at angle deg (clockwise from 12)."""
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)
    nx, ny = -uy * w / 2, ux * w / 2
    p0 = (c[0] + ux * r_in, c[1] + uy * r_in)
    p1 = (c[0] + ux * r_out, c[1] + uy * r_out)
    return poly([(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny),
                 (p0[0] - nx, p0[1] - ny)])


def square(c, deg, r, size):
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)
    vx, vy = -uy, ux
    cx, cy = c[0] + ux * r, c[1] + uy * r
    h = size / 2
    return poly([(cx + (ux * sx + vx * sy) * h, cy + (uy * sx + vy * sy) * h)
                 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


class Grad:
    """A linear gradient in viewport coordinates."""

    def __init__(self, x1, y1, x2, y2, stops):
        self.x1, self.y1, self.x2, self.y2, self.stops = x1, y1, x2, y2, stops


class Shape:
    def __init__(self, d, fill=None, stroke=None, stroke_w=None, even_odd=False):
        self.d, self.fill, self.stroke, self.stroke_w, self.even_odd = d, fill, stroke, stroke_w, even_odd


def argb_to_svg(c):
    return "#" + c[3:], int(c[1:3], 16) / 255


class Drawable:
    """Collects shapes and writes them as an Android VectorDrawable and an SVG preview."""

    def __init__(self, vw, vh, w_dp, h_dp, translate=(0.0, 0.0)):
        self.vw, self.vh, self.w_dp, self.h_dp, self.tr = vw, vh, w_dp, h_dp, translate
        self.shapes = []

    def add(self, *shapes):
        self.shapes.extend(shapes)

    def xml(self):
        out = ['<?xml version="1.0" encoding="utf-8"?>',
               '<!-- Generated by tools/gen_world.py: do not edit. -->',
               '<vector xmlns:android="http://schemas.android.com/apk/res/android"',
               '    xmlns:aapt="http://schemas.android.com/aapt"',
               f'    android:width="{f(self.w_dp)}dp" android:height="{f(self.h_dp)}dp"',
               f'    android:viewportWidth="{f(self.vw)}" android:viewportHeight="{f(self.vh)}">',
               f'    <group android:translateX="{f(self.tr[0])}" android:translateY="{f(self.tr[1])}">']
        for s in self._split():
            attrs = [f'android:pathData="{s.d}"']
            if isinstance(s.fill, str):
                attrs.append(f'android:fillColor="{s.fill}"')
            if s.even_odd:
                attrs.append('android:fillType="evenOdd"')
            if s.stroke:
                attrs.append(f'android:strokeColor="{s.stroke}" android:strokeWidth="{f(s.stroke_w)}"')
            if isinstance(s.fill, Grad):
                g = s.fill
                stops = "".join(f'<item android:offset="{f(o)}" android:color="{c}"/>' for o, c in g.stops)
                out.append(f'        <path {" ".join(attrs)}><aapt:attr name="android:fillColor">'
                           f'<gradient android:type="linear" android:startX="{f(g.x1)}" '
                           f'android:startY="{f(g.y1)}" android:endX="{f(g.x2)}" android:endY="{f(g.y2)}">'
                           f'{stops}</gradient></aapt:attr></path>')
            else:
                out.append(f'        <path {" ".join(attrs)} />')
        out += ['    </group>', '</vector>', '']
        return "\n".join(out)

    def _split(self, limit=30000):
        """Android rejects path strings over 32K characters: split long ones at subpaths."""
        out = []
        for s in self.shapes:
            if len(s.d) <= limit:
                out.append(s)
                continue
            if isinstance(s.fill, Grad) or s.even_odd:
                raise ValueError("can't split a gradient or even-odd path")
            chunk = ""
            for sub in ("M" + p for p in s.d.split("M") if p.strip()):
                if chunk and len(chunk) + len(sub) > limit:
                    out.append(Shape(chunk, s.fill, s.stroke, s.stroke_w))
                    chunk = ""
                chunk += sub
            out.append(Shape(chunk, s.fill, s.stroke, s.stroke_w))
        return out

    def svg_body(self):
        defs, body = [], []
        for i, s in enumerate(self.shapes):
            if isinstance(s.fill, Grad):
                g = s.fill
                stops = "".join(
                    f'<stop offset="{o}" stop-color="{argb_to_svg(c)[0]}" stop-opacity="{argb_to_svg(c)[1]:.3f}"/>'
                    for o, c in g.stops)
                defs.append(f'<linearGradient id="g{id(self)}_{i}" gradientUnits="userSpaceOnUse" '
                            f'x1="{g.x1}" y1="{g.y1}" x2="{g.x2}" y2="{g.y2}">{stops}</linearGradient>')
                fill = f'url(#g{id(self)}_{i})'
                op = 1
            elif s.fill:
                fill, op = argb_to_svg(s.fill)
            else:
                fill, op = "none", 1
            st = ""
            if s.stroke:
                sc, so = argb_to_svg(s.stroke)
                st = f' stroke="{sc}" stroke-opacity="{so:.3f}" stroke-width="{s.stroke_w}"'
            rule = ' fill-rule="evenodd"' if s.even_odd else ""
            body.append(f'<path d="{s.d}" fill="{fill}" fill-opacity="{op:.3f}"{rule}{st}/>')
        return defs, body


class Glyphs:
    """Text as paths, from a font's glyph outlines."""

    def __init__(self, font_path):
        self.font = TTFont(font_path)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        bp = BoundsPen(self.glyphs)
        self.glyphs[self.cmap[ord("H" if ord("H") in self.cmap else "8")]].draw(bp)
        self.cap = bp.bounds[3]

    def path(self, text, cx, cy, cap_h, deg=0.0, squeeze=1.0, tracking=0.0):
        """Text centred on (cx, cy) with the given cap height, turned deg clockwise."""
        names = [self.cmap[ord(ch)] for ch in text]
        s = cap_h / self.cap
        track = tracking / s
        width = sum(self.glyphs[n].width for n in names) + track * (len(names) - 1)
        pen = SVGPathPen(self.glyphs)
        x = 0.0
        for n in names:
            t = (Transform().translate(cx, cy).rotate(math.radians(deg)).scale(s * squeeze, -s)
                 .translate(x - width / 2, -self.cap / 2))
            self.glyphs[n].draw(TransformPen(pen, t))
            x += self.glyphs[n].width + track
        return pen.getCommands()


# --- The face ----------------------------------------------------------------------------------

def face():
    x0, y0, w, h = FACE_BOX
    d = Drawable(w, h, w, h, (-x0, -y0))
    labels = Glyphs(LABEL_FONT)

    # Pushers and their guards, both sides.
    for side in (-1, 1):
        def sx(x):
            return CX + side * (x - CX)
        for top, bottom in PUSHERS_Y:
            l, r = sorted((sx(6), sx(34)))
            d.add(Shape(rrect(l, top, r, bottom, 4),
                        Grad(0, top, 0, bottom, [(0, "#FF7D8186"), (0.25, "#FFE9EBED"), (0.5, "#FFB5B9BD"),
                                                 (0.8, "#FFF2F3F4"), (1, "#FF7D8186")]),
                        STEEL_EDGE, 0.8))
            cap = sorted((sx(6), sx(12)))
            d.add(Shape(rrect(cap[0], top + 2, cap[1], bottom - 2, 3), "#33000000"))

    # Case: brushed steel with a bright lip at the bottom of the top band.
    d.add(Shape(poly(CASE), Grad(0, 125, 0, 720, [(0, STEEL), (0.1, STEEL_HI), (0.13, STEEL_MID),
                                                  (0.5, STEEL), (0.87, STEEL_MID), (0.9, STEEL_HI),
                                                  (1, STEEL)]), STEEL_EDGE, 1.2))
    for top, bottom in ((134, 196), (654, 713)):
        d.add(Shape(poly([(160, top), (420, top), (440, bottom), (140, bottom)]),
                    Grad(0, top, 0, bottom, [(0, "#FFD3D6D9"), (0.7, "#FFB9BDC1"), (0.92, "#FFE9EBED"), (1, "#FF9DA1A6")])))
    for x_, y_ in SCREWS:
        d.add(Shape(circle(x_, y_, 15), Grad(0, y_ - 15, 0, y_ + 15, [(0, "#FF9DA1A6"), (1, "#FFE6E8EA")]),
                    "#FF7E8287", 0.9))
        d.add(Shape(circle(x_, y_, 9.5), Grad(x_ - 9, y_ - 9, x_ + 7, y_ + 9,
                                              [(0, "#FFFBFBFC"), (0.55, "#FFC9CCD0"), (1, "#FF8C9095")])))

    # Bezel: black octagon with an inner step and a thin bright line around the face.
    d.add(Shape(poly(octagon(BEZEL_BOX, *BEZEL_CHAMFER)), BEZEL, "#FF0C0C0E", 1.2))
    d.add(Shape(poly(octagon(BEZEL_BOX, *BEZEL_CHAMFER, inset=30)), BEZEL_STEP))
    d.add(Shape(poly(octagon(LINE_BOX, *LINE_CHAMFER)), FACE, BEZEL_LINE, 1.6))

    # Small dial: raised plate, black seconds ring, LCD.
    pl, pt_, pr, pb = 117, 276, 283, 441
    d.add(Shape(rrect(pl, pt_, pr, pb, 16), PLATE, PLATE_EDGE, 1.2))
    for x_, y_ in ((132, 292), (268, 292), (132, 425), (268, 425)):
        d.add(Shape(circle(x_, y_, 6.5), "#FF0D0E10", PLATE_EDGE, 1.2))
    d.add(Shape(circle(*DIAL_C, DIAL_RING_R), RING, "#FF34363B", 1.2))
    ticks = []
    for s in range(60):
        if s % 5 == 0:
            ticks.append(square(DIAL_C, s * 6, 68.5, 4.2))
        else:
            ticks.append(bar(DIAL_C, s * 6, 66.5, 70.5, 1.6))
    d.add(Shape(" ".join(ticks), PRINT))
    nums = []
    for s in range(0, 60, 5):
        text = "60" if s == 0 else f"{s:02d}"
        deg = s * 6
        # Tops face outwards, except across the bottom, where they face the centre to stay readable.
        turn = deg if (deg <= 90 or deg >= 270) else deg + 180
        x_, y_ = pt(DIAL_C, 77, deg)
        nums.append(labels.path(text, x_, y_, 8.4, turn, squeeze=0.78, tracking=0.6))
    d.add(Shape(" ".join(nums), PRINT))
    d.add(Shape(circle(*DIAL_C, DIAL_LCD_R + 1.5), "#FF050506"))
    d.add(Shape(circle(*DIAL_C, DIAL_LCD_R), LCD))
    cross = [bar(DIAL_C, a, 19, DIAL_LCD_R, 1.1) for a in (0, 90, 180, 270)]
    d.add(Shape(" ".join(cross), LCD_PRINT))
    ring_d = circle(*DIAL_C, 48.6) + " " + circle(*DIAL_C, 47.5)
    d.add(Shape(ring_d, LCD_PRINT, even_odd=True))
    d.add(Shape(circle(*DIAL_C, 19), LCD_INK))

    # LCD windows with their black frames.
    for win in (CITY_WIN, MAP_WIN):
        l, t, r, b = win
        d.add(Shape(rrect(l - FRAME, t - FRAME, r + FRAME, b + FRAME, 10), WINDOW))
        d.add(Shape(rrect(l, t, r, b, 7), LCD))
    l, t, r, b = CITY_WIN
    mid = (t + b) / 2
    d.add(Shape(poly([(l + 4, mid - 0.5), (r - 4, mid - 0.5), (r - 4, mid + 0.5), (l + 4, mid + 0.5)]), LCD_PRINT))
    panel = main_panel()
    d.add(Shape(panel(FRAME), WINDOW))
    d.add(Shape(panel(0), LCD))
    tl, tt, tr, tb = DAY_TAB
    d.add(Shape(poly([(DAY_DIVIDER_X - 0.6, tt + 2), (DAY_DIVIDER_X + 0.6, tt + 2),
                      (DAY_DIVIDER_X + 0.6, tb - 2), (DAY_DIVIDER_X - 0.6, tb - 2)]), LCD_PRINT))
    d.add(Shape(poly([(tl + 2, tb - 1.4), (tr - 2, tb - 1.4), (tr - 2, tb - 0.4), (tl + 2, tb - 0.4)]),
                LCD_PRINT))

    # Fixed labels by the pushers.
    side = [labels.path("ADJUST", 106, 373.5, 10.5, -90),
            labels.path("MODE", 106, 511, 10.5, -90),
            labels.path("LIGHT", 463, 340, 10.5, 90),
            labels.path("SEARCH", 463, 500, 10.5, 90)]
    d.add(Shape(" ".join(side), PRINT))
    return d


def main_panel():
    """The main LCD and the day/date tab above its right half, as one outline grown by g."""
    def outline(g):
        ml, mt, mr, mb = MAIN_WIN
        tl, tt, tr, tb = DAY_TAB
        ml, mt, mr, mb = ml - g, mt - g, mr + g, mb + g
        tl, tt, tr = tl - g, tt - g, tr + g
        r1, r2 = 8 + g * 0.5, 6
        return (f"M{f(ml + r1)},{f(mt)} H{f(tl - r2)} A{r2},{r2} 0 0,0 {f(tl)},{f(mt - r2)} "
                f"V{f(tt + r1)} A{f(r1)},{f(r1)} 0 0,1 {f(tl + r1)},{f(tt)} H{f(tr - r1)} "
                f"A{f(r1)},{f(r1)} 0 0,1 {f(tr)},{f(tt + r1)} V{f(mb - r1)} "
                f"A{f(r1)},{f(r1)} 0 0,1 {f(mr - r1)},{f(mb)} H{f(ml + r1)} "
                f"A{f(r1)},{f(r1)} 0 0,1 {f(ml)},{f(mb - r1)} V{f(mt + r1)} "
                f"A{f(r1)},{f(r1)} 0 0,1 {f(ml + r1)},{f(mt)} Z")
    return outline


# --- Small dial hands ----------------------------------------------------------------------------

def dial_hand(pieces):
    """An LCD hand for the small dial, pointing at 12; pieces are (r_in, r_out, width)."""
    size = 2 * DIAL_LCD_R
    d = Drawable(size, size, size * DIAL_UNIT_DP, size * DIAL_UNIT_DP)
    c = (DIAL_LCD_R, DIAL_LCD_R)
    d.add(Shape(" ".join(bar(c, 0, a, b, w) for a, b, w in pieces), LCD_INK))
    return d


# --- Seconds wheel ------------------------------------------------------------------------------

SEC_CELL = 64.0  # square box around one digit, ref px (room to turn)


def seconds_digits():
    """One square drawable per digit, the digit upright and centred."""
    seg = Glyphs(SEG_FONT)
    font = seg.font
    out = {}
    l, t, r, b = SEC_BOX
    height = b - t
    s = height / 1000.0
    for n in range(10):
        name = seg.cmap[ord(str(n))]
        pen = SVGPathPen(seg.glyphs)
        # Ink of "8" spans x 62..754 of an 816 advance; centre it in the cell, squeezed to the photo.
        t_ = (Transform().translate(SEC_CELL / 2, SEC_CELL / 2).scale(s * SEC_SQUEEZE, -s)
              .translate(-408, -500))
        seg.glyphs[name].draw(TransformPen(pen, t_))
        d = Drawable(SEC_CELL, SEC_CELL, SEC_CELL * SEC_UNIT_DP, SEC_CELL * SEC_UNIT_DP)
        d.add(Shape(pen.getCommands(), LCD_INK))
        out[n] = d
    del font
    return out


SEC_SQUEEZE = 0.78


def seconds_wheel():
    """Layer-list XML: every second's two digits at their place on the wheel."""
    radius = SEC_WHEEL_R
    size = 2 * (radius + SEC_CELL)
    c = size / 2
    unit = SEC_UNIT_DP
    items = [f'    <item android:width="{round(size * unit)}dp" android:height="{round(size * unit)}dp" '
             f'android:drawable="@android:color/transparent" />']
    # In wheel coordinates the window is straight down from the centre: (0, +radius).
    for sec in range(60):
        turn = -6 * sec  # the hand turns +6*sec; pre-turn so the digits are upright in the window
        for digit, dx in ((sec // 10, -SEC_DIGIT_PITCH / 2), (sec % 10, SEC_DIGIT_PITCH / 2)):
            a = math.radians(turn)
            x, y = dx, radius
            px = x * math.cos(a) - y * math.sin(a)
            py = x * math.sin(a) + y * math.cos(a)
            left = (c + px - SEC_CELL / 2) * unit
            top = (c + py - SEC_CELL / 2) * unit
            items.append(
                f'    <item android:left="{round(left)}dp" android:top="{round(top)}dp" '
                f'android:width="{round(SEC_CELL * unit)}dp" android:height="{round(SEC_CELL * unit)}dp">'
                f'<rotate android:drawable="@drawable/world_sec_{digit}" android:fromDegrees="{turn}" '
                f'android:toDegrees="{turn}" android:pivotX="50%" android:pivotY="50%" /></item>')
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by tools/gen_world.py: do not edit. -->\n'
           '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n'
           + "\n".join(items) + "\n</layer-list>\n")
    return xml, size


def frame_shape(size_dp):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by tools/gen_world.py: do not edit. -->\n'
            '<!-- Transparent AnalogClock dial: fixes the size the hands are scaled from. -->\n'
            '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">\n'
            '    <solid android:color="@android:color/transparent" />\n'
            f'    <size android:width="{round(size_dp)}dp" android:height="{round(size_dp)}dp" />\n</shape>\n')


# --- Map ---------------------------------------------------------------------------------------

def land():
    """Land in plain degrees: x = lon + 180, y = 90 - lat."""
    with open(LAND) as fh:
        data = json.load(fh)
    parts = []
    for feat in data["features"]:
        g = feat["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for p in polys:
            for ring_ in p:
                pts = [(lon + 180, 90 - lat) for lon, lat in ring_]
                if len(pts) >= 4:
                    parts.append(poly(pts[:-1]))
    d = Drawable(360, 180, 360, 180)
    d.add(Shape(" ".join(parts), "#FF000000"))
    return d


# --- Time zones --------------------------------------------------------------------------------

def coord(s):
    """ISO 6709 +DDMM[SS]+DDDMM[SS] -> (lat, lon)."""
    i = max(s.rfind("+"), s.rfind("-"))
    lat, lon = s[:i], s[i:]

    def dms(v, deg_digits):
        sign = -1 if v[0] == "-" else 1
        v = v[1:]
        d_, m = int(v[:deg_digits]), int(v[deg_digits:deg_digits + 2])
        sec = int(v[deg_digits + 2:] or 0)
        return sign * (d_ + m / 60 + sec / 3600)
    return dms(lat, 2), dms(lon, 3)


def zones():
    places = {}
    for name in ("zone1970.tab", "zone.tab"):  # zone.tab last: one entry per country, more cities
        with open(os.path.join(ZONEINFO, name)) as fh:
            for line in fh:
                if line.startswith("#") or not line.strip():
                    continue
                cols = line.rstrip("\n").split("\t")
                places[cols[2]] = coord(cols[1])
    links = {}
    with open(os.path.join(ZONEINFO, "tzdata.zi")) as fh:
        for line in fh:
            if line.startswith("L "):
                _, target, alias = line.split()
                links[alias] = target
    rows = []
    for zid in sorted(set(places) | set(links)):
        target = zid
        for _ in range(5):
            if target in places:
                break
            target = links.get(target, target)
        if target not in places:
            continue
        lat, lon = places[zid] if zid in places else places[target]
        rows.append(f"{zid}\t{lat:.2f}\t{lon:.2f}")
    return "# Generated by tools/gen_world.py from tzdata (public domain): id, latitude, longitude.\n" + \
        "\n".join(rows) + "\n"


# --- Picker preview ------------------------------------------------------------------------------

def seg_text(font_path, text, xs, top, bottom, squeeze):
    """Segment-font text, each character placed by the left ink edge of a full "8" at xs[i]."""
    g = Glyphs(font_path)
    s = (bottom - top) / 1000.0
    pen = SVGPathPen(g.glyphs)
    for ch, x in zip(text, xs):
        if ch == " ":
            continue
        t = Transform().translate(x - 62 * s * squeeze, bottom).scale(s * squeeze, -s)
        g.glyphs[g.cmap[ord(ch)]].draw(TransformPen(pen, t))
    return pen.getCommands()


def preview():
    """The face showing 10:08:36 on a Sunday, for the widget picker."""
    d = face()
    x0, y0, w, h = FACE_BOX
    # Map: land in grey, clipped to the window by drawing only what falls inside it.
    with open(LAND) as fh:
        data = json.load(fh)
    parts = []
    for feat in data["features"]:
        g = feat["geometry"]
        for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            for ring_ in p:
                pts = [(min(max(MAP_X0 + lon * MAP_K, MAP_WIN[0] + 1), MAP_WIN[2] - 1),
                        min(max(MAP_Y0 - lat * MAP_KY, MAP_WIN[1] + 1), MAP_WIN[3] - 1)) for lon, lat in ring_]
                parts.append(poly(pts[:-1]))
    d.add(Shape(" ".join(parts), "#FF80867F"))
    sec_s = SEC_BOX
    digits = seg_text(SEG_FONT, "1008", TIME_X, TIME_TOP, TIME_BOTTOM, TIME_SQUEEZE)
    secs = seg_text(SEG_FONT, "36", (sec_s[0], sec_s[0] + SEC_DIGIT_PITCH), sec_s[1], sec_s[3], SEC_SQUEEZE)
    day = seg_text(DAY_FONT, "SUN", [DAY_X + i * DAY_PITCH for i in range(3)], DAY_TOP, DAY_BOTTOM, DAY_SQUEEZE)
    date = seg_text(DATE_FONT, " 6-30", DATE_X, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE)
    colon = " ".join(poly([(COLON_CX + dx - 3 + k, y), (COLON_CX + dx + 3 + k, y), (COLON_CX + dx + 2.2 + k, y + 7),
                           (COLON_CX + dx - 3.8 + k, y + 7)]) for dx, y, k in ((1.5, 507, 0), (-1.5, 540, 0)))
    d.add(Shape(" ".join([digits, secs, day, date, colon]), LCD_INK))
    return d


# --- Output ------------------------------------------------------------------------------------

def java(wheel_size):
    x0, y0, w, h = FACE_BOX
    l, t, r, b = SEC_BOX
    win = (l - SEC_WIN_PAD, t - SEC_WIN_PAD, r + SEC_WIN_PAD, b + SEC_WIN_PAD)
    wcx = (win[0] + win[2]) / 2
    wcy = (t + b) / 2
    vals = {
        "FACE_X": x0, "FACE_Y": y0, "FACE_W": w, "FACE_H": h,
        "DIAL_CX": DIAL_C[0], "DIAL_CY": DIAL_C[1], "DIAL_SIZE": 2 * DIAL_LCD_R,
        "SEC_WIN_L": win[0], "SEC_WIN_T": win[1], "SEC_WIN_R": win[2], "SEC_WIN_B": win[3],
        "SEC_WHEEL_CX": wcx, "SEC_WHEEL_CY": wcy - SEC_WHEEL_R, "SEC_WHEEL_SIZE": wheel_size,
        "SEC_UNIT_DP": SEC_UNIT_DP, "DIAL_UNIT_DP": DIAL_UNIT_DP,
        "CITY_L": CITY_WIN[0], "CITY_T": CITY_WIN[1], "CITY_R": CITY_WIN[2], "CITY_B": CITY_WIN[3],
        "MAP_L": MAP_WIN[0], "MAP_T": MAP_WIN[1], "MAP_R": MAP_WIN[2], "MAP_B": MAP_WIN[3],
        "MAP_X0": MAP_X0, "MAP_K": MAP_K, "MAP_Y0": MAP_Y0, "MAP_KY": MAP_KY,
        "DAY_L": DAY_TAB[0], "DAY_T": DAY_TAB[1], "DAY_R": DAY_TAB[2], "DAY_B": DAY_TAB[3],
        "DAY_DIVIDER_X": DAY_DIVIDER_X,
        "TIME_TOP": TIME_TOP, "TIME_BOTTOM": TIME_BOTTOM, "TIME_SQUEEZE": TIME_SQUEEZE,
        "TIME_X0": TIME_X[0], "TIME_X1": TIME_X[1], "TIME_X2": TIME_X[2], "TIME_X3": TIME_X[3],
        "COLON_CX": COLON_CX, "PM_CX": PM_CX, "PM_CY": PM_CY, "PM_CAP": PM_CAP,
        "DAY_TOP": DAY_TOP, "DAY_BOTTOM": DAY_BOTTOM, "DAY_X": DAY_X, "DAY_PITCH": DAY_PITCH,
        "DAY_SQUEEZE": DAY_SQUEEZE, "DATE_TOP": DATE_TOP, "DATE_BOTTOM": DATE_BOTTOM,
        "DATE_SQUEEZE": DATE_SQUEEZE, "DATE_X0": DATE_X[0], "DATE_X1": DATE_X[1], "DATE_X2": DATE_X[2],
        "DATE_X3": DATE_X[3], "DATE_X4": DATE_X[4], "CITY_LINE_CAP": CITY_LINE_CAP,
        "MAIN_L": MAIN_WIN[0], "MAIN_T": MAIN_WIN[1], "MAIN_R": MAIN_WIN[2], "MAIN_B": MAIN_WIN[3],
    }
    lines = ["package io.github.rijumone.wristless;", "",
             "/** Generated by tools/gen_world.py: do not edit. Reference-photo pixels. */",
             "final class WorldGeometry {", ""]
    for k, v in vals.items():
        lines.append(f"    static final float {k} = {f(v)}f;")
    lines += ["", "    private WorldGeometry() {", "    }", "}", ""]
    return "\n".join(lines)


def write(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def main():
    f_ = face()
    write(os.path.join(DRAWABLE, "world_face.xml"), f_.xml())
    hands = {
        "hour": dial_hand([(21, 44.5, 3.4)]),
        "minute": dial_hand([(21, 44.5, 3.4), (51, 58.5, 3.4)]),
        "second": dial_hand([(51, 58.5, 3.4)]),
    }
    for k, v in hands.items():
        write(os.path.join(DRAWABLE, f"world_dial_{k}.xml"), v.xml())
    write(os.path.join(DRAWABLE, "world_dial_frame.xml"), frame_shape(2 * DIAL_LCD_R * DIAL_UNIT_DP))
    digits = seconds_digits()
    for n, v in digits.items():
        write(os.path.join(DRAWABLE, f"world_sec_{n}.xml"), v.xml())
    wheel, wheel_size = seconds_wheel()
    write(os.path.join(DRAWABLE, "world_sec_wheel.xml"), wheel)
    write(os.path.join(DRAWABLE, "world_sec_frame.xml"), frame_shape(round(wheel_size * SEC_UNIT_DP)))
    write(os.path.join(DRAWABLE, "world_land.xml"), land().xml())
    os.makedirs(ASSETS, exist_ok=True)
    write(os.path.join(ASSETS, "zones.tsv"), zones())
    write(os.path.join(JAVA, "WorldGeometry.java"), java(wheel_size))
    write(os.path.join(DRAWABLE, "world_preview.xml"), preview().xml())

    if "--svg" in sys.argv:
        x0, y0, w, h = FACE_BOX
        defs, body = preview().svg_body()
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" '
               f'width="{w}" height="{h}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>')
        write(sys.argv[sys.argv.index("--svg") + 1], svg)


if __name__ == "__main__":
    main()
