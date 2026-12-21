"""A small painter for the photo-like faces (World Time and Data Bank).

Vector drawables can't blur, so they can't show soft shadows, blasted steel or the depth of an LCD.
These two faces are painted here instead, into a bitmap: shapes are traced in the reference photo's
pixels and filled with colours or gradients, optionally blurred, clipped and given a metal grain.

Requires numpy, scipy, Pillow and cairocffi as well as fontTools.
"""
import math

import cairocffi as cairo
import numpy as np
from fontTools.misc.transform import Transform
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from PIL import Image
from scipy.ndimage import gaussian_filter


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


# --- Paths ---------------------------------------------------------------------------------------

def poly(points, closed=True):
    return "M" + " L".join(f"{f(p[0])},{f(p[1])}" for p in points) + (" Z" if closed else "")


def rpoly(points, r=0.0, closed=True):
    """A polygon with rounded corners. A point may carry its own radius: (x, y, r)."""
    n = len(points)
    out = []
    for i, p in enumerate(points):
        x, y = p[0], p[1]
        rad = p[2] if len(p) > 2 else r
        if rad <= 0 or (not closed and i in (0, n - 1)):
            out.append(("L", (x, y)))
            continue
        a, b = points[i - 1], points[(i + 1) % n]
        la, lb = math.hypot(a[0] - x, a[1] - y), math.hypot(b[0] - x, b[1] - y)
        ka, kb = min(rad / la, 0.5), min(rad / lb, 0.5)
        out.append(("L", (x + (a[0] - x) * ka, y + (a[1] - y) * ka)))
        out.append(("Q", (x, y), (x + (b[0] - x) * kb, y + (b[1] - y) * kb)))
    d = []
    for i, seg in enumerate(out):
        if i == 0:
            d.append("M" + ",".join(f(v) for v in seg[1]))
        elif seg[0] == "L":
            d.append("L" + ",".join(f(v) for v in seg[1]))
        else:
            d.append("Q" + ",".join(f(v) for v in seg[1]) + " " + ",".join(f(v) for v in seg[2]))
    if closed and out[0][0] == "L" and len(out) > 1:
        d.append("Z")
    return " ".join(d)


def curve(points, closed=False):
    """A smooth curve through the points (Catmull-Rom)."""
    n = len(points)

    def at(i):
        return points[i % n] if closed else points[min(max(i, 0), n - 1)]
    d = [f"M{f(points[0][0])},{f(points[0][1])}"]
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}")
    return " ".join(d) + (" Z" if closed else "")


def rrect(l, t, r, b, rad):
    return rpoly([(l, t), (r, t), (r, b), (l, b)], rad)


def circle(cx, cy, r, ry=None):
    ry = r if ry is None else ry
    return (f"M{f(cx - r)},{f(cy)} A{f(r)},{f(ry)} 0 1,0 {f(cx + r)},{f(cy)} "
            f"A{f(r)},{f(ry)} 0 1,0 {f(cx - r)},{f(cy)} Z")


def polar(c, r, deg):
    a = math.radians(deg)
    return c[0] + r * math.sin(a), c[1] - r * math.cos(a)


def bar(c, deg, r_in, r_out, w_in, w_out=None):
    """A radial bar at deg (clockwise from 12), w_in wide at the inner end and w_out at the outer."""
    w_out = w_in if w_out is None else w_out
    a = math.radians(deg)
    ux, uy = math.sin(a), -math.cos(a)
    nx, ny = -uy / 2, ux / 2
    p0, p1 = (c[0] + ux * r_in, c[1] + uy * r_in), (c[0] + ux * r_out, c[1] + uy * r_out)
    return poly([(p0[0] + nx * w_in, p0[1] + ny * w_in), (p1[0] + nx * w_out, p1[1] + ny * w_out),
                 (p1[0] - nx * w_out, p1[1] - ny * w_out), (p0[0] - nx * w_in, p0[1] - ny * w_in)])


