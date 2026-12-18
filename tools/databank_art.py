"""Paints the Data Bank watch (see gen_databank.py). All coordinates are the reference photo's pixels.

The photo was taken from slightly off centre. The watch is drawn dead centre: its left half is painted
and repeated on the right (Painter.square_on). It has no bracelet; the long curved ends are part of the
case.
"""
from paint import Linear, Painter, both_sides, circle, curve, poly, rpoly

INK = "#12161a"
LIGHT_PRINT = "#ccd2c6"
FRAME_PRINT = "#eef2f3"
AXIS = 313.5                           # the watch's centre line
FLANK_EDGE, FLANK_STRETCH = 186.0, 1.2   # the flanks are shown a little wider than on the photo's left

# --- Outlines, traced ------------------------------------------------------------------------------

BAND = ("M199,152.6 Q250,147.6 313.5,146.8 Q377,147.6 428,152.6 Q431,153.6 431.6,159 L435.6,181.8 Q382,177.6 313.5,176.6 Q245,177.6 191.4,181.8 "
        "L195.4,159 Q196,153.6 199,152.6 Z")
GLASS = ("M190.5,183 Q250,178.2 313.5,177.2 Q377,178.2 436.5,183 Q439,184 439.4,189 Q443.6,300 442.7,384.5 Q442.4,391 435,391.9 "
         "Q387,395.4 313.5,396.6 Q240,395.4 192,391.9 Q184.6,391 184.3,384.5 Q183.4,300 187.6,189 Q188,184 190.5,183 Z")
PLATE = "M208.8,178 L418.2,178 Q421.2,290 421,398 L206,398 Q205.8,290 208.8,178 Z"
PANEL = "M226,205 Q313.5,202.4 401,205 Q408.2,205.6 408.6,213 Q410.6,290 410.2,372.6 Q410.2,379.4 404,379.7 L223,379.7 Q216.8,379.4 216.8,372.6 Q216.4,290 218.4,213 Q218.8,205.6 226,205 Z"
LCD = ("M248,217.2 Q315,215.6 380,216.8 Q402,217.4 403,239 Q404.4,290 402.4,343 Q401,364.6 379,365.8 Q312,367.6 246,366 Q225.4,365.2 224.6,344 "
       "Q223.4,290 225.6,239 Q226.6,217.8 248,217.2 Z")

LEFT_FLANK = ("M196,154 L190,163.5 L180,172 L172,182 Q168,190 166.6,204 L165,212.5 L160,221 Q158.2,228 158,240 L156.4,300 L157,362 Q157.4,374 159.4,381 "
              "L162.8,389 Q163,399 165,406 Q168.4,418 175.5,427 L190.5,442.5 L192,436 L187,424 L184,400 L184,300 L187.5,190 L191,181 Z")
BUTTON = ("M189,400.4 Q225,400.8 250,402.2 L308,403.8 L308,453.9 Q264,451.8 226,444.4 L197,436.6 Q191,434 189,426 Q186.2,415 186,404 "
          "Q186.2,400.6 189,400.4 Z")
PLAQUE = "M213,410.4 L302.6,411 Q305,411 305,413.6 L305,436 Q264,433.8 229,429.4 L214,427 Q206.6,424 206.6,417.6 Q207,410.6 213,410.4 Z"


# The case's ends are measured on a second, larger photo that shows more of them, and turned into the
# first one's pixels.

def sx(x):
    return (x + 105) / 1.985


def sy(y):
    return (y - 88.5) / 2.008


def at(*points):
    return [(sx(p[0]), sy(p[1]), *p[2:]) for p in points]


MIDDLE = AXIS * 1.985 - 105            # the centre line, in the second photo's pixels


def off(*points):
    """Points given as a distance from the centre line and a height, both in the second photo's pixels."""
    return at(*[(MIDDLE + p[0], *p[1:]) for p in points])


def steel(level):
    """A grey level of the second photo, whose light is neutral, in the first one's cooler steel."""
    k = 1 - ((level - 128) / 128) ** 2
    return "#" + "".join(f"{round(min(max(level + d * k, 0), 255)):02x}" for d in (-9, 3, 9))


