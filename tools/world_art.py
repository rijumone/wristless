"""Paints the World Time watch (see gen_world.py). All coordinates are the reference photo's pixels.

The photo was taken from slightly off centre. The watch is drawn dead centre: its left half is painted
and repeated on the right (Painter.square_on), then the display goes on top. It has no strap.
"""
import copy

import numpy as np
from scipy.ndimage import gaussian_filter

from paint import Linear, Painter, Radial, bar, both_sides, circle, curve, polar, poly, rpoly

INK = "#0b1210"
LCD = "#bef2dd"
# With the backlight on (gen_world.py's lit face): the glow, from the middle of a window to its edges, and the dark
# segments, as on a photo of the lit display.
GLOW = [(0, "#f6a302"), (0.55, "#f38b01"), (1, "#e46c06")]     # from the middle out
LIT_INK = "#5c1a04"
LIT_SHADE = "#6a2000"                  # the frame's shadow on the lit LCD
GHOST = 0.04                           # how faintly unlit segments show against the backlight
AXIS = 637.3                           # the watch's centre line
FLANK_EDGE, FLANK_STRETCH = 404.0, 1.22   # what lies outside the bezel is shown a little wider than on the photo's left
PRINT = "#f1f2f6"

# --- Outlines, traced ------------------------------------------------------------------------------

BEZEL = rpoly([(474, 262, 6), (466, 267, 7), (459, 281, 9), (440, 302, 12), (421, 323, 14), (411, 343, 14), (404.5, 385, 40),
               (403.5, 480, 60), (402.5, 575, 40), (407, 624, 14), (418, 643, 14), (438, 665.5, 14), (455, 685, 12), (463, 697, 10),
               (476, 704.5, 14), (797, 704.5, 14), (809, 698, 9), (818.5, 683.5, 9), (832, 667, 12), (855, 643, 14), (864.5, 628, 12),
               (869, 580, 40), (871, 480, 60), (868, 380, 40), (866.5, 341, 12), (858, 323.5, 12), (838, 302, 14), (822, 283.5, 10),
               (812, 267, 9), (799, 260.5, 10)])
# The raised glass edge: its outside and its inside.
RIM_OUT = rpoly([(487, 300.5, 10), (775, 298.5, 10), (825.5, 350, 10), (828, 480, 80), (824, 609, 14), (778, 664.5, 12),
                 (487, 665, 12), (447, 609, 12), (441.5, 480, 80), (446, 356, 10)])
RIM_IN = rpoly(both_sides([(491, 658.5, 8), (455, 606, 12), (450, 480, 80), (454, 359, 10), (491, 308, 8)], AXIS))
PANEL = rpoly(both_sides([(499, 655, 8), (462, 606, 12), (460, 480, 80), (463, 361, 10), (501, 312.5, 8)], AXIS))

DIAL_C = (552.2, 421.7)
DIAL_R, DIAL_RING_R, DIAL_DISC_R, DIAL_LCD_R = 80.5, 47.8, 18.9, 57.5

STATUS_WIN = (650.3, 348.8, 789.6, 384.2)
MAP_WIN = (649.2, 397.4, 789.6, 477.0)
STATUS = rpoly([(650.3, 348.8, 10), (789.6, 348.8, 10), (789.6, 384.2, 10), (650.3, 384.2, 10)])
MAP = rpoly([(649.2, 397.4, 11), (789.6, 397.4, 11), (789.6, 477, 11), (649.2, 477, 11)])
MAIN = rpoly([(487, 532, 11), (612, 532, 13), (643.5, 491.2, 9), (789.6, 491.2, 12), (789.6, 609.5, 3), (778.5, 620.6, 3),
              (500, 620.6, 3), (487, 607.5, 3)])
DIVIDER_X, TAB_LINE_Y, STATUS_LINE_Y = 711.3, 532.4, 365.8


def grow(points, box, g):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return [(x + (g if x > cx else -g), y + (g if y > cy else -g)) + tuple(r) for x, y, *r in points]


# The gaps between the lugs, where the strap would go.
GAPS = [rpoly([(AXIS - 115.5, 180), (AXIS + 115.5, 180), (AXIS + 115.5, 208.6, 5), (AXIS - 115.5, 208.6, 5)]),
        rpoly([(AXIS - 115.5, 762, 5), (AXIS + 115.5, 762, 5), (AXIS + 115.5, 790), (AXIS - 115.5, 790)])]


CASE = ("M500,194.6 L493,195.4 Q488.5,196.5 486,201 L451,259 Q446,267.5 438,277.5 L410,309.5 Q398.5,323 396.5,341.5 L389,360 L388,620 "
        "L395.5,626 Q397,640 407,653.5 L440,691.5 Q446,699.5 451,711.5 L485,770.5 Q489,778 497,778 L500,778.5 L808,779 L817.5,774 "
        "L845,703 Q850,694 858,684.5 L886,653.5 Q894.5,643 897.5,628.5 L905,600 L905,360 L897,339 "
        "Q894,322.5 883,310 L848,269 Q842,260 836,244 L820.5,202 Q818.5,196 811.5,192.2 Z")


