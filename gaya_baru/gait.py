"""Walk and run built from footsteps: every step has a spot on the ground and a time, the foot is nailed to that spot while it carries weight,
and hips, legs, arms and trunk are worked out from there."""
import math, numpy as np
import arm3d, leg3d
from arm3d import V, solve, KEYS
HZ = 240; T = 18.1; GRID = np.arange(-1, T + 2, 1 / HZ)
def gs(v, sig):
    n = int(4 * sig * HZ); k = np.exp(-.5 * (np.arange(-n, n + 1) / (sig * HZ)) ** 2); return np.convolve(np.pad(np.asarray(v, float), n, 'edge'), k / k.sum(), 'valid')
at = lambda v, t: float(np.interp(t, GRID, v))
e5 = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1, max(0, x)))
# (seconds since the previous step, step length). Even steps = far foot, odd = near foot.
PLAN = [(1.05, 0), (.66, 105), (.58, 150), (.56, 168), (.55, 172), (.55, 172), (.55, 172), (.55, 172), (.55, 172), (.55, 172), (.55, 172), (.55, 172), (.54, 176), (.48, 200), (.41, 236), (.375, 262), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.365, 272), (.375, 262), (.41, 226), (.48, 180), (.55, 142), (.62, 92), (.60, 0)]
M = np.cumsum([p[0] for p in PLAN]); POS = np.cumsum([p[1] for p in PLAN]).astype(float); N = len(PLAN)
STAND = dict(n=(-4, 26, 78), f=(6, -26, 102)); HIPD = 14      # standing feet: along, towards us, direction
def dur(k):                            # how long a foot stays down: most of the cycle when walking, a third when running
    i = (PLAN[k][0] + PLAN[min(N - 1, k + 1)][0]) / 2; return float(np.interp(i, [.365, .41, .48, .55, .62], [.255, .33, .50, .68, .80]))
END = POS[-1]
def plants(foot):
    """[(t_on, t_off, along, depth, direction)]"""
    sd = 1 if foot == 'n' else -1; go = (84 if foot == 'n' else 96); L = []; x0, d0, w0 = STAND[foot]
    ks = [k for k in range(N) if (k % 2 == 1) == (foot == 'n')]
    L.append([-9, None, x0, d0, w0])
    for k in ks:
        if k == 0: L[0][1] = M[0] + dur(1) / 2 + .08; continue
        last = k >= N - 2; L.append([M[k] - dur(k) / 2, M[k] + dur(k) / 2, POS[k], sd * HIPD, go])
        if last: L[-1] = [M[k] - (.26 if k == N - 1 else dur(k) / 2), 99, END + x0, d0, w0]
    if foot == 'n': L[0][1] = M[1] - dur(1) / 2 - .44
    return L
PL = {f: plants(f) for f in 'nf'}
_i = np.interp(GRID, M, np.arange(N)); _int = np.interp(GRID, M, [p[0] for p in PLAN])
RUN = gs(np.clip((.53 - _int) / (.53 - .39), 0, 1), .16); MOVE = gs(np.where((GRID > M[0] - .05) & (GRID < M[-2] + .05), 1.0, 0.0), .17)
LEAN = gs(MOVE * (.045 * (1 - RUN) + .27 * RUN), .22); X = gs(np.interp(GRID, M, POS), .13); K = gs(_i, .05)
YH = np.full(len(GRID), 90.0); YC = YH

def foot(f, t):
    """-> spot (along, up, depth), direction, heel lift, tip, on the ground?"""
    L = PL[f]
    for i, (a, b, x, d, w) in enumerate(L):
        if a <= t <= b:
            r = at(RUN, t); hu = ti = 0
            if b < 50: hu = (44 + 10 * r) * e5((t - (b - (.24 - .08 * r))) / (.27 - .08 * r)) * (1 if i else .75)
            if i and b < 50 or i == len(L) - 1: ti = -(17 - 11 * r) * (1 - e5((t - a) / (.13 - .05 * r)))
            return V(x, 0, d), w, hu, ti, True
        if i + 1 < len(L) and b < t < L[i + 1][0]:
            a2, _, x2, d2, w2 = L[i + 1]; u = (t - b) / (a2 - b); r = at(RUN, t); q = .55 * u + .45 * e5(u) if r > 2 else u * u * (3 - 2 * u)
            h0 = (44 + 10 * r) * e5((.24 - .08 * r) / (.27 - .08 * r)) * (1 if i else .75); g = min(1, (x2 - x) / 300) if x2 - x > 1 else .25
            pk = (26 + 60 * r) * (.35 + .65 * g); lift = (13 + 58 * r) * (.45 + .55 * g) * math.sin(math.pi * u ** .85) ** 1.3
            hu = h0 * (1 - e5(u / .35)); tip = (h0 * e5(u / .35) * (1 - e5((u - .05) / .80))) + pk * math.sin(math.pi * min(1, u / .78)) ** 2 - (17 - 11 * r) * e5((u - .62) / .38)
            lift += 35 * max(0, math.sin(math.radians(tip)))          # toes clear the ground
            return V(x + (x2 - x) * q, lift, d + (d2 - d) * u), w + (w2 - w) * e5(u), hu, tip, False