class Type:
    """Lettering as paths: centred on a point, at a cap height, fitted to a width measured on the photo."""

    def __init__(self, path):
        self.font = TTFont(path)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        bp = BoundsPen(self.glyphs)
        self.glyphs[self.cmap[ord("H" if ord("H") in self.cmap else "8")]].draw(bp)
        self.cap = bp.bounds[3]

    def size(self, cap):
        """The font size that gives a cap height."""
        return round(cap * self.font["head"].unitsPerEm / self.cap, 3)

    def width(self, text, cap, tracking=0.0):
        """Ink-ish width (advances) at the given cap height, unsqueezed."""
        k = cap / self.cap
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in text) * k + tracking * (len(text) - 1)

    def path(self, text, cx, cy, cap, width=None, deg=0.0, skew=0.0, tracking=0.0, squeeze=1.0):
        """Give width to fit the text to it, or squeeze to narrow the letters; tracking is in ref px."""
        if width:
            squeeze = (width - tracking * (len(text) - 1)) / self.width(text, cap)
        k = cap / self.cap
        track = tracking / k / squeeze
        names = [self.cmap[ord(c)] for c in text]
        total = sum(self.glyphs[n].width for n in names) + track * (len(names) - 1)
        pen = SVGPathPen(self.glyphs, ntos=f)
        x = 0.0
        for n in names:
            t = (Transform().translate(cx, cy).rotate(math.radians(deg)).scale(k * squeeze, -k)
                 .skew(math.atan(skew), 0).translate(x - total / 2, -self.cap / 2))
            self.glyphs[n].draw(TransformPen(pen, t))
            x += self.glyphs[n].width + track
        return pen.getCommands()


def glow(p, d, reach, stops):
    """A backlit LCD in the window d: stops run from its middle (0) to its edges (1), reach is how far in the edge goes."""
    m = p.mask(d)
    edge = 1 - np.clip(gaussian_filter(m, reach * p.s) * 2 - 1, 0, 1)      # 1 at the edge, 0 well inside
    p.lay(m, stops[-1][1])
    for (t0, colour), (t1, _) in reversed(list(zip(stops, stops[1:]))):
        p.lay(m * np.clip((t1 - edge) / (t1 - t0), 0, 1), colour)


def both_sides(left, axis):
    """A closed outline from its left half: (x, y[, r]) points from the bottom up, repeated on the right."""
    return left + [(2 * axis - x, y, *r) for x, y, *r in reversed(left)]


# --- Paints --------------------------------------------------------------------------------------

def rgb(c):
    """"#rrggbb" or "#rrggbbaa" -> four floats."""
    c = c.lstrip("#")
    v = [int(c[i:i + 2], 16) / 255 for i in range(0, len(c), 2)]
    return np.array(v + [1.0] if len(v) == 3 else v, dtype=np.float32)


class Linear:
    def __init__(self, x1, y1, x2, y2, stops):
        self.x1, self.y1, self.x2, self.y2, self.stops = x1, y1, x2, y2, stops

    def position(self, xx, yy):
        dx, dy = self.x2 - self.x1, self.y2 - self.y1
        return ((xx - self.x1) * dx + (yy - self.y1) * dy) / (dx * dx + dy * dy)

    def colours(self, xx, yy):
        t = self.position(xx, yy)
        at = [s[0] for s in self.stops]
        cols = np.array([rgb(s[1]) for s in self.stops])
        return np.stack([np.interp(t, at, cols[:, i]) for i in range(4)], axis=-1).astype(np.float32)


class Radial(Linear):
    def __init__(self, cx, cy, r, stops):
        self.cx, self.cy, self.r, self.stops = cx, cy, r, stops

    def position(self, xx, yy):
        return np.hypot(xx - self.cx, yy - self.cy) / self.r


class _CairoPen(BasePen):
    def __init__(self, ctx):
        super().__init__(None)
        self.ctx = ctx

    def _moveTo(self, p):
        self.ctx.move_to(*p)

    def _lineTo(self, p):
        self.ctx.line_to(*p)

    def _curveToOne(self, a, b, c):
        self.ctx.curve_to(*a, *b, *c)

    def _closePath(self):
        self.ctx.close_path()

    def _endPath(self):
        pass


