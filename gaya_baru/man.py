"""The flat-cap host as a full figure: every part is a real shape, so the camera can go anywhere."""
import sys, os, math, numpy as np
from kit import cairo
import kit
from kit import hx, mix, lt, dk, line, taper, ell, W, H
from toon import *
import arm3d
COAT = hx('#8a5f3c'); VEST = hx('#4b6044'); PANTS = hx('#6b6657'); SKIN = hx('#f0bd94'); CAP = hx('#8a8674'); SHIRT = hx('#f1e9d6'); SCARF = hx('#c9352d'); BOOT = hx('#6a4329'); HAIR = hx('#5f3724'); BRASS = hx('#e0b452'); SOLE = hx('#3a271b')
TH, SH = 123, 121
# A person is a set of choices. Everything not named is the host's.
HOST = dict(coat=COAT, vest=VEST, pants=PANTS, skin=SKIN, cap=CAP, shirt=SHIRT, scarf=SCARF, boot=BOOT, hair=HAIR, dress=hx('#56708a'), apron=hx('#efe6d2'), iris=hx('#70491f'), iris2=hx('#a8743a'), coat_tex='tweed', pants_tex='wool', dress_tex='linen', cap_tex='check', scarf_tex='dots',
    wear='coat', neck='scarf', hat='cap', hairdo='short', beard='handlebar', wide=1.0, belly=0.0, bust=0.0, waist=0.0, hips=0.0, limb=1.0, skull=1.0, jaw=1.0, cheek=0.0, nose=1.0, eyes=1.0, brow=1.0, lips=0.0, lash=0, age=0.0, freckles=0, glasses=0, rosy=1.0, apron_on=0, shawl=0, skirt_y=-262.0, flare=1.0, size=1.0, head=1.10)
def look(**k): return dict(HOST, **{a: hx(b) if isinstance(b, str) and b[:1] == '#' else b for a, b in k.items()})
def textures():
    for k in ('wool', 'tweed', 'linen', 'stone', 'wood', 'plaster', 'grime'): surf_tex(k, kit.TEX[k])
    n = 512; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s)        # cloth check of the cap
    for i in range(0, n, 64):
        for x, w, col, a in ((i, 9, '#4c4438', .42), (i + 30, 4, '#d2bd90', .40), (i + 38, 3, '#7b3c2c', .30)):
            c.set_source_rgba(*hx(col)[:3], a); c.rectangle(x, 0, w, n); c.fill(); c.rectangle(0, x, n, w); c.fill()
    surf_tex('check', s)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 256, 256); c = cairo.Context(s)
    for i in range(4):
        for j in range(4): c.set_source_rgba(1, .95, .86, .92); ell(c, 32 + 64 * i + (j % 2) * 32, 32 + 64 * j, 8, 8); c.fill()
    surf_tex('dots', s)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 256, 256); c = cairo.Context(s)
    for i in range(4): c.set_source_rgba(.20, .26, .46, .55); c.rectangle(i * 64 + 8, 0, 20, 256); c.fill(); c.set_source_rgba(1, 1, 1, .28); c.rectangle(i * 64 + 44, 0, 5, 256); c.fill()
    surf_tex('stripe', s)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 512, 512); c = cairo.Context(s)             # face paint: x = angle round the head (256 = nose), y = height
    fy = lambda y: 512 * (60 - y) / 120
    for a, y, r, al in ((-.80, -17, 46, .50), (.80, -17, 46, .50), (0, -17, 30, .36), (0, -46, 40, .20)):
        x = 256 + a / math.pi * 256; c.set_source(kit.rad(x, fy(y), r, (0, (.84, .26, .18, al)), (1, (.84, .26, .18, 0)))); ell(c, x, fy(y), r, r); c.fill()
    for a in (-.42, .42): x = 256 + a / math.pi * 256; c.set_source(kit.rad(x, fy(3), 34, (0, (.62, .30, .26, .38)), (1, (.62, .30, .26, 0)))); ell(c, x, fy(3), 34, 50); c.fill()
    c.set_source(kit.lin(0, fy(-30), 0, fy(-54), (0, (.45, .28, .22, 0)), (.5, (.45, .28, .22, .16)), (1, (.45, .28, .22, .10)))); c.rectangle(150, fy(-28), 212, 200); c.fill()
    surf_tex('face', s)
def mats(s, L=HOST, who=0):
    COAT, VEST, PANTS, SKIN, CAP, SHIRT, SCARF, BOOT, HAIR, DRESS, APRON = (L[q] for q in 'coat vest pants skin cap shirt scarf boot hair dress apron'.split()); m = lambda name, *a, **k: s.mat(f'{name}.{who}' if who else name, *a, **k)
    return dict(coat=m('coat', COAT, dk(COAT, .5), L['coat_tex'], 1, 1 / 190), coat2=m('coat2', lt(COAT, .06), dk(COAT, .5), L['coat_tex'], 1, 1 / 190), vest=m('vest', VEST, None, 'wool', 1, 1 / 200), pants=m('pants', PANTS, None, L['pants_tex'], 1, 1 / 200), skin=m('skin', SKIN, gloss=.13),
        face=m('face', SKIN, None, 'face', L['rosy'], 1 / 512, gloss=.13), nose=m('nose', mix(SKIN, (.90, .42, .30), .24), gloss=.2), lid=m('lid', mix(SKIN, (.75, .35, .28), .16), line=.5), lip=m('lip', mix(SKIN, (.8, .3, .25), .35), line=.6), cap=m('cap', CAP, dk(CAP, .5), L['cap_tex'], 1, 1 / 170, tex2='tweed'), capb=m('capb', dk(CAP, .82), None, 'tweed', 1, 1 / 200), shirt=m('shirt', SHIRT, None, 'linen', 1, 1 / 200),
        scarf=m('scarf', SCARF, None, L['scarf_tex'], 1, 1 / 62, gloss=.14), scarf2=m('scarf2', dk(SCARF, .88), None, L['scarf_tex'], 1, 1 / 62), boot=m('boot', BOOT, gloss=.20), sole=m('sole', SOLE), hair=m('hair', HAIR, dk(HAIR, .6), 'wool', 1, 1 / 200, gloss=.12), brass=m('brass', BRASS, gloss=.35, line=.7), white=m('white', (1, .985, .95), lit=.45, gloss=0, line=.95),
        iris=m('iris', L['iris'], lit=0), iris2=m('iris2', L['iris2'], lit=0), black=m('black', (.07, .04, .04), lit=0), shine=m('shine', (1, 1, 1), lit=0), mouth=m('mouth', hx('#4f1719'), lit=0), teeth=m('teeth', (1, .98, .93), lit=0), tongue=m('tongue', hx('#cc605c'), lit=0), lace=m('lace', hx('#dcc595'), line=.55), seam=m('seam', lt(COAT, .34), lit=.6, line=0), crease=m('crease', lt(PANTS, .26), lit=.7, line=0),
        dress=m('dress', DRESS, dk(DRESS, .5), L['dress_tex'], 1, 1 / 170), dress2=m('dress2', dk(DRESS, .84), dk(DRESS, .45), L['dress_tex'], 1, 1 / 170), apron=m('apron', APRON, dk(APRON, .6), 'linen', 1, 1 / 200), frill=m('frill', SHIRT, dk(SHIRT, .72), 'linen', 1, 1 / 200, line=.35), rouge=m('rouge', mix(SKIN, (.78, .20, .20), .62), gloss=.25, line=.7), brow=m('brow', dk(HAIR, .9), None, 'wool', 1, 1 / 200), wire=m('wire', hx('#c9a24a'), gloss=.5, line=.5), band=m('band', dk(CAP, .55), None, 'wool', 1, 1 / 200))
sgnpow = lambda x, p: np.sign(x) * np.abs(x) ** p
def ring(ph, hw, fr, bk, e):           # one horizontal slice: ph = angle from the front, towards his left
    c, s = np.cos(ph), np.sin(ph); k = (np.abs(c) ** e + np.abs(s) ** e) ** (-1 / e); return hw * s * k, np.where(c > 0, fr, bk) * c * k
class Loft:
    """Stack of slices; can be asked for the point at (angle, height)."""
    def __init__(L, tab, e=2.3, n=60):
        t = cr(np.array(tab, float), n); L.y, L.hw, L.fr, L.bk, L.z = t[:, 0], t[:, 1], t[:, 2], t[:, 3], t[:, 4] if t.shape[1] > 4 else 0 * t[:, 0]; L.e = e
    def at(L, ph, y, off=0.0):
        g = lambda v: np.interp(y, L.y, v); x, z = ring(np.asarray(ph, float), g(L.hw) + off, g(L.fr) + off, g(L.bk) + off, L.e); return np.stack(np.broadcast_arrays(x, np.asarray(y, float), z + g(L.z)), -1)
    def front(L, x, y, off=0.0):       # point on the front at a given x
        g = lambda v: np.interp(y, L.y, v); hw = g(L.hw) + off; return np.stack(np.broadcast_arrays(x, y, (g(L.fr) + off) * np.maximum(0, 1 - np.abs(np.asarray(x) / hw) ** L.e) ** (1 / L.e) + g(L.z)), -1)
    def n(L, ph, y): d = 1e-2; a = L.at(ph + d, y) - L.at(ph - d, y); b = L.at(ph, y + .5) - L.at(ph, y - .5); return unit(np.cross(a, b))