def down(levels):
    """A gradient down the ends from (y, grey level) pairs."""
    y0, y1 = levels[0][0], levels[-1][0]
    return Linear(0, sy(y0), 0, sy(y1), [((y - y0) / (y1 - y0), steel(v)) for y, v in levels])


def across(x0, x1, stops):
    """White and black veils that turn a gradient lighter or darker from x0 to x1."""
    return Linear(sx(x0), 0, sx(x1), 0, stops)


def paint_end_pieces(p):
    """The case's long, curved ends, which a bracelet would hang from. Two cuts run down each."""
    top = poly(off((-212, 296), (-208, 293), (-190, 291.5), (0, 290.5), (190, 291.5), (208, 293), (212, 296), (221, 330), (231, 360), (243, 398), (246, 440),
                   (-246, 440), (-243, 398), (-231, 360), (-221, 330)))
    p.fill(top, down([(290, 244), (299, 240), (310, 228), (324, 204), (338, 180), (345, 168), (352, 160), (362, 157), (372, 162), (440, 164)]), grain=("brush_x", 0.008))
    m = p.mask(top)
    cut = [(-93, 290), (-99, 318), (-109, 345), (-124, 372), (-128, 420)]
    p.fill(poly(off(*cut, (-270, 420), (-270, 285))), down([(290, 214), (310, 196), (330, 170), (350, 146), (372, 140), (420, 138)]), clip=m, blur=0.1)
    p.fill(top, across(MIDDLE - 246, MIDDLE - 150, [(0, "#3c474b90"), (0.5, "#3c474b20"), (1, "#3c474b00")]), clip=m)
    bottom = poly(off((-254, 940), (-246, 985), (-237, 1015), (-227, 1048), (-216, 1087), (-212, 1093), (-190, 1096), (0, 1097.5), (190, 1096), (212, 1093),
                      (216, 1087), (227, 1048), (237, 1015), (246, 985), (254, 940)))
    p.fill(bottom, down([(950, 146), (1006, 150), (1020, 155), (1034, 163), (1048, 176), (1055, 186), (1062, 199), (1069, 211), (1076, 222), (1083, 230), (1097, 240)]),
           grain=("brush_x", 0.008))
    mb = p.mask(bottom)
    low = [(-126, 985), (-112, 1018), (-101, 1052), (-95, 1099)]
    p.fill(poly(off(*low, (-270, 1099), (-270, 985))), down([(985, 138), (1034, 148), (1055, 162), (1069, 180), (1083, 198), (1099, 216)]), clip=mb, blur=0.1)
    p.fill(bottom, across(MIDDLE - 250, MIDDLE - 160, [(0, "#3c474b90"), (0.5, "#3c474b20"), (1, "#3c474b00")]), clip=mb)
    for d in (cut, low):
        p.line(curve(off(*d)), "#2c3538", 1.2, 0.9, blur=0.22, clip=m + mb)
        p.line(curve(off(*[(x + 3.2, y) for x, y in d])), "#ffffff", 1.2, 0.75, blur=0.28, clip=m + mb)
    for d in (top, bottom):
        p.line(d, "#4d5a5f", 1.5, 0.85, blur=0.15, clip=m + mb)
    p.line(poly(off((-205, 295.4), (0, 293), (0, 294)), closed=False), "#ffffff", 0.9, 0.8, blur=0.2, clip=m)


def paint_ridge(p):
    """The stepped ridge where the upper end meets the case."""
    ridge = both_sides([(195, 150.4), (203, 146.6), (252, 142.2)], AXIS)
    ridge.insert(3, (AXIS, 140.3))

    def step(dy):
        return curve([(x, y + dy) for x, y in ridge])
    p.line(step(3.2), "#8b989c", 8.0, 1.0)
    p.line(step(0), "#c6d0d4", 1.6, 1.0, blur=0.2)
    p.line(step(1.9), "#6b7679", 1.8, 0.95, blur=0.3)
    p.line(step(3.4), "#7f8b8f", 1.2, 0.8, blur=0.3)
    p.line(step(4.9), "#dde4e7", 1.5, 1.0, blur=0.25)
    p.line(step(6.4), "#4d585b", 1.2, 0.85, blur=0.3)
    p.fill(poly([(194.5, 151), (203, 146), (205, 148.5), (198, 153.5)]), "#f6f8f9", blur=0.3)
    p.fill(circle(252.2, 143.4, 2.0, 1.6), "#ffffff", blur=0.4)