class Painter:
    """Paints in photo pixels onto a transparent bitmap of box (x, y, w, h) at the given scale."""

    def __init__(self, box, scale, supersample=2, seed=7):
        self.box, self.ss = box, supersample
        self.s = scale * supersample
        self.out = (round(box[2] * scale), round(box[3] * scale))
        self.w, self.h = self.out[0] * supersample, self.out[1] * supersample
        self.px = np.zeros((self.h, self.w, 4), dtype=np.float32)     # premultiplied
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.xx = self.xx / self.s + box[0] + 0.5 / self.s
        self.yy = self.yy / self.s + box[1] + 0.5 / self.s
        self.rng = np.random.default_rng(seed)
        self.noise = {}

    def mask(self, d, stroke=None, blur=0.0, even_odd=False, cap="butt", join="round"):
        surface = cairo.ImageSurface(cairo.FORMAT_A8, self.w, self.h)
        ctx = cairo.Context(surface)
        ctx.scale(self.s, self.s)
        ctx.translate(-self.box[0], -self.box[1])
        parse_path(d, _CairoPen(ctx))
        if stroke:
            ctx.set_line_width(stroke)
            ctx.set_line_join(cairo.LINE_JOIN_MITER if join == "miter" else cairo.LINE_JOIN_ROUND)
            ctx.set_miter_limit(4)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND if cap == "round" else cairo.LINE_CAP_BUTT)
            ctx.stroke()
        else:
            ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if even_odd else cairo.FILL_RULE_WINDING)
            ctx.fill()
        surface.flush()
        m = np.frombuffer(surface.get_data(), np.uint8).reshape(self.h, surface.get_stride())[:, :self.w]
        m = m.astype(np.float32) / 255
        return gaussian_filter(m, blur * self.s) if blur else m

    def grain(self, kind):
        """Noise with zero mean and unit spread: "blast" (fine sparkle) or "brush" (along x or y)."""
        if kind not in self.noise:
            n = self.rng.standard_normal((self.h, self.w)).astype(np.float32)
            sigma = {"blast": (0.24, 0.24), "soft": (1.1, 1.1), "brush_x": (0.22, 9), "brush_y": (9, 0.22)}[kind]
            n = gaussian_filter(n, (sigma[0] * self.s, sigma[1] * self.s))
            self.noise[kind] = n / n.std()
        return self.noise[kind]

    def lay(self, mask, paint, op=1.0, grain=None):
        """Lays paint (a colour or gradient) through a mask array."""
        ys, xs = np.where(mask.max(axis=1) > 0)[0], np.where(mask.max(axis=0) > 0)[0]
        if not len(ys):
            return
        box = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        col = paint.colours(self.xx[box], self.yy[box]) if isinstance(paint, Linear) else \
            np.broadcast_to(rgb(paint), mask[box].shape + (4,)).copy()
        if grain:
            kind, amount = grain
            col[..., :3] = np.clip(col[..., :3] + self.grain(kind)[box][..., None] * amount, 0, 1)
        a = (mask[box] * col[..., 3] * op)[..., None]
        dst = self.px[box]
        dst[..., :3] = col[..., :3] * a + dst[..., :3] * (1 - a)
        dst[..., 3:] = a + dst[..., 3:] * (1 - a)

    def fill(self, d, paint, op=1.0, blur=0.0, clip=None, grain=None, even_odd=False):
        m = self.mask(d, blur=blur, even_odd=even_odd)
        self.lay(m if clip is None else m * clip, paint, op, grain)

    def line(self, d, paint, width, op=1.0, blur=0.0, clip=None, cap="butt", join="round"):
        m = self.mask(d, stroke=width, blur=blur, cap=cap, join=join)
        self.lay(m if clip is None else m * clip, paint, op)

    def inner_shadow(self, d, dx, dy, blur, colour, op):
        """The shadow a raised surround casts onto the recessed area d."""
        m = self.mask(d)
        inside = gaussian_filter(m, blur * self.s)
        shifted = np.roll(inside, (round(dy * self.s), round(dx * self.s)), (0, 1))
        self.lay(m * (1 - shifted), colour, op)

    def shadow(self, d, dx, dy, blur, colour="#000000", op=0.5, clip=None):
        m = np.roll(self.mask(d, blur=blur), (round(dy * self.s), round(dx * self.s)), (0, 1))
        self.lay(m if clip is None else m * clip, colour, op)

    def square_on(self, axis, edge=None, stretch=1.0, top=None):
        """Repeats the left half on the right of x = axis, so that the watch faces us dead centre.

        A photo from off centre shows less of one flank than the other. What lies left of edge is drawn
        wider by stretch, to show as much of both as a straight look does. With top, only from there down.
        """
        x = self.xx[0]
        x = np.where(x > axis, 2 * axis - x, x)
        if edge is not None:
            x = np.where(x < edge, edge - (edge - x) / stretch, x)
        col = (x - self.box[0]) * self.s - 0.5
        left = np.clip(np.floor(col).astype(int), 0, self.w - 2)
        share = np.clip(col - left, 0, 1)[None, :, None].astype(np.float32)
        row = 0 if top is None else round((top - self.box[1]) * self.s)
        part = self.px[row:]
        self.px[row:] = part[:, left] * (1 - share) + part[:, left + 1] * share

    def cut(self, d):
        """Makes the area transparent."""
        self.px *= (1 - self.mask(d))[..., None]

    def image(self):
        n = self.ss
        small = self.px.reshape(self.out[1], n, self.out[0], n, 4).mean(axis=(1, 3))
        a = small[..., 3:]
        rgb_ = np.where(a > 1e-4, small[..., :3] / np.maximum(a, 1e-4), 0)
        data = np.concatenate([rgb_, a], axis=-1)
        return Image.fromarray((np.clip(data, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
