"""Arms and hands posed by real joint angles in 3D, then projected. The elbow can only fold forward (0-145 deg) and the thumb
side follows the forearm, so an arm that bends backwards cannot be drawn.
Body frame: X = his left, Y = up, Z = out of the chest. The body is turned YAW towards the viewer's right."""
from host import *
YAW = math.radians(35); UP_L, FO_L = 112, 96
V = lambda *a: np.array(a, float)
def unit(v): return v / (np.linalg.norm(v) or 1)
def rot(v, ax, a): ax = unit(ax); return v * math.cos(a) + np.cross(ax, v) * math.sin(a) + ax * np.dot(ax, v) * (1 - math.cos(a))
TURN = [0.0]                           # extra body turn of this frame, radians
def proj(p): a = YAW + TURN[0]; return (p[0] * math.cos(a) + p[2] * math.sin(a), -p[1])
def depth(p): a = YAW + TURN[0]; return p[2] * math.cos(a) - p[0] * math.sin(a)

KEYS = ('ab', 'fl', 'ro', 'el', 'pr', 'wr', 'cu', 'ix')    # abduct, lift forward, turn outwards, elbow, palm up 0 / thumb up 90 / palm down 180, wrist back, finger curl
LIM = dict(ab=(-5, 150), fl=(-35, 120), ro=(-65, 70), el=(4, 145), pr=(0, 175), wr=(-45, 45), cu=(0.03, 1), ix=(0.02, 1))
def solve(P, side):                    # side: -1 = his right arm (near), +1 = his left arm (far)
    q = {k: min(max(P[k], LIM[k][0]), LIM[k][1]) for k in KEYS}; r = {k: math.radians(q[k]) for k in KEYS[:-2]}; lat = V(side, 0, 0)
    u = V(0, -1, 0); ax1 = V(-1, 0, 0); u = rot(u, ax1, r['fl']); fw = rot(V(0, 0, 1), ax1, r['fl'])
    ax2 = V(0, 0, side); u = rot(u, ax2, r['ab']); fw = rot(fw, ax2, r['ab']); la = rot(lat, ax2, r['ab'])
    p = fw * math.cos(r['ro']) + la * math.sin(r['ro']); p = unit(p - u * np.dot(p, u))
    fo = u * math.cos(r['el']) + p * math.sin(r['el']); n0 = -u * math.sin(r['el']) + p * math.cos(r['el']); t0 = np.cross(fo, n0) * (-side)
    t = t0 * math.cos(r['pr']) + n0 * math.sin(r['pr']); n = n0 * math.cos(r['pr']) - t0 * math.sin(r['pr'])
    f = fo * math.cos(r['wr']) - n * math.sin(r['wr']); n2 = n * math.cos(r['wr']) + fo * math.sin(r['wr'])
    return dict(elb=u * UP_L, wri=u * UP_L + fo * FO_L, fo=fo, f=f, t=t, n=n2, cu=q['cu'], ix=q['ix'], q=q)

