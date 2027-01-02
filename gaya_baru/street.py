"""A Victorian street built as a place: two terraces, pavements, cobbles, lamps, sky all round. The camera may stand anywhere in it."""
from man import *
import s_street as S2; from s_street import door, sash_window, house_far
from kit import *; from random import Random
import kit as KIT
# One real scale for everything: the man is 1.74 m to the top of his cap = 668 units, so 1 metre = 384 units.
M = 384.0
HW, GAP, HH = 4.2 * M, 3.3 * M, 6.5 * M             # a narrow terrace house: front, side alley, height to the eaves
KERB, KH, ROAD = 1.5 * M, .12 * M, 4.3 * M          # pavement width, kerb height, carriageway
ZN = -(150 + KERB); ZS = ZN + 2 * KERB + ROAD       # wall lines; he walks in the road, 40 cm from the north kerb
F1, SILL1, WH1, WW1 = 3.3 * M, 4.1 * M, 1.72 * M, 1.14 * M      # upper floor level, its window sill, window height and width
DW, DH = .90 * M, 2.06 * M                          # door leaf
GS, GWH, GWW = .88 * M, 1.62 * M, 1.12 * M          # ground-floor window: sill, height, width
WALL = ['#9a4f3a', '#8a5a44', '#a0604a', '#7d4a42']; NIGHT = (.66, .62, .80); TS = .92; DX, WX = .30 * M, 2.42 * M
def _img(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w), int(h)); return s, cairo.Context(s)
def scaled(c, x, y, k, f):                          # draw f in its own units, k times larger, with lines kept at drawing width
    c.save(); c.translate(x, y); c.scale(k, k); KIT.LWK = 1.15 / k; f(c); KIT.LWK = 1.0; c.restore()
