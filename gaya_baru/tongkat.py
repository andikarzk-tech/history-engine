"""The knocker-up at work: carries his long pole, taps the upstairs window, the sleeper wakes and lights a candle."""
import subprocess, time, types; import street as ST; from street import *; import kit as KIT; import man as MAN; from orang import person; from jalan3 import FOG, VIG, CX as _c
ST.DARK = 3; _img = ST._img
def gait_with(plan, T):
    import re; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gait.py')).read(); src = re.sub(r'PLAN = \[.*?\]\n', 'PLAN = ' + repr(plan) + '\n', src, count=1, flags=re.S); src = re.sub(r'T = [\d.]+; GRID', f'T = {T}; GRID', src, count=1); m = types.ModuleType('gait2'); exec(compile(src, 'gait2', 'exec'), m.__dict__); return m
G2 = gait_with([(1.05, 0), (.66, 105), (.58, 150), (.56, 168), (.55, 172), (.55, 172), (.55, 172), (.56, 160), (.60, 120), (.64, 70), (.60, 0)], 7.6)
HX = 2 * HW + GAP; XW = HX + HW / 2; WALK0 = 1.9; ZP = -420.0       # the house, its window, where the walk is cut in, his line on the pavement
LEN, LOW = 1640.0, 170.0                                            # pole 4 m; the lower hand holds it 44 cm from the end
ZS_ = ZN + 425.0; YT = KH + 392 + 1470 * math.sqrt(1 - (355 / 1470) ** 2); PV = V(8, 392, 66)                    # where he stands to knock; height of the pane; lower hand in front of his belt
e5 = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1, max(0, x)))
TAPS = [5.75, 6.10, 6.45, 7.75, 8.10, 8.45]; LIGHT, RISE, DRIFT = 8.95, 9.3, 8.62
CUT = (4.45, 7.3, 11.0, 14.6)
def gap(t):                            # distance of the tip from the glass
    g = 46.0
    for a in TAPS:
        d = t - a
        if -.17 < d <= 0: g = min(g, 46 * (1 - e5((d + .17) / .17)))
        elif 0 < d < .19: g = min(g, 46 * e5(d / .19))
    return g
def shake(t): return sum(3.2 * math.exp(-(t - a) * 16) * math.sin((t - a) * 75) for a in TAPS if t > a)
def pole(s, butt, d, iid=950 << 8):
    """Bamboo with its knots, bound grip and a wire fan at the tip."""
    m = dict(bam=s.mat('bam', hx('#c99d55'), None, 'woodv', 1, 1 / 220, gloss=.18), cord=s.mat('cord', hx('#6d4a2e'), None, 'wool', 1, 1 / 90), wire=s.mat('wire', hx('#a9adb2'), gloss=.4, line=.55)); d = unit(d); P = lambda q: butt + d * q; R = lambda q: 7.2 - 3.4 * q / LEN
    s.tube([P(q) for q in np.linspace(0, LEN - 70, 12)], [R(q) for q in np.linspace(0, LEN - 70, 12)], m['bam'], iid | 1, n=12, rn=14, smooth=False)
    for q in np.arange(66, LEN - 90, 132): s.tube([P(q - 3.2), P(q), P(q + 3.2)], [R(q) + .3, R(q) + 1.7, R(q) + .3], m['bam'], iid | 2, n=12, rn=5)
    s.tube([P(LEN - 92), P(LEN - 62)], [5.4, 5.2], m['cord'], iid | 3, n=10, rn=3); a = unit(np.cross(d, V(0, 0, 1))); b = np.cross(d, a)
    for k in (-1, 0, 1): s.tube([P(LEN - 74), P(LEN - 34) + a * 7 * k, P(LEN) + a * 15 * k], [1.5, 1.5, 1.2], m['wire'], iid | (4 + k + 1), n=6, rn=8)