def paint_band(p):
    p.line(BAND, "#2a3235", 1.8, 0.8, blur=0.3)
    p.fill(BAND, Linear(0, 148, 0, 180, [(0, "#93a2a9"), (0.25, "#a5b2b8"), (0.5, "#bcc6cb"), (0.72, "#d6dce0"), (0.9, "#f2f4f6"), (1, "#ffffff")]),
           grain=("brush_x", 0.006))
    m = p.mask(BAND)
    p.fill(poly([(186, 140), (441, 140), (441, 158), (186, 158)]), Linear(0, 147, 0, 160, [(0, "#8f9ea5ff"), (1, "#8f9ea500")]), 0.75, clip=m)
    p.line("M199,153 L195.6,159 L191.8,181.5", "#ffffff", 2.2, 0.95, blur=0.5, clip=m)
    p.line("M428,153 L431.4,159 L435.2,181.5", "#ffffff", 2.2, 0.95, blur=0.5, clip=m)
    p.line("M191.4,181.2 Q245,177 313.5,176 Q382,177 435.6,181.2", "#ffffff", 1.6, 0.95, blur=0.35, clip=m)


def paint_left_flank(p):
    p.line(LEFT_FLANK, "#3d494d", 1.4, 0.9)
    p.fill(LEFT_FLANK, "#fbfcfd")
    m = p.mask(LEFT_FLANK)
    # The curved top: dark at the shoulder, blue-grey where it turns down, then white.
    p.fill(poly([(150, 150), (200, 150), (200, 215), (150, 215)]), Linear(188, 166, 172, 208, [
        (0, "#4c5658"), (0.3, "#5f6a6b"), (0.58, "#82959c"), (0.8, "#c3d2d9e0"), (1, "#fbfcfd00")]), clip=m)
    p.line("M196,154 L190,163.5 L180,172 L172,182 Q168,190 166.6,204", "#2c3538", 2.6, 0.55, blur=1.0, clip=m)
    p.line("M188,168 L178,180 L171,193", "#37413f", 1.2, 0.4, blur=0.6, clip=m)
    # The curved bottom.
    p.fill(poly([(150, 376), (200, 376), (200, 446), (150, 446)]), Linear(0, 378, 0, 440, [
        (0, "#fbfcfd00"), (0.14, "#d3dee3c0"), (0.32, "#8fa1a9"), (0.6, "#5f6b6e"), (1, "#3a4446")]), clip=m)
    p.fill(poly([(174, 384), (184, 384), (186, 420), (180, 420)]), "#e6edf0", 0.55, blur=2.2, clip=m)
    p.line("M162.8,389 Q163,399 165,406 Q168.4,418 175.5,427 L190.5,442.5", "#2c3538", 2.0, 0.6, blur=0.8, clip=m)
    # The outer strip, its groove, and the lines beside the glass.
    p.fill(poly([(155, 219), (163.6, 211), (163.4, 388), (155, 380)]), Linear(156, 0, 163, 0, [
        (0, "#aab6bb"), (0.2, "#eef2f4"), (0.6, "#ffffff"), (1, "#dfe6e9")]), clip=m, blur=0.2)
    p.line(curve([(165.6, 209), (163.4, 225), (162.4, 260), (161.4, 310), (161.8, 360), (162.6, 388)]), Linear(0, 209, 0, 388, [
        (0, "#3d494d"), (0.3, "#6a7c82"), (0.6, "#52666d"), (1, "#5d7178")]), 1.5, 0.9, blur=0.25)
    p.line(curve([(184, 186), (182, 205), (181, 240), (179.6, 300), (179.4, 385), (180.8, 415), (185, 431)]), Linear(0, 186, 0, 431, [
        (0, "#4d585a"), (0.2, "#9aa3a4"), (0.6, "#b3a9aa"), (1, "#39474c")]), 1.5, 0.85, blur=0.35)
    p.line(curve([(187.6, 184), (185.2, 205), (184.2, 240), (182.4, 300), (182, 385), (183, 412), (187, 428)]), "#ffffff", 2.0, 0.95, blur=0.3)


