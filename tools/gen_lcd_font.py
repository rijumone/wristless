#!/usr/bin/env python3
"""Generate the app's own LCD segment fonts, drawn to match a classic digital watch's display.

Two fonts, both italic, in the box the layout code expects (the same as DSEG's: 1000 units per
em, baseline at 0, digits 1000 tall, a full "8" inked from x 62 to 754 of an 816 advance):

    dial_lcd_bold.ttf  heavy seven-segment digits for the time and seconds
    dial_lcd.ttf       lighter digits for the date, and fourteen-segment letters for the day
    dial_lcd_upright_bold.ttf, dial_lcd_upright.ttf
                       upright versions with cut corners, for the Data Bank face
    dial_lcd_classic.ttf, dial_lcd_classic_small.ttf
                       upright, plain mitred corners and tapered segment ends, for the Retro face
                       (time and seconds; day and date)

Segments are mitred at the corners, the middle bar is pointed at both ends, and the gaps between
segments are hairlines, as on the watch. Letters use fourteen segments, but S is drawn like a 5
(no diagonal), again as on the watch. Requires fontTools. Run from the repo root; name fonts
(bold, regular, upright_bold, upright, classic, classic_small) to build only those:

    python3 tools/gen_lcd_font.py [classic ...]
"""
import os
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "app", "src", "main", "res", "font")
H = 1000.0
ADVANCE = 816
INK_LEFT, INK_RIGHT = 62.0, 754.0


class Style:
    def __init__(self, slant, t_v, t_h, t_mid, gap, t_c, t_diag, chamfer=0.0, letters=None):
        self.letters = letters or {}   # letters drawn differently from LETTERS in this style
        self.slant = slant      # x shift per unit of height
        self.chamfer = chamfer  # the digit's outer corners cut off this far
        self.w = INK_RIGHT - INK_LEFT - slant * H   # upright cell width
        self.t_v, self.t_h, self.t_mid, self.gap = t_v, t_h, t_mid, gap
        self.t_c, self.t_diag = t_c, t_diag      # centre verticals, diagonals (fourteen segments)


BOLD = Style(slant=0.19, t_v=188, t_h=140, t_mid=134, gap=22, t_c=96, t_diag=96)
REGULAR = Style(slant=0.15, t_v=142, t_h=116, t_mid=110, gap=24, t_c=88, t_diag=88)
# Upright, for the Data Bank face: drawn squeezed to about 0.58 (time) and 0.9 (date) of their
# width, so the verticals here are thicker than they end up.
UPRIGHT_BOLD = Style(slant=0.0, t_v=150, t_h=100, t_mid=100, gap=22, t_c=90, t_diag=90, chamfer=110)
UPRIGHT = Style(slant=0.0, t_v=123, t_h=110, t_mid=110, gap=26, t_c=96, t_diag=96, chamfer=80)
# Upright with plain mitred corners, for the Retro face. Measured on its photo, the drawn segments
# are about 0.125-0.13 of the digit height thick (verticals about 180-186 units at the squeeze of
# about 0.7 the time and seconds are drawn at); these are a touch bolder, as the LCD looks. The
# small ones, for the day and date, are drawn at a squeeze of about 0.93, so their verticals are
# thinner in font units to come out as on the photo (about 0.15 of the height). Both have an M and
# a W that are a split n and a split U, without diagonals, as on that kind of watch.
CLASSIC_LETTERS = {"M": "a b c e f i", "W": "b c d e f l"}
CLASSIC = Style(slant=0.0, t_v=222, t_h=164, t_mid=160, gap=26, t_c=180, t_diag=130, letters=CLASSIC_LETTERS)
CLASSIC_SMALL = Style(slant=0.0, t_v=172, t_h=156, t_mid=152, gap=26, t_c=150, t_diag=120,
                      letters=CLASSIC_LETTERS)


