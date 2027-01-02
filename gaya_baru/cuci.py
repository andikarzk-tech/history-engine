"""Wash house about 1880, in metres (M = 384 units). She twists the dolly in the tub, he turns the mangle and the sheet comes through flat.
Sizes after Museum Wales: dolly 905 mm high with a 190 mm stool, tub 515 x 445 mm, upright mangle 1475 x 920 x 570 mm. Back wall z = 0."""
from dapur import *; import dapur as DP; from street import _img
LX, RX2, CE = -900.0, 760.0, 1040.0
e5 = DP.e5; TAU = 2 * math.pi
CUT = (5.4, 8.8, 13.0, 17.0)
CAST['suami'] = HOST
# what an episode may change (each is a function of the time in seconds)
FIRE = lambda t: 1.0; FLOW = lambda t: 1.0; STIR = lambda t: False; SUN = lambda t: 1.0; STEAM = lambda t: 1.0; WINDOW = lambda s, m, t: m['pagi']; LAUNDRY = None; PEG = lambda t: None; BUCKET = lambda t: True
# ---------- textures and materials ----------
def textures_c():
    textures3(); n = 1056
    s, c = _img(n, n); bricks(c, 0, 0, n, n, hx('#d9cfbd'), 21, 66, 24, hx('#b3a793'), .06); rng = Random(8)
    for _ in range(30): x, y = rng.randint(0, 15) * 66 - 33 * 0, rng.randint(0, 43) * 24; shape(c, lambda c: c.rectangle(x + 3, y + 3, 60, 18), dk(hx('#b0654a'), rng.uniform(.85, 1.1)), 'stone', 1.2, lw=0, shade=(0, y, 0, y + 24, .3))
    KIT.tex(c, 'grime', 1, 2); surf_tex('kapur', s)
    n = 1100; s, c = _img(n, n); rng = Random(18); c.set_source_rgba(.15, .15, .18, 1); c.paint(); y = 0
    for h in (150, 120, 170, 130, 160, 140, 110, 120):
        ws = np.array([rng.uniform(170, 320) for _ in range(5)]); ws *= n / ws.sum(); x0 = rng.uniform(0, n); edges = x0 + np.append(0, np.cumsum(ws))       # the last stone runs on into the next tile
        for w, x1 in zip(ws, edges):
            col = mix(dk(hx('#8f9198'), rng.uniform(.80, 1.12)), rng.choice([(.40, .43, .50), (.60, .56, .50)]), rng.random() * .4)
            for x in (x1 - n, x1): shape(c, lambda c: rr(c, x + 4, y + 4, w - 8, h - 8, 11), col, 'stone', 1.3, 1.2, lw=2.6, shade=(0, y + h * .5, 0, y + h, .28), light=(0, y + h * .4, 0, y, .22))
        y += h
    KIT.tex(c, 'grime', 1, 2); surf_tex('batu_basah', s)
    s, c = _img(300, 420); c.set_source(lin(0, 0, 0, 420, (0, hx('#8fc0dc')), (.6, hx('#f3e2b0')), (1, hx('#f7d48a')))); c.paint(); [shape(c, lambda c: smooth(c, [(-20, 440), (-20, 300 + 40 * k), (70, 275 + 42 * k), (170, 300 + 40 * k), (320, 270 + 45 * k), (320, 440)]), hx(('#a9bd8a', '#8fae70', '#6f9455')[k]), lw=2.6) for k in range(3)]
    shape(c, lambda c: c.rectangle(185, 262, 62, 52), hx('#b5684c'), lw=2.4); shape(c, lambda c: poly(c, [(176, 264), (216, 232), (256, 264)]), hx('#5d5560'), lw=2.4); shape(c, lambda c: c.rectangle(76, 262, 12, 46), hx('#7a5636'), 'woodv', lw=2.2); shape(c, lambda c: smooth(c, [(44, 264), (36, 224), (54, 190), (84, 176), (116, 194), (128, 232), (112, 266), (80, 276)]), hx('#5f8348'), 'wool', 1.5, lw=2.6); surf_tex('pagi', s)
    s, c = _img(256, 512); c.set_source_rgba(.985, .97, .93, 1); c.paint(); KIT.tex(c, 'linen', 1, 1.0)                      # the sheet: blue bands across, a hem, one patch
    for y, w in ((60, 14), (86, 5), (316, 14), (342, 5)): c.set_source_rgba(.36, .52, .72, .9); c.rectangle(0, y, 256, w); c.fill()
    for x in (10, 244): c.set_source_rgba(.5, .5, .55, .5); c.set_line_width(2); c.set_dash([7, 5]); c.move_to(x, 0); c.line_to(x, 512); c.stroke()
    c.set_dash([]); surf_tex('seprai', s)
def mats_c(s):
    m = mats3(s); q = lambda n, col, tex=None, sc=1 / 220, **k: s.mat('c_' + n, hx(col)[:3], k.pop('back', None) or dk(hx(col), .5), tex, k.pop('amt', 1), sc, **k)
    w_ = lambda col: dk(hx(col), .74)
    m.update(kapur=q('kapur', '#ffffff', 'kapur', 1 / 1328, lit=.8), kapurL=q('kapurL', '#ffffff', 'kapur', 1 / 1328, lit=.8, gloss=-1), lantai=q('lantai', '#ffffff', 'batu_basah', 1 / 1100, lit=.85, gloss=.25), atap=q('atap', '#efe9df', 'wood', 1 / 300, lit=.5, gloss=-1), pagi=q('pagi', '#ffffff', 'pagi', 1, lit=0, line=.5), kusen=q('kusen', '#5f8a80', 'woodv', 1 / 200), busa=q('busa', '#f7fbfd', back=(.66, .77, .88), gloss=.5, line=.55), air=q('air', '#a9c9d6', lit=.4, gloss=.7, line=.5), genang=q('genang', '#77818f', 'batu_basah', 1 / 1100, lit=.6, gloss=.9, line=0, amt=.5), tetes2=q('tetes2', '#cfe8f2', lit=.3, line=.35, gloss=.8), bilah=q('bilah', '#b98a52', 'woodv', 1 / 150), ring=q('ring', '#7a7f86', 'stone', 1 / 160, gloss=.45), dolly=q('dolly', '#d0a468', 'woodv', 1 / 170, gloss=.15), rol=q('rol', '#e3c48e', 'wood', 1 / 200, gloss=.2), rolu=q('rolu', '#9a7444', 'woodv', 1 / 90), hijau2=q('hijau2', '#39664f', 'stone', 1 / 240, gloss=.4), merah=q('merah', '#b8402f', 'stone', 1 / 240, gloss=.45), gigi=q('gigi', '#6a6d74', 'stone', 1 / 200, gloss=.5), seprai=q('seprai', '#ffffff', 'seprai', 1, back=(.80, .83, .90)), putih=q('putih', '#f5f0e4', 'linen', 1 / 130, back=w_('#e6e2dc')), biruk=q('biruk', '#9db9d6', 'stripe', 1 / 110, back=w_('#9db9d6')), merahk=q('merahk', '#cc5b48', 'check', 1 / 120, back=w_('#cc5b48')), hijauk=q('hijauk', '#7f9068', 'wool', 1 / 90, back=w_('#7f9068')), jepit=q('jepit', '#cfa164', 'woodv', 1 / 90), sabun=q('sabun', '#e6d08c'), kaca=q('kaca', '#3f6f9a', gloss=.7), seng=q('seng', '#b9c3c9', 'stone', 1 / 200, gloss=.55)); return m
