"""Paints the Retro Black watch (see gen_retroblack.py). All coordinates are the reference photo's pixels.

The photo is taken from slightly to the right. The watch is drawn square-on instead: every outline is
given for one side, as distances from the centre line averaged over the photo's two sides, and mirrored.
The strap is left out.
"""
from paint import Linear, Painter, circle, curve, poly, rpoly, rrect

CX = 300.0

# --- Outlines: one side from top to bottom, as (distance from the centre line, y) ---------------------

# The metal shell, with its end faces at 12 and 6.
SHELL = [(0, 188, 0), (172, 188, 3), (186, 250.5, 0), (188.5, 281, 5), (220, 327, 40), (240, 361, 22), (250, 399, 22), (253.8, 440, 30), (254.6, 500, 60),
         (254, 580, 40), (251, 614, 22), (243, 655, 24), (212, 706, 40), (188, 735, 4), (184, 754, 3), (172, 800.5, 5), (0, 801, 0)]
GLASS = [(0, 302, 0), (90, 302.9, 160), (182, 306.8, 27), (232.4, 388, 52), (236, 500, 140), (232.6, 618, 52), (181, 709, 27), (90, 711.2, 160), (0, 711.8, 0)]
OUTER_LINE = [(0, 320.4, 0), (90, 321.2, 140), (171, 324.6, 27), (214.6, 391, 48), (218.4, 500, 140), (215.2, 615, 48), (169.6, 690, 27), (90, 692.6, 140),
              (0, 694, 0)]
INNER_LINE = [(0, 333, 0), (90, 333.8, 140), (164.4, 337, 25), (203.6, 407, 46), (206.8, 500, 130), (203.8, 607, 46), (161.6, 679.4, 25), (90, 681, 140),
              (0, 682, 0)]
# The clear resin middle, with its guards round the pushers. It shows beside the shell only.
RESIN = [(214, 320, 0), (238, 338, 14), (254, 343.5, 6), (268, 351, 6), (277, 361, 7), (280, 380, 10), (281.2, 440.5, 3), (274.5, 447, 3), (272, 453, 4),
         (270.8, 500, 60), (271.4, 539, 4), (277.5, 545, 4), (280.4, 552, 5), (280.4, 592, 16), (276.8, 617, 12), (269, 631, 10), (252, 643.5, 8),
         (240, 662, 20), (214, 700, 0)]
PUSHERS = [(-1, 386.0, 425.0), (-1, 571.5, 610.5), (1, 571.5, 610.5)]   # side, top and bottom
PUSHER_X = (276.0, 297.0)                                           # inner and outer end, from the centre

# --- The dial -------------------------------------------------------------------------------------------

BLACK = "#040309"
LCD_BOX = (147.0, 434.0, 453.0, 582.0)
LCD_RADIUS = 14.0
BAND = [(139.5, 401.2), (158, 386.4), (454, 386.4), (454, 416.0), (158, 416.0)]
BADGE = [(369.6, 352.8, 3), (437.4, 352.8, 3), (437.4, 362, 4), (427.6, 373.8, 3), (379.4, 373.8, 3), (369.6, 362, 4)]
RULE = (134.0, 631.3, 466.0, 633.9)
DOTS = [(122.0, 418.0), (122.0, 602.0), (478.0, 602.0)]
ARROW = [(178.8, 609.4), (199.4, 601.2), (195.8, 617.4)]               # the left one; the right one mirrors it
# The LCD's lit segments: pale edges round a greyer middle, with a dark rim where the back plate shows.
INK, INK_EDGE, INK_RIM = "#b6b9a9", "#e7e8dd", "#000000"
RIM_OPACITY = 0.6


def both(half):
    """The closed outline from one side's points, with the given radius at each."""
    right = [(CX + p[0], *p[1:]) for p in half]
    left = [(CX - p[0], *p[1:]) for p in reversed(half) if p[0]]
    return right + left


def shape(half):
    """The closed outline as a path."""
    return rpoly(both(half))


def side(half, s):
    return [(CX + s * p[0], *p[1:]) for p in half]