def house_tex(n):
    s, c = _img(HW * TS, HH * TS); c.scale(TS, TS); Y = lambda y: HH - y; St = hx('#cbbd9c'); lit = n % 3 == 1
    bricks(c, 0, 0, HW, HH, hx(WALL[n % 4]), 4 + n, 86, 29)
    for i in range(int(HH / 112) + 1):              # corner stones
        q = 150 if i % 2 else 96
        for sx in (-3, HW - q + 3): shape(c, lambda c: rr(c, sx, i * 112, q, 109, 6), St, 'stone', 1.2, lw=3.6, shade=(0, i * 112 + 40, 0, i * 112 + 112, .3))
    shape(c, lambda c: c.rectangle(-5, Y(150), HW + 10, 160), hx('#a99d8a'), 'stone', 1.4, lw=4, shade=(0, Y(120), 0, Y(0), .4))
    k = DW / 180; scaled(c, DX + 36 * k, Y(DH + 50), k, lambda c: door(c, 0, 0, 180, (DH + 50) / k + 40))
    wx, wy = WX, Y(GS + GWH); ww, wh = GWW, GWH
    shape(c, lambda c: c.rectangle(wx - 62, wy - 92, ww + 124, 92), lt(St, .06), 'stone', 1.2, lw=4, shade=(0, wy - 60, 0, wy, .3)); shape(c, lambda c: c.rectangle(wx - 22, wy - 4, ww + 44, wh + 8), hx('#efe4c9'), 'woodv', .8, lw=4)
    shape(c, lambda c: c.rectangle(wx, wy, ww, wh), hx('#e7a04c') if lit else hx('#27304a'), lw=4, light=(wx + ww, wy + wh, wx, wy, .22))
    if lit: shape(c, lambda c: (rr(c, wx + 90, wy + wh - 210, 190, 240, 30)), hx('#8a5330'), 'woodv', lw=3); shape(c, lambda c: ell(c, wx + 330, wy + wh - 130, 22, 40), hx('#ffdf7a'), lw=2.6, ink=(.8, .4, .1))
    for sd in (0, 1):                               # curtains tied back
        X = lambda u: wx + u * ww if sd == 0 else wx + ww - u * ww
        shape(c, lambda c: smooth(c, [(X(-.02), wy - 6), (X(.34), wy - 6), (X(.27), wy + wh * .36), (X(.12), wy + wh * .62), (X(.15), wy + wh + 6), (X(-.02), wy + wh + 6)]), hx('#dcd2c0') if not lit else hx('#9a3c34'), 'linen', 1.2, lw=3.4, shade=(X(0), 0, X(.3), 0, .35))
        for q in (.06, .14, .22): taper(c, [(X(q), wy), (X(q * .9), wy + wh * .4), (X(q * .5), wy + wh * .62)], 4, a=.4)
    fr = hx('#efe4c9')
    for r in ((wx - 4, wy - 4, 20, wh + 8), (wx + ww - 16, wy - 4, 20, wh + 8), (wx, wy - 4, ww, 20), (wx, wy + wh - 20, ww, 24), (wx, wy + wh * .5 - 11, ww, 22), (wx + ww / 2 - 6, wy, 12, wh), (wx, wy + wh * .25 - 5, ww, 10), (wx, wy + wh * .75 - 5, ww, 10)): shape(c, lambda c: c.rectangle(*r), fr, 'woodv', .7, lw=2.8)
    sw = .40 * M; col = hx(('#2f5a50', '#7a3b34', '#3a4f6b', '#54603a')[n % 4])
    for sx in (wx - sw - 24, wx + ww + 24):
        planks(c, sx, wy - 8, sw, wh + 16, col, int(sx), 52); c.new_path(); c.rectangle(sx, wy - 8, sw, wh + 16); c.set_source_rgba(*INK); c.set_line_width(4.4); c.stroke()
        for a, b in ((.06, .44), (.52, .94)): shape(c, lambda c: c.rectangle(sx + 22, wy + wh * a, sw - 44, wh * (b - a)), dk(col, .84), 'woodv', .8, lw=3.2, shade=(0, wy + wh * a + 40, 0, wy + wh * a, .5))
    if n == 5: shape(c, lambda c: c.rectangle(HW / 2 - WW1 / 2 - 54, Y(SILL1 + WH1) - 54, WW1 + 108, WH1 + 76), St, 'stone', 1.2, lw=4)
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgba(*NIGHT, 1); c.paint(); c.restore()
    if lit: glow(c, wx + ww / 2, wy + wh / 2, 620, (1, .62, .26), .42)
    k = WW1 / 280
    for cx in (HW / 2,) if n != 5 else (): ux = cx - WW1 / 2; uy = Y(SILL1 + WH1); glow(c, cx, uy + WH1 / 2, 1050, (1, .62, .26), .42); scaled(c, ux, uy, k, lambda c: sash_window(c, 0, 0, 280, WH1 / k, sleeper=n == 4))
    surf_tex('house%d' % n, s)
