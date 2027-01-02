"""The catalogue: every picture the engine can draw by itself, and the moment in it that a spoken word can land on.
A picture is asked for with (action, x = seconds into the shot, ev = second at which the named thing happens, dur, t = time in the episode, mouth).
python3 adegan.py lembar id ... | uji id dur ev (numbers for the movement)"""
import os, sys, math, time, numpy as np
import cuci as C, dapur as DP, tongkat as TK, kerumunan as KR, street as ST, jalan3 as J3, man as MAN, arm3d
from cuci import *; from street import _img, KH, ZN, ZS, KERB, LAMPX, LX0; from orang import CAST, person, stroll, walking; from random import Random
from types import SimpleNamespace
K = SimpleNamespace(x=0.0, ev=1.0, dur=3.0, t=0.0, mo=0.0, gest='open', seed=0, rep=0)
ramp = lambda a, d: e5((K.x - a) / d); M = 384.0
def again(c): return (c[0], c[1], c[2] * 1.24, c[3]) if K.rep else c      # the same picture a second time: closer
def blink(): return max(0, 1 - min(abs((K.x + .9 * (K.seed % 3)) % 2.7 - .55), abs((K.x + .9 * (K.seed % 3)) % 4.9 - 3.4)) / .085)
def mixat(A, B, k):
    f = lambda a, b: np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k; return dict(at=f(A['at'], B['at']), f=unit(f(A['f'], B['f'])), n=unit(f(A['n'], B['n'])), cu=A['cu'] * (1 - k) + B['cu'] * k, ix=A['ix'] * (1 - k) + B['ix'] * k, hint=tuple(f(A['hint'], B['hint'])))
DOWN = lambda sd: dict(at=V(sd * 84, 262, 26), f=unit(V(-.10 * sd, -.95, .28)), n=unit(V(-.95 * sd, .05, -.1)), cu=.42, ix=.36, hint=(1, -.6, -.5))
# ---------- the host speaking: one gesture, and its peak falls on the word ----------
GEST = dict(open='spreads both hands, explaining', you='points straight at the viewer', big='hands wide apart, something big or many', small='hands close together, something small', me='hand on his chest', shrug='shoulders up, palms out, a question or surprise', hip='hand on the hip, one hand open, ending')
def speaker(s, who, x, z, y, facing, wid, k=1.0):
    g, e = K.gest, K.ev; b = math.sin(K.t * 1.9); up = ramp(e - .42, .42); off = 1 - ramp(max(e + 1.3, 1.9), .7); sh = 0; lean = .03; tw = .05 * math.sin(K.t * 1.1)
    if g == 'you':
        arms = [DOWN(-1), mixat(DOWN(1), dict(at=V(46, 436, 132), f=unit(V(-.13, .30, 1)), n=unit(V(-.5, -.8, .1)), cu=.90, ix=.03, hint=(1, -.7, .1)), up * (.25 + .75 * off))]; lean += .05 * up; tw -= .10 * up
    else:
        n = dict(open='open', big='size', small='small', me='chest', shrug='weigh', hip='hip').get(g, 'open'); pre = 'weigh' if g in ('open', 'hip', 'small') else 'open'; A = arm3d.pose('rest')
        for p, w_ in ((pre, .55 * ramp(.0, .55)), (n, up), ('rest', .45 * (1 - off))): B = arm3d.pose(p); A = [{q: a[q] * (1 - w_) + c[q] * w_ for q in a} for a, c in zip(A, B)]
        arms = A; sh = 9 * up * off if g == 'shrug' else 0; lean += .03 * up
    nod = .05 * math.exp(-((K.x - e - .05) / .14) ** 2)
    person(s, who, x, z, y=y, facing=facing, who=wid, arms=arms, shrug=(b + sh, b + sh), pelvis=(1.5 * math.sin(K.t * 1.1), 294.5 + .8 * b, 0), lean=lean, twist=tw, side=.02 * math.sin(K.t * 1.3), headr=(.06 * math.sin(K.t * 1.7), .02 + .03 * math.sin(K.t * 2.3) + nod, (.07 * up if g == 'shrug' else .03 * math.sin(K.t * 1.5))), face=dict(eye=(0, 0), squint=blink(), smile=.85, brow=.4 + .4 * up, mouth=K.mo)); return arms
# ================= wash house =================
def sky_tex():
    """The view through the window by day and by night, dry and wet."""
    for nm, top, low, cl in (('hujan', ('#6d7f92', '#9aa9b4', '#b7bfc0'), ('#87988a', '#71876f', '#5c755a'), '#7f8f9f'), ('cerah', ('#8fc0dc', '#cfe3df', '#f7e0a8'), ('#9cb87a', '#7fa466', '#648f55'), '#f4f3ea')):
        s, c = _img(300, 420); c.set_source(lin(0, 0, 0, 420, *((a, hx(q)) for a, q in zip((0, .6, 1), top)))); c.paint(); rk = Random(2)
        for i in range(9 if nm == 'hujan' else 3): x, y = rk.uniform(-20, 300), rk.uniform(0, 150); shape(c, lambda c: smooth(c, [(x - 70, y), (x - 30, y - 26), (x + 20, y - 30), (x + 74, y - 6), (x + 60, y + 18), (x - 40, y + 20)]), hx(cl, .8), lw=0)
        for k in range(3): shape(c, lambda c: smooth(c, [(-20, 440), (-20, 300 + 40 * k), (70, 275 + 42 * k), (170, 300 + 40 * k), (320, 270 + 45 * k), (320, 440)]), hx(low[k]), lw=2.6)
        shape(c, lambda c: c.rectangle(185, 262, 62, 52), hx('#8d5a4c'), lw=2.4); shape(c, lambda c: poly(c, [(176, 264), (216, 232), (256, 264)]), hx('#4b4754'), lw=2.4); shape(c, lambda c: c.rectangle(76, 262, 12, 46), hx('#5f4836'), lw=2.2); shape(c, lambda c: smooth(c, [(44, 264), (36, 224), (54, 190), (84, 176), (116, 194), (128, 232), (112, 266), (80, 276)]), hx('#4c6a44'), 'wool', 1.5, lw=2.6)
        for j in range(10): s2, c2 = _img(300, 420); c2.set_source_surface(s, 0, 0); c2.paint(); c2.set_source_rgba(.05, .08, .20, .80 * (1 - j / 9)); c2.paint(); surf_tex(f'{nm}{j}', s2)