def paint_pushers(p):
    """Grooved steel caps, seen from the side."""
    bands = [(0, "#4c4e50"), (0.05, "#85878a"), (0.16, "#a2a4a6"), (0.3, "#8b8d8f"), (0.36, "#55575a"), (0.42, "#8f9193"), (0.6, "#8a8c8e"),
             (0.66, "#4b4d50"), (0.72, "#7d7f82"), (0.9, "#6f7174"), (1, "#3b3d3f")]
    for s, top, bottom in PUSHERS:
        inner, outer = CX + s * PUSHER_X[0], CX + s * PUSHER_X[1]
        tip = outer - s * 5
        d = rpoly([(inner, top + 1), (tip, top, 1.5), (outer, top + 4, 4), (outer, bottom - 4, 4), (tip, bottom, 1.5), (inner, bottom - 1)])
        p.line(d, "#2c2e30", 1.6, 0.85)
        p.fill(d, Linear(0, top, 0, bottom, bands), grain=("brush_x", 0.02))
        m = p.mask(d)
        # The chamfer round the end catches the light.
        p.fill(poly([(tip, top), (outer, top), (outer, bottom), (tip, bottom)]), Linear(tip, 0, outer, 0, [(0, "#e8eaeb30"), (0.6, "#e8eaebd0"), (1, "#b9bbbd")]),
               0.9, blur=0.5, clip=m)
        p.line(f"M{tip},{top} V{bottom}", "#3a3c3e", 0.8, 0.55, blur=0.3, clip=m)
        p.fill(poly([(inner, top), (inner + s * 6.5, top), (inner + s * 6.5, bottom), (inner, bottom)]), "#1c1e20", 0.5, blur=1.2, clip=m)


def paint_resin(p):
    for s in (-1, 1):
        d = rpoly(side(RESIN, s) + [(CX + s * 200, 700), (CX + s * 200, 320)])
        x = lambda v: CX + s * v
        p.line(d, "#85888a", 1.5, 0.9)
        p.fill(d, Linear(x(254), 0, x(282), 0, [(0, "#c3c5c6"), (0.35, "#cfd1d2"), (1, "#bcbebf")] if s < 0 else
                         [(0, "#cfd1d2"), (0.35, "#dcdddd"), (1, "#c6c8c9")]))
        m = p.mask(d)
        # Where the guards' tops and feet turn away: darker facets, each with a bright edge.
        for facet, edge in (([(248, 341), (268, 350), (278, 361), (282, 384), (277, 384), (273, 366), (263, 357), (250, 356)],
                             [(277.6, 392), (276.6, 374), (271.5, 363.5), (262, 358), (250, 357.5)]),
                            ([(268, 538), (283, 544), (283, 559), (277, 559.5), (274, 555), (268, 555)], [(280.5, 560.2), (275.5, 560), (272.6, 555.4), (270.4, 548)])):
            p.fill(poly(side(facet, s)), "#97999b", 0.85, blur=0.6, clip=m)
            p.line(curve(side(edge, s)), "#fbfcfc", 2.0, 0.95, blur=0.4, clip=m)
        p.fill(poly(side([(281, 606), (281, 625), (266, 640), (250, 650), (250, 643), (268, 628), (277, 614)], s)), "#a3a5a6", 0.8, blur=1.2, clip=m)
        # The groove beside the shell, with a bright line either side of it.
        run = [(236, 338), (247, 366), (256.6, 404), (260, 450), (260.6, 500), (260.2, 576), (257, 616), (249, 652), (232, 690)]

        def lane(dx):
            return curve(side([(a + dx, b) for a, b in run], s))
        p.line(lane(0.6), "#95979a", 6.4, 0.9, blur=0.8, clip=m)
        p.line(lane(4.6), "#f2f3f3", 2.0, 0.95, blur=0.5, clip=m)
        p.line(lane(-4.4), "#eef0f0", 2.4, 0.95, blur=0.45, clip=m)
        # The outer face of the waist, between the guards.
        p.line(curve(side([(271, 452), (269, 470), (268, 500), (268.3, 530), (270, 541)], s)), "#f6f7f7", 1.5, 0.9, blur=0.4, clip=m)
        # The pushers' stems show through the clear resin.
        for ps, top, bottom in PUSHERS:
            if ps == s:
                mid = (top + bottom) / 2
                p.fill(rrect(*sorted((x(257), x(263.5)))[:1], mid - 15, sorted((x(257), x(263.5)))[1], mid + 15, 2.5),
                       Linear(0, mid - 15, 0, mid + 15, [(0, "#8f9193"), (0.3, "#6d6f72"), (0.5, "#8a8c8e"), (0.7, "#646669"), (1, "#87898b")]), 0.75, blur=0.9)