def walker(s, t):
    g = G2; t = t + WALK0; Q = g.frame(t); m, b = Q['move'], Q['brt']; s0 = g.swing(t); X0 = XW - 40 - g.END; pel = V(Q['x'] + X0, 295 - Q['drop'] + .8 * b * (1 - m), 0); yaw, tw = math.pi / 2, -s0 * .09; RT = Rm((0, 1, 0), yaw + tw) @ Rm((1, 0, 0), Q['lean']); F = lambda v: Rm((0, 1, 0), yaw + .5 * tw) @ np.asarray(v, float)
    a = math.radians(47 + .9 * math.sin(2 * math.pi * g.at(g.K, t) - .8) * m); d = F((.05, math.sin(a), -math.cos(a))); rest = pel + V(0, 9.5, 0) + RT @ V(-73, 211, -6); hold = rest - d * 150; arm = dict(at=hold, axis=d, cu=.82, ix=.74, hint=(.75, -1, -.5))
    off = V(X0, 0, 0); ft = [(q[0] + off,) + tuple(q[1:4]) for q in (Q['feet']['n'], Q['feet']['f'])]; s.push(np.eye(3), (0, KH, ZP))
    man(s, pelvis=pel, yaw=yaw, hipyaw=s0 * math.radians(7), lean=Q['lean'], twist=tw, headr=(.05 * s0, -.62 * Q['lean'], 0), arms=[arm, Q['arms'][1]], feet=ft, hips=[Q['hips']['n'] + off, Q['hips']['f'] + off], hem=(Q['hem'] * 1.3, 0), shrug=(3, 1.2 * b * (1 - m)), face=dict(smile=.9, brow=.25, squint=max(0, 1 - abs(t - 4.1) / .1)))
    pole(s, hold - d * 190, d); s.pop(); return arm, pel[0]
def knocker(s, t):
    """Stands under the window, facing the wall. Local frame: z = towards the wall."""
    up = e5((t - CUT[0] + .1) / 1.1); dn = e5((t - CUT[2] + .95) / 1.35); R_ = LEN - LOW; f = (ZS_ - ZN) - 4 - (gap(t) * up + (1 - up) * 330) ; f = f * (1 - dn) + (PV[2] + 2) * dn; dz = (f - PV[2]) / R_; b = math.sin(t * 1.9); tp = sum(math.exp(-((t - a) / .09) ** 2) for a in TAPS)
    pv = PV + V(0, 2.0 * b * .5 + 3 * tp, 0) + V(177 * dn, -44 * dn, -78 * dn ** 3); d = unit(V((-.012 + .19 * e5((t - DRIFT) / .75)) * (1 - dn) + .01 * dn, math.sqrt(1 - dz * dz), dz)); hi = pv + d * (158 - 20 * dn); hat = e5((t - CUT[2] - .6) / .65) * (1 - e5((t - CUT[2] - 2.45) / .65)); look = (1 - .25 * dn) * (.35 + .65 * up)
    low = dict(at=pv, axis=d, cu=.84, ix=.78, hint=(.8 - .5 * dn, -1, -.35 - .85 * dn)); top = dict(at=hi, axis=d, cu=.84, ix=.70, hint=(.9, -.9, -.2)); arms = [top, low]; rel = e5((t - CUT[2] + .55) / .65)     # his right hand lets go and tips the cap
    if rel > 0:
        side = V(-96, 232, 46); brim = V(-46, 352 + 305 - 20, 52); p0 = hi; p1 = pv * 0 + V(-98, 400, 52); p = p0 * (1 - rel) + p1 * rel; p = p * (1 - hat) + V(-64, 641, 32) * hat; fdir = unit(V(.25, .2, .9) * (1 - hat) + V(.86, .24, .38) * hat); nn = unit(V(.9, -.1, -.2) * (1 - hat) + V(.15, -.85, .35) * hat)
        if rel < 1: k = rel; f0 = unit(V(.75, .1, .65)); fdir = unit(f0 * (1 - k) + fdir * k)
        arms = [dict(at=p, f=fdir, n=nn, cu=.84 - .50 * rel, ix=.70 - .50 * rel, hint=(1.0, -.7, -.3)), low]
    s.push(Rm((0, 1, 0), math.pi), (XW, KH, ZS_)); tip = 1.0 * dn
    man(s, pelvis=(0, 295.5 + .8 * b - 2 * tp, 0), lean=-.07 * look + .05 * dn, twist=.10 * (1 - dn), headr=(-.04 * (1 - dn), -.62 * look - .05 * tp + .10 * hat, .0), arms=arms, shrug=(1.2 * b + 4 * up * (1 - dn), 1.2 * b), face=dict(eye=(0, -.8 * look), smile=.5 + .5 * dn, brow=.35 + .4 * up, squint=max([0] + [1 - abs(t - q) / .1 for q in (5.2, 7.0, 9.7, 12.9)])))
    pole(s, pv - d * LOW, d); s.pop(); return arms
