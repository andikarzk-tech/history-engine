"""Legs and boots in the same 3D frame as the arms: hips, knees and toes all follow the body's turn, and the feet stay planted."""
from arm3d import *
import arm3d
TH, SH, TILT = 123, 121, .24           # thigh, shin, how far we look down on the ground
BYAW = [0.0]                           # extra turn of the hips only, radians
def gp(p):
    a = YAW; x = p[0] * math.cos(a) + p[2] * math.sin(a); d = p[2] * math.cos(a) - p[0] * math.sin(a); return (x, -p[1] + d * TILT)
def gd(p): return p[2] * math.cos(YAW) - p[0] * math.sin(YAW)

BALL, HEEL = 46, -28
def roll(f, h, hu, ro):
    """Foot rolling: hu = heel lifts while the toes stay flat; ro = whole foot tips (+ toes down about the ball, - toes up about the heel). Radians."""
    if f < BALL and hu: r = f - BALL; f, h = BALL + r * math.cos(hu) + h * math.sin(hu), h * math.cos(hu) - r * math.sin(hu)
    if ro: p = BALL if ro > 0 else HEEL; r = f - p; f, h = p + r * math.cos(ro) + h * math.sin(ro), h * math.cos(ro) - r * math.sin(ro)
    return f, h
def boot3(c, F, toe, heel_up, far, tip=0.0):
    """F = point on the ground under the ankle, toe = direction of the foot (degrees, outwards +X)."""
    a = math.radians(toe); d = V(math.sin(a), 0, math.cos(a)); s = V(math.cos(a), 0, -math.sin(a)); k = .74 if far else 1; B = dk(hx('#5e3d29'), k)
    hu, ro = math.radians(heel_up), math.radians(tip)
    def P(f, l, h): f, h = roll(f, h, hu, ro); return F + d * f + s * l + V(0, h, 0)
    sole = [(-33, -9), (-36, 0), (-33, 9), (-8, 17), (20, 17), (44, 24), (66, 20), (80, 8), (82, -4), (72, -18), (46, -22), (20, -16), (-8, -16)]
    lay = lambda h: [gp(P(f, l, h)) for f, l in sole]
    for h in (0, 3, 6, 9): c.new_path(); smooth(c, lay(h)); c.set_source_rgba(*INK); c.set_line_width(6); c.set_line_join(cairo.LINE_JOIN_ROUND); c.fill_preserve(); c.stroke()
    for h in (0, 3, 6): c.new_path(); smooth(c, lay(h)); c.set_source_rgba(*dk(hx('#3a271b'), k)); c.fill()
    c.new_path(); smooth(c, lay(9)); c.set_source_rgba(*dk(hx('#8a6a48'), k)); c.fill_preserve(); c.set_source_rgba(*INK); c.set_line_width(2); c.stroke()
    spine = [(-12, 24, 19.5), (-4, 50, 19), (-3, 64, 18)], [(-13, 22, 19), (14, 30, 19.5), (36, 25, 20), (53, 23, 18.5), (64, 20, 15.5)]
    balls = []
    for sp in spine:
        for j in range(len(sp) - 1):
            for t in np.linspace(0, 1, 9): q = [sp[j][i] + (sp[j + 1][i] - sp[j][i]) * t for i in range(3)]; balls.append((gp(P(q[0], 0, q[1])), q[2]))
    for p, r in balls: ell(c, *p, r + 3.4, r + 3.4); c.set_source_rgba(*INK); c.fill()
    x0, x1 = min(p[0] - r for p, r in balls), max(p[0] + r for p, r in balls); g = lin(x0, 0, x1, 0, (0, lt(B, .16)), (.45, B), (1, dk(B, .55)))
    for p, r in balls: ell(c, *p, r, r); c.set_source(g); c.fill()
    top = lambda f, l, h: gp(P(f, l, h))
    for w_, col, al in ((3.4, INK, .8),): line(c, [top(50, -19, 17), top(47, -9, 36), top(46, 2, 41), top(48, 12, 36), top(51, 19, 17)], w_, col, al)   # toe cap seam
    t_ = top(60, -3, 30); ell(c, t_[0], t_[1], 7, 4.5, -.2); c.set_source_rgba(1, .9, .78, .22 * k); c.fill()
    for i in range(5):                 # laces run across the instep
        f, h = 36 - i * 8.2, 45 + i * 6.6; a_, b_ = top(f, -9, h - 1), top(f - 1, 9, h - 1); line(c, [a_, ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2 - 1.5), b_], 2.7, dk(hx('#d2b88c'), k))
        for q in (a_, b_): ell(c, *q, 2.1, 2.1); c.set_source_rgba(*dk(BRASS, k)); c.fill()

