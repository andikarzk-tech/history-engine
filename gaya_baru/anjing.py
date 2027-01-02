"""The turnspit dog: long body, short bent legs, dusky coat with dark spots and a white blaze. Local frame: z = forward, y = up, feet on y = 0."""
from toon import *; import kit; from kit import cairo, hx, dk, lt
def dog_tex():
    import random; r = random.Random(4); n = 256; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s)
    for _ in range(11):
        x, y, a, b = r.uniform(0, n), r.uniform(0, n), r.uniform(14, 34), r.uniform(10, 24)
        for dx in (-n, 0, n):
            for dy in (-n, 0, n): c.new_path(); kit.ell(c, x + dx, y + dy, a, b); c.set_source_rgba(.20, .14, .12, .82); c.fill()
    surf_tex('bercak', s)
def dog_mats(s, col='#a88a68', who=0):
    C = hx(col); m = lambda n, *a, **k: s.mat(f'anj_{n}{who}', *a, **k)
    return dict(fur=m('fur', C, dk(C, .5), 'bercak', 1, 1 / 150, tex2='wool'), head=m('head', C, dk(C, .5), 'wool', 1, 1 / 120), ear=m('ear', dk(C, .48), dk(C, .3), 'wool', 1, 1 / 120), white=m('white', (.96, .92, .84), None, 'wool', 1, 1 / 120), nose=m('nose', (.10, .07, .07), gloss=.6), eye=m('eye', (1, .985, .95), lit=.4, line=.7), iris=m('iris', hx('#5b3517'), lit=0), black=m('black', (.06, .04, .04), lit=0), shine=m('shine', (1, 1, 1), lit=0), tongue=m('tongue', hx('#e0797c'), gloss=.3, line=.8), mouth=m('mouth', hx('#5a1f20'), lit=.2), collar=m('collar', hx('#a53a30')), brass=m('brass', hx('#e0b452'), gloss=.5), lid=m('lid', dk(C, .85)))
def leg(s, m, hip, F, L1, L2, bend, r, iid, far=False):
    """Two bones from the body to the paw; bend = +1 knee forward, -1 elbow back."""
    ank = F + V(0, 8, -2); v = ank - hip; D = min(np.linalg.norm(v), L1 + L2 - .5); u = unit(v); q = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = math.sqrt(max(0, L1 * L1 - q * q)); k = unit(V(0, 0, bend) - u * (u[2] * bend)); kn = hip + u * q + k * h; end = hip + u * D
    s.tube([hip + V(0, 6, 0), (hip + kn) / 2, kn, (kn + end) / 2, end], [r * 1.5, r * 1.25, r, r * .78, r * .72], m['fur'], iid, n=14, rn=18, round_=(True, True)); s.ball(end + V(0, -3, 5), (7.5, 5.6, 10.5), m['white'], iid + 1, n=14)
    for j in (-1, 1): s.ink([end + V(j * 2.6, 1.5, 13), end + V(j * 2.8, -2.5, 15.2)], 1.5, (0, .2, 1), lift=.6)
    return np.linalg.norm(v) <= L1 + L2
