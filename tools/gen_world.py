#!/usr/bin/env python3
"""Generate the artwork and data for the "World Time" face.

A digital world-time watch: blasted steel case with four guarded pushers, black bezel, a small LCD
analog dial with a 60-second ring, a world map, a day/date row and a large 7-segment time.

Everything is measured from a reference photo and kept in its pixel coordinates ("ref px"). The
watch itself is painted by world_art.py, at PAINT_SCALE pixels per ref px. The face spans FACE_BOX;
WorldFace.java places the live parts (bitmaps and clocks) over it using the constants this script
writes to WorldGeometry.java, and the website (docs/app.js) uses the same numbers.

Outputs (paths relative to the repo root):
  res/drawable-nodpi/world_face.webp     the watch, without its editable print and live parts
  res/drawable-nodpi/world_face_lit.webp the watch with its backlight on
  res/drawable-nodpi/world_preview.webp  the same with everything showing, for the widget picker
  res/drawable/world_dial_*.xml      LCD hands for the small dial (an AnalogClock)
  res/drawable/world_sec_*.xml       seconds digits on a wheel turned by an AnalogClock's second hand
  res/drawable/world_land.xml        land outlines for the map (Natural Earth, public domain)
  assets/zones.tsv                   time-zone id -> latitude, longitude, listed city or not (tzdata)
  docs/zones.js                      the website's copy of zones.tsv
  java/.../WorldGeometry.java        positions shared with WorldFace.java
  docs/watches-data.js, docs/assets/watches/world.webp and world_lit.webp   the website's copy

The seconds wheel: AnalogClock turns its second hand in whole-second steps. The wheel carries the
60 two-digit numbers on a large circle, each pre-rotated so that the one turned into the seconds
window is upright. The window is a small clipping frame, so only that number shows.

Requires fontTools, numpy, scipy, Pillow and cairocffi. Run from the repo root (pass --png FILE to
also write the preview as a PNG):

    python3 tools/gen_world.py
"""
import copy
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
DOCS = os.path.join(HERE, "..", "docs")
DRAWABLE = os.path.join(MAIN, "res", "drawable")
BITMAPS = os.path.join(MAIN, "res", "drawable-nodpi")
ASSETS = os.path.join(MAIN, "assets")
JAVA = os.path.join(MAIN, "java", "io", "github", "rijumone", "wristless")
FONTS = os.path.join(MAIN, "res", "font")
SEG_FONT = os.path.join(FONTS, "dial_lcd_bold.ttf")     # time, seconds and date
DAY_FONT = os.path.join(FONTS, "dial_lcd.ttf")
LABEL_FONT = os.path.join(FONTS, "michroma.ttf")
LAND = os.path.join(HERE, "ne_110m_land.geojson")
ZONEINFO = "/usr/share/zoneinfo"

# The face, in reference-photo pixels: x, y, width, height.
FACE_BOX = (345.3, 189.0, 584.0, 594.0)
PAINT_SCALE = 2.1

# --- Geometry (ref px) -----------------------------------------------------------------------

LCD_INK = "#FF0A0F0E"                    # active segments
LAND_INK = "#FF526A60"                   # land outside the time zone's band
GRID_INK = "#CC20352E"
# With the backlight on (world_art.py paints the glow, with its segments in world_art.LIT_INK): land, grid and the
# light, as on a photo of it lit.
LIT_LAND = "#FFB4470A"
LIT_GRID = "#B0702204"
LIT_LCD = "#FFF59D04"
DAY_NAMES = ("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")
# A lit segment's soft shadow on the LCD's back plate, as a few faint copies: x, y, opacity.
SEG_SHADOW = [(2.6, 0.9, 0.09), (3.5, 1.3, 0.09), (4.4, 1.7, 0.08)]

