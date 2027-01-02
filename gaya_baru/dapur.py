"""Cottage kitchen about 1750, in metres (M = 384 units): the dog runs in the wheel, the wheel drives the rope, the rope turns the spit, and the cook bastes the joint.
Axes: x along the hearth, y up, z out of the back wall. The wheel hangs on the right-hand wall, so its axle lies the same way as the spit."""
import subprocess, time; from random import Random; import kit as KIT; import man as MAN
from street import M, _img, scaled, box; from toon import *; from kit import *; from kit import cairo
import sys; from orang import *; from anjing import *
CAST['juru_masak'] = look(wear='dress', dress='#7a5a3e', dress_tex='stripe', apron_on=1, apron='#efe6d2', shawl=1, coat='#ece2cf', coat_tex='linen', neck='none', hat='bonnet', scarf='#3f6b7a', scarf_tex='linen', hairdo='bun', hair='#b0643a', beard='none', wide=1.06, belly=10, bust=13, hips=12, limb=1.06, cheek=4, jaw=1.02, nose=.78, brow=.6, lips=.8, lash=1, eyes=1.05, size=.94, skin='#f3c19c', boot='#3f2c22')
RX, CH = 800.0, 1130.0                 # right wall, ceiling (2.9 m)
SX, SY, SZ = 150.0, 285.0, 95.0        # middle of the joint
WC = V(686, 838, 205); WR, WIN, WD = 158.0, 143.0, 84.0      # the wheel: 78 cm across, 22 cm deep, after one in the Welsh folk museum
RH, RP, PX_ = 24.0, 66.0, 754.0        # groove on the wheel's hub, groove on the spit, where the rope runs
TURN = 2 * math.pi * .50               # the wheel: half a turn a second
VT = TURN * WIN; DK = .88              # speed of the treads; size of the dog
spin = lambda t: TURN * t; roast = lambda t: TURN * RH / RP * t
e5 = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1, max(0, x)))
CUT = (5.0, 8.2, 12.2, 16.2)
def stones(c, x, y, w, h, base, seed, sz=92):
    rng = Random(seed); c.save(); c.rectangle(x, y, w, h); c.clip(); c.set_source_rgba(*dk(base, .42)); c.paint(); yy = y
    while yy < y + h:
        hh = sz * rng.uniform(.5, .74); xx = x - rng.random() * sz
        while xx < x + w:
            ww = sz * rng.uniform(.75, 1.5); j = lambda k=5: rng.uniform(-k, k); pts = [(xx + 5 + j(), yy + 5 + j()), (xx + ww / 2, yy + 3 + j(3)), (xx + ww - 5 + j(), yy + 5 + j()), (xx + ww - 3, yy + hh / 2), (xx + ww - 6 + j(), yy + hh - 5 + j()), (xx + ww / 2, yy + hh - 3 + j(3)), (xx + 6 + j(), yy + hh - 5 + j()), (xx + 3, yy + hh / 2)]
            col = mix(dk(base, rng.uniform(.8, 1.15)), rng.choice([(.5, .44, .40), (.62, .5, .36), (.38, .36, .40)]), rng.random() * .4); shape(c, lambda c: smooth(c, pts), col, 'stone', 1.3, rng.uniform(.8, 1.3), lw=2.4, shade=(0, yy + hh * .4, 0, yy + hh, .42), light=(0, yy + hh * .4, 0, yy, .24)); xx += ww
        yy += hh
    KIT.tex(c, 'grime', 1, 2.2); c.restore()
def textures3():
    MAN.textures(); dog_tex(); P = 1.15
    s, c = _img(900 * P, 1100 * P); c.scale(P, P); stones(c, 0, 0, 900, 1100, hx('#a08f78'), 5, 84); surf_tex('batu', s)
    s, c = _img(700, 700); bricks(c, 0, 0, 700, 700, hx('#7d4a36'), 9, 64, 24); surf_tex('bata', s)
    n = 1100; s, c = _img(n, n); rng = Random(8); c.set_source_rgba(.17, .13, .12, 1); c.paint(); y = 0      # flagstones
    for h in (150, 120, 170, 130, 160, 140, 110, 120):
        x = -rng.uniform(0, 120)
        while x < n:
            w = rng.uniform(150, 300); col = mix(dk(hx('#a58a6c'), rng.uniform(.80, 1.12)), rng.choice([(.45, .40, .42), (.58, .46, .34)]), rng.random() * .4); pth = lambda c: rr(c, x + 4, y + 4, w - 8, h - 8, 11); shape(c, pth, col, 'stone', 1.3, 1.2, lw=2.6, shade=(0, y + h * .5, 0, y + h, .28), light=(0, y + h * .4, 0, y, .22))
            if rng.random() < .35: taper(c, [(x + w * .2, y + h * .2), (x + w * .45, y + h * .5), (x + w * .6, y + h * .9)], 2.6, a=.5)
            x += w
        y += h
    KIT.tex(c, 'grime', 1, 2); surf_tex('ubin', s)
    s, c = _img(1000, 1100); c.set_source_rgba(*hx('#cfa877')); c.paint(); KIT.tex(c, 'plaster', 1, 1.6); KIT.tex(c, 'grime', 1, 2.4); rng = Random(4)
    for _ in range(7): x, y = rng.uniform(60, 940), rng.uniform(60, 900); c.save(); pts = [(x, y)]; [pts.append((pts[-1][0] + rng.uniform(-26, 26), pts[-1][1] + rng.uniform(22, 50))) for _ in range(4)]; taper(c, pts, 3.2, a=.5); c.restore()
    surf_tex('dinding', s)
    s, c = _img(256, 256); rng = Random(2)                                                                    # crust of the joint: fat, char, strings of muscle
    for _ in range(46): x, y = rng.uniform(0, 256), rng.uniform(0, 256); [taper(c, [(x + dx - 20, y), (x + dx, y + rng.uniform(-5, 5)), (x + dx + 22, y + 3)], rng.uniform(3, 8), rng.choice([(.30, .10, .06, 1), (.96, .78, .48, 1), (.45, .16, .08, 1)]), rng.uniform(.35, .7)) for dx in (-256, 0, 256)]
    surf_tex('kulit', s)
    s, c = _img(128, 128)                                                                                     # wickerwork
    for j in range(8):
        for i in range(5): x = i * 32 + (j % 2) * 16 - 16; c.set_source_rgba(.25, .14, .06, .55); rr(c, x + 1, j * 16 + 1, 30, 14, 6); c.set_line_width(2.6); c.stroke(); c.set_source_rgba(1, .9, .65, .30); rr(c, x + 5, j * 16 + 3, 20, 4, 2); c.fill()
    surf_tex('anyaman', s)
    s, c = _img(300, 420); c.set_source(lin(0, 0, 0, 420, (0, hx('#33406e')), (.55, hx('#c97f6c')), (.72, hx('#f3b673')), (1, hx('#f6cf8b')))); c.paint(); shape(c, lambda c: smooth(c, [(-20, 440), (-20, 330), (70, 300), (160, 335), (240, 300), (330, 325), (330, 440)]), hx('#56663f'), lw=3); surf_tex('luar', s)