def textures2():
    textures(); [house_tex(n) for n in range(6)]
    s, c = _img(690, 690); bricks(c, 0, 0, 690, 700, hx(WALL[0]), 31, 69, 23); c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source_rgba(.58, .54, .74, 1); c.paint(); surf_tex('side', s)
    for n in range(3): s, c = _img(190 * 3, 400 * 3); c.scale(3, 3); house_far(c, 0, 190, 0, 400, hx(('#7c4a42', '#855a58', '#8a6672')[n]), n, ((2, 3), (0, 5), (3,))[n]); surf_tex('far%d' % n, s)
    N = 1024; s, c = _img(N, N); rng = Random(3); c.set_source_rgba(.13, .11, .13, 1); c.paint(); rows, hh = 16, 64      # cobbles seen from above; the tile repeats
    for r in range(rows):
        xs = [0]; 
        while xs[-1] < N - 60: xs.append(xs[-1] + rng.uniform(84, 116))
        k = N / xs[-1]; xs = [x * k for x in xs]; off = (r % 2) * 50 + rng.uniform(-8, 8)
        for a, b in zip(xs, xs[1:]):
            col = mix(dk(hx('#8b8490'), rng.uniform(.78, 1.16)), rng.choice([(.35, .36, .44), (.55, .45, .36), (.28, .24, .28)]), rng.random() * .35); wet = rng.random() < .3; j = [rng.uniform(-3, 3) for _ in range(4)]
            for sh_ in (0, -N, N):
                x, y, ww = a + off + sh_ + j[0], r * hh + j[1] * .5, b - a + j[2]
                if x > N or x + ww < 0: continue
                shape(c, lambda c: rr(c, x + 4, y + 4, ww - 8, hh - 8, 20), col, lw=2.6, shade=(0, y + hh * .4, 0, y + hh, .45), light=(0, y + hh * .5, 0, y, .26))
                if wet: ell(c, x + ww * .48, y + hh * .34, ww * .27, 6); c.set_source_rgba(1, .86, .68, .26); c.fill()
    tex(c, 'stone', 1.0); tex(c, 'grime', 1.0, 2.0); surf_tex('cobble', s)
    s, c = _img(512, 256); c.set_source_rgba(*hx('#98908f')); c.paint(); tex(c, 'stone', 1.4); tex(c, 'grime', 1, 2)
    for i in range(3): line(c, [(i * 170 + 4, 0), (i * 170 + 4, 256)], 4, a=.75, straight=True)
    line(c, [(0, 3), (512, 3)], 4, a=.6, straight=True); surf_tex('pave', s)
    s, c = _img(256, 256); planks(c, 0, 0, 256, 256, hx('#84552f'), 5, 42); surf_tex('staves', s)
    s, c = _img(256, 256); c.set_source_rgba(*hx('#5a4a4e')); c.paint()
    for r in range(8):
        for q in range(-1, 6): shape(c, lambda c: rr(c, q * 51.2 + (r % 2) * 25.6, r * 32, 50, 36, 6), dk(hx('#6a5557'), .85 + .07 * ((q * 7 + r * 5) % 5)), 'stone', 1, lw=2.4)
    surf_tex('slate', s)
    W2, H2 = 4096, 1024; s, c = _img(W2, H2); rng = Random(9)                     # sky all round: x = compass, y = height above the horizon (bottom row = horizon)
    c.set_source(lin(0, 0, 0, H2, (0, hx('#131b38')), (.35, hx('#28335e')), (.62, hx('#5c5480')), (.80, hx('#a8747a')), (.92, hx('#eaa569')), (1, hx('#f6c889')))); c.paint()
    for _ in range(800): y = rng.uniform(210, 720); ell(c, rng.random() * W2, y, *(2 * [rng.uniform(.8, 2.2)])); c.set_source_rgba(1, 1, .9, rng.uniform(.3, .9) * (1 - y / 760)); c.fill()
    for i in range(60): x, y = rng.uniform(300, W2 - 300), rng.uniform(560, 980); c.save(); c.translate(x, y); c.scale(rng.uniform(160, 300), rng.uniform(9, 20)); c.set_source(rad(0, 0, 1, (0, (1, .78, .62, .34)), (1, (1, .7, .6, 0)))); c.arc(0, 0, 1, 0, 7); c.fill(); c.restore()
    x = 0; c.move_to(0, H2)
    while x < W2: h = H2 - rng.uniform(34, 84); w = rng.uniform(30, 64); c.line_to(x, h); c.line_to(x + w / 2, h - 16); c.line_to(x + w, h); x += w
    c.line_to(W2, H2); c.set_source(lin(0, H2 - 110, 0, H2, (0, hx('#5d5676')), (1, hx('#c98d78')))); c.fill()
    for mx in range(260, W2, 530): shape(c, lambda c: poly(c, [(mx - 9, H2 - 190), (mx + 9, H2 - 190), (mx + 14, H2), (mx - 14, H2)]), hx('#564c69'), lw=2, ink=(.25, .2, .32)); [(c.set_source(rad(mx + 8 + i * 13, H2 - 206 - i * 9, 10 + 5 * i, (0, (.45, .38, .5, .5 - i * .04)), (1, (.45, .38, .5, 0)))), ell(c, mx + 8 + i * 13, H2 - 206 - i * 9, 10 + 5 * i, 10 + 5 * i), c.fill()) for i in range(11)]
    s.flush(); global SKY; SKY = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(H2, W2, 4)[..., 2::-1].astype(np.float32) / 255
