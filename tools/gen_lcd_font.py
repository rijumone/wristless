#!/usr/bin/env python3
"""Generate the app's own LCD segment fonts, drawn to match a classic digital watch's display.

The fonts share one box, which the layout code expects (the same as DSEG's: 1000 units per em,
baseline at 0, digits 1000 tall, a full "8" inked from x 62 of an 816 advance):

    dial_lcd_bold.ttf           World Time: the digits (time, seconds and date)
    dial_lcd.ttf                World Time: thin fourteen-segment letters for the day
    dial_lcd_upright_bold.ttf   Data Bank: the digits of the time and seconds, and its slim P
    dial_lcd_upright.ttf        Data Bank: the small digits of the date
    dial_lcd_classic.ttf, dial_lcd_classic_small.ttf
                                upright, plain mitred corners and tapered segment ends, for the
                                Retro face (time and seconds; day and date)
    dial_lcd_negative.ttf, dial_lcd_negative_small.ttf
                                Retro Black: the time and seconds, and the day and date

The first four and Retro Black's are traced: every segment is a polygon read off an enlargement of the reference
photo (TRACED, below), so their curves, cuts and gaps are the watch's own. They need no squeezing
beyond what the photo shows between sizes. The classic ones are constructed from a few measures:
Segments are mitred at the corners, the middle bar is pointed at both ends, and the gaps between
segments are hairlines. Letters use fourteen segments, but S is drawn like a 5 (no diagonal), as
on the watch. Requires fontTools. Run from the repo root; name fonts
(bold, regular, upright_bold, upright, classic, classic_small, negative, negative_small) to build
only those:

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


class Traced:
    """Segments read off an enlarged photo: polygons in the enlargement's pixels, y down.

    left is the x of a full "8"'s left ink edge, top and bottom its ink's; scaling makes it 1000 tall.
    The corners of every segment are rounded a little, as printed or etched shapes are.
    """

    def __init__(self, left, top, bottom, seg, glyphs, rounding=18, extra=None, inset=0):
        self.left, self.top, self.bottom = left, top, bottom
        self.seg, self.glyphs, self.rounding = seg, glyphs, rounding
        self.inset = inset            # font units taken off every edge, for a line drawn round it later
        self.extra = extra or {}      # glyph -> (left, top, bottom, polygons) traced on its own

    @staticmethod
    def units(polys, left, top, bottom):
        k = 1000.0 / (bottom - top)
        return [[(INK_LEFT + (x - left) * k, (bottom - y) * k) for x, y in p] for p in polys]

    def polygons(self):
        out = {ch: self.units([self.seg[n] for n in names.split()], self.left, self.top, self.bottom)
               for ch, names in self.glyphs.items()}
        for ch, (left, top, bottom, polys) in self.extra.items():
            out[ch] = self.units(polys, left, top, bottom)
        return out


DIGIT_SEGMENTS = {
    "0": "a b c d e f", "1": "b c", "2": "a b g e d", "3": "a b g c d", "4": "f g b c", "5": "a f g c d",
    "6": "a f g e d c", "7": "a b c", "8": "a b c d e f g", "9": "a b c d f g",
}

# World Time: heavy italic digits whose uprights bow outwards and end in slanted cuts.
WORLD_DIGITS = Traced(1064, 44, 460, {
    "a": [(1144, 47), (1210, 43), (1277, 43), (1229, 98), (1174, 100)],
    "f": [(1136, 61), (1172, 104), (1168, 160), (1160, 208), (1092, 240), (1087, 225), (1094, 170), (1106, 110), (1120, 78)],
    "b": [(1285, 45), (1297, 47), (1305, 75), (1306, 130), (1300, 185), (1291, 220), (1279, 239), (1220, 207),
          (1226, 160), (1229, 103)],
    "g": [(1104, 241), (1135, 223), (1170, 213), (1222, 213), (1250, 224), (1270, 239), (1244, 255), (1212, 268), (1150, 271),
          (1124, 259)],
    "e": [(1083, 256), (1093, 250), (1149, 276), (1145, 330), (1136, 385), (1066, 427), (1064, 400), (1068, 335), (1075, 285)],
    "c": [(1277, 249), (1286, 258), (1284, 300), (1274, 350), (1256, 400), (1234, 438), (1215, 461), (1207, 455), (1194, 397),
          (1198, 340), (1207, 281)],
    "d": [(1066, 438), (1138, 399), (1183, 401), (1206, 459), (1086, 458), (1074, 452)],
}, DIGIT_SEGMENTS)

# World Time's day: thin letters, the bottom bar and the middle one in two scalloped halves.
WORLD_LETTERS = Traced(0, 88, 404, {
    "a": [(43, 90), (60, 87), (190, 87), (205, 90), (196, 103), (155, 115), (85, 117), (46, 106)],
    "f": [(20, 110), (34, 110), (41, 150), (46, 185), (30, 228), (9, 228), (17, 180)],
    "e": [(20, 262), (30, 260), (39, 276), (37, 310), (17, 378), (0, 380), (7, 320)],
    "b": [(199, 103), (217, 103), (213, 150), (203, 218), (184, 222), (185, 170)],
    "c": [(183, 264), (205, 260), (206, 310), (202, 380), (188, 382), (180, 325)],
    "d1": [(28, 404), (34, 392), (62, 370), (92, 388), (100, 404)],
    "d2": [(100, 404), (112, 390), (145, 370), (166, 386), (171, 404)],
    "g1": [(29, 242), (58, 230), (87, 243), (69, 258), (43, 258)],
    "g2": [(138, 243), (168, 230), (195, 244), (178, 258), (151, 258)],
    "h": [(49, 126), (64, 121), (73, 165), (80, 205), (65, 209), (55, 170)],
    "n": [(130, 275), (145, 274), (156, 310), (166, 348), (155, 359), (142, 350)],
    "j": [(176, 121), (190, 126), (172, 170), (150, 209), (137, 204), (155, 165)],
    "k": [(88, 274), (102, 277), (84, 320), (60, 359), (49, 352), (68, 312)],
    "i": [(109, 128), (128, 128), (125, 200), (118, 224), (103, 224), (105, 170)],
    "l": [(103, 262), (121, 262), (119, 325), (111, 370), (95, 370), (97, 320)],
}, {
    "A": "a b c e f g1 g2", "D": "a b c d1 d2 i l", "E": "a d1 d2 e f g1", "F": "a e f g1", "H": "b c e f g1 g2",
    "I": "a d1 d2 i l", "M": "b c e f h j", "N": "b c e f h n", "O": "a b c d1 d2 e f", "R": "a b e f g1 g2 n",
    "S": "a c d1 d2 f g1 g2", "T": "a i l", "U": "b c d1 d2 e f", "W": "b c e f k n",
}, rounding=14)

# Data Bank: upright digits with short bars, long pointed uprights and open corners.
BANK_DIGITS = Traced(1030, 28, 586, {
    "a": [(1078, 42), (1090, 29), (1212, 29), (1225, 44), (1196, 88), (1124, 90)],
    "f": [(1056, 76), (1070, 72), (1098, 101), (1097, 180), (1094, 252), (1073, 285), (1060, 282), (1042, 250), (1048, 150)],
    "b": [(1232, 71), (1249, 75), (1251, 120), (1246, 250), (1224, 286), (1211, 282), (1198, 252), (1204, 112)],
    "g": [(1079, 300), (1104, 269), (1186, 267), (1206, 298), (1181, 332), (1105, 333)],
    "e": [(1063, 319), (1086, 347), (1083, 440), (1078, 503), (1050, 546), (1036, 543), (1031, 510), (1040, 350)],
    "c": [(1216, 319), (1239, 347), (1236, 440), (1231, 520), (1222, 546), (1208, 545), (1185, 508), (1190, 348)],
    "d": [(1055, 571), (1095, 527), (1166, 525), (1199, 571), (1190, 585), (1066, 586)],
}, DIGIT_SEGMENTS, rounding=22, extra={"P": (35, 148, 550, [
    [(74, 156), (86, 148), (138, 148), (149, 157), (121, 185), (100, 185)],
    [(54, 182), (68, 179), (77, 197), (74, 270), (71, 328), (60, 346), (47, 342), (47, 300)],
    [(150, 182), (164, 179), (167, 205), (158, 333), (146, 346), (134, 337), (139, 215)],
    [(69, 362), (90, 345), (116, 345), (134, 362), (116, 383), (88, 383)],
    [(54, 377), (70, 391), (66, 470), (60, 535), (50, 551), (37, 548), (38, 500), (45, 400)],
])})

# Data Bank's date: small digits, all short separate strokes.
BANK_SMALL = Traced(728, 51, 253, {
    "a": [(753, 60), (765, 51), (825, 51), (835, 61), (815, 76), (770, 76)],
    "f": [(738, 81), (750, 75), (760, 95), (757, 126), (745, 137), (732, 131), (733, 100)],
    "b": [(837, 78), (850, 74), (850, 105), (843, 131), (830, 136), (822, 128), (829, 95)],
    "g": [(760, 146), (775, 135), (812, 135), (824, 146), (810, 157), (772, 157)],
    "e": [(737, 160), (750, 157), (752, 190), (743, 223), (728, 227), (727, 200), (731, 175)],
    "c": [(827, 160), (841, 157), (844, 200), (839, 223), (824, 224), (818, 205), (822, 175)],
    "d": [(747, 246), (763, 229), (815, 229), (827, 242), (820, 252), (755, 253)],
}, DIGIT_SEGMENTS, rounding=26)

# Retro Black: digits that lean a little, with mitred corners; the time and the smaller seconds alike.
# They are drawn with a pale line round each segment, so the segments themselves are a little slimmer.
NEGATIVE_DIGITS = Traced(322.8, 499.2, 570.8, {
    "a": [(329.2, 500.4), (330.4, 499.2), (356.0, 499.2), (352.2, 508.6), (336.0, 508.6)],
    "f": [(327.3, 502.2), (335.4, 509.5), (335.2, 513.0), (334.2, 527.6), (327.5, 531.9), (325.5, 531.0), (324.2, 528.0), (324.4, 521.0),
          (325.6, 505.0), (326.2, 503.0)],
    "b": [(359.3, 499.9), (361.0, 502.8), (362.0, 506.0), (361.8, 527.0), (360.8, 530.0), (358.8, 532.0), (352.1, 528.2), (352.7, 510.0)],
    "g": [(329.4, 533.5), (334.8, 529.2), (349.7, 529.2), (356.1, 533.5), (350.8, 538.1), (335.4, 538.1)],
    "e": [(327.2, 535.0), (334.2, 540.0), (333.8, 545.0), (332.4, 560.2), (323.1, 565.6), (322.8, 563.5), (323.3, 541.0), (325.0, 536.4)],
    "c": [(358.9, 534.8), (360.8, 536.8), (361.8, 541.0), (360.4, 563.0), (358.6, 567.6), (355.0, 570.6), (353.8, 569.4), (350.6, 560.2),
          (352.1, 540.0)],
    "d": [(324.2, 567.6), (326.0, 566.2), (333.0, 562.0), (349.0, 562.0), (352.3, 570.8), (330.0, 570.8), (326.4, 570.2)],
}, DIGIT_SEGMENTS, rounding=14, inset=14)

# Its day and date. The photo shows S, U, 3 and 0; the centre bars and R's leg are drawn to match.
NEGATIVE_SMALL = Traced(412.9, 447.0, 485.3, {
    "a": [(417.2, 448.1), (418.4, 447.0), (434.6, 447.0), (433.1, 451.0), (432.0, 452.5), (422.6, 452.5)],
    "f": [(415.3, 449.2), (416.4, 449.0), (420.8, 454.0), (420.6, 460.2), (419.9, 461.4), (415.8, 463.9), (414.8, 463.0), (414.9, 452.0)],
    "b": [(437.2, 447.9), (438.5, 450.3), (438.9, 456.0), (438.1, 462.0), (436.4, 463.9), (433.0, 460.4), (433.4, 454.3)],
    "g": [(417.4, 465.8), (421.0, 463.2), (431.8, 463.2), (434.9, 465.8), (431.5, 468.5), (421.3, 468.5)],
    "e": [(416.3, 466.9), (420.2, 469.3), (419.9, 477.6), (413.4, 481.9), (412.9, 480.6), (413.9, 470.0)],
    "c": [(436.8, 466.9), (438.2, 469.8), (438.2, 476.0), (437.0, 482.0), (435.8, 484.5), (434.8, 484.0), (432.1, 478.0), (432.7, 470.0)],
    "d": [(414.8, 484.1), (415.7, 482.8), (420.0, 480.1), (431.2, 480.1), (433.2, 485.3), (416.4, 485.3)],
    "i": [(424.3, 453.4), (429.3, 453.4), (429.0, 461.3), (426.6, 462.8), (424.0, 461.3)],
    "l": [(426.3, 469.0), (428.7, 470.4), (428.1, 479.2), (423.2, 479.2), (423.7, 470.4)],
    "n": [(424.6, 469.5), (429.4, 469.5), (437.2, 484.0), (436.2, 485.3), (432.0, 485.3)],
}, dict(DIGIT_SEGMENTS, A="a b c e f g", E="a d e f g", F="a e f g", H="b c e f g", M="a b c e f i", O="a b c d e f", R="a b e f g n",
        S="a f g c d", T="a i l", U="b c d e f", W="b c d e f l"), rounding=18, inset=19)


def rounded(pen, pts, r):
    """Draws a polygon with its corners rounded by quadratic curves of reach r."""
    n = len(pts)
    path = []
    for i in range(n):
        (ax, ay), (x, y), (bx, by) = pts[i - 1], pts[i], pts[(i + 1) % n]
        la, lb = ((ax - x) ** 2 + (ay - y) ** 2) ** 0.5, ((bx - x) ** 2 + (by - y) ** 2) ** 0.5
        ka, kb = min(r / la, 0.45), min(r / lb, 0.45)
        path.append(((x + (ax - x) * ka, y + (ay - y) * ka), (x, y), (x + (bx - x) * kb, y + (by - y) * kb)))

    def q(pt):
        return round(pt[0]), round(pt[1])
    pen.moveTo(q(path[0][2]))
    for start, corner, end in path[1:] + path[:1]:
        pen.lineTo(q(start))
        pen.qCurveTo(q(corner), q(end))
    pen.closePath()


def clockwise(pts):
    """TrueType outer contours run clockwise (y up)."""
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return pts[::-1] if area > 0 else pts


def build_traced(tr, path, family, style_name):
    glyphs = {".notdef": None, "space": None}
    cmap = {32: "space"}
    for ch, polys in tr.polygons().items():
        name = "digit" + ch if ch.isdigit() else ch
        pen = TTGlyphPen(None)
        for p in polys:
            rounded(pen, clockwise(inset(p, tr.inset) if tr.inset else p), tr.rounding)
        glyphs[name] = pen.glyph()
        cmap[ord(ch)] = name
    for name in (".notdef", "space"):
        glyphs[name] = TTGlyphPen(None).glyph()
    save_font(glyphs, cmap, path, family, style_name, 0)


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

    built = {}
    for name, polys in glyphs.items():
        pen = TTGlyphPen(None)
        for poly in polys:
            pts = clockwise([skew(q) for q in poly])
            pen.moveTo(pts[0])
            for q in pts[1:]:
                pen.lineTo(q)
            pen.closePath()
        built[name] = pen.glyph()
    save_font(built, cmap, path, family, style_name, -9 if st.slant else 0)


def save_font(built, cmap, path, family, style_name, italic_angle):
    order = list(built)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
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
    fb.setupPost(italicAngle=italic_angle)
    fb.save(path)


FONTS = {
    "bold": (WORLD_DIGITS, "dial_lcd_bold.ttf", "Dial LCD", "Bold Italic", False),
    "regular": (WORLD_LETTERS, "dial_lcd.ttf", "Dial LCD", "Italic", True),
    "upright_bold": (BANK_DIGITS, "dial_lcd_upright_bold.ttf", "Dial LCD Upright", "Bold", True),
    "upright": (BANK_SMALL, "dial_lcd_upright.ttf", "Dial LCD Upright", "Regular", False),
    "classic": (CLASSIC, "dial_lcd_classic.ttf", "Dial LCD Classic", "Regular", True),
    "classic_small": (CLASSIC_SMALL, "dial_lcd_classic_small.ttf", "Dial LCD Classic Small", "Regular", True),
    "negative": (NEGATIVE_DIGITS, "dial_lcd_negative.ttf", "Dial LCD Negative", "Regular", False),
    "negative_small": (NEGATIVE_SMALL, "dial_lcd_negative_small.ttf", "Dial LCD Negative Small", "Regular", True),
}


def main():
    names = sys.argv[1:] or list(FONTS)
    for name in names:
        st, file, family, style_name, letters = FONTS[name]
        if isinstance(st, Traced):
            build_traced(st, os.path.join(OUT, file), family, style_name)
        else:
            build(st, os.path.join(OUT, file), family, style_name, letters=letters)
        print("wrote", file)


if __name__ == "__main__":
    main()
