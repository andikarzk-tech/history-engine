"""Set 1: Victorian street before sunrise. The upper window is a real prop: it is what the pole taps, and the sleeper sits behind it."""
from host import *
from random import Random
GY = 1600                              # where the host stands

def house_far(c, x, w, top, base, col, seed, lit=()):
    shape(c, lambda c: c.rectangle(x, top, w, base - top), col, 'stone', 1, lw=3, ink=(.18, .14, .2), shade=(x, 0, x + w, 0, .3))
    shape(c, lambda c: poly(c, [(x - 8, top), (x + w * .12, top - 54), (x + w * .88, top - 54), (x + w + 8, top)]), dk(col, .55), 'wool', 1, lw=3, ink=(.18, .14, .2))
    for i in range(3): line(c, [(x + 4, top - 12 - i * 14), (x + w - 4, top - 12 - i * 14)], 1.4, a=.35)
    chx = x + w * .62; shape(c, lambda c: c.rectangle(chx, top - 104, w * .2, 66), dk(col, .8), 'stone', lw=3, ink=(.18, .14, .2))
    for k in (0, 1): shape(c, lambda c: c.rectangle(chx + w * .02 + k * w * .1, top - 124, w * .06, 22), hx('#8f5039'), lw=2)
    n = 0
    for r in range(3):
        for q in range(2):
            wx, wy = x + w * (.16 + q * .42), top + 34 + r * (base - top) * .29; ww, wh = w * .25, (base - top) * .17; on = n in lit; n += 1
            shape(c, lambda c: c.rectangle(wx, wy, ww, wh), hx('#f3b65a') if on else hx('#2c3350'), lw=4, ink=(.62, .56, .5), shade=None if on else (wx, wy, wx, wy + wh, .5))
            line(c, [(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 2.4, (.62, .56, .5)); line(c, [(wx, wy + wh / 2), (wx + ww, wy + wh / 2)], 2.4, (.62, .56, .5))
            if on: glow(c, wx + ww / 2, wy + wh / 2, ww * 1.8, (1, .68, .3), .35)

def sash_window(c, x, y, w, h, sleeper=True):
    st = hx('#cdbf9f')
    # stone surround with keystones
    shape(c, lambda c: c.rectangle(x - 34, y - 34, w + 68, h + 48), st, 'stone', 1.2, lw=4, shade=(x, y, x + w + 34, y + h, .25), light=(x + 40, y + 40, x - 34, y - 34, .25))
    for i in range(6):
        for sx in (x - 34, x + w): line(c, [(sx + 2, y - 10 + i * h / 6), (sx + 32, y - 10 + i * h / 6)], 2, a=.5, straight=True)
    shape(c, lambda c: poly(c, [(x + w / 2 - 30, y - 62), (x + w / 2 + 30, y - 62), (x + w / 2 + 20, y - 2), (x + w / 2 - 20, y - 2)]), lt(st, .1), 'stone', 1, lw=3.6, shade=(x, y - 40, x, y, .3))
    # room behind the glass
    c.save(); c.rectangle(x, y, w, h); c.clip()
    c.set_source(rad(x + w * .78, y + h * .74, w * 1.3, (0, hx('#ffd98a')), (.4, hx('#d98b3f')), (1, hx('#5a2c28')))); c.paint()
    for i in range(7): c.rectangle(x + i * w / 6.5, y, w / 13, h); c.set_source_rgba(.45, .16, .12, .16); c.fill()
    for i in range(7):
        for j in range(9): ell(c, x + i * w / 6.5 + w / 9, y + j * h / 8.5 + (i % 2) * 14, 3.4, 5); c.set_source_rgba(.5, .2, .14, .25); c.fill()
    # bed head, candle
    shape(c, lambda c: (rr(c, x + w * .02, y + h * .50, w * .30, h * .6, 16)), hx('#6a3f26'), 'woodv', 1, lw=3.6)
    cx, cy = x + w * .84, y + h * .80
    shape(c, lambda c: c.rectangle(cx - 30, cy + 34, 70, 80), hx('#5d3823'), 'wood', lw=3); shape(c, lambda c: ell(c, cx, cy + 34, 22, 6), BRASS, lw=2.6)
    shape(c, lambda c: c.rectangle(cx - 7, cy - 4, 14, 38), hx('#f6ecd0'), lw=2.6); shape(c, lambda c: smooth(c, [(cx, cy - 34), (cx + 8, cy - 14), (cx, cy - 4), (cx - 8, cy - 14)]), hx('#ffcf4f'), lw=2, ink=(.8, .35, .1))
    if sleeper:                        # woken up: nightcap, one eye open, hand on the cheek
        px, py = x + w * .44, y + h * .56
        shape(c, lambda c: smooth(c, [(px - 74, py + 180), (px - 64, py + 76), (px - 20, py + 52), (px + 24, py + 52), (px + 62, py + 76), (px + 72, py + 180)]), hx('#e9e1cf'), 'linen', 1.3, lw=4, shade=(px, 0, px - 70, 0, .4))
        for i in range(-3, 4): taper(c, [(px + i * 18, py + 66 + abs(i) * 4), (px + i * 20, py + 120), (px + i * 22, py + 180)], 2.6, a=.35)
        shape(c, lambda c: smooth(c, [(px - 30, py + 52), (px, py + 64), (px + 30, py + 52), (px + 22, py + 74), (px, py + 80), (px - 22, py + 74)]), hx('#f6f0e2'), 'linen', lw=3)
        shape(c, lambda c: smooth(c, [(px - 38, py - 20), (px + 36, py - 22), (px + 42, py + 14), (px + 28, py + 50), (px, py + 60), (px - 28, py + 50), (px - 43, py + 14)]), mix(SKIN, (1, .8, .6), .3), lw=3.8, shade=(px, 0, px - 44, 0, .42))
        for ex, op in ((-15, .0), (17, .55)):
            if op: shape(c, lambda c: ell(c, px + ex, py + 8, 9, 7), (1, 1, 1, 1), lw=2.4); ell(c, px + ex - 3, py + 10, 3.6, 4); c.set_source_rgba(.1, .05, .05, 1); c.fill()
            line(c, [(px + ex - 11, py + 7), (px + ex, py + (3 if op else 12)), (px + ex + 11, py + 7)], 3.6); taper(c, [(px + ex - 12, py - 10 - op * 12), (px + ex, py - 15 - op * 12), (px + ex + 12, py - 9 - op * 8)], 5.5, hx('#8a8076'))
            line(c, [(px + ex - 8, py + 19), (px + ex, py + 22), (px + ex + 8, py + 19)], 2, a=.45)
        shape(c, lambda c: smooth(c, [(px - 7, py + 12), (px + 2, py + 8), (px + 9, py + 22), (px, py + 28), (px - 10, py + 24)]), mix(SKIN, (.9, .4, .3), .35), lw=2.8)
        shape(c, lambda c: ell(c, px + 2, py + 40, 9, 7), hx('#5a1a1c'), lw=2.6)
        shape(c, lambda c: smooth(c, [(px - 46, py - 14), (px - 34, py - 54), (px + 2, py - 78), (px + 44, py - 66), (px + 74, py - 24), (px + 82, py + 8), (px + 66, py - 6), (px + 46, py - 34), (px + 42, py - 14)]), hx('#dfe3ea'), 'linen', 1.2, lw=3.8, shade=(px, 0, px - 50, 0, .35))
        for i in range(4): taper(c, [(px - 40 + i * 24, py - 20), (px - 26 + i * 22, py - 50), (px + 6 + i * 16, py - 72 + i * 8)], 4, hx('#7d93b8'), .7)
        shape(c, lambda c: rr(c, px - 50, py - 26, 98, 17, 8), hx('#f3f3ee'), 'linen', 1, lw=3.2); shape(c, lambda c: ell(c, px + 82, py + 16, 13, 13), hx('#f3f3ee'), 'wool', lw=3)
    # lace curtain and heavy curtain
    for sd in (1, -1):
        X = lambda u: (x + u * w) if sd > 0 else (x + w - u * w)
        shape(c, lambda c: smooth(c, [(X(-.05), y - 10), (X(.30), y - 10), (X(.24), y + h * .34), (X(.13), y + h * .62), (X(.17), y + h + 10), (X(-.05), y + h + 10)]), hx('#8e2f2f'), 'wool', 1.2, lw=3.6, shade=(X(.02), 0, X(.26), 0, .35))
        for k in (.05, .12, .19): taper(c, [(X(k), y), (X(k * .9), y + h * .4), (X(k * .55), y + h * .62)], 4, a=.4)
        shape(c, lambda c: rr(c, min(X(-.02), X(.15)), y + h * .60, abs(X(.17) - X(0)), 12, 5), BRASS, lw=2.6)
    c.set_source(lin(x, y, x + w, y + h, (0, (.75, .85, 1, .30)), (.20, (.75, .85, 1, .02)), (.24, (.9, .95, 1, .20)), (.30, (.9, .95, 1, .0)), (1, (.6, .7, 1, .03)))); c.paint(); c.restore()
    fr = hx('#efe4c9')                 # sash bars
    for r in ((x - 4, y - 4, 16, h + 8), (x + w - 12, y - 4, 16, h + 8), (x - 4, y - 4, w + 8, 16), (x - 4, y + h - 10, w + 8, 16), (x - 4, y + h * .30, w + 8, 15), (x + w / 2 - 5, y, 10, h * .30)):
        shape(c, lambda c: c.rectangle(*r), fr, 'woodv', .7, lw=3, shade=(r[0], r[1], r[0] + r[2], r[1] + r[3], .22))
    shape(c, lambda c: poly(c, [(x - 48, y + h + 12), (x + w + 48, y + h + 12), (x + w + 40, y + h + 42), (x - 40, y + h + 42)]), lt(st, .12), 'stone', 1.1, lw=4, shade=(x, y + h + 16, x, y + h + 44, .4))
    soft_shadow(c, x + w / 2, y + h + 56, w * .66, 16, .6)

def lamp(c, x, y0, y):
    I = hx('#2a2f35'); pol = lambda r: shape(c, lambda c: c.rectangle(x - r[0], r[1], 2 * r[0], r[2] - r[1]), I, 'stone', .8, lw=3.4, light=(x, 0, x - r[0], 0, .35))
    for r in ((9, y0 + 90, y), (15, y - 190, y - 20), (24, y - 40, y), (14, y0 + 130, y0 + 146), (17, y - 206, y - 190), (20, y - 110, y - 96)): pol(r)
    line(c, [(x - 58, y0 + 158), (x + 58, y0 + 158)], 7, I); [shape(c, lambda c: ell(c, x + k * 60, y0 + 158, 7, 7), I, lw=2.6) for k in (-1, 1)]
    glow(c, x, y0 + 30, 420, (1, .70, .32), .60); glow(c, x, y0 + 30, 130, (1, .86, .55), .8)
    g = lambda c: poly(c, [(x - 40, y0 - 22), (x + 40, y0 - 22), (x + 25, y0 + 84), (x - 25, y0 + 84)])
    c.new_path(); g(c); c.set_source(rad(x, y0 + 36, 84, (0, (1, .98, .80, 1)), (.45, (1, .84, .46, .9)), (1, (.95, .62, .28, .55)))); c.fill(); g(c); c.set_source_rgba(*I); c.set_line_width(6); c.stroke()
    shape(c, lambda c: smooth(c, [(x, y0 + 4), (x + 13, y0 + 34), (x, y0 + 56), (x - 13, y0 + 34)]), (1, 1, .9, 1), lw=2.4, ink=(1, .7, .2)); line(c, [(x, y0 + 56), (x, y0 + 84)], 6, I); line(c, [(x, y0 - 22), (x, y0 + 2)], 3, I)
    shape(c, lambda c: smooth(c, [(x - 52, y0 - 20), (x - 26, y0 - 52), (x, y0 - 62), (x + 26, y0 - 52), (x + 52, y0 - 20)]), I, 'stone', .8, lw=3.6, light=(x, 0, x - 52, 0, .25)); shape(c, lambda c: ell(c, x, y0 - 70, 8, 11), I, lw=3)

def door(c, x, y, w, h):
    st = hx('#c7b998')
    shape(c, lambda c: c.rectangle(x - 36, y - 110, w + 72, h + 110), st, 'stone', 1.2, lw=4, shade=(x, 0, x + w + 36, 0, .3))
    shape(c, lambda c: (c.new_sub_path(), c.arc(x + w / 2, y - 8, w / 2, math.pi, 0), c.close_path()), hx('#e0a14e'), lw=5, ink=(.25, .2, .17), shade=(x, y, x + w, y - 90, .35))
    for a in range(1, 6): an = math.pi + a * math.pi / 6; line(c, [(x + w / 2, y - 8), (x + w / 2 + math.cos(an) * w / 2, y - 8 + math.sin(an) * w / 2)], 4.5, hx('#3a2f29'))
    G = hx('#234a40'); shape(c, lambda c: c.rectangle(x, y, w, h), G, 'woodv', 1, lw=5, shade=(x, 0, x + w, 0, .4), light=(x + 40, 0, x, 0, .14))
    for px, py, pw, ph in ((.11, .05, .34, .36), (.55, .05, .34, .36), (.11, .50, .34, .42), (.55, .50, .34, .42)):
        r = (x + px * w, y + py * h, pw * w, ph * h); shape(c, lambda c: c.rectangle(*r), dk(G, .85), 'woodv', .8, lw=3.2, light=(r[0], r[1] + r[3] * .6, r[0] + r[2] * .3, r[1] + r[3], .18), shade=(r[0], r[1] + r[3] * .4, r[0], r[1], .5)); i = 11; shape(c, lambda c: c.rectangle(r[0] + i, r[1] + i, r[2] - 2 * i, r[3] - 2 * i), lt(G, .07), 'woodv', .8, lw=2.2)
    kx, ky = x + w / 2, y + h * .27; shape(c, lambda c: ell(c, kx, ky, 15, 15), BRASS, lw=3); c.new_path(); ell(c, kx, ky + 22, 13, 17); c.set_source_rgba(*BRASS); c.set_line_width(7); c.stroke(); ell(c, kx, ky + 22, 17, 21); c.set_source_rgba(*INK); c.set_line_width(2); c.stroke()
    shape(c, lambda c: ell(c, x + w - 20, y + h * .48, 10, 10), BRASS, lw=3); shape(c, lambda c: rr(c, x + w * .30, y + h * .445, w * .40, 17, 4), BRASS, lw=3); line(c, [(x + w * .35, y + h * .457), (x + w * .65, y + h * .457)], 3, a=.8)
    for i, (dy, gw) in enumerate(((0, 26), (30, 52))): shape(c, lambda c: c.rectangle(x - 20 - gw, y + h + dy, w + 40 + 2 * gw, 32), lt(st, .08), 'stone', 1.2, lw=4, shade=(0, y + h + dy + 8, 0, y + h + dy + 34, .5))

def cat(c, x, y, s=1):
    c.save(); c.translate(x, y); c.scale(s, s); K = hx('#3b3438')
    shape(c, lambda c: smooth(c, [(30, -6), (58, -4), (76, -22), (72, -44), (64, -42), (64, -24), (50, -18), (28, -22)]), K, 'wool', lw=3)
    shape(c, lambda c: smooth(c, [(-26, 0), (-30, -34), (-16, -68), (8, -74), (28, -48), (38, -14), (34, 0)]), K, 'wool', lw=3.6, light=(0, 0, -36, 0, .2))
    shape(c, lambda c: poly(c, [(-34, -84), (-32, -112), (-16, -98), (0, -98), (14, -112), (18, -84), (10, -66), (-24, -66)]), K, 'wool', lw=3.6)
    for e in (-18, 4): shape(c, lambda c: ell(c, e, -84, 5.5, 6.5), hx('#e7c64a'), lw=1.8); ell(c, e, -84, 1.5, 5.5); c.set_source_rgba(0, 0, 0, 1); c.fill()
    shape(c, lambda c: ell(c, -7, -74, 3, 2.2), hx('#d98a86'), lw=1.4)
    for k in (-1, 1): [line(c, [(-7 + k * 7, -73 + j * 3), (-7 + k * 30, -77 + j * 7)], 1.2, (.9, .88, .85), .8) for j in range(3)]
    for p in (-16, 4): shape(c, lambda c: ell(c, p, -3, 11, 6), hx('#e8e2d8'), lw=2.6)
    c.restore()

def barrel(c, x, y, w, h):
    B = hx('#84552f'); P = [(x - w * .42, y - h), (x + w * .42, y - h), (x + w * .5, y - h * .5), (x + w * .42, y), (x - w * .42, y), (x - w * .5, y - h * .5)]
    def staves(c):
        for i in range(-3, 4): line(c, [(x + i * w * .12, y - h), (x + i * w * .145, y - h / 2), (x + i * w * .12, y)], 2.6, a=.7)
    shape(c, lambda c: smooth(c, P, k=.35), B, 'woodv', 1.2, lw=4.2, shade=(x, 0, x + w * .5, 0, .6), light=(x - w * .1, 0, x - w * .5, 0, .25), extra=staves)
    for t in (.10, .28, .72, .90):
        q = .43 + .065 * math.sin(math.pi * t); yy = y - h * t; shape(c, lambda c: smooth(c, [(x - w * q, yy - 8), (x, yy - 1), (x + w * q, yy - 8), (x + w * q, yy + 7), (x, yy + 14), (x - w * q, yy + 7)], k=.5), hx('#585c60'), 'stone', 1, lw=2.8, shade=(x, 0, x + w * .5, 0, .5))
        for k in (-.3, .05): ell(c, x + w * k, yy + 5, 3, 3); c.set_source_rgba(.15, .13, .13, 1); c.fill()
    shape(c, lambda c: ell(c, x, y - h, w * .42, 17), hx('#a9733f'), 'wood', 1.2, lw=4); shape(c, lambda c: ell(c, x, y - h + 1, w * .35, 12), dk(B, .55), 'wood', lw=2.4)

def scene(c, tap=1.0):
    rng = Random(2)
    # sky
    c.set_source(lin(0, 0, 0, 1150, (0, hx('#16203f')), (.42, hx('#3b4470')), (.72, hx('#a06f78')), (.90, hx('#e9a468')), (1, hx('#f6c889')))); c.paint()
    for _ in range(90): y = rng.random() * 600; ell(c, rng.random() * W, y, *(2 * [rng.uniform(.8, 2.4)])); c.set_source_rgba(1, 1, .9, rng.uniform(.3, .9) * (1 - y / 640)); c.fill()
    glow(c, 150, 170, 260, (.9, .92, 1), .40); c.new_path(); c.arc(150, 170, 46, .55, 4.95); c.curve_to(118, 142, 112, 196, 150 + 46 * math.cos(.55), 170 + 46 * math.sin(.55)); c.close_path(); c.set_source_rgba(.97, .94, .82, 1); c.fill()
    for mx, my, mr in ((118, 176, 6), (124, 196, 4), (121, 156, 3.4)): ell(c, mx, my, mr, mr); c.set_source_rgba(.75, .72, .62, .5); c.fill()
    for i in range(7):
        y = 560 + i * 62; x = rng.uniform(-60, 500); c.save(); c.translate(x, y); c.scale(260 + 40 * i, 20 + 5 * i); c.set_source(rad(0, 0, 1, (0, (1, .78, .62, .32)), (1, (1, .7, .6, 0)))); c.arc(0, 0, 1, 0, 7); c.fill(); c.restore()
    # skyline, mill chimney, dome
    far = hx('#5d5676'); c.new_path(); x = 0; c.move_to(0, 1300)
    while x < 620: h = rng.uniform(930, 1010); w = rng.uniform(40, 84); c.line_to(x, h); c.line_to(x + w / 2, h - 26); c.line_to(x + w, h); x += w
    c.line_to(x, 1300); c.set_source(lin(0, 900, 0, 1250, (0, far), (1, hx('#c98d78')))); c.fill()
    for mx, mt in ((92, 740), (330, 800)):
        shape(c, lambda c: poly(c, [(mx - 15, mt), (mx + 15, mt), (mx + 23, 1150), (mx - 23, 1150)]), hx('#564c69'), lw=2.5, ink=(.25, .2, .32)); shape(c, lambda c: c.rectangle(mx - 21, mt - 5, 42, 14), hx('#564c69'), lw=2.5, ink=(.25, .2, .32))
        for i in range(14): r = 16 + i * 7; c.set_source(rad(mx + 12 + i * 26, mt - 26 - i * 14 + 8 * math.sin(i), r, (0, (.45, .38, .5, .5 - i * .03)), (1, (.45, .38, .5, 0)))); ell(c, mx + 12 + i * 26, mt - 26 - i * 14 + 8 * math.sin(i), r, r); c.fill()
    # street going back, left side
    gl = 1330
    house_far(c, 300, 130, 985, gl - 40, hx('#8a6672'), 1, (3,)); house_far(c, 176, 150, 930, gl - 20, hx('#855a58'), 2, (0, 5)); house_far(c, -30, 220, 830, gl, hx('#7c4a42'), 3, (2, 3))
    c.set_source(lin(0, 1060, 0, 1380, (0, (1, .74, .55, 0)), (.7, (1, .76, .58, .42)), (1, (1, .78, .6, .2)))); c.rectangle(0, 1040, 470, 330); c.fill()
    # road
    floor_stones(c, gl - 24, H, hx('#77707a'), 5, 19, 20, 250, .30, .12, wet=.4)
    c.set_source(rad(210, 1350, 620, (0, (1, .70, .42, .42)), (1, (1, .7, .4, 0)))); c.rectangle(0, gl - 24, W, H); c.fill()
    # ---- the near house (a prop: window, door, step)
    hxx = 430
    bricks(c, hxx, -10, W - hxx, 1480, hx('#9a4f3a'), 4)
    for i in range(0, 58): # corner stones
        pass
    for i, yy in enumerate(range(-10, 1440, 62)):
        w = 62 if i % 2 else 42; shape(c, lambda c: rr(c, hxx - 4, yy, w, 60, 5), hx('#cbbd9c'), 'stone', 1.2, lw=3.4, shade=(0, yy + 20, 0, yy + 62, .3), light=(hxx + 40, 0, hxx - 4, 0, .25))
    for yy, hh in ((905, 30), (40, 26)):
        shape(c, lambda c: c.rectangle(hxx - 18, yy, W, hh), hx('#d2c4a3'), 'stone', 1.2, lw=4, shade=(0, yy, 0, yy + hh, .45)); shape(c, lambda c: c.rectangle(hxx - 10, yy + hh, W, 12), hx('#b9aa88'), 'stone', lw=3); soft_shadow(c, 780, yy + hh + 26, 420, 26, .6)
        for k in range(14): shape(c, lambda c: c.rectangle(hxx + 10 + k * 48, yy + hh + 1, 20, 16), hx('#cbbd9c'), 'stone', lw=2.4)
    # drainpipe, lower window with shutters, door
    for r in ((1010, 60, 26, 1400),): shape(c, lambda c: c.rectangle(*r), hx('#3b4247'), 'stone', 1, lw=3.6, light=(1022, 0, 1010, 0, .35), shade=(1020, 0, 1036, 0, .5))
    for yy in (240, 620, 1040, 1300): shape(c, lambda c: rr(c, 1002, yy, 42, 22, 4), hx('#3b4247'), 'stone', lw=3)
    door(c, 742, 1080, 190, 340)
    wx, wy, ww, wh = 524, 1040, 130, 210
    shape(c, lambda c: c.rectangle(wx - 20, wy - 20, ww + 40, wh + 32), hx('#cbbd9c'), 'stone', 1.2, lw=4)
    shape(c, lambda c: c.rectangle(wx, wy, ww, wh), hx('#27304a'), lw=4, light=(wx + ww, wy + wh, wx, wy, .22))
    for k in range(3): shape(c, lambda c: smooth(c, [(wx, wy), (wx + ww, wy), (wx + ww, wy + 60), (wx + ww / 2, wy + 78), (wx, wy + 60)]), hx('#dcd6c6', .5), 'linen', lw=0)
    for r in ((wx + ww / 2 - 4, wy, 8, wh), (wx, wy + wh * .33, ww, 8), (wx, wy + wh * .66, ww, 8)): shape(c, lambda c: c.rectangle(*r), hx('#efe4c9'), lw=2.2)
    for sx in (wx - 76, wx + ww + 12): planks(c, sx, wy - 6, 62, wh + 12, hx('#2f5a50'), int(sx), 22); c.new_path(); c.rectangle(sx, wy - 6, 62, wh + 12); c.set_source_rgba(*INK); c.set_line_width(4); c.stroke(); [shape(c, lambda c: c.rectangle(sx + 2, wy + k * wh, 58, 14), hx('#27493f'), 'wood', lw=2.6) for k in (.12, .78)]
    shape(c, lambda c: c.rectangle(wx - 30, wy + wh + 12, ww + 60, 22), hx('#d9ccac'), 'stone', 1, lw=3.6)
    # morning light and night shade on the wall
    c.save(); c.rectangle(hxx - 4, -10, W, 1490); c.rectangle(hxx - 20, 38, 16, 30); c.rectangle(hxx - 20, 903, 16, 34); c.clip(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.set_source(lin(hxx, 0, W, 300, (0, (.74, .70, .86, 1)), (1, (.46, .44, .66, 1)))); c.paint(); c.restore()
    glow(c, 780, 560, 560, (1, .62, .26), .62)
    sash_window(c, 640, 300, 280, 440)
    for k, col in enumerate(('#c9452f', '#e0c04a', '#c9452f', '#d77a9a', '#e0c04a', '#c9452f')): # sill box
        px = 668 + k * 44
        for a in (-1, 0, 1): taper(c, [(px, 760), (px + a * 12, 736), (px + a * 22, 722)], 9, hx('#4d6b35'))
        for a, b in ((-9, -2), (8, -6), (0, 6), (0, -12)): shape(c, lambda c: ell(c, px + a, 728 + b, 9, 8), hx(col), lw=2.2)
    shape(c, lambda c: c.rectangle(636, 744, 288, 40), hx('#7a4b2a'), 'wood', 1.2, lw=3.8, shade=(0, 750, 0, 786, .4))
    c.save(); c.rectangle(640, 300, 280, 440); c.clip(); glow(c, 876, 640, 150, (1, .8, .45), .5); c.restore()
    # pavement and kerb
    c.save(); poly(c, [(hxx - 60, 1452), (W, 1452), (W, 1532), (hxx - 120, 1532)]); c.clip(); floor_stones(c, 1452, 1534, hx('#8c8588'), 8, 2, 7, 800, .06, .05); c.restore()
    shape(c, lambda c: poly(c, [(hxx - 120, 1530), (W, 1530), (W, 1566), (hxx - 128, 1566)]), hx('#a79d98'), 'stone', 1.2, lw=4, shade=(0, 1536, 0, 1570, .5))
    for k in range(7): line(c, [(hxx - 40 + k * 110, 1532), (hxx - 44 + k * 110, 1564)], 2.6, a=.7, straight=True)
    barrel(c, 1004, 1540, 130, 176); cat(c, 700, 1444, .72)
    lamp(c, 92, 770, 1500); soft_shadow(c, 92, 1502, 80, 18, .6)

def actor(c, tap=1.0):
    X, Y, S = 330, 1700, 1.24; soft_shadow(c, X + 20, Y + 4, 190, 30, .7)
    tip = (694, 486); nh = (96, -520); fh = (62, -372)           # the two hands share one pole that ends on the glass
    N = (X + nh[0] * S, Y + nh[1] * S); d = math.hypot(tip[0] - N[0], tip[1] - N[1]); ux, uy = (tip[0] - N[0]) / d, (tip[1] - N[1]) / d
    k = 190; F = (N[0] - ux * k, N[1] - uy * k); fh = ((F[0] - X) / S, (F[1] - Y) / S); rot = math.atan2(uy, ux) + math.pi / 2
    def pole(c):
        c.save(); c.identity_matrix(); a = (F[0] - ux * 190, F[1] - uy * 190); q = (-uy, ux)
        P = lambda p, w: [(p[0] + q[0] * w, p[1] + q[1] * w), (p[0] - q[0] * w, p[1] - q[1] * w)]
        shape(c, lambda c: poly(c, P(a, 9) + P(tip, 4.5)[::-1]), hx('#b98a4e'), 'wood', 1.2, 1, math.atan2(uy, ux), lw=3.6, shade=(a[0], a[1], a[0] + q[0] * 9, a[1] + q[1] * 9, .5))
        for t in (.1, .23, .36, .5, .63, .76, .88): p = (a[0] + (tip[0] - a[0]) * t, a[1] + (tip[1] - a[1]) * t); w = 9 - 4 * t; line(c, [(p[0] + q[0] * w, p[1] + q[1] * w), (p[0] - q[0] * w, p[1] - q[1] * w)], 3.4, hx('#6b4522'))
        for j in (-2, -1, 0, 1, 2): line(c, [(tip[0] - ux * 26, tip[1] - uy * 26), (tip[0] - ux * 6 + q[0] * j * 6, tip[1] - uy * 6 + q[1] * j * 6), (tip[0] + q[0] * j * 9, tip[1] + q[1] * j * 9)], 2.6, hx('#3c3f45'))
        shape(c, lambda c: ell(c, tip[0] - ux * 26, tip[1] - uy * 26, 8, 8), hx('#8a8d90'), lw=2.4); c.restore()
    host(c, X, Y, S, (nh, fh), feet=((-52, 0), (52, 2)), lean=-.05, head_rot=-.42, eye=(.75, -.85), brow=.75, mouth=.0, grip=((rot, 1), (rot, 1)), elbows=(1, 1), props=None, far_front=False, over=None, pole=pole)
    for a, r0, r1 in ((-2.6, 30, 62), (-2.05, 32, 74), (-1.5, 30, 62), (2.9, 28, 56)): line(c, [(tip[0] + math.cos(a) * r0, tip[1] + math.sin(a) * r0), (tip[0] + math.cos(a) * r1, tip[1] + math.sin(a) * r1)], 7, (1, .95, .75), .95)