# ---------- the room ----------
def sway(t, x, k=1): return V(0, 0, 1) * k * (7 * math.sin(t * 1.15 + x * .006) + 3 * math.sin(t * 2.3 + x * .011))
LINE = lambda x: 838 - 46 * (1 - ((x + 70) / 830) ** 2)
LZ = 215.0
def garment(s, m, iid, x, kind, mat, t, k=1.0):
    y = LINE(x); w = lambda h: sway(t, x, (h / 200) ** 1.3); P = lambda dx, h, dz=0: V(x + dx, y - h, LZ + dz) + w(h)
    def peg(dx): yy = LINE(x + dx); s.tube([(x + dx, yy + 12, LZ), (x + dx, yy - 20, LZ)], [(4, 7), (5, 8)], m['jepit'], iid + 9, n=8, rn=4)
    if kind == 'baju':
        H = [(0, 46, 5), (10, 55, 8), (40, 53, 12), (95, 52, 14), (150, 57, 15), (196, 60, 14)]; s.grid(np.stack([np.stack([P(a * k * math.cos(q), h * k, b * k * math.sin(q) + 3 * math.sin(q * 5 + h * .02) * (h / 190)) for q in np.linspace(0, TAU, 41)[:-1]]) for h, a, b in cr(np.array(H, float), 22)]), m[mat], iid, wrap=True, flip=False)
        for sd in (-1, 1): s.tube([P(sd * 44 * k, 9 * k), P(sd * 62 * k, 44 * k), P(sd * 72 * k, 92 * k), P(sd * 74 * k, 134 * k, 4)], [(13 * k, 8 * k), (16 * k, 9 * k), (15 * k, 9 * k), (13 * k, 8 * k)], m[mat], iid + 1 + (sd > 0), n=18, rn=18)
        s.ink([P(0, 6 * k, 9 * k), P(0, 60 * k, 13 * k), P(0, 112 * k, 15 * k)], 1.8, (0, 0, 1), taper=False); [s.ball(P(0, h * k, (11 + h * .03) * k), (3, 3, 2), m['telur'], iid + 3, n=8) for h in (22, 50, 78, 104)]; [peg(d * k) for d in (-36, 36)]
        for dx, a, b in ((-28, 60, 170), (26, 80, 185), (-8, 130, 190)): s.ink([P(dx * k, a * k, 15 * k), P((dx + 5) * k, (a + b) / 2 * k, 16 * k), P(dx * k, b * k, 16 * k)], 2, (0, 0, 1))
    elif kind == 'kain': G = np.stack([np.stack([V(x + dx * k, LINE(x + dx * k) - h * k, LZ + 7 * math.sin(dx * .09 + 1) * (.25 + h / 180)) + w(h) for dx in np.linspace(-48, 48, 22)]) for h in np.linspace(0, 190, 16)]); s.grid(G, m[mat], iid, flip=True); [peg(d * k) for d in (-44, 0, 44)]
    else:
        for sd in (-15, 15): s.tube([P(sd, 0), P(sd, 60), P(sd, 104), P(sd + 14, 124), P(sd + 32, 128)], [(11, 6), (11, 7), (10, 7), (10, 8), (7, 6)], m[mat], iid + (sd > 0), n=16, rn=22, round_=(False, True)); peg(sd)
def basket(s, m, iid, D, a, b, h, load=()):
    o = np.linspace(0, TAU, 49)[:-1]; E = lambda f, y: np.stack([D + V(a * f * math.cos(q), y, b * f * math.sin(q)) for q in o]); s.grid(np.stack([E(.80, 2), E(.92, h * .3), E(1, h * .85), E(1.03, h), E(.95, h), E(.86, h * .5)]), m['anyam'], iid, wrap=True, caps=(True, False), flip=True); [s.tube(np.vstack([E(1.0 - .02 * i, h - .26 * h * i), E(1.0 - .02 * i, h - .26 * h * i)[:1]]), [5.5] * 49, m['anyam'], iid + 1 + i, n=8, rn=80) for i in range(3)]
    for i, (x, y, z, r, mt) in enumerate(load): lump(s, m, iid + 6 + i, D + V(x, y, z), r, mt, i)
def lump(s, m, iid, c, r, mt, seed=0):
    """Crumpled cloth."""
    la, lo = np.linspace(.02, 3.12, 20), np.linspace(0, TAU, 37)[:-1]; R_ = Rm((0, 1, 0), seed * 1.3) @ Rm((0, 0, 1), 1.45); r = np.asarray(r, float); c = np.asarray(c, float)
    def at(a, b):
        d = R_ @ V(math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)); x, y, z = d * 2.6 + seed * 1.9; f = math.sin(x * 1.7 + 1.3 * math.sin(y * 1.9 + z)) * .5 + math.sin(z * 2.3 + 1.1 * math.sin(x * 2.1)) * .5; f2 = 1 - abs(math.sin(x * 2.2 - z * 1.4 + 1.2 * math.sin(y * 2 + z))); return c + r * d * (1 + .13 * f + .15 * f2 ** 2 - .05)
    s.grid(np.stack([np.stack([at(a, b) for b in lo]) for a in la]), m[mt], iid, wrap=True, flip=True); rk = Random(seed + 5)
    for j in range(5): a0, b0 = rk.uniform(.7, 2.3), rk.uniform(0, TAU); da, db = rk.uniform(-.35, .35), rk.uniform(.25, .5); q = [at(a0 + da * v, b0 + db * v * 1.6) for v in np.linspace(0, 1, 5)]; n = unit((q[2] - c) / r); s.ink([p + n * 1.2 for p in q], 2.1, n, lift=1.5)
def vessel(s, prof, at, mat, iid, n=44):
    """Open pot: the profile goes up the outside, over the rim and down the inside."""
    at = np.asarray(at, float); o = np.linspace(0, TAU, n + 1)[:-1]; G = np.stack([np.stack([at + V(r * math.cos(q), h, r * math.sin(q)) for q in o]) for h, r in prof]); U = np.stack([np.tile(np.linspace(0, TAU, n + 1) * 88, (len(prof), 1)), np.tile(np.append(0, np.cumsum(np.hypot(*np.diff(np.array(prof, float), axis=0).T)))[:, None], (1, n + 1))], -1); i = int(np.argmax([h for h, _ in prof])); s.grid(G[:i + 1], mat, iid, wrap=True, flip=True, U=U[:i + 1]); s.grid(G[i:i + 2], mat, iid, wrap=True, flip=True, U=U[i:i + 2]); (s.grid(G[i + 1:], mat, iid, wrap=True, flip=True, U=U[i + 1:]) if len(G) > i + 2 else None)