def mats3(s):
    q = lambda n, col, tex=None, sc=1 / 220, **k: s.mat('d_' + n, hx(col)[:3], k.pop('back', None) or dk(hx(col), .5), tex, k.pop('amt', 1), sc, **k); U = 1 / 1.0
    return dict(batu=q('batu', '#ffffff', 'batu', 1 / 900, lit=.75), bata=q('bata', '#ffffff', 'bata', 1 / 500, lit=.6), ubin=q('ubin', '#ffffff', 'ubin', 1 / 1100, lit=.85), dinding=q('dinding', '#ffffff', 'dinding', 1 / 1000, lit=.8), atap=q('atap', '#e9ddd0', 'dinding', 1 / 1000, lit=.5, gloss=-1), balok0=q('balok0', '#7d5433', 'woodv', 1 / 240, gloss=-1), luar=q('luar', '#ffffff', 'luar', 1, lit=0, line=.5), balok=q('balok', '#6a4529', 'wood', 1 / 240), balokv=q('balokv', '#6a4529', 'woodv', 1 / 240), kayu=q('kayu', '#8d6138', 'wood', 1 / 200), kayuv=q('kayuv', '#8d6138', 'woodv', 1 / 200), pinus=q('pinus', '#b98a52', 'wood', 1 / 160), pinus2=q('pinus2', '#a2763f', 'woodv', 1 / 160), besi=q('besi', '#4b4a50', 'stone', 1 / 160, gloss=.35), timah=q('timah', '#a9adb2', 'stone', 1 / 200, gloss=.55), tembaga=q('tembaga', '#c26f3e', 'stone', 1 / 220, gloss=.55), tanah=q('tanah', '#b5683f', 'stone', 1 / 180, gloss=.25), krem=q('krem', '#d9cba6', 'stone', 1 / 180, gloss=.3), biru=q('biru', '#6f8b9c', 'stone', 1 / 180, gloss=.3),
        tali=q('tali', '#cfa566', 'wool', 1 / 60), daging=q('daging', '#9a5a2e', 'kulit', 1 / 250, gloss=.6), lemak=q('lemak', '#f0c983', 'kulit', 1 / 260, gloss=.6, amt=.35), potong=q('potong', '#b5503f', 'kulit', 1 / 300, gloss=.3, amt=.5), tetes=q('tetes', '#f7c75c', lit=.2, line=0), tulang=q('tulang', '#f1e4c8', gloss=.3), benang=q('benang', '#f0dfb8'), cair=q('cair', '#f0b64a', lit=.35, gloss=.8, line=.7), roti=q('roti', '#c98f4e', 'stone', 1 / 160), telur=q('telur', '#efdcc0', gloss=.3), kain=q('kain', '#b9574c', 'check', 1 / 130), anyam=q('anyam', '#b98b50', 'anyaman', 1 / 70), api1=q('api1', '#f0641e', lit=0, line=.35, gloss=0), api2=q('api2', '#fb9a2c', lit=0, line=0, gloss=0), api3=q('api3', '#ffe07a', lit=0, line=0, gloss=0), bara=q('bara', '#e2481c', lit=0, line=.8, gloss=0), arang=q('arang', '#3d2a24', 'woodv', 1 / 90, lit=.6), hijau=q('hijau', '#6d7c45', 'wool', 1 / 90), ungu=q('ungu', '#8a6aa8'), ham=q('ham', '#9c4435', 'kulit', 1 / 260, gloss=.35, amt=.6), gelap=q('gelap', '#3b241c', lit=.3))
def quad(s, o, u, v, mat, iid, nu=14, nv=12, su=1.0, sv=1.0, u0=0.0, v0=0.0):
    """Flat piece of wall: corner o, sides u and v; the texture runs in units."""
    o, u, v = (np.array(a, float) for a in (o, u, v)); a, b = np.linspace(0, 1, nu), np.linspace(0, 1, nv); G = o + a[None, :, None] * u + b[:, None, None] * v; Lu, Lv = np.linalg.norm(u), np.linalg.norm(v); s.grid(G, mat, iid, U=np.stack([(u0 + a[None] * Lu) * su * np.ones((nv, 1)), (v0 + (1 - b[:, None]) * Lv) * sv * np.ones((1, nu))], -1))