def paint_pushers(p):
    for dx, y in ((0, 239), (-0.8, 339)):
        d = rpoly([(158 + dx, y), (152 + dx, y, 4), (147.4 + dx, y + 9, 6), (147 + dx, y + 15, 6), (151 + dx, y + 24.4, 4), (158 + dx, y + 24.4)])
        p.line(d, "#303b3f", 1.3, 0.85)
        p.fill(d, Linear(0, y, 0, y + 24.5, [(0, "#6a777b"), (0.1, "#c9d2d6"), (0.18, "#96a2a6"), (0.27, "#e9eef0"), (0.4, "#ffffff"), (0.5, "#dfe5e8"),
                                             (0.54, "#727e82"), (0.8, "#7f8b8f"), (0.88, "#c3ccd0"), (1, "#4c585c")]))
        m = p.mask(d)
        p.fill(poly([(144 + dx, y), (149.6 + dx, y), (149 + dx, y + 25), (144 + dx, y + 25)]), "#39454900", clip=m)
        p.line(f"M{148 + dx},{y + 3} Q{146.2 + dx},{y + 12} {149 + dx},{y + 22}", "#465256", 1.6, 0.6, blur=0.6, clip=m)


def paint_glass(p, bold, narrow, wide):
    p.line(GLASS, "#06090b", 2.0, 0.95, blur=0.25)
    p.fill(GLASS, "#14181c")
    g = p.mask(GLASS)
    # The black borders catch a soft light along the outer edges.
    p.fill(poly([(183, 180), (191.5, 180), (189.5, 394), (183, 394)]), Linear(184, 0, 190, 0, [(0, "#4f5c5e"), (0.6, "#3a4547"), (1, "#23292c00")]), 0.95,
           blur=0.4, clip=g)
    p.fill(poly([(190, 330), (206, 330), (206, 396), (190, 396)]), Linear(0, 340, 0, 396, [(0, "#2a333400"), (1, "#2f3a3bff")]), 0.7, clip=g, blur=1)
    p.fill(poly([(444, 180), (435.5, 180), (437.5, 394), (444, 394)]), Linear(443, 0, 437, 0, [(0, "#4f5c5e"), (0.6, "#3a4547"), (1, "#23292c00")]), 0.95,
           blur=0.4, clip=g)
    p.fill(poly([(437, 330), (421, 330), (421, 396), (437, 396)]), Linear(0, 340, 0, 396, [(0, "#2a333400"), (1, "#2f3a3bff")]), 0.7, clip=g, blur=1)

    # Grey print plate, with the blue fringe of the glass's thickness at both edges.
    p.fill(PLATE, Linear(0, 190, 0, 396, [(0, "#6b7677"), (0.5, "#727e7f"), (1, "#6f7a78")]), clip=g)
    pm = p.mask(PLATE) * g
    p.line(curve([(209.6, 186), (207.6, 260), (206.8, 330), (206.6, 396)]), Linear(0, 186, 0, 396, [(0, "#44648a"), (1, "#3a5684")]), 2.4, 0.95, blur=0.5, clip=g)
    p.line(curve([(417.4, 186), (419.4, 260), (420.2, 330), (420.4, 396)]), Linear(0, 186, 0, 396, [(0, "#44648a"), (1, "#3a5684")]), 2.4, 0.95, blur=0.5, clip=g)
    p.fill(poly([(210, 188), (217, 188), (215.6, 380), (208, 396)]), "#879394", 0.55, blur=1.3, clip=pm)
    p.fill(poly([(417, 188), (410, 188), (411.4, 380), (419, 396)]), "#879394", 0.4, blur=1.3, clip=pm)
    # The shadow under the top band.
    shade = Linear(0, 177, 0, 192, [(0, "#0d1214"), (0.22, "#1f2729"), (0.42, "#454e4e"), (0.6, "#545d5c"), (0.68, "#3f4847"), (0.76, "#667170"), (1, "#66717000")])
    p.fill(poly([(186, 176), (442, 176), (442, 193), (186, 193)]), shade, clip=pm)
    p.fill("M186,190 L186,178 Q250,176 313.5,176 Q377,176 441,178 L441,186 Q377,181.6 313.5,180.6 Q250,181.6 186,186 Z", "#090d0f", 0.85, blur=0.8, clip=g)

    # The pale panel around the LCD.
    p.line(PANEL, "#4c5759", 1.6, 0.7, blur=0.5)
    p.fill(PANEL, Linear(217, 205, 410, 380, [(0, "#96a5b0"), (0.5, "#8c9ca8"), (1, "#8798a4")]))
    p.line(PANEL, "#b7c4cb", 0.9, 0.75, blur=0.25)
    p.line(LCD, "#a9b6b7", 1.4, 0.7, blur=0.5)
    p.fill(LCD, Linear(224, 217, 403, 366, [(0, "#a6aa99"), (0.45, "#a2a697"), (1, "#a3a78f")]), grain=("soft", 0.0012))
    p.inner_shadow(LCD, 0.8, 0.9, 1.2, "#4a5044", 0.4)

    # Fixed print on the LCD: the rule, SNZ and SIG, and the alarm bars.
    p.line(curve([(237.4, 257.8), (290, 258.3), (345, 258.6), (395.8, 258.0)]), "#3d4540", 1.15, 0.9, blur=0.12)
    for text, x in (("SNZ", 250.4), ("SIG", 382.8)):
        p.fill(wide.path(text, x, 357.5, 4.6, width=18.5, tracking=1.4), "#343b36", 0.95, blur=0.08)
    bars = []
    for l, r in ((264.4, 279.4), (285.6, 301.2), (307.4, 322.2), (330, 345.2), (351.8, 367.2)):
        bars.append(poly([(l + 1.6, 355.5), (r, 355.5), (r - 1.6, 359.9), (l, 359.9)]))
    for dx, dy, op in ((0.5, 0.35, 0.12), (0.9, 0.7, 0.1)):
        p.shadow(" ".join(bars), dx, dy, 0.1, INK, op)
    p.fill(" ".join(bars), INK, blur=0.05)

    # The alarm number boxes below it.
    boxes = [(224.5, 368.2, 276.4, 377.6), (279.8, 368.8, 297.8, 378.2), (301.9, 369.0, 319.8, 378.4), (324.5, 369.3, 342.2, 378.6), (346.4, 369.5, 364.2, 378.8)]
    for l, t, r, b in boxes:
        p.line(poly([(l, t), (r, t), (r, b), (l, b)]), "#c3ced4", 1.3, 0.8, blur=0.25)
        p.fill(poly([(l, t), (r, t), (r, b), (l, b)]), "#0c1015")
    nums = wide.path("ALARM", 244.4, 373.0, 4.6, width=30, tracking=0.5)
    nums += " " + " ".join(wide.path(str(n + 1), (268.2 if n == 0 else (b_[0] + b_[2]) / 2), (b_[1] + b_[3]) / 2, 4.6) for n, b_ in enumerate(boxes))
    p.fill(nums, "#e9eef0")
    p.line(nums, "#e9eef0", 0.75)

    # Button names printed on the glass; their arrows point at the pushers.
    def arrow(x0, x1, y, h):
        return poly([(x0, y - h / 2), (x0, y + h / 2), (x1, y)])
    prints = [arrow(204.0, 194.2, 211.6, 10.6), narrow.path("SET", 198.8, 232.0, 6.9, width=20.5, deg=90, tracking=1.1),
              narrow.path("LEFT", 197.2, 349.0, 6.9, width=26.5, deg=90, tracking=1.1), arrow(202.4, 192.6, 372.6, 10.2),
              arrow(423.0, 432.8, 211.6, 10.6), narrow.path("LED BACK LIGHT", 428.4, 253.8, 6.9, width=68.5, deg=-90, tracking=0.5),
              narrow.path("RIGHT", 429.8, 349.0, 6.9, width=32, deg=-90, tracking=0.9), arrow(424.6, 434.4, 372.6, 10.2)]
    p.fill(" ".join(prints), FRAME_PRINT)
    p.line(" ".join(prints[1:3] + prints[5:7]), FRAME_PRINT, 0.35)
    specks = " ".join(circle(x, y, 0.6) for x in (402.8, 407.4, 412) for y in (386.4, 391))
    p.fill(specks, LIGHT_PRINT, 0.6)
    # A faint reflection across the top of the glass.
    p.fill(poly([(186, 176), (300, 176), (225, 396), (186, 396)]), Linear(190, 0, 300, 0, [(0, "#ffffff"), (1, "#ffffff00")]), 0.035, clip=g, blur=2)