def dog(s, iid, feet=None, bob=0.0, pitch=0.0, spine=0.0, head=(0, 0, 0), eye=1.0, pant=0.0, tail=0.0, flap=0.0, lie=False, m=None, look=(0, 0)):
    m = m or dog_mats(s); ok = []; B = V(0, bob - (0 if lie else 17), 0)
    if lie: body = [(-34, 22, -50), (-10, 27, -62), (24, 28, -44), (38, 28, -8), (24, 27, 28), (4, 26, 44)]; rad = [(17, 15), (26, 24), (29, 26), (28, 25), (25, 23), (18, 17)]
    else: body = [(0, 74 - pitch, -74), (0, 78 - pitch, -58), (0, 77 + spine, -25), (0, 75 + spine, 10), (0, 79 + pitch, 42), (0, 90 + pitch, 62)]; rad = [(13, 13), (22, 22), (23, 24), (24, 26), (23, 25), (16, 18)]
    body = [np.array(p, float) + B for p in body]; r = s.tube(body, rad, m['fur'], iid | 1, n=26, rn=40, round_=(True, True), up=(0, 1, 0))
    if not lie:
        s.tube([body[1] + V(0, -13, 6), body[2] + V(0, -13, 0), body[3] + V(0, -14, 0), body[4] + V(0, -13, 2)], [(6, 9), (12, 13), (14, 13.5), (11, 13)], m['white'], iid | 1, n=14, rn=18, round_=(True, True), up=(0, 1, 0))
        for i, (F, bend) in enumerate(zip(feet, (-1, -1, 1, 1))): sd = (1, -1)[i % 2]; hip = (body[4] if i < 2 else body[1]) + V(sd * 12, -10, -2 if i < 2 else 6); ok.append(leg(s, m, hip, np.asarray(F, float), 30, 28, bend, 9.5 if i < 2 else 11, iid + 16 * (2 + i)))
        T0 = body[0]; w = 9 * math.sin(tail); s.tube([T0, T0 + V(w * .3, 16, -16), T0 + V(w * .8, 40, -20), T0 + V(w * 1.4, 60, -8)], [7.5, 6.5, 5, 2.4], m['fur'], iid | 3, n=12, rn=20, round_=(False, True)); s.ball(T0 + V(w * 1.4, 60, -8), (4, 6, 4), m['white'], iid | 3, n=10)
        N0, H0 = body[5], body[5] + V(0, 30, 24)
    else: s.tube([(-34, 20, -50), (-44, 14, -20), (-36, 12, 14), (-18, 12, 30)], [7, 6, 5, 2.4], m['fur'], iid | 3, n=12, rn=18, round_=(False, True)); N0, H0 = body[5], V(-20, 34, 62)
    if not lie: s.tube([body[4] + V(0, 4, 0), N0 + V(0, 4, 2), H0 + V(0, -8, -6)], [(18, 20), (15, 17), (13, 14)], m['fur'], iid | 1, n=20, rn=14, up=(0, 1, 0)); c0 = N0 + V(0, 10, 7); a = unit(H0 - N0); s.tube([c0 - a * 4, c0 + a * 4], [(16.6, 18), (16, 17.4)], m['collar'], iid | 4, n=20, rn=4, up=(0, 1, 0)); s.ball(c0 + V(0, -14, 14), 4, m['brass'], iid | 5, n=10)
    R = Rm((0, 1, 0), head[0]) @ Rm((1, 0, 0), head[1]) @ Rm((0, 0, 1), head[2]); s.push(R, H0); hd = m['head']; op = 1.0 * pant
    s.ball((0, 4, 0), (18.5, 17, 20), hd, iid | 6, n=26); s.tube([(0, 0, 10), (0, -3, 24), (0, -5, 38)], [(13, 11), (9.5, 8.5), (7, 6.2)], m['white'], iid | 6, n=18, rn=14, round_=(False, True)); s.tube([(0, 19.5, 2), (0, 13, 15), (0, 6.5, 22), (0, 3.4, 30)], [(3, 2), (4, 2.6), (4.5, 2.6), (5, 2)], m['white'], iid | 6, n=10, rn=14, round_=(True, False)); s.ball((0, -1, 44), (5.4, 4.4, 4), m['nose'], iid | 7, n=14); s.ball((-1.6, 1.2, 46.4), 1.3, m['shine'], iid | 7, n=8)
    j = -5 - 6 * op; s.tube([(0, -7, 14), (0, j - 5, 26), (0, j - 4, 35)], [(8, 3.5), (6.4, 3), (4.4, 2.4)], m['white'], iid | 8, n=14, rn=10, round_=(False, True))
    if op > .1: s.tube([(0, -8, 18), (0, j, 30), (1.5, j - 1, 37), (3, j - 9, 40), (3.5, j - 17 - 3 * math.sin(tail), 38.5)], [(4.5, 1.4), (5.2, 1.4), (5.4, 1.3), (5.2, 1.3), (3, 1.2)], m['tongue'], iid | 9, n=10, rn=18, round_=(False, True), up=(0, 1, .3))
    for q in (-1, 1):
        e = V(q * 9.6, 8.5, 14.2); rr = V(5.6, 6.2, 5); s.ball(e, rr, m['eye'], iid | (10 + (q > 0)), n=18); d = unit(V(q * .42 + look[0] * .5, -.05 + look[1] * .5, 1)); ax = unit(np.cross(V(0, 1, 0), d)); Q = Rm(ax, math.acos(np.clip(d[1], -1, 1)))
        if eye > .12: s.ball(e, rr + .25, m['iris'], iid | 10, R=Q, n=18, lat=(0, .82), decal=True); s.ball(e, rr + .4, m['black'], iid | 10, R=Q, n=18, lat=(0, .55), decal=True); d2 = unit(d + V(-.3, .35, 0)); s.ball(e, rr + .6, m['shine'], iid | 10, R=Rm(unit(np.cross(V(0, 1, 0), d2)), math.acos(d2[1])), n=10, lat=(0, .22), decal=True)
        s.ball(e, rr + .9, m['lid'], iid | (12 + (q > 0)), R=Rm((1, 0, 0), math.radians(-48 + 98 * (1 - eye))), n=18, lat=(0, math.pi / 2)); s.ink([(q * 5, 17.5, 16), (q * 10, 19, 15), (q * 14.5, 16, 12)], 2.2, (q * .2, .5, .8), lift=1.4)
        f = flap * q; s.tube([(q * 13, 15, -2), (q * 21, 13 + 4 * abs(flap), 0), (q * (25 + 8 * abs(flap)), -1 + 9 * abs(flap), 3), (q * (23 + 12 * abs(flap)), -18 + 17 * abs(flap), 5)], [(6, 3), (10, 3.2), (11, 3), (5, 2.2)], m['ear'], iid | (14 + (q > 0)), n=14, rn=18, round_=(True, True), up=(q, .3, .1))
    s.pop(); return all(ok)
def running(t, v, R, T=None, k=1.0):
    """Feet for a trot on the inside of a wheel: v = speed of the treads, R = inner radius (both already in the dog's measure). A paw that is down moves exactly with the wood."""
    T = T or .29; duty = .40; a = v * T * duty / 2; arc = lambda z: R - math.sqrt(R * R - z * z); F = []; down = []
    for i, (sd, z0, ph) in enumerate(((1, 42, 0), (-1, 42, .5), (1, -44, .5), (-1, -44, 0))):
        u = (t / T + ph) % 1
        if u < duty: th0 = math.asin(z0 / R); z_ = None; th = th0 + (a - v * T * u) / R; z = R * math.sin(th); y = R - R * math.cos(th); down.append(i)
        else: w = (u - duty) / (1 - duty); w2 = w * w * (3 - 2 * w); th = math.asin(z0 / R) + a / R * (2 * w2 - 1); z = R * math.sin(th); y = R - R * math.cos(th) + 17 * math.sin(math.pi * w)
        F.append(V(sd * 12, y, z))
    return F, down, t / T