# ---------- the window, drawn afresh for every frame ----------
PX = 1.25
def window_tex(t):
    w, h = WW1, WH1; mg = 54; s, c = _img((w + 2 * mg) * PX, (h + 2 * mg) * PX); c.scale(PX, PX); c.translate(mg, mg); li = e5((t - LIGHT) / .5); ri = e5((t - RISE) / .9); sh = shake(t); fl = li * (1 + .05 * math.sin(t * 23) + .04 * math.sin(t * 37)); op = e5((t - RISE + .15) / .8)
    from s_street import BRASS, SKIN; St = hx('#cdbf9f'); N = lambda q: tuple(a * b for a, b in zip(hx(q), NIGHT))
    shape(c, lambda c: c.rectangle(-52, -52, w + 104, h + 72), N('#cdbf9f'), 'stone', 1.3, lw=4, shade=(0, 0, w + 52, h, .25)); shape(c, lambda c: poly(c, [(w / 2 - 46, -52), (w / 2 + 46, -52), (w / 2 + 32, -2), (w / 2 - 32, -2)]), N('#ddd0b0'), 'stone', lw=3.6)
    c.save(); c.translate(sh, 0); c.rectangle(0, 0, w, h); c.clip(); c.set_source(lin(0, 0, 0, h, (0, hx('#1b2136')), (1, hx('#262b44')))); c.paint()
    c.save(); c.scale(1 / PX, 1 / PX); c.translate(-mg * PX, -mg * PX); c.set_source_surface(room(t, li, fl, s.get_width(), s.get_height(), mg)); c.paint(); c.restore()
    gl = .30 * (1 - .55 * li); c.set_source(lin(0, 0, w, h, (0, (.75, .85, 1, gl)), (.20, (.75, .85, 1, .03)), (.24, (.9, .95, 1, gl * .7)), (.31, (.9, .95, 1, .0)), (.70, (.7, .8, 1, .02)), (.74, (.85, .92, 1, gl * .5)), (.80, (.8, .9, 1, 0)), (1, (.6, .7, 1, .05)))); c.paint(); c.restore()
    for a in TAPS:                     # the pane rings where the wires hit it
        d = t - a
        if 0 < d < .32:
            for k in (1, 1.7, 2.4): c.new_path(); c.arc(w / 2 + sh, (SILL1 + WH1 + KH) - YT, 20 + 230 * d * k * .6, 0, 7); c.set_source_rgba(.95, .97, 1, .62 * (1 - d / .32) / k); c.set_line_width(3.2); c.stroke()
    fr = tuple(a * (.72 + .22 * li) for a in N('#f6ebd2')) + (1,)
    for r in ((-6, -6, 24, h + 12), (w - 18, -6, 24, h + 12), (-6, -6, w + 12, 24), (-6, h - 18, w + 12, 24), (-6, h * .5 - 13, w + 12, 26), (w / 2 - 7, 0, 14, h * .5)): shape(c, lambda c: c.rectangle(r[0] + sh, *r[1:]), fr, 'woodv', .7, lw=3.6, shade=(r[0], r[1], r[0] + r[2], r[1] + r[3], .22))
    surf_tex('win', s); return li
