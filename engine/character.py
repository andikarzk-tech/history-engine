"""Rigged 2D host character (front + profile views). Pure cairo, CPU only."""
import math, random
import numpy as np
import cairocffi as cairo

W, H = 720, 1280
GROUND = 1110
CS = 0.6

def clamp(x, a, b): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def ease(t):
    t = clamp(t, 0, 1); return t * t * (3 - 2 * t)
def window(t, a, b, fade=0.25):  # 0..1 weight active in [a,b]
    return ease((t - a) / fade) * (1 - ease((t - b) / fade))
def hexc(h, a=1.0):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)) + (a,)

class Spring:
    """Critically-damped-ish spring => follow-through and overshoot (natural motion)."""
    def __init__(s, v, w=16.0, z=0.72): s.x = np.array(v, float); s.v = np.zeros_like(s.x); s.w = w; s.z = z
    def step(s, tgt, dt):
        tgt = np.array(tgt, float)
        for _ in range(2):
            h = dt / 2; a = s.w * s.w * (tgt - s.x) - 2 * s.z * s.w * s.v
            s.v += a * h; s.x += s.v * h
        return s.x

def ik(sx, sy, tx, ty, l1, l2, pref):
    dx, dy = tx - sx, ty - sy; d = clamp(math.hypot(dx, dy), abs(l1 - l2) + 1, l1 + l2 - 0.5)
    a = math.atan2(dy, dx); b = math.acos(clamp((l1*l1 + d*d - l2*l2) / (2*l1*d), -1, 1))
    best = None
    for sgn in (1, -1):
        ex, ey = sx + l1*math.cos(a + sgn*b), sy + l1*math.sin(a + sgn*b)
        sc = pref(ex, ey)
        if best is None or sc > best[0]: best = (sc, ex, ey)
    hx, hy = sx + d*math.cos(a), sy + d*math.sin(a)
    return (best[1], best[2]), (hx, hy)


OPEN = {"X": 0, "A": 0.05, "B": 0.25, "C": 0.55, "D": 0.9, "E": 0.55, "F": 0.35, "G": 0.2, "H": 0.45}

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()

# ---------------- character drawing ----------------
OUT = hexc('#1c1717'); SKIN = hexc('#f1c29c'); COAT = hexc('#6a4636'); PANTS = hexc('#383c48')
BOOT = hexc('#231c19'); CAP = hexc('#4a505c'); SCARF = hexc('#c0392b')

def limb(c, pts, width, col):
    for wdt, cl in ((width + 10, OUT), (width, col)):
        c.set_source_rgba(*cl); c.set_line_width(wdt); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.stroke()

def fill_out(c, col, lw=5):
    c.set_source_rgba(*col); c.fill_preserve(); c.set_source_rgba(*OUT); c.set_line_width(lw); c.stroke()

def draw_mouth(c, shape, x, y, k=1.0):
    o = OPEN[shape]
    c.save(); c.translate(x, y)
    if shape in ("X", "A"):
        c.set_source_rgba(*OUT); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-16, 0); c.curve_to(-6, 6, 6, 6, 16, 0); c.stroke()
    else:
        w = {"F": 11, "E": 16}.get(shape, 21) * k; h = 6 + 26 * o
        c.save(); c.scale(w, h / 2); c.arc(0, 0.6, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*hexc('#4a1a1e')); c.fill_preserve(); c.set_source_rgba(*OUT); c.set_line_width(4); c.stroke()
        if shape in ("B", "C", "D", "G"):
            c.set_source_rgba(1, 1, 1, 1); c.rectangle(-w * 0.7, -h / 2 + 3, w * 1.4, min(7, h * 0.35)); c.fill()
        if o > 0.4:
            c.set_source_rgba(*hexc('#d0566a')); c.save(); c.scale(w * 0.55, h * 0.22); c.arc(0, 1.4, 1, 0, 7); c.restore(); c.fill()
    c.restore()