def paint_lower_bezel(p):
    """The polished bar under the glass and the dark recess the two pushers sit in."""
    bar_ = "M184,388 Q186,392.6 193,393 Q240,396.6 310,397.6 Q380,397.4 433,394.2 Q440,393 440.6,387 L440,401 Q380,404 310,404 Q240,403 184,399.6 Z"
    p.fill(bar_, Linear(0, 391, 0, 404, [(0, "#ffffff"), (0.35, "#f3f5f7"), (0.5, "#b3bdc2"), (0.62, "#8d999e"), (0.75, "#d5dde1"), (1, "#8d999e")]))
    p.fill(poly([(183, 388), (215, 390), (205, 400), (183, 400)]), "#ffffff", 0.9, blur=1.5, clip=p.mask(bar_))
    p.line("M188,392.6 Q240,396.4 310,397 Q380,396.8 436,393.6", "#05080a", 1.3, 0.9, blur=0.2)
    recess = ("M184.6,399.2 Q240,401 310,402.6 Q380,402 436,399 Q439.8,399.6 439.6,405 L439.4,421 Q438.6,430 429.6,438 Q400,447.4 366,452.4 Q338,456.4 310,457 "
              "Q262,454.4 225,446.6 L195.6,438.8 Q189,436 187,427 Q184.4,415 184.4,403 Z")
    p.line(recess, "#dfe7ea", 2.4, 0.9, blur=0.35)
    p.fill(recess, "#06090b")