def paint_case(p):
    case = p.mask(CASE)
    p.line(CASE, "#0f1314", 1.6, 0.9)
    p.lay(case, "#fbfcfc")

    # Upper left: the polished rim runs round the bezel, the bevel beside the plate is blasted grey.
    p.fill(rpoly([(390, 350), (404, 300), (452, 258), (480, 258), (470, 275), (425, 322), (405, 350)]),
           Linear(400, 320, 425, 335, [(0, "#dfe4e4"), (0.3, "#ffffff"), (1, "#f3f5f5")]), clip=case)
    p.fill(poly([(480, 190), (512, 190), (470, 260), (445, 260)]),
           Linear(475, 222, 492, 232, [(0, "#8f9898"), (0.5, "#a4acac"), (1, "#8d9696")]), clip=case, grain=("blast", 0.035))
    # Top plate, and the bevel on its right.
    plate = p.mask(poly([(511, 190), (787, 190), (804.5, 257.5), (470, 259.5)]))
    p.lay(plate * case, Linear(0, 194, 0, 259, [(0, "#eef3f2"), (0.35, "#e6ebea"), (0.75, "#d3d9d8"), (1, "#c0c7c5")]),
          grain=("blast", 0.022))
    p.fill(poly([(786.5, 190), (812, 190), (820, 216), (831, 259), (804.5, 258.5)]),
           Linear(790, 225, 822, 219, [(0, "#eceff0"), (0.12, "#cfd4d4"), (0.75, "#dde1e1"), (1, "#f4f6f6")]), clip=case,
           grain=("blast", 0.035))
    p.fill(poly([(786, 238), (832, 238), (836, 262), (800, 262)]), Linear(0, 244, 0, 260, [(0, "#ffffff00"), (1, "#ffffffff")]),
           0.8, clip=case)
    p.line("M511,194 L470,259", "#f8fafa", 1.0, 0.9, blur=0.3)
    # The bright lip between the plate and the bezel.
    p.fill(poly([(455, 258.4), (812, 256.6), (818, 264), (450, 266)]), "#fbfcfc", clip=case, blur=0.35)
    p.line("M471,258.6 L803,256.8", "#8f9796", 0.7, 0.7, blur=0.2)

    # Upper right: the rim, and the dark outer facet.
    p.fill("M811,190 L820,216 L825,240 L830.5,259 Q834,266 838.5,272 L872,309.5 Q883,322.5 886.5,339 L899,341 L900,330 L884,308 "
           "L850,268 L838,240 L822,200 L815,190 Z",
           Linear(820, 250, 838, 240, [(0, "#2a3031"), (0.45, "#454d4e"), (1, "#333a3b")]), clip=case, grain=("blast", 0.035))
    p.fill("M872,309.5 Q883,322.5 886.5,339 L899,341 L900,330 L884,308 Z", Linear(0, 312, 0, 339, [(0, "#6f787800"), (1, "#7c8585ff")]),
           clip=case, blur=0.5)
    p.line("M811.5,193 L820,216 L825,240 L830.5,259 Q834,266 838.5,272 L872,309.5 Q883,322.5 886.5,339", "#111516", 1.3, 0.85,
           blur=0.15)
    p.line("M824,208 L834,236 L843,258", "#a9b1b1", 0.9, 0.7, blur=0.2, clip=case)

    # Lower left: the grey outer facet runs from the guard down to the strap; a bright rim inside it.
    p.fill("M395,626 L405.5,626 Q408,638 417,648 L449,682 L456,695 Q461,703.5 469,707.5 L509,778.5 L484,780 L448,712 L440,692 L405,655 Z",
           Linear(430, 690, 452, 677, [(0, "#8a9292"), (0.5, "#9ea6a6"), (1, "#8b9393")]), clip=case, grain=("blast", 0.04))
    p.fill("M396,626 L406,626 Q407,634 411,641 L400,650 Z", Linear(0, 626, 0, 646, [(0, "#b9c0bf"), (1, "#b9c0bf00")]), clip=case)
    # Bottom plate.
    p.fill(poly([(469, 708), (803, 708), (792, 742), (776, 780), (509, 780)]),
           Linear(0, 708, 0, 779, [(0, "#b9c0bf"), (0.22, "#d0d6d5"), (0.6, "#e6ebea"), (1, "#eef3f2")]), clip=case,
           grain=("blast", 0.024))
    # Lower right: rim, blasted strip, polished edge, outer facet.
    p.fill("M867,626 L884,626 Q880,640 872,650 L841,684 Q833,694 829,706 L815,770 L780,781 L776,779 L803,709 L812,701 L822,684 L858,645 Z",
           Linear(0, 630, 0, 775, [(0, "#d3d8d8"), (0.4, "#c3c9c9"), (0.53, "#d2d7d7"), (0.62, "#eef2f1"), (1, "#f0f4f3")]), clip=case,
           grain=("blast", 0.03))
    p.fill("M887,627 L899,630 L896,642 L886,656 L858,687 L846,706 L832,738 L819,774 L812.5,772 L822,742 L831,707 L843,689 L875,653 Z",
           Linear(0, 630, 0, 770, [(0, "#a4acac"), (0.35, "#899192"), (0.6, "#a7aeae"), (1, "#8f9797")]), clip=case, grain=("blast", 0.04))
    p.line("M885.5,627 Q881.5,641 873.5,651 L842,686 Q834,696 830,708 L814,772", "#ffffff", 1.7, 0.95, blur=0.25)
    p.line("M894.5,632 Q892,643 884,652.5 L856,683.5 Q848,693 843,704.5 L817,770", "#e9eded", 1.0, 0.75, blur=0.2)
    p.line("M866.5,627 Q863,640 853,649 L829,675 Q821,684 815,693.5 Q809,704 797,707.5 L476,708.3", "#5a6262", 0.8, 0.8, blur=0.15)
    p.fill("M457,683 L466,698 Q471,705 480,705 L797,705 Q807,704 812,697 L821,684 L856,643 L866,627 L867.5,627 L858,645 L823,685 L814,699.5 Q808,708 797,708 L477,708.2 Q465,707 459,699 L444,681 "
           "L410,642 L405,624 L411,624 Z", "#fdfdfd", clip=case, blur=0.2)