def draw_head(c, hx, hy, rot, P):
    look = P["look"]; fx = 13 * look  # feature shift for profile-ish turn
    c.save(); c.translate(hx, hy); c.rotate(rot)
    # ear (back)
    c.save(); c.translate(-62 + 22 * look, 8); c.scale(1, 1.3); c.arc(0, 0, 15, 0, 7); c.restore(); fill_out(c, SKIN)
    c.save(); c.scale(78, 86); c.arc(0, 0, 1, 0, 7); c.restore(); fill_out(c, SKIN, 6)
    # cheeks
    c.set_source_rgba(0.95, 0.45, 0.4, 0.28); c.arc(-34 + fx, 26, 15, 0, 7); c.fill(); c.arc(34 + fx, 26, 15, 0, 7); c.fill()
    # eyes
    bl = P["blink"]; sur = P["surprise"]
    for ex in (-26 + fx * 1.1, 26 + fx * 1.1):
        eh = (15 + 4 * sur) * (1 - bl) + 1.5
        c.save(); c.translate(ex, -8); c.scale(12 + 2 * sur, eh); c.arc(0, 0, 1, 0, 7); c.restore()
        c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(*OUT); c.set_line_width(4); c.stroke()
        if bl < 0.6:
            c.set_source_rgba(*OUT); c.arc(ex + P["gx"] * 5, -8 + P["gy"] * 5, 6.5 * (1 - bl), 0, 7); c.fill()
            c.set_source_rgba(1, 1, 1, 0.9); c.arc(ex + P["gx"] * 5 + 2.5, -11 + P["gy"] * 5, 2, 0, 7); c.fill()
        # brows
        by = -36 - 10 * sur - 4 * P["brow"]
        c.set_source_rgba(*hexc('#3a2a22')); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        tilt = (-1 if ex < fx else 1) * 3 * P["brow"]
        c.move_to(ex - 13, by + tilt); c.line_to(ex + 13, by - tilt); c.stroke()
    # nose
    c.save(); c.translate(fx * 1.6, 14); c.scale(13, 11); c.arc(0, 0, 1, 0, 7); c.restore(); fill_out(c, hexc('#e8a985'), 4)
    # mouth + moustache
    draw_mouth(c, P["mouth"], fx * 1.4, 50)
    c.set_source_rgba(*hexc('#5b3a2a'))
    c.move_to(fx * 1.4, 30); c.curve_to(fx * 1.4 - 16, 24, fx * 1.4 - 34, 30, fx * 1.4 - 40, 42)
    c.curve_to(fx * 1.4 - 24, 40, fx * 1.4 - 10, 40, fx * 1.4, 36)
    c.curve_to(fx * 1.4 + 10, 40, fx * 1.4 + 24, 40, fx * 1.4 + 40, 42)
    c.curve_to(fx * 1.4 + 34, 30, fx * 1.4 + 16, 24, fx * 1.4, 30); c.fill()
    # flat cap
    c.move_to(-80, -30); c.curve_to(-82, -100, 70, -112, 84, -40); c.curve_to(40, -52, -40, -52, -80, -30); c.close_path()
    fill_out(c, CAP, 6)
    c.save(); c.translate(52 + 28 * look, -40); c.rotate(0.12 + 0.1 * look); c.scale(52, 14); c.arc(0, 0, 1, 0, 7); c.restore(); fill_out(c, hexc('#3c414c'), 5)
    c.restore()

def dark(col, k=0.78): return (col[0] * k, col[1] * k, col[2] * k, col[3])