def paint_button(p):
    """The large pusher on the left; the one on the right is its mirror image."""
    p.fill(BUTTON, "#9fb0b7")
    m = p.mask(BUTTON)
    p.fill(poly([(184, 426), (309, 432), (309, 458), (184, 452)]), Linear(200, 0, 308, 0, [
        (0, "#8296a0"), (0.35, "#93a6ae"), (0.65, "#aebbc2"), (0.85, "#cfd6dc"), (1, "#f1f3f6")]), clip=m)
    # The rounded end.
    p.fill(poly([(184, 398), (214, 398), (214, 440), (184, 440)]), Linear(0, 400, 0, 438, [
        (0, "#ffffff"), (0.26, "#fafbfc"), (0.42, "#a9bac2"), (0.52, "#8296a0"), (0.64, "#b7c4ca"), (0.8, "#6f7e83"), (1, "#8fa2aa")]), clip=m * p.mask(
            poly([(180, 395), (207, 395), (207, 445), (180, 445)]), blur=2.2))
    p.fill(circle(203, 415, 5, 9), "#ffffff", 0.9, blur=2.2, clip=m)
    top = "M189,401 Q225,401.6 250,402.6 L308,404.2 L308,411.2 L212,410.4 L200,405 Z"
    p.fill(top, Linear(0, 401.6, 0, 411, [(0, "#4f5d61"), (0.16, "#aab7bb"), (0.42, "#c3ced2"), (0.5, "#66757a"), (0.62, "#ffffff"), (0.85, "#ffffff"),
                                          (1, "#8b999c")]), clip=m)
    p.fill(poly([(186, 400), (208, 401), (213, 411), (200, 412), (186, 410)]), "#ffffff", 0.95, blur=1.3, clip=m)
    p.line("M307.3,404 L307.3,453", "#ffffff", 1.4, 0.95, blur=0.3, clip=m)
    p.fill(PLAQUE, Linear(208, 0, 305, 0, [(0, "#a0b0b5"), (0.35, "#8b999b"), (0.6, "#7c8887"), (1, "#6f7b7a")]))
    p.inner_shadow(PLAQUE, 0.3, 0.7, 0.7, "#2c3637", 0.7)
    p.line(PLAQUE, "#3d4849", 0.9, 0.6, blur=0.25, clip=p.mask(PLAQUE))
    p.line("M199,436.8 L226,443.6 Q264,451 308,453", "#ffffff", 0.9, 0.75, blur=0.2, clip=m)