def paint_sides(p):
    """The case's middle and the four pusher guards."""
    blast = ("blast", 0.035)
    # Left middle.
    p.fill(poly([(388.5, 444), (404.5, 444), (404.5, 523), (388.5, 523)]),
           Linear(388, 0, 405, 0, [(0, "#b7bebe"), (0.1, "#eff2f2"), (0.4, "#ffffff"), (1, "#eef0f1")]))
    p.line("M389,445 V522", "#8b9393", 1.1)
    # Right middle: blasted strip, polished edge, grey outer facet.
    p.fill(poly([(870, 442), (905, 442), (905, 522), (870, 522)]), "#dde1e1")
    p.fill(poly([(875.5, 442), (890, 442), (890, 522), (875.5, 522)]), Linear(875, 0, 890, 0, [(0, "#c3c9ca"), (1, "#d8dcdc")]), grain=blast)
    p.fill(poly([(889.5, 442), (893, 442), (893, 522), (889.5, 522)]), "#fafbfb")
    p.fill(poly([(892.6, 442), (903, 446), (903, 522), (892.6, 522)]), Linear(893, 0, 903, 0, [(0, "#858d8e"), (1, "#9ba3a3")]), grain=blast)
    p.line("M874.6,443 V521", "#8f9797", 0.7, 0.8)
    p.line("M904.4,447 V521", "#101415", 1.4)

    out = "#0d1112"
    # Left guards: a dark side face and a polished front one.
    up_side = rpoly([(396.5, 341.5), (383.5, 353, 4), (381, 365), (376.4, 412), (376.6, 428, 5), (389, 446), (394, 446), (392, 380), (398, 342)])
    up_front = poly([(396.5, 342), (408.5, 341.5), (405, 372), (402, 405), (401.2, 444), (389.5, 446), (388, 432), (388.2, 400), (391, 365)])
    dn_side = rpoly([(389, 522), (376, 541, 4), (375.8, 560), (378, 596), (381, 615, 5), (395, 626.5), (398, 626), (393, 580), (392, 522)])
    dn_front = poly([(389, 522), (402.4, 522.6), (402.2, 565), (404, 600), (407.5, 625), (395, 626.5), (391, 600), (387.6, 565), (387, 530)])
    side = Linear(376, 0, 391, 0, [(0, "#2c3434"), (0.5, "#434c4c"), (1, "#333b3b")])
    for side_d, front_d, shade in (
            (up_side, up_front, [(0, "#f2f4f5"), (0.6, "#ffffff"), (0.8, "#e8ebeb"), (1, "#8f9797")]),
            (dn_side, dn_front, [(0, "#ffffff"), (0.35, "#f6f8f8"), (0.6, "#c2c8c8"), (1, "#7d8585")])):
        p.line(side_d, out, 2.6, 0.95)
        p.fill(side_d, side, grain=("blast", 0.03))
        y0, y1 = (342, 446) if side_d is up_side else (522, 626)
        p.fill(front_d, Linear(0, y0, 0, y1, shade), grain=("blast", 0.018))
        p.line(front_d, out, 0.9, 0.7, clip=1 - p.mask(poly([(399, 350), (420, 350), (420, 618), (399, 618)]), blur=1))
    p.line("M406.5,624 L402.6,600 L401,565", "#ffffff", 2.4, 0.95, blur=0.3)

    # Right guards: a blasted strip and a polished block, with dark facets beyond.
    up = rpoly([(867.5, 339), (897, 339), (914, 347.5, 4), (916, 356), (911, 364), (911, 396), (914, 411), (921, 416), (921.5, 428, 5),
                (904, 447.5), (871.5, 443), (870, 395)])
    dn = rpoly([(871.5, 521), (904.5, 521), (921, 540.5, 5), (921, 552), (913, 562), (910.5, 590), (911, 606), (916, 612), (915.5, 617, 5),
                (897, 628.5), (867, 626), (870, 575)])
    for d in (up, dn):
        p.fill(d, "#5c6465", grain=("blast", 0.03))
    p.fill(poly([(868, 340), (885, 340), (889, 440), (892, 443.5), (871.5, 443), (870, 395)]), "#e9ecec")
    p.fill(poly([(873, 340), (884.5, 340), (889, 442.5), (874.5, 442.5)]), Linear(0, 340, 0, 443, [(0, "#d9dddd"), (0.5, "#c9cecf"), (1, "#c5cbcc")]),
           grain=blast)
    p.fill(poly([(885, 340), (900, 341.5), (912, 349), (909.5, 372), (911, 396), (914, 412), (914.5, 426), (893, 443), (889.3, 442)]),
           Linear(0, 342, 0, 440, [(0, "#b9bfc0"), (0.22, "#cfd4d5"), (0.4, "#f3f5f5"), (0.6, "#fdfdfd"), (1, "#ffffff")]), grain=("blast", 0.02))
    p.fill(poly([(884, 338.5), (898, 339), (915, 348), (915, 352), (903, 344.5)]), "#22282a")
    p.fill(poly([(914.2, 412), (920.5, 417), (920.7, 428), (904, 446.5), (893, 443), (914.3, 426)]),
           Linear(893, 443, 920, 420, [(0, "#6e7677"), (1, "#a3aaab")]), grain=blast)
    p.fill(poly([(872, 522), (890, 522), (888, 570), (884, 625.5), (868, 625.5), (870.5, 575)]), "#eceeef")
    p.fill(poly([(874, 522), (890, 522), (888, 570), (882.5, 625.5), (870.5, 625.5), (873, 575)]),
           Linear(0, 522, 0, 626, [(0, "#c5cbcc"), (0.5, "#cbd0d1"), (1, "#d5d9da")]), grain=blast)
    p.fill(poly([(890, 522), (894, 522), (914, 541), (913, 560), (910, 585), (910, 614), (886, 625.5), (884, 625.5), (888, 570)]),
           Linear(0, 522, 0, 626, [(0, "#f3f5f5"), (0.5, "#ffffff"), (1, "#f4f6f6")]), grain=("blast", 0.016))
    p.fill(poly([(893, 521.5), (904, 521.5), (920, 540), (914, 541)]), "#3a4142", grain=blast)
    p.fill(poly([(914, 541), (920.5, 540.5), (920.5, 552), (914, 558)]), "#b4baba", grain=blast)
    p.fill(poly([(885, 625.5), (911, 614), (916, 613), (915, 617), (897, 628)]), "#3a4142", grain=blast)
    free = 1 - p.mask(poly([(860, 345), (880, 345), (880, 620), (860, 620)]), blur=1.5)
    for d in (up, dn):
        p.line(d, out, 1.4, 0.95, clip=free)
        p.line(d, "#6b7374", 0.8, 0.6, clip=1 - free)
    p.line("M872,442.8 L893,443.2 L904,446.8", out, 0.9, 0.7)
    p.line("M872,521.4 H904", out, 1.0, 0.85)