ZI = ZN - 20                           # the bedroom behind the wall, built and lit like the street, seen through the pane
def room(t, li, fl, tw, th_, mg):
    FY = KH + F1; s = Scene(); eye, tgt, _, _ = shots(t, XW)[0]; eye = np.asarray(eye, float); ctr = V(XW, KH + SILL1 + WH1 / 2, ZN); s.eye = eye; D = np.linalg.norm(eye - ctr); W_ = 900 if t > 8.7 else 560 if t > CUT[1] else 270; H_ = W_ * 3 // 2; cam = (eye, ctr, D / (WW1 * 1.42), 0)
    q = lambda n, col, tex=None, sc=1 / 220, **k: s.mat(n, hx(col)[:3], dk(hx(col), .45), tex, 1, sc, **k); op = e5((t - RISE + .15) / .8); ri = e5((t - RISE) / .95)
    g = np.array([[(x, y, ZI - 1000) for x in np.linspace(XW - 1300, XW + 1300, 14)] for y in np.linspace(FY - 200, FY + 1500, 10)]); s.grid(g, q('wp', '#d9a262', 'kertas', 1 / 200, line=0, lit=.8), (1 << 8) | 1, U=np.stack([g[..., 0], -g[..., 1]], -1))
    box(s, (XW - 760, FY, ZI - 990), (XW - 130, FY + 470, ZI - 940), q('kayu', '#7a4a2c', 'woodv'), (2 << 8)); [s.ball((XW + o, FY + 490, ZI - 965), 34, q('kayu', '#7a4a2c'), (2 << 8) | 7) for o in (-740, -150)]
    s.tube([(XW - 640, FY + 320, ZI - 870), (XW - 600, FY + 320, ZI - 870), (XW - 300, FY + 320, ZI - 870), (XW - 260, FY + 320, ZI - 870)], [(40, 60), (60, 92), (60, 92), (40, 60)], q('bantal', '#efe8d8', 'linen'), (3 << 8), n=30, rn=20, up=(0, 1, 0), sq=3.0, round_=(True, True))
    box(s, (XW + 190, FY, ZI - 980), (XW + 620, FY + 420, ZI - 700), q('kayu2', '#6a3f26', 'wood'), (4 << 8)); s.tube([(XW + 300, FY + 420, ZI - 840), (XW + 300, FY + 450, ZI - 840), (XW + 300, FY + 520, ZI - 840), (XW + 300, FY + 560, ZI - 840), (XW + 300, FY + 600, ZI - 840)], [40, 52, 46, 24, 32], q('kendi', '#6f93a8', gloss=.3), (4 << 8) | 8, n=22)
    for sd in (-1, 1):                 # curtains in real folds, drawn further apart as he looks out
        z = 1 - .36 * op; u = np.linspace(0, 1, 60); rows = []
        for v in np.linspace(0, 1, 18): y = KH + SILL1 - 30 + (WH1 + 60) * v; wd = np.interp(v, [0, .30, .36, .55, 1], [.27, .22, .21, .36, .46]) * z; rows.append(np.stack([XW + sd * (WW1 * (.53 - wd * u)), np.full(60, y), ZI - 26 - 15 * np.sin(u * 30 + .4 * math.sin(v * 5)) * (.45 + .55 * v)], -1))
        G = np.stack(rows); s.grid(G, q('tirai', '#a83636', 'wool', lit=.75), (5 + (sd > 0)) << 8, flip=sd > 0); E = np.array([(XW + sd * WW1 * (.55 - .25 * z * k), KH + SILL1 + WH1 * .31 + 10 * math.cos(k * 3), ZI - 4) for k in np.linspace(0, 1, 8)]); s.tube(E, [(5, 11)] * 8, q('tali', '#d9ab4a', gloss=.3), (7 << 8) | (sd > 0), n=10, rn=16)
    pc = None
    if li > .01 or ri > 0:
        yw = math.exp(-((t - 10.12) / .30) ** 2); wv = e5((t - 10.55) / .35); bl = max([0] + [1 - abs(t - a) / .09 for a in (10.62,)]); wake = e5((t - RISE - .55) / .4); b = math.sin(t * 2.1); ty = -430 * (1 - ri) - 42; ax = V(.02, 1, 0); hold = V(118, 392 + 1.5 * b, 78)
        low = dict(at=hold, axis=ax, cu=.86, ix=.78, hint=(.7, -1, -.4)); mouth = V(-20, 560, 66); up_ = V(-96, 380, 60) * (1 - wv) + V(-104, 560, 62) * wv; k_ = e5((yw - .15) / .6); at = up_ * (1 - k_) + V(-40, 545, 72) * k_; f_ = unit(V(.55, .55, .5) * (1 - wv) + V(.05, 1, .15) * wv); f_ = unit(f_ * (1 - k_) + V(.92, .35, -.1) * k_); n_ = unit(V(.5, -.2, -.6) * (1 - wv) + V(0, -.1, 1) * wv); n_ = unit(n_ * (1 - k_) + V(.1, -.1, -1) * k_)
        arms = [dict(at=at, f=f_, n=n_, cu=.42 - .34 * wv, ix=.34 - .28 * wv, hint=(1, -.8, -.1)), low]; yw_ = .0 + (math.pi * .04)
        person(s, 'penghuni', XW - 34, ZI - 168, y=FY + ty, facing=yw_, who=2, arms=arms, pelvis=(0, 295.5 + .8 * b, 0), lean=.05 + .05 * wv - .09 * yw, headr=(.06 * math.sin(t * 1.4) * (1 - wv), .05 + .24 * wv - .20 * yw, .05 * math.sin(t * 1.7)), shrug=(5 * yw + b, 5 * yw + b), face=dict(eye=(0, .55 * wv), squint=min(1, max(bl, yw, .78 * (1 - wake), .0)), brow=.2 + .5 * wv + .5 * yw, mouth=.95 * yw, smile=.3 + .7 * wv, swing=math.sin(t * 2.6) * (1 - .7 * ri)))
        c_, s_ = math.cos(yw_), math.sin(yw_); C0 = V(XW - 34 + c_ * hold[0] + s_ * hold[2], FY + ty + hold[1], ZI - 168 - s_ * hold[0] + c_ * hold[2]); br = q('kuningan', '#d8a63c', gloss=.45); s.tube([C0 + V(0, y, 0) for y in (-40, -34, -28, -10, 26, 38, 44)], [30, 32, 9, 8.5, 9, 20, 24], br, (8 << 8), n=20, rn=30, smooth=False); s.tube([C0 + V(0, y, 0) for y in (40, 128)], [9.5, 8.6], q('lilin', '#f6ecd2', lit=.4), (8 << 8) | 1, n=14, rn=6); k = 2.2 * math.sin(t * 11); h = 1 + .09 * math.sin(t * 19); pc = C0 + V(0, 152, 0); s.tube([C0 + V(0, 130, 0), C0 + V(k * .3, 142, 0), C0 + V(k * .7, 158 * 1, 0), C0 + V(k, 130 + 52 * h, 0)], [3, 8.5, 6, .6], s.mat('api', (1, .86, .42), lit=0, line=.5), (8 << 8) | 2, n=12, rn=14)
    L = unit(V(.34, .24, .85)); I = s.render(W_, H_, cam, light=L, ss=2, shadow=1200, box=(V(XW, FY + 420, ZI - 420), 900), lw=1.5, bg=np.zeros((H_, W_, 3), np.float32), tones=((.50, .30, .34), (1.10, .98, .80), (1, .80, .46)))[..., :3]
    dark = I.mean(-1, keepdims=True) * np.array([.25, .31, .52]) * .5 + I * np.array([.10, .12, .22]); k = min(1, max(0, fl)); I = dark * (1 - k) + I * k
    fw = unit(ctr - eye); r = unit(np.cross(fw, V(0, 1, 0))); u = np.cross(r, fw); X, Y = np.meshgrid(XW - WW1 / 2 - mg + (np.arange(tw) + .5) / PX, KH + SILL1 + WH1 + mg - (np.arange(th_) + .5) / PX); P = np.stack([X, Y, np.full_like(X, ZN + 4)], -1) - eye; z = P @ fw; f = cam[2] * W_; px = np.clip(W_ / 2 + f * (P @ r) / z - .5, 0, W_ - 1.001); py = np.clip(H_ / 2 - f * (P @ u) / z - .5, 0, H_ - 1.001); i, j = px.astype(int), py.astype(int); a, b = (px - i)[..., None], (py - j)[..., None]
    T = (I[j, i] * (1 - a) + I[j, i + 1] * a) * (1 - b) + (I[j + 1, i] * (1 - a) + I[j + 1, i + 1] * a) * b
    if pc is not None:                 # the flame lights the air round it
        d = pc - eye; k2 = (ZN + 4 - eye[2]) / d[2]; gx, gy = (eye + d * k2)[:2]; g = np.exp(-((X - gx) ** 2 + (Y - gy) ** 2) / (2 * 62. ** 2)) * .42 + np.exp(-((X - gx) ** 2 + (Y - gy) ** 2) / (2 * 230. ** 2)) * .20; T = 1 - (1 - T) * (1 - np.array([1, .74, .36]) * (g * fl)[..., None])
    buf = np.zeros((th_, tw, 4), np.uint8); buf[..., :3] = np.clip(T[..., ::-1] * 255, 0, 255); buf[..., 3] = 255; sf, _ = _img(tw, th_); sf.flush(); m = sf.get_data(); m[:] = buf.tobytes(); sf.mark_dirty(); return sf