def bucket3(s, m, iid, C, r=46, h=100, fill=.8, staves=True):
    vessel(s, [(0, r * .80), (h * .5, r * .9), (h, r), (h + .5, r * .90), (h * .6, r * .82), (h * .5, r * .80)], C, m['bilah' if staves else 'seng'], iid, 34); [vessel(s, [(0, r * f + .5), (.5, r * f + 2), (11, r * f + 3.4), (11.5, r * f + .5), (11.4, r * f)], C + V(0, h * y, 0), m['ring'], iid + 1, 34) for y, f in ((.16, .84), (.72, .955))]; turned(s, [(0, r * .9), (.5, 1)], C + V(0, h * fill, 0), m['air'], iid + 2, n=30, rn=3, smooth=False)
    s.tube([C + V(r * math.cos(a) * 1.0, h + 34 * math.sin(a) * .2 - 8, r * math.sin(a) * .25 + 16 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], [2.6] * 12, m['ring'], iid + 3, n=8, rn=24)
    if staves: [s.ink([C + V(r * .83 * math.cos(a), 4, r * .83 * math.sin(a)), C + V(r * math.cos(a), h - 2, r * math.sin(a))], 1.6, (math.cos(a), 0, math.sin(a)), taper=False) for a in np.arange(0, TAU, TAU / 14)]
def pool(s, m, iid, x, z, a, b): s.grid(np.stack([np.stack([V(x + a * f * math.cos(q) * (1 + .12 * math.sin(3 * q + x)), .8, z + b * f * math.sin(q)) for q in np.linspace(0, TAU, 41)[:-1]]) for f in (1, .01)]), m['genang'], iid, wrap=True, flip=True)
CP = V(-690, 330, 160)          # middle of the copper's rim
BOW = lambda t: 6.5; BROTH = 46.0; BOIL = lambda t: .4
def room_c(s, m, t):
    W = lambda k: (400 + k) << 8; quad(s, (LX, 0, 1900), (RX2 - LX, 0, 0), (0, 0, -1900), m['lantai'], W(0), 22, 20); quad(s, (LX, 0, 0), (RX2 - LX, 0, 0), (0, CE, 0), m['kapur'], W(1), 24, 14); quad(s, (RX2, 0, 0), (0, 0, 1900), (0, CE, 0), m['kapur'], W(2), 20, 12, u0=300); quad(s, (LX, 0, 1900), (0, 0, -1900), (0, CE, 0), m['kapurL'], W(3), 20, 12); quad(s, (LX, CE, 0), (RX2 - LX, 0, 0), (0, 0, 1900), m['atap'], W(4), 18, 18)
    for i, x in enumerate(range(-820, 760, 300)): box(s, (x, CE - 84, 0), (x + 70, CE, 1900), m['balok0'], W(5) + i, 'dlrf')
    box(s, (LX, 0, 0), (RX2, 62, 7), m['ring'], W(6), 'uf') if 0 else None
    x, y, w, h = WX, WY, WW, WH; quad(s, (x, y, 5), (w, 0, 0), (0, h, 0), WINDOW(s, m, t), W(7), 3, 3, su=1 / w, sv=1 / h); bar = lambda a, b, c_, d, r_, k: s.tube([(x + a, y + b, 12), (x + c_, y + d, 12)], [(r_, 11)] * 2, m['kusen'], W(8) + k, n=4, rn=3, up=(0, 0, 1), sq=9, smooth=False)
    for k, (a, b, c_, d, r_) in enumerate([(-10, -12, -10, h + 12, 16), (w + 10, -12, w + 10, h + 12, 16), (-26, h + 10, w + 26, h + 10, 16), (-26, -10, w + 26, -10, 16)] + [(w * j / 3, 0, w * j / 3, h, 5) for j in (1, 2)] + [(0, h * j / 3, w, h * j / 3, 5) for j in (1, 2)]): bar(a, b, c_, d, r_, k)
    box(s, (x - 50, y - 44, 0), (x + w + 50, y - 26, 62), m['batu'], W(9), 'ufdlr'); [box(s, (x + 24 + 76 * k, y - 26, 16), (x + 86 + 76 * k, y, 46), m[c_], W(10) + k, 'uflr') for k, c_ in enumerate(('sabun', 'merahk'))]; turned(s, [(0, 20), (4, 23), (48, 23), (68, 9), (88, 9), (90, 12), (96, 12)], (x + w - 50, y - 26, 34), m['kaca'], W(11), n=22)
    # the copper, set in brick, with its fire
    box(s, (-880, 0, 0), (-510, 316, 318), m['bata'], W(12), 'flr'); box(s, (-890, 316, 0), (-500, 334, 328), m['batu'], W(13), 'uflr'); box(s, (-880, 334, 0), (-780, CE, 74), m['bata'], W(14), 'fr'); vessel(s, [(0, 112), (8, 119), (34, 128), (54, 130), (62, 134), (68, 132), (68.5, 120), (50, 117), (20, 112)], CP + V(0, 2, 0), m['tembaga'], W(15)); [s.ball(CP + V(130 * math.cos(a), 44, 130 * math.sin(a)), (5, 5, 5), m['tembaga'], W(15) + 1, n=8) for a in np.arange(0, TAU, TAU / 16)]; turned(s, [(0, 116), (.5, 1)], CP + V(0, BROTH, 0), m['air'], W(16), n=40, rn=3, smooth=False)
    for i, (dx, dz, r_, mt) in enumerate(((-52, 18, 44, 'putih'), (34, -40, 46, 'putih'), (40, 50, 40, 'putih'))): lump(s, m, W(17) + i, CP + V(dx + 5 * math.sin(t * .9 + i * 2), BROTH + 5 + 7 * BOIL(t) * math.sin(t * 2.6 + i * 2.1), dz + 4 * math.cos(t * .9 + i * 2)), (r_, r_ * .46, r_ * .84), mt, i)
    for i in range(int(26 * BOIL(t))): u = (t * 1.5 + i * .37) % 1; a = i * 2.4; r_ = 104 * ((i * .41) % 1) ** .5; s.ball(CP + V(r_ * math.cos(a), BROTH + 1, r_ * math.sin(a)), 13 * u ** .5 * (1 if u < .93 else .2) + .5, m['busa'], W(18) + i, n=10)
    if not STIR(t): s.tube([CP + V(40, 10, 20), CP + V(112, 215, -60)], [7, 7], m['dolly'], W(19), n=10, rn=4, round_=(True, True))
    o = V(-695, 95, 319); box(s, o + V(-62, -62, 0), o + V(62, 62, 3), m['besi'], W(20), 'ufdlr'); K_ = 50      # the fire door: an iron box that stands out from the brick
    for lo, hi, f_ in (((-62, 50, 3), (62, 62, K_), 'udflr'), ((-62, -62, 3), (62, -50, K_), 'udflr'), ((-62, -50, 3), (-50, 50, K_), 'lrf'), ((50, -50, 3), (62, 50, K_), 'lrf')): box(s, o + V(*lo), o + V(*hi), m['besi'], W(20) + 1, f_)
    quad(s, o + V(-50, -50, 4), (100, 0, 0), (0, 100, 0), m['gelap'], W(21), 3, 3); fk = FIRE(t); rk = Random(6)
    for i in range(7): x0, x1 = rk.uniform(-44, -10), rk.uniform(8, 44); s.tube([o + V(x0, -44 + 5 * i * .8, 10 + 5 * (i % 4)), o + V(x1, -40 + rk.uniform(0, 26), 12 + 5 * ((i * 2) % 4))], [5.5 - .4 * i, 4.5 - .3 * i], m['arang' if i < 3 else 'pinus'], W(23) + 1 + i, n=8, rn=5)
    if fk > .03:
        for k, (dx, hh, w_) in enumerate(((-26, 62, 16), (2, 84, 20), (28, 58, 15))):
            for j, (mt, f) in enumerate((('api1', 1), ('api2', .74), ('api3', .46))): hq = hh * f * (1 + .18 * math.sin(t * 7 + k * 2.1) + .08 * math.sin(t * 13 + k)) * min(1, fk) ** .8; s.tube([o + V(dx * (.4 + .6 * min(1, fk)) + 5 * v * math.sin(t * 6 + k + v * 3), -42 + hq * v, 24 + j * 6 + 3 * (k % 2)) for v in np.linspace(0, 1, 7)], [(w_ * f * r_ * min(1, fk) ** .5, 7 * f * r_ * min(1, fk) ** .5 + .4) for r_ in (.7, 1, .95, .74, .48, .24, .02)], m[mt], W(22) + 3 * k + j, n=12, rn=18)
    s.tube([o + V(-56, 0, K_ + 1), o + V(-66, 0, K_ + 1)], [5, 5], m['besi'], W(24) + 1, n=8, rn=3); s.push(Rm((0, 1, 0), 2.05), o + V(-64, 0, K_)); box(s, (0, -58, -4), (116, 58, 4), m['besi'], W(24), 'udfblr'); s.ball((98, 0, 9), 7, m['tembaga'], W(25), n=10); s.ball((98, 0, -9), 7, m['tembaga'], W(25), n=10); s.pop()
    # line and washing
    if LAUNDRY: LAUNDRY(s, m, t)
    else: s.tube([(x, LINE(x), LZ) for x in np.linspace(LX, RX2, 30)], [2.6] * 30, m['tali'], W(26), n=6, rn=60)
    for i, (x, kind, mt, k) in enumerate(((-470, 'baju', 'putih', 1.0), (-330, 'kaus', 'hijauk', 1), (70, 'kain', 'merahk', .95), (225, 'baju', 'biruk', 1.0), (400, 'kain', 'putih', 1.0), (520, 'kaus', 'merahk', 1)) if not LAUNDRY else ()): garment(s, m, W(27) + 16 * i, x, kind, m and mt, t, k)
    # right wall: shelf with irons and starch; a washboard; buckets, a basket, water on the floor
    box(s, (RX2 - 84, 560, 250), (RX2, 574, 640), m['kayu'], W(30), 'ufdlb'); [box(s, (RX2 - 62, 574, 280 + 62 * k), (RX2 - 18, 574 + h_, 326 + 62 * k), m[c_], W(31) + k, 'uflb') for k, (c_, h_) in enumerate((('sabun', 40), ('biru', 62), ('krem', 50)))]; [(s.ball((RX2 - 44, 586, 500 + 84 * k), (20, 12, 32), m['besi'], W(32) + k, n=18), s.tube([(RX2 - 44, 594, 478 + 84 * k), (RX2 - 44, 618, 484 + 84 * k), (RX2 - 44, 618, 516 + 84 * k), (RX2 - 44, 594, 522 + 84 * k)], [3.5] * 4, m['besi'], W(32) + k, n=8, rn=14)) for k in range(2)]
    R_ = Rm((1, 0, 0), -.16); s.push(R_, (-420, 2, 76)); box(s, (-62, 0, 0), (62, 210, 9), m['bilah'], W(33), 'ufblr'); [s.tube([(-48, 40 + 11 * j, 10), (48, 40 + 11 * j, 10)], [4.4, 4.4], m['seng'], W(34), n=8, rn=3) for j in range(12)]; s.pop()
    (bucket3(s, m, W(35), V(-500, 0, 560), 48, 104, .84) if BUCKET(t) else None);
    basket(s, m, W(37), V(-40, 0, 850), 104, 82, 84, ((-44, 88, 6, (48, 36, 44), 'merahk'), (36, 90, -14, (52, 38, 46), 'putih'), (8, 100, 34, (44, 32, 36), 'biruk')))
WX, WY, WW, WH = -235.0, 440.0, 300.0, 350.0
# ---------- the tub and the dolly ----------
TB = V(-250, 0, 500); FA = .50; GAP = 160.0; WP = TB - GAP * V(math.sin(FA), 0, math.cos(FA)); WATER = 156.0; TF = .56; LIFT = 72.0
def dolly(t):
    """-> twist, its speed (-1..1), lift of the foot above the clothes. Six twists, then one lift and plunge."""
    th = .50 * math.sin(TAU * TF * t); cyc = (t + 4.0) % 5.0; lift = e5(cyc / .9) * (1 - e5((cyc - 1.25) / .45)); return th, math.cos(TAU * TF * t), LIFT * lift, cyc
def tub(s, m, t):
    W = lambda k: (440 + k) << 8; th, sp, up, cyc = dolly(t); pr = [(0, 72), (4, 76), (40, 86), (100, 91), (160, 87), (198, 82)]; C = cr(np.array(pr, float), 26); vessel(s, [tuple(p) for p in C] + [(198.5, 73), (170, 77), (130, 80)], TB, m['bilah'], W(0))
    for y, k in ((22, 0), (104, 1), (172, 2)): r = float(np.interp(y, C[:, 0], C[:, 1])); r2 = float(np.interp(y + 15, C[:, 0], C[:, 1])); vessel(s, [(0, r + .5), (.5, r + 3.5), (14.5, r2 + 3.5), (15, r2 + .5), (14.9, r2)], TB + V(0, y, 0), m['ring'], W(1) + k)
    for a in np.arange(0, TAU, TAU / 20): s.ink([TB + V(r * math.cos(a), h, r * math.sin(a)) for h, r in C[1::4]], 1.7, (math.cos(a), 0, math.sin(a)), taper=False, lift=.7)
    slosh = 2.5 * sp; turned(s, [(0, 79), (.5, 1)], TB + V(0, WATER, 0), m['air'], W(2), n=40, rn=3, smooth=False)
    swirl = .55 * (th / .5 * math.cos(.7) - sp * math.sin(.7)); rk = Random(4)
    for i, (a, r, q, mt) in enumerate(((.4, 44, 34, 'putih'), (1.75, 42, 32, 'biruk'), (3.5, 44, 34, 'putih'), (5.0, 42, 31, 'merahk'))): aa = a + swirl * .8; lump(s, m, W(3) + i, TB + V(r * math.cos(aa), WATER + 3 * math.sin(t * 3.5 + i) - .10 * up, r * math.sin(aa)), (q, q * .40, q * .82), mt, i)
    for i in range(86):
        r = 74 * (1 - rk.random() ** 2.2 * .62); a = rk.random() * TAU; q = rk.uniform(5.5, 14); f = .25 + .75 * (1 - r / 80); aa = a + swirl * f
        if r < 50 or (i % 3 == 0 and r < 62): continue
        s.ball(TB + V(r * math.cos(aa), WATER + 5 + q * .3 + 2.2 * math.sin(t * 3.5 + a * 2) + slosh * math.cos(aa), r * math.sin(aa)), q, m['busa'], W(4) + i, n=11)
    for a, h, q in ((.9, 196, 13), (1.15, 186, 10), (1.02, 172, 8), (2.2, 197, 12), (2.0, 182, 8), (-.3, 197, 11), (1.6, 199, 9)): r = float(np.interp(h, C[:, 0], C[:, 1])) - 1; s.ball(TB + V(r * math.cos(a), h, r * math.sin(a)), (q, q * 1.1, q), m['busa'], W(8) + int(h) % 60, n=12)
    # the dolly: pole, cross-bar, stool on five legs
    foot = 66 + up; peg(s, m, W, *(PEG(t) or (Rm((0, 1, 0), FA + th), TB + V(0, foot, 0))))
    if up > 6:                                             # a stocking caught on it, water running off
        for i in range(10): u = (t * 2.4 + i * .137) % 1; a = i * 2.1; h = foot + 46 - (foot + 46 - WATER) * u * u; s.ball(TB + V(33 * math.cos(a), h, 33 * math.sin(a)), (2.4, 4.2, 2.4), m['tetes2'], W(14), n=7)
    u = cyc - 1.62                                         # the plunge throws water over the rim
    if 0 < u < .75:
        for i in range(18): a = i * 2.4 + 1; v = 120 + 9 * (i % 7); r = 40 + v * u * (.62 + .04 * (i % 5)); h = WATER + 26 + (300 + 23 * (i % 6)) * u - 980 * u * u * .9; (s.ball(TB + V(r * math.cos(a), h, r * math.sin(a)), (3.4, 4.6, 3.4) if i % 3 else 5.5, m['tetes2'], W(15), n=8) if h > 2 else None)
BAR = 318.0; GRIP = 56.0
def peg(s, m, W, R, o):
    """The dolly: R turns it, o is the point between the tips of its legs."""
    s.push(R, o); s.tube([(0, 50, 0), (0, 200, 0), (0, 347, 0)], [10, 9, 9.5], m['dolly'], W(10), n=16, rn=8, round_=(False, True)); turned(s, [(46, 20), (48, 36.5), (60, 36.5), (64, 30), (66, 10)], (0, 0, 0), m['dolly'], W(11), n=30, rn=14, smooth=False); s.tube([(-78, BAR, 0), (-70, BAR, 0), (-30, BAR, 0), (30, BAR, 0), (70, BAR, 0), (78, BAR, 0)], [6, 8.2, 7, 8.5, 8.2, 6], m['dolly'], W(12), n=14, rn=20, round_=(True, True)); [s.tube([(24 * math.cos(a), 48, 24 * math.sin(a)), (27 * math.cos(a), 24, 27 * math.sin(a)), (29 * math.cos(a), 0, 29 * math.sin(a))], [7, 8, 5.5], m['dolly'], W(13) + i, n=12, rn=12, round_=(False, True)) for i, a in enumerate(np.arange(0, TAU, TAU / 5))]; s.pop()
def washer(s, m, t, headr=None, face=None, lean=0.0):
    th, sp, up, cyc = dolly(t); lag = lambda d: th / .5 * math.cos(d) - sp * math.sin(d); q = CAST['tukang_cuci']['size']; RF = Rm((0, 1, 0), FA); loc = lambda P_: RF.T @ (np.asarray(P_, float) - WP) / q; D = Rm((0, 1, 0), FA + th) @ V(1, 0, 0); c = TB + V(0, 66 + up + BAR, 0); k = up / LIFT; A = []
    for sd in (-1, 1): A.append(dict(at=loc(c + D * sd * GRIP), axis=RF.T @ D * -sd, cu=.86, ix=.82, hint=(1.0, -.55, -.35)))
    look_up = e5((t - 14.2) / .7); b = math.sin(t * 1.7); blink = max([0] + [1 - abs((t % 3.3) - a) / .09 for a in (1.4, 2.9)]); bob = 2.2 * lag(.5)
    person(s, 'tukang_cuci', WP[0], WP[2], facing=FA, who=2, arms=A, feet=[(V(-36, 0, 12), -16, 0, 0), (V(36, 0, -14), 14, 0, 0)], pelvis=(1.5 * lag(0), 291 + 3 * k, -6 + 4 * k), lean=.27 - .08 * k + lean, twist=.24 * lag(.25), headr=headr or (-.10 * lag(.6) + .34 * look_up, .20 - .05 * k - .22 * look_up, .03 * lag(0)), hem=(4 * lag(.9), 0), shrug=(5 * k, 5 * k), face=dict(dict(eye=(.25 * look_up, .55 * (1 - look_up)), squint=blink, smile=.75 + .5 * look_up, brow=.35 + .3 * k, mouth=.18 * k + .25 * look_up), **(face or {})))
    return A
# ---------- the mangle ----------
MX, MZ, NIP, RR, HALF = 235.0, 430.0, 372.0, 25.0, 136.0; XL, XR = MX - HALF - 14, MX + HALF + 14; GR, PR, NG, NP = 52.0, 20.0, 26, 10
CC = V(XR + 40, NIP - RR + 72 * .52, MZ - 72 * .854); CRF, CRR = .60, 58.0; GAPZ = 118.0
crank = lambda t: TAU * CRF * t + .10 * math.sin(TAU * CRF * t); feed = lambda t: crank(t) * NP / NG * RR
def gear(s, m, mat, iid, c, r, n, a, w, hub=8):
    th = np.linspace(0, TAU, n * 8 + 1)[:-1]; q = (th * n / TAU) % 1; rr_ = r + np.interp(q, [0, .12, .38, .5, 1], [-3.2, 3.2, 3.2, -3.2, -3.2]); ring = lambda x, f: np.stack([np.asarray(c) + V(x, (R if f is None else f) * math.cos(b + a), (R if f is None else f) * math.sin(b + a)) for b, R in zip(th, rr_)]); G = np.stack([ring(-w / 2, hub), ring(-w / 2, None), ring(w / 2, None), ring(w / 2, hub)]); [s.grid(G[j:j + 2], m[mat], iid, wrap=True, flip=True) for j in range(3)]
PATH = None
def sheet_path():
    """The way the sheet goes, seen from the side: out of the tub behind, over the back board, through the rollers, over the front board, down into the basket."""
    P = np.array([(-176, 120), (-158, 190), (-132, 280), (-112, NIP - 24), (-96, NIP - 9), (-60, NIP - 3), (-25, NIP), (0, NIP), (25, NIP), (60, NIP - 3), (96, NIP - 9), (112, NIP - 24), (122, 290), (130, 200), (138, 128), (150, 96), (172, 84)], float); Q = cr(P, 90); d = np.append(0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))); i0 = np.argmin(np.hypot(Q[:, 0], Q[:, 1] - NIP)); return Q, d - d[i0]