BODY = Loft([(-92, 69, 49, 50, -2), (-60, 65, 47, 48, -2), (-25, 60, 45, 46, -2), (10, 56, 42, 42, -1), (45, 53, 40, 39, 0), (80, 54, 41, 39, 1), (115, 58, 43, 41, 1), (145, 61, 42, 42, 0), (166, 62, 39, 41, -2), (182, 61, 35, 38, -4), (194, 54, 31, 34, -5), (206, 42, 27, 29, -6), (215, 33, 25, 26, -6), (224, 27, 24, 24, -6), (232, 24, 22, 22, -6)], 2.35, 90)
HEADL = Loft([(-54, 6, 14, 0, 6), (-52, 14, 24, 0, 4), (-47, 22, 31, 4, 2), (-36, 29, 36, 15, 0), (-22, 34, 38, 29, 0), (-6, 36.5, 37, 38, 0), (10, 37.5, 37.5, 42, 0), (25, 37, 37, 42, 0), (38, 34, 33, 39, 0), (50, 25, 24, 29, 0), (57, 11, 11, 13, 0), (59, 1, 1, 1, 0)], 2.25, 70)
BTAB, HTAB, _LO = BODY, HEADL, {}
def lofts(L):
    key = tuple(L[q] for q in ('wide', 'belly', 'bust', 'waist', 'hips', 'skull', 'jaw', 'cheek'))
    if key not in _LO:
        import copy; w, be, bu, wa, hi, sk, ja, ch = key; g = lambda y, c, d: np.exp(-((y - c) / d) ** 2); B, Hd = copy.copy(BTAB), copy.copy(HTAB); y = B.y; n = np.clip((212 - y) / 30, 0, 1); W = 1 + (w - 1) * n
        B.hw = B.hw * W - wa * g(y, 52, 42) + hi * g(y, -30, 50) + be * .45 * g(y, 20, 60); B.fr = B.fr * (1 + (w - 1) * .7 * n) + be * g(y, 28, 62) + bu * g(y, 132, 27) - wa * .5 * g(y, 52, 42); B.bk = B.bk * (1 + (w - 1) * .7 * n) + hi * .7 * g(y, -30, 45) + be * .2 * g(y, 20, 60)
        y = Hd.y; lo = np.clip((-4 - y) / 24, 0, 1); q = sk * (1 + (ja - 1) * lo); Hd.hw = Hd.hw * q + ch * g(y, -22, 17); Hd.fr = Hd.fr * (1 + (ja - 1) * .25 * lo) + ch * .25 * g(y, -22, 17); _LO[key] = (B, Hd)
    return _LO[key]
def mark(s, ret, u, th, du=0.0, w=3.0, n=10):
    """Crease on a sleeve or trouser leg: u = place along it (0..1), th = (from, to) angle round it."""
    C, A, B, R = ret; a = np.linspace(th[0], th[1], n); q = (u + du * np.linspace(0, 1, n)) * (len(C) - 1); i = np.clip(q.astype(int), 0, len(C) - 2); t = (q - i)[:, None]; g = lambda X: X[i] * (1 - t) + X[i + 1] * t
    D = g(A) * np.cos(a)[:, None] * g(R)[:, 1:2] + g(B) * np.sin(a)[:, None] * g(R)[:, 0:1]; s.ink(g(C) + D, w, unit(D), n=n * 2)
def along(s, ret, th, u0, u1, w, mat=None, n=14):
    C, A, B, R = ret; i = np.linspace(u0 * (len(C) - 1), u1 * (len(C) - 1), n).astype(int); D = A[i] * math.cos(th) * R[i, 1:2] + B[i] * math.sin(th) * R[i, 0:1]; s.ink(C[i] + D, w, unit(D), mat=mat, n=n, taper=mat is None)
def soft(a, m, b, r=.30): f = lambda p, q, t: p + (q - p) * t; return [a, f(a, m, .5), f(m, a, r), f(f(m, a, r * .42), f(m, b, r * .42), .5), f(m, b, r), f(m, b, .62), b]