def rain(s, m, t):
    mt = s.mat('c_tirai', (.90, .95, 1.0), None, None, 1, 1, lit=0, line=0, gloss=0); rk = Random(3); iid = 740 << 8
    for i in range(90): x0, v, ph, l = rk.uniform(-20, WW + 60), rk.uniform(820, 1150), rk.random(), rk.uniform(34, 70); y = WH + 60 - (t * v + ph * (WH + 120)) % (WH + 120); lo, hi = max(0, y - l), min(WH, y); (s.tube([(WX + x0 - .10 * (WH - lo), WY + lo, 7), (WX + x0 - .10 * (WH - hi), WY + hi, 7)], [.9, 1.3], mt, iid, n=5, rn=3) if hi - lo > 6 and 0 < x0 - .10 * (WH - lo) < WW else None)
    for i in range(16): x0, v, ph = rk.uniform(8, WW - 8), rk.uniform(40, 120), rk.random(); y = WH - (t * v + ph * WH) % WH; x = x0 + 4 * math.sin(y * .05 + i); s.ball((WX + x, WY + y, 9), (3.2, 5, 2), m['tetes2'], iid + 1, n=8); s.tube([(WX + x, WY + y + 3, 8), (WX + x0 + 4 * math.sin((y + 26) * .05 + i), WY + min(WH, y + 26), 8)], [1.6, .4], mt, iid, n=5, rn=4)
TW = .78; PH = lambda: TAU * TW * (K.x - K.ev) + math.pi / 2; KP = V(-506, 0, 400); DOOR = V(-695, 95, 319); SP = V(-418, 0, 196)
def turned_by():                            # how far the crank has gone: still until the word, then up to speed
    u = (K.x - T_()) / .9; return TAU * .62 * (.9 * (u ** 6 - 3 * u ** 5 + 2.5 * u ** 4) if 0 < u < 1 else 0 if u <= 0 else .45 + .9 * (u - 1)) + .8
T_ = lambda: K.ev if K.a == 'mangle_start' else -2.0
def peg_show():                             # she holds the dolly up to us, legs first, and turns it on the word
    k = ramp(-.25, .75); b = math.sin(K.t * 2.1); d = unit(V(-.66, -.66, -.30) + V(.02, 0, .03) * b); o = V(-112, 500, 535) + V(-34, -70, -40) * (1 - k) + V(2, 3, 2) * b; y = d; x = unit(np.cross(y, V(.3, 0, 1))); z = np.cross(x, y); R = np.stack([x, y, z], 1) @ Rm((0, 1, 0), 1.0 * ramp(K.ev - .5, 1.5) - .5); return R, o, d
def hooks():
    a = K.a; lit = lambda q: 0.0 if K.x < K.ev else .25 * ramp(K.ev, .2) + .95 * ramp(K.ev + .15, .7); dur_ = K.dur
    C.dolly = lambda t: (.50 * math.sin(PH()), math.cos(PH()), 0.0, 4.0); C.PEG = lambda t: peg_show()[:2] if a == 'show_dolly' else None; C.crank = lambda t: turned_by(); C.feed = lambda t: C.crank(t) * NP / NG * RR + 130
    C.FIRE = lit if a == 'light_fire' else lambda t: 1.0; C.BUCKET = lambda t: a != 'light_fire'; C.BOW = lambda t: 2.0 if a == 'squeeze_water' else 6.5; C.BOIL = lambda t: .45 + .55 * ramp(K.ev - .4, .8) if a == 'boil_wash' else .5; C.STIR = lambda t: a == 'boil_wash'; C.STEAM = lambda t: 0.0 if a == 'light_fire' else .7 + .6 * ramp(K.ev - .4, .8) if a == 'boil_wash' else .6
    C.FLOW = lambda t: 0.0 if a != 'squeeze_water' and a != 'mangle_start' else ramp(K.ev + .3, .9) if a == 'mangle_start' else 1.3 + .7 * ramp(K.ev - .2, .5); C.SUN = lambda t: 0.0 if wet() else dayl(); C.LAUNDRY = airer if a == 'hang_indoors' else None
    C.WINDOW = lambda s, m, t: m['pagi'] if a not in ('rain_window', 'hang_indoors', 'days_pass') else s.mat('c_jendela', (1, 1, 1), None, f"{'hujan' if wet() else 'cerah'}{int(round(dayl() * 9))}", 1, 1, lit=0, line=.5)
wet = lambda: K.a in ('rain_window', 'hang_indoors')
dayl = lambda: 1.0 if K.a != 'days_pass' or K.x < K.ev - .25 else .5 + .5 * math.cos(TAU * (K.x - K.ev + .25) / .95)
AX0, AX1, RPX, RPZ, PULL = -232.0, 250.0, -404.0, 232.0, 72.0; NPULL = 3; H0 = lambda: max(.05, K.ev - .1); H1 = lambda: H0() + 1.75
hoist = lambda: PULL * NPULL * (lambda u: u * u * (3 - 2 * u) * .35 + u * .65)(min(1, max(0, (K.x - H0()) / (H1() - H0()))))
def wheel(s, m, c, r, a, iid): turned(s, [(0, r), (2, r + 2), (4, r - 1), (6, r - 1), (8, r + 2), (10, r)], c + V(0, 0, -5), m['gigi'], iid, n=22, smooth=False, d=V(0, 0, 1), up=(math.cos(a), math.sin(a), 0)); s.tube([c + V(0, 0, 7), c + V(0, 30, 7), c + V(0, 60, 0)], [(5, 2)] * 3, m['besi'], iid + 8, n=8, rn=6)
def airer(s, m, t):
    W = lambda n: (700 + n) << 8; h = hoist(); y = 680 + h; top = 942.0; sw = 5 * math.sin(K.t * 3.1) * (1 - ramp(H1(), 1.2)); C.LINE = lambda x: y + sw * (x - AX0) / (AX1 - AX0) - 3
    s.tube([(AX0, C.LINE(AX0) + 3, LZ), (AX1, C.LINE(AX1) + 3, LZ)], [7, 7], m['dolly'], W(0), n=12, rn=4, round_=(True, True)); X = (AX0 + 46, AX1 - 46)
    for i, x in enumerate(X): s.tube([(x, y + 4, LZ), (x, top, LZ)], [2.6, 2.6], m['tali'], W(1), n=6, rn=10); wheel(s, m, V(x, top, LZ), 11, h / 11, W(2) + i)
    s.tube([(X[1], top + 11, LZ), (RPX, top + 11, LZ)], [2.6, 2.6], m['tali'], W(1), n=6, rn=20); wheel(s, m, V(RPX, top, LZ), 11, h / 11, W(2) + 2); s.tube([(RPX - 2, top + 9, LZ), (RPX - 11, top, LZ + 4), (RPX - 8, 800, RPZ), (RPX, 640, RPZ), (RPX, 400, RPZ), (RPX + 2, 120, RPZ + 4), (RPX + 16, 10, RPZ + 12), (RPX + 50, 5, RPZ + 26), (RPX + 30, 5, RPZ + 52)], [2.8] * 9, m['tali'], W(3), n=7, rn=70)
    for j in range(26): yy = 860 - ((j * 30 + h) % 780); (s.ink([(RPX - 2.4, yy, RPZ + 2.4), (RPX + 2.4, yy - 7, RPZ + 2.4)], 1.5, (0, 0, 1), taper=False, lift=1) if yy < 640 else None)
    for i, (x, kind, mt, q) in enumerate(((-168, 'baju', 'putih', .96), (-52, 'kain', 'merahk', .9), (62, 'baju', 'biruk', .96), (160, 'kaus', 'hijauk', 1), (216, 'kain', 'putih', .62))): garment(s, m, W(4) + 16 * i, x, kind, mt, K.t, q)