def turned(s, prof, at, mat, iid, n=24, rn=24, smooth=True, up=(0, 0, 1), d=V(0, 1, 0)): s.tube([np.asarray(at, float) + np.asarray(d, float) * h for h, _ in prof], [r for _, r in prof], mat, iid, n=n, rn=rn, smooth=smooth, up=up)
def room(s, m, t):
    W = lambda k: (400 + k) << 8; P = 1.15; x0, x1 = -1500, RX
    quad(s, (x0, 0, 1900), (x1 - x0, 0, 0), (0, 0, -2040), m['ubin'], W(0), 22, 20)
    for a, b, k in ((x0, -250, 1), (550, x1, 2)): quad(s, (a, 0, -120), (b - a, 0, 0), (0, CH, 0), m['dinding'], W(k), u0=a + 1500)
    quad(s, (RX, 0, -120), (0, 0, 2020), (0, CH, 0), m['dinding'], W(3), 20, 12, u0=300); quad(s, (x0 + 380, 0, 1900), (0, 0, -2020), (0, CH, 0), m['atap'], W(4), 20, 12, u0=100)
    quad(s, (x0, CH, -120), (x1 - x0, 0, 0), (0, 0, 2020), m['atap'], W(5), 18, 18)
    for i, x in enumerate(range(-1380, 760, 330)): box(s, (x, CH - 96, -120), (x + 84, CH, 1900), m['balok0'], W(6) + i, 'dlrf')
    box(s, (x0, CH - 140, -120), (x1, CH - 96, -60), m['balok0'], W(7), 'dfu')
    # chimney breast with the hearth
    B = lambda a, b, y0, y1, k: box(s, (a, y0, -120), (b, y1, 0), m['batu'], W(8) + k, 'flru'); uvb = None
    B(-250, -150, 0, 500, 0); B(450, 550, 0, 500, 1); B(-250, 550, 500, CH, 2)
    box(s, (-150, 0, -300), (450, 500, -299), m['bata'], W(9), 'f'); box(s, (-151, 0, -300), (-148, 500, -1), m['bata'], W(9) + 1, 'r'); box(s, (448, 0, -300), (451, 500, -1), m['bata'], W(9) + 2, 'l'); quad(s, (-150, 500, -300), (600, 0, 0), (0, 0, 300), m['gelap'], W(9) + 3, 4, 4)
    box(s, (-280, 0, -300), (580, 15, 235), m['batu'], W(10), 'uflr'); box(s, (-285, 500, 0), (585, 584, 46), m['balok'], W(11), 'ufdlr'); box(s, (-300, 584, 0), (600, 600, 84), m['kayu'], W(12), 'ufdlr')
    # back wall, left: window, shelf, pans; over the mantel: plates and jug
    def window(o, u, k): n = np.cross(u, V(0, 1, 0)); n = n; q = lambda a, b, d: o + u * a + V(0, b, 0) + n * d; quad(s, q(0, 0, 6), u * 300, (0, 400, 0), m['luar'], W(k), 3, 3, su=1 / 300, sv=1 / 400); [s.tube([q(a, b, 12), q(c_, d, 12)], [(w_, 12)] * 2, m['kayuv'], W(k) + 1 + i, n=4, rn=3, up=n, sq=9, smooth=False) for i, (a, b, c_, d, w_) in enumerate([(-10, -12, -10, 412, 17), (310, -12, 310, 412, 17), (-26, 410, 326, 410, 17), (-26, -10, 326, -10, 17)] + [(75 * j, 0, 75 * j, 400, 5) for j in (1, 2, 3)] + [(0, 100 * j, 300, 100 * j, 5) for j in (1, 2, 3)])]; s.tube([q(-44, -28, 24), q(344, -28, 24)], [(9, 34)] * 2, m['kayu'], W(k) + 20, n=4, rn=3, up=n, sq=9, smooth=False)
    window(V(-640, 430, -120), V(1, 0, 0), 13); window(V(x0 + 380, 400, 900), V(0, 0, -1), 14)
    box(s, (-690, 300, -120), (-270, 314, -40), m['kayu'], W(15), 'ufdlr')
    for i, (x, h, r_, k) in enumerate(((-650, 78, 30, 'krem'), (-572, 96, 28, 'tanah'), (-492, 64, 34, 'biru'), (-408, 88, 28, 'krem'), (-322, 70, 32, 'tanah'))): turned(s, [(0, r_ * .8), (6, r_), (h * .7, r_), (h * .86, r_ * .78), (h * .9, r_ * .84)], (x, 314, -82), m[k], W(16) + 3 * i); turned(s, [(0, r_ * .86), (7, r_ * .9), (12, r_ * .3), (20, r_ * .3)], (x, 314 + h * .9, -82), m['kain' if i % 2 else 'kayu'], W(16) + 3 * i + 1)
    for i, x in enumerate((-215, 20, 470)): c = V(x, 600 + 62, 26); d = unit(V(0, .22, 1)); turned(s, [(0, 20), (4, 40), (9, 60), (12, 62), (13, 58), (9, 40), (8, 1)], c, m['timah'], W(17) + i, n=34, rn=20, smooth=False, d=d, up=(1, 0, 0))
    turned(s, [(0, 26), (8, 34), (44, 42), (84, 26), (106, 22), (116, 27)], (-95, 600, 38), m['tanah'], W(18), n=26); s.tube([(-60, 690, 38), (-32, 680, 38), (-34, 640, 38), (-58, 626, 38)], [6, 7, 7, 5], m['tanah'], W(18) + 1, n=10, rn=16); turned(s, [(0, 24), (5, 24), (10, 7), (60, 6), (64, 14), (70, 12)], (150, 600, 40), m['tembaga'], W(18) + 2, smooth=False); turned(s, [(0, 8), (62, 7)], (150, 664, 40), m['telur'], W(18) + 3, n=12)
    for i, (x, r_) in enumerate(((-860, 66), (-745, 50))): c = V(x, 800, -112 if x < -250 else 4); z = V(0, 0, 1); turned(s, [(0, r_ * .88), (14, r_), (16, r_ * .94), (4, r_ * .84), (3, 1)], c, m['tembaga'], W(19) + 2 * i, n=34, rn=18, smooth=False, d=z, up=(1, 0, 0)); s.tube([c + V(0, r_, 10), c + V(0, r_ + 110, 10)], [(7, 4), (9, 4)], m['besi'], W(19) + 2 * i + 1, n=8, rn=4)
    # things hung from the beams
    sw = lambda p: 5 * math.sin(t * 1.3 + p)
    for i, (x, z) in enumerate(((-560, 150), (-215, 190))): o = V(x, CH - 96, z); w = V(sw(i), 0, 0); s.tube([o, o + V(0, -64, 0) + w * .5], [2, 2], m['tali'], W(20) + 2 * i, n=6, rn=4); b = o + V(0, -60, 0) + w * .5; turned(s, [(0, 7), (20, 11), (60, 17), (104, 40), (146, 50), (184, 38), (200, 10)], b, m['ham'], W(20) + 2 * i + 1, n=22, d=unit(V(0, -1, 0) + w * .01)); [s.tube([b + V(r_ * math.cos(a), -h, r_ * math.sin(a)) + w * h * .008 for a in np.linspace(0, 6.3, 15)], [1.6] * 15, m['benang'], W(20) + 8, n=5, rn=24) for h, r_ in ((100, 40), (140, 51), (172, 45))]
    for i, x in enumerate((-430, -385, -340)):
        o = V(x, CH - 96, 170); w = sw(2 + i); s.tube([o, o + V(0, -26, 0)], [2, 2], m['tali'], W(21) + i, n=6, rn=3)
        for j in range(9): a = j * .7; r_ = 9 + 16 * (j % 3) / 2; e = o + V(r_ * math.cos(a) + w * .7, -104 - 9 * (j % 4), r_ * math.sin(a)); s.tube([o + V(0, -24, 0), (o + e) / 2 + V(0, -12, 0), e], [2.2, 3.4, 1.8], m['hijau'], W(21) + 4 + i, n=6, rn=7); s.ball(e, (4.5, 8, 4.5), m[('ungu', 'tembaga', 'krem')[i]], W(21) + 8 + i, n=8)