def head(s, m, face, G, L=HOST):
    HEADL = lofts(L)[1]; old, es = L['age'], L['eyes']
    e = face; g = G << 8; ph = np.linspace(0, 2 * math.pi, 61)[:-1]; ys = np.concatenate([[-54], np.linspace(-53, 56, 34), [59]])
    P = np.stack([HEADL.at(ph - math.pi, y) for y in ys]); U = np.stack([np.tile(np.linspace(0, 512, 61), (len(ys), 1)), np.tile((512 * (60 - ys) / 120)[:, None], (1, 61))], -1); s.grid(P, m['face'], g | 1, U=U, wrap=True, flip=False)
    # nose
    ns = L['nose']; s.push(np.eye(3) * ns, V(0, -4, 35) * (1 - ns)); s.tube([(0, 10, 30), (0, 0, 37), (0, -8, 45), (0, -14.5, 48), (0, -19, 41)], [(3.5, 3), (5, 5), (7.8, 7.6), (9.4, 8.4), (6, 5)], m['nose'], g | 2, n=18, rn=18, round_=(True, True)); [s.ball((q * 7.2, -16, 41.5), (5.2, 4.8, 6), m['nose'], g | 2) for q in (-1, 1)]
    for q in (-1, 1): s.ink([(q * 10.5, -11, 42), (q * 13, -16, 41), (q * 10.5, -20.5, 41)], 2.2, (q * .5, 0, .86), lift=1)
    s.pop()
    # eyes: white ball, iris looking somewhere, lid that closes, brow
    gx, gy = e.get('eye', (0, 0)); sq, br = e.get('squint', 0), e.get('brow', .3)
    vw = 0.0                           # drawn-cartoon rule: seen from the side, the near eye turns a little towards the viewer so its pupil stays visible
    if s.eye is not None: Rw, tw = s.xf[-1]; e_ = Rw.T @ (np.asarray(s.eye, float) - tw); vw = math.atan2(e_[0], e_[2])
    def splay(q): k = min(1, max(0, (q * vw - .55) / .85)); return .16 + .62 * k * k * (3 - 2 * k) * (1 - .6 * min(1, abs(gx)))
    for q in (-1, 1):
        c = V(q * 15.0, 2.5, 29.6); r = V(10.4, 11.2, 10.4) * es; s.ball(c, r, m['white'], g | (4 + (q > 0)), n=26)
        d = unit(V(gx * .55 + q * splay(q), gy * -.45, 1)); ax = unit(np.cross(V(0, 1, 0), d)); R = Rm(ax, math.acos(np.clip(d[1], -1, 1))) if abs(d[1]) < .999 else np.eye(3)
        for rad_, mt, k in ((.70, 'black', .15), (.62, 'iris', .3), (.44, 'iris2', .4), (.36, 'black', .55)): s.ball(c, r + k, m[mt], g | 4, R=R, n=26, lat=(0, rad_), decal=True)
        d2 = unit(d + V(-.20, .22, 0)); R2 = Rm(unit(np.cross(V(0, 1, 0), d2)), math.acos(d2[1])); s.ball(c, r + .8, m['shine'], g | 4, R=R2, n=14, lat=(0, .18), decal=True)
        a = math.radians(-41 + 97 * sq); s.ball(c, r + V(1.3, 1.1, 1.3), m['skin'], g | (6 + (q > 0)), R=Rm((1, 0, 0), a) @ Rm((0, 0, 1), -q * .10), n=28, lat=(0, math.pi / 2))
        a = math.radians(24 + 2 * e.get('smile', 0)); s.ball(c, r + V(.9, .5, .7), m['lid'], g | (8 + (q > 0)), R=Rm((1, 0, 0), a) @ Rm((1, 0, 0), math.pi), n=28, lat=(0, math.pi / 2 - .22))
        b = 2.2 * br; s.tube([(q * 5.5, 17.5 + b * 1.5, 37.5), (q * 12, 21 + b * 1.6, 39), (q * 20, 20.5 + b, 36.5), (q * 28.5, 14 + .2 * b, 29)], [v * L['brow'] for v in (2.6, 3.7, 3.4, 1.3)], m['hair' if L is HOST else 'brow'], g | 10, n=10, rn=12, round_=(True, True))
        # ear, sideburn
        s.ball((q * 38.5, -1, -3), (4.6, 12.5, 8.4), m['skin'], g | 12, R=Rm((0, 1, 0), q * .30)); 
        if L['lash']: [s.ink([c + V(q * 6, 9.5 * es - j * 2.4, 8.2 * es), c + V(q * (10.5 + j), 9.4 * es - j * 3, 6.2 * es), c + V(q * (15.5 + j), 11.5 * es - j * 3.6, 2.5 * es)], 2.6, (q * .5, .3, .8), lift=1.6) for j in (0, 1)]
        if L['glasses']: a_ = np.linspace(0, 2 * math.pi, 25); s.tube([(c[0] + 12.6 * math.cos(v), c[1] - 1 + 12.0 * math.sin(v), 44.5 - q * 2.2 * math.cos(v) * 1.2) for v in a_], [1.1] * 25, m['wire'], g | 21, n=6, rn=40); s.tube([(c[0] + q * 12.6, 3, 42), (q * 38, 4, 22), (q * 41, 4, -4)], [1.0] * 3, m['wire'], g | 21, n=6, rn=10)
        if old: s.ink([c + V(-q * 7, -13, 9), c + V(0, -16, 9), c + V(q * 9, -13, 6)], 1.9 * old, (0, 0, 1), lift=1.2); [s.ink(HEADL.at(q * np.array([.86, .98, 1.12]), np.array([4 - 4 * j, 4.5 - 6.5 * j, 7 - 9 * j]), .4), 1.6 * old, HEADL.n(q * .98, 0.), lift=.6) for j in (-1, 0, 1)]; s.ink(HEADL.at(q * np.array([.34, .44, .50]), np.array([-20., -28, -37]), .4), 2.3 * old, HEADL.n(q * .44, -28.), lift=.8)
        if L['freckles']: [s.ball(HEADL.at(q * a_, y_, .2), 1.5, m['lip'], g | 1, n=8, decal=True) for a_, y_ in ((.36, -14), (.48, -10), (.50, -18), (.62, -13), (.42, -21), (.64, -20))]
        s.ink([(q * 43.5, 7, -7), (q * 44, 5, 0), (q * 43.6, -3, 1), (q * 43.4, -8, -4)], 2.2, (q, 0, .1), lift=.8)
    # mouth, moustache
    mo, sm = e.get('mouth', 0), e.get('smile', .3); my = -36.5; patch = lambda cx, cy, rx, ry, mt, off: s.grid(np.stack([HEADL.front(cx + rx * k * np.cos(th), cy + ry * k * np.sin(th), off) for k in np.linspace(0.01, 1, 5)]), m[mt], g | 1, decal=True, wrap=False)
    th = np.linspace(0, 2 * math.pi, 28)
    if mo > .05:
        ry = 2.5 + 8.5 * mo; rx = 12 - 2 * mo; my -= 2.5 * mo; patch(0, my, rx + 1.9, ry + 1.9, 'black', .25); patch(0, my, rx, ry, 'mouth', .45); patch(0, my + ry * .55, rx * .78, ry * .34, 'teeth', .6); patch(0, my - ry * .5, rx * .62, ry * .40, 'tongue', .6)
    else: x = np.linspace(-14, 14, 9); s.ink(HEADL.front(x, my - 2 + .016 * sm * x * x * 1.2, .3), 3.2, (0, 0, 1))
    if old: [s.ink(HEADL.front(np.linspace(-17 + 3 * j, 17 - 3 * j, 9), 30.0 + 4.6 * j + 1.2 * np.cos(np.linspace(-3, 3, 9)), .3), 1.7 * old, (0, .2, .95)) for j in (0, 1)]
    if L['lips'] and mo <= .05: x = np.linspace(-10, 10, 9); [s.grid(np.stack([HEADL.front(x, my - 2 + .016 * sm * x * x * 1.2 + k_ * h_ * (1 - (x / 10.4) ** 2) ** .8 * L['lips'], .9 * math.sin(math.pi * k_) + .25) for k_ in np.linspace(0, 1, 5)]), m['rouge'], g | 1, decal=True, flip=h_ < 0) for h_ in (3.6, -4.6)]; s.ink(HEADL.front(x * 1.15, my - 2 + .016 * sm * x * x * 1.2, 1.3), 2.3, (0, 0, 1))
    s.ink(HEADL.front(np.linspace(-7, 7, 7), np.full(7, -47.0) + 1.2 * mo * -1, .3), 2.0, (0, -.3, .95))
    bd = L['beard']
    if bd == 'full':
        yb = np.linspace(-62, -19, 14); rows = []
        for y_ in yb: a_ = np.linspace(-1.42, 1.42, 40); cut = .0; p_ = HEADL.at(a_, max(y_, -53.), 0) ; k_ = np.clip((-19 - y_) / 22, 0, 1); rows.append(p_ * V(1 - .30 * np.clip((-50 - y_) / 12, 0, 1), 1, 1) + V(0, min(0, y_ + 53), 0) + unit(p_ * V(1, 0, 1)) * (2.2 + 6.5 * k_ + .9 * np.sin(a_ * 15 + y_ * .05))[:, None])
        s.grid(np.stack(rows[:8]), m['hair'], g | 22); [s.grid(np.stack([r_[q_] for r_ in rows[7:]]), m['hair'], g | 22) for q_ in (slice(0, 15), slice(25, 40))]
        for a_ in np.linspace(-1.1, 1.1, 9): s.ink(HEADL.at(a_ * np.ones(3), np.array([-37., -45, -52]), 10.5), 1.8, HEADL.n(a_, -44.), lift=.8)
    if bd == 'mutton': [s.tube([(q * 37, 2, 4), (q * 37, -14, 9), (q * 33, -28, 15), (q * 27, -36, 20)], [(5, 8), (7, 11), (7.5, 11), (3, 5)], m['hair'], g | 22, n=14, rn=16, round_=(True, True)) for q in (-1, 1)]
    if bd == 'walrus': [s.tube([(0, -23.5, 42), (q * 9, -26, 43.5), (q * 17, -33, 39.5), (q * 21, -42, 33)], [(5, 5), (6, 7), (6, 6.4), (2, 2)], m['hair'], g | (14 + (q > 0)), n=14, rn=18, round_=(True, True)) for q in (-1, 1)]
    for q in (-1, 1) if bd in ('handlebar', 'full') else (): s.tube([(q * .5, -24, 42.5), (q * 8, -25, 43.5), (q * 17, -29, 39), (q * 25, -33.5, 31), (q * 31, -31.5, 24.5)], [(4, 4.4), (4.8, 5.8), (4.4, 5.2), (3, 3.2), (.8, .8)], m['hair'], g | (14 + (q > 0)), n=14, rn=20, round_=(True, True))
    for q in (-1, 1) if bd in ('handlebar', 'full', 'walrus') else ():
        for a_, b_ in ((-22, -28), (-25, -32)): s.ink([(q * 4, a_ - 1, 48), (q * 12, (a_ + b_) / 2, 47), (q * 21, b_ - 1, 39)], 1.6, (q * .25, .1, .95), lift=1.2)
    # hair shell: back and sides, with sideburns in front of the ears
    hd, hat = L['hairdo'], L['hat']; fem = hd in ('bun', 'braids', 'curls'); yh = np.linspace(-37 + 12 * (hd == 'bun'), 34, 22); p0 = np.interp(yh, [-37, -30, -24, -20, 4, 34], [2.35, 2.05, 1.9, 1.62, 1.30, 1.10] if fem else [2.35, 2.05, 1.62, 1.28, 1.26, 1.22]); k = np.linspace(0, 1, 40)[None]; PH = p0[:, None] + (2 * math.pi - 2 * p0[:, None]) * k
    off = 2.6 + 1.0 * np.sin(PH * 9) ** 2 * np.clip((26 - yh) / 20, 0, 1)[:, None]; s.grid(np.stack([HEADL.at(PH[i], yh[i], off[i]) for i in range(len(yh))]), m['hair'], g | 16)
    for a in np.linspace(2.3, 3.98, 8): s.ink(np.stack([HEADL.at(a + .05 * math.sin(a * 5) + .02 * j, y, 3.9) for j, y in enumerate((16, -4, -20, -34) if hd != 'bun' else (16, 2, -12, -23))]), 1.7, HEADL.n(a, 0.0), lift=.8)
    if hat == 'none' or hd in ('bun', 'braids', 'curls'): crown(s, m, HEADL, g, hd, hat != 'none')
    hats(s, m, HEADL, g, L, e) if hat != 'cap' else cap_(s, m, g)
def cap_(s, m, g):
    # cap: soft crown pulled forward, peak, button
    s.push(Rm((1, 0, 0), -.02), (0, 6.5, 0)); CR = Loft([(20, 39.5, 40, 44, 0), (26, 42, 42, 47, 0), (36, 50, 48, 54, 0), (46, 52, 50, 53, 1), (56, 46, 46, 45, 3), (64, 33, 35, 31, 5), (69, 17, 19, 16, 6), (70.5, 2, 2, 2, 6)], 2.1, 60)
    yc = np.linspace(20, 70.5, 26); pc = np.linspace(-math.pi, math.pi, 57)[:-1]; puck = lambda y: 1.3 * np.cos(8 * pc) * math.sin(math.pi * min(1, (y - 20) / 46)); s.grid(np.stack([CR.at(pc, y, puck(y)) for y in yc]), m['cap'], g | 18, wrap=True)
    for i in range(8): a = math.pi / 8 + i * math.pi / 4; yy = np.linspace(28, 69, 12); s.ink(CR.at(a, yy, 0), 2.0, unit(CR.at(a, yy, 3) - CR.at(a, yy, 0) + V(0, .8, 0) * ((yy - 28) / 41)[:, None]), n=24, lift=1.5)
    s.ball((0, 71, 6), (6, 3.6, 6), m['capb'], g | 19); aa = np.linspace(-1.28, 1.28, 30); th2 = np.linspace(0, 2 * math.pi, 15)[:-1]; rows = []
    for a in aa: q = a / 1.28; ex = 27 * max(0, 1 - q * q) ** .55; i0 = CR.at(a, 23.0, -3.5); o0 = V(i0[0] + ex * math.sin(a) * .55, 24 - 11.5 * (ex / 27) ** 1.3, i0[2] + ex * (.35 + .65 * math.cos(a))); mid = (i0 + o0) / 2 + V(0, 2.2 * ex / 27, 0); h = (o0 - i0) / 2; rows.append(mid + np.outer(np.cos(th2), h) + np.outer(np.sin(th2), V(0, 2.0, 0)) + np.outer(np.sin(th2) ** 2 * 1.0, V(0, 1.2 * ex / 27, 0)))
    s.grid(np.stack(rows), m['capb'], g | 20, wrap=True, flip=True); s.pop()