def paint_pushers(p):
    out = "#0b0f10"
    bands = [(0, "#59605f"), (0.04, "#eceeee"), (0.17, "#f4f6f6"), (0.2, "#4a5151"), (0.29, "#252b2b"), (0.32, "#8d9594"), (0.36, "#f7f8f8"),
             (0.5, "#ffffff"), (0.54, "#b9bfbe"), (0.57, "#f4f5f5"), (0.62, "#d5d9d9"), (0.65, "#2b3131"), (0.72, "#3a4141"), (0.77, "#a6adac"),
             (0.93, "#8b9392"), (1, "#3a4040")]
    # Left: domed caps seen from the side.
    for d, y0, y1, flip in (
            (rpoly([(381, 361), (373, 359.8, 4), (366, 365, 6), (361.5, 378, 8), (360.3, 393, 8), (362, 406, 6), (367, 415, 5), (377, 417)]),
             360, 417, False),
            (rpoly([(375.5, 555.5), (367, 556, 5), (361.5, 566, 6), (360, 578, 8), (361.5, 592, 8), (366, 604, 6), (372, 611.5, 4), (381, 611.5)]),
             555.5, 612, True)):
        stops = [(1 - o, c) for o, c in reversed(bands)] if flip else bands
        p.line(d, out, 2.4)
        p.fill(d, Linear(0, y0, 0, y1, stops))
        clip = p.mask(d)
        p.fill(poly([(356, y0), (364, y0), (362.5, y1), (356, y1)]), "#0f1414", 0.5, blur=1.3, clip=clip)
        p.fill(poly([(376, y0), (384, y0), (384, y1), (376, y1)]), "#0f1414", 0.35, blur=1.0, clip=clip)
    # Right: caps turned towards us, so the flat end shows as a bright disc edge-on.
    for d, y0, y1, end, flip in (
            (rpoly([(914, 356.5), (926, 355.3, 4), (932.5, 361, 5), (937, 380, 10), (938.3, 402, 5), (935, 410.5, 4), (925, 412.5), (919.5, 415, 3),
                    (914, 408, 4), (911, 395), (910.4, 380)]), 356, 414,
             ([(927, 355.5), (933, 361.5), (937.5, 382), (938.3, 402), (936, 405), (934.4, 385), (931, 368), (925.5, 360)],
              [(925.5, 360), (931, 368), (934.4, 385), (936, 405), (933, 410), (928.5, 411.5), (930, 398), (928, 376)]), False),
            (rpoly([(916, 556), (921, 552, 3), (933.5, 554, 5), (938, 561, 5), (937.5, 580, 10), (933.5, 600, 6), (928.5, 609, 4), (922, 611),
                    (914, 607.5, 4), (910.8, 598), (911, 583), (913.5, 568)]), 553, 611,
             ([(933, 554.5), (938, 561.5), (937.4, 580), (933.4, 600), (928.5, 608.5), (925, 607), (930.5, 598), (934, 581), (935, 565)],
              [(929, 553.5), (933, 554.5), (935, 565), (934, 581), (930.5, 598), (925, 607), (927.3, 590), (929.3, 572)]), True)):
        b2 = [(0, "#8d9594"), (0.06, "#f2f4f4"), (0.16, "#ffffff"), (0.21, "#5d6565"), (0.28, "#9aa2a1"), (0.34, "#f3f5f5"), (0.43, "#e2e6e6"),
              (0.46, "#15191a"), (0.7, "#2c3334"), (0.75, "#b5bcbb"), (0.83, "#f3f5f5"), (0.86, "#0f1314"), (0.9, "#2a3030"), (0.93, "#a0a8a7"),
              (1, "#4a5151")]
        stops = [(1 - o, c) for o, c in reversed(b2)] if flip else b2
        p.line(d, out, 2.6)
        p.fill(d, Linear(0, y0, 0, y1, stops))
        dark, light = (curve(q, closed=True) for q in end)
        clip = p.mask(d)
        p.fill(light, "#f4f6f6", blur=0.3, clip=clip)
        p.line(light, "#4a5252", 0.7, 0.6, blur=0.2, clip=clip)
        p.fill(dark, Linear(0, y0, 0, y1, [(0, "#4d5556"), (0.3, "#262c2e"), (1, "#1b2123")]), blur=0.2, clip=clip)


