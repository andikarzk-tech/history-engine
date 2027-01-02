"""One whole episode: 'Victorian wash day'. Every shot is cut to the words, and what the line names is what moves.
python3 episode.py still t1 t2 ... | part k n out.mp4 | poster"""
import os, json, wave; import cuci as C; from cuci import *; from street import _img
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get('EPISODE', HERE + '/hasil'); FPS = 30
# ---------- the voice: words tied to the pauses that can be heard ----------
def voice():
    segs = json.load(open(DATA + '/segs.json')); w = wave.open(DATA + '/vo.wav'); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; h = int(.01 * sr); q = np.sqrt(np.convolve(a ** 2, np.ones(2 * h) / (2 * h), 'same'))[::h] < .012; P = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i >= 8: P.append((i * .01, j * .01))
        i = max(j, i + 1)
    for s in segs:
        W = s['words']; A = [(0, s['start'], s['start'])]
        for marks in ('.?', ','):            # full stops first: they make the longer pauses
            for k, (x, b0, b1) in enumerate(W[:-1]):
                if x[-1] in marks:
                    lo = max([a[2] for a in A if a[0] <= k]) + .1; hi = min([a[1] for a in A if a[0] > k + 1] + [s['end']]) - .1; c = [p for p in P if abs((p[0] + p[1]) / 2 - b1) < .55 and p[0] > lo and p[1] < hi]
                    if c: p = max(c, key=lambda p: (p[1] - p[0]) - .25 * abs(p[0] - b1)); A.append((k + 1, p[0], p[1]))
        A.sort()
        A.append((len(W), s['end'], s['end'])); N = []
        for (k0, _, s0), (k1, e1, _) in zip(A, A[1:]): L = [W[k][2] - W[k][1] for k in range(k0, k1)]; c = np.append(0, np.cumsum(L)) / sum(L) * (e1 - s0) + s0; N += [[W[k][0], float(c[k - k0]), float(c[k - k0 + 1])] for k in range(k0, k1)]
        s['words'] = N
    return segs, len(a) / sr
SEG, DUR = voice(); w = lambda i, k: SEG[i]['words'][k][1]; end = lambda i: SEG[i]['end']; st = lambda i: SEG[i]['start']; TOT = int(round(DUR * FPS))
_c = json.load(open(DATA + '/mouth.json'))['mouthCues']; _o = dict(A=0, B=.22, C=.50, D=.92, E=.62, F=.34, G=.16, H=.42, X=0); _g = np.arange(0, DUR + 1, 1 / 120); _m = np.zeros_like(_g)
for q_ in _c: _m[(_g >= q_['start']) & (_g < q_['end'])] = _o[q_['value']]
_k = np.exp(-.5 * (np.arange(-14, 15) / 4.2) ** 2); _m = np.convolve(_m, _k / _k.sum(), 'same'); mouth = lambda t: float(np.interp(t, _g, _m))
ramp = lambda t, a, d: e5((t - a) / d)
# ---------- cuts ----------
mid = lambda i: (end(i) + st(i + 1)) / 2
S0, S1 = 0.0, mid(0); S2, S2b = mid(1) + .05, w(2, 6) - .10; S3, S3b = mid(2), w(3, 6) - .04; S4, S4b = mid(3), w(4, 6) - .08; S5, S5b = mid(4), w(5, 3) - .12; S6, S7 = mid(5) + .04, mid(6)
CUTS = [S1, S2, S2b, S3, S3b, S4, S4b, S5, S5b, S6, S7]; T_LIT, T_TURN, T_RAIN = w(2, 3) + .12, w(4, 3) + .05, S5
shot = lambda t: sum(t >= c for c in CUTS)
# ---------- what changes in the room ----------
TW = .78                                    # twists a second while she works; an 'again' falls on the end of a swing
PH = lambda t: TAU * TW * (t - (w(3, 10) + .22)) + math.pi / 2
def dolly_ep(t):
    k = shot(t)
    if k == 1: a = ramp(t, w(1, 2) - .05, .35); return .50 * a * math.sin(TAU * .9 * (t - w(1, 2))), a * math.cos(TAU * .9 * (t - w(1, 2))), 0.0, 4.0
    if k in (10, 11): u = t - (w(6, 4) - .25); L_ = e5(u / .42) * (1 - e5((u - .60) / .30)); return .46 * math.sin(TAU * .7 * (t - 23.0)) * (1 - L_), math.cos(TAU * .7 * (t - 23.0)) * (1 - L_), 64 * L_, 1.62 + (u - .84)
    return .50 * math.sin(PH(t)), math.cos(PH(t)), 0.0, 4.0