def mangle(s, m, t):
    global PATH
    W = lambda k: (470 + k) << 8; a = crank(t); ro = a * NP / NG; X = V(1, 0, 0); ROT = lambda r, b, x=0: V(x, r * math.cos(b), r * math.sin(b))
    for i, x in enumerate((XL, XR)):                       # two cast-iron ends: legs, a bow over the top, a cross of scrolls
        y = lambda z, h: V(x, h, MZ + z)
        for sd in (-1, 1): s.tube([y(sd * 109, 0), y(sd * 104, 10), y(sd * 76, 90), y(sd * 60, 200), y(sd * 58, 300), y(sd * 57, 440), y(sd * 46, 500), y(sd * 22, 528), y(0, 534)], [(9, 15), (8, 13), (7, 9), (7, 9), (7, 11), (7, 10), (7, 9), (7, 9), (7, 10)], m['hijau2'], W(i), n=12, rn=40, up=X); s.tube([y(sd * 120, 5), y(sd * 92, 5)], [(12, 5), (12, 6)], m['hijau2'], W(i), n=10, rn=3)
        for h, r_ in ((92, 7), (292, 9)): s.tube([y(-74 + (h > 200) * 15, h), y(74 - (h > 200) * 15, h)], [(6, r_)] * 2, m['hijau2'], W(i) + 1, n=10, rn=4, up=X)
        s.tube([y(-60, 284), y(0, 196), y(62, 100)], [(5, 6)] * 3, m['merah'], W(i) + 2, n=10, rn=12, up=X); s.tube([y(60, 284), y(0, 196), y(-62, 100)], [(5, 6)] * 3, m['merah'], W(i) + 3, n=10, rn=12, up=X); s.tube([y(20 * math.cos(b), 196 + 20 * math.sin(b)) for b in np.linspace(0, TAU, 19)], [(6, 4)] * 19, m['merah'], W(i) + 4, n=8, rn=32, up=X)
        for yc in (NIP - RR, NIP + RR): s.ball(V(x + (4 if i else -4), yc, MZ), (9, 15, 15), m['besi'], W(i) + 5, n=14)
    for z, h in ((-74, 92), (74, 92)): s.tube([(XL, h, MZ + z), (XR, h, MZ + z)], [6, 6], m['besi'], W(3), n=10, rn=3)
    s.tube([(XL, 536, MZ), (XR, 536, MZ)], [(13, 11)] * 2, m['hijau2'], W(4), n=12, rn=4)
    press = .6 * math.sin(a * 2); xs = np.linspace(XL + 14, XR - 14, 15)
    for k, sg in enumerate((1, -1)): s.tube([(x, 482 + sg * (20 * (1 - ((x - MX) / HALF) ** 2)) + press, MZ) for x in xs], [(3.2, 17)] * 15, m['besi'], W(5) + k, n=8, rn=30)     # leaf spring, pressure screw
    s.tube([(MX, 500, MZ), (MX, 572, MZ)], [7, 7], m['besi'], W(6), n=10, rn=4); s.tube([(MX + 27 * math.cos(b), 570, MZ + 27 * math.sin(b)) for b in np.linspace(0, TAU, 21)], [4] * 21, m['merah'], W(7), n=8, rn=36); [s.tube([(MX, 570, MZ), (MX + 27 * math.cos(b), 570, MZ + 27 * math.sin(b))], [3, 3], m['merah'], W(7), n=6, rn=3) for b in np.arange(0, 6, TAU / 4)]
    for sd in (-1, 1): s.tube([(MX + sd * (HALF - 14), 462 + press, MZ), (MX + sd * (HALF + 4), NIP + RR + 8, MZ)], [(6, 9)] * 2, m['besi'], W(8) + (sd > 0), n=8, rn=4)
    for k, (yc, an) in enumerate(((NIP - RR, ro), (NIP + RR, -ro))):                                          # the rollers
        s.tube([(MX - HALF - 10, yc, MZ), (MX + HALF + 10 + 34 * (k == 0), yc, MZ)], [7, 7], m['besi'], W(9) + k, n=10, rn=3); s.tube([(MX - HALF, yc, MZ), (MX - HALF + 2, yc, MZ), (MX + HALF - 2, yc, MZ), (MX + HALF, yc, MZ)], [RR - 2, RR - .6, RR - .6, RR - 2], m['rol'], W(10) + k, n=30, rn=20, smooth=False, up=ROT(1, an)); [s.grid(np.stack([np.stack([V(MX + sd * (HALF + .5 * j), yc, MZ) + ROT(r_, b) for b in np.linspace(0, TAU, 31)[:-1]]) for j, r_ in enumerate((RR - 2, .1))]), m['rolu'], W(11) + 2 * k + (sd > 0), wrap=True, flip=sd < 0) for sd in (-1, 1)]; [s.ink([V(MX + sd * (HALF + 1), yc, MZ) + ROT(4, an + b), V(MX + sd * (HALF + 1), yc, MZ) + ROT(RR - 4, an + b)], 2, (sd, 0, 0)) for sd in (-1, 1) for b in np.arange(0, 6, TAU / 5)]
    for sd in (-1, 1): z0, z1 = MZ + sd * 30, MZ + sd * 100; box(s, (XL + 8, NIP - 24, min(z0, z1)), (XR - 8, NIP - 14, max(z0, z1)), m['kayu'], W(12) + (sd > 0), 'ufdblr')
    G = V(XR + 30, NIP - RR, MZ); gear(s, m, 'gigi', W(13), G, GR, NG, ro + .07, 13, 9); [s.ball(G + V(7, 34 * math.cos(ro + b), 34 * math.sin(ro + b)), (3, 9, 9), m['gelap'], W(13) + 1, n=12) for b in np.arange(0, 6, TAU / 5)]; gear(s, m, 'gigi', W(14), V(G[0], CC[1], CC[2]), PR, NP, -a, 15, 6); s.tube([(XR, CC[1], CC[2]), CC + V(6, 0, 0)], [7, 7], m['besi'], W(15), n=10, rn=3); s.ball((XR + 2, CC[1], CC[2]), (8, 14, 14), m['hijau2'], W(15) + 1, n=12)
    w = lambda r_, b, x=0: CC + ROT(r_, -a + b, x); s.tube([w(86, b) for b in np.linspace(0, TAU, 49)], [(6, 7)] * 49, m['merah'], W(16), n=12, rn=72, up=X); [s.tube([w(8, b), w(50, b + .10), w(82, b)], [(4, 7), (4, 5), (4, 7)], m['merah'], W(17) + i, n=8, rn=12, up=X) for i, b in enumerate(np.arange(0, 6.2, TAU / 5))]; s.ball(CC + V(3, 0, 0), (11, 15, 15), m['merah'], W(18), n=16); s.ball(CC + V(13, 0, 0), (4, 6, 6), m['besi'], W(18) + 1, n=10)
    h = w(CRR, 0); s.tube([h, h + V(18, 0, 0)], [5, 5], m['besi'], W(19), n=10, rn=3); s.tube([h + V(14, 0, 0), h + V(20, 0, 0), h + V(44, 0, 0), h + V(66, 0, 0), h + V(70, 0, 0)], [6, 8, 9.4, 8.4, 5], m['dolly'], W(20), n=14, rn=18, round_=(True, True)); box(s, h + V(-7, -11, -11), h + V(5, 11, 11), m['merah'], W(19) + 1, 'ufdblr') if 0 else None
    # tray for the water, its spout, the bucket
    s.grid(np.array([[V(XL + 6, 268, MZ + z), V(XR - 6, 284, MZ + z)] for z in (-52, 52)]), m['seng'], W(21), flip=True); [box(s, (XL + 6, 262, MZ + z - 2), (XR - 6, 292, MZ + z + 2), m['seng'], W(21) + 1, 'ufblr') for z in (-52, 52)]; s.tube([(XL + 10, 266, MZ + 10), (XL - 26, 262, MZ + 10), (XL - 34, 250, MZ + 10)], [(9, 9), (9, 9), (8, 8)], m['seng'], W(22), n=12, rn=10); BK = V(XL - 44, 0, MZ + 12); bucket3(s, m, W(23), BK, 46, 96, .60 + .012 * t, staves=True)
    fl = FLOW(t); wob = lambda h_: 1.6 * math.sin(h_ * .06 + t * 13); (s.tube([(XL - 36 + wob(h_) * .6 - 5 * (1 - h_ / 250), h_, MZ + 10 + wob(h_ + 20) * .5) for h_ in (250, 220, 180, 130, 96 * .62)], [v * min(1, fl) ** .5 for v in (4.6, 3.6, 3.0, 2.8, 4.2)], m['tetes2'], W(24), n=8, rn=24) if fl > .06 else None); [s.ball(BK + V(13 * math.cos(b), 60 + 11 * abs(math.sin(t * 15 + b * 2)), 11 * math.sin(b)), 2.6, m['tetes2'], W(25), n=7) for b in np.arange(0, 6, 1.1) if fl > .3]
    for i in range(int(12 * min(1, fl)) + int(30 * max(0, fl - 1))): u = (t * 2.1 + i * .083 * 5) % 1; x = MX - 105 + 210 * ((i * .381) % 1); h_ = NIP - 2 * RR - 2 - (NIP - 2 * RR - 2 - 276) * u * u; q_ = 1 + .5 * max(0, fl - 1); s.ball((x, h_, MZ + 8 * math.sin(i)), (2.3 * q_, 4.2 * q_, 2.3 * q_), m['tetes2'], W(26), n=7)
    # the sheet: wet and bunched going in, flat coming out; every thread moves as far as the rollers turn
    if PATH is None: PATH = sheet_path()
    Q, d = PATH; F = feed(t); vv = np.linspace(-1, 1, 27); G = []; U = []
    for (z, y), dd in zip(Q, d):
        mat_ = dd - F; wet = 1 / (1 + math.exp((dd + 26) / 7)) * min(1, max(0, (-dd - 22) / 40)); bow = min(1, max(0, (dd - 105) / 80)); hw = 104 - 22 * wet; i = min(len(Q) - 2, max(1, int(np.argmin(abs(d - dd))))); tz, ty = Q[i + 1] - Q[i - 1]; l = math.hypot(tz, ty); nz, ny = -ty / l, tz / l; row = []
        for v in vv: k = (11 * math.sin(v * 9 + mat_ * .045) + 6 * math.sin(v * 17 - mat_ * .08 + 1)) * wet + BOW(t) * math.sin(v * 7.5 + .6) * bow * (1 + .25 * math.sin(t * 1.9)) + .9 * (1 - wet) * math.sin(v * 5 + mat_ * .03); k = max(k, -4) if abs(dd) < 110 else k; row.append(V(MX + v * hw + 5 * wet * math.sin(mat_ * .05), y + ny * k, MZ + z + nz * k))
        G.append(row); U.append([((v + 1) / 2, mat_ / 430) for v in vv])
    s.grid(np.array(G), m['seprai'], W(27), U=np.array(U), flip=False); [s.tube([np.array(r_[j]) for r_ in G], [1.8] * len(G), m['seprai'], W(27), n=6, rn=120) for j in (0, -1)]
    grow = 1 + .018 * t; basket(s, m, W(28), V(MX, 0, MZ + 205), 128, 74, 92, ((-46, 84 * grow, -8, (62, 26, 48), 'putih'), (44, 86 * grow, 0, (66, 28, 50), 'putih'), (0, 96 * grow, 8, (58, 22, 44), 'putih'))); bucket3(s, m, W(29), V(MX - 10, 0, MZ - 205), 78, 130, .8); [lump(s, m, W(30) + i, V(MX - 10 + dx, 126 - .5 * t, MZ - 205 + dz), (48, 26, 40), 'putih', i) for i, (dx, dz) in enumerate(((-26, 6), (28, -4)))]
    return h