def inset(poly, d):
    """A convex polygon moved inwards by d on every edge."""
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]))
    sign = 1 if area > 0 else -1
    lines = []
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        ln = (dx * dx + dy * dy) ** 0.5
        nx, ny = -dy / ln * sign, dx / ln * sign    # inward normal
        lines.append(((x0 + nx * d, y0 + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p, r), (q, s) = lines[i - 1], lines[i]
        cross = r[0] * s[1] - r[1] * s[0]
        if abs(cross) < 1e-9:
            out.append(q)
            continue
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / cross
        out.append((p[0] + t * r[0], p[1] + t * r[1]))
    return out


def clip(poly, a, b, c):
    """The part of a polygon where a*x + b*y <= c (Sutherland-Hodgman, one edge)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def segments(st):
    """Every segment's polygon, upright, in a cell x 0..w, y 0..H (y up)."""
    w, tv, th, tm, tc = st.w, st.t_v, st.t_h, st.t_mid, st.t_c
    m = H / 2
    p = 0.42 * tv           # the middle bar's points sit this far in from the outer edge
    top_in, bot_in = H - th, th
    mid_hi, mid_lo = m + tm / 2, m - tm / 2
    seg = {
        "a": [(0, H), (w, H), (w - tv, top_in), (tv, top_in)],
        "d": [(0, 0), (tv, bot_in), (w - tv, bot_in), (w, 0)],
        "f": [(0, H), (tv, top_in), (tv, mid_hi), (p, m), (0, m + p)],
        "e": [(0, 0), (0, m - p), (p, m), (tv, mid_lo), (tv, bot_in)],
        "b": [(w, H), (w, m + p), (w - p, m), (w - tv, mid_hi), (w - tv, top_in)],
        "c": [(w, 0), (w - tv, bot_in), (w - tv, mid_lo), (w - p, m), (w, m - p)],
        "g": [(p, m), (tv, mid_lo), (w - tv, mid_lo), (w - p, m), (w - tv, mid_hi), (tv, mid_hi)],
        # Fourteen-segment parts: the middle bar in halves, centre verticals and diagonals.
        "g1": [(p, m), (tv, mid_lo), (w / 2, mid_lo), (w / 2, mid_hi), (tv, mid_hi)],
        "g2": [(w / 2, mid_lo), (w - tv, mid_lo), (w - p, m), (w - tv, mid_hi), (w / 2, mid_hi)],
        "i": [(w / 2 - tc / 2, top_in), (w / 2 + tc / 2, top_in), (w / 2 + tc / 2, mid_hi), (w / 2 - tc / 2, mid_hi)],
        "l": [(w / 2 - tc / 2, mid_lo), (w / 2 + tc / 2, mid_lo), (w / 2 + tc / 2, bot_in), (w / 2 - tc / 2, bot_in)],
    }
    # Diagonals: bands across each counter quarter, corner to centre.
    quarters = {
        "h": ((tv, w / 2 - tc / 2), (mid_hi, top_in), "tl"),
        "j": ((w / 2 + tc / 2, w - tv), (mid_hi, top_in), "tr"),
        "k": ((tv, w / 2 - tc / 2), (bot_in, mid_lo), "bl"),
        "n": ((w / 2 + tc / 2, w - tv), (bot_in, mid_lo), "br"),
    }
    for name, ((x0, x1), (y0, y1), corner) in quarters.items():
        dd = st.t_diag * 0.75
        if corner in ("tl", "br"):     # from top-left to bottom-right of the quarter
            seg[name] = [(x0, y1), (x0 + dd, y1), (x1, y0 + dd), (x1, y0), (x1 - dd, y0), (x0, y1 - dd)]
        else:                          # from bottom-left to top-right
            seg[name] = [(x0, y0), (x0, y0 + dd), (x1 - dd, y1), (x1, y1), (x1, y1 - dd), (x0 + dd, y0)]
    out = {k: inset(v, st.gap / 2) for k, v in seg.items()}
    if st.chamfer:
        ch = st.chamfer
        for k, v in out.items():
            for a, b, c in ((-1, 1, H - ch), (1, 1, w + H - ch), (-1, -1, -ch), (1, -1, w - ch)):
                v = clip(v, a, b, c)
            out[k] = v
    return out


DIGITS = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
    "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg",
}
# Fourteen-segment letters (g1/g2 are the middle halves; h j k n the diagonals; i l centre bars).
LETTERS = {
    "A": "a b c e f g1 g2", "B": "a b c d i l g2", "C": "a d e f", "D": "a b c d i l",
    "E": "a d e f g1", "F": "a e f g1", "G": "a c d e f g2", "H": "b c e f g1 g2",
    "I": "a d i l", "J": "b c d e", "K": "e f g1 j n", "L": "d e f", "M": "b c e f h j",
    "N": "b c e f h n", "O": "a b c d e f", "P": "a b e f g1 g2", "Q": "a b c d e f n",
    "R": "a b e f g1 g2 n", "S": "a c d f g1 g2", "T": "a i l", "U": "b c d e f",
    "V": "e f k j", "W": "b c e f k n", "X": "h j k n", "Y": "h j l", "Z": "a d j k",
}


def build(st, path, family, style_name, letters):
    seg = segments(st)

    def skew(pt):
        x, y = pt
        return (round(INK_LEFT + x + st.slant * y), round(y))

    glyphs = {".notdef": [], "space": [], "colon": [], "hyphen": []}
    cmap = {32: "space", ord(":"): "colon", ord("-"): "hyphen"}
    for ch, names in DIGITS.items():
        glyphs["digit" + ch] = [seg[n] for n in names]
        cmap[ord(ch)] = "digit" + ch
    if letters:
        for ch, names in dict(LETTERS, **st.letters).items():
            glyphs[ch] = [seg[n] for n in names.split()]
            cmap[ord(ch)] = ch
    # Dash: the middle bar, centred on x 407.5 like the layout expects.
    g = seg["g"]
    xs = [skew(q)[0] for q in g]
    shift = 407.5 - (min(xs) + max(xs)) / 2
    glyphs["hyphen"] = [[(x + shift - INK_LEFT - st.slant * y, y) for x, y in g]]
    # Colon: two square dots, ink centred on x 100 of a 200 advance.
    dot = st.t_h * 0.78
    dots = []
    for cy in (H * 0.29, H * 0.71):
        sq = [(-dot / 2, cy - dot / 2), (dot / 2, cy - dot / 2), (dot / 2, cy + dot / 2), (-dot / 2, cy + dot / 2)]
        dots.append([(x + 100 - INK_LEFT - st.slant * (cy - H / 2), y) for x, y in sq])
    glyphs["colon"] = dots

    order = list(glyphs)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    built = {}
    for name, polys in glyphs.items():
        pen = TTGlyphPen(None)
        for poly in polys:
            pts = [skew(q) for q in poly]
            # TrueType outer contours run clockwise.
            area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
            if area > 0:
                pts.reverse()
            pen.moveTo(pts[0])
            for q in pts[1:]:
                pen.lineTo(q)
            pen.closePath()
        built[name] = pen.glyph()
    fb.setupGlyf(built)
    metrics = {}
    for name in order:
        adv = 200 if name in ("colon", "space") else ADVANCE
        g = built[name]
        g.recalcBounds(fb.font["glyf"])
        metrics[name] = (adv, getattr(g, "xMin", 0))
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1000, descent=0)
    fb.setupNameTable({"familyName": family, "styleName": style_name,
                       "copyright": "Part of Wristless. Drawn for the app; no third-party outlines."})
    fb.setupOS2(sTypoAscender=1000, sTypoDescender=0, usWinAscent=1000, usWinDescent=0, sxHeight=500,
                sCapHeight=1000)
    fb.setupPost(italicAngle=-9 if st.slant else 0)
    fb.save(path)


FONTS = {
    "bold": (BOLD, "dial_lcd_bold.ttf", "Dial LCD", "Bold Italic", False),
    "regular": (REGULAR, "dial_lcd.ttf", "Dial LCD", "Italic", True),
    "upright_bold": (UPRIGHT_BOLD, "dial_lcd_upright_bold.ttf", "Dial LCD Upright", "Bold", True),
    "upright": (UPRIGHT, "dial_lcd_upright.ttf", "Dial LCD Upright", "Regular", True),
    "classic": (CLASSIC, "dial_lcd_classic.ttf", "Dial LCD Classic", "Regular", True),
    "classic_small": (CLASSIC_SMALL, "dial_lcd_classic_small.ttf", "Dial LCD Classic Small", "Regular", True),
}


def main():
    names = sys.argv[1:] or list(FONTS)
    for name in names:
        st, file, family, style_name, letters = FONTS[name]
        build(st, os.path.join(OUT, file), family, style_name, letters=letters)
        print("wrote", file)


if __name__ == "__main__":
    main()