C.dolly = dolly_ep
def peg_show(t):                            # she holds the dolly up to us, legs first
    k = e5((t + .25) / .75); b = math.sin(t * 2.1); d = unit(V(-.66, -.66, -.30) + V(.02, 0, .03) * b); o = V(-112, 500, 535) + V(-34, -70, -40) * (1 - k) + V(2, 3, 2) * b; y = d; x = unit(np.cross(y, V(.3, 0, 1))); z = np.cross(x, y); R = np.stack([x, y, z], 1) @ Rm((0, 1, 0), .9 * ramp(t, .9, 1.7) - .5); return R, o, d
C.PEG = lambda t: peg_show(t)[:2] if t < S1 else None
_crk = np.cumsum([TAU * .62 * e5((v - T_TURN) / .9) / 240 for v in np.arange(0, DUR + 1, 1 / 240)])
C.crank = lambda t: float(np.interp(t, np.arange(0, DUR + 1, 1 / 240), _crk)) + .8
C.feed = lambda t: C.crank(t) * NP / NG * RR + 130
C.FIRE = lambda t: 0.0 if t < T_LIT else .25 * ramp(t, T_LIT, .2) + .95 * ramp(t, T_LIT + .15, .7)
C.BUCKET = lambda t: shot(t) != 2; C.BOW = lambda t: 2.0 if shot(t) == 7 else 6.5; C.BOIL = lambda t: 1.0 if shot(t) == 3 else .5; C.STIR = lambda t: shot(t) == 3; C.STEAM = lambda t: 0.0 if t < S2b else (1.25 if shot(t) == 3 else .6)
C.FLOW = lambda t: 0.0 if t < T_TURN + .3 else (0.0 if shot(t) > 7 else ramp(t, T_TURN + .3, .9) + 1.0 * (shot(t) == 7))
rainy = lambda t: 1.0 if S5 <= t < S6 else 0.0
def day(t):                                 # two or three days go by in the window
    a, b = w(5, 9) + .02, S6
    return 1.0 if not a < t < b else .5 + .5 * math.cos(TAU * (t - a) / .66)
C.SUN = lambda t: 0.0 if rainy(t) else 1.0
def window_mat(s, m, t):
    if not rainy(t): return m['pagi']
    return s.mat('c_hujan', (1, 1, 1), None, f'hujan{int(round(day(t) * 9))}', 1, 1, lit=0, line=.5)
C.WINDOW = window_mat
def textures_e():
    textures_c(); s, c = _img(300, 420); c.set_source(lin(0, 0, 0, 420, (0, hx('#6d7f92')), (.6, hx('#9aa9b4')), (1, hx('#b7bfc0')))); c.paint(); rk = Random(2)
    for i in range(9): x, y = rk.uniform(-20, 300), rk.uniform(0, 150); shape(c, lambda c: smooth(c, [(x - 70, y), (x - 30, y - 26), (x + 20, y - 30), (x + 74, y - 6), (x + 60, y + 18), (x - 40, y + 20)]), hx('#7f8f9f', .8), lw=0)
    for k in range(3): shape(c, lambda c: smooth(c, [(-20, 440), (-20, 300 + 40 * k), (70, 275 + 42 * k), (170, 300 + 40 * k), (320, 270 + 45 * k), (320, 440)]), hx(('#87988a', '#71876f', '#5c755a')[k]), lw=2.6)
    shape(c, lambda c: c.rectangle(185, 262, 62, 52), hx('#8d5a4c'), lw=2.4); shape(c, lambda c: poly(c, [(176, 264), (216, 232), (256, 264)]), hx('#4b4754'), lw=2.4); shape(c, lambda c: c.rectangle(76, 262, 12, 46), hx('#5f4836'), lw=2.2); shape(c, lambda c: smooth(c, [(44, 264), (36, 224), (54, 190), (84, 176), (116, 194), (128, 232), (112, 266), (80, 276)]), hx('#4c6a44'), 'wool', 1.5, lw=2.6)
    for j in range(10):                     # the same view from night (0) to day (9)
        s2, c2 = _img(300, 420); c2.set_source_surface(s, 0, 0); c2.paint(); c2.set_source_rgba(.05, .08, .20, .80 * (1 - j / 9)); c2.paint(); surf_tex(f'hujan{j}', s2)