def paint_screws(p):
    for (cx, cy), lower in (((518, 234.5), False), ((763.3, 231.8), False), ((516.5, 733), True), ((764, 733), True)):
        outer = circle(cx, cy, 15.4, 12.8)
        p.shadow(outer, 0.4, 0.6, 1.0, op=0.35)
        p.fill(outer, Linear(cx - 10, cy - 12, cx + 8, cy + 12, [(0, "#b9c0bf"), (0.3, "#f6f8f8"), (0.6, "#ffffff"), (0.85, "#dfe4e3"),
                                                                 (1, "#7f8786")]))
        p.line(outer, "#4c5453", 0.9, 0.75)
        clip = p.mask(outer)
        # Dark reflections in the dished ring.
        if lower:
            p.line(circle(cx + 0.6, cy + 0.5, 12.6, 10.6), "#1d2323", 2.6, 0.75, blur=0.5,
                   clip=clip * p.mask(poly([(cx + 9, cy - 13), (cx + 17, cy - 9), (cx + 17, cy + 5), (cx + 9, cy + 4)]), blur=0.8))
            p.line(circle(cx, cy + 0.5, 12.2, 10.8), "#1d2323", 3.0, 0.8, blur=0.4,
                   clip=clip * p.mask(poly([(cx - 11, cy + 5), (cx - 1, cy + 8), (cx - 1, cy + 15), (cx - 14, cy + 14)]), blur=0.6))
        else:
            p.line(circle(cx, cy, 13.2, 11), "#1d2323", 2.6, 0.75, blur=0.4,
                   clip=clip * p.mask(poly([(cx - 17, cy - 3), (cx - 10, cy - 2), (cx - 8, cy + 8), (cx - 16, cy + 8)]), blur=0.7))
            p.fill(circle(cx - 1.5, cy - 8.4, 2.4, 1.0), "#1d2323", 0.85, blur=0.25)
        ix, iy = cx + (0.8 if not lower else 0), cy + (1.2 if not lower else -1.6)
        inner = circle(ix, iy, 9.6, 8.0)
        p.fill(inner, Radial(ix - 2, iy + 4.5, 13, [(0, "#ffffff"), (0.45, "#f1f4f3"), (0.75, "#a7afae"), (1, "#5c6463")]))
        p.line(inner, "#262c2c", 1.0, 0.8, blur=0.12)
        if lower:
            p.fill(circle(ix + 3.2, iy - 3.6, 3.4, 2.8), "#4b5352", 0.7, blur=0.8, clip=p.mask(inner))
            p.fill(circle(ix - 3.6, iy - 4.2, 2.6, 2.2), "#ffffff", 0.95, blur=0.5, clip=p.mask(inner))
        else:
            p.line(f"M{ix - 5},{iy - 1.5} Q{ix},{iy - 6} {ix + 5.5},{iy - 1}", "#7f8786", 1.2, 0.8, blur=0.35)