def paint_shell(p):
    d = shape(SHELL)
    p.shadow(d, 0, 0, 1.4, op=0.5)
    p.line(d, "#5d5f61", 1.6, 0.9)
    p.fill(d, "#949494")
    m = p.mask(d)
    brushed = ("brush_x", 0.0035)

    def ends(y):      # how far the end faces reach at y, with room to spare: the outline clips them
        return poly([(90, y[0]), (510, y[0]), (510, y[1]), (90, y[1])])
    # Light falls off from the middle of the bezel to its sides.
    p.fill(d, Linear(CX - 255, 0, CX + 255, 0, [(0, "#00000014"), (0.12, "#00000000"), (0.45, "#ffffff0c"), (0.85, "#ffffff08"), (1, "#ffffff18")]), clip=m,
           grain=("soft", 0.004))
    # 12 o'clock: the long sloping face, a step, and the bezel's edge.
    p.fill(ends((186, 251)), Linear(0, 188, 0, 251, [(0, "#8d8d8d"), (0.06, "#858585"), (0.5, "#808080"), (1, "#828282")]), clip=m, grain=brushed)
    p.fill(ends((251, 280.5)), Linear(0, 252, 0, 280, [(0, "#949494"), (0.15, "#8c8c8c"), (1, "#888888")]), clip=m, grain=brushed)
    p.fill(ends((280.5, 306)), Linear(0, 281, 0, 304, [(0, "#929292"), (1, "#979797")]), clip=m, grain=brushed)
    # 6 o'clock.
    p.fill(ends((709, 734)), Linear(0, 711, 0, 734, [(0, "#989898"), (1, "#929292")]), clip=m, grain=brushed)
    p.fill(ends((734, 754)), Linear(0, 734, 0, 754, [(0, "#949494"), (0.2, "#909090"), (1, "#8f8f8f")]), clip=m, grain=brushed)
    p.fill(ends((754, 804)), Linear(0, 754, 0, 801, [(0, "#858585"), (0.1, "#888888"), (0.9, "#878787"), (1, "#7d7d7d")]), clip=m, grain=brushed)
    # Soft light across the faces, as on the photo: darker left of the middle at 12, brighter right of it.
    p.fill(ends((188, 251)), Linear(120, 0, 480, 0, [(0, "#00000010"), (0.35, "#0000000c"), (0.6, "#ffffff0a"), (1, "#ffffff12")]), clip=m)
    p.fill(ends((251, 280)), Linear(120, 0, 480, 0, [(0, "#ffffff0c"), (0.45, "#ffffff08"), (0.8, "#00000018"), (1, "#0000000a")]), clip=m)
    for y, w, dark, light in ((250.8, 186.1, 0.9, 0.5), (280.2, 187.8, 0.75, 0.25), (734.4, 188, 0.45, 0.45), (754.2, 183.6, 0.5, 0.3)):
        p.line(f"M{CX - w},{y} H{CX + w}", "#3f4041", 1.3, dark, blur=0.25, clip=m)
        p.line(f"M{CX - w},{y - 1.7 if y < 700 else y - 1.8} H{CX + w}", "#c9c9c9", 1.1, light, blur=0.35, clip=m)
    # The edges of the end faces turn away at both sides.
    for s in (-1, 1):
        edge = [(172.5, 188), (186.3, 250.5), (188.6, 281)]
        p.line(poly(side(edge, s), closed=False), "#b3b4b4", 4.2, 0.6, blur=0.8, clip=m)
        p.line(poly(side([(a - 3.2, b) for a, b in edge], s), closed=False), "#66686a", 1.0, 0.55, blur=0.35, clip=m)
        foot = [(188, 735), (184, 754), (172, 801)]
        p.line(poly(side([(a - 1, b) for a, b in foot], s), closed=False), "#b0b1b1", 2.2, 0.5, blur=0.5, clip=m)
        p.line(poly(side([(a - 3.4, b) for a, b in foot[:2]], s), closed=False), "#55575a", 1.0, 0.6, blur=0.3, clip=m)
    p.line(f"M{CX - 170},188.6 H{CX + 170}", "#b5b5b5", 1.2, 0.6, blur=0.3, clip=m)
    p.line(f"M{CX - 168},800 H{CX + 168}", "#5f6163", 1.6, 0.7, blur=0.4, clip=m)
    # A thin bright edge down the sides, then the lip round the glass.
    for s in (-1, 1):
        run = [(188.5, 281), (220, 327), (240, 361), (250, 399), (253.8, 440), (254.6, 500), (254, 580), (251, 614), (243, 655), (212, 706), (188, 735)]
        p.line(rpoly(side([(a - 0.6, b, 22) for a, b in run], s), closed=False), "#4f5153", 1.1, 0.75, blur=0.2, clip=m)
        p.line(rpoly(side([(a - 2.1, b, 22) for a, b in run], s), closed=False), "#b9baba", 1.6, 0.55, blur=0.5, clip=m)
    g = shape(GLASS)
    p.line(g, "#c4c5c5", 4.4, 0.75, blur=0.5, clip=m)
    p.line(g, "#6f7173", 2.0, 0.85, blur=0.4, clip=m)


