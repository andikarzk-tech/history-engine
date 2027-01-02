"""Drawing kit for the detailed 2D style: inked shapes with real texture, folds, grime and light. Pure cairo + numpy, no AI pictures."""
import math, random
import numpy as np
import cairocffi as cairo

W, H = 1080, 1920
INK = (0.13, 0.085, 0.07)
LWK = 1.0                              # line width factor, for drawings that are scaled up

def hx(h, a=1.0):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a[:3], b[:3])) + (1.0,)
def dk(c, k): return (c[0] * k, c[1] * k, c[2] * k, c[3] if len(c) > 3 else 1)
def lt(c, t): return mix(c, (1, 1, 1), t)

# ---------- textures (numpy -> repeating pattern) ----------
def _surf(rgb, alpha):
    h, w = alpha.shape
    a = np.clip(alpha, 0, 1)[..., None]
    col = np.zeros((h, w, 3)) + np.asarray(rgb)[None, None, ::-1] if np.ndim(rgb) == 1 else rgb[..., ::-1]
    buf = (np.concatenate([col * a, a], -1) * 255).astype(np.uint8)
    b = bytearray(buf.tobytes()); s = cairo.ImageSurface.create_for_data(b, cairo.FORMAT_ARGB32, w, h, w * 4); s._keep = b
    return s