def paint_bezel(p):
    p.shadow(BEZEL, 0, 0, 1.0, op=0.5)
    p.fill(BEZEL, Linear(403, 262, 870, 704, [(0, "#0a0b0e"), (0.3, "#0c0d11"), (0.7, "#08090b"), (1, "#050506")]), grain=("soft", 0.006))
    bezel = p.mask(BEZEL)
    # Faint light on the flat of the bezel, stronger down the left.
    p.fill(poly([(400, 300), (436, 300), (436, 660), (400, 660)]), Linear(404, 0, 436, 0, [(0, "#1a1c2200"), (0.5, "#22242cff"), (1, "#14151a00")]),
           0.75, blur=4, clip=bezel, grain=("blast", 0.012))
    p.line(BEZEL, "#5b6166", 0.8, 0.55, blur=0.4, clip=bezel)
    # The textured step, part way in.
    step = rpoly([(480, 291.5, 12), (783, 289.5, 12), (835, 345, 14), (838.5, 480, 80), (834, 614, 16), (786, 673.5, 14), (480, 674, 14),
                  (437, 615, 14), (430, 480, 80), (435, 352, 14)])
    p.fill(step, Linear(435, 290, 835, 674, [(0, "#17181d"), (0.35, "#101116"), (1, "#08080b")]), grain=("blast", 0.02))
    p.line(step, "#4a4d52", 1.0, 0.5, blur=0.4)
    p.line("M484,293.5 L780,291.5", "#5d6062", 2.6, 0.32, blur=0.6)
    p.line("M484,671 L784,670.5", "#4c5052", 2.2, 0.3, blur=0.6)

    # The raised glass edge: dark walls with bright lines where it catches the light.
    p.fill(RIM_OUT, "#030305")
    rim = p.mask(RIM_OUT)
    p.line("M487,302.3 L775,300.3", Linear(480, 0, 780, 0, [(0, "#3c4148"), (0.5, "#6b727c"), (1, "#a3a8b8")]), 2.2, 0.8, blur=0.5, clip=rim)
    p.line("M489,307.4 L772,305.2", Linear(480, 0, 780, 0, [(0, "#d5d9e0"), (0.3, "#8b909a"), (1, "#d7dae6")]), 1.3, 0.9, blur=0.25)
    p.line("M487,307.6 L452.5,357.5", "#f4f6fa", 1.5, 0.95, blur=0.2)                                         # upper left
    p.line(curve([(452.5, 357.5), (449, 400), (447.4, 480), (449, 560), (452.6, 607)]),
           Linear(0, 357, 0, 607, [(0, "#e9edf4"), (0.2, "#dfe5ef"), (0.75, "#9fa9bd"), (1, "#8690a6")]), 1.7, 0.95, blur=0.3)
    p.line(curve([(455.5, 360), (452.4, 400), (451, 480), (452.5, 560), (456, 606)]), "#56637a", 1.2, 0.7, blur=0.35)
    p.line("M452.6,607 L489,655.5", "#aab0c6", 1.5, 0.9, blur=0.3)                                            # lower left
    p.line("M456.5,606 L492,653.5", "#7b829a", 1.0, 0.7, blur=0.3)
    p.line("M447,611 L484,661", "#474b5c", 1.0, 0.7, blur=0.4)
    p.line("M488,662 L772,661.4", Linear(480, 0, 780, 0, [(0, "#8d93ab"), (0.4, "#b2b7c7"), (1, "#dfe2ee")]), 1.9, 0.9, blur=0.35)
    p.line("M494,658.3 L770,657.8", Linear(490, 0, 775, 0, [(0, "#2a2c38"), (0.4, "#5b5f70"), (1, "#d7dae6")]), 1.2, 0.8, blur=0.3)
    # The right edge is wider: two bright lines with a grey slope between.
    fade = p.mask(poly([(735, 280), (850, 280), (850, 690), (735, 690)]), blur=22)
    right = [(600, 303.4), (775, 302.5), (821.5, 352.5), (824.5, 480), (819.8, 607), (773.5, 660.2), (600, 660.6)]
    p.line(rpoly(right, 10, closed=False), Linear(0, 300, 0, 660, [(0, "#7b8098"), (0.2, "#8b90a6"), (0.5, "#a9aebf"), (1, "#a7abbd")]), 5.8,
           0.95, blur=0.35, clip=fade)
    p.line(rpoly([(600, 306.2), (773, 305.4), (818.6, 353.5), (821.4, 480), (816.6, 606), (770.5, 657.8), (600, 658.2)], 9, closed=False), "#f3f4fb", 1.5, 0.95, blur=0.25, clip=fade)
    p.line(rpoly([(600, 300.8), (776.5, 300), (824.6, 351.5), (827.4, 480), (822.8, 608), (776, 663.2), (600, 663.4)], 10, closed=False), "#dcdfe9", 1.2, 0.8, blur=0.3, clip=fade)
    p.line(rpoly([(600, 304.4), (775.5, 303.6), (822, 352.8), (825.2, 480), (820.5, 607.5), (774.5, 661), (600, 661.4)], 10, closed=False), "#4b5066", 1.0, 0.55, blur=0.4, clip=fade)