def hearth(s, m, t):
    W = lambda k: (430 + k) << 8; rng = Random(3)
    for i, (x, z, a, l) in enumerate(((20, -150, .12, 270), (40, -105, -.10, 260), (70, -130, .5, 190))): y = 42 + 34 * (i == 2); d = V(math.cos(a) * l, 8 * (i == 2), -math.sin(a) * l); s.tube([(x, y, z), np.array((x, y, z)) + d], [23, 21], m['arang'], W(0) + 2 * i, n=14, rn=8, round_=(True, True)); [s.ink([np.array((x, y, z)) + d * k + V(0, 20, 12), np.array((x, y, z)) + d * (k + .12) + V(0, 15, 17)], 4, (0, .7, .7), mat=m['bara'], lift=1) for k in (.15, .4, .65, .82)]
    for i in range(34): x, z = rng.uniform(-20, 330), rng.uniform(-190, -60); g = .5 + .5 * math.sin(t * 3 + i * 1.7); s.ball((x, 20 + rng.uniform(0, 8), z), (rng.uniform(9, 17), 9, 11), m['bara' if g > .35 else 'arang'], W(1) + i % 8, n=9)
    for sd in (0, 1): x = -25 + 350 * sd; s.tube([(x, 15, -40), (x, 120, -40)], [(8, 8), (7, 7)], m['besi'], W(2) + sd, n=10, rn=4); s.ball((x, 130, -40), 13, m['besi'], W(2) + sd, n=14); s.tube([(x, 24, -40), (x, 24, -200)], [7, 7], m['besi'], W(2) + sd, n=10, rn=4)
    def tongue(x, z, h, w, p, k):      # one flame: three skins, each thinner and brighter, blown about by slow noise
        f = lambda q: math.sin(t * 5.1 + p + q * 3.2) * .6 + math.sin(t * 8.7 + p * 2.3 + q * 5) * .4; hh = h * (1 + .16 * math.sin(t * 6.3 + p * 1.7) + .08 * math.sin(t * 11 + p))
        for j, (mt, kh, kw, dz) in enumerate((('api1', 1, 1, 0), ('api2', .78, .74, 11), ('api3', .50, .46, 20))): q = np.linspace(0, 1, 7); C = [V(x + f(v) * 17 * v ** 1.3, 38 + hh * kh * v, z + dz * (1 - v * .5)) for v in q]; s.tube(C, [(w * kw * r_, 15 * kw * r_ + 2) for r_ in (.62, 1, .96, .72, .46, .22, .02)], m[mt], W(3) + 4 * k + j, n=14, rn=22)
    for k, (x, z, h, w, p) in enumerate(((150, -130, 345, 78, 0), (62, -140, 270, 64, 2.1), (246, -135, 285, 66, 4.4), (-14, -120, 165, 46, 1.2), (318, -122, 180, 48, 3.3), (100, -90, 190, 48, 5.6), (210, -92, 205, 50, .7))): tongue(x, z, h, w, p, k)
    for i in range(16): u = (t * (.32 + .03 * (i % 5)) + i * .37) % 1; s.ball((40 + (i * 53) % 240 + 26 * math.sin(t * 2 + i * 2.1) * u, 120 + 370 * u, -110 + 60 * math.sin(i) * u), 3.6 * (1 - u) + .8, m['api2' if i % 2 else 'api3'], W(5), n=6)