_LINE = C.LINE
def shower(s, m):
    R, o, d = peg_show(); q = CAST['tukang_cuci']['size']; RF = Rm((0, 1, 0), FA); loc = lambda P_: RF.T @ (np.asarray(P_, float) - WP) / q; A = [dict(at=loc(o + d * l), axis=RF.T @ (-d), cu=.88, ix=.84, hint=(1.0, -.8, -.3)) for l in (262, 150)]; k = ramp(.3, .6); b = math.sin(K.t * 2.1)
    person(s, 'tukang_cuci', WP[0], WP[2], facing=FA, who=2, arms=A, feet=[(V(-36, 0, 12), -16, 0, 0), (V(36, 0, -14), 14, 0, 0)], pelvis=(0, 293 + .8 * b, 0), lean=.05, twist=.10, headr=(.30 * (1 - k) - .06 * k, .02 + .02 * b, -.05 * k), shrug=(2, 2), face=dict(eye=(.35 * (1 - k), .05), squint=blink(), smile=1.0 + .5 * k, brow=.35 + .10 * k, mouth=0)); return A
def lighter(s, m):
    E = K.ev; k = ramp(E - .95, .78); back = ramp(E + .22, .5); q = CAST['tukang_cuci']['size']; FK = -math.pi / 2 + .10; RF = Rm((0, 1, 0), FK); loc = lambda P_: RF.T @ (np.asarray(P_, float) - KP) / q; t = K.t
    tip = (V(-676, 262, 452) * (1 - k) + (DOOR + V(8, -28, 44)) * k) * (1 - back) + V(-668, 196, 448) * back + V(0, 26, 10) * 4 * k * (1 - k); d = unit(V(.80, .50, .20) * (1 - .3 * k) + V(.3, .5, .1) * .3 * k); W = lambda n: (760 + n) << 8
    s.tube([tip, tip + d * 50, tip + d * 104], [2.6, 3.2, 3.4], m['pinus'], W(0), n=8, rn=6); flame3(s, m, tip, t, W(1))
    left = dict(at=loc(tip + d * 78), axis=RF.T @ (-d), cu=.86, ix=.80, hint=(.8, -.9, -.3)); right = dict(at=V(-44, 150, 92), f=unit(V(.2, -.5, .8)), n=unit(V(.1, -.9, -.5)), cu=.36, ix=.3, hint=(1, -.5, -.3)); A = [right, left]; b = math.sin(t * 1.9)
    person(s, 'tukang_cuci', KP[0], KP[2], facing=FK, who=2, arms=A, feet=[(V(-30, 0, -96), 0, 0, 0), (V(30, 0, -104), 0, 0, 0)], pelvis=(0, 122 + b - 6 * k * (1 - back), 0), lean=.30 + .16 * k * (1 - back), twist=-.10, headr=(.10, .22 - .16 * back, 0), face=dict(eye=(.0, .45 * (1 - back) + .15), squint=blink(), smile=.6 + .5 * back, brow=.3 + .5 * back, mouth=.14 * back)); return A
def flame3(s, m, tip, t, iid, z=1.0):
    g = z * (1 + .15 * math.sin(t * 19)); fl = lambda h, r, mt, j: s.tube([tip + V(1.5 * math.sin(t * 15 + v * 4) * v, h * v - 3, j) for v in np.linspace(0, 1, 7)], [r * v for v in (.5, 1, .95, .7, .42, .2, .02)], m[mt], iid + j, n=10, rn=14); fl(30 * g, 7.5 * z, 'api1', 0); fl(22 * g, 5 * z, 'api2', 3); fl(13 * g, 3 * z, 'api3', 5)
def stirrer(s, m):
    t = K.t; q = CAST['tukang_cuci']['size']; FS = -math.pi / 2 + .16; RF = Rm((0, 1, 0), FS); loc = lambda P_: RF.T @ (np.asarray(P_, float) - SP) / q; a = TAU * .55 * t; B = CP + V(-6 + 30 * math.cos(a), 30, 34 * math.sin(a)); H = V(-512 + 11 * math.cos(a), 560, 214 + 13 * math.sin(a)); d = unit(H - B); s.tube([B - d * 20, B + d * 130, B + d * 246], [7.4, 6.6, 6.8], m['dolly'], 770 << 8, n=12, rn=8, round_=(True, True))
    A = [dict(at=loc(B + d * l), axis=RF.T @ d, cu=.86, ix=.82, hint=h_) for l, h_ in ((210, (1, -.7, -.3)), (154, (1, -.9, -.2)))]; b = math.sin(a)
    person(s, 'tukang_cuci', SP[0], SP[2], facing=FS, who=2, arms=A, pelvis=(0, 292, 2 + 3 * math.cos(a)), lean=.15 + .03 * math.cos(a), twist=.06 * b, headr=(.16, .20, .02 * b), hem=(2 * b, 0), face=dict(eye=(.1, .5), squint=blink(), smile=.8, brow=.4)); return A