def _blur(n, k, ax):
    return sum(np.roll(n, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)

_r = np.random.default_rng(7)
def _noise(sz, kx, ky):
    n = _r.normal(0, 1, (sz, sz))
    if kx: n = _blur(n, kx, 1)
    if ky: n = _blur(n, ky, 0)
    return (n - n.mean()) / n.std()

def _two(n, k):    # dark + light specks from one noise field
    a = np.clip(np.abs(n) * k, 0, 0.6); rgb = np.where(n[..., None] > 0, 1.0, 0.0) * np.ones(3)
    return _surf(rgb, a)

SZ = 256
yy, xx = np.mgrid[0:SZ, 0:SZ]
TEX = {
    'paper': _two(_noise(SZ, 1, 1), 0.035),
    'grime': _surf((0.1, 0.07, 0.05), np.clip(_noise(SZ, 14, 14) * 0.10, 0, 0.3)),
    'wool': _two(_noise(SZ, 2, 0) * 0.6 + _noise(SZ, 0, 2) * 0.6, 0.085),
    'tweed': _two(((xx // 4 + np.where((xx // 16) % 2 == 0, yy, -yy) // 4) % 2 - 0.5) * 1.5 + _noise(SZ, 1, 1) * 0.5, 0.10),
    'wood': _two(_noise(SZ, 30, 0) * 0.8 + _noise(SZ, 60, 1) * 0.6, 0.085),
    'woodv': _two(_noise(SZ, 0, 30) * 0.8 + _noise(SZ, 1, 60) * 0.6, 0.085),
    'stone': _two(_noise(SZ, 2, 2) * 0.5 + _noise(SZ, 7, 7) * 0.7, 0.075),
    'plaster': _two(_noise(SZ, 5, 5) * 0.5 + _noise(SZ, 20, 20) * 0.8, 0.05),
    'linen': _two(((xx % 4 < 2) ^ (yy % 4 < 2)) * 1.2 - 0.6 + _noise(SZ, 2, 2) * 0.3, 0.05),
}

def tex(c, name, a=1.0, scale=1.0, rot=0.0, dx=0, dy=0):
    """Paint a texture over the current clip."""
    p = cairo.SurfacePattern(TEX[name]); p.set_extend(cairo.EXTEND_REPEAT)
    c.save(); c.translate(dx, dy); c.rotate(rot); c.scale(scale, scale); c.set_source(p); c.paint_with_alpha(a); c.restore()

# ---------- paths ----------
def poly(c, pts, close=True):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
    if close: c.close_path()

def smooth(c, pts, close=True, k=0.5):
    """Catmull-Rom through the points."""
    n = len(pts); g = (lambda i: pts[i % n]) if close else (lambda i: pts[max(0, min(n - 1, i))])
    c.move_to(*pts[0])
    for i in range(n if close else n - 1):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2); q = k / 3 * 2
        c.curve_to(p1[0] + (p2[0] - p0[0]) * q / 2, p1[1] + (p2[1] - p0[1]) * q / 2,
                   p2[0] - (p3[0] - p1[0]) * q / 2, p2[1] - (p3[1] - p1[1]) * q / 2, *p2)
    if close: c.close_path()

def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.close_path(); c.restore()

def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def lin(x0, y0, x1, y1, *stops):
    g = cairo.LinearGradient(x0, y0, x1, y1); [g.add_color_stop_rgba(o, *col) for o, col in stops]; return g
def rad(x, y, r, *stops, r0=0):
    g = cairo.RadialGradient(x, y, r0, x, y, r); [g.add_color_stop_rgba(o, *col) for o, col in stops]; return g

def shape(c, path, col, texture=None, ta=1.0, ts=1.0, trot=0.0, lw=4, shade=None, ink=INK, light=None, extra=None, ia=1.0):
    """Fill + texture + soft shadow + rim light, all clipped to the path, then the ink line.
    shade / light = (x0, y0, x1, y1, strength): gradient from nothing at 0 to full at 1."""
    c.save(); c.new_path(); path(c); c.clip()
    if isinstance(col, tuple): c.set_source_rgba(*col)
    else: c.set_source(col)
    c.paint()
    if texture: tex(c, texture, ta, ts, trot)
    for g, rgb in ((shade, (0.10, 0.05, 0.10)), (light, (1.0, 0.86, 0.62))):
        if g: c.set_source(lin(*g[:4], (0, rgb + (0,)), (1, rgb + (g[4],)))); c.paint()
    if extra: extra(c)
    c.restore()
    if lw:
        c.new_path(); path(c); c.set_source_rgba(*ink[:3], ia); c.set_line_width(lw * LWK)
        c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def line(c, pts, lw=3, col=INK, a=1.0, k=0.5, straight=False):
    c.new_path(); (poly if straight else smooth)(c, pts, False, *(() if straight else (k,)))
    c.set_source_rgba(*col[:3], a); c.set_line_width(lw * LWK); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

def taper(c, pts, lw, col=INK, a=1.0):
    """Pen stroke, thick in the middle and thin at both ends."""
    n = 18; P = sample(pts, n); L, R = [], []
    for i, (x, y) in enumerate(P):
        x0, y0 = P[max(0, i - 1)]; x1, y1 = P[min(n - 1, i + 1)]; d = math.hypot(x1 - x0, y1 - y0) or 1
        w = lw / 2 * math.sin(math.pi * (0.08 + 0.84 * i / (n - 1))); nx, ny = -(y1 - y0) / d * w, (x1 - x0) / d * w
        L.append((x + nx, y + ny)); R.append((x - nx, y - ny))
    c.new_path(); poly(c, L + R[::-1]); c.set_source_rgba(*col[:3], a); c.fill()

def sample(pts, n):
    """n points along a Catmull-Rom curve through pts."""
    out = []; m = len(pts) - 1
    for i in range(n):
        u = i / (n - 1) * m; j = min(int(u), m - 1); t = u - j
        p = [pts[max(0, min(m, j + d))] for d in (-1, 0, 1, 2)]
        out.append(tuple(0.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * t + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * t * t
                                + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * t ** 3) for k in (0, 1)))
    return out

def glow(c, x, y, r, col, a):
    c.save(); c.set_operator(cairo.OPERATOR_SCREEN); c.set_source(rad(x, y, r, (0, col[:3] + (a,)), (0.35, col[:3] + (a * 0.42,)), (1, col[:3] + (0,))))
    c.rectangle(x - r, y - r, 2 * r, 2 * r); c.fill(); c.restore()

def soft_shadow(c, x, y, rx, ry, a=0.45):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.set_source(rad(0, 0, 1, (0, (0.05, 0.02, 0.05, a)), (0.6, (0.05, 0.02, 0.05, a * 0.6)), (1, (0, 0, 0, 0))))
    c.arc(0, 0, 1, 0, 7); c.fill(); c.restore()

# ---------- building materials ----------
def bricks(c, x, y, w, h, base, seed=1, bw=58, bh=25, mortar=None, var=0.14):
    """Every brick has its own colour, chipped corners and a lit top edge."""
    rng = random.Random(seed); mortar = mortar or mix(base, (0.75, 0.68, 0.58), 0.45)
    c.save(); c.rectangle(x, y, w, h); c.clip(); c.set_source_rgba(*dk(mortar, 0.8)); c.paint()
    row = 0; yy = y
    while yy < y + h:
        xx = x - (row % 2) * bw / 2 - rng.random() * 3
        while xx < x + w:
            v = 1 + rng.uniform(-var, var); col = mix(dk(base, v), rng.choice([(0.55, 0.25, 0.16), (0.30, 0.18, 0.16), (0.72, 0.45, 0.30)]), rng.random() * 0.28)
            j = lambda: rng.uniform(-1.6, 1.6)
            q = [(xx + 2 + j(), yy + 2 + j()), (xx + bw - 2 + j(), yy + 2 + j()), (xx + bw - 2 + j(), yy + bh - 2 + j()), (xx + 2 + j(), yy + bh - 2 + j())]
            c.new_path(); poly(c, q); c.set_source_rgba(*col); c.fill()
            c.set_source_rgba(1, 0.9, 0.75, 0.16); c.set_line_width(1.6); c.move_to(*q[0]); c.line_to(*q[1]); c.stroke()
            c.set_source_rgba(0.08, 0.03, 0.05, 0.34); c.set_line_width(2); c.move_to(*q[1]); c.line_to(*q[2]); c.line_to(*q[3]); c.stroke()
            if rng.random() < 0.10: c.set_source_rgba(0.1, 0.05, 0.05, 0.35); px = xx + rng.uniform(8, bw - 8); c.move_to(px, yy + 4); c.line_to(px + j() * 3, yy + bh * .5); c.line_to(px + j() * 4, yy + bh - 4); c.set_line_width(1.3); c.stroke()
            xx += bw
        yy += bh; row += 1
    tex(c, 'stone', 0.9); tex(c, 'grime', 1.0, 2.3); c.restore()

def planks(c, x, y, w, h, base, seed=1, pw=70, vertical=True, lw=2.5):
    rng = random.Random(seed); c.save(); c.rectangle(x, y, w, h); c.clip()
    t = 0; span = w if vertical else h
    while t < span:
        q = pw * rng.uniform(0.82, 1.18); col = dk(base, rng.uniform(0.86, 1.12))
        r = (x + t, y, q, h) if vertical else (x, y + t, w, q)
        c.save(); c.rectangle(*r); c.clip(); c.set_source_rgba(*col); c.paint()
        tex(c, 'woodv' if vertical else 'wood', 1.0, 1.2, 0, rng.randint(0, 255), rng.randint(0, 255))
        for _ in range(rng.randint(0, 2)):
            kx, ky = r[0] + rng.uniform(.25, .75) * r[2], r[1] + rng.random() * r[3]
            for s in (1, .62, .3): ell(c, kx, ky, 9 * s, 13 * s); c.set_source_rgba(0.12, 0.06, 0.03, 0.35); c.set_line_width(1.6); c.stroke()
        c.set_source(lin(r[0], r[1], r[0] + (r[2] if vertical else 0), r[1] + (0 if vertical else r[3]), (0, (1, .9, .7, .16)), (.12, (1, .9, .7, 0)), (.85, (0, 0, 0, 0)), (1, (0, 0, 0, .35)))); c.paint(); c.restore()
        t += q
        c.set_source_rgba(*INK, 0.8); c.set_line_width(lw * LWK)
        if vertical: c.move_to(x + t, y); c.line_to(x + t, y + h)
        else: c.move_to(x, y + t); c.line_to(x + w, y + t)
        c.stroke()
    c.restore()

def floor_stones(c, y0, y1, base, seed=3, rows=9, n0=15, vx=W / 2, round_=0.35, gap=0.10, grout=(0.10, 0.08, 0.09), wet=0.0, widen=2.6):
    """Cobbles or flagstones in perspective towards vx."""
    rng = random.Random(seed); c.save(); c.rectangle(0, y0, W, y1 - y0); c.clip(); c.set_source_rgba(*grout, 1); c.paint()
    ys = [y0 + (y1 - y0) * (i / rows) ** 1.7 for i in range(rows + 1)]
    for r in range(rows):
        a, b = ys[r], ys[r + 1]; k = 1 + (widen - 1) * ((a + b) / 2 - y0) / (y1 - y0); w = W / n0 * k
        x = vx - w * (n0 * .75) - (r % 2) * w / 2
        while x < W + w:
            ww = w * rng.uniform(0.84, 1.14); hh = b - a; g = gap * min(ww, hh) * .5 + 1
            col = mix(dk(base, rng.uniform(.78, 1.16)), rng.choice([(.35, .36, .44), (.55, .45, .36), (.28, .24, .28)]), rng.random() * .35)
            R = round_ * min(ww, hh)
            pth = lambda c, x=x, a=a, ww=ww, hh=hh: rr(c, x + g, a + g, ww - 2 * g, hh - 2 * g, R)
            shape(c, pth, col, lw=0, shade=(0, a + hh * .35, 0, b, .55), light=(0, a + hh * .45, 0, a, .30))
            if wet and rng.random() < wet: ell(c, x + ww * .5, a + hh * .35, ww * .28, hh * .10); c.set_source_rgba(1, .86, .68, .28); c.fill()
            x += ww
    tex(c, 'stone', 1.0); tex(c, 'grime', 1.0, 2.0); c.restore()

def vignette(c, a=0.5):
    c.set_source(rad(W / 2, H * .47, H * .66, (0, (0, 0, 0, 0)), (.62, (0.03, 0.01, 0.05, 0)), (1, (0.03, 0.01, 0.05, a)))); c.paint()