def draw_head_side(c, hx, hy, rot, P):
    """Profile head facing +x (mirrored by caller for left)."""
    c.save(); c.translate(hx, hy); c.rotate(rot)
    c.set_source_rgba(*hexc('#4a3226')); c.save(); c.translate(-50, 8); c.scale(30, 46); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill()
    c.save(); c.scale(76, 86); c.arc(0, 0, 1, 0, 7); c.restore(); fill_out(c, SKIN, 6)
    c.set_source_rgba(*hexc('#4a3226')); c.save(); c.translate(-46, 0); c.scale(24, 40); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill()
    c.save(); c.translate(-8, 8); c.scale(14, 19); c.arc(0, 0, 1, 0, 7); c.restore(); fill_out(c, SKIN, 4)
    c.set_source_rgba(0.95, 0.45, 0.4, 0.28); c.arc(36, 28, 15, 0, 7); c.fill()
    bl = P["blink"]; sur = P["surprise"]; ex = 40
    eh = (15 + 4 * sur) * (1 - bl) + 1.5
    c.save(); c.translate(ex, -8); c.scale(10 + 2 * sur, eh); c.arc(0, 0, 1, 0, 7); c.restore()
    c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(*OUT); c.set_line_width(4); c.stroke()
    if bl < 0.6:
        c.set_source_rgba(*OUT); c.arc(ex + 3.5, -8 + P["gy"] * 5, 6 * (1 - bl), 0, 7); c.fill()
        c.set_source_rgba(1, 1, 1, 0.9); c.arc(ex + 5.5, -11 + P["gy"] * 5, 2, 0, 7); c.fill()
    by = -36 - 10 * sur - 4 * P["brow"]
    c.set_source_rgba(*hexc('#3a2a22')); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(ex - 12, by - 1); c.line_to(ex + 13, by + 2); c.stroke()
    draw_mouth(c, P["mouth"], 52, 52, 0.7)
    c.set_source_rgba(*hexc('#5b3a2a'))  # moustache, one side
    c.move_to(76, 30); c.curve_to(64, 24, 46, 28, 34, 44); c.curve_to(50, 42, 64, 40, 78, 38); c.close_path(); c.fill()
    c.save(); c.translate(80, 14); c.scale(15, 12); c.arc(0, 0, 1, 0, 7); c.restore(); fill_out(c, hexc('#e8a985'), 4)
    c.move_to(-80, -24); c.curve_to(-84, -104, 66, -116, 82, -42); c.curve_to(40, -54, -40, -50, -80, -24); c.close_path(); fill_out(c, CAP, 6)
    c.save(); c.translate(86, -42); c.rotate(0.18); c.scale(44, 12); c.arc(0, 0, 1, 0, 7); c.restore(); fill_out(c, hexc('#3c414c'), 5)
    c.restore()

def head_point(head, rot, px, py):
    cr, sr = math.cos(rot), math.sin(rot); return (head[0] + px * cr - py * sr, head[1] + px * sr + py * cr)