def ankle(F, toe, heel_up, tip=0.0):
    a = math.radians(toe); f, h = roll(0, 48, math.radians(heel_up), math.radians(tip)); return F + V(math.sin(a) * f, h, math.cos(a) * f)
def leg3(c, hip, F, toe, heel_up, far, tip=0.0):
    a = math.radians(toe); d = V(math.sin(a), 0, math.cos(a)); ank = ankle(F, toe, heel_up, tip)
    v = ank - hip; L = min(np.linalg.norm(v), TH + SH - .5); u = unit(v); q = (TH ** 2 - SH ** 2 + L * L) / (2 * L); h = math.sqrt(max(0, TH ** 2 - q * q))
    fw = unit(d - u * np.dot(d, u)); kn = hip + u * q + fw * h; H, K, A = gp(hip), gp(kn), gp(ank)
    up_ = max(0, F[1]); soft_shadow(c, *gp(V(F[0], -2, F[2]) + d * 22), 66 - .2 * up_, 15, .55 * math.exp(-up_ / 45)); boot3(c, F, toe, heel_up, far, tip)
    sh = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    end = sh(K, A, .97); limb(c, H, K, end, [68, 63, 52, 47, 47], PANTS, 'wool', far)
    x, y = end; nx, ny = unit(V(A[0] - K[0], A[1] - K[1])); tx, ty = -ny, nx                     # turn-up and break of the trouser
    for w_, col, al in ((4.5, INK, 1),): line(c, [(x + tx * 23, y + ty * 23), (x + nx * 5, y + ny * 5 + 2), (x - tx * 23, y - ty * 23)], w_, col, al)
    taper(c, [(x - tx * 19 - nx * 20, y - ty * 19 - ny * 20), (x - nx * 13, y - ny * 13), (x + tx * 13 - nx * 22, y + ty * 13 - ny * 22)], 3.6, a=.45)
    m = 11 if not far else 9; C = [(H[0] + m, H[1] + 40), (K[0] + m, K[1]), (x + m - 2, y - 6)]; line(c, C, 2, lt(PANTS, .25), .4 if not far else .15)
    if h > 26:                         # knee cap shows when the leg bends towards us
        taper(c, [(K[0] - 12, K[1] - 12), (K[0] + 6, K[1] - 16), (K[0] + 19, K[1] - 6)], 3.2, a=.35)
    return np.linalg.norm(v) <= TH + SH, math.degrees(math.pi - math.acos(max(-1, min(1, (TH ** 2 + SH ** 2 - L * L) / (2 * TH * SH)))))

FEET = dict(near=(V(-39, 0, 7), -13), far=(V(37, 0, -8), 17))      # toes point a little outwards, heels under the hips
def legs(c, pel, wt=0.0, hy=0.0, heel=(0, 0), log=None):
    """pel = pelvis on screen; wt: -1 weight on the near leg, +1 on the far leg (that hip rides higher); hy: turn of the hips."""
    Xc = pel[0] / math.cos(YAW); yw = math.radians(hy)
    for nm, sd, far, hl in (('far', 1, True, heel[1]), ('near', -1, False, heel[0])):
        F, toe = FEET[nm]; hip = V(Xc + sd * 20 * math.cos(yw), -pel[1] - 10 + sd * wt * 4, -sd * 20 * math.sin(yw)); r = leg3(c, hip, F, toe, hl, far)
        if log is not None: log.append((nm,) + r)