def turner(s, m, t, look=None, face=None):
    a = crank(t); h = CC + V(44, CRR * math.cos(-a), CRR * math.sin(-a)); FH = -.10; HP = V(CC[0] + 44 + 58, 0, CC[2] - GAPZ); RF = Rm((0, 1, 0), FH); loc = lambda P_: RF.T @ (np.asarray(P_, float) - HP); ph = -a; push = math.sin(ph); b = math.sin(t * 1.8); look_ = e5((t - 14.6) / .7) if look is None else look
    right = dict(at=loc(h), axis=RF.T @ V(1, 0, 0), cu=.88, ix=.84, hint=(1.0, -.7, -.5)); left = dict(at=V(84, 262 + 2 * b, 26), f=unit(V(-.15, -.85, .45)), n=unit(V(-.92, .1, -.2)), cu=.42, ix=.36, hint=(1, -.6, -.5)); A = [right, left]; blink = max([0] + [1 - abs((t % 3.9) - q) / .09 for q in (.8, 2.7)])
    person(s, 'suami', HP[0], HP[2], facing=FH, who=3, arms=A, feet=[(V(-34, 0, 34), -10, 0, 0), (V(36, 0, -26), 18, 0, 0)], pelvis=(2 * math.cos(ph), 288 + 2.5 * math.cos(ph), 3 + 7 * push), lean=.16 + .07 * math.sin(ph - .3), twist=.05 + .13 * math.sin(ph - .25), headr=(-.36 + .22 * look_, .18 - .07 * math.sin(ph - .6) - .10 * look_, .03 * b), hem=(3 * math.sin(ph - 1), 0), shrug=(4 * max(0, math.cos(ph)), 0), face=dict(dict(eye=(-.45 + .30 * look_, .45 * (1 - look_)), squint=blink, smile=.8 + .4 * look_, brow=.25 + .2 * push, mouth=.10), **(face or {})))
    return A