def paint_panel(p):
    p.fill(RIM_IN, "#040407")
    p.fill(PANEL, Linear(470, 320, 800, 640, [(0, "#2b2c3c"), (0.18, "#1f2030"), (0.45, "#14151f"), (0.8, "#0d0e17"), (1, "#0a0b12")]),
           blur=0.5, grain=("blast", 0.02))
    panel = p.mask(PANEL)
    p.fill(circle(500, 345, 70, 60), "#3a3c50", 0.3, blur=22, clip=panel)
    p.fill(circle(560, 520, 60, 30), "#2a2c3c", 0.35, blur=16, clip=panel)

    # The dial's raised plate.
    c = DIAL_C
    plate = ("M487,336.5 Q512,336.5 526,333.5 Q552,328.5 578,333.5 Q592,336.5 617,336.5 Q633,337 633,353 Q633,381 635.5,395 Q637.5,421 635.5,448 "
             "Q633,462 633,488 L620,502.5 Q592,502.5 580,505 Q552,509.5 524,505 Q512,502.5 487,502.5 L471,487 Q471,462 468.5,448 "
             "Q466.5,421 468.5,395 Q471,381 471,353 Q471,337 487,336.5 Z")
    p.line(plate, "#05050a", 2.2, 0.9, blur=0.7)
    p.fill(plate, Linear(475, 340, 630, 500, [(0, "#272838"), (0.4, "#161722"), (1, "#0f1019")]), grain=("blast", 0.016))
    plate_m = p.mask(plate)
    lit = Linear(475, 340, 630, 500, [(0, "#565a6e"), (0.5, "#3b3e50"), (1, "#3a3d50")])
    p.line(plate, lit, 1.1, 0.75, blur=0.3, clip=plate_m)
    for (x, y), a0 in (((486.2, 358), 45), ((617, 357.4), 135), ((486.2, 483.6), -45), ((617, 483), -135)):
        # A recessed pocket around each screw, cut by the ring.
        sx, sy = (1 if x < c[0] else -1), (1 if y < c[1] else -1)
        pocket = rpoly([(x - 10.5 * sx, y - 12.5 * sy, 8), (x + 24 * sx, y - 12.5 * sy), (x + 9 * sx, y - 3 * sy, 3), (x + 7 * sx, y + 7 * sy, 5),
                        (x - 1 * sx, y + 10 * sy, 3), (x - 10.5 * sx, y + 22 * sy)])
        p.line(pocket, "#04040a", 1.4, 0.75, blur=0.5, clip=plate_m)
        p.line(pocket, lit, 0.8, 0.7, blur=0.25, clip=plate_m)
        p.fill(circle(x, y, 7.2), "#0d0e16")
        p.line(circle(x, y, 7.2), Linear(x - 6, y - 6, x + 6, y + 6, [(0, "#6a6e84"), (0.5, "#33364a"), (1, "#12131c")]), 1.1, 0.9, blur=0.25)
        p.fill(circle(x, y, 4.4), Linear(x - 4, y - 4, x + 4, y + 4, [(0, "#07070c"), (1, "#2b2d3d")]))
        p.line(circle(x, y, 4.4), "#05050a", 0.9, 0.9, blur=0.2)

    # The black seconds ring.
    ring = circle(*c, DIAL_R)
    p.line(ring, "#04040a", 2.0, 0.8, blur=0.8)
    p.fill(ring, Linear(490, 360, 615, 485, [(0, "#0a0a10"), (0.6, "#08080c"), (1, "#14151f")]), grain=("blast", 0.012))
    p.line(ring, Linear(490, 350, 620, 490, [(0, "#7c8196"), (0.35, "#4b4f62"), (0.6, "#1b1c28"), (1, "#2c2f40")]), 1.0, 0.85, blur=0.25)


def paint_ring_print(p, letters):
    """The seconds ring's print, on the finished ring."""
    c = DIAL_C
    marks = []
    for s in range(60):
        if s % 15 == 0:
            marks.append(bar(c, s * 6, 62.4, 69.0, 7.0))
        elif s % 5 == 0:
            marks.append(bar(c, s * 6, 62.6, 69.0, 4.4))
        else:
            marks.append(bar(c, s * 6, 63.6, 68.2, 1.75))
    nums = []
    for s in range(0, 60, 5):
        deg = s * 6
        turn = deg if (deg <= 90 or deg >= 270) else deg + 180   # tops out, but readable across the bottom
        x, y = polar(c, 75.0, deg)
        nums.append(letters.path("60" if s == 0 else f"{s:02d}", x, y, 7.0, width=18.2, deg=turn))
    p.fill(" ".join(marks), PRINT, blur=0.12)
    text = " ".join(nums)
    p.fill(text, PRINT, blur=0.1)
    p.line(text, PRINT, 0.75, blur=0.1)


def glow(p, d, reach):
    """The backlight: brightest in the middle of the window d, warmer and darker towards its edges."""
    m = p.mask(d)
    edge = 1 - np.clip(gaussian_filter(m, reach * p.s) * 2 - 1, 0, 1)      # 1 at the edge, 0 well inside
    p.lay(m, GLOW[-1][1])
    for (t0, colour), (t1, _) in reversed(list(zip(GLOW, GLOW[1:]))):
        p.lay(m * np.clip((t1 - edge) / (t1 - t0), 0, 1), colour)