def sky(Wd, Hd, cam):
    eye, tgt, fl, roll = cam; fw = unit(np.asarray(tgt, float) - eye); up = V(0, 1, 0) if abs(fw[1]) < .995 else V(0, 0, 1); r = unit(np.cross(fw, up)); u = np.cross(r, fw); f = fl * Wd; x = ((np.arange(Wd, dtype=np.float32) - Wd / 2) / f)[None, :, None]; y = ((Hd / 2 - np.arange(Hd, dtype=np.float32)) / f)[:, None, None]
    D = (fw + x * r + y * u).astype(np.float32); D /= np.sqrt((D * D).sum(-1, keepdims=True)); az = (np.arctan2(D[..., 0], -D[..., 2]) / (2 * math.pi) + .5) * 4096 - .5; e = 1023 - np.clip(D[..., 1] / .80, 0, 1) ** .75 * 1023; a0, e0 = np.floor(az).astype(np.int32), np.minimum(e.astype(np.int32), 1022); fa, fe = (az - a0)[..., None], (e - e0)[..., None]
    g = lambda i, k: SKY[i, k % 4096]; I = (g(e0, a0) * (1 - fa) + g(e0, a0 + 1) * fa) * (1 - fe) + (g(e0 + 1, a0) * (1 - fa) + g(e0 + 1, a0 + 1) * fa) * fe; low = D[..., 1] < 0; I[low] = (.80, .56, .48); return I.astype(np.float32)