def rain(s, m, t):
    mt = s.mat('c_tirai', (.90, .95, 1.0), None, None, 1, 1, lit=0, line=0, gloss=0); rk = Random(3); iid = 740 << 8
    for i in range(90): x0, v, ph, l = rk.uniform(-20, WW + 60), rk.uniform(820, 1150), rk.random(), rk.uniform(34, 70); y = WH + 60 - (t * v + ph * (WH + 120)) % (WH + 120); a = V(WX + x0 - y * .10, WY + y, 7); lo, hi = max(0, y - l), min(WH, y); (s.tube([(WX + x0 - .10 * (WH - lo), WY + lo, 7), (WX + x0 - .10 * (WH - hi), WY + hi, 7)], [.9, 1.3], mt, iid, n=5, rn=3) if hi - lo > 6 and 0 < x0 - .10 * (WH - lo) < WW else None)
    for i in range(16): x0, v, ph = rk.uniform(8, WW - 8), rk.uniform(40, 120), rk.random(); y = WH - (t * v + ph * WH) % WH; x = x0 + 4 * math.sin(y * .05 + i); s.ball((WX + x, WY + y, 9), (3.2, 5, 2), m['tetes2'], iid + 1, n=8); s.tube([(WX + x, WY + y + 3, 8), (WX + x0 + 4 * math.sin((y + 26) * .05 + i), WY + min(WH, y + 26), 8)], [1.6, .4], mt, iid, n=5, rn=4)
# ---------- the airer: a rail on two ropes that he hauls up to the beams ----------
AX0, AX1, RPX, RPZ, PULL = -232.0, 250.0, -404.0, 232.0, 72.0; H0, H1 = S5b + .12, w(5, 9) - .15; NPULL = 3
hoist = lambda t: PULL * NPULL * (lambda u: u * u * (3 - 2 * u) * .35 + u * .65)(min(1, max(0, (t - H0) / (H1 - H0))))
def airer(s, m, t):
    k = shot(t); W = lambda n: (700 + n) << 8
    if k not in (9,): return
    h = hoist(t); y = 680 + h; top = 942.0; sw = 5 * math.sin(t * 3.1) * (1 - ramp(t, H1, 1.2)) ; C.LINE = lambda x: y + sw * (x - AX0) / (AX1 - AX0) - 3
    s.tube([(AX0, C.LINE(AX0) + 3, LZ), (AX1, C.LINE(AX1) + 3, LZ)], [7, 7], m['dolly'], W(0), n=12, rn=4, round_=(True, True)); X = (AX0 + 46, AX1 - 46)
    for i, x in enumerate(X): s.tube([(x, y + 4, LZ), (x, top, LZ)], [2.6, 2.6], m['tali'], W(1), n=6, rn=10); wheel(s, m, V(x, top, LZ), 11, h / 11, W(2) + i)
    s.tube([(X[1], top + 11, LZ), (RPX, top + 11, LZ)], [2.6, 2.6], m['tali'], W(1), n=6, rn=20); wheel(s, m, V(RPX, top, LZ), 11, h / 11, W(2) + 2); s.tube([(RPX - 2, top + 9, LZ), (RPX - 11, top, LZ + 4), (RPX - 8, 800, RPZ), (RPX, 640, RPZ), (RPX, 400, RPZ), (RPX + 2, 120, RPZ + 4), (RPX + 16, 10, RPZ + 12), (RPX + 50, 5, RPZ + 26), (RPX + 30, 5, RPZ + 52)], [2.8] * 9, m['tali'], W(3), n=7, rn=70)
    for j in range(26): yy = 860 - ((j * 30 + h) % 780); (s.ink([(RPX - 2.4, yy, RPZ + 2.4), (RPX + 2.4, yy - 7, RPZ + 2.4)], 1.5, (0, 0, 1), taper=False, lift=1) if yy < 640 else None)
    for i, (x, kind, mt, q) in enumerate(((-168, 'baju', 'putih', .96), (-52, 'kain', 'merahk', .9), (62, 'baju', 'biruk', .96), (160, 'kaus', 'hijauk', 1), (216, 'kain', 'putih', .62))): garment(s, m, W(4) + 16 * i, x, kind, mt, t * 1.0, q)