def paint_window(p, d, frame, light=1.0, lit=False):
    """An LCD behind a black frame: the frame's shadow falls on it from the upper left."""
    p.line(frame, "#34374a", 1.4, 0.55, blur=0.6)
    p.fill(frame, "#020203")
    m = p.mask(d)
    if lit:
        glow(p, d, 16)
        p.inner_shadow(d, 2.6, 2.2, 2.2, LIT_SHADE, 0.45 * light)
        p.line(d, "#ffc45a", 1.5, 0.5, blur=0.35, clip=m * p.mask(d, blur=0.2))
        p.inner_shadow(d, 0.9, 0.8, 0.6, LIT_SHADE, 0.45 * light)
        return
    p.fill(d, Linear(0, 340, 0, 620, [(0, "#bdf2dc"), (1, "#bff4df")]))
    p.inner_shadow(d, 2.6, 2.2, 2.2, "#1d3a33", 0.62 * light)
    p.line(d, "#eafff7", 1.5, 0.85, blur=0.35, clip=m * p.mask(d, blur=0.2))
    p.inner_shadow(d, 0.9, 0.8, 0.6, "#16302a", 0.5 * light)


def paint_windows(p, lit=False, ghosts=None):
    """The LCDs, unlit or with the backlight on; lit, with the faint ghosts of their segments (a path)."""
    c = DIAL_C
    ink, line = (LIT_INK, LIT_INK) if lit else (INK, "#0d1f1a")
    lcd = circle(*c, DIAL_LCD_R)
    p.fill(circle(*c, DIAL_LCD_R + 1.6), "#020203")
    if lit:
        glow(p, lcd, 20)
        p.inner_shadow(lcd, 3.6, 3.4, 2.6, LIT_SHADE, 0.6)
    else:
        p.fill(lcd, LCD)
        p.inner_shadow(lcd, 3.6, 3.4, 2.6, "#1d3a33", 0.8)
        p.line(circle(*c, DIAL_LCD_R - 0.5), "#eafff7", 1.1, 0.7, blur=0.3,
               clip=p.mask(poly([(552, 421), (640, 340), (640, 500), (490, 500)])))
    p.line(circle(*c, DIAL_RING_R), ink, 1.15, 0.92, blur=0.08)
    p.fill(" ".join(bar(c, a, DIAL_DISC_R, DIAL_LCD_R, 1.25) for a in (0, 90, 180, 270)), ink, 0.9, blur=0.08)
    p.fill(circle(*c, DIAL_DISC_R), "#261410" if lit else "#07090a")

    paint_window(p, STATUS, rpoly(grow([(650.3, 348.8, 15), (789.6, 348.8, 15), (789.6, 384.2, 15), (650.3, 384.2, 15)], STATUS_WIN, 6.2)),
                 lit=lit)
    paint_window(p, MAP, rpoly(grow([(649.2, 397.4, 16), (789.6, 397.4, 16), (789.6, 477, 16), (649.2, 477, 16)], MAP_WIN, 6.2)), 0.7,
                 lit=lit)
    paint_window(p, MAIN, rpoly([(480, 525, 16), (608, 525, 13), (640, 485, 13), (796, 485, 17), (796, 612.5, 8), (781.5, 627, 8), (497, 627, 8),
                                 (480, 610.5, 8)]), lit=lit)
    main = p.mask(MAIN)
    if lit and ghosts:
        p.fill(ghosts, LIT_INK, GHOST, clip=main)
    p.line(f"M{DIVIDER_X},491 V{TAB_LINE_Y}", line, 1.3, 0.95, clip=main, blur=0.1)
    p.line(f"M632,{TAB_LINE_Y + 0.3} L790,{TAB_LINE_Y - 0.3}", line, 1.25, 0.95, clip=main, blur=0.1)
    p.line(f"M650,{STATUS_LINE_Y} H790", line, 1.2, 0.95, clip=p.mask(STATUS), blur=0.1)


# Fixed print by the pushers: text, centre, turn, cap height, length.
SIDE_PRINT = [("ADJUST", 460.4, 432.3, -90, 8.6, 80.0), ("MODE", 464.6, 567.3, -90, 8.6, 60.5),
              ("LIGHT", 809.8, 399.6, 90, 8.7, 63.5), ("SEARCH", 809.8, 555.4, 90, 8.4, 90.0)]


def paint_face(box, scale, letters, seed=11, ghosts=None):
    """The watch twice, as Painters: unlit, and with its LCDs backlit, showing the ghosts of their segments (a path)."""
    p = Painter(box, scale, seed=seed)
    paint_case(p)
    paint_sides(p)
    paint_pushers(p)
    paint_screws(p)
    paint_bezel(p)
    p.square_on(AXIS, FLANK_EDGE, FLANK_STRETCH)
    for d in GAPS:
        p.cut(d)
        solid = (p.px[..., 3] > 0.5).astype("float32")
        p.line(d, "#15191a", 2.2, 0.9, clip=solid)
        p.line(d, "#f3f6f5", 4.6, 0.4, blur=0.8, clip=solid)
        p.line(d, "#15191a", 1.8, 0.9, clip=solid)
    paint_panel(p)
    paint_ring_print(p, letters)
    side = " ".join(letters.path(t, x, y, cap, width=w, deg=deg, tracking=1.5) for t, x, y, deg, cap, w in SIDE_PRINT)
    faces = []
    for lit in (False, True):
        face = copy.copy(p)
        face.px = p.px.copy()
        paint_windows(face, lit, ghosts)
        face.fill(side, PRINT, blur=0.1)
        face.line(side, PRINT, 0.9, blur=0.1, join="miter")
        faces.append(face)
    return faces