def paint_post(p):
    """The small post between the two pushers."""
    l, r = AXIS - 4.9, AXIS + 4.9
    p.fill(poly([(l, 401.6), (r, 401.6), (r, 441.6), (l, 441.6)]), Linear(l, 0, r, 0, [
        (0, "#f7fafb"), (0.14, "#dfe6e9"), (0.24, "#3d4a4e"), (0.42, "#66757a"), (0.58, "#66757a"), (0.76, "#3d4a4e"), (0.86, "#dfe6e9"), (1, "#f7fafb")]))
    p.fill(poly([(l, 441.6), (r, 441.6), (r, 457), (l, 457)]), Linear(l, 0, r, 0, [(0, "#dfe6e9"), (0.3, "#ffffff"), (0.7, "#ffffff"), (1, "#dfe6e9")]))
    p.fill(poly([(l, 400.6), (r, 400.6), (r, 404), (l, 404)]), "#f4f7f8", 0.85, blur=0.5)


def raised(p, d, scale=1.0, bright=1.0):
    """Lettering standing up from the steel: lit on its upper left, in shadow on its lower right."""
    p.line(d, "#1f292c", 1.15 * scale, 0.5, blur=0.35)
    for dx, dy, op in ((0.55, 0.6, 0.55), (0.95, 1.0, 0.35)):
        p.shadow(d, dx * scale, dy * scale, 0.22, "#1b2427", op)
    p.shadow(d, -0.5 * scale, -0.5 * scale, 0.18, "#ffffff", 0.95 * bright)
    p.line(d, "#59666a", 0.5 * scale, 0.85)
    p.fill(d, "#f3f6f7")


def paint_face(box, scale, bold, narrow, wide, seed=5):
    """bold: wide bold lettering; narrow: the glass's print; wide: the LCD's and the alarm boxes'."""
    p = Painter(box, scale, seed=seed)
    paint_end_pieces(p)
    paint_ridge(p)
    paint_pushers(p)
    paint_left_flank(p)
    p.square_on(AXIS, FLANK_EDGE, FLANK_STRETCH)
    paint_band(p)
    paint_glass(p, bold, narrow, wide)
    paint_lower_bezel(p)
    paint_button(p)
    p.square_on(AXIS, top=397.5)
    paint_post(p)
    raised(p, bold.path("REVERSE", 258.4, 420.8, 8.4, width=61, deg=1.8, tracking=0.6))
    raised(p, bold.path("FORWARD", 2 * AXIS - 258.4, 420.8, 8.4, width=66, deg=-1.8, tracking=0.6))
    for x, turn, upper, lower in ((168.8, 90, ("ADJUST", 246.4, 7.0, 71), ("MODE", 357.8, 7.0, 53)),
                                  (2 * AXIS - 168.8, -90, ("LIGHT", 240.0, 7.0, 49), ("12/24H", 356.6, 7.0, 61))):
        for text, y, cap, width in (upper, lower):
            raised(p, bold.path(text, x, y, cap, width=width, deg=turn, tracking=1.6), bright=0.6)
    # The small leaves at the ends of the top band's lettering.
    for d in ("M220.4,163.6 Q226,158.6 235.6,158.8 L238.6,161.6 L236.6,165.6 L233.6,168.2 Q226,168 220.4,163.6 Z",
              "M406.6,163.6 Q401,158.6 391.4,158.8 L388.4,161.6 L390.4,165.6 L393.4,168.2 Q401,168 406.6,163.6 Z"):
        raised(p, d)
        p.fill(d, Linear(0, 159, 0, 168, [(0, "#8d9ba1"), (0.5, "#dfe5e8"), (1, "#ffffff")]), 0.9)
    return p