def wheel(s, m, c, r, a, iid): turned(s, [(0, r), (2, r + 2), (4, r - 1), (6, r - 1), (8, r + 2), (10, r)], c + V(0, 0, -5), m['gigi'], iid, n=22, smooth=False, d=V(0, 0, 1), up=(math.cos(a), math.sin(a), 0)); s.tube([c + V(0, 0, 7), c + V(0, 30, 7), c + V(0, 60, 0)], [(5, 2)] * 3, m['besi'], iid + 8, n=8, rn=6)
C.LAUNDRY = airer
# ---------- people ----------
blink = lambda t, L: max([0] + [1 - abs(t - a) / .085 for a in L])
def mixat(A, B, k):
    f = lambda a, b: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k; return dict(at=f(A['at'], B['at']), f=unit(f(A['f'], B['f'])), n=unit(f(A['n'], B['n'])), cu=A['cu'] * (1 - k) + B['cu'] * k, ix=A['ix'] * (1 - k) + B['ix'] * k, hint=tuple(f(A['hint'], B['hint'])))
DOWN = lambda sd: dict(at=V(sd * 84, 262, 26), f=unit(V(-.10 * sd, -.95, .28)), n=unit(V(-.95 * sd, .05, -.1)), cu=.42, ix=.36, hint=(1, -.6, -.5))
def host(s, t, x, z, facing, arms, **k): b = math.sin(t * 1.9); person(s, "suami", x, z, facing=facing, who=3, arms=arms, **dict(dict(shrug=(b, b), pelvis=(1.5 * math.sin(t * 1.1), 294.5 + .8 * b, 0)), **k)); return arms
def gest(t, L):
    """L: [(time, pose, seconds to get there)]: one pose eases into the next."""
    A = arm3d.pose(L[0][1])
    for t0, n, d in L[1:]:
        k = ramp(t, t0, d)
        if k > 0: B = arm3d.pose(n); A = [{q: a[q] * (1 - k) + b[q] * k for q in a} for a, b in zip(A, B)]
    return A
def shower(s, m, t):                        # shot 0: the washerwoman with the dolly in her hands
    R, o, d = peg_show(t); q = CAST['tukang_cuci']['size']; RF = Rm((0, 1, 0), FA); loc = lambda P_: RF.T @ (np.asarray(P_, float) - WP) / q; A = []
    for sd, l in ((-1, 262), (1, 150)): A.append(dict(at=loc(o + d * l), axis=RF.T @ (-d), cu=.88, ix=.84, hint=(1.0, -.8, -.3)))
    k = ramp(t, .55, .6); b = math.sin(t * 2.1)
    person(s, 'tukang_cuci', WP[0], WP[2], facing=FA, who=2, arms=A, feet=[(V(-36, 0, 12), -16, 0, 0), (V(36, 0, -14), 14, 0, 0)], pelvis=(0, 293 + .8 * b, 0), lean=.05, twist=.10, headr=(.30 * (1 - k) - .06 * k, .02 + .02 * b, -.05 * k), shrug=(2, 2), face=dict(eye=(.35 * (1 - k), .05), squint=blink(t, (1.45,)), smile=1.0 + .5 * k, brow=.35 + .10 * k, mouth=0)); return A