def machine(s, m, t):
    """The wheel, the rope, the spit, the joint. Everything turns by one angle."""
    W = lambda k: (450 + k) << 8; A, B = spin(t), roast(t); xa, xb = WC[0] - WD / 2, WC[0] + WD / 2; on = lambda r_, a, x: V(x, WC[1] + r_ * math.cos(a), WC[2] + r_ * math.sin(a))
    th = np.linspace(0, 2 * math.pi, 73)[:-1]
    for k, x in enumerate((xa, xb - 9)):                                   # two rims, each of four sawn pieces
        G = np.stack([np.stack([on(r_, a + A, x + dx) for a in th]) for r_, dx in ((WR, 0), (WR, 9), (WIN - 3, 9), (WIN - 3, 0), (WR, 0))]); U = np.stack([np.tile(np.append(th, 2 * math.pi) * 150, (5, 1)), np.tile(np.array([0, 9, 24, 33, 48.])[:, None], (1, 73))], -1)
        for j in range(4): s.grid(G[j:j + 2], m['pinus'], W(0) + k, wrap=True, U=U[j:j + 2], flip=True)
        for j in range(4): a = A + j * math.pi / 2; X = x - .4 if k == 0 else x + 9.4; s.ink([on(WIN - 2, a, X), on(WR, a + .03, X)], 2.6, (-1 if k == 0 else 1, 0, 0), taper=False, lift=.5); [s.ball(on((WR + WIN) / 2, a + o, X), (2, 3, 3), m['besi'], W(2), n=8) for o in (-.10, .13)]
    for i in range(30):                                                    # treads, with gaps
        a = A + i * 2 * math.pi / 30; w = .078; p = [on(WIN + 5, a - w, xa + 4), on(WIN + 5, a + w, xa + 4)]; G = np.array([[on(r_, a + q, x) for q in (-w, w)] for r_, x in ((WIN, xa + 9), (WIN, xb - 9))]); s.grid(G, m['pinus2'], W(3) + i % 2, flip=False); G2 = np.array([[on(WIN + 7, a + q, x) for q in (-w, w)] for x in (xa + 9, xb - 9)]); s.grid(G2, m['pinus2'], W(3) + i % 2, flip=True); [s.grid(np.array([[on(r_, a + q, x) for x in (xa + 9, xb - 9)] for r_ in (WIN, WIN + 7)]), m['pinus2'], W(3) + i % 2, flip=f_) for q, f_ in ((-w, True), (w, False))]
    for i in range(6): a = A + i * math.pi / 3; s.tube([on(14, a, xb - 5), on(WIN, a, xb - 5)], [(7, 4), (5.5, 4)], m['pinus'], W(4) + i % 2, n=8, rn=4, up=(1, 0, 0))
    X = V(1, 0, 0); turned(s, [(-8, 26), (4, 26)], (xb, WC[1], WC[2]), m['kayuv'], W(5), n=24, d=X, up=(0, 1, 0)); turned(s, [(0, RH + 6), (4, RH + 6), (8, RH), (14, RH), (18, RH + 6), (22, RH + 6)], (PX_ - 11, WC[1], WC[2]), m['kayu'], W(6), n=26, smooth=False, d=X, up=(0, math.cos(A), math.sin(A))); s.tube([(xb - 14, WC[1], WC[2]), (RX, WC[1], WC[2])], [7, 7], m['besi'], W(7), n=12, rn=3)
    box(s, (RX - 20, WC[1] - 70, WC[2] - 34), (RX, WC[1] + 70, WC[2] + 34), m['balokv'], W(8), 'ludfb'); s.ball((xb - 15, WC[1], WC[2]), (4, 9, 9), m['besi'], W(7), n=12)
    # rope: round both grooves, tangent to each, its strands creeping along with it
    c1, c2 = np.array([WC[1], WC[2]]), np.array([SY, SZ]); d = c2 - c1; L = np.linalg.norm(d); d = d / L; g = math.acos((RH - RP) / L); r1 = np.array([d, [-d[1], d[0]]]); pt = lambda c, R_, sg: c + R_ * (d * math.cos(g) + sg * r1[1] * math.sin(g)); a0 = math.atan2(d[1], d[0]); q = []
    q += [c1 + RH * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(a0 + g, a0 + 2 * math.pi - g, 16)]; e1 = q[-1]; f1 = c2 + RP * np.array([math.cos(a0 - g), math.sin(a0 - g)]); q += [e1 + (f1 - e1) * v for v in np.linspace(.05, .95, 12)]; q += [c2 + RP * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(a0 - g, a0 + g, 20)]; q += [q[-1] + (q[0] - q[-1]) * v for v in np.linspace(.05, 1, 13)]
    Q = np.array([(PX_, y, z) for y, z in q]); s.tube(Q, [4.6] * len(Q), m['tali'], W(9), n=8, rn=150, smooth=False, up=(1, 0, 0)); cum = np.append(0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))); tot = cum[-1]; at_ = lambda u: np.array([np.interp(u % tot, cum, Q[:, j]) for j in range(3)])
    for i in range(int(tot // 17)): u = (i * tot / int(tot // 17) + A * RH * ROPE) % tot; p0, p1 = at_(u), at_(u + 9); k = V(-1, 0, 0); s.ink([p0 + k * 4.2 + V(0, 0, -2.4), p1 + k * 4.2 + V(0, 0, 2.4)], 1.8, k, n=4, lift=1.0, taper=False)
    # spit
    s.tube([(-205, SY, SZ), (PX_ + 16, SY, SZ)], [6.5, 6.5], m['besi'], W(10), n=10, rn=4); turned(s, [(0, RP + 7), (4, RP + 7), (8, RP), (14, RP), (18, RP + 7), (22, RP + 7)], (PX_ - 11, SY, SZ), m['kayu'], W(11), n=34, smooth=False, d=X, up=(0, math.cos(B), math.sin(B)))
    for i in range(4): a = B + i * math.pi / 2; p = V(PX_ - 12, SY + 36 * math.cos(a), SZ + 36 * math.sin(a)); s.ball(p, (2.5, 15, 15), m['gelap'], W(11) + 1, n=14)
    s.tube([(-205, SY, SZ), (-222, SY, SZ), (-222, SY + 34 * math.cos(B), SZ + 34 * math.sin(B)), (-250, SY + 34 * math.cos(B), SZ + 34 * math.sin(B))], [6, 6, 6, 7], m['besi'], W(12), n=10, rn=20, smooth=False)
    for i, x in enumerate((-120, 420)): s.tube([(x, 15, SZ), (x, SY - 12, SZ)], [7, 6], m['besi'], W(13) + i, n=10, rn=4); s.tube([(x, SY + 10, SZ - 15), (x, SY - 6, SZ - 14), (x, SY - 13, SZ), (x, SY - 6, SZ + 14), (x, SY + 10, SZ + 15)], [4.5] * 5, m['besi'], W(13) + i, n=8, rn=16); s.tube([(x, 20, SZ - 44), (x, 24, SZ), (x, 20, SZ + 44)], [6, 8, 6], m['besi'], W(13) + i, n=8, rn=10)
    # the joint: lumpy, a ridge of fat on one side, tied with string, the bone out at one end
    R_ = Rm((1, 0, 0), B); s.push(R_, (SX, SY, SZ)); pr = [(-150, 40), (-144, 58), (-112, 82), (-58, 94), (0, 88), (48, 70), (92, 47), (128, 30), (152, 22)]; C = cr(np.array(pr, float), 40); ph = np.linspace(0, 2 * math.pi, 41)[:-1]; G = np.stack([np.stack([V(x, (r_ * (1 + .07 * math.cos(2 * a + .6) + .05 * math.sin(3 * a + x * .03))) * math.cos(a), (r_ * (1 + .07 * math.cos(2 * a + .6) + .05 * math.sin(3 * a + x * .03))) * .94 * math.sin(a)) for a in ph]) for x, r_ in C]); s.grid(G, m['daging'], W(14), wrap=True, caps=(True, True), flip=False, U=np.stack([np.tile(C[:, :1], (1, 41)), np.tile(np.append(ph, 2 * math.pi) * 80, (40, 1))], -1))
    for x_, r_, f_ in ((-151, 42, True),): s.grid(np.stack([np.stack([V(x_ + (-.4 if x_ < 0 else .4) * k_, r_ * q_ * math.cos(a), r_ * q_ * math.sin(a)) for a in ph]) for k_, q_ in enumerate((1.0, .84))]), m['lemak'], W(14) + 2, wrap=True, flip=not f_); s.grid(np.stack([np.stack([V(x_ + (-1 if x_ < 0 else 1), r_ * q_ * math.cos(a), r_ * q_ * .94 * math.sin(a)) for a in ph]) for q_ in (.86, .01)]), m['potong'], W(14) + 3, wrap=True, flip=not f_)
    surf = lambda x, a, o=0: (lambda r_: V(x, (r_ * (1 + .07 * math.cos(2 * a + .6) + .05 * math.sin(3 * a + x * .03)) + o) * math.cos(a), (r_ * (1 + .07 * math.cos(2 * a + .6) + .05 * math.sin(3 * a + x * .03)) + o) * .94 * math.sin(a)))(float(np.interp(x, C[:, 0], C[:, 1])))
    s.grid(np.stack([np.stack([surf(x, .2 + w_ * q * (1 - .55 * abs(x / 130) ** 3), 5 * math.cos(q * 1.5)) for q in np.linspace(-1, 1, 12)]) for x in np.linspace(-126, 122, 26) for w_ in (.72 + .14 * math.sin(x * .07),)]), m['lemak'], W(14) + 1, flip=False)
    for i, x in enumerate((-96, -40, 16, 66)): s.tube([surf(x + 3 * math.sin(a * 2), a, 2.4) for a in np.append(ph, 2 * math.pi)], [3] * 41, m['benang'], W(15) + i, n=6, rn=60)
    s.tube([(140, 12, 0), (176, 15, 0), (198, 17, 0)], [13, 11, 14], m['tulang'], W(16), n=14, rn=10, round_=(True, True)); s.ball((204, 27, 4), 11, m['tulang'], W(16), n=12); s.ball((206, 9, -4), 10, m['tulang'], W(16), n=12); [s.tube([(x, 0, 0), (x + 0.1, 86 if x < 0 else 62, 8)], [4, 3], m['besi'], W(17), n=6, rn=3) for x in (-146,)]; s.pop()
ROPE = 1.0
# ---------- the cook ----------
CB = V(384, 0, 356); CF = math.atan2(SX + 10 - CB[0], SZ - CB[2]) + .42; LADLE = 304.0
def ladle(t):
    """-> middle of the bowl, direction from the bowl up the handle, hand, k (0 = at the pan, 1 = over the joint), how far it is tipped, fat in it, pouring?
    The hand leads: it has a path of its own, the handle swings out round the joint, and the bowl is wherever the handle puts it."""
    u = t % 7.0; sm = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x))); lift, pour, back = sm((u - .95) / 1.45), e5((u - 2.35) / .5) * (1 - e5((u - 3.6) / .45)), sm((u - 3.9) / 1.5); dip = math.exp(-((u - .75) / .30) ** 2); k = lift * (1 - back); hump = 4 * k * (1 - k); swing = hump ** 1.5; rise = math.sin(math.pi * min(1, k / .42))
    b0, b1 = V(222, 78 - 26 * dip, 138), V(165 + 30 * math.sin((u - 2.95) * 1.5) * pour, 428, 112); d0, d1 = unit(V(310, 436, 392) - b0), unit(V(350, 400, 322) - b1); h0, h1 = b0 + d0 * LADLE * .90, b1 + d1 * LADLE * .78
    hand = h0 * (1 - k) + h1 * k + HUMP_H * hump + V(4, RISE, 6) * rise; d = unit(d0 * (1 - k) + d1 * k + HUMP_D * swing); bowl = hand - d * LADLE * (.90 - .12 * k); return bowl, d, hand, k, pour, (1 if u < 2.5 else max(0, 1 - (u - 2.5) / 1.2)) if u > .8 else 0, pour * (1 if 2.5 < u < 3.75 else 0), u