def kertas():
    n = 400; s, c = _img(n, n)
    for i in range(2): c.rectangle(i * 200, 0, 100, n); c.set_source_rgba(.45, .16, .12, .20); c.fill()
    for i in range(4):
        for j in range(4): ell(c, i * 100 + 50, j * 100 + 50 * (i % 2) + 25, 11, 17); c.set_source_rgba(.5, .2, .14, .42); c.fill(); ell(c, i * 100 + 50, j * 100 + 50 * (i % 2) + 52, 4, 8); c.fill()
    surf_tex('kertas', s)
def window_quad(s, t):
    li = window_tex(t); m = s.mat('win', (1, 1, 1), None, 'win', 1, 1, lit=.22 * (1 - li), line=.9, gloss=-1); mg = 54; y0, y1 = KH + SILL1 - mg, KH + SILL1 + WH1 + mg; x0, x1 = XW - WW1 / 2 - mg, XW + WW1 / 2 + mg; G = np.array([[(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, ZN + 4) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 13)]); U = np.array([[(u, 1 - v) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 13)]); s.grid(G, m, (960 << 8) | 1, U=U); return li
def win_glow(I, cam, li, depth):
    eye, tgt, fl, _ = cam; Hd, Wd = I.shape[:2]; fw = unit(np.asarray(tgt, float) - eye); r = unit(np.cross(fw, V(0, 1, 0))); u = np.cross(r, fw); p = V(XW, KH + SILL1 + WH1 / 2, ZN) - eye; z = p @ fw
    if li <= 0 or z < 50: return I
    cx, cy, R = Wd / 2 + fl * Wd * (p @ r) / z, Hd / 2 - fl * Wd * (p @ u) / z, 760 * fl * Wd / z; yy, xx = np.ogrid[:Hd, :Wd]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / R; g = .34 * li * np.clip(1 - d, 0, 1) ** 1.6 * np.where(depth < z - 300, .3, 1); return 1 - (1 - I) * (1 - np.array([1, .66, .30], np.float32) * g[..., None].astype(np.float32))