KP = V(-506, 0, 400); DOOR = V(-695, 95, 319)
def lighter(s, m, t):                       # shot 2: she kneels and puts a burning spill to the sticks
    k = ramp(t, S2 + .15, T_LIT - S2 - .18); back = ramp(t, T_LIT + .22, .5); q = CAST['tukang_cuci']['size']; FK = -math.pi / 2 + .10; RF = Rm((0, 1, 0), FK); loc = lambda P_: RF.T @ (np.asarray(P_, float) - KP) / q
    tip = (V(-676, 262, 452) * (1 - k) + (DOOR + V(8, -28, 44)) * k) * (1 - back) + V(-668, 196, 448) * back + V(0, 26, 10) * 4 * k * (1 - k); d = unit(V(.80, .50, .20) * (1 - .3 * k) + V(.3, .5, .1) * .3 * k); W = lambda n: (760 + n) << 8
    s.tube([tip, tip + d * 50, tip + d * 104], [2.6, 3.2, 3.4], m['pinus'], W(0), n=8, rn=6); fl = lambda h, r, mt, j: s.tube([tip + V(1.5 * math.sin(t * 15 + v * 4) * v, h * v - 3, j) for v in np.linspace(0, 1, 7)], [r * v for v in (.5, 1, .95, .7, .42, .2, .02)], m[mt], W(1) + j, n=10, rn=14); g = 1 + .15 * math.sin(t * 19); fl(30 * g, 7.5, 'api1', 0); fl(22 * g, 5, 'api2', 3); fl(13 * g, 3, 'api3', 5)
    left = dict(at=loc(tip + d * 78), axis=RF.T @ (-d), cu=.86, ix=.80, hint=(.8, -.9, -.3)); right = dict(at=V(-44, 150, 92), f=unit(V(.2, -.5, .8)), n=unit(V(.1, -.9, -.5)), cu=.36, ix=.3, hint=(1, -.5, -.3)); A = [right, left]; b = math.sin(t * 1.9)
    person(s, 'tukang_cuci', KP[0], KP[2], facing=FK, who=2, arms=A, feet=[(V(-30, 0, -96), 0, 0, 0), (V(30, 0, -104), 0, 0, 0)], pelvis=(0, 122 + b - 6 * k * (1 - back), 0), lean=.30 + .16 * k * (1 - back), twist=-.10, headr=(.10, .22 - .16 * back, 0), face=dict(eye=(.0, .45 * (1 - back) + .15), squint=blink(t, (S2 + .5, T_LIT + .55)), smile=.6 + .5 * back, brow=.3 + .5 * back, mouth=.14 * back)); return A
SP = V(-418, 0, 196)
def stirrer(s, m, t):                       # shot 3: she stirs the whites with a pole
    q = CAST['tukang_cuci']['size']; FS = -math.pi / 2 + .16; RF = Rm((0, 1, 0), FS); loc = lambda P_: RF.T @ (np.asarray(P_, float) - SP) / q; a = TAU * .55 * t; B = CP + V(-6 + 30 * math.cos(a), 30, 34 * math.sin(a)); H = V(-512 + 11 * math.cos(a), 560, 214 + 13 * math.sin(a)); d = unit(H - B); s.tube([B - d * 20, B + d * 130, B + d * 246], [7.4, 6.6, 6.8], m['dolly'], 770 << 8, n=12, rn=8, round_=(True, True))
    A = [dict(at=loc(B + d * l), axis=RF.T @ d * sg, cu=.86, ix=.82, hint=h_) for l, sg, h_ in ((210, 1, (1, -.7, -.3)), (154, 1, (1, -.9, -.2)))]; b = math.sin(a)
    person(s, 'tukang_cuci', SP[0], SP[2], facing=FS, who=2, arms=A, pelvis=(0, 292, 2 + 3 * math.cos(a)), lean=.15 + .03 * math.cos(a), twist=.06 * b, headr=(.16, .20, .02 * b), hem=(2 * b, 0), face=dict(eye=(.1, .5), squint=blink(t, (S2b + .9,)), smile=.8, brow=.4)); return A