def crown(s, m, HEADL, g, hd, under=False):
    if hd == 'bald': return
    fem = hd in ('bun', 'braids', 'curls'); y = np.linspace(28, 58.8, 16); p0 = np.interp(y, [26, 31, 36, 41, 44], [1.12, .80, .50, .20, .0]); k = np.linspace(0, 1, 46)[None]; PH = p0[:, None] + (2 * math.pi - 2 * p0[:, None]) * k; o_ = lambda y_: 3.0 + 3.4 * np.sin(np.clip((y_ - 28) / 31, 0, 1) * math.pi * .5)
    if under: o_ = lambda y_: 2.2
    G = np.stack([HEADL.at(PH[i], y[i], o_(y[i])) for i in range(16)]); G[:, :, 1] += (np.linspace(0, 5, 16)[:, None]) * (not under); s.grid(G[:7 if under else 16], m['hair'], g | 16)
    f = HEADL.at(np.linspace(-1.12, 1.12, 21), 26 + 17 * np.cos(np.linspace(-1.12, 1.12, 21) * 1.4) ** 2, 1.5)
    s.tube(f, [(3.2, 3.6)] * 21, m['hair'], g | 16, n=10, rn=40, round_=(True, True))
    for a in np.linspace(-1.3, 1.3, 7) if not under else (): s.ink(np.stack([HEADL.at(a * (1 - .15 * j), y_, o_(y_)) + V(0, (y_ - 28) / 6, 0) for j, y_ in enumerate((36, 44, 51, 56))]), 1.8, unit(HEADL.at(a, 48., 6) * V(1, 1, 1)), lift=1.0)
    if hd == 'bun': by = 4 if under else 26; s.ball((0, by, -50), (19, 18, 16), m['hair'], g | 23, n=22); [s.ink([V(0, by, -50) + V(q * 4, 16, -3), V(0, by, -50) + V(q * 10, 6, -12), V(0, by, -50) + V(q * 5, -12, -10)], 2.0, (0, 0, -1), lift=1.4) for q in (-1, 1)]
    if hd == 'braids':
        for q in (-1, 1):
            P = cr([(q * 38, -14, -10), (q * 43, -34, -4), (q * 42, -56, 8), (q * 40, -80, 14)], 7); [s.ball(p, (9.4 - .5 * i, 8.6, 9 - .5 * i), m['hair'], g | (24 + i % 2), n=14) for i, p in enumerate(P)]; s.ball(P[-1] + V(0, -8, 0), (7, 4, 7), m['scarf'], g | 26, n=12); s.ball(P[-1] + V(0, -16, 1), (6, 9, 6), m['hair'], g | 24, n=12)
    if hd == 'curls': [s.ball(HEADL.at(a, y_, 5), 9.5, m['hair'], g | (24 + i % 2), n=12) for i, (a, y_) in enumerate([(a, y_) for y_ in (-34, -18, 0) for a in np.linspace(1.5 + (y_ == -18) * .15, 2 * math.pi - 1.5 - (y_ == -18) * .15, 9)])]
def brim(s, CR, y, mat, iid, out, curl=(0, 0), thick=1.8, drop=0.0):
    """Hat brim: a closed ring; curl = how far the sides and the front turn up or down."""
    a = np.linspace(0, 2 * math.pi, 49)[:-1]; i0 = CR.at(a, y, -2.5); u_ = unit(i0 * V(1, 0, 1)); w = lambda k: i0 + u_ * (out * k)[..., None] if np.ndim(k) else i0 + u_ * out * k; lift = lambda k: (curl[0] * np.sin(a) ** 2 + curl[1] * np.cos(a) ** 2 - drop) * k * k
    rows = [w(k) + V(0, 1, 0) * (lift(k) + d)[:, None] for k, d in ((0, thick), (.35, thick), (.7, thick), (1, thick * .8), (1.03, 0), (1, -thick * .8), (.7, -thick), (.35, -thick), (0, -thick))]; s.grid(np.stack(rows), mat, iid, wrap=True, flip=True)
def hats(s, m, HEADL, g, L, e):
    hat = L['hat']; a = np.linspace(-math.pi, math.pi, 57)[:-1]
    if hat == 'none': return
    s.push(Rm((1, 0, 0), -.03), (0, 6.5, 0)); full = lambda CR, mt, y0, y1, n=22: s.grid(np.stack([CR.at(a, y) for y in np.linspace(y0, y1, n)]), m[mt], g | 18, wrap=True)
    if hat == 'bowler': CR = Loft([(17, 40, 41, 45, 0), (26, 41, 42, 46, 0), (40, 41, 41, 45, 0), (54, 37, 37, 41, 0), (64, 27, 27, 31, 0), (70, 13, 13, 16, 0), (72, 1, 1, 1, 0)], 2.05, 60); full(CR, 'cap', 18, 72); s.grid(np.stack([CR.at(a, y, .9) for y in (19, 23, 28, 31)]), m['band'], g | 19, wrap=True); brim(s, CR, 19, m['cap'], g | 20, 17, (9, -2))
    if hat == 'top': CR = Loft([(17, 39, 40, 44, 0), (40, 37, 38, 42, 0), (70, 37.5, 38.5, 42.5, 0), (100, 41, 42, 46, 0)], 2.05, 60); full(CR, 'cap', 18, 100, 16); s.grid(np.stack([CR.at(a, 100, -q) + V(0, h, 0) for q, h in ((0, 0), (1.5, 1.2), (12, .6), (41, 0))]), m['cap'], g | 21, wrap=True); s.grid(np.stack([CR.at(a, y, .9) for y in (19, 24, 31, 35)]), m['band'], g | 19, wrap=True); brim(s, CR, 19, m['cap'], g | 20, 17, (9, -2))
    if hat == 'straw':
        CR = Loft([(17, 40, 41, 45, 0), (40, 39, 40, 44, 0), (50, 36, 37, 41, 0), (55, 22, 22, 26, 0), (56, 1, 1, 1, 0)], 2.05, 60); full(CR, 'cap', 18, 56); s.grid(np.stack([CR.at(a, y, .9) for y in (19, 24, 30, 34)]), m['scarf'], g | 19, wrap=True); brim(s, CR, 19, m['cap'], g | 20, 30, (-2, 2))
        for i, (x, y, z) in enumerate(((34, 36, 24), (42, 32, 12), (28, 42, 34), (38, 44, 18))): [s.ball((x + 6 * math.cos(b), y + 5 * math.sin(b), z + 3), 4.6, m['rouge' if i % 2 else 'apron'], g | (22 + i), n=10) for b in np.linspace(0, 5.03, 5)]; s.ball((x, y, z + 7), 3.2, m['brass'], g | 27, n=10)
    if hat == 'bonnet':                # mob cap: puffed crown, gathered band, frill round the face
        CR = Loft([(8, 41, 42, 47, -1), (20, 43, 44, 50, -1), (34, 51, 47, 57, -2), (50, 49, 45, 54, -3), (64, 34, 32, 38, -4), (72, 12, 12, 14, -4), (73, 1, 1, 1, -4)], 2.1, 60); s.grid(np.stack([CR.at(a, y, 1.6 * np.cos(13 * a) * math.sin(math.pi * min(1, (y - 8) / 60))) for y in np.linspace(14, 73, 24)]), m['apron'], g | 18, wrap=True)
        for i in range(13): b = (i + .5) * 2 * math.pi / 13; yy = np.linspace(18, 40, 7); s.ink(CR.at(b, yy, 0), 1.9, unit(CR.at(b, yy, 0) * V(1, 0, 1)), lift=1.2)
        s.grid(np.stack([CR.at(a, y, 1.6) for y in (15, 18, 21)]), m['scarf'], g | 19, wrap=True); rows = []
        for k in np.linspace(0, 1, 6): w = 2.2 * k * np.cos(13 * a); rows.append(CR.at(a, 14, 1 + 9 * k + w) + V(0, 1, 0) * (-3 * k + 1.6 * k * np.sin(13 * a) + 6 * k * np.cos(a) ** 2 * (np.cos(a) > 0))[:, None])
        s.grid(np.stack(rows), m['frill'], g | 20, wrap=True, flip=True)
    if hat == 'nightcap':
        CR = Loft([(14, 41, 42, 47, 0), (24, 43, 44, 49, 0), (36, 40, 41, 46, 0)], 2.1, 40); sw = e.get('swing', 0); s.tube([(0, 24, -1), (0, 44, -2), (3, 62, -6), (16, 78, -13), (36, 78, -18), (52, 58, -18), (58 + 10 * sw, 32, -14)], [(40, 44), (38, 41), (29, 31), (19, 20), (13, 13), (9, 9), (6, 6)], m['cap'], g | 18, n=32, rn=44, round_=(False, True)); s.grid(np.stack([CR.at(a, y, o) for y, o in ((15, -1), (16, 3), (24, 4.5), (33, 3), (35, -1.5))]), m['shirt'], g | 19, wrap=True); s.ball((59 + 12 * sw, 20, -13), 12, m['shirt'], g | 20, n=18)
        for b in np.linspace(-1.2, 1.2, 4): s.ink(CR.at(b + np.array([0, .10, .16]), np.array([18., 24, 31]), 5), 1.7, unit(CR.at(b, 24., 0) * V(1, 0, 1)), lift=1.0)
    s.pop()
    if hat == 'kerchief':              # knotted under the chin
        y = np.linspace(-50, 62, 34); p0 = np.interp(y, [-50, -36, -10, 20, 34, 42, 48], [.55, 1.05, 1.22, 1.0, .72, .35, 0]); k = np.linspace(0, 1, 50)[None]; PH = p0[:, None] + (2 * math.pi - 2 * p0[:, None]) * k; s.grid(np.stack([HEADL.at(PH[i], min(y[i], 58.5), 8 - 2 * abs(y[i]) / 60) + V(0, max(0, y[i] - 52) * .9, -np.clip(-y[i], 0, 40) * .1) for i in range(34)]), m['scarf'], g | 18); E = np.stack([HEADL.at(p0[i], min(y[i], 50.), 7) for i in range(0, 31, 2)]); [s.tube(E * V(q, 1, 1), [2.6] * len(E), m['scarf2'], g | 19, n=8, rn=40) for q in (1, -1)]
        s.ball((0, -56, 27), (8, 6.5, 6), m['scarf2'], g | 20, n=14); [s.tube([(q * 2, -57, 29), (q * 10, -68, 32), (q * 15, -80, 30)], [(4, 3), (7.5, 2.6), (2, 1.5)], m['scarf'], g | 21, n=12, rn=12, round_=(False, True)) for q in (-1, 1)]