def paint_glass(p):
    g = shape(GLASS)
    p.fill(g, Linear(CX - 236, 300, CX + 236, 712, [(0, "#020105"), (0.4, "#030208"), (0.75, "#05050f"), (1, "#040410")]))
    m = p.mask(g)
    # The glass's cut edge mirrors a little light, more on the right.
    for s, op in ((-1, 0.28), (1, 0.6)):
        for inset, line, colour, k in ((7.6, 2.4, "#555868", 1.0), (3.8, 4.0, "#1b2032", 0.9)):
            edge = [(184 - inset, 310, 0), (232.4 - inset, 388, 52), (236 - inset, 500, 140), (232.6 - inset, 618, 52), (182 - inset, 706, 0)]
            p.line(rpoly(side(edge, s), closed=False), Linear(0, 320, 0, 696, [(0, colour + "00"), (0.2, colour), (0.8, colour), (1, colour + "00")]), line, op * k,
                   blur=0.7, clip=m)
    # The pale border: a double line and, inside it, a softer grey one.
    outer, inner = shape(OUTER_LINE), shape(INNER_LINE)
    p.line(outer, "#000000", 9.0, 0.6, blur=0.8)
    p.line(outer, Linear(CX - 218, 320, CX + 218, 694, [(0, "#dfe7ea"), (0.3, "#c6cfd3"), (0.6, "#bcc4c8"), (1, "#c3c9ce")]), 6.2, blur=0.2)
    p.line(outer, "#60686c", 1.1, 0.75, blur=0.2)
    p.line(inner, Linear(CX - 207, 333, CX + 207, 682, [(0, "#9a999a"), (0.5, "#858283"), (1, "#77797b")]), 3.2, blur=0.25)


def paint_lcd(p):
    d = rrect(*LCD_BOX, LCD_RADIUS)
    p.line(d, "#34363f", 2.2, 0.75, blur=0.6)
    p.fill(d, Linear(0, 434, 0, 582, [(0, "#222224"), (0.12, "#262628"), (0.8, "#272729"), (1, "#2a2a2c")]), grain=("soft", 0.0012))
    p.inner_shadow(d, 1.6, 2.4, 2.4, "#000000", 0.5)
    m = p.mask(d)
    p.line(d, "#3b3c42", 1.4, 0.6, blur=0.5, clip=m)
    p.line(icons(), INK_RIM, 2.6, RIM_OPACITY, blur=0.2, clip=m)
    p.fill(icons(), INK_EDGE, blur=0.08)


def icons():
    """The time signal (a D and four bars) and the alarm bell, fixed on the LCD."""
    t, b = 448.2, 462.0
    mid = (t + b) / 2
    out = [f"M159.6,{t} H162.8 Q166.8,{t + 2.2} 166.8,{mid} Q166.8,{b - 2.2} 162.8,{b} H159.6 Z"]
    for x, w, bulge in ((168.0, 4.4, 2.4), (175.1, 4.2, 1.9), (182.2, 3.9, 1.3), (189.1, 3.7, 0.8)):
        out.append(f"M{x},{t} H{x + w - 1} Q{x + w + bulge * 1.3},{mid} {x + w - 1},{b} H{x} Q{x + bulge * 1.5},{mid} {x},{t} Z")
    x = 212.6
    outer = [(0, 445.9), (1.4, 448.2), (4.3, 450.0), (5.7, 453.2), (6.0, 456.0), (6.4, 459.0), (8.2, 461.9)]
    inner = [(0, 450.6), (2.4, 451.8), (3.4, 454.4), (3.6, 456.4), (4.1, 459.0)]
    ring = [(x + a, y) for a, y in outer] + [(x - a, y) for a, y in reversed(outer) if a]
    hole = [(x - a, y) for a, y in inner] + [(x + a, y) for a, y in reversed(inner) if a]      # the other way round, so it stays open
    return " ".join(out + [poly(ring), poly(hole), circle(x, 463.5, 1.8)])


def paint_print(p):
    """The print that doesn't change."""
    band = poly(BAND)
    p.fill(band, Linear(0, 386, 0, 416, [(0, "#626365"), (0.5, "#59595b"), (1, "#5a5a5c")]))
    p.line(band, "#8b8b8d", 1.5, 0.95, blur=0.15)
    p.line(rpoly(BADGE), "#f3f4f6", 2.2, blur=0.12)
    p.fill(rrect(*RULE, 1.2), "#eff0f2", blur=0.12)
    for x, y in DOTS:
        p.fill(circle(x, y, 7.0), "#d9dcdf", blur=0.12)
        p.fill(circle(x, y, 5.0), Linear(0, y - 5, 0, y + 5, [(0, "#858a8e"), (1, "#a3a8ac")]), blur=0.3)
    for s in (1, -1):
        d = poly([(CX + s * (x - CX), y) for x, y in ARROW])
        p.fill(d, "#9aa3a7")
        p.line(d, "#d3d8db", 1.5, 0.95, blur=0.15)


def paint_face(box, scale, seed=3):
    p = Painter(box, scale, seed=seed)
    paint_pushers(p)
    paint_resin(p)
    paint_shell(p)
    paint_glass(p)
    paint_lcd(p)
    paint_print(p)
    return p