HX, HZ_ = -316.0, 246.0
def hauler(s, m, t):                        # shot 9: hand over hand on the rope, then a look at the washing above him
    FH = -1.12; P0 = V(HX, 0, HZ_); RF = Rm((0, 1, 0), FH); loc = lambda P_: RF.T @ (np.asarray(P_, float) - P0); h = hoist(t) / PULL; i = min(NPULL - 1, int(h)); u = h - i; hi, lo = 612.0, 612.0 - PULL; A = [None, None]; done = ramp(t, H1 + .05, .5)
    for sd in (0, 1):
        pulling = (i % 2) == sd; y = hi - PULL * u if pulling else lo + PULL * e5(u) if (i > 0 or sd == 0) else lo + PULL * e5(u); off = 0 if pulling else 15 * math.sin(math.pi * u); y -= 26 * (sd == 1 and False)
        y = y + (0 if sd == 0 else -20 * 0); A[sd] = dict(at=loc(V(RPX + off, y - 34 * (sd == 1) * 1.0, RPZ + 2 + off * .6)), axis=RF.T @ V(0, 1, 0), cu=.88 - .5 * (off / 15), ix=.84 - .5 * (off / 15), hint=(1.0, -.5, -.4))
    upn = ramp(t, H0 + .9, .7); b = math.sin(t * 2); wgt = math.sin(math.pi * u) * (h < NPULL)
    person(s, 'suami', HX, HZ_, facing=FH, who=3, arms=A, feet=[(V(-34, 0, 26), -12, 0, 0), (V(34, 0, -24), 16, 0, 0)], pelvis=(0, 292 - 5 * wgt, -5 * wgt), lean=-.03 - .04 * wgt, twist=.10 * (1 if i % 2 else -1) * wgt, headr=(.10 + .42 * upn, -.20 - .20 * upn, -.06 * upn), face=dict(eye=(.2 * upn, -.45), squint=blink(t, (S5b + .6, 21.3)), smile=.7, brow=.5 + .3 * upn, mouth=mouth(t))); return A
def people(s, m, t):
    k = shot(t); mo = mouth(t); A = []
    if k == 0: A = shower(s, m, t)
    elif k == 1:
        p = ramp(t, w(1, 3) - .22, .30); nod = .05 * math.exp(-((t - w(1, 4) - .08) / .12) ** 2); A = washer(s, m, t, headr=(.16, .10, 0), face=dict(eye=(.10, .30), squint=blink(t, (3.6,)), smile=.9)); L = mixat(DOWN(1), dict(at=V(46, 436, 132), f=unit(V(-.13, .30, 1)), n=unit(V(-.5, -.8, .1)), cu=.90, ix=.03, hint=(1, -.7, .1)), p); A = A + host(s, t, -6, 566, .06, [DOWN(-1), L], lean=.03 + .05 * p, twist=-.10 * p, headr=(.02, .02 + nod, .03), face=dict(eye=(0, 0), squint=blink(t, (S1 + .35,)), smile=.9, brow=.4 + .5 * p, mouth=mo))
    elif k == 2: A = lighter(s, m, t)
    elif k == 3: A = stirrer(s, m, t)
    elif k in (4, 5): A = washer(s, m, t, headr=(-.10 * math.sin(PH(t) - .6), .16, .03 * math.sin(PH(t))), face=dict(eye=(0, .5), squint=blink(t, (9.6, 11.3)), smile=.85, brow=.4, mouth=.05))
    elif k in (6, 7): A = turner(s, m, t, look=1.25 * (1 - ramp(t, T_TURN - .25, .5)), face=dict(mouth=mo, squint=blink(t, (13.5, 15.9))))
    elif k == 9: A = hauler(s, m, t)
    elif k in (10, 11):
        a = w(6, 2); g = gest(t, [(0, 'rest', 0), (S6 + .02, 'chest', .01), (w(6, 2) + .15, 'weigh', .45), (w(6, 4), 'size', .40), (w(7, 1) - .1, 'open', .5), (w(7, 5), 'small', .45), (end(7) + .05, 'hip', .5)]); tilt = .07 * ramp(t, w(7, 4), .4)
        sh = 9 * math.exp(-((t - w(6, 7) - .1) / .28) ** 2); A = washer(s, m, t, headr=(.12, .12, 0), face=dict(eye=(.1, .4), smile=.5)); host(s, t, -6, 760, .05, g, shrug=(sh, sh), lean=.03 + .04 * ramp(t, w(7, 1), .5), twist=.05 * math.sin(t * 1.7), side=.02 * math.sin(t * 1.3), headr=(.06 * math.sin(t * 1.9), .02 + .04 * math.sin(t * 2.7), tilt + .03 * math.sin(t * 1.5)), face=dict(eye=(0, 0), squint=blink(t, (S6 + .9, S7 + .4, S7 + 2.1)), smile=.9 + .4 * ramp(t, end(7), .3), brow=.45 + .3 * ramp(t, w(7, 4), .35), mouth=mo))
    return A