HX, HZ_ = -316.0, 246.0
def hauler(s, m):
    FH = -1.12; P0 = V(HX, 0, HZ_); RF = Rm((0, 1, 0), FH); loc = lambda P_: RF.T @ (np.asarray(P_, float) - P0); h = hoist() / PULL; i = min(NPULL - 1, int(h)); u = h - i; hi, lo = 612.0, 612.0 - PULL; A = [None, None]
    for sd in (0, 1): pulling = (i % 2) == sd; y = hi - PULL * u if pulling else lo + PULL * e5(u); off = 0 if pulling else 15 * math.sin(math.pi * u); A[sd] = dict(at=loc(V(RPX + off, y - 34 * (sd == 1), RPZ + 2 + off * .6)), axis=RF.T @ V(0, 1, 0), cu=.88 - .5 * (off / 15), ix=.84 - .5 * (off / 15), hint=(1.0, -.5, -.4))
    upn = ramp(H0() + .9, .7); wgt = math.sin(math.pi * u) * (h < NPULL)
    person(s, 'suami', HX, HZ_, facing=FH, who=3, arms=A, feet=[(V(-34, 0, 26), -12, 0, 0), (V(34, 0, -24), 16, 0, 0)], pelvis=(0, 292 - 5 * wgt, -5 * wgt), lean=-.03 - .04 * wgt, twist=.10 * (1 if i % 2 else -1) * wgt, headr=(.10 + .42 * upn, -.20 - .20 * upn, -.06 * upn), face=dict(eye=(.2 * upn, -.45), squint=blink(), smile=.7, brow=.5 + .3 * upn, mouth=K.mo)); return A
def at_tub(s, m, **f): return washer(s, m, K.x % 13, headr=(-.10 * math.sin(PH() - .6), .16, .03 * math.sin(PH())), face=dict(dict(eye=(0, .5), squint=blink(), smile=.85, brow=.4, mouth=.05), **f))
def warm(I, cam, depth, pos, rad_, k, col=(1.0, .58, .22)):
    eye, D, _ = C.world(I, cam, depth); P = eye + depth[..., None] * D; g = k * np.exp(-np.linalg.norm(P - pos, axis=-1) / rad_); return I * (1 + g[..., None] * np.array(col))
def wash(W_, H_, ss):
    a = K.a; u = min(1, K.x / K.dur); e = u * u * (3 - 2 * u); C.LINE = _LINE; hooks(); s = Scene(); m = mats_c(s)
    cam = dict(show_dolly=(V(70 - 16 * u, 480, 985 - 40 * u), V(-236, 466, 450), 1.72, 0), light_fire=(V(-500 - 10 * u, 330, 1110 - 30 * u), V(-598, 262, 360), 1.66, 0), boil_wash=(V(-330 - 60 * e, 520 + 30 * e, 1180 - 60 * e), V(-590 - 30 * e, 372 + 52 * e, 180), 1.66 + .42 * e, 0), twist_dolly=(V(70 - 40 * u, 480, 1150 - 30 * u), V(-292, 408, 420), 1.52, 0), tub_close=(TB + V(150 - 50 * u, 500 - 10 * u, 300), TB + V(-4, 291, 0), 1.42, 0),
        mangle_start=(V(560 - 60 * u, 560, 1240 - 40 * u), V(352, 440, 400), 1.50 + .12 * u, 0), squeeze_water=(V(-150 + 20 * u, 462, 668), V(184, 412, 424), 1.16 + .08 * u, 0), rain_window=(V(-85 + 10 * u, 610, 560 - 40 * u), V(-85, 634, 0), 1.25, 0), days_pass=(V(-85 + 10 * u, 610, 560 - 40 * u), V(-85, 634, 0), 1.25, 0), hang_indoors=(V(70, 330 - 30 * e, 1210), V(-116, 590 + 28 * e, 200), 1.34, 0), host_wash=(V(46, 462, 1400 - 40 * u), V(-22, 476, 700), 1.46 + .06 * u, 0), washday_wide=(V(160 - 20 * e, 570 + 40 * e, 1740 + 60 * e), V(104 - 4 * e, 396, 330), 1.24, 0))[a]
    cam = again(cam); s.eye = cam[0]; C.room_c(s, m, K.t); A = []
    if a not in ('squeeze_water', 'hang_indoors'): C.tub(s, m, K.x)
    if a not in ('rain_window', 'days_pass', 'hang_indoors'): C.mangle(s, m, K.x)
    if wet(): rain(s, m, K.t)
    if a == 'show_dolly': A = shower(s, m)
    elif a == 'light_fire': A = lighter(s, m)
    elif a == 'boil_wash': A = stirrer(s, m)
    elif a in ('twist_dolly', 'tub_close'): A = at_tub(s, m)
    elif a in ('mangle_start', 'squeeze_water'): A = turner(s, m, K.x % 13, look=1.25 * (1 - ramp(K.ev - .25, .5)) if a == 'mangle_start' else 0, face=dict(mouth=K.mo, squint=blink()))
    elif a == 'hang_indoors': A = hauler(s, m)
    elif a == 'washday_wide': A = at_tub(s, m) + turner(s, m, K.x % 13, look=0, face=dict(mouth=0, squint=blink()))
    elif a == 'host_wash': A = at_tub(s, m, eye=(.1, .4)); speaker(s, 'suami', -6, 760, 0, .05, 3)
    d = dayl(); T0 = np.array([(.54, .55, .68), (1.03, 1.01, .97), (1, .90, .70)]); TR = np.array([(.50, .54, .68), (.86, .90, .96), (.9, .92, .95)]); TN = np.array([(.22, .26, .44), (.44, .50, .74), (.6, .7, 1.)]); tn = (TR if wet() else T0) * d + TN * (1 - d)
    I = s.render(W_, H_, cam, light=(-.50, .60, .70), ss=ss, box=(V(0, 420, 560), 1750), shadow=3600, lw=1.6, bg=np.zeros((H_, W_, 3), np.float32), tones=tuple(map(tuple, tn)))[..., :3]
    if a in ('light_fire', 'boil_wash', 'twist_dolly'): I = warm(I, cam, s.depth, DOOR + V(0, 0, 70), 120, 1.1 * C.FIRE(0) * (1 + .08 * math.sin(K.t * 11) + .05 * math.sin(K.t * 17)))
    return np.clip(C.air(np.clip(I, 0, 1), cam, s.depth, K.t), 0, 1) * vig(C.VIG, W_), [q for q in A if 'miss' in q]