# Editable print: key, default, centre x and y, cap height, width on the photo, widest allowed, slant,
# tracking, boldness (a line added to the letters' edges, which also adds to their size), colour.
LABELS = [
    ("top", "WORLD TIME", 637.3, 239.6, 12.0, 174.0, 184.0, 0.16, 3.0, 2.4, "#FF08090A"),
    ("brand", "", 715.2, 326.3, 14.2, 0.0, 140.0, 0.0, 0.4, 2.2, "#FFF6F7FA"),
    ("alarms", "5ALARMS", 568.0, 323.4, 8.5, 102.5, 130.0, 0.0, 1.3, 0.5, "#FFF1F2F6"),
    ("wr", "WR100M", 549.3, 515.4, 9.5, 87.5, 100.0, 0.0, 1.2, 0.4, "#FFF1F2F6"),
    ("battery", "10YEAR BATTERY", 637.3, 643.2, 11.5, 167.0, 230.0, 0.0, 1.6, 0.35, "#FFF1F2F6"),
    ("bottom", "ILLUMINATOR", 637.3, 727.0, 12.0, 177.5, 184.0, 0.16, 2.7, 2.4, "#FF08090A"),
]
# The small print is in the app's other wide face: name of the font file, and its name in docs/styles.css.
LABEL_FONTS = {"alarms": ("archivo_expanded_bold", "ArchivoExpandedBold"), "wr": ("archivo_expanded_bold", "ArchivoExpandedBold"),
               "battery": ("archivo_expanded_bold", "ArchivoExpandedBold")}
WIDE = ("michroma", "MichromaDial")
BRAND_SQUEEZE = 0.9                      # the upper text has no default to fit

DIAL_C, DIAL_LCD_R = (552.2, 421.7), 57.5

# The window above the map: two centred lines.
CITY_WIN = (650.3, 348.8, 789.6, 384.2)
CITY_Y, CITY_CAP, CITY_BOLD, CITY_TRACKING, CITY_SQUEEZE, CITY_MAX_W = (357.2, 375.2), 8.2, 0.8, 1.0, 1.1, 124.0
MAP_WIN = (649.2, 397.4, 789.6, 477.0)

# The watch's map is stylised. These anchors tie longitudes to x and latitudes to y as on the photo;
# in between is linear.
MAP_LON = [(-180, 653.0), (-168, 656.8), (-124, 662.7), (-90, 673.0), (-75, 681.0), (-56, 690.5), (-35, 696.5), (-17, 703.5),
           (0, 708.3), (51, 730.5), (77, 743.5), (105, 754.0), (140, 767.5), (153, 775.0), (175, 783.5), (180, 785.5)]
MAP_LAT = [(90, 399.0), (83, 401.5), (71, 407.5), (60, 414.5), (43, 424.5), (30, 432.5), (0, 446.1), (-30, 460.0), (-35, 463.5),
           (-55, 470.5), (-90, 480.0)]
MAP_GRID_X = (668.6, 707.3, 740.7, 774.4)
MAP_GRID_Y = (414.6, 430.0, 459.2)
EQUATOR_Y = 446.1

# Live LCD text, placed by the ink box of a full "8" (the LCD fonts: from x 62 of 1000, y 0..1000).
TIME_TOP, TIME_BOTTOM = 542.6, 614.3
TIME_X = (506.2, 553.3, 617.4, 663.4)    # left ink edge of each hour/minute digit
COLON = ((603.8, 560.3, 612.4, 569.5), (599.0, 588.8, 607.9, 597.8))
PM_CX, PM_CY, PM_CAP, PM_W, PM_BOLD = 508.4, 562.4, 8.8, 33.5, 1.0
DAY_TOP, DAY_BOTTOM, DAY_X, DAY_PITCH = 498.0, 526.7, 640.6, 22.1
DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE = 496.8, 525.6, 0.905
DATE_X = (706.8, 724.5, 748.7, 766.4)    # month tens (a narrow "1"), month, day tens, day
DATE_DASH = (740.9, 508.9, 746.8, 512.7)
MAIN_WIN = (487.0, 491.2, 789.6, 620.6)
DAY_BOX = (636.0, 494.0, 788.0, 530.0)

# Seconds: the ink box of the two digits' "8"s, and the wheel.
SEC_TOP, SEC_BOTTOM = 562.2, 612.9
SEC_X = (715.7, 749.8)
SEC_WIN = (711.5, 559.5, 784.0, 616.0)
SEC_WHEEL_R = 760.0                      # centre of the wheel is this far above the window
SEC_UNIT_DP = 1.5                        # dp per ref px for the wheel's intrinsic size
DIAL_UNIT_DP = 2.0                       # dp per ref px for the small dial's hands
EIGHT_W = 242 / 416                      # a full "8"'s ink width over its height