# ---------- camera ----------
def cams(t):
    k = shot(t); a = ([0.0] + CUTS)[k]; b = (CUTS + [DUR])[k]; u = (t - a) / (b - a); e = u * u * (3 - 2 * u)
    if k == 0: return (V(70 - 16 * u, 480, 985 - 40 * u), V(-236, 466, 450), 1.72, 0)
    if k == 1: return (V(40, 440, 1340 - 50 * u), V(-150, 440, 450), 1.47, 0)
    if k == 2: return (V(-500 - 10 * u, 330, 1110 - 30 * u), V(-598, 262, 360), 1.66, 0)
    if k == 3: return (V(-330 - 60 * e, 520 + 30 * e, 1180 - 60 * e), V(-590 - 30 * e, 372 + 52 * e, 180), 1.66 + .42 * e, 0)
    if k == 4: return (V(70 - 40 * u, 480, 1150 - 30 * u), V(-292, 408, 420), 1.52, 0)
    if k == 5: return (TB + V(150 - 50 * u, 500 - 10 * u, 300), TB + V(-4, 291, 0), 1.42, 0)
    if k == 6: return (V(560 - 60 * u, 560, 1240 - 40 * u), V(352, 440, 400), 1.50 + .12 * u, 0)
    if k == 7: return (V(-150 + 20 * u, 462, 668), V(184, 412, 424), 1.16 + .08 * u, 0)
    if k == 8: return (V(-85 + 10 * u, 610, 560 - 40 * u), V(-85, 634, 0), 1.25, 0)
    if k == 9: return (V(70, 330 - 30 * e, 1210), V(-116, 590 + 28 * e, 200), 1.34, 0)
    if k == 10: return (V(46, 462, 1400 - 30 * u), V(-22, 474, 700), 1.46, 0)
    return (V(40, 478, 1370 - 60 * e), V(-14, 492, 700), 1.56, 0)
def warm(I, cam, depth, pos, rad_, k, col=(1.0, .58, .22)):
    eye, D, _ = C.world(I, cam, depth); P = eye + depth[..., None] * D; g = k * np.exp(-np.linalg.norm(P - pos, axis=-1) / rad_); return I * (1 + g[..., None] * np.array(col))
# ---------- captions ----------
FONT = 'DejaVu Sans'; CY = 366
def groups():
    G = []
    for s in SEG:
        W = s['words']; i = 0
        while i < len(W):
            j = i + 1
            while j < len(W) and j - i < 3 and W[j - 1][0][-1] not in ',.?' and sum(len(x[0]) + 1 for x in W[i:j + 1]) <= 17: j += 1
            G.append(W[i:j]); i = j
    return [(g[0][1], (G[n + 1][0][1] if n + 1 < len(G) and G[n + 1][0][1] - g[-1][2] < .30 else g[-1][2] + .12), g) for n, g in enumerate(G)]
GRP = groups()
def caption(I, t):
    for a, b, g in GRP:
        if a <= t < b:
            Hd, Wd = I.shape[:2]; k = Wd / 1080; h = int(200 * k); y0 = int((CY - 130) * k); S = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wd, h); c = cairo.Context(S); c.scale(k, k); c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); fs = 84; X = [x[0].upper().strip(',.?') for x in g]; c.set_font_size(fs); ws = [c.text_extents(x + ' ')[4] for x in X]; tot = sum(ws) - c.text_extents(' ')[4]
            if tot > 880: fs *= 880 / tot; c.set_font_size(fs); ws = [c.text_extents(x + ' ')[4] for x in X]; tot = sum(ws) - c.text_extents(' ')[4]
            p = 1 + .10 * (1 - e5((t - a) / .13)); c.translate(540, 130); c.scale(p, p); x = -tot / 2; c.set_line_join(cairo.LINE_JOIN_ROUND)
            for (wd, wa, wb), tx, l in zip(g, X, ws): c.new_path(); c.move_to(x, 0); c.text_path(tx); c.set_source_rgba(.07, .05, .06, 1); c.set_line_width(17); c.stroke_preserve(); on = wa <= t < wb + .04; c.set_source_rgba(*((1, .85, .29, 1) if on else (1, 1, 1, 1))); c.fill(); x += l
            S.flush(); A = np.frombuffer(bytes(S.get_data()), np.uint8).reshape(h, -1, 4)[:, :Wd].astype(np.float32) / 255; al = A[..., 3:]; I = I.copy(); I[y0:y0 + h] = I[y0:y0 + h] * (1 - al) + A[..., 2::-1]; return I
    return I