RISE = 46.0
HUMP_H, HUMP_D = V(0, 4, 112), V(.0, 0, -.60)
def cook(s, m, t):
    bowl, d, hold, k, pour, fat, flow, u = ladle(t); q = CAST['juru_masak']['size']; b = math.sin(t * 1.9); low = 1 - k; RF = Rm((0, 1, 0), CF); wipe = 0.0; lean = .36 * low + .04; loc = lambda P_: RF.T @ (np.asarray(P_) - CB) / q
    left = dict(at=loc(hold), axis=RF.T @ d, cu=.86, ix=.80, hint=(.9, -.8, -.5))
    rest = V(-100, 288, 40); brow = V(-38, 628, 92); p = rest * (1 - wipe) + brow * wipe + V(-60, 20, 40) * 4 * wipe * (1 - wipe); right = dict(at=p, f=unit(V(.35, -.25, .9) * (1 - wipe) + V(.95, .30, -.05) * wipe), n=unit(V(.9, .1, -.2) * (1 - wipe) + V(.05, -.55, -.8) * wipe), cu=.40, ix=.34, hint=(1, -.7, -.2))
    drop = 12 * low; ft = [(V(-34, 0, 22), -16, 0, 0), (V(34, 0, -18), 14, 0, 0)]; eyes = (-.18 * (1 - wipe), .55 * low + .2)
    info = []; A = [right, left]; person(s, 'juru_masak', CB[0], CB[2], facing=CF, who=3, arms=A, feet=ft, pelvis=(0, 294 - drop + .7 * b, -18 * low), lean=lean, twist=-.10 - .10 * low, headr=(-.12 * (1 - wipe) + .30 * wipe, .16 + .05 * low - .18 * wipe, .03 * b), shrug=(b, b), hem=(3 * math.sin(t * 1.9 - .6), 0), face=dict(eye=eyes, squint=max(.75 * wipe, max([0] + [1 - abs((t % 3.7) - a) / .09 for a in (1.9,)])), smile=.9, brow=.4 + .5 * wipe, mouth=.35 * wipe))
    W = lambda n_: (480 + n_) << 8; up = V(0, 1, 0); tl = unit(np.cross(d, up)); tip_ax = unit(V(-d[0], 0, -d[2])); tilt = 1.25 * pour; c0 = bowl; ax = unit(up * math.cos(tilt) + unit(V(-.3, 0, -1)) * math.sin(tilt)); turned(s, [(-22, 4), (-20, 17), (-12, 27), (0, 31), (2, 31), (0, 28), (-10, 24), (-17, 12), (-18, 1)], c0, m['timah'], W(0), n=24, rn=26, d=ax, up=(1, 0, 0)); s.tube([c0 + d * 27 + V(0, -4, 0), c0 + d * 60, c0 + d * LADLE], [(5, 3), (4.4, 3.4), (6, 4)], m['besi'], W(1), n=8, rn=10)
    if fat > .05: turned(s, [(-9 + 6 * fat, 26 * (.6 + .4 * fat)), (-8 + 6 * fat, 1)], c0, m['cair'], W(2), n=18, rn=3, smooth=False, d=ax, up=(1, 0, 0))
    lip = c0 + unit(V(-.3, 0, -1)) * 29 * math.cos(tilt) - up * 29 * math.sin(tilt) * .9; top = SY + 84
    if flow > .05: w = 5.5 * flow * min(1, fat + .3); z_ = lip[2]; s.tube([lip, lip + V(-1, -14, -5), V(lip[0] - 2, top + 12, z_ - 8), V(lip[0] - 2, top - 4, z_ - 9)], [w * 1.5, w, w * .85, w * 1.7], m['cair'], W(3), n=10, rn=16); [s.ball((lip[0] + 26 * math.cos(a), top - 2 + 10 * abs(math.sin(t * 17 + a * 3)), z_ - 8 + 18 * math.sin(a)), 2.8, m['tetes'], W(4), n=7) for a in np.linspace(0, 5.6, 7)]
    return [(a.get('miss'), a.get('bend'), a.get('tilt')) for a in A]