def box(s, lo, hi, mat, iid, faces='udlrfb', uv=None):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); x0, y0, z0 = lo; x1, y1, z1 = hi
    F = dict(f=([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), (0, 1)), b=([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], (0, 0, -1), (0, 1)), l=([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0), (2, 1)), r=([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], (1, 0, 0), (2, 1)), u=([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], (0, 1, 0), (0, 2)), d=([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0), (0, 2)))
    for k in faces:
        q, n, ax = F[k]; q = np.array(q, float); L0, L1 = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[3] - q[0]); a, b = int(min(24, max(1, L0 // 90))) + 1, int(min(24, max(1, L1 // 90))) + 1; u, v = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b)); P = q[0] + (q[1] - q[0]) * u[..., None] + (q[3] - q[0]) * v[..., None]
        U = np.stack([P[..., ax[0]], -P[..., ax[1]]], -1) if uv is None else uv(u, v); i = (np.arange(b - 1)[:, None] * a + np.arange(a - 1)[None]).ravel(); s.add(P, np.tile(n, (a * b, 1)), U, np.concatenate([np.stack([i, i + 1, i + a], 1), np.stack([i + 1, i + a + 1, i + a], 1)]), mat, iid)
def smats(s):
    q = lambda name, t, sc=1.0, lit=.55, g=-1, line=.9, col=(1, 1, 1), amt=1: s.mat(name, col, None, t, amt, sc, lit=lit, gloss=g, line=line)
    d = {f'h{n}': q(f'h{n}', f'house{n}', lit=.30) for n in range(6)}; d.update({f'f{n}': q(f'f{n}', f'far{n}', lit=.2, line=.5) for n in range(3)}); N_ = lambda h, k=1: tuple(a * b * k for a, b in zip(hx(h), NIGHT))
    d.update(side=q('side', 'side', 1 / 860, lit=.5), cob=q('cob', 'cobble', 1 / 640, lit=.8, col=(1, 1, 1)), pave=q('pave', 'pave', 1, lit=.75), stone=q('stone', 'stone', 1 / 200, col=N_('#d2c4a3', 1.06), lit=.8), slate=q('slate', 'slate', 1 / 520, lit=.7), iron=q('iron', 'stone', 1 / 200, col=hx('#333a41'), g=.25, lit=.9), flame=q('flame', None, col=(1, .95, .68), lit=0, line=.6), glass=q('glass', None, col=(1, .80, .42), lit=0, line=.9), barrel=q('barrel', 'staves', 1 / 240, g=.06, lit=.9), hoop=q('hoop', 'stone', 1 / 200, col=hx('#5f656b'), g=.3, lit=.9), fur=q('fur', 'wool', 1 / 120, col=hx('#40383c'), g=.1, lit=.9), bib=q('bib', None, col=hx('#eee8dd'), g=.05, lit=.8), eyey=q('eyey', None, col=hx('#e9cb4b'), lit=0, line=.5), wood=q('wood', 'wood', 1 / 200, col=N_('#8a5630', 1.1), lit=.9)); return d
LAMP = lambda sd, j: 1.0                # how bright each street lamp burns
DARK = -1                              # number of the north house whose upper window is played separately
def front_house(s, m, x0, n, sd, zw, iid):
    """sd = +1: north side, looking at +z; -1: south side, looking at -z."""
    k = 5 if sd > 0 and n == DARK else 4 if n == 8 else n % 4; uv = (lambda u, v: np.stack([u, 1 - v], -1)); z = lambda d: zw + sd * d
    box(s, (x0, KH, min(zw, zw - sd * 1)), (x0 + HW, KH + HH, max(zw, zw - sd * 1)), m[f'h{k}'], iid, 'f' if sd > 0 else 'b', uv=uv); px = lambda p: x0 + (p if sd > 0 else HW - p)
    def b(a0, a1, y0, y1, d, mt, kk, bot=False): xa, xb = sorted((px(a0), px(a1))); za, zb = sorted((zw, z(d))); box(s, (xa, KH + y0, za), (xb, KH + y1, zb), m[mt], iid + kk, ('f' if sd > 0 else 'b') + 'ulrd')
    b(0, HW, F1 - 40, F1 + 40, 26, 'stone', 1); b(0, HW, HH - 100, HH, 70, 'stone', 2); b(0, HW, HH - 150, HH - 100, 34, 'stone', 3); cx = HW / 2; b(cx - WW1 / 2 - 75, cx + WW1 / 2 + 75, SILL1 - 62, SILL1 - 14, 50, 'stone', 4); b(cx - WW1 / 2 - 52, cx + WW1 / 2 + 52, SILL1 + WH1 + 56, SILL1 + WH1 + 96, 26, 'stone', 5)
    k_ = DW / 180; b(DX - 26, DX + DW + 72 * k_ + 26, 0, 50, 120, 'stone', 6); b(WX - 60, WX + GWW + 60, GS - 52, GS - 8, 46, 'stone', 7); b(WX - 62, WX + GWW + 62, GS + GWH, GS + GWH + 92, 12, 'stone', 8); b(DX - 10, DX + DW + 72 * k_ + 10, DH + 50 + 110 * k_ + 4, DH + 50 + 110 * k_ + 50, 44, 'stone', 12)
    yt = KH + HH; G = np.array([[(x0 + HW * u, yt + 1.5 * M * v, zw + sd * 60 - sd * 2.3 * M * v) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 7)]); s.grid(G, m['slate'], iid + 9, flip=sd < 0, U=np.stack([G[..., 0], np.linspace(0, 1, 7)[:, None] * 2.75 * M * np.ones((7, 9))], -1))
    for x_, fl in ((x0, False), (x0 + HW, True)):       # brick gable under the roof, so the slope never ends in the air
        W = np.array([[(x_, yt + 1.5 * M * v, zw + sd * ((8 - 2.28 * M * v) * (1 - w) + (-4.6 * M + 2.3 * M * v) * w)) for w in np.linspace(0, 1, 9)] for v in np.linspace(0, .995, 9)]); s.grid(W, m['side'], iid + 14, flip=fl != (sd < 0), U=np.stack([W[..., 2], -W[..., 1]], -1))
    c_ = px(HW - 250); za, zb = sorted((z(-250), z(-480))); box(s, (c_ - 210, yt + 150, za), (c_ + 210, yt + 2.2 * M, zb), m['side'], iid + 10); box(s, (c_ - 235, yt + 2.05 * M, za - 24), (c_ + 235, yt + 2.13 * M, zb + 24), m['stone'], iid + 13); [s.tube([(c_ + o, yt + 2.2 * M, z(-365)), (c_ + o, yt + 2.2 * M + 150, z(-365))], [44, 36], m['stone'], iid + 11, n=12, rn=3) for o in (-130, 0, 130)]
LK, BK, CK = 3.4 * M / 735, .80 * M / 133, .33 * M / 88
def lamp_m(s, m, l): l = round(l * 8) / 8; return m if l >= 1 else dict(m, glass=s.mat(f'glass_{l}', tuple(a * (1 - l) + b * l for a, b in zip((.34, .37, .50), (1, .80, .42))), None, None, 1, 1, lit=.5 * (1 - l), line=.9))
def lamp3(s, m, x, z, iid): s.push(np.eye(3) * LK, (x, KH, z)); _lamp(s, m, 0, 0, iid); s.pop()                  # 3.4 m to the top of the lantern
def _lamp(s, m, x, z, iid, KH=0):
    t = lambda a, b, r0, r1=None, k=1: s.tube([(x, a, z), (x, b, z)], [r0, r1 or r0], m['iron'], iid + k, n=12, rn=3)
    t(KH, KH + 26, 20, 19, 1); t(KH + 26, KH + 130, 12.5, 11, 2); t(KH + 130, KH + 146, 16, 16, 3); t(KH + 146, 590, 7.5, 6.5, 4); t(560, 574, 12, 12, 5); s.tube([(x - 46, 540, z), (x + 46, 540, z)], [3.2, 3.2], m['iron'], iid + 6, n=8, rn=3); [s.ball((x + o, 540, z), 6, m['iron'], iid + 6, n=8) for o in (-48, 48)]
    a = np.linspace(0, 2 * math.pi, 7)[:-1] + .52; G = np.array([[(x + r * math.cos(q), y, z + r * math.sin(q)) for q in a] for y, r in ((592, 19), (680, 33))]); s.grid(G, m['glass'], iid + 7, wrap=True, caps=(True, True)); [s.tube([(x + 19.5 * math.cos(q), 592, z + 19.5 * math.sin(q)), (x + 34 * math.cos(q), 680, z + 34 * math.sin(q))], [1.9, 1.9], m['iron'], iid + 8, n=6, rn=2) for q in a]
    G = np.array([[(x + r * math.cos(q), y, z + r * math.sin(q)) for q in a] for y, r in ((678, 43), (700, 26), (722, 9), (734, 6))]); s.grid(G, m['iron'], iid + 9, wrap=True, caps=(True, True)); s.ball((x, 740, z), 7, m['iron'], iid + 10, n=8)
def barrel3(s, m, x, z, iid): s.push(np.eye(3) * BK, (x, KH, z)); _barrel(s, m, 0, 0, iid); s.pop()                # 80 cm, up to his hip
def _barrel(s, m, x, z, iid, KH=0):
    s.tube([(x, KH + y, z) for y in (0, 34, 66, 100, 132)], [40, 46, 48, 46, 40], m['barrel'], iid + 1, n=24, rn=14); [s.tube([(x, KH + y - 5, z), (x, KH + y + 5, z)], [r, r], m['hoop'], iid + 2 + i, n=24, rn=2) for i, (y, r) in enumerate(((14, 43.5), (40, 48), (94, 48), (120, 43.5)))]; s.tube([(x, KH + 131, z), (x, KH + 133.5, z)], [34, 34], m['wood'], iid + 7, n=20, rn=2)
def cat3(s, m, x, z, yaw, iid, t=0):
    s.push(Rm((0, 1, 0), yaw) * CK, (x, KH, z)); s.tube([(0, 0, -6), (0, 20, -7), (0, 40, -1), (0, 54, 4)], [(20, 24), (21, 23), (15, 16), (9, 10)], m['fur'], iid + 1, n=16, rn=14, round_=(False, True)); s.ball((0, 66, 8), (15, 13, 13), m['fur'], iid + 2, n=16); [s.tube([(q * 8, 74, 7), (q * 11, 88, 6)], [5, .8], m['fur'], iid + 2, n=8, rn=4) for q in (-1, 1)]; [s.ball((q * 6, 67, 18.5), (3.2, 3.8, 2.6), m['eyey'], iid + 3, n=10) for q in (-1, 1)]; s.ball((0, 61, 19.5), (5, 3.6, 4), m['bib'], iid + 4, n=10); s.ball((0, 36, 11), (8, 14, 7), m['bib'], iid + 5, n=12); [s.ball((q * 8, 4, 15), (6, 4.5, 8), m['bib'], iid + 6 + (q > 0), n=10) for q in (-1, 1)]
    w = 8 * math.sin(t * 1.6); s.tube([(12, 6, -20), (34, 7, -18), (46, 12, -4 + w), (42, 16, 10 + w)], [6, 5.5, 5, 3.6], m['fur'], iid + 8, n=10, rn=16, round_=(False, True)); s.pop()
SLOT = ['h', 'h', 'g', 'h', 'h', 'h', 'g', 'h', 'h', 'h']; LW = [HW if k == 'h' else GAP for k in SLOT]; CYC = sum(LW); LAMPX, LX0 = 9.0 * M, 620.0; PROPX, PX0 = 4.2 * M, 4.2 * M * .5 + 20
def street(s, x0, x1, t=0, south=True, far=0):
    """Everything standing between x0 and x1."""
    m = smats(s); G = 100000; kn, ks = ZN + KERB, ZS - KERB; X = np.arange(math.floor(x0 / 100) * 100, x1 + 100, 100.0); Zc = np.linspace(ks if south else 3400, kn, 26 if south else 44); g = np.zeros((len(Zc), len(X), 3)); g[..., 0] = X; g[..., 2] = Zc[:, None]; s.grid(g, m['cob'], G + 1, U=np.stack([g[..., 0], g[..., 2]], -1))
    if far: a, b = (x1, x1 + 30000) if far > 0 else (x0 - 30000, x0); X2 = np.linspace(a, b, 60); g = np.zeros((5, 60, 3)); g[..., 0] = X2; g[..., 2] = np.linspace(ZS, ZN, 5)[:, None]; s.grid(g, m['cob'], G + 1, U=np.stack([g[..., 0], g[..., 2]], -1))
    for sd, zw in ((1, ZN), (-1, ZS)):
        if sd < 0 and not south: continue
        zk = zw + sd * KERB; z = np.linspace(zw, zk, 7); g = np.zeros((7, len(X), 3)); g[..., 0] = X; g[..., 1] = KH; g[..., 2] = z[:, None]; s.grid(g, m['pave'], G + 2, U=np.stack([g[..., 0] / (2.7 * M), (g[..., 2] - zw) / (.75 * M)], -1), flip=sd > 0); g = np.zeros((2, len(X), 3)); g[..., 0] = X; g[0, :, 1] = KH; g[..., 2] = zk; s.grid(g, m['stone'], G + 3, flip=sd < 0); g = g.copy(); g[..., 1] = KH + .3; g[1, :, 2] -= sd * 58; s.grid(g, m['stone'], G + 4, flip=sd > 0)
        c0 = math.floor((x0 - 2000) / CYC) * CYC; x = c0 + (0 if sd > 0 else -2600); i = 0
        while x < x1 + 300:
            k = SLOT[i % 10]; w = LW[i % 10]; iid = G + 1000 + (int((x + 1e7) // 300) % 9000) * 32 + (16 if sd < 0 else 0)
            if x + w > x0 - 50:
                if k == 'h': front_house(s, m, x, (i + (0 if sd > 0 else 2)) % 10, sd, zw, iid)
                else:
                    za, zb = sorted((zw, zw - sd * 1800)); top = KH + HH; box(s, (x - 1, KH, za), (x, top, zb), m['side'], iid, 'r'); box(s, (x + w, KH, za), (x + w + 1, top, zb), m['side'], iid + 1, 'l'); g = np.array([[(a, KH, b) for a in np.linspace(x, x + w, 9)] for b in np.linspace(zw, zw - sd * 4600, 30)]); s.grid(g, m['cob'], iid + 2, U=np.stack([g[..., 0], g[..., 2]], -1), flip=sd > 0) if sd < 0 else s.grid(g, m['cob'], iid + 2, U=np.stack([g[..., 0], g[..., 2]], -1))
                    for j, (o, wd, h, d) in enumerate(((-900, 1100, 2150, 3000), (150, 1250, 2500, 3500), (1350, 1100, 2000, 3200), (2400, 1100, 2350, 3600))): a = x + o; zz = zw - sd * d; box(s, (a, 0, min(zz, zz - sd * 200)), (a + wd, h, max(zz, zz - sd * 200)), m[f'f{j % 3}'], iid + 3 + j, 'f' if sd > 0 else 'b', uv=lambda u, v: np.stack([u, 1 - v], -1)); s.grid(np.array([[(a - 30 + (wd + 60) * u, h + 420 * v, zz - sd * 420 * v) for u in (0, 1)] for v in (0, 1)]), m['slate'], iid + 8 + j, flip=sd < 0)
            x += w; i += 1
        for j in range(math.floor((x0 - 900) / LAMPX), math.ceil(x1 / LAMPX) + 1):
            lx = LX0 + j * LAMPX + (0 if sd > 0 else LAMPX / 2)
            if x0 - 200 < lx < x1 + 200: lamp3(s, lamp_m(s, m, LAMP(sd, j)), lx, zk - sd * 130, G + 500 + (j % 8) * 16 + (8 * 16 if sd < 0 else 0))
        for j in range(math.floor((x0 - 900) / PROPX), math.ceil(x1 / PROPX) + 1):
            bx = PX0 + j * PROPX + (0 if sd > 0 else PROPX / 2)
            if x0 - 200 < bx < x1 + 200: (barrel3 if j % 2 == 0 else lambda *a: cat3(*a[:4], .4 if sd > 0 else 2.7, a[4], t))(s, m, bx, zw + sd * 150, G + 800 + (j % 8) * 10 + (80 if sd < 0 else 0))
def lamp_glow(I, cam, x0, x1, south=True, depth=None):
    """Soft light around each lantern, added on the picture."""
    Hd, Wd = I.shape[:2]; eye, tgt, fl, _ = cam; eye = np.asarray(eye, float); fw = unit(np.asarray(tgt, float) - eye); up = V(0, 1, 0) if abs(fw[1]) < .995 else V(0, 0, 1); r = unit(np.cross(fw, up)); u = np.cross(r, fw)
    for sd, zw in ((1, ZN), (-1, ZS)):
        if sd < 0 and not south: continue
        for j in range(math.floor((x0 - 900) / LAMPX), math.ceil(x1 / LAMPX) + 1):
            p = V(LX0 + j * LAMPX + (0 if sd > 0 else LAMPX / 2), KH + 636 * LK, zw + sd * (KERB - 130)) - eye; z = p @ fw; lv = LAMP(sd, j)
            if z < 60 or lv <= 0: continue
            cx, cy = Wd / 2 + fl * Wd * (p @ r) / z, Hd / 2 - fl * Wd * (p @ u) / z; R = 620 * fl * Wd / z; a0, a1, b0, b1 = int(max(0, cx - R)), int(min(Wd, cx + R)), int(max(0, cy - R)), int(min(Hd, cy + R))
            if a0 >= a1 or b0 >= b1: continue
            yy, xx = np.ogrid[b0:b1, a0:a1]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / R; g = (.50 * np.clip(1 - d, 0, 1) ** 2.2 + .45 * np.clip(1 - d * 3.2, 0, 1) ** 1.5) * math.exp(-z / 16000) * lv; g = g if depth is None else g * np.where(depth[b0:b1, a0:a1] < z - 90, .22, 1); q = np.array([1, .70, .34], np.float32) * g[..., None].astype(np.float32); I[b0:b1, a0:a1] = 1 - (1 - I[b0:b1, a0:a1]) * (1 - q)
    return I
