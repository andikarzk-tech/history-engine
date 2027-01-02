"""The flat-cap host, detailed 3/4 view, posed by joints. Units: head height = 100, standing height about 650, feet at y = 0, faces +x."""
from kit import *

COAT = hx('#7b5236'); VEST = hx('#47513f'); PANTS = hx('#5b544a'); SKIN = hx('#eebb92'); CAP = hx('#7d7566'); SHIRT = hx('#efe6d2')
SCARF = hx('#b8342c'); BOOT = hx('#3d2a20'); HAIR = hx('#5a3523'); BRASS = hx('#d9ad4f')

def bend(a, b, l1, l2, side):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = min(max(math.hypot(dx, dy), 1), l1 + l2 - 1); t = math.atan2(dy, dx)
    k = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))) * side
    return (a[0] + l1 * math.cos(t + k), a[1] + l1 * math.sin(t + k)), (a[0] + d * math.cos(t), a[1] + d * math.sin(t))

def tube(pts, ws, n=26):
    """Outline of a limb: smooth centre line with a width at each joint."""
    P = sample(pts, n); m = len(ws) - 1; L, R = [], []
    for i, (x, y) in enumerate(P):
        u = i / (n - 1) * m; j = min(int(u), m - 1); t = u - j; t = t * t * (3 - 2 * t); w = (ws[j] + (ws[j + 1] - ws[j]) * t) / 2
        x0, y0 = P[max(0, i - 1)]; x1, y1 = P[min(n - 1, i + 1)]; d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d * w, (x1 - x0) / d * w; L.append((x + nx, y + ny)); R.append((x - nx, y - ny))
    return unloop(L), unloop(R)

def unloop(Q):
    """Cuts the small loop an offset line makes on the inside of a sharp bend."""
    n = len(Q)
    for i in range(n - 3):
        for j in range(n - 2, i + 1, -1):
            (x1, y1), (x2, y2), (x3, y3), (x4, y4) = Q[i], Q[i + 1], Q[j], Q[j + 1]; d = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
            if abs(d) < 1e-9: continue
            t = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / d; u = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / d
            if 0 <= t <= 1 and 0 <= u <= 1: return Q[:i + 1] + [(x1 + t * (x2 - x1), y1 + t * (y2 - y1))] + Q[j + 1:]
    return Q

def soft_bend(a, m, b, r=0.28):
    """Rounds the joint so cloth bends instead of snapping."""
    f = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    return [a, f(a, m, .5), f(m, a, r), f(f(m, a, r * .4), f(m, b, r * .4), .5), f(m, b, r), f(m, b, .6), b]