WAKE = None
def small(s, m, t):
    W = lambda k: (490 + k) << 8; C = V(165, 0, 118); o = np.linspace(0, 2 * math.pi, 49)[:-1]; ring_ = lambda a, b, y: np.stack([C + V(a * math.cos(q), y, b * math.sin(q)) for q in o]); s.grid(np.stack([ring_(150, 50, 24), ring_(176, 66, 30), ring_(190, 74, 62), ring_(194, 77, 64), ring_(186, 71, 60), ring_(172, 62, 40)]), m['besi'], W(0), wrap=True, caps=(True, False), flip=True); s.grid(np.stack([ring_(182, 68, 52), ring_(.01, .01, 52.4)]), m['cair'], W(1), wrap=True, flip=True)       # dripping pan
    for i in range(7):                                                     # fat falls off the joint into the pan, a ring where it lands
        u = (t * .62 + i * .143) % 1; x = 60 + (i * 67) % 200; f = min(1, u / .42)
        if u < .42: s.ball((x, SY - 78 - (SY - 78 - 54) * f * f, SZ + 6), (3.4, 5.6, 3.4), m['tetes'], W(2), n=8)
        elif u < .75: r_ = 6 + 60 * (u - .42); s.tube([(x + r_ * math.cos(q), 53.5, SZ + 6 + r_ * .8 * math.sin(q)) for q in np.linspace(0, 6.29, 17)], [1.5 * (1 - (u - .42) / .36)] * 17, m['tetes'], W(3), n=5, rn=26)
    # second dog, asleep in a basket until its turn; a stool with bread and eggs
    D = V(-60, 0, 560); wake = e5(((t if WAKE is None else WAKE) - 13.4) / .6); br = math.sin(t * 1.7); E = lambda a, b, y: np.stack([D + V(a * math.cos(q), y, b * math.sin(q)) for q in o]); s.grid(np.stack([E(104, 84, 2), E(122, 100, 16), E(130, 108, 44), E(134, 112, 52), E(124, 102, 52), E(112, 92, 26)]), m['anyam'], W(4), wrap=True, caps=(True, False), flip=True); [s.tube(np.vstack([E(127 - 1.5 * i, 105 - 1.5 * i, 50 - 15 * i), E(127 - 1.5 * i, 105 - 1.5 * i, 50 - 15 * i)[:1]]), [6.5] * 49, m['anyam'], W(4) + 1 + i, n=8, rn=90) for i in range(3)]; s.ball(D + V(0, 20, 0), (112, 16, 92), m['kain'], W(5), n=26)
    s.push(np.eye(3) * 1.02 @ Rm((0, 1, 0), -.9), D + V(0, 22 + .8 * br, 0)); dog(s, (520 << 8), lie=True, m=dog_mats(s, '#5d5650', 2), eye=.85 * wake, head=(-.25 * wake, .22 - .42 * wake, .10 * (1 - wake)), flap=.12 * wake); s.pop()
    T = V(-420, 0, 430); [s.tube([T + V(70 * math.cos(a), 232, 70 * math.sin(a)), T + V(104 * math.cos(a), 0, 104 * math.sin(a))], [11, 9], m['kayuv'], W(6) + i, n=8, rn=4) for i, a in enumerate((.5, 2.6, 4.7))]; turned(s, [(0, 118), (4, 124), (18, 124), (22, 118)], T + V(0, 228, 0), m['kayu'], W(7), n=36, smooth=False)
    b = T + V(-22, 250, 8); s.ball(b + V(0, 32, 0), (70, 48, 54), m['roti'], W(8), n=26); [s.ink([b + V(-30 + 22 * i, 74 - 5 * abs(i - 1.4), 26), b + V(-22 + 22 * i, 80 - 4 * abs(i - 1.4), 0), b + V(-16 + 22 * i, 74 - 5 * abs(i - 1.4), -24)], 5, (0, 1, .2), mat=m['tulang'], lift=2) for i in range(4)]; [s.ball(T + V(66 + 22 * (i % 2), 262, 34 - 34 * (i // 2) + 12 * (i % 2)), (14, 12, 12), m['telur'], W(9) + i, n=14) for i in range(3)]
def runner(s, t):
    F, down, u = running(t, VT / DK, WIN / DK); s.push(np.eye(3) * DK, (WC[0] - 8, WC[1] - WIN, WC[2] - 4)); ok = dog(s, 500 << 8, feet=F, bob=2.2 * math.cos(4 * math.pi * u), pitch=1.8 * math.sin(4 * math.pi * u), spine=1.5 * math.cos(4 * math.pi * u + 1), head=(-.30 + .06 * math.sin(t * 1.1), .10 + .05 * math.cos(4 * math.pi * u), .03), eye=max(0, 1 - max([0] + [1 - abs((t % 2.9) - 1.7) / .08])), pant=.85 + .15 * math.sin(t * 18), tail=t * 15, flap=.35 + .30 * math.sin(4 * math.pi * u + .8)); s.pop(); return ok, F, down
def shots(t):
    """camera (eye, target, focal length, roll)"""
    if t < CUT[0]: k = e5(t / 5.0); return (V(-900 + 70 * k, 590, 1380 - 90 * k), V(318, 505, 110), 1.86, 0)
    if t < CUT[1]: k = (t - CUT[0]) / 3.2; return (V(60 - 50 * k, 820, 640 - 40 * k), V(690, 790 - 10 * k, 196), 2.0, 0)
    if t < CUT[2]: k = (t - CUT[1]) / 4; return (V(-350 + 60 * k, 570, 690), V(262, 300, 140), 1.22, 0)
    k = e5((t - CUT[2]) / 4); return (V(-240 - 40 * k, 760 - 60 * k, 1600 + 110 * k), V(125, 445, 60), 1.22, 0)
def firelight(I, cam, depth, t):
    """Warm light that falls off with the distance from the hearth, worked out from the depth of every pixel."""
    Hd, Wd = I.shape[:2]; eye, tgt, fl, _ = cam; fw = unit(tgt - eye); r = unit(np.cross(fw, V(0, 1, 0))); u = np.cross(r, fw); yy, xx = np.mgrid[0:Hd, 0:Wd]; z = depth[..., None]; P = eye + z * (fw + ((xx - Wd / 2 + .5) / (fl * Wd))[..., None] * r - ((yy - Hd / 2 + .5) / (fl * Wd))[..., None] * u)
    d = np.linalg.norm((P - V(150, 190, 20)) * V(1, .9, 1), axis=-1); fk = 1 + .05 * math.sin(t * 9.1) + .04 * math.sin(t * 14.3 + 1) + .03 * math.sin(t * 5.2); g = (.56 * (1 - np.exp(-1.9 * np.exp(-d / 430))) * fk)[..., None]; I = I * (np.array([.86, .80, .84]) + np.array([1.0, .62, .26]) * g)
    f = V(150, 140, -110) - eye; zf = f @ fw; cx, cy = Wd / 2 + fl * Wd * (f @ r) / zf, Hd / 2 - fl * Wd * (f @ u) / zf; R_ = 520 * fl * Wd / zf; h = np.clip(1 - np.hypot(xx - cx, yy - cy) / R_, 0, 1) ** 2 * .20 * fk; return 1 - (1 - np.clip(I, 0, 1)) * (1 - np.array([1, .55, .18]) * h[..., None])
YY, XX = np.mgrid[0:1920, 0:1080]; VIG = (1 - .42 * np.clip((np.hypot((XX - 540) / 1080, (YY - 900) / 1920) - .30) / .42, 0, 1) ** 1.5)[..., None].astype(np.float32)
def frame(t, Wd=1080, Hd=1920, ss=2, cam=None, info=None):
    s = Scene(); m = mats3(s); cam = cam or shots(t); s.eye = cam[0]; room(s, m, t); hearth(s, m, t); machine(s, m, t); r = runner(s, t); c = cook(s, m, t); small(s, m, t)
    if info is not None: info.append((r, c))
    I = s.render(Wd, Hd, cam, light=(-.48, .56, .74), ss=ss, box=(V(0, 420, 560), 1750), shadow=3600, lw=1.6, bg=np.zeros((Hd, Wd, 3), np.float32), tones=((.56, .46, .54), (1.06, 1.0, .92), (1, .78, .5)))[..., :3]
    return np.clip(firelight(I, cam, s.depth, t) * (VIG if Wd == 1080 else 1), 0, 1).astype(np.float32)
if __name__ == '__main__':
    textures3()
    if sys.argv[1] == 'part':
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; ff = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p {out}'.split(), stdin=subprocess.PIPE); info = []
        for i in range(a, b): ff.stdin.write((frame(i / 30, info=info) * 255).astype(np.uint8).tobytes())
        ff.stdin.close(); ff.wait(); print(out, 'hand miss', round(max(q[0] for r, c in info for q in c), 1), 'elbow', round(min(q[1] for r, c in info for q in c)), round(max(q[1] for r, c in info for q in c)), 'wrist', round(max(q[2] for r, c in info for q in c)), 'dog legs reach', all(r[0] for r, c in info))
    else:
        from PIL import Image; n = len(sys.argv) - 1
        for i, t in enumerate(sys.argv[1:]): a = time.time(); info = []; I = frame(float(t), 540, 960, info=info); print(t, round(time.time() - a, 1), 's', [[round(q, 1) for q in c] for c in info[0][1]], info[0][0][0]); Image.fromarray((I * 255).astype(np.uint8)).save(f't{i}.png')
        o = Image.new('RGB', (544 * min(4, n), 964 * ((n + 3) // 4))); [o.paste(Image.open(f't{i}.png'), (544 * (i % 4), 964 * (i // 4))) for i in range(n)]; o.save('z.png')