def draw_character(c, P):
    x, y = P["x"], P["y"]; side = P["side"]
    c.save(); c.translate(x, y); c.scale(P["face"] * P["squash"] * CS, CS)
    pel = (0, -P["hip_h"]); th = P["tilt"]
    u = (math.sin(th), -math.cos(th)); r = (math.cos(th), math.sin(th))
    sh_up = 150 + P["breath"] * 3 + P["shrug"] * 14
    shc = (pel[0] + u[0] * sh_up, pel[1] + u[1] * sh_up)
    sw = 6 if side else 50; hw = 4 if side else 24
    shR = (shc[0] + r[0] * sw, shc[1] + r[1] * sw); shL = (shc[0] - r[0] * sw, shc[1] - r[1] * sw)
    hipR = (pel[0] + r[0] * hw, pel[1] + r[1] * hw); hipL = (pel[0] - r[0] * hw, pel[1] - r[1] * hw)

    def leg(hip, ft, far):
        kn, an = ik(*hip, *ft, 104, 104, lambda ex, ey: ex)
        limb(c, [hip, kn, an], 34, dark(PANTS) if far else PANTS)
        c.save(); c.translate(an[0] + 16, an[1] + 2); c.scale(32 if side else 30, 15); c.arc(0, 0, 1, 0, 7); c.restore()
        fill_out(c, dark(BOOT) if far else BOOT)

    def arm(sh, tgt, side_sign, far=False):
        if side: pref = lambda ex, ey: -0.5 * (ex - sh[0]) + (ey - sh[1])   # elbow back & down
        else: pref = lambda ex, ey: (ex - sh[0]) * side_sign + 0.3 * (ey - sh[1])
        el, hd = ik(*sh, *tgt, 86, 82, pref)
        limb(c, [sh, el, hd], 30, dark(COAT) if far else COAT)
        c.arc(hd[0], hd[1], 17, 0, 7); fill_out(c, dark(SKIN, 0.88) if far else SKIN, 5)

    def torso():
        c.save(); c.translate(*pel); c.rotate(th); c.scale(1, 1 + P["breath"] * 0.012)
        if side:
            c.move_to(-30, -sh_up + 6); c.curve_to(-44, -sh_up + 40, -48, -60, -50, 22)
            c.line_to(46, 22); c.curve_to(48, -60, 46, -sh_up + 50, 32, -sh_up + 6); c.close_path(); fill_out(c, COAT, 6)
            for by in (-110, -70, -30): c.set_source_rgba(*hexc('#d4b15a')); c.arc(34, by, 5, 0, 7); c.fill()
            c.move_to(-30, -sh_up + 8); c.curve_to(-10, -sh_up + 28, 20, -sh_up + 28, 36, -sh_up + 6)
            c.line_to(30, -sh_up - 8); c.line_to(-28, -sh_up - 8); c.close_path(); fill_out(c, SCARF, 5)
            c.move_to(-26, -sh_up + 12); c.line_to(-46, -sh_up + 64 + 6 * math.sin(P["phase"] * 2)); c.line_to(-30, -sh_up + 66); c.close_path(); fill_out(c, SCARF, 4)
        else:
            c.move_to(-46, -sh_up + 4); c.curve_to(-60, -sh_up + 40, -64, -60, -62, 22)
            c.line_to(62, 22); c.curve_to(64, -60, 60, -sh_up + 40, 46, -sh_up + 4); c.close_path(); fill_out(c, COAT, 6)
            c.set_source_rgba(*OUT); c.set_line_width(4); c.move_to(4, -sh_up + 20); c.line_to(4, 20); c.stroke()
            for by in (-110, -70, -30): c.set_source_rgba(*hexc('#d4b15a')); c.arc(16, by, 5, 0, 7); c.fill()
            c.move_to(-40, -sh_up + 6); c.curve_to(-20, -sh_up + 30, 20, -sh_up + 30, 40, -sh_up + 6)
            c.line_to(36, -sh_up - 8); c.line_to(-36, -sh_up - 8); c.close_path(); fill_out(c, SCARF, 5)
            c.move_to(18, -sh_up + 18); c.line_to(34, -sh_up + 70); c.line_to(16, -sh_up + 66); c.close_path(); fill_out(c, SCARF, 4)
        c.restore()

    neck = (shc[0] + u[0] * 10, shc[1] + u[1] * 10)
    hr = th * 0.6 + P["head_rot"]; hu = (math.sin(hr), -math.cos(hr))
    head = (neck[0] + hu[0] * 78 + (6 if side else 0), neck[1] + hu[1] * 78)
    hdR_t = P["handR"]; tdx, tdy = math.cos(P["tube_ang"]), math.sin(P["tube_ang"])
    def tube():
        if not P.get('tube'):
            P['tip'] = hdR_t; return
        a = (hdR_t[0] - tdx * P["tube_back"], hdR_t[1] - tdy * P["tube_back"])
        b = (hdR_t[0] + tdx * P["tube_front"], hdR_t[1] + tdy * P["tube_front"])
        limb(c, [a, b], 11, hexc('#9c7a4c')); P["tip"] = b

    if side:  # far side first, darker; near arm holds the tube
        arm(shL, P["handL"], -1, far=True)
        leg(hipR, P["footR"], True); leg(hipL, P["footL"], False)
        torso(); draw_head_side(c, head[0], head[1], hr, P)
        tube(); arm(shR, P["handR"], 1)
        mouth_local = head_point(head, hr, 52, 52)
    else:
        leg(hipL, P["footL"], False); leg(hipR, P["footR"], False)
        arm(shL, P["handL"], -1)
        torso(); draw_head(c, head[0], head[1], hr, P)
        tube(); arm(shR, P["handR"], 1)
        mouth_local = head_point(head, hr, 0, 50)
    c.restore()
    k = P["face"] * P["squash"] * CS
    tip = P["tip"]; P["tip_w"] = (x + tip[0] * k, y + tip[1] * CS)
    P["mouth_w"] = (x + mouth_local[0] * k, y + mouth_local[1] * CS)
    P["mouth_local"] = mouth_local