def limb(c, a, m, b, ws, col, texture, far=False, folds=True, lw=4, cap=0.0):
    pts = soft_bend(a, m, b); L, R = tube(pts, ws)
    col = dk(col, .72) if far else col; 
    dx0, dy0 = pts[1][0] - a[0], pts[1][1] - a[1]; t0 = math.atan2(dy0, dx0); r0 = ws[0] / 2
    ca, sa = math.cos(t0), math.sin(t0); dome = []
    if cap:
        for k in range(1, 10): w = math.pi * k / 10; f, q = -math.sin(w) * r0 * cap, -math.cos(w) * r0; dome.append((a[0] + ca * f - sa * q * -1 * -1, a[1] + sa * f + ca * q))
        if math.dist(dome[0], R[0]) > math.dist(dome[-1], R[0]): dome.reverse()
    path = lambda c: poly(c, L + R[::-1] + dome)
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; nx, ny = -dy / d, dx / d
    if nx < 0: nx, ny = -nx, -ny                       # shadow side = away from the light (light comes from the left)
    w = max(ws) / 2
    def light(c):                                      # one fixed light from the upper left: soft shadow and lit edge that follow the bend
        for sgn, rgb, al in ((-1, (.10, .05, .10), .085), (1, (1, .86, .62), .05)):
            for j in range(6):
                q = sgn * w * (.16 + .17 * j); c.save(); c.translate(.8 * q, .6 * q); c.new_path(); c.rectangle(-3000, -3000, 6000, 6000); path(c); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
                c.set_source_rgba(*rgb, al); c.fill(); c.restore()
    shape(c, path, col, texture, 1, .8, lw=0 if cap else lw, extra=light)
    if cap:                                            # sleeve head: inked on the outside, melting into the coat on the inside
        if far: line(c, L[::-1] + dome[::-1] + R, lw, straight=True)
        else:
            top = [R[0]] + dome + [L[0]]; out_r = R[0][0] < L[0][0]
            o_, i_, tp = (R, L, top) if out_r else (L, R, top[::-1])
            line(c, o_[::-1] + tp[1:6], lw, straight=True); line(c, i_[6:], lw, straight=True)
            for k in range(5, 7): line(c, tp[k:k + 2], lw * (.75 - .3 * (k - 5)), a=.8 - .35 * (k - 5))
            for k in range(6): line(c, i_[k:k + 2], lw * (.25 + .12 * k), a=.3 + .12 * k)
        line(c, L[-1:] + R[-1:], lw, straight=True)
    if folds:                                          # creases fan out from the inside of the joint
        ins = ((a[0] + b[0]) / 2 - m[0], (a[1] + b[1]) / 2 - m[1]); q = math.hypot(*ins)
        if q > 6:
            ix, iy = ins[0] / q, ins[1] / q; r = ws[len(ws) // 2] / 2
            c.save(); c.new_path(); path(c); c.clip()
            for t, ln in ((-.5, .9), (0, 1.25), (.5, .9)):
                ux, uy = (b[0] - a[0]) / d * t * 26, (b[1] - a[1]) / d * t * 26
                taper(c, [(m[0] + ix * r + ux * .7, m[1] + iy * r + uy * .7), (m[0] + ix * r * .2 + ux * 1.3, m[1] + iy * r * .2 + uy * 1.3), (m[0] - ix * r * ln * .35 + ux * 2, m[1] - iy * r * ln * .35 + uy * 2)], 4.5, a=.55)
            c.restore()
    return L, R

def boot(c, an, rot=0, far=False):
    k = .7 if far else 1; B = dk(BOOT, k); c.save(); c.translate(*an); c.rotate(rot); c.scale(.92, 1)
    shape(c, lambda c: smooth(c, [(-23, -34), (22, -34), (25, -6), (46, 6), (74, 14), (82, 28), (74, 34), (-24, 34), (-28, 10)]), B, 'wool', .5, lw=4, shade=(0, 0, 0, 36, .4), light=(20, 20, 34, -10, .22))
    shape(c, lambda c: rr(c, -29, 30, 113, 11, 4), dk(hx('#241812'), k), lw=3)
    shape(c, lambda c: rr(c, -29, 30, 34, 17, 3), dk(hx('#241812'), k), lw=3)
    taper(c, [(46, 8), (52, 20), (50, 30)], 4, a=.7)
    for i in range(4):
        y = -26 + i * 9; x = 12 + i * 4.5; line(c, [(x - 8, y - 2), (x + 9, y + 4)], 2.6, hx('#c9ae83')); c.set_source_rgba(*BRASS); ell(c, x - 9, y - 2, 2, 2); c.fill()
    c.restore()

def fist(c, p, rot, far=False, thumb=1):
    """Closed hand around something that runs along local y."""
    S = dk(SKIN, .86) if far else SKIN; c.save(); c.translate(*p); c.rotate(rot); c.scale(.86, .86 * thumb)
    shape(c, lambda c: smooth(c, [(-20, -18), (-2, -24), (15, -20), (21, -6), (20, 12), (12, 23), (-8, 24), (-21, 16), (-25, 0)]), S, lw=3.6, shade=(0, -6, 6, 28, .32))
    for y in (-9, 2, 13): taper(c, [(20, y), (10, y + 1), (0, y)], 3.4, a=.75)
    shape(c, lambda c: smooth(c, [(-18, -16), (-6, -25), (9, -24), (13, -16), (4, -12), (-8, -6)]), lt(S, .06), lw=3.2)
    c.set_source_rgba(1, 1, 1, .35); ell(c, 9, -20, 3.2, 2.2); c.fill(); c.restore()

def head(c, p, rot, mouth=0.0, eye=(0.5, 0), brow=0.0, squint=0.0):
    c.save(); c.translate(*p); c.rotate(rot)
    blush = lambda x, y, r, a: (c.set_source(rad(x, y, r, (0, (.86, .30, .22, a)), (1, (.86, .30, .22, 0)))), ell(c, x, y, r, r), c.fill())
    # back hair
    shape(c, lambda c: smooth(c, [(-44, -30), (-50, 0), (-44, 26), (-26, 30), (-14, -10), (-20, -38)]), HAIR, 'wool', 1, lw=3.6)
    # skull, cheek, jaw, chin: one contour, nose side is +x
    face = [(-34, -34), (4, -46), (34, -34), (40, -12), (39, 6), (41, 20), (37, 38), (24, 51), (6, 52), (-12, 43), (-27, 24), (-34, 4)]
    shape(c, lambda c: smooth(c, face), SKIN, lw=4, shade=(0, 0, -36, 30, .30), light=(6, 0, 44, -24, .18), extra=lambda c: (blush(-2, 20, 17, .42), blush(34, 20, 12, .40), blush(-24, 8, 14, .25)))
    # ear
    shape(c, lambda c: smooth(c, [(-34, -12), (-24, -17), (-17, -7), (-20, 7), (-27, 15), (-33, 6)]), SKIN, lw=3.4, extra=lambda c: blush(-26, 0, 16, .4))
    taper(c, [(-30, -8), (-23, -10), (-22, 0), (-27, 7)], 3, a=.7)
    # sideburn
    shape(c, lambda c: smooth(c, [(-20, -34), (-10, -34), (-11, -4), (-10, 20), (-17, 24), (-20, 4)]), HAIR, 'wool', 1, lw=2.4)
    # eyes
    for ex, rx in ((3, 8.6), (29, 6.6)):
        ey, ry = -2, 9 * (1 - squint)
        c.save(); ell(c, ex, ey, rx, ry); c.clip(); c.set_source_rgba(.99, .97, .92, 1); c.paint()
        ix, iy = ex + eye[0] * 4, ey + eye[1] * 5
        ell(c, ix, iy, 5.6, 6.2); c.set_source_rgba(*hx('#6b4a2a')); c.fill(); ell(c, ix, iy, 3, 3.4); c.set_source_rgba(.06, .03, .03, 1); c.fill()
        c.set_source(lin(0, ey - ry, 0, ey, (0, (.3, .12, .1, .45)), (1, (.3, .12, .1, 0)))); c.paint()
        ell(c, ix + 2, iy - 2.4, 1.7, 1.7); c.set_source_rgba(1, 1, 1, 1); c.fill(); c.restore()
        taper(c, [(ex - rx - 2, ey - 1), (ex - rx * .6, ey - ry * .85), (ex + rx * .1, ey - ry - 1), (ex + rx * .75, ey - ry * .75), (ex + rx + 2, ey)], 4.2)
        line(c, [(ex - rx * .7, ey + ry * .85), (ex, ey + ry + 1), (ex + rx * .7, ey + ry * .8)], 1.6, a=.55)
        out_, in_ = ey - 9 + 2 * brow, ey - 15 - 4 * brow      # inner ends lift: friendly or amazed, never angry
        a_, b_ = (out_, in_) if ex < 10 else (in_, out_)
        taper(c, [(ex - rx - 3, a_), (ex + (1.5 if ex < 10 else -1.5), ey - 16 - 2.5 * brow), (ex + rx + 2, b_)], 6.4, HAIR)
    for i in range(3): line(c, [(-9, -5 + i * 4), (-14, -7 + i * 6)], 1.5, a=.4)
    # mouth under the moustache
    if mouth > .05:
        h = 5 + 12 * mouth
        c.save(); ell(c, 21, 37, 10, h); c.clip(); c.set_source_rgba(*hx('#4a1517')); c.paint(); c.set_source_rgba(1, .98, .92, 1); c.rectangle(8, 37 - h, 28, h * .55); c.fill()
        ell(c, 21, 37 + h, 8, h * .6); c.set_source_rgba(*hx('#c65a58')); c.fill(); c.restore(); ell(c, 21, 37, 10, h); c.set_source_rgba(*INK, 1); c.set_line_width(2.8); c.stroke()
    else: taper(c, [(9, 37), (20, 41), (32, 36)], 3.4)
    taper(c, [(12, 48), (20, 49.5), (28, 47)], 2, a=.45)
    # nose
    shape(c, lambda c: smooth(c, [(18, -4), (24, -2), (33, 9), (34, 18), (25, 21), (14, 19), (13, 12)]), mix(SKIN, (.9, .45, .32), .22), lw=0, light=(22, 10, 30, 2, .35))
    line(c, [(23, -3), (32, 8), (35, 15), (30, 21), (22, 20)], 3.2); taper(c, [(14, 11), (12, 17), (17, 21)], 2.8, a=.8)
    # moustache
    shape(c, lambda c: smooth(c, [(23, 22), (32, 23), (41, 29), (45, 36), (35, 34), (24, 31), (14, 34), (2, 37), (-4, 35), (4, 27), (14, 23)]), HAIR, 'wool', 1, lw=2.6, light=(20, 30, 20, 20, .3))
    for a, b in (((20, 25), (4, 33)), ((18, 29), (8, 33)), ((27, 25), (39, 32))): taper(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 1), b], 1.8, a=.6)
    # flat cap
    crown = [(-46, -22), (-52, -40), (-36, -62), (0, -72), (34, -64), (50, -46), (49, -33), (20, -31), (-14, -27)]
    def checks(c):
        for i in range(-6, 8): line(c, [(i * 15 - 6, -80), (i * 15 + 3, -20)], 2, hx('#4c4438'), .45); line(c, [(-60, -74 + i * 11), (60, -80 + i * 11)], 1.8, hx('#c1ad84'), .40)
    shape(c, lambda c: smooth(c, crown), CAP, 'tweed', 1, .7, lw=4.2, shade=(0, -46, -12, -18, .40), light=(0, -50, 8, -74, .22), extra=checks)
    for s in ([(-2, -70), (-16, -50), (-24, -28)], [(0, -71), (18, -56), (26, -34)]): taper(c, s, 3, a=.55)
    shape(c, lambda c: ell(c, -1, -71, 6, 3.6), dk(CAP, .8), lw=2.6)
    shape(c, lambda c: smooth(c, [(-12, -30), (20, -38), (50, -38), (68, -28), (66, -22), (40, -25), (10, -23), (-10, -22)]), dk(CAP, .74), 'tweed', 1, .7, lw=4, light=(30, -28, 34, -40, .2))
    c.set_source(lin(0, -24, 0, -12, (0, (.2, .06, .08, .42)), (1, (.2, .06, .08, 0)))); poly(c, [(-20, -24), (38, -25), (39, -12), (-20, -12)]); c.fill()
    c.restore()