def shots(t, x):
    if t < CUT[0]: q = e5((t - 2.6) / 2.2); return ((x - 120, 520, 2500), (x - 120, 540, ZP), 2.3, 0), (.42, .8, .85), False
    if t < CUT[1]: k = (t - CUT[0]) * 14; return ((XW + 1180 - k, 640, 1420), (XW + 20, 1120, ZN + 160), 1.42, 0), (.55, .8, .75), True
    if t < CUT[2]: k = e5((t - 8.75) / 1.7); return ((XW + 330 - 190 * k, 1900 + 20 * k, 640 - 540 * k), (XW + 14 - 30 * k, 1945 - 75 * k, ZN), 1.38, 0), (.5, .7, .8), True
    return ((XW - 540, 395, ZN + 52), (XW - 24, 560, ZS_ + 10), .92, 0), (-.9, .9, -.25), True
def frame(t, Wd=1080, Hd=1920, ss=2, info=None):
    s = Scene(); g = G2; x = g.at(g.gs(g.X, .30), t + WALK0) + XW - 40 - g.END; cam, L, so = shots(t, x); s.eye = cam[0]
    if t < CUT[0]: arm, px = walker(s, t); arms = [arm]
    else: arms = knocker(s, t); px = XW
    if info is not None: info.append([(a.get('miss'), a.get('bend'), a.get('tilt')) for a in arms if 'miss' in a])
    li = window_quad(s, t); xa, xb, fa = (px - 2600, px + 2300, 0) if t < CUT[0] else (px - 9000, px + 2300, -1) if t < CUT[1] else (px - 2600, px + 2300, 0) if t < CUT[2] else (px - 1100, px + 14000, 1); street(s, xa, xb, t, so, fa); z0 = ZP if t < CUT[0] else ZS_
    I = s.render(Wd, Hd, cam, light=L, ss=ss, box=(V(px, 900 if t > CUT[0] else 500, z0), 1300), shadow=2400, fog=FOG, lw=1.6, bg=sky(Wd, Hd, cam), tones=((.50, .42, .60), (1.03, .97, .92), (1, .80, .52)))[..., :3]; I = win_glow(I, cam, li, s.depth)
    return np.clip(lamp_glow(I, cam, xa, xb, so, s.depth) * (VIG if Wd == 1080 else 1), 0, 1)
if __name__ == '__main__':
    textures2(); MAN.textures(); kertas()
    if sys.argv[1] == 'part':
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; ff = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p {out}'.split(), stdin=subprocess.PIPE); info = []
        for i in range(a, b): ff.stdin.write((frame(i / 30, info=info) * 255).astype(np.uint8).tobytes())
        ff.stdin.close(); ff.wait(); print(out, 'largest hand miss', round(max(q[0] for f in info for q in f), 1), 'wrist tilt', round(max(q[2] for f in info for q in f)), 'elbow', round(min(q[1] for f in info for q in f)), round(max(q[1] for f in info for q in f)))
    else:
        from PIL import Image; w = 540; n = len(sys.argv) - 1
        for i, t in enumerate(sys.argv[1:]): info = []; I = frame(float(t), w, 960, info=info); print(t, [[round(q, 1) for q in a] for a in info[0]]); Image.fromarray((I * 255).astype(np.uint8)).save(f't{i}.png')
        o = Image.new('RGB', (544 * min(4, n), 964 * ((n + 3) // 4))); [o.paste(Image.open(f't{i}.png'), (544 * (i % 4), 964 * (i // 4))) for i in range(n)]; o.save('z.png')