LEN = (leg3d.TH + leg3d.SH) * .992
def hips(t, drop):
    a = math.radians(at(YH, t) + swing(t) * (7 + 3 * at(RUN, t))); y = 305 - drop - 10; x = at(X, t)
    return dict(n=V(x - 21 * math.cos(a), y, 21 * math.sin(a)), f=V(x + 21 * math.cos(a), y, -21 * math.sin(a)))
def swing(t, lag=0.0): return math.sin(math.pi * at(K, t - lag)) * at(MOVE, t)      # +1: near leg in front
def want(t):
    k, r, m = at(K, t), at(RUN, t), at(MOVE, t); w = 9 - 6 * math.cos(2 * math.pi * k); u = 16 + 11 * math.cos(2 * math.pi * k); return 9.5 * (1 - m) + m * (w * (1 - r) + u * r)
def need(t):                           # the least the hips must sink for both legs to reach their feet
    d = 0.0
    for f in 'nf':
        F, w, hu, ti, on = foot(f, t); A = leg3d.ankle(F, w, hu, ti); Hp = hips(t, 0)[f]; h = math.hypot(A[0] - Hp[0], A[2] - Hp[2]); d = max(d, Hp[1] - A[1] - math.sqrt(max(0, LEN ** 2 - h * h)))
    return d
_g = np.arange(0, T, 1 / 120); _w = np.array([want(t) for t in _g]); _n = np.array([need(t) for t in _g])
def _sm(v, sig): n = int(4 * sig * 120); k = np.exp(-.5 * (np.arange(-n, n + 1) / (sig * 120)) ** 2); return np.convolve(np.pad(v, n, 'edge'), k / k.sum(), 'valid')
DROP = _sm(_w, .03)
for _ in range(60):
    ex = np.maximum(0, _n - DROP)
    if ex.max() < .05: break
    DROP = DROP + _sm(ex, .055) * 1.3
drop = lambda t: float(np.interp(t, _g, DROP))

def frame(t):
    r, m = at(RUN, t), at(MOVE, t); s0 = -swing(t, .0); s1 = -swing(t, .05)          # arms go against the legs; the forearm follows a little late
    A = []
    for sd in (1, -1):
        a, b = sd * s0, sd * s1; rest = dict(zip(KEYS, arm3d.POSE['rest'][0 if sd == 1 else 1]))
        walk = dict(ab=12, fl=-5 + 23 * a, ro=-4, el=14 + 9 * b, pr=86, wr=-3 * b, cu=.42, ix=.34); run = dict(ab=15, fl=-16 + 40 * a, ro=-14, el=88 + 12 * b, pr=86, wr=0, cu=.84, ix=.78)
        A.append({k: rest[k] * (1 - m) + m * (walk[k] * (1 - r) + run[k] * r) for k in KEYS})
    tw = s0 * m * (.28 + .22 * r); lean = at(LEAN, t)
    return dict(x=at(X, t), drop=drop(t), lean=lean, twist=tw, arms=A, yaw=at(YC, t), run=r, move=m, feet={f: foot(f, t) for f in 'nf'}, hips=hips(t, drop(t)),
                sq=1 - .11 * (at(YC, t) - 35) / 19, flap=(15 * swing(t, .04) * (.6 + .6 * r), -12 * swing(t, .04) * (.6 + .6 * r)), hem=-m * (4 + 12 * r) + 2.5 * r * math.sin(2 * math.pi * at(K, t - .06)),
                head_rot=-.62 * lean + .010 * math.sin(2 * math.pi * at(K, t - .05)) * m, brt=math.sin(t * 1.5))
def draw(c, t, px, py, S, host, draw_arm, **face):
    Q = frame(t); arm3d.YAW = math.radians(Q['yaw']); arm3d.TURN[0] = math.radians(13 * Q['twist']); leg3d.YAW = 0.0; log = []
    A = [solve(p, sd) for p, sd in zip(Q['arms'], (-1, 1))]; o = V(Q['x'], 0, 0)
    def lf(c, pel):
        for f, far in (('f', True), ('n', False)): F, w, hu, ti, on = Q['feet'][f]; log.append((f,) + leg3d.leg3(c, Q['hips'][f] - o, F - o, w, hu, far, ti))
    host(c, px, py, S, (0, 0), drop=Q['drop'] - .8 * Q['brt'] * (1 - Q['move']), lean=Q['lean'], twist=Q['twist'], hem=Q['hem'], flap=Q['flap'], sq=Q['sq'], shrug=(1.2 * Q['brt'], 1.2 * Q['brt']), head_rot=Q['head_rot'], arm_fn=lambda c, sh, far: draw_arm(c, sh, A[far], far), leg_fn=lf, **face)
    return Q, A, log