def frame(t, Wd=1080, Hd=1920, ss=2, cam=None, info=None, text=True):
    s = Scene(); m = mats_c(s); k = shot(t); cam = cam or cams(t); s.eye = cam[0]; C.room_c(s, m, t)
    if k not in (7, 9): C.tub(s, m, t)
    if k not in (8, 9): C.mangle(s, m, t)
    if rainy(t): rain(s, m, t)
    A = people(s, m, t)
    if info is not None: info.append([(q['miss'], q['bend'], q['tilt']) for q in A if 'miss' in q])
    d = day(t); r = rainy(t); T0 = np.array([(.54, .55, .68), (1.03, 1.01, .97), (1, .90, .70)]); TR = np.array([(.50, .54, .68), (.86, .90, .96), (.9, .92, .95)]); TN = np.array([(.22, .26, .44), (.44, .50, .74), (.6, .7, 1.)]); tn = T0 if not r else TR * d + TN * (1 - d)
    I = s.render(Wd, Hd, cam, light=(-.50, .60, .70), ss=ss, box=(V(0, 420, 560), 1750), shadow=3600, lw=1.6, bg=np.zeros((Hd, Wd, 3), np.float32), tones=tuple(map(tuple, tn)))[..., :3]
    if k in (2, 3, 4): I = warm(I, cam, s.depth, DOOR + V(0, 0, 70), 120, 1.1 * C.FIRE(t) * (1 + .08 * math.sin(t * 11) + .05 * math.sin(t * 17)))
    I = C.air(np.clip(I, 0, 1), cam, s.depth, t); I = np.clip(I * (VIG if Wd == 1080 else 1), 0, 1); I = caption(I, t) if text else I
    return np.clip(I, 0, 1).astype(np.float32)
if __name__ == '__main__':
    textures_e(); os.makedirs('out', exist_ok=True)
    if sys.argv[1] == 'part':                # every n-th block of frames, so that each core gets a fair share
        k0, n, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; a, b = TOT * k0 // n, TOT * (k0 + 1) // n; ff = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r {FPS} -i - -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p {out}'.split(), stdin=subprocess.PIPE); info = []; t0 = time.time()
        for i in range(a, b): ff.stdin.write((frame(i / FPS, info=info) * 255).astype(np.uint8).tobytes())
        ff.stdin.close(); ff.wait(); Q = np.array([q for f in info for q in f]); print(out, b - a, 'frames', round(time.time() - t0), 's', 'hand miss', Q[:, 0].max().round(1), 'elbow max', Q[:, 1].max().round(), 'wrist max', Q[:, 2].max().round())
    elif sys.argv[1] == 'kecil':             # small and quick, to judge the movement
        k0, n, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; ff = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 432x768 -r 15 -i - -c:v libx264 -crf 20 -pix_fmt yuv420p {out}'.split(), stdin=subprocess.PIPE); K = TOT // 2; info = []
        for i in range(K * k0 // n, K * (k0 + 1) // n): ff.stdin.write((frame(i / 15, 432, 768, ss=2, info=info) * 255).astype(np.uint8).tobytes())
        ff.stdin.close(); ff.wait(); Q = [(i, q) for i, f in enumerate(info) for q in f]; print(out, 'hand miss', max((round(float(q[0]), 1), round((K * k0 // n + i) / 15, 2)) for i, q in Q), 'elbow', max(round(float(q[1])) for i, q in Q), 'wrist', max((round(float(q[2])), round((K * k0 // n + i) / 15, 2)) for i, q in Q))
    else:
        from PIL import Image; L = sys.argv[2:]; n = len(L); P = []
        for i, t in enumerate(L): a = time.time(); info = []; I = frame(float(t), 540, 960, info=info); print(t, 'shot', shot(float(t)), round(time.time() - a, 1), 's', [[round(float(q), 1) for q in c] for c in info[0]]); P.append(Image.fromarray((I * 255).astype(np.uint8)))
        o = Image.new('RGB', (544 * min(4, n), 964 * ((n + 3) // 4))); [o.paste(p, (544 * (i % 4), 964 * (i // 4))) for i, p in enumerate(P)]; o.save('z.png')