def boot(s, m, F, toe, hu, ti, iid):
    a = math.radians(toe); hu, ti = math.radians(hu), math.radians(ti); d = V(math.sin(a), 0, math.cos(a)); l = V(math.cos(a), 0, -math.sin(a)); BALL, HEEL = 46, -28
    def P(q):                          # (along, side, up) -> world, with the foot rolling over the ball or the heel
        f, w, h = q[..., 0].copy(), q[..., 1], q[..., 2].copy()
        if hu: r = f - BALL; b = r < 0; k = np.where(b, hu, 0); f, h = BALL + r * np.cos(k) + h * np.sin(k), h * np.cos(k) - r * np.sin(k)
        if ti: p = BALL if ti > 0 else HEEL; r = f - p; f, h = p + r * math.cos(ti) + h * math.sin(ti), h * math.cos(ti) - r * math.sin(ti)
        return np.asarray(F) + f[..., None] * d + w[..., None] * l + h[..., None] * V(0, 1, 0)
    t = cr([(-34, 8, 14, 20), (-31, 15, 30, 20), (-20, 18.5, 46, 0), (-4, 18.5, 50, 0), (12, 18.5, 47, 0), (28, 20, 40, 0), (44, 22.5, 34, 0), (58, 22, 30, 0), (70, 17.5, 25, 0), (78, 10, 17, 0), (80.5, 3, 11, 0)], 40); th = np.linspace(0, 2 * math.pi, 27)[:-1]
    cs, sn = np.cos(th), np.sin(th); G = np.stack([np.stack([np.full(26, f), w * sgnpow(cs, .8), np.where(sn > 0, 8 + (h - 8) * np.abs(sn) ** .75, 8 - 2 * np.abs(sn))], -1) for f, w, h, _ in t]); s.grid(P(G), m['boot'], iid | 1, wrap=True, caps=(True, True), flip=False)
    o = cr([(-37, 0), (-34, 11), (-20, 18), (0, 18), (18, 18.5), (40, 25), (60, 24), (77, 14), (84, 0), (77, -14), (60, -24), (40, -25), (18, -18.5), (0, -18), (-20, -18), (-34, -11), (-37, 0)], 49)[:-1]; G = np.stack([np.c_[o * k, np.full(len(o), h)] for h, k in ((0, .97), (4, 1), (9.5, 1.0), (10, .93))]); s.grid(P(G), m['sole'], iid | 2, wrap=True, caps=(True, True), flip=True)
    hl = np.stack([P(np.array([(-10.0, w, h)]))[0] for w, h in ((-19, 9), (-19, 1))]); q = lambda *x: P(np.array(x, float)); N = lambda *x: unit(q(x)[0] - q((0, 0, 0))[0])
    s.ink(q((50, -22.4, 12), (48, -18, 26), (47, -8, 33.5), (47, 0, 34.5), (47, 8, 33.5), (48, 18, 26), (50, 22.4, 12)), 2.4, np.stack([N(0, k, h) for k, h in ((-1, 0), (-.7, .7), (-.2, 1), (0, 1), (.2, 1), (.7, .7), (1, 0))]), lift=1.0)
    for i in range(5): f, h = 38 - i * 8.0, 38.2 + i * 3.0; s.tube(q((f, -9, h - 1.0), (f - 1, 0, h + 1.4), (f - 2, 9, h - 1.0)), [1.7] * 3, m['lace'], iid | 3, n=6, rn=6)
    f, h = arm3d_roll(0, 48, hu, ti); return np.asarray(F) + d * f + V(0, h, 0)
def arm3d_roll(f, h, hu, ro):
    if f < 46 and hu: r = f - 46; f, h = 46 + r * math.cos(hu) + h * math.sin(hu), h * math.cos(hu) - r * math.sin(hu)
    if ro: p = 46 if ro > 0 else -28; r = f - p; f, h = p + r * math.cos(ro) + h * math.sin(ro), h * math.cos(ro) - r * math.sin(ro)
    return f, h

def hand(s, m, o, A, side, iid):
    f, t, n, cu, ix = A['f'], A['t'], A['n'], A['cu'], A['ix']; K = 1.27; at = lambda a, b, d=0: o + (a * f + b * t + d * n) * K
    s.tube([at(-9, 0), at(2, 0), at(12, 0), at(22, .5), at(29, .5)], [(9, 8), (10.8, 8), (14.8, 7.8), (16, 7.4), (14.2, 6.3)], m['skin'], iid | 1, n=18, rn=14, up=n, round_=(False, True), sq=2.5)
    for i, (b, L) in enumerate(((10, 23), (3.6, 26), (-3, 24), (-9.2, 18.5))):
        p = at(24 - abs(i - 1) * 1.1, b); pts = [at(17, b * .9), p]; ang = 0; q = ix if i == 0 else cu; sp = (1.5 - i) * .085 * (1 - q)
        for sl, cl in ((.44, 1.45), (.31, 1.6), (.25, 1.0)): ang += q * cl; d = unit((f + t * sp) * math.cos(ang) + n * math.sin(ang)); pts.append(pts[-1] + d * L * sl * K)
        r = 5.9 - (i == 3) * .8; s.tube(pts, [r, r, r, r * .95, r * .82], m['skin'], iid | (2 + i), n=12, rn=18, up=n, round_=(False, True))
    th = [at(5, 7, 2), at(14, 15 - 4 * cu, 4 + 5 * cu), at(24 - 3 * cu, 18.5 - 13 * cu, 7 + 7 * cu), at(32 - 6 * cu, 19.5 - 20 * cu, 7 + 8 * cu)]; s.tube(th, [7, 7, 6.2, 5.2], m['skin'], iid | 6, n=12, rn=16, up=n, round_=(True, True))

HK = 1.27                              # hand scale
def reach_arm(G, o, RA, sd):
    """Arm that goes to a place. G: at = the point to hold (or the middle of the palm), axis = the rod it holds, thumb end first;
    or f / n = where fingers and palm point; cu, ix = curl; hint = where the elbow should go (trunk frame)."""
    P = np.asarray(G['at'], float); U, F = arm3d.UP_L, arm3d.FO_L; cu, ix = G.get('cu', .80), G.get('ix', .74); hint = RA @ V(*[a * b for a, b in zip((sd, 1, 1), G.get('hint', (.55, -1, -.30)))]); wr = P.copy(); f = None
    for _ in range(6):
        v = wr - o; D = min(np.linalg.norm(v), U + F - 1.5); u = unit(v); q = (U * U - F * F + D * D) / (2 * D); h = math.sqrt(max(0, U * U - q * q)); pv = unit(hint - u * (hint @ u)); el = o + u * q + pv * h; w2 = o + u * D; fo = unit(w2 - el)
        if 'axis' in G: t = unit(np.asarray(G['axis'], float)); f = unit(fo - t * (fo @ t) + 1e-6); n = np.cross(t, f) * (-sd); wr = P - (f * G.get('a', 17) + n * G.get('d', 11)) * HK
        else: f = unit(np.asarray(G['f'], float)); n = np.asarray(G['n'], float); n = unit(n - f * (n @ f)); t = np.cross(f, n) * (-sd); wr = P - f * 17 * HK
    B = lambda v: RA.T @ v; bend = math.degrees(math.acos(np.clip(unit(el - o) @ fo, -1, 1))); G['miss'] = float(np.linalg.norm(wr - w2)); G['bend'] = bend; G['tilt'] = math.degrees(math.acos(np.clip(f @ fo, -1, 1)))
    return dict(elb=B(el - o), wri=B(w2 - o), fo=B(fo), f=B(f), t=B(t), n=B(n), cu=cu, ix=ix, q=dict(el=bend))