vig = lambda v, W_: v if W_ == 1080 else v[::1080 // W_, ::1080 // W_][:W_ * 1920 // 1080, :W_] if 1080 % W_ == 0 else 1
# ================= kitchen =================
def kitchen(W_, H_, ss):
    a = K.a; u = min(1, K.x / K.dur); e = u * u * (3 - 2 * u); tt = K.t + 1.0                                # the dogs, the wheel and the joint run on the episode's clock
    lt = K.x - K.ev + 2.95 + 7 if a in ('baste', 'kitchen_wide') else K.t * .5 + 4; wk = 13.4 + (K.x - K.ev) if a == 'dog_waits' else 20 if a == 'host_kitchen' else 5
    cam = dict(dog_runs=(V(60 - 50 * u, 820, 640 - 40 * u), V(690, 790 - 10 * u, 196), 2.0, 0), kitchen_wide=(V(-900 + 70 * e, 590, 1380 - 90 * e), V(318, 505, 110), 1.86, 0), baste=(V(-350 + 60 * u, 570, 690), V(262, 300, 140), 1.22, 0), meat_turns=(V(-250 + 40 * u, 420, 640 - 30 * u), V(165, 292, 90), 1.60, 0), dog_waits=(V(-330 + 30 * u, 330, 1060 - 50 * u), V(-60, 92, 560), 1.72, 0), host_kitchen=(V(-200, 462, 1560 - 40 * u), V(-236, 474, 760), 1.46 + .06 * u, 0))[a]
    cam = again(cam); s = Scene(); m = mats3(s); s.eye = cam[0]; DP.room(s, m, tt); DP.hearth(s, m, tt); DP.machine(s, m, tt); DP.runner(s, tt); A = []
    if a not in ('dog_waits',): r = DP.cook(s, m, lt if a in ('baste', 'kitchen_wide') else 5.9 + .1 * math.sin(K.t)); A = [q for q in (r if isinstance(r, list) else r[0] if isinstance(r, tuple) else []) if isinstance(q, dict)]
    small_at(s, m, tt, wk)
    if a == 'host_kitchen': speaker(s, 'tuan_rumah', -236, 820, 0, .04, 7)
    I = s.render(W_, H_, cam, light=(-.48, .56, .74), ss=ss, box=(V(0, 420, 560), 1750), shadow=3600, lw=1.6, bg=np.zeros((H_, W_, 3), np.float32), tones=((.56, .46, .54), (1.06, 1.0, .92), (1, .78, .5)))[..., :3]
    return np.clip(DP.firelight(I, cam, s.depth, tt), 0, 1) * vig(DP.VIG, W_), [q for q in A if 'miss' in q]
def small_at(s, m, t, wk): DP.WAKE = wk; DP.small(s, m, t)
# ================= street =================
XC = KR.XC; XW = TK.XW; TINTS = ((.50, .42, .60), (1.03, .97, .92), (1, .80, .52))
def paper_tex():
    s, c = _img(300, 420); c.set_source_rgba(.95, .92, .84, 1); c.paint(); KIT.tex(c, 'linen', 1, .7); rk = Random(6); c.set_source_rgba(.13, .12, .13, .9); c.rectangle(24, 22, 252, 34); c.fill(); c.rectangle(24, 64, 252, 3); c.fill(); c.rectangle(24, 78, 150, 88); c.set_source_rgba(.25, .24, .26, .55); c.fill(); c.set_source_rgba(.13, .12, .13, .75)
    for q in range(3):
        for j in range(28):
            y = 78 + j * 12
            if y > 400 or (q < 2 and y < 176): continue
            c.rectangle(24 + q * 86, y, 76 * (1 if rk.random() > .2 else .6), 4.5); c.fill()
    surf_tex('koran', s)
def newsboy(s, m, x, z, y, facing):
    L = CAST['penjual_koran']; t = K.t; b = math.sin(t * 2.2); sh = max(0, math.sin(TAU * .9 * (K.x - K.ev) + math.pi / 2)) if K.x > K.ev - .3 else 0; up = ramp(K.ev - .5, .45); wv = math.sin(TAU * .9 * (K.x - K.ev)) * up; F = Rm((0, 1, 0), facing); q = L['size']; P = lambda p: V(x, y, z) + F @ (np.asarray(p, float) * q)
    hi = V(-112, 470, 88) * (1 - up) + V(-126 + 24 * wv, 668, 66) * up; ax = unit(V(.12 * wv, 1, .1)); right = dict(at=hi, axis=F.T @ (F @ unit(V(1, .10 * wv, .15))), cu=.88, ix=.84, hint=(1, -.5, -.2)); left = dict(at=V(104, 330, 72), f=unit(V(-.8, -.1, .6)), n=unit(V(.1, .95, .2)), cu=.30, ix=.25, hint=(1, -.6, -.3)); mt = s.mat('koran', (1, 1, 1), None, 'koran', 1, 1, lit=.5, line=.8); pl = s.mat('koran_s', (.90, .87, .80), None, 'linen', 1, 1 / 60, lit=.6, line=.7)
    c = P(hi); r_ = F @ unit(V(1, .10 * wv, .15)); up_ = F @ unit(V(-.10 * wv, 1, -.12)); nn = np.cross(r_, up_); w_, h_ = 84, 118; G = np.array([[c + r_ * (a * w_ - 6) + up_ * (8 + h_ * v) + nn * (5 + 7 * math.sin(3.1 * v + 2 * a + t * 7) * v) for a in np.linspace(-.72, .72, 9)] for v in np.linspace(-.18, 1, 11)]); U = np.array([[(a, 1 - v) for a in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 11)]); s.grid(G, mt, 980 << 8, U=U); s.grid(G - nn * 1.2, pl, (980 << 8) | 1, flip=True)
    o = P(V(70, 352, 74)); ux, uz = F @ V(1, 0, 0), F @ V(0, 0, 1)
    for k in range(5): box_or(s, o + V(0, k * 5.2 - 4, 0), ux, uz, 50, 5, 36, pl, (981 << 8) | (k * 2))
    person(s, 'penjual_koran', x, z, y=y, facing=facing, who=4, arms=[right, left], pelvis=(2 * b, 292 - 5 * sh, 0), lean=-.02 - .05 * sh, twist=.08 * wv, headr=(.10 * math.sin(t * .9), -.08 - .10 * sh, .04 * wv), shrug=(8 * up, 0), face=dict(eye=(0, 0), squint=blink(), smile=.6, brow=.5 + .5 * sh, mouth=.10 + .85 * sh)); return [right]
def box_or(s, c, ux, uz, w_, h_, d_, mt, iid):
    uy = V(0, 1, 0); q = lambda a, b, e: c + ux * a * w_ + uy * b * h_ + uz * e * d_
    for A_ in (((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), ((-1, 0, 1), (1, 0, 1), (1, 1, 1), (-1, 1, 1)), ((1, 0, 1), (1, 0, -1), (1, 1, -1), (1, 1, 1)), ((-1, 0, -1), (-1, 0, 1), (-1, 1, 1), (-1, 1, -1))): p = [q(*a) for a in A_]; s.grid(np.array([[p[0], p[1]], [p[3], p[2]]]), mt, iid)
def flowergirl(s, m, x, z, y, facing):
    t = K.t; b = math.sin(t * 1.8); up = ramp(K.ev - .5, .5); q = CAST['gadis_bunga']['size']; F = Rm((0, 1, 0), facing); P = lambda p: V(x, y, z) + F @ (np.asarray(p, float) * q); rk = Random(3); COL = [s.mat(f'kelopak{i}', hx(h)[:3], None, None, 1, 1, lit=.75, line=.5) for i, h in enumerate(('#d8434a', '#f0b43c', '#f3ece0', '#a05bb0', '#ec8aa6'))]; gr = s.mat('tangkai', hx('#4f7a3c')[:3], None, None, 1, 1, lit=.8, line=.5); ro = s.mat('rotan', hx('#a8763f')[:3], None, 'anyam', 1, 1 / 90, lit=.8)
    D_ = P(V(96, 250, 84)); o = np.linspace(0, TAU, 33)[:-1]; E = lambda f, h: np.stack([D_ + V(74 * f * math.cos(a), h, 56 * f * math.sin(a)) for a in o]); s.grid(np.stack([E(.72, 0), E(.9, 22), E(1, 50), E(1.02, 54), E(.92, 54), E(.8, 30)]), ro, 985 << 8, wrap=True, caps=(True, False), flip=True); hd = np.linspace(0, math.pi, 15); s.tube([D_ + V(0, 52 + 96 * math.sin(a), 0) + F @ V(0, 0, 50 * math.cos(a)) for a in hd], [4.5] * 15, ro, (985 << 8) | 1, n=8, rn=30)
    def bloom(c, r, k, i): [s.ball(c + V(r * .62 * math.cos(a), r * .10, r * .62 * math.sin(a)), (r * .52, r * .40, r * .52), COL[k], i, n=8) for a in np.linspace(0, TAU, 6)[:-1]]; s.ball(c + V(0, r * .34, 0), (r * .36, r * .3, r * .36), COL[1 if k != 1 else 2], i + 1, n=8)
    for i in range(15): a, r_ = rk.random() * TAU, rk.random() ** .5; bloom(D_ + V(56 * r_ * math.cos(a), 60 + 12 * (1 - r_) + 2 * math.sin(t * 2 + i), 40 * r_ * math.sin(a)), rk.uniform(13, 18), rk.randrange(5), (986 << 8) + 2 * i)
    hp = V(-70, 300, 84) * (1 - up) + V(-92, 372 + 4 * b, 158) * up; ax = unit(V(-.34, 1, .42)); right = dict(at=hp, axis=ax, cu=.88, ix=.84, hint=(1, -.8, -.2)); left = dict(at=(F.T @ (D_ + V(0, 148, 0) - V(x, y, z))) / q, axis=unit(V(0, 0, 1)), cu=.88, ix=.84, hint=(1, -.6, -.4)); h3 = P(hp); a3 = F @ ax; s1 = F @ V(1, 0, 0); s2 = np.cross(a3, s1)
    for i in range(7): a = i * TAU / 6; f = 0 if i == 6 else 1; e_ = h3 + a3 * (74 + 8 * (i % 2) + 10 * (1 - f)) + (s1 * math.cos(a) + s2 * math.sin(a)) * 21 * f; s.tube([h3 - a3 * 34 - (s1 * math.cos(a) + s2 * math.sin(a)) * 5 * f, h3, e_], [2, 2, 1.8], gr, (988 << 8) + i, n=6, rn=8); bloom(e_, 15, (i * 2) % 5, (989 << 8) + 2 * i)
    person(s, 'gadis_bunga', x, z, y=y, facing=facing, who=5, arms=[right, left], pelvis=(2 * b, 294, 0), lean=.02 + .05 * up, twist=.05 * b, headr=(.05 * b, -.06, .10 * up), face=dict(eye=(0, 0), squint=blink(), smile=.5 + .7 * up, brow=.4 + .3 * up, mouth=.16 * up)); return [right, left]
LJ = 2; LXP = LX0 + LJ * LAMPX; LZP = ZN + KERB - 130; PLEN = 1010.0
def lamplighter(s, m, t):
    """He reaches up with a pole, and the lamp catches on the word."""
    FL = -.62; E = K.ev; up = ramp(E - 1.0, .85); dn = ramp(E + .45, .9); ly = 606 * ST.LK; F = Rm((0, 1, 0), FL); pv = V(8, 392, 66); dst = 510.0; base = V(LXP, KH, LZP) - F @ V(0, 0, 1) * dst - F @ V(1, 0, 0) * 8; tip1 = V(8, ly, dst); R_ = PLEN - 170; d1 = unit(tip1 - pv); d0 = unit(V(-.02, 1, .26)); d = unit(d0 * (1 - up * (1 - dn)) + d1 * up * (1 - dn)); b = math.sin(t * 1.9); pv = pv + V(0, b, 0) + d1 * max(0, np.linalg.norm(tip1 - V(8, 392, 66)) - R_) * up * (1 - dn); arms = [dict(at=pv + d * 158, axis=d, cu=.84, ix=.70, hint=(.9, -.9, -.2)), dict(at=pv, axis=d, cu=.84, ix=.78, hint=(.8, -1, -.35))]; g = up * (1 - dn)
    s.push(F, tuple(base)); man(s, pelvis=(0, 295.5 + .8 * b, 0), lean=-.07 * g, twist=.10, headr=(-.04, -.50 * (.35 + .65 * up) + .1 * dn, 0), arms=arms, shrug=(4 * g, b), face=dict(eye=(0, -.7 * (.4 + .6 * up)), smile=.5 + .6 * dn, brow=.35 + .4 * up, squint=blink()))
    bam = s.mat('bam', hx('#8a6238')[:3], None, 'woodv', 1, 1 / 220, gloss=.18); br = s.mat('kuningan', hx('#c8a04a')[:3], gloss=.5, line=.7); P = lambda q: pv - d * 170 + d * q; s.tube([P(q) for q in np.linspace(0, PLEN - 60, 9)], [7.4, 7.2, 7, 6.8, 6.5, 6.2, 6, 5.8, 5.6], bam, (950 << 8) | 1, n=12, rn=12); s.tube([P(PLEN - 62), P(PLEN - 50), P(PLEN - 16)], [7, 9, 6.5], br, (950 << 8) | 2, n=12, rn=6); mm = mats_fire(s); K.a == 'lamp_out' or flame3(s, mm, P(PLEN - 12), t, 951 << 8, .8); s.pop(); return arms
def mats_fire(s): m = mats3(s); return m
def road(W_, H_, ss):
    a = K.a; u = min(1, K.x / K.dur); e = u * u * (3 - 2 * u); t = K.t; ST.LAMP = lambda sd, j: 1.0; TK.CUT = (4.45, 99, 99, 999); TK.LIGHT, TK.RISE, TK.DRIFT = 999, 999, 999; tt = 0.0; A = []; s = Scene(); L, so, fa, bx, sh = (.42, .8, .85), False, 0, None, 1800; fw = 2600
    if a == 'host_walks':                     # from the side, straight across the picture
        tw = 1.2 + K.x; x = gait_at(tw); cam = ((x + 60 - 40 * u, 420, 2500), (x + 60, 462, 0), 2.6, 0)
    elif a == 'host_runs': tw = 9.0 + K.x; x = gait_at(tw); side = K.x < K.dur * .55 or K.dur < 2.6; cam = ((x + 60, 420, 2600), (x + 60, 462, 0), 2.6, 0) if side else ((x + 1200, 360, 200), (x + 20, 410, 75), 1.45, 0); so = not side; fa = 0 if side else -1; L = L if side else (.75, .8, .5)
    elif a == 'host_street': x = XC + 300; cam = ((x + 760 - 50 * u, 520, 690 - 30 * u), (x + 20, 474, 40), 1.50 + .06 * u, 0); so, fa, L = True, -1, (.75, .8, .6)
    elif a == 'host_strolls': uu = K.t / 1.12 * .95; x = XC + walking(uu)[0]; cam = ((x + 1080, 470, 190), (x + 30, 452, -120), 1.62, 0); so, fa, L = True, -1, (.75, .8, .5)
    elif a == 'crowd': x = XC + 262 * (K.x - 1); cam = ((x + 1180, 620, 700), (x - 40, 400, -250), 1.5, 0); so, fa, L, sh = True, -1, (.55, .8, .75), 3072
    elif a == 'carry_pole': tt = K.x + .1; x = TK.G2.at(TK.G2.gs(TK.G2.X, .30), tt + TK.WALK0) + XW - 40 - TK.G2.END; cam = ((x - 120, 520, 2500), (x - 120, 540, TK.ZP), 2.3, 0)
    elif a in ('tap_window', 'sleeper_wakes', 'tip_cap'):
        x = XW
        if a == 'tap_window': tt = 5.75 + K.x - K.ev; TK.TAPS = [5.75 + 2.1 * j + .35 * i for j in range(4) for i in range(3)]; q = K.x * 14; cam = ((XW + 1180 - q, 640, 1420), (XW + 20, 1120, ZN + 160), 1.42, 0); so = True; fa = -1; L = (.55, .8, .75)
        elif a == 'sleeper_wakes': tt = 8.95 + K.x - K.ev; TK.TAPS = [5.75, 6.10, 6.45, 7.75, 8.10, 8.45]; TK.LIGHT, TK.RISE, TK.DRIFT = 8.95, 9.3, 8.62; q = e5((K.x - K.ev + .2) / 1.7); cam = ((XW + 330 - 190 * q, 1900 + 20 * q, 640 - 540 * q), (XW + 14 - 30 * q, 1945 - 75 * q, ZN), 1.38, 0); so = True; L = (.5, .7, .8)
        else: tt = max(11.0, 12.25 + K.x - K.ev); TK.CUT = (4.45, 7.3, 11.0, 999); TK.LIGHT, TK.RISE, TK.DRIFT = 8.95, 9.3, 8.62; TK.TAPS = [5.75]; cam = ((XW - 540, 395, ZN + 52), (XW - 24, 560, TK.ZS_ + 10), .92, 0); so = True; fa = 1; L = (-.9, .9, -.25)
    elif a in ('lamp_lit', 'lamp_out'): x = LXP; cam = ((x + 1060 - 60 * e, 360, 1330), (x + 70, 690 + 30 * e, LZP + 120), 1.34, 0); so, fa, L = True, -1 if a == 'lamp_lit' else 1, (.55, .8, .75) if a == 'lamp_lit' else (-.5, .7, .8); lv = ramp(K.ev, .5) * (1 if K.x > K.ev + .5 else .85 + .15 * math.sin(K.x * 40)); on_, off_ = (1.0, 0.0) if a == 'lamp_lit' else (0.0, 1.0); lv = lv if a == 'lamp_lit' else 1 - ramp(K.ev, .35); ST.LAMP = lambda sd, j: lv if sd > 0 and j == LJ else on_ if j > LJ else off_
    elif a == 'news_boy': x = XC + 300; cam = ((x + 620 - 40 * u, 430, 560), (x - 8, 432, 20), 1.42, 0); so, fa, L = True, -1, (.75, .8, .6)
    elif a == 'flower_girl': x = XC + 300; cam = ((x + 560 - 40 * u, 400, 520), (x + 4, 352, 20), 1.50, 0); so, fa, L = True, -1, (.75, .8, .6)
    cam = ((LXP + 560 - 50 * e, 640, 1010), (LXP + 62, 930 + 25 * e, LZP + 90), 1.40, 0) if a == 'lamp_lit' and K.rep else ((LXP + 40 + 60 * e, 300 - 20 * K.rep, 1270), (LXP + 130, 660 + 30 * e, LZP + 60), 1.42, 0) if a == 'lamp_out' else again(cam); s.eye = np.array(cam[0], float); cx = float(cam[0][0])
    if a == 'host_walks' or a == 'host_runs': J3.figure(s, tw, mo=K.mo)
    elif a == 'host_street': speaker(s, 'tuan_rumah', x, 0, 0, math.atan2(760, 690) + .04, 0); [walker(s, n, x - 500 - 330 * i, z_, to, i) for i, (n, z_, to) in enumerate((('saudagar', -560, 1), ('tukang_cuci', -190, -1)))]
    elif a == 'host_strolls': stroll(s, 'tuan_rumah', uu, XC, -40, to=1, who=0, face=dict(smile=.8, brow=.4, squint=blink(), mouth=K.mo)); [walker(s, n, x - 700 - 430 * i, z_, to, i) for i, (n, z_, to) in enumerate((('nyonya', -560, 1), ('kuli', 330, 1)))]
    elif a == 'crowd':
        for i, (n, z_, x0, to, ph, pace) in enumerate(KR.crowd(KR_N)): q = CAST[n]['size']; d0 = walking(ph + pace / q * 1 / 1.12)[0] * q; stroll(s, n, ph + pace / q * K.x / 1.12, XC + x0 - to * d0, z_, y=KH if z_ < ZN + KERB else 0, to=to, who=i, face=dict(smile=.7 if i % 3 else .3, brow=.2 + .1 * (i % 4), mouth=K.mo if i == 0 else 0, squint=max(0, 1 - abs((K.t + i * .77) % 3.1 - .3) / .09)))
    elif a == 'carry_pole': A = [TK.walker(s, tt)[0]]
    elif a in ('tap_window', 'sleeper_wakes', 'tip_cap'): A = TK.knocker(s, tt)
    elif a in ('lamp_lit', 'lamp_out'): A = lamplighter(s, None, K.t)
    elif a == 'news_boy': A = newsboy(s, None, x, 20, 0, math.atan2(620, 560)); [walker(s, n, x - 520 - 330 * i, z_, to, i) for i, (n, z_, to) in enumerate((('saudagar', -560, 1), ('kuli', -190, -1)))]
    elif a == 'flower_girl': A = flowergirl(s, None, x, 20, 0, math.atan2(560, 520)); [walker(s, n, x - 520 - 330 * i, z_, to, i) for i, (n, z_, to) in enumerate((('nyonya', -560, 1), ('saudagar', -190, -1)))]
    li = TK.window_quad(s, tt); near = x + 2600 if fa >= 0 else max(cx, x) + 500; xa = x - 2600 if fa == 0 else x - 9000 if fa < 0 else x - 1100; xb = x + 2300 if fa == 0 else near if fa < 0 else x + 14000; ST.street(s, xa, xb, K.t, so, fa)
    zc = {'carry_pole': TK.ZP, 'tap_window': TK.ZS_, 'sleeper_wakes': TK.ZS_, 'tip_cap': TK.ZS_, 'lamp_lit': LZP, 'lamp_out': LZP}.get(a, 0); I = s.render(W_, H_, cam, light=L, ss=ss, box=(V(x, 900 if a in ('tap_window', 'sleeper_wakes', 'tip_cap', 'lamp_lit', 'lamp_out') else 420, zc), 1900 if a == 'crowd' else 1300), shadow=3072 if a == 'crowd' else 2400, fog=J3.FOG, lw=1.6, bg=ST.sky(W_, H_, cam), tones=TINTS if a != 'lamp_out' else ((.66, .58, .72), (1.16, 1.02, .96), (1, .78, .60)))[..., :3]; I = TK.win_glow(I, cam, li, s.depth)
    return np.clip(ST.lamp_glow(I, cam, xa, xb, so, s.depth), 0, 1) * vig(J3.VIG, W_), [q for q in A if 'miss' in q]
KR_N = 10
gait_at = lambda t: J3.gait.at(J3.CX, t)
def walker(s, n, x0, z, to, i): q = CAST[n]['size']; stroll(s, n, .3 * i + K.t * .95 / q / 1.12, x0 - to * 100, z, y=KH if z < ZN + KERB else 0, to=to, who=10 + i, face=dict(smile=.5, brow=.3, squint=0))
# ================= what can be asked for: katalog.py =================
from katalog import AKSI, TALK, SPEAKS; DRAW = dict(wash=wash, kitchen=kitchen, street=road)
def draw(action, x, ev, dur, t, mouth=0.0, gest='open', seed=0, rep=0, W_=1080, ss=2, info=None):
    K.__dict__.update(a=action, x=x, ev=ev, dur=dur, t=t, mo=mouth, gest=gest, seed=seed, rep=rep); I, A = DRAW[AKSI[action]['set']](W_, W_ * 1920 // 1080, ss)
    if info is not None: info.append([(float(q['miss']), float(q['bend']), float(q['tilt'])) for q in A])
    return np.clip(I, 0, 1).astype(np.float32)
def textures_all(): textures_c(); sky_tex(); ST.textures2(); MAN.textures(); TK.kertas(); paper_tex()
if __name__ == '__main__':
    from PIL import Image; t0 = time.time(); textures_all(); print('textures', round(time.time() - t0, 1), 's'); P = []
    for q in sys.argv[2:]:
        p = q.split(','); a = p[0]; x = float(p[1]) if len(p) > 1 else 1.4; ev = float(p[2]) if len(p) > 2 else 1.0; t0 = time.time(); info = []; I = draw(a, x, ev, 3.5, 4 + x, .4, p[3] if len(p) > 3 else 'open', W_=540, info=info); print(a, round(time.time() - t0, 1), 's', [[round(v, 1) for v in h] for h in info[0]]); P.append(Image.fromarray((I * 255).astype(np.uint8)))
    n = len(P); c = min(6, n); o = Image.new('RGB', (364 * c, 644 * ((n + c - 1) // c))); [o.paste(p.resize((360, 640)), (364 * (i % c), 644 * (i // c))) for i, p in enumerate(P)]; o.save(sys.argv[1])