# --- Path helpers ------------------------------------------------------------------------------

def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def poly(points):
    return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in points) + " Z"


def circle(cx, cy, r):
    return (f"M{f(cx - r)},{f(cy)} A{f(r)},{f(r)} 0 1,0 {f(cx + r)},{f(cy)} "
            f"A{f(r)},{f(r)} 0 1,0 {f(cx - r)},{f(cy)} Z")


def rrect(l, t, r, b, rad):
    rad = min(rad, (r - l) / 2, (b - t) / 2)
    return (f"M{f(l + rad)},{f(t)} H{f(r - rad)} A{f(rad)},{f(rad)} 0 0,1 {f(r)},{f(t + rad)} "
            f"V{f(b - rad)} A{f(rad)},{f(rad)} 0 0,1 {f(r - rad)},{f(b)} H{f(l + rad)} "
            f"A{f(rad)},{f(rad)} 0 0,1 {f(l)},{f(b - rad)} V{f(t + rad)} "
            f"A{f(rad)},{f(rad)} 0 0,1 {f(l + rad)},{f(t)} Z")


def bar(c, deg, r_in, r_out, w):
    """A radial bar at angle deg (clockwise from 12)."""
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)
    nx, ny = -uy * w / 2, ux * w / 2
    p0 = (c[0] + ux * r_in, c[1] + uy * r_in)
    p1 = (c[0] + ux * r_out, c[1] + uy * r_out)
    return poly([(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny),
                 (p0[0] - nx, p0[1] - ny)])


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


# --- Small dial hands ----------------------------------------------------------------------------

# An LCD hand pointing at 12: pieces of (inner radius, outer radius, inner width, outer width).
DIAL_HANDS = {
    "hour": [(21.5, 44.5, 1.6, 3.3)],
    "minute": [(21.5, 45.5, 1.2, 3.3), (49.8, 57.0, 4.3, 4.3)],
    "second": [(49.8, 56.5, 3.3, 3.3)],
}


def dial_hand_path(pieces, c):
    import paint
    return " ".join(paint.bar(c, 0, a, b, w0, w1) for a, b, w0, w1 in pieces)


def dial_hand(pieces):
    size = 2 * DIAL_LCD_R
    d = Drawable(size, size, size * DIAL_UNIT_DP, size * DIAL_UNIT_DP)
    d.add(Shape(dial_hand_path(pieces, (DIAL_LCD_R, DIAL_LCD_R)), LCD_INK))
    return d


# --- Seconds wheel ------------------------------------------------------------------------------

SEC_CELL = 72.0  # square box around one digit, ref px (room to turn)


def seconds_digits(font_path=SEG_FONT, height=SEC_BOTTOM - SEC_TOP, squeeze=1.0, width=EIGHT_W, cell=SEC_CELL,
                   unit=SEC_UNIT_DP, ink=LCD_INK, shadow=SEG_SHADOW):
    """One square drawable per digit, the digit's "8" box centred, over its shadow."""
    seg = Glyphs(font_path)
    s = height / 1000.0
    out = {}
    for n in range(10):
        name = seg.cmap[ord(str(n))]

        def outline(dx, dy):
            pen = SVGPathPen(seg.glyphs, ntos=f)
            t = (Transform().translate(cell / 2 + dx, cell / 2 + dy).scale(s * squeeze, -s)
                 .translate(-62 - width * 500, -500))
            seg.glyphs[name].draw(TransformPen(pen, t))
            return pen.getCommands()
        d = Drawable(cell, cell, cell * unit, cell * unit)
        for dx, dy, op in shadow:
            d.add(Shape(outline(dx, dy), f"#{round(op * 255):02X}{ink[3:]}"))
        d.add(Shape(outline(0, 0), ink))
        out[n] = d
    return out