# ---------- camera, air ----------
def shots(t):
    if t < CUT[0]: k = e5(t / 5.4); return (V(330 - 110 * k, 520 - 10 * k, 1390 - 120 * k), V(-300 + 10 * k, 372, 380), 1.42, 0)
    if t < CUT[1]: k = (t - CUT[0]) / 3.4; return (TB + V(160 - 50 * k, 520 - 10 * k, 262), TB + V(-4, 214, 2), 1.46, 0)
    if t < CUT[2]: k = (t - CUT[1]) / 4.2; return (V(590 - 130 * k, 560, 1180), V(348, 356, 400), 1.54, 0)
    k = e5((t - CUT[2]) / 4); return (V(160 - 20 * k, 570 + 40 * k, 1740 + 90 * k), V(104 - 4 * k, 396, 330), 1.24, 0)
def world(I, cam, depth):
    Hd, Wd = I.shape[:2]; eye, tgt, fl, _ = cam; fw = unit(tgt - eye); r = unit(np.cross(fw, V(0, 1, 0))); u = np.cross(r, fw); yy, xx = np.mgrid[0:Hd, 0:Wd]; D = fw + ((xx - Wd / 2 + .5) / (fl * Wd))[..., None] * r - ((yy - Hd / 2 + .5) / (fl * Wd))[..., None] * u; return eye, D, (fw, r, u, fl * Wd, xx, yy)