def man(s, pelvis=(0, 295.5, 0), hipyaw=0.0, yaw=0.0, lean=0.0, side=0.0, twist=0.0, headr=(0, 0, 0), arms=None, feet=None, hips=None, hem=(0, 0), face=None, shrug=(0, 0), who=0, log=None, L=HOST):
    """pelvis: middle of the hips; angles in radians; feet: 2 x (spot, direction deg, heel lift, tip), his right first."""
    m = mats(s, L, who); BODY = lofts(L)[0]; lm, wear = L['limb'], L['wear']; coat = wear in ('coat', 'jacket'); gown = wear in ('dress', 'nightshirt'); longskirt = gown and L['skirt_y'] < -240; shins = []; G = 16 * who; g = lambda k: (G + k) << 8; pel = np.asarray(pelvis, float)
    RY = Rm((0, 1, 0), yaw + hipyaw); RT = Rm((0, 1, 0), yaw + twist) @ Rm((1, 0, 0), lean) @ Rm((0, 0, 1), side)
    feet = feet or [(V(-30, 0, 2), -14, 0, 0), (V(30, 0, 2), 14, 0, 0)]; arms = arms or arm3d.pose('rest'); thigh = []
    # legs
    for i, sd in enumerate((-1, 1)):
        F, toe, hu, ti = feet[i]; hip = pel + RY @ V(sd * 21, 0, 0) if hips is None else hips[i]; ank = boot(s, m, F, toe, hu, ti, g(3 + i)); a = math.radians(toe); d = V(math.sin(a), 0, math.cos(a)) * .6 + RY @ V(0, 0, 1) * .4
        v = ank - hip; D = np.linalg.norm(v); L_ = min(D, TH + SH - .5); u = unit(v); q = (TH ** 2 - SH ** 2 + L_ * L_) / (2 * L_); h = math.sqrt(max(0, TH ** 2 - q * q)); fw = unit(d - u * (d @ u)); kn = hip + u * q + fw * h; thigh.append((hip, kn)); shins.append(ank)
        if log is not None: log.append(D <= TH + SH)
        if longskirt: continue
        shd = unit(ank - kn); end = ank - shd * 2; hose = m['pants']; r = s.tube([hip + V(0, 12, 0)] + soft(hip, kn, end)[1:], [(a_ * lm, b_ * lm) for a_, b_ in (((30, 30), (32, 33), (29, 30), (27, 28.5), (26, 27), (25, 27), (24.5, 27.5)) if not gown else ((26, 26), (26, 27), (22, 23), (20, 21.5), (19.5, 21), (18, 20), (16, 18)))], m['pants'], g(5 + i) | 1, n=26, rn=34, up=fw); bend = math.degrees(math.acos(np.clip(unit(kn - hip) @ shd, -1, 1)))
        if not gown: s.tube([end - shd * 11, end + shd * 3], [(25.6 * lm, 28.8 * lm), (26.2 * lm, 29.4 * lm)], m['pants'], g(5 + i) | 2, n=26, rn=3, up=fw); along(s, r, 0, .12, .88, 1.8, m['crease']); along(s, r, math.pi, .30, .88, 1.5, m['crease'])
        k = min(1, bend / 60)
        for u_, a0, a1, du in ((.52, 2.2, 3.9, .03), (.60, 2.0, 3.6, -.05), (.46, 2.6, 4.3, .05)): mark(s, r, u_, (a0, a1), du, 2.0 + 1.6 * k)
        for u_, a0, a1, du in ((.84, -1.2, .7, .03), (.79, .2, 1.9, -.03), (.50, -.9, .5, -.03), (.86, 2.4, 3.9, .02)): mark(s, r, u_, (a0, a1), du, 2.5)
        s.tube([ank + V(0, -14, 0), ank + shd * -12], [(17, 19), (17, 19)], m['boot'], g(3 + i) | 1, n=16, rn=3, up=d)
    # trunk, in its own frame
    s.push(RT, pel + V(0, 9.5, 0)); inv = lambda p: RT.T @ (np.asarray(p) - pel - V(0, 9.5, 0)); TG = [(inv(a), inv(b)) for a, b in thigh]
    ph = np.linspace(-math.pi, math.pi, 49)[:-1]
    if not gown: yv = np.linspace(-16, 226, 40); s.grid(np.stack([BODY.at(ph, y, -4.5) for y in yv]), m['vest' if coat else 'shirt'], g(1) | 1, wrap=True, caps=(True, False)); s.ball((0, -12, -2 + .45 * L['belly']), (50 * L['wide'] + .2 * L['belly'], 30, 38 + .4 * L['belly']), m['pants'], g(1) | 2, n=24)
    def coat_():
        def reach(sd, y):                  # how far the front of a thigh stands out of the hanging coat, and its back
            a, b = TG[0 if sd < 0 else 1]; t = np.clip((y - a[1]) / min(-20, b[1] - a[1]), 0, 1); cz = a[2] + (b[2] - a[2]) * t; L_ = b - a; R_ = 36 / max(.62, abs(L_[1]) / np.linalg.norm(L_)); q = np.clip((58 - y) / 46, 0, 1); q = q * q * (3 - 2 * q)
            ax = a[0] + (b[0] - a[0]) * t; return (cz + R_ - np.interp(y, BODY.y, BODY.fr + BODY.z)) * q, (cz - R_ + np.interp(y, BODY.y, BODY.bk - BODY.z)) * q, ax
        def sway(P):                       # the skirt swings; a thigh pushes it a little, and past that the open front parts round the leg
            x, y, z = P[..., 0].copy(), P[..., 1].copy(), P[..., 2].copy(); d = np.clip((20 - y) / 110, 0, 1); z0 = z.copy(); z += hem[0] * d ** 1.3; x += hem[1] * d ** 1.3
            for sd in (-1, 1):
                f, b_, cx = reach(sd, y); w = np.clip((x * sd + 12) / 26, 0, 1); w = w * w * (3 - 2 * w); k = np.clip(1 - ((x - cx) / 58) ** 4, 0, 1)
                z += w * k * np.where(z0 > 0, 26 * np.tanh(np.maximum(0, f) / 26) * np.clip(z0 / 20, 0, 1), np.where(z0 < 0, 44 * np.tanh(np.minimum(0, b_) / 44) * np.clip(-z0 / 20, 0, 1), 0))
            return np.stack([x, y, z], -1)
        gap = lambda y: np.interp(y, [-92, -82, -60, 0, 60, 120, 170, 200, 226], [40, 31, 25, 22, 22, 21, 17, 14, 12]); yc = np.concatenate([np.linspace(-88 if wear == 'coat' else -26, 10, 26), np.linspace(16, 228, 40)]); p0 = lambda y: np.arcsin(np.clip(gap(y) / np.interp(y, BODY.y, BODY.hw), 0, .9))
        k = np.linspace(0, 1, 73); k = k + .035 * np.sin(2 * math.pi * k) * -1; 
        def part(ph_, y):                  # angle on the closed coat -> angle once the fronts have parted
            ph_, y = np.broadcast_arrays(np.asarray(ph_, float), np.asarray(y, float)); a_ = (ph_ + math.pi) % (2 * math.pi) - math.pi; out = a_.copy()
            for sd in (-1, 1):
                f = reach(sd, y)[0]; o_ = np.clip((f - 2) / 36, 0, 1); o_ = o_ * o_ * (3 - 2 * o_); b0 = p0(y); b1 = b0 + (1.16 - b0) * o_; q = a_ * sd; out = np.where(q > 0, sd * (b1 + (q - b0) * (math.pi - b1) / (math.pi - b0)), out)
            return out
        on = lambda ph_, y, off=0.0: sway(BODY.at(part(ph_, y), y, off)); nn = lambda ph_, y: BODY.n(part(ph_, y), np.asarray(y, float))
        PH = np.stack([p0(y) + (2 * math.pi - 2 * p0(y)) * k for y in yc]); Y_ = np.repeat(yc[:, None], 73, 1); PH[:, 36] = math.pi - 1e-6; s.grid(on(PH, Y_), m['coat'], g(1) | 3, U=np.stack([k[None] * 340 * np.ones_like(Y_), Y_], -1))
        for q in (-1, 1):                  # lapels, pockets, hem stitching
            y = np.array([222, 212, 196, 178, 160, 140, 122, 108.]); w = np.array([10, 15, 21, 27, 25, 17, 8, 1.]); L0 = p0(y) - .03; hw = np.interp(y, BODY.y, BODY.hw); s.grid(np.stack([BODY.at(q * (L0 + w / hw * t), y, 2.2 + 1.5 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 7)], 0), m['coat2'], g(1) | (4 + (q > 0)), flip=q < 0)
            s.ink(BODY.at(q * (p0(178.) + np.array([.10, .28, .46])), np.array([181, 184, 181.]), 4), 2.2, nn(q * .5, 180.), lift=.8)
            if wear == 'jacket': continue
            a = np.linspace(.62, 1.42, 16); s.grid(np.stack([on(q * a, np.full(16, y_), 2.2) for y_ in np.linspace(-31, -15, 4)]), m['coat2'], g(1) | 3, decal=True, flip=q < 0)
            for y_ in (-31., -15.): s.ink(on(q * a, np.full(16, y_), 2.4), 2.4, nn(q * a, np.full(16, y_)), n=32, taper=False, lift=.8)
            for a_ in (.62, 1.42): s.ink(on(np.full(4, q * a_), np.linspace(-31, -15, 4), 2.4), 2.4, nn(np.full(4, q * a_), np.linspace(-31, -15, 4)), n=8, taper=False, lift=.8)
            a = np.linspace(.66, 1.38, 10); pk = np.concatenate([on(q * np.full(5, .66), np.linspace(-35, -58, 5), 0), on(q * a, np.full(10, -64.), 0), on(q * np.full(5, 1.38), np.linspace(-58, -35, 5), 0)]); s.ink(pk, 1.9, unit(pk * V(1, 0, 1)), n=40, taper=False, lift=1.0)
            for a0, a1, y0, y1 in ((.9, 1.5, 62, 50), (1.0, 1.7, 48, 42), (1.7, 2.3, 58, 48), (.75, 1.1, 92, 78)): a = np.linspace(a0, a1, 7); s.ink(on(q * a, np.linspace(y0, y1, 7)), 2.6, nn(q * a, np.linspace(y0, y1, 7)), lift=.9)
        y = np.linspace(214, -86 if wear == 'coat' else -24, 30); s.ink(on(np.full(30, math.pi), y), 2.3, nn(np.full(30, math.pi), y), n=60, taper=False, lift=1.0); y = np.linspace(-20, -88 if wear == 'coat' else -25, 10); s.ink(on(np.full(10, math.pi + .05), y), 2.6, nn(np.full(10, math.pi), y), lift=1.1)
        a = np.linspace(2.45, 3.83, 14)
        for o_ in (30, 20): s.grid(np.stack([on(a, np.full(14, y_), 1.8) for y_ in (20., 25., 30.)]), m['coat2'], g(1) | 8) if o_ == 30 else None
        for q in (-1, 1): p = on(math.pi + q * .55, 25., 1.6); s.ball(p, (4, 4, 2.2), m['brass'], g(1) | 9, n=10)
        for a0, a1, y0, y1 in ((2.5, 2.95, 60, 70), (3.33, 3.78, 72, 60), (2.6, 2.9, 96, 110), (3.4, 3.7, 108, 96)): a = np.linspace(a0, a1, 7); s.ink(on(a, np.linspace(y0, y1, 7)), 2.4, nn(a, np.linspace(y0, y1, 7)), lift=.9)
        a = np.linspace(.5, 2 * math.pi - .5, 60); wear == 'coat' and s.ink(on(a, np.full(60, -80.)), 1.5, unit(on(a, np.full(60, -80.)) * V(1, 0, 1)), mat=m['seam'], n=90, taper=False, lift=1.0)
        # waistcoat: seam, buttons, points, chain
        vf = lambda x, y, o=0.0: BODY.front(np.asarray(x, float), np.asarray(y, float), -4.5 + o); y = np.linspace(190, -14, 20); s.ink(vf(np.full(20, 4.5), y), 2.4, (0, 0, 1), taper=False); 
        for i in range(5): s.ball(vf(0., 150. - 34 * i, .8), (4.5, 4.5, 2.8), m['brass'], g(1) | 10, n=12)
        for i, t in enumerate(np.linspace(0, 1, 15)): s.ball(vf(2 + 17 * t, 82 - 46 * t * (1 - t) + 4 * t, 1.4), 2.1, m['brass'], g(1) | (20 + i % 2), n=8)
        s.ink(vf([10, 15, 21], [88, 89, 88]), 2.6, (0, 0, 1), lift=1.0); s.ink(vf([-21, -15, -9], [32, 33, 32]), 2.6, (0, 0, 1), lift=1.0)
    def ring_(y0, y1, off, mt, i_, k0=0.0): a_ = np.linspace(-math.pi, math.pi, 57)[:-1]; s.grid(np.stack([BODY.at(a_, y_, o_) for y_, o_ in ((y0, off - 2), (y0 + 1, off), (y1 - 1, off), (y1, off - 2))]), m[mt], g(1) | i_, wrap=True)
    def shirtsleeves():                # waistcoat over a shirt, or a working shirt with an apron
        vn = lambda a_, y_: BODY.n(np.asarray(a_, float), np.asarray(y_, float)); y = np.linspace(-26, 226, 44); gp = np.interp(y, [-26, -16, 118, 140, 170, 200, 226], [9, 0.6, 0.6, 7, 17, 22, 21]); p0 = np.arcsin(np.clip(gp / np.interp(y, BODY.y, BODY.hw), 0, .9)); k = np.linspace(0, 1, 61)[None]; PH = p0[:, None] + (2 * math.pi - 2 * p0[:, None]) * k
        s.grid(np.stack([BODY.at(PH[i], y[i], 0) for i in range(44)]), m['vest'], g(1) | 3); s.ink(BODY.front(np.full(20, 3.0), np.linspace(116, -16, 20), .2), 2.2, (0, 0, 1), taper=False); [s.ball(BODY.front(0., 106. - 24 * i, .8), (4.2, 4.2, 2.6), m['brass'], g(1) | 10, n=12) for i in range(5)]
        for q in (-1, 1): s.ink(BODY.front([q * 14, q * 23, q * 32], [34, 35, 34], .3), 2.6, (q * .2, 0, 1), lift=1.0); [s.ink(BODY.at(q * np.linspace(a0, a1, 6), np.linspace(y0, y1, 6), .3), 2.4, vn(q * .5 * (a0 + a1), .5 * (y0 + y1)), lift=.9) for a0, a1, y0, y1 in ((.9, 1.5, 62, 50), (1.7, 2.3, 58, 48), (.8, 1.2, 92, 80))]
        y_ = np.linspace(214, -24, 24); s.ink(BODY.at(np.full(24, math.pi), y_, .3), 2.3, vn(np.full(24, math.pi), y_), n=50, taper=False, lift=1.0)
        if L['apron_on']: apron(lambda a_, y_, o_: BODY.at(a_, np.maximum(y_, -90.), o_ + 5 * np.clip((34 - y_) / 60, 0, 1)) + V(0, 1, 0) * np.minimum(0, y_ + 90)[..., None] + V(0, 0, 1) * (6 * np.clip((20 - y_) / 120, 0, 1) + hem[0] * np.clip((20 - y_) / 150, 0, 1))[..., None], -150, 1.25)
    def apron(f, yb, wd):              # bib, waistband, skirt of the apron, bow behind
        a_ = np.linspace(-1, 1, 30); y_ = np.linspace(38, yb, 26); s.grid(np.stack([f(a_ * wd * (1 + .10 * i / 25), np.full(30, v), 3.4) for i, v in enumerate(y_)][::-1]), m['apron'], g(1) | 17)
        y2 = np.linspace(36, 168, 14); s.grid(np.stack([BODY.at(a_ * (.62 - .10 * i / 13), v, 3.4) for i, v in enumerate(y2)]), m['apron'], g(1) | 18); ring_(28, 40, 4.6, 'apron', 19)
        for q in (-1, 1): s.tube([BODY.at(q * b, v, 4) for b, v in ((.50, 166), (.62, 196), (.85, 212), (1.6, 222))], [(4.5, 1.6)] * 4, m['apron'], g(1) | 20, n=8, rn=16, up=(0, .5, 1)); s.ball(BODY.at(math.pi + q * .26, 36., 9), (13, 8, 5), m['apron'], g(1) | 21, n=14, R=Rm((0, 0, 1), -q * .35)); s.tube([BODY.at(math.pi + q * .1, 34., 6), BODY.at(math.pi + q * .2, 4., 9), BODY.at(math.pi + q * .26, -36., 13)], [(4, 2), (6, 2), (5, 1.6)], m['apron'], g(1) | 22, n=8, rn=10, up=(0, 0, -1))
        for b in (-.7, -.3, .25, .65): v = np.linspace(20, yb + 6, 9); s.ink(f(np.full(9, b * wd), v, 3.6), 2.0, unit(f(np.full(9, b * wd), v, 6.) * V(1, 0, 1)), lift=1.1)
    def gown_():                       # bodice and skirt; the skirt always clears the legs
        ns_ = wear == 'nightshirt'; yt = 112.0 if ns_ else 34.0; yb = L['skirt_y']; fl = L['flare']; I = lambda t_, y_: np.interp(y_, BODY.y, t_); LG = [(inv(a), inv(b), inv(c)) for (a, b), c in zip(thigh, shins)]
        def legz(y_):                  # front and back reach of both legs at this height
            F_, B_ = np.full(np.shape(y_), -99.), np.full(np.shape(y_), 99.)
            for a, b, c in LG: z_ = np.interp(y_, [c[1], b[1], a[1]], [c[2], b[2], a[2]]) if c[1] < b[1] < a[1] else np.where(y_ > b[1], a[2] + (b[2] - a[2]) * np.clip((a[1] - y_) / (a[1] - b[1] + 1e-6), 0, 1), np.interp(y_, sorted((c[1], b[1])), (c[2], b[2]) if c[1] < b[1] else (b[2], c[2]))); F_ = np.maximum(F_, z_); B_ = np.minimum(B_, z_)
            return F_, B_
        def sk(ph_, y_, o_=0.0):
            ph_, y_ = np.broadcast_arrays(np.asarray(ph_, float), np.asarray(y_, float)); u = np.clip((yt - y_) / (yt - yb), 0, 1); e_ = u ** (.72 if not ns_ else 1.0); fo_ = (5.5 * np.cos(11 * ph_) + 3 * np.cos(17 * ph_ + 1)) * u ** .8; F_, B_ = legz(y_); w_ = np.clip(u * 2.2, 0, 1); w_ = w_ * w_ * (3 - 2 * w_); gr = lambda r0, r1: r0 + (r1 * fl - r0) * e_
            hw, fr, bk = gr(I(BODY.hw, yt), 112), gr(I(BODY.fr + BODY.z, yt), 96), gr(I(BODY.bk - BODY.z, yt), 112); soft_ = lambda a_, b_: .5 * (a_ + b_ + np.sqrt((a_ - b_) ** 2 + 400)) - 0; fr = fr + w_ * (soft_(fr, F_ + 42 + 12 * u) - fr); bk = bk + w_ * (soft_(bk, 42 + 12 * u - B_) - bk); x_, z_ = ring(ph_, hw + fo_ + o_, fr + fo_ + o_, bk + fo_ + o_, 2.05); return np.stack([x_ + hem[1] * 1.4 * u, y_ + 0 * x_, z_ + hem[0] * 1.2 * u], -1)
        a_ = np.linspace(-math.pi, math.pi, 97)[:-1]; ys_ = np.linspace(yb, yt + 1, 46); s.grid(np.stack([sk(a_, v) for v in ys_]), m['dress'], g(1) | 3, wrap=True); s.grid(np.stack([BODY.at(ph, v, .5) for v in np.linspace(yt - 2, 226, 36)]), m['dress'], g(1) | 3, wrap=True)
        for b in np.arange(11) * 2 * math.pi / 11 + math.pi / 11: v = np.linspace(yt - (14 if not ns_ else 40), yb + 2, 14); P_ = sk(np.full(14, b), v, .2); s.ink(P_, 2.5, unit(P_ * V(1, 0, 1)), n=40, lift=1.2)
        v = np.full(70, yb + 9.0); b = np.linspace(-math.pi, math.pi, 70); P_ = sk(b, v, .2); s.ink(P_, 1.6, unit(P_ * V(1, 0, 1)), n=140, taper=False, lift=1.2); vn = lambda a_, y_: BODY.n(np.asarray(a_, float), np.asarray(y_, float))
        if ns_: [s.ink(BODY.at(np.full(5, b), np.linspace(206, 150, 5), .8), 2.0, vn(b, 180.), lift=1.0) for b in np.linspace(-.8, .8, 7)]; s.ink(BODY.at(np.linspace(-1.1, 1.1, 12), np.full(12, 148.) + 3 * np.cos(np.linspace(-3, 3, 12)), .8), 2.2, vn(np.linspace(-1.1, 1.1, 12), np.full(12, 148.)), lift=1.0)
        else:
            ring_(30, 39, 2.4, 'dress2', 4); [s.ball(BODY.front(0., 196. - 21 * i, 1.6), (3.8, 3.8, 2.6), m['brass' if not L['apron_on'] else 'shirt'], g(1) | 10, n=12) for i in range(7)]
            for q in (-1, 1): s.ink(BODY.at(q * np.linspace(.35, .55, 8), np.linspace(44, 150, 8), .7), 2.0, vn(q * .45, 100.), lift=.9); s.ink(BODY.at(q * np.linspace(2.75, 2.6, 8), np.linspace(44, 180, 8), .7), 2.0, vn(q * 2.7, 110.), lift=.9)
        if L['apron_on']: apron(lambda a2, v, o_: sk(a2, v, o_), yb + .26 * (yt - yb), .92)
    def shawl():
        import copy; B_ = copy.copy(BODY); q_ = np.exp(-((B_.y - 166) / 34) ** 2); B_.hw = B_.hw + 27 * q_ + 5; B_.fr = B_.fr + 9 * q_ + 5; B_.bk = B_.bk + 9 * q_ + 5; k = np.linspace(0, 1, 61); rows = []; a_ = .10 + (2 * math.pi - .20) * k; bot = 128 - 54 * np.maximum(0, -np.cos(a_)) ** 2 - 34 * np.maximum(0, np.cos(a_)) ** 6
        for j in np.linspace(0, 1, 16): y_ = bot + (224 - bot) * j; pa = .10 + .22 * max(0, j - .6) / .4; a2 = pa + (2 * math.pi - 2 * pa) * k; rows.append(B_.at(a2, y_, 1.5))
        s.grid(np.stack(rows), m['coat'], g(1) | 24); N_ = lambda P_: unit(P_ * V(1, 0, 1)); [s.ink([rows[0][i], rows[0][i] + V(0, -8, 0) + N_(rows[0][i]), rows[0][i] + V(0, -17, 0)], 2.2, N_(rows[0][i]), mat=m['coat2'], lift=1.0) for i in range(1, 60, 2)]
        for b in (1.2, 1.9, 2.6, 3.7, 4.4, 5.1): i = int((b - .1) / (2 * math.pi - .2) * 60); P_ = np.stack([r_[i] for r_ in rows[2:13]]); s.ink(P_, 2.3, N_(P_), lift=1.1)
        s.ball(B_.at(0., 150., 3), (8, 7, 5), m['brass'], g(1) | 25, n=14)
    if coat: coat_()
    elif gown: gown_()
    else: shirtsleeves()
    if L['shawl']: shawl()
    # neck, collar, neckerchief
    s.tube([(0, 205, -7), (0, 232, -5), (0, 256, 0)], [(17.5, 19), (16.5, 18), (17, 19)], m['skin'], g(1) | 11, n=20, rn=10); th = np.linspace(0, 2 * math.pi, 41)
    def loop(hw, hd, y0, dy, r, rv, mt, iid, zc=-5, up=.0): rows = [];  [rows.append([V((hw + r * math.cos(b) * 1.0) * math.sin(a), y0 - dy * math.cos(a) + rv * math.sin(b), zc + (hd + r * math.cos(b)) * math.cos(a)) for b in np.linspace(0, 2 * math.pi, 13)[:-1]]) for a in th]; s.grid(np.array(rows), mt, iid, wrap=True, flip=True)
    nk = L['neck']
    if nk != 'frill': loop(20, 21, 234, 4, 3.6, 8, m['shirt' if not (gown and nk == 'none') else 'dress'], g(1) | 12)
    if nk == 'frill': [s.grid(np.stack([np.stack([V((21 + w_ + 2.6 * k_ * math.cos(11 * a)) * math.sin(a), y0_ - 4 * math.cos(a) + 1.5 * k_ * math.sin(11 * a), -5 + (22 + w_ + 2.6 * k_ * math.cos(11 * a)) * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 121)]) for k_, w_, y0_ in ((0, -2, y1_), (.5, 5, y1_ + 1), (1, 12, y1_ - 1))]), m['frill'], g(1) | (12 + j_), flip=True) for j_, y1_ in enumerate((224, 234))]
    if nk == 'tie': s.ball((0, 219, 23), (6, 5.5, 5), m['scarf'], g(1) | 13, n=14); [s.ball((q * 13, 219 + q, 22), (10, 7, 4.5), m['scarf'], g(1) | (14 + (q > 0)), n=16, R=Rm((0, 1, 0), q * .5)) for q in (-1, 1)]
    if nk == 'scarf':
        loop(25, 25, 222, 7.5, 8.5, 10.5, m['scarf'], g(1) | 13)
        s.tube([(-1, 207, 27), (-7, 188, 39), (-13, 166, 44), (-17, 150, 46)], [(6, 4), (9, 3.4), (11, 2.8), (3, 2)], m['scarf2'], g(1) | 14, n=14, rn=16, round_=(False, True)); s.tube([(2, 207, 27), (9, 190, 39), (17, 172, 43), (23, 160, 44)], [(6, 4), (9, 3.4), (10, 2.8), (3, 2)], m['scarf'], g(1) | 15, n=14, rn=16, round_=(False, True)); s.ball((0, 208, 30), (10.5, 9, 7.5), m['scarf'], g(1) | 16, n=18)
        for q in (-1, 1): s.ink([(q * 8, 216, 32), (q * 15, 219, 29), (q * 22, 221, 21)], 2.0, unit(V(q * .5, .1, .8)), lift=1.3)
    s.push(Rm((0, 1, 0), headr[0]) @ Rm((1, 0, 0), headr[1]) @ Rm((0, 0, 1), headr[2]), (0, 250, -2)); s.push(np.eye(3) * L['head'], (0, 40 * L['head'] / 1.10, 3)); head(s, m, face or {}, G + 2, L); s.pop(); s.pop()
    sho = [V(-52 * L['wide'], 176 + shrug[0], -3), V(52 * L['wide'], 176 + shrug[1], -3)]; s.pop(); RA = RT
    # arms: angles are measured in the trunk's frame
    for i, sd in enumerate((-1, 1)):
        o = RT @ sho[i] + pel + V(0, 9.5, 0); A = reach_arm(arms[i], o, RA, sd) if 'at' in arms[i] else arm3d.solve(arms[i], sd); R = lambda v: RA @ v; el, wr = o + R(A['elb']), o + R(A['wri']); fo = R(A['fo']); B = dict(f=R(A['f']), t=R(A['t']), n=R(A['n']), cu=A['cu'], ix=A['ix']); cu = wr - fo * 15; ud = unit(el - o); out = unit(R(V(sd, 0, 0)) - ud * (R(V(sd, 0, 0)) @ ud))
        inw = R(unit(A['n'])) * 0 + unit(fo - ud * (fo @ ud)) if A['q']['el'] > 8 else R(V(0, 0, 1)); hand(s, m, wr, B, sd, g(9 + i)); slv = m['coat'] if coat else m['dress'] if gown else m['shirt']; bare = not coat and not gown; sc = lambda T_: [(a_ * lm, b_ * lm) for a_, b_ in T_]
        if bare: s.tube(soft(el - ud * 20, el, wr), sc([(19, 19), (19, 19), (19, 19), (19, 18.5), (17.5, 17), (14.5, 13), (11.5, 9.5)]), m['skin'], g(7 + i) | 4, n=22, rn=26, up=inw); q_ = el + fo * 30; s.tube([q_ - fo * 7, q_ + fo * 5], sc([(23.5, 23.5), (24.5, 24.5)]), m['shirt'], g(7 + i) | 2, n=20, rn=4, up=inw)
        else: s.tube([cu - fo * 8, cu + fo * (4.5 if not gown else 7)], [(17.6, 17), (18.4, 17.8)], m['shirt'], g(7 + i) | 2, n=20, rn=4, up=inw)
        r = s.tube(soft(o, el, cu if not bare else el + fo * 31), sc([(20.5, 27), (25.5, 28), (25.5, 26), (24.5, 25), (23.5, 24), (22, 22.5), (21, 21.5)] if not gown else [(21, 27), (26.5, 29), (24, 25), (22, 22.5), (21, 21), (20, 20), (19.5, 19.5)]), slv, g(7 + i) | 1, n=26, rn=34, up=inw, round_=(True, False)); k = min(1, A['q']['el'] / 70)
        for u_, a0, a1, du in ((.56, -1.3, 1.1, .02), (.63, -1.0, 1.5, -.03), (.50, -1.5, .8, .03)): mark(s, r, u_, (a0, a1), du, 1.6 + 2.2 * k)
        for u_, a0, a1, du in ((.30, .3, 2.0, .05), (.36, 3.6, 5.2, -.04), (.80, .4, 1.9, -.03), (.60, 2.6, 3.7, .02)): mark(s, r, u_, (a0, a1), du, 2.2)
        sd_ = 1.1 * sd + math.pi * .5; C, A_, B_, R_ = r
        for j in (-4, -8) if coat else (): bt = out if abs(out @ fo) < .9 else unit(np.cross(fo, V(0, 0, 1))); bk = unit(-B['n'] * .25 - B['t'] * .97); s.ball(C[j] + bk * R_[j].mean() * 1.0, 3.3, m['brass'], g(7 + i) | 3, n=10)
        mark(s, r, .955, (0, 2 * math.pi), 0, 1.6, n=24)
    return pel