def host(c, x, y, s, hands, feet=((-34, 0), (40, 0)), lean=0.0, drop=0.0, head_rot=0.0, flip=1, grip=((0, 1), (0, 1)), far_front=False, hip_dx=0, elbows=(1, 1), props=None, over=None, pole=None, arm_fn=None, twist=0.0, hem=0.0, shrug=(0, 0), leg_fn=None, sq=1.0, flap=(0, 0), **face):
    """hands / feet: (near, far) targets in local units. props(c): drawn between the far arm and the body; over(c): after the near hand's prop."""
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    pel = (hip_dx, -305 + drop); th = lean; up = lambda r, d: (pel[0] + math.sin(th) * d + math.cos(th) * r, pel[1] - math.cos(th) * d + math.sin(th) * r)
    # shoulders hang below the collar; twist (-1..1) brings the near shoulder round, hem lets the coat tails trail behind
    nsh, fsh = up((-47 + 11 * twist) * sq, 185 + shrug[0] - 3 * twist), up((45 + 6 * twist) * sq, 191 + shrug[1] + 3 * twist)
    T = lambda pts, k=1.0, fl=0: [(px + twist * 7 * k * min(1, max(0, -py / 200)) + (hem + fl) * max(0, py + 30) / 110, py) for px, py in pts]
    FT = [(f[0], f[1] - 44) for f in feet]
    def leg(hip, an, far):
        kn, an = bend(hip, an, 130, 126, -1); limb(c, hip, kn, an, [66, 62, 50, 46, 38], PANTS, 'wool', far)
        if not far: line(c, [(hip[0] + 8, hip[1] + 30), (kn[0] + 8, kn[1]), (an[0] + 6, an[1] - 14)], 2, lt(PANTS, .25), .5)
        boot(c, (an[0], an[1] + 2), 0, far)
    def arm(sh, hd, far, g, sd):
        if arm_fn: return arm_fn(c, sh, far)
        el, hn = bend(sh, hd, 112, 104, sd); ax, ay = hn[0] - el[0], hn[1] - el[1]; d = math.hypot(ax, ay) or 1; ux, uy = ax / d, ay / d
        cu = (hn[0] - ux * 20, hn[1] - uy * 20); cuf = (hn[0] - ux * 36, hn[1] - uy * 36)
        limb(c, cuf, ((cuf[0] + cu[0]) / 2, (cuf[1] + cu[1]) / 2), (cu[0] + ux * 3, cu[1] + uy * 3), [37, 38, 36], SHIRT, 'linen', far, False, 3.4)
        if not pole: fist(c, hn, g[0], far, g[1])
        grips.append((hn, g, far))
        limb(c, sh, el, cuf, [52, 53, 48, 44, 43], COAT, 'tweed', far, cap=.8)
        q = (-uy, ux)
        for k in (14, 24): # cuff buttons
            b = (cuf[0] - ux * k + q[0] * 12, cuf[1] - uy * k + q[1] * 12); shape(c, lambda c: ell(c, *b, 3.4, 3.4), dk(BRASS, .7 if far else 1), lw=1.8)
        line(c, [(cuf[0] - ux * 5 + q[0] * 19, cuf[1] - uy * 5 + q[1] * 19), (cuf[0] - ux * 5 - q[0] * 19, cuf[1] - uy * 5 - q[1] * 19)], 2, a=.5)
    grips = []
    if not far_front: arm(fsh, hands[1], True, grip[1], elbows[1])
    if leg_fn: leg_fn(c, pel)
    else: leg((pel[0] + 20, pel[1] + 8), FT[1], True); leg((pel[0] - 18, pel[1] + 8), FT[0], False)
    # torso in its own frame
    c.save(); c.translate(*pel); c.rotate(th); c.scale(sq, 1)
    shape(c, lambda c: smooth(c, [(18, -250), (-12, -250), (-14, -214), (22, -214)]), dk(SKIN, .84), lw=3.4)
    # coat back panel, waistcoat, shirt, then the open coat fronts
    shape(c, lambda c: smooth(c, T([(-30, -229), (-52, -212), (-62, -186), (-62, -120), (-56, -40), (-66, 40), (-62, 74), (0, 80), (60, 70), (58, 30), (50, -40), (58, -130), (61, -188), (52, -212), (34, -228)])), dk(COAT, .62), 'tweed', 1, .8, lw=4)
    shape(c, lambda c: smooth(c, T([(-14, -232), (34, -232), (44, -150), (44, -60), (38, 2), (16, 20), (-16, 8), (-26, -60), (-24, -150)], 1.5)), VEST, 'wool', 1, lw=3.6, shade=(10, 0, 50, 0, .35))
    c.save(); c.translate(twist * 8, 0)
    shape(c, lambda c: poly(c, [(-8, -232), (32, -232), (18, -176)]), SHIRT, 'linen', lw=3)
    taper(c, [(18, -176), (17, -80), (12, 14)], 3.6)
    for i in range(5):
        by = -160 + i * 36; shape(c, lambda c: ell(c, 20 - i * .8, by, 4.6, 4.6), BRASS, lw=2.2); ell(c, 18.6 - i * .8, by - 1.5, 1.4, 1.4); c.set_source_rgba(1, 1, .9, .9); c.fill()
    for py in (-96, -40): taper(c, [(26, py), (34, py - 2), (43, py + 1)], 3.4, a=.8)
    ch = sample([(19, -88), (28, -70), (38, -94)], 13)
    for q in ch: c.new_path(); ell(c, *q, 2.7, 2.1); c.set_source_rgba(*BRASS); c.fill_preserve(); c.set_source_rgba(*INK, .8); c.set_line_width(1.1); c.stroke()
    c.restore()
    far_f = T([(34, -230), (54, -213), (64, -184), (64, -130), (55, -40), (64, 34), (66, 72), (46, 78), (40, 20), (40, -60), (42, -150)], fl=flap[1])
    shape(c, lambda c: smooth(c, far_f), dk(COAT, .86), 'tweed', 1, .8, lw=4, shade=(38, 0, 70, 0, .35))
    near_f = T([(-16, -232), (-42, -220), (-62, -200), (-68, -168), (-65, -110), (-58, -44), (-72, 30), (-74, 78), (-40, 88), (-6, 84), (-8, 20), (-14, -50), (-8, -120), (-2, -170)], fl=flap[0])
    shape(c, lambda c: smooth(c, near_f), COAT, 'tweed', 1, .8, lw=4.2, shade=(-40, 0, 6, 0, .22), light=(-36, 0, -74, 0, .30))
    shape(c, lambda c: smooth(c, T([(-16, -232), (-34, -214), (-30, -168), (-4, -118), (2, -168), (0, -210)])), lt(COAT, .07), 'tweed', 1, .8, lw=3.2)
    line(c, [(-31, -180), (-16, -184)], 2.4, a=.8)
    shape(c, lambda c: smooth(c, T([(-58, -4), (-20, -2), (-20, 12), (-58, 10)], fl=flap[0])), lt(COAT, .05), 'tweed', 1, .8, lw=3)
    line(c, T([(-56, 10), (-58, 44), (-24, 48), (-21, 12)], fl=flap[0]), 2.2, a=.55)
    taper(c, [(-52, -60), (-34, -52), (-18, -58)], 4, a=.5); taper(c, [(-56, -46), (-40, -36), (-22, -40)], 3.4, a=.4); taper(c, T([(-50, 50), (-48, 70), (-50, 84)], fl=flap[0]), 3.6, a=.45)
    line(c, T([(-68, 70), (-40, 79), (-8, 76)], fl=flap[0]), 1.8, lt(COAT, .35), .5)
    # neckerchief
    c.save(); c.translate(twist * 5, 0)
    shape(c, lambda c: smooth(c, [(-26, -236), (6, -222), (38, -238), (42, -222), (22, -204), (4, -200), (-20, -208), (-32, -222)]), SCARF, 'linen', 1.3, lw=3.8, shade=(0, -226, 0, -200, .35))
    for a, b in (((-24, -226), (4, -210)), ((-10, -232), (10, -212)), ((36, -230), (18, -210))): taper(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 3), b], 3, a=.5)
    shape(c, lambda c: smooth(c, [(12, -206), (2, -178), (-6, -158), (10, -162), (20, -184)]), dk(SCARF, .92), 'linen', 1.3, lw=3.2)
    shape(c, lambda c: smooth(c, [(18, -206), (28, -182), (40, -166), (38, -184), (28, -206)]), dk(SCARF, .82), 'linen', 1.3, lw=3.2)
    shape(c, lambda c: smooth(c, [(6, -216), (24, -218), (27, -204), (18, -196), (6, -200)]), lt(SCARF, .06), lw=3.2)
    for q in ((-14, -218), (-2, -212), (26, -222), (34, -228), (-22, -226), (7, -176), (31, -184)): ell(c, *q, 1.8, 1.8); c.set_source_rgba(1, .95, .85, .85); c.fill()
    c.restore(); c.restore()
    hp = up((10 + twist * 4) * sq, 286); head(c, (hp[0] + math.sin(head_rot) * 20, hp[1]), head_rot, **face)
    if props: props(c)
    if far_front: arm(fsh, hands[1], True, grip[1], elbows[1])
    arm(nsh, hands[0], False, grip[0], elbows[0])
    if pole: pole(c); [fist(c, hn, g[0], far, g[1]) for hn, g, far in grips]
    if over: over(c)
    c.restore()