def hand3(c, o, A, far):
    """o = wrist on screen. Palm, four jointed fingers and a thumb, far parts first."""
    S = dk(SKIN, .88) if far else SKIN; f, t, n = A['f'], A['t'], A['n']; K = 1.12; cu = A['cu']; ix = A['ix']
    at = lambda a, b, d=0: (a * f + b * t + d * n) * K
    parts = []                         # (depth, points, radius, kind)
    for i, (b, L) in enumerate(((10, 23), (3.6, 26), (-3, 24), (-9.2, 18.5))):
        p = at(25 - abs(i - 1) * 1.1, b); pts = [p]; ang = 0; q = ix if i == 0 else cu; sp = (1.5 - i) * .085 * (1 - q)
        for sl, cl in ((.44, 1.45), (.31, 1.6), (.25, 1.0)):
            ang += q * cl; d = unit((f + t * sp) * math.cos(ang) + n * math.sin(ang)); pts.append(pts[-1] + d * L * sl * K)
        parts.append((np.mean([depth(q) for q in pts[1:]]), pts, 4.9 - (i == 3) * .7, 'finger'))
    th = [at(5, 9, 2), at(15, 15 - 5 * cu, 5 + 5 * cu), at(24 - 3 * cu, 18 - 13 * cu, 7 + 7 * cu), at(31 - 6 * cu, 19 - 20 * cu, 7 + 8 * cu)]
    parts.append((np.mean([depth(q) for q in th[1:]]), th, 5.4, 'thumb'))
    palm = [at(-3, 7), at(6, 12), at(24, 12.5), at(26.5, 4), at(25.5, -4), at(22.5, -11.5), at(6, -10.5), at(-3, -7)]
    parts.append((depth(at(13, 0)), palm, 3.2, 'palm')); parts.sort(key=lambda q: q[0])
    P = lambda pts: [(o[0] + proj(q)[0], o[1] + proj(q)[1]) for q in pts]
    def put(kind, pts, r, w, col):
        c.new_path(); poly(c, pts, kind == 'palm'); c.set_source_rgba(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        if kind == 'palm': c.fill_preserve()
        c.stroke()
    k = .86 * 1.1
    for d, pts, r, kind in parts: put(kind, P(pts), r, 2 * r * k + 7, INK + (1,))
    front = depth(n) > 0
    for d, pts, r, kind in parts:
        q = P(pts)
        if kind != 'palm': put(kind, q, r, 2 * r * k + 2.6, INK[:3] + (.62,))
        put(kind, q, r, 2 * r * k, mix(S, (.93, .5, .4), .10) if kind == 'palm' and front else S)
        if kind == 'finger' and not front: e = q[-1]; ell(c, e[0], e[1], 2.2, 2.2); c.set_source_rgba(1, .9, .84, .8); c.fill()
        if kind == 'palm':
            if front:                  # palm lines and the soft pad of the thumb
                a, b, d_ = P([at(20, 9, 1), at(15, 1, 1), at(17, -9, 1)]); taper(c, [a, b, d_], 2.2, a=.45); a, b, d_ = P([at(19, 7, 1), at(11, 4, 1), at(2, 3, 1)]); taper(c, [a, b, d_], 2.2, a=.4)
            else:
                for b in (9, 3, -3.4, -9): a, d_ = P([at(23, b), at(18, b)]); line(c, [a, d_], 1.8, a=.3)

def draw_arm(c, sh, A, far):
    e, w = [(sh[0] + proj(A[k])[0], sh[1] + proj(A[k])[1]) for k in ('elb', 'wri')]; fx, fy = proj(A['fo']); w2 = (w[0] + fx * 2, w[1] + fy * 2)
    L = math.hypot(fx, fy); sl = (w[0] - fx * 17, w[1] - fy * 17); towards = depth(A['fo']) > -.05
    def cuff(): limb(c, (w[0] - fx * 26, w[1] - fy * 26), (w[0] - fx * 13, w[1] - fy * 13), (w[0] - fx * 2, w[1] - fy * 2), [33, 33, 31], SHIRT, 'linen', far, False, 3.4)
    def sleeve():
        limb(c, sh, e, sl, [52, 53, 48, 42, 40], COAT, 'tweed', far, cap=.8)
        d = math.hypot(sl[0] - e[0], sl[1] - e[1]) or 1; ux, uy = (sl[0] - e[0]) / d, (sl[1] - e[1]) / d; q = (-uy, ux); g = -1 if far else 1
        for k in (11, 21): b = (sl[0] - ux * k + q[0] * 11 * g, sl[1] - uy * k + q[1] * 11 * g); shape(c, lambda c: ell(c, *b, 3.2, 3.2), dk(BRASS, .7 if far else 1), lw=1.8)
    if towards: sleeve(); cuff(); hand3(c, w2, A, far)          # the hand comes towards us: it covers the cuff
    else: hand3(c, w2, A, far); cuff(); sleeve()

POSE = dict(                           # (near arm, far arm); last two numbers: curl of the hand, curl of the index finger
    rest=((13, -7, -6, 20, 84, 0, .40, .32), (12, 2, 8, 24, 88, 0, .42, .34)),
    open=((18, 12, -14, 82, 36, 14, .08, .05), (17, 16, 34, 80, 30, 10, .10, .06)),
    weigh=((16, 20, -24, 98, 30, 16, .10, .06), (15, 4, 26, 62, 34, 6, .16, .10)),
    size=((20, 22, -40, 88, 88, 0, .10, .06), (20, 30, 40, 76, 88, 0, .10, .06)),
    point=((15, -10, -6, 34, 80, 0, .44, .36), (122, 30, 10, 24, 70, 4, .88, .03)),
    chest=((24, 16, -62, 122, 84, -8, .12, .08), (13, -4, 10, 28, 88, 0, .42, .34)),
    count=((20, 24, -30, 118, 150, 6, .88, .04), (15, 10, 26, 60, 50, 0, .30, .22)),
    small=((15, 8, -18, 62, 58, 0, .28, .20), (14, 8, 30, 58, 55, 0, .30, .22)),
    hip=((34, -24, -38, 96, 120, 0, .70, .6), (15, 24, 30, 92, 24, 14, .08, .05)))
def pose(name): return [dict(zip(KEYS, p)) for p in POSE[name]]