def seconds_wheel(name="world", xs=SEC_X, width=EIGHT_W * (SEC_BOTTOM - SEC_TOP), win=SEC_WIN, mid_y=(SEC_TOP + SEC_BOTTOM) / 2,
                  radius=SEC_WHEEL_R, cell=SEC_CELL, unit=SEC_UNIT_DP, tool="tools/gen_world.py"):
    """Layer-list XML: every second's two digits at their place on the wheel."""
    size = 2 * (radius + cell)
    c = size / 2
    win_cx, win_cy = (win[0] + win[2]) / 2, (win[1] + win[3]) / 2
    items = [f'    <item android:width="{round(size * unit)}dp" android:height="{round(size * unit)}dp" '
             f'android:drawable="@android:color/transparent" />']
    # In wheel coordinates the window is straight down from the centre: (0, +radius).
    for sec in range(60):
        turn = -6 * sec  # the hand turns +6*sec; pre-turn so the digits are upright in the window
        for digit, left_x in zip((sec // 10, sec % 10), xs):
            a = math.radians(turn)
            x, y = left_x + width / 2 - win_cx, radius + mid_y - win_cy
            px = x * math.cos(a) - y * math.sin(a)
            py = x * math.sin(a) + y * math.cos(a)
            left = (c + px - cell / 2) * unit
            top = (c + py - cell / 2) * unit
            items.append(
                f'    <item android:left="{round(left)}dp" android:top="{round(top)}dp" '
                f'android:width="{round(cell * unit)}dp" android:height="{round(cell * unit)}dp">'
                f'<rotate android:drawable="@drawable/{name}_sec_{digit}" android:fromDegrees="{turn}" '
                f'android:toDegrees="{turn}" android:pivotX="50%" android:pivotY="50%" /></item>')
    xml = (f'<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by {tool}: do not edit. -->\n'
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

def along(anchors, v):
    """Linear interpolation through (value, position) anchors in either order."""
    pts = sorted(anchors)
    v = min(max(v, pts[0][0]), pts[-1][0])
    for (a, pa), (b, pb) in zip(pts, pts[1:]):
        if v <= b:
            return pa + (pb - pa) * (v - a) / (b - a)
    return pts[-1][1]


def land_path():
    """The continents on the watch's own stylised map, in ref px, without specks and Antarctica."""
    with open(LAND) as fh:
        data = json.load(fh)
    parts = []
    for feat in data["features"]:
        g = feat["geometry"]
        for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            for ring_ in p:
                if max(lat for _, lat in ring_) < -58:
                    continue
                pts = [(along(MAP_LON, lon), along(MAP_LAT, lat)) for lon, lat in ring_[:-1]]
                area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
                if area < 1.3:
                    continue
                kept = [pts[0]]
                for q in pts[1:]:
                    if math.hypot(q[0] - kept[-1][0], q[1] - kept[-1][1]) > 0.7:
                        kept.append(q)
                if len(kept) > 2:
                    parts.append(poly(kept))
    return " ".join(parts)


def land():
    l, t, r, b = MAP_WIN
    d = Drawable(r - l, b - t, r - l, b - t, (-l, -t))
    d.add(Shape(land_path(), "#FF000000"))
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


def web_zones(table):
    """The website's copy of zones.tsv, for World Time's map and the customiser's time zone choice."""
    rows = []
    for line in table.splitlines():
        if line.startswith("#") or not line:
            continue
        zid, lat, lon, listed = line.split("\t")
        rows.append(f'  {json.dumps(zid)}: [{float(lat):g}, {float(lon):g}, {listed}]')
    return ("// Where each time zone's city is, for World Time's map, and the cities the customiser offers: a copy of the app's\n"
            "// app/src/main/assets/zones.tsv (written by tools/gen_world.py from tzdata, public domain). id: [latitude, longitude,\n"
            "// 1 for a city the database lists (offered as a choice), 0 for another name of one]. Written by tools/gen_world.py.\n"
            "window.WRISTLESS_ZONES = {\n" + ",\n".join(rows) + "\n};\n")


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
        rows.append(f"{zid}\t{lat:.2f}\t{lon:.2f}\t{1 if zid in places else 0}")
    return "# Generated by tools/gen_world.py from tzdata (public domain): id, latitude, longitude, and 1 for a\n" + \
        "# city the database lists (offered as a choice), 0 for another name of one.\n" + \
        "\n".join(rows) + "\n"


# --- Picker preview ------------------------------------------------------------------------------

def seg_text(font_path, text, xs, top, bottom, squeeze=1.0):
    """Segment-font text, each character placed by the left ink edge of a full "8" at xs[i]."""
    g = Glyphs(font_path)
    s = (bottom - top) / 1000.0
    pen = SVGPathPen(g.glyphs, ntos=f)
    for ch, x in zip(text, xs):
        if ch == " ":
            continue
        t = Transform().translate(x - 62 * s * squeeze, bottom).scale(s * squeeze, -s)
        g.glyphs[g.cmap[ord(ch)]].draw(TransformPen(pen, t))
    return pen.getCommands()


def ghost(font_path, chars, x, top, bottom, squeeze=1.0):
    """Every segment that the characters light at one place."""
    return seg_text(font_path, chars, [x] * len(chars), top, bottom, squeeze)


def ghosts():
    """The segments of the seconds, day and date, for their faint ghosts on the lit face. WorldFace adds the time's."""
    digits = "0123456789"
    parts = [ghost(SEG_FONT, chars, x, SEC_TOP, SEC_BOTTOM) for chars, x in zip(("012345", digits), SEC_X)]
    parts += [ghost(DAY_FONT, "".join(name[i] for name in DAY_NAMES), DAY_X + i * DAY_PITCH, DAY_TOP, DAY_BOTTOM) for i in range(3)]
    parts += [ghost(SEG_FONT, chars, x, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE) for chars, x in zip(("1", digits, "0123", digits), DATE_X)]
    parts.append(poly([DATE_DASH[:2], (DATE_DASH[2], DATE_DASH[1]), DATE_DASH[2:], (DATE_DASH[0], DATE_DASH[3])]))
    return " ".join(parts)


def shadowed(p, d, ink=LCD_INK, shadow=SEG_SHADOW):
    """Paints LCD segments with their shadow."""
    for dx, dy, op in shadow:
        p.shadow(d, dx, dy, 0, "#" + ink[3:], op)
    p.fill(d, "#" + ink[3:])


def dots_grid():
    """The map's dotted lines, as one path of small rectangles."""
    l, t, r, b = MAP_WIN
    out = []
    for x in MAP_GRID_X:
        y = t + 2.0
        while y < b - 1:
            out.append(poly([(x - 0.4, y), (x + 0.4, y), (x + 0.4, y + 0.9), (x - 0.4, y + 0.9)]))
            y += 2.1
    for y in MAP_GRID_Y:
        x = l + 2.0
        while x < r - 1:
            out.append(poly([(x, y - 0.4), (x + 0.9, y - 0.4), (x + 0.9, y + 0.4), (x, y + 0.4)]))
            x += 2.1
    out.append(poly([(l, EQUATOR_Y - 0.5), (r, EQUATOR_Y - 0.5), (r, EQUATOR_Y + 0.5), (l, EQUATOR_Y + 0.5)]))
    return " ".join(out)


def label_type(letters, key):
    """The font of a label: letters, unless it has its own."""
    import paint
    return paint.Type(os.path.join(FONTS, LABEL_FONTS[key][0] + ".ttf")) if key in LABEL_FONTS else letters


def label_squeeze(letters, row):
    """How much to narrow a label's letters so its default text is as wide as on the photo."""
    default, cap, width, tracking = row[1], row[4], row[5], row[8]
    return (width - tracking * (len(default) - 1)) / label_type(letters, row[0]).width(default, cap) if default else BRAND_SQUEEZE


def preview(painter, letters):
    """The face showing PM 10:08:36 on Sunday 6-30 in London, as on the reference."""
    p = copy.copy(painter)
    p.px = painter.px.copy()
    for row in LABELS:
        key, default, cx, cy, cap, _, _, slant, tracking, bold, colour = row
        if default:
            d = label_type(letters, key).path(default, cx, cy, cap, squeeze=label_squeeze(letters, row), skew=slant, tracking=tracking)
            p.fill(d, "#" + colour[3:])
            if bold:
                p.line(d, "#" + colour[3:], bold, join="miter")
    for text, y in zip(("LONDON", "UTC+0"), CITY_Y):
        d = letters.path(text, (CITY_WIN[0] + CITY_WIN[2]) / 2, y, CITY_CAP, squeeze=CITY_SQUEEZE, tracking=CITY_TRACKING)
        p.fill(d, "#" + LCD_INK[3:])
        p.line(d, "#" + LCD_INK[3:], CITY_BOLD)
    import paint
    window = p.mask(paint.rrect(*MAP_WIN, 9))
    p.fill(land_path(), "#" + LAND_INK[3:], clip=window)
    band = [along(MAP_LON, v) for v in (-7.5, 7.5)]
    p.fill(land_path(), "#" + LCD_INK[3:],
           clip=window * p.mask(poly([(band[0], 390), (band[1], 390), (band[1], 480), (band[0], 480)])))
    p.fill(dots_grid(), "#" + GRID_INK[3:], int(GRID_INK[1:3], 16) / 255, clip=window)
    for deg, name in ((304, "hour"), (50.5, "minute"), (216, "second")):
        d = " ".join(paint.bar(DIAL_C, deg, a, b, w0, w1) for a, b, w0, w1 in DIAL_HANDS[name])
        p.fill(d, "#" + LCD_INK[3:])
    shadowed(p, seg_text(SEG_FONT, "1008", TIME_X, TIME_TOP, TIME_BOTTOM))
    shadowed(p, " ".join(paint.rrect(*box, 2.2) for box in COLON))
    shadowed(p, seg_text(SEG_FONT, "36", SEC_X, SEC_TOP, SEC_BOTTOM))
    p.fill(seg_text(DAY_FONT, "SUN", [DAY_X + i * DAY_PITCH for i in range(3)], DAY_TOP, DAY_BOTTOM), "#" + LCD_INK[3:])
    p.fill(seg_text(SEG_FONT, " 630", DATE_X, DATE_TOP, DATE_BOTTOM, DATE_SQUEEZE), "#" + LCD_INK[3:])
    p.fill(poly([DATE_DASH[:2], (DATE_DASH[2], DATE_DASH[1]), DATE_DASH[2:], (DATE_DASH[0], DATE_DASH[3])]), "#" + LCD_INK[3:])
    pm = letters.path("PM", PM_CX, PM_CY, PM_CAP, width=PM_W)
    p.fill(pm, "#" + LCD_INK[3:])
    p.line(pm, "#" + LCD_INK[3:], PM_BOLD)
    return p.image()


# --- Output ------------------------------------------------------------------------------------

def java_constants(cls, tool, floats, arrays, ints):
    """A Java class of constants: name -> float, name -> (nested) float list, name -> "#AARRGGBB"."""
    def lit(v):
        if isinstance(v, (list, tuple)):
            return "{" + ", ".join(lit(x) for x in v) + "}"
        return f"{f(v)}f"
    lines = ["package io.github.rijumone.wristless;", "",
             f"/** Generated by {tool}: do not edit. Reference-photo pixels. */", f"final class {cls} {{", ""]
    lines += [f"    static final float {k} = {lit(v)};" for k, v in floats.items()]
    lines.append("")
    for k, v in arrays.items():
        depth = "[][]" if isinstance(v[0], (list, tuple)) else "[]"
        if depth == "[][]":
            lines += [f"    static final float{depth} {k} = {{"] + [f"            {lit(x)}," for x in v] + ["    };"]
        else:
            lines.append(f"    static final float{depth} {k} = {lit(v)};")
    lines.append("")
    lines += [f"    static final int {k} = 0x{v[1:]};" for k, v in ints.items()]
    return lines


def java_end(cls, lines):
    return "\n".join(lines + ["", f"    private {cls}() {{", "    }", "}", ""])


def java(wheel_size, letters):
    import world_art
    x0, y0, w, h = FACE_BOX
    floats = {
        "FACE_X": x0, "FACE_Y": y0, "FACE_W": w, "FACE_H": h,
        "SEC_WHEEL_R": SEC_WHEEL_R, "SEC_WHEEL_SIZE": wheel_size,
        "SEC_UNIT_DP": SEC_UNIT_DP, "DIAL_UNIT_DP": DIAL_UNIT_DP,
        "CITY_CAP": CITY_CAP, "CITY_BOLD": CITY_BOLD, "CITY_TRACKING": CITY_TRACKING, "CITY_SQUEEZE": CITY_SQUEEZE, "CITY_MAX_W": CITY_MAX_W,
        "EQUATOR_Y": EQUATOR_Y,
        "TIME_TOP": TIME_TOP, "TIME_BOTTOM": TIME_BOTTOM,
        "PM_CX": PM_CX, "PM_CY": PM_CY, "PM_CAP": PM_CAP, "PM_BOLD": PM_BOLD, "PM_SQUEEZE": PM_W / letters.width("PM", PM_CAP),
        "DAY_TOP": DAY_TOP, "DAY_BOTTOM": DAY_BOTTOM, "DAY_X": DAY_X, "DAY_PITCH": DAY_PITCH,
        "DATE_TOP": DATE_TOP, "DATE_BOTTOM": DATE_BOTTOM, "DATE_SQUEEZE": DATE_SQUEEZE,
        "GHOST": world_art.GHOST,
    }
    r = DIAL_LCD_R
    arrays = {
        "DIAL_BOX": (DIAL_C[0] - r, DIAL_C[1] - r, DIAL_C[0] + r, DIAL_C[1] + r),
        "SEC_WIN": SEC_WIN, "CITY_WIN": CITY_WIN, "CITY_Y": CITY_Y, "MAP_WIN": MAP_WIN, "DAY_BOX": DAY_BOX,
        "TIME_BOX": (MAIN_WIN[0], TIME_TOP - 3, SEC_WIN[0], TIME_BOTTOM + 4),
        "TIME_X": TIME_X, "COLON": COLON, "DATE_X": DATE_X, "DATE_DASH": DATE_DASH,
        "MAP_LON": sorted(MAP_LON), "MAP_LAT": sorted(MAP_LAT), "MAP_GRID_X": MAP_GRID_X, "MAP_GRID_Y": MAP_GRID_Y,
        "SEG_SHADOW": SEG_SHADOW,
    }
    lines = java_constants("WorldGeometry", "tools/gen_world.py", floats, arrays,
                           {"INK": LCD_INK, "LAND": LAND_INK, "GRID": GRID_INK, "LCD": "#FFBEF2DD",
                            "LIT_INK": "#FF" + world_art.LIT_INK[1:].upper(), "LIT_LAND": LIT_LAND, "LIT_GRID": LIT_GRID,
                            "LIT_LCD": LIT_LCD})
    lines += ["", "    /** The editable print, in DialTexts.WORLD_SLOTS' order. */",
              "    static final LcdFace.Label[] LABELS = {"]
    ids = {"top": "text_top", "brand": "text_brand", "alarms": "text_alarms", "wr": "text_wr", "battery": "text_battery",
           "bottom": "text_bottom"}
    for row in LABELS:
        key, _, cx, cy, cap, _, max_w, slant, tracking, bold, colour = row
        lines.append(f"            new LcdFace.Label(R.id.{ids[key]}, DialTexts.WORLD_{key.upper()}, R.font.{LABEL_FONTS.get(key, WIDE)[0]}, {f(cx)}f, "
                     f"{f(cy)}f, {f(cap)}f, {f(max_w)}f, {label_squeeze(letters, row):.3f}f, {f(tracking)}f, {f(slant)}f, {f(bold)}f, "
                     f"0x{colour[1:]}, false),")
    lines.append("    };")
    return java_end("WorldGeometry", lines)


def web(letters):
    """The website's copy of the numbers; docs/app.js draws the live parts from them."""
    import world_art
    return {
        "viewBox": " ".join(f(v) for v in FACE_BOX), "image": "./assets/watches/world.webp",
        "ink": "#" + LCD_INK[3:], "shadow": SEG_SHADOW,
        "labels": [{"key": key, "font": LABEL_FONTS.get(key, WIDE)[1], "x": cx, "y": cy, "cap": cap, "size": label_type(letters, key).size(cap), "maxW": max_w,
                    "squeeze": round(label_squeeze(letters, row), 3), "slant": slant, "tracking": tracking, "bold": bold, "fill": "#" + colour[3:]}
                   for row in LABELS for key, _, cx, cy, cap, _, max_w, slant, tracking, bold, colour in [row]],
        "time": {"x": TIME_X, "top": TIME_TOP, "bottom": TIME_BOTTOM}, "colon": COLON,
        "sec": {"x": SEC_X, "top": SEC_TOP, "bottom": SEC_BOTTOM},
        "pm": {"font": WIDE[1], "x": PM_CX, "y": PM_CY, "cap": PM_CAP, "size": letters.size(PM_CAP), "squeeze": round(PM_W / letters.width("PM", PM_CAP), 3), "bold": PM_BOLD},
        "day": {"x": [round(DAY_X + i * DAY_PITCH, 2) for i in range(3)], "top": DAY_TOP, "bottom": DAY_BOTTOM},
        "date": {"x": DATE_X, "top": DATE_TOP, "bottom": DATE_BOTTOM, "squeeze": DATE_SQUEEZE, "dash": DATE_DASH},
        "city": {"x": (CITY_WIN[0] + CITY_WIN[2]) / 2, "y": CITY_Y, "font": WIDE[1], "cap": CITY_CAP, "size": letters.size(CITY_CAP), "bold": CITY_BOLD, "tracking": CITY_TRACKING, "squeeze": CITY_SQUEEZE, "maxW": CITY_MAX_W},
        "map": {"win": MAP_WIN, "lon": sorted(MAP_LON), "lat": sorted(MAP_LAT), "land": land_path(), "grid": dots_grid(),
                "landFill": "#" + LAND_INK[3:], "gridFill": "#" + GRID_INK[3:], "lcd": "#bef2dd"},
        "dial": {"c": DIAL_C, "hands": {k: dial_hand_path(v, DIAL_C) for k, v in DIAL_HANDS.items()}},
        # With the backlight on, as WorldFace draws it: the lit picture (with the seconds', day's and date's ghosts),
        # dark segments, the map in the light's colours, and the time's ghosts at this opacity.
        "lit": {"image": "./assets/watches/world_lit.webp", "ink": world_art.LIT_INK.upper(), "ghost": world_art.GHOST,
                "landFill": "#" + LIT_LAND[3:], "gridFill": "#" + LIT_GRID[3:], "gridOpacity": round(int(LIT_GRID[1:3], 16) / 255, 3),
                "lcd": "#" + LIT_LCD[3:]},
    }


def write(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def save_bitmaps(name, face, full):
    """The face for the app and the website, and the picker's smaller preview."""
    from PIL import Image
    os.makedirs(BITMAPS, exist_ok=True)
    os.makedirs(os.path.join(DOCS, "assets", "watches"), exist_ok=True)
    face.save(os.path.join(BITMAPS, f"{name}_face.webp"), quality=92, method=6)
    face.save(os.path.join(DOCS, "assets", "watches", f"{name}.webp"), quality=92, method=6)
    small = full.resize((round(full.width * 0.6), round(full.height * 0.6)), Image.LANCZOS)
    small.save(os.path.join(BITMAPS, f"{name}_preview.webp"), quality=90, method=6)


def main():
    import paint
    import world_art
    from dialkit import write_web_face
    letters = paint.Type(LABEL_FONT)
    for k, v in DIAL_HANDS.items():
        write(os.path.join(DRAWABLE, f"world_dial_{k}.xml"), dial_hand(v).xml())
    write(os.path.join(DRAWABLE, "world_dial_frame.xml"), frame_shape(2 * DIAL_LCD_R * DIAL_UNIT_DP))
    for n, v in seconds_digits().items():
        write(os.path.join(DRAWABLE, f"world_sec_{n}.xml"), v.xml())
    wheel, wheel_size = seconds_wheel()
    write(os.path.join(DRAWABLE, "world_sec_wheel.xml"), wheel)
    write(os.path.join(DRAWABLE, "world_sec_frame.xml"), frame_shape(round(wheel_size * SEC_UNIT_DP)))
    write(os.path.join(DRAWABLE, "world_land.xml"), land().xml())
    os.makedirs(ASSETS, exist_ok=True)
    write(os.path.join(ASSETS, "zones.tsv"), zones())
    write(os.path.join(DOCS, "zones.js"), web_zones(zones()))
    write(os.path.join(JAVA, "WorldGeometry.java"), java(wheel_size, letters))
    write_web_face(os.path.join(DOCS, "watches-data.js"), "world", web(letters), kind="digital")

    painter, lit = world_art.paint_face(FACE_BOX, PAINT_SCALE, letters, ghosts=ghosts())
    full = preview(painter, letters)
    save_bitmaps("world", painter.image(), full)
    lit_face = lit.image()
    lit_face.save(os.path.join(BITMAPS, "world_face_lit.webp"), quality=92, method=6)
    lit_face.save(os.path.join(DOCS, "assets", "watches", "world_lit.webp"), quality=92, method=6)
    if "--png" in sys.argv:
        full.save(sys.argv[sys.argv.index("--png") + 1])


if __name__ == "__main__":
    main()