SUNX, SUNY = .30, -.78                 # morning sun: for every step into the room it moves this far right and down
def air(I, cam, depth, t):
    """Sun through the window (a slanted prism of light, and where it lands) and steam over the copper and the tub."""
    eye, D, (fw, r, u, F, xx, yy) = world(I, cam, depth); Hd, Wd = I.shape[:2]; z = depth; P = eye + z[..., None] * D; fin = z < 1e6
    a, b = P[..., 0] - SUNX * P[..., 2], P[..., 1] - SUNY * P[..., 2]; ed = lambda v, lo, hi, w=7: np.clip((v - lo) / w, 0, 1) * np.clip((hi - v) / w, 0, 1); hit = ed(a, WX, WX + WW) * ed(b, WY, WY + WH)
    for j in (1, 2): hit *= 1 - .8 * ed(a, WX + WW * j / 3 - 7, WX + WW * j / 3 + 7, 3); hit *= 1 - .8 * ed(b, WY + WH * j / 3 - 7, WY + WH * j / 3 + 7, 3)
    hit *= (P[..., 2] > 20) * fin * SUN(t); I = I * (1 + hit[..., None] * np.array([.42, .34, .16]))
    o = V(eye[0] - SUNX * eye[2], eye[1] - SUNY * eye[2], eye[2]); d = np.stack([D[..., 0] - SUNX * D[..., 2], D[..., 1] - SUNY * D[..., 2], D[..., 2]], -1); d = np.where(abs(d) < 1e-6, 1e-6, d); t0 = (np.array([WX, WY, 10]) - o) / d; t1 = (np.array([WX + WW, WY + WH, 1100]) - o) / d; n_ = np.minimum(t0, t1).max(-1); f_ = np.minimum(np.maximum(t0, t1).min(-1), z); L = np.clip(f_ - np.maximum(n_, 0), 0, None); g = (1 - np.exp(-L / 1500)) * SUN(t); I = 1 - (1 - np.clip(I, 0, 1)) * (1 - g[..., None] * np.array([.95, .82, .52]))
    puffs = [(CP + V(46 * math.sin(i * 2.1), 20, 30 * math.cos(i * 1.7)), 100, 600, .52 * STEAM(t), (t * .17 + i / 11) % 1, i) for i in range(11)] + [(TB + V(30 * math.sin(i * 2), WATER + 20, 24 * math.cos(i * 2.6)), 44, 260, .20, (t * .21 + i / 6) % 1, i + 20) for i in range(6)]
    for c, r0, hh, al, v, i in puffs:
        p = c + V(60 * v * math.sin(v * 3 + i) + 26 * v, hh * v, 90 * v); q = p - eye; zc = q @ fw
        if zc < 60: continue
        cx, cy, R_ = Wd / 2 + F * (q @ r) / zc, Hd / 2 - F * (q @ u) / zc, F * r0 * (.55 + 1.0 * v) / zc; x0, x1, y0, y1 = max(0, int(cx - R_)), min(Wd, int(cx + R_) + 1), max(0, int(cy - R_)), min(Hd, int(cy + R_) + 1)
        if x0 >= x1 or y0 >= y1: continue
        X_, Y_ = xx[y0:y1, x0:x1] - cx, yy[y0:y1, x0:x1] - cy; an = np.arctan2(Y_, X_); rd = np.hypot(X_, Y_) / (R_ * (1 - .10 * (1 + np.sin(an * 3 + i + t * .7)) - .05 * (1 + np.sin(an * 5 - i)))); w = np.clip(1 - rd, 0, 1) ** 1.0; w = w * w * (3 - 2 * w); soft = np.clip((z[y0:y1, x0:x1] - zc) / (r0 * .8) + .5, 0, 1); w = (w * soft * al * math.sin(math.pi * min(1, v * 1.15 + .04)) ** .8)[..., None]; I[y0:y1, x0:x1] = I[y0:y1, x0:x1] * (1 - w) + np.array([.97, .97, .98]) * w
    return np.clip(I, 0, 1)
def frame(t, Wd=1080, Hd=1920, ss=2, cam=None, info=None):
    s = Scene(); m = mats_c(s); cam = cam or shots(t); s.eye = cam[0]; room_c(s, m, t); tub(s, m, t); a = washer(s, m, t); mangle(s, m, t); b = turner(s, m, t)
    if info is not None: info.append([(q['miss'], q['bend'], q['tilt']) for q in a + b])
    I = s.render(Wd, Hd, cam, light=(-.50, .60, .70), ss=ss, box=(V(0, 420, 560), 1750), shadow=3600, lw=1.6, bg=np.zeros((Hd, Wd, 3), np.float32), tones=((.54, .55, .68), (1.03, 1.01, .97), (1, .90, .70)))[..., :3]
    return np.clip(air(I, cam, s.depth, t) * (VIG if Wd == 1080 else 1), 0, 1).astype(np.float32)
if __name__ == '__main__':
    textures_c()
    if sys.argv[1] == 'part':
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; ff = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p {out}'.split(), stdin=subprocess.PIPE); info = []
        for i in range(a, b): ff.stdin.write((frame(i / 30, info=info) * 255).astype(np.uint8).tobytes())
        ff.stdin.close(); ff.wait(); Q = np.array(info); print(out, 'miss', Q[..., 0].max().round(1), 'elbow', Q[..., 1].min().round(), Q[..., 1].max().round(), 'wrist', Q[..., 2].max().round())
    else:
        from PIL import Image; n = len(sys.argv) - 1
        for i, t in enumerate(sys.argv[1:]): a = time.time(); info = []; I = frame(float(t), 540, 960, info=info); print(t, round(time.time() - a, 1), 's', [[round(float(q), 1) for q in c] for c in info[0]]); Image.fromarray((I * 255).astype(np.uint8)).save(f'u{i}.png')
        o = Image.new('RGB', (544 * min(4, n), 964 * ((n + 3) // 4))); [o.paste(Image.open(f'u{i}.png'), (544 * (i % 4), 964 * (i // 4))) for i in range(n)]; o.save('z.png')
