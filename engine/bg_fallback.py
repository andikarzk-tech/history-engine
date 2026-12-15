"""Fallback background (Victorian street) when no AI image is available."""
import math, random
import cairocffi as cairo
from .character import hexc, rrect, W, H
GROUND = 1060
BGW = 2600

def make_sky():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 700)
    g.add_color_stop_rgba(0, *hexc('#121a33')); g.add_color_stop_rgba(0.55, *hexc('#3d3a63'))
    g.add_color_stop_rgba(1, *hexc('#e8925c'))
    c.set_source(g); c.paint()
    rng = random.Random(5)
    for _ in range(70):
        x, y = rng.random() * W, rng.random() * 300
        c.set_source_rgba(1, 1, 0.9, 0.25 + 0.5 * rng.random() * (1 - y / 320))
        c.arc(x, y, rng.random() * 1.6 + 0.4, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc('#f4ecd0', 0.9)); c.arc(560, 140, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc('#121a33', 1)); c.arc(576, 130, 30, 0, 2 * math.pi); c.fill()
    return s


def make_far():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1800, H); c = cairo.Context(s)
    c.set_source_rgba(*hexc('#2a2b4a', 0.95))
    rng = random.Random(3); x = 0
    c.move_to(0, 520)
    while x < 1800:
        w = rng.randint(60, 140); h = rng.randint(330, 470)
        c.line_to(x, h); c.line_to(x + w, h); x += w
        if rng.random() < 0.3:  # factory chimney
            c.line_to(x - 20, h); c.line_to(x - 20, h - 120); c.line_to(x - 8, h - 120); c.line_to(x - 8, h)
    c.line_to(1800, 520); c.line_to(1800, 700); c.line_to(0, 700); c.close_path(); c.fill()
    # church spire
    c.move_to(900, 260); c.line_to(930, 400); c.line_to(870, 400); c.close_path(); c.fill()
    return s

def make_sky():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 700)
    g.add_color_stop_rgba(0, *hexc('#121a33')); g.add_color_stop_rgba(0.55, *hexc('#3d3a63'))
    g.add_color_stop_rgba(1, *hexc('#e8925c'))
    c.set_source(g); c.paint()
    rng = random.Random(5)
    for _ in range(70):
        x, y = rng.random() * W, rng.random() * 300
        c.set_source_rgba(1, 1, 0.9, 0.25 + 0.5 * rng.random() * (1 - y / 320))
        c.arc(x, y, rng.random() * 1.6 + 0.4, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc('#f4ecd0', 0.9)); c.arc(560, 140, 34, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc('#121a33', 1)); c.arc(576, 130, 30, 0, 2 * math.pi); c.fill()
    return s

def _unused_rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()

def draw_window(c, x, y, w, h, lit=0.0):
    c.set_source_rgba(*hexc('#e3d6bb')); c.rectangle(x-10, y-10, w+20, h+20); c.fill()
    g = cairo.LinearGradient(0, y, 0, y+h)
    g.add_color_stop_rgba(0, *hexc('#1d2742')); g.add_color_stop_rgba(1, *hexc('#2c3a5c'))
    c.set_source(g); c.rectangle(x, y, w, h); c.fill()
    if lit > 0:
        c.set_source_rgba(1.0, 0.8, 0.42, lit); c.rectangle(x, y, w, h); c.fill()
    c.set_source_rgba(*hexc('#e3d6bb')); c.rectangle(x + w/2 - 4, y, 8, h); c.fill(); c.rectangle(x, y + h*0.45, w, 8); c.fill()
    c.set_source_rgba(*hexc('#8b2f3a', 0.85))  # curtains
    c.move_to(x, y); c.line_to(x+26, y); c.curve_to(x+18, y+h*0.5, x+30, y+h*0.8, x+14, y+h); c.line_to(x, y+h); c.fill()
    c.move_to(x+w, y); c.line_to(x+w-26, y); c.curve_to(x+w-18, y+h*0.5, x+w-30, y+h*0.8, x+w-14, y+h); c.line_to(x+w, y+h); c.fill()
    c.set_source_rgba(*hexc('#cfc0a2')); c.rectangle(x-18, y+h+8, w+36, 14); c.fill()

def make_near():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, BGW, H); c = cairo.Context(s)
    cols = ['#8e4a3a', '#6f4a3e', '#7d3f33', '#8a5a44', '#744236', '#86503d']
    for i in range(7):
        x0 = i * 425 - 70
        c.set_source_rgba(*hexc(cols[i % len(cols)])); c.rectangle(x0, 330, 425, GROUND - 330 + 10); c.fill()
        c.set_source_rgba(0, 0, 0, 0.10); c.set_line_width(2)
        for r, yy in enumerate(range(340, GROUND, 24)):
            c.move_to(x0, yy); c.line_to(x0 + 425, yy); c.stroke()
            for xx in range(x0 + (r % 2) * 25, x0 + 425, 50):
                c.move_to(xx, yy); c.line_to(xx, yy + 24); c.stroke()
        c.set_source_rgba(*hexc('#2b2d3a')); c.move_to(x0 - 6, 340); c.line_to(x0 + 30, 272); c.line_to(x0 + 395, 272); c.line_to(x0 + 431, 340); c.fill()
        c.rectangle(x0 + 300, 200, 60, 80); c.fill()
        c.set_source_rgba(*hexc('#a4553f')); c.rectangle(x0 + 304, 190, 14, 18); c.rectangle(x0 + 326, 190, 14, 18); c.fill()
        c.set_source_rgba(*hexc('#d8c9ab')); c.rectangle(x0 - 4, 330, 433, 14); c.fill()
        c.rectangle(x0 - 4, 690, 433, 12); c.fill()
        for wx in (x0 + 70, x0 + 245): draw_window(c, wx, 440, 110, 150)
        draw_window(c, x0 + 40, 780, 105, 140); draw_window(c, x0 + 300, 780, 90, 140)
        c.set_source_rgba(*hexc('#d8c9ab')); c.rectangle(x0 + 165, 745, 120, 20); c.fill()
        c.set_source_rgba(*hexc('#2e4a3c')); rrect(c, x0 + 175, 770, 100, GROUND - 770, 6); c.fill()
        c.set_source_rgba(*hexc('#c9a64a')); c.arc(x0 + 255, 920, 6, 0, 7); c.fill()
    # pavement + road
    c.set_source_rgba(*hexc('#55504b')); c.rectangle(0, GROUND - 6, BGW, 120); c.fill()
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(3)
    for xx in range(0, BGW, 90): c.move_to(xx, GROUND - 6); c.line_to(xx - 30, GROUND + 114); c.stroke()
    c.set_source_rgba(*hexc('#8a837a')); c.rectangle(0, GROUND + 110, BGW, 16); c.fill()
    c.set_source_rgba(*hexc('#3a3634')); c.rectangle(0, GROUND + 126, BGW, H); c.fill()
    rng = random.Random(9)
    for yy in range(GROUND + 134, H, 26):
        for xx in range(-20, BGW, 44):
            c.set_source_rgba(*hexc('#4a4542', 0.9)); c.save(); c.translate(xx + rng.randint(-6, 6) + (yy % 52) // 2, yy)
            c.scale(1, 0.55); c.arc(0, 0, 19, 0, 7); c.restore(); c.fill()
    # gas lamps
    for lx in (120, 900, 1750, 2450):
        g = cairo.RadialGradient(lx, 690, 5, lx, 690, 260)
        g.add_color_stop_rgba(0, 1, 0.82, 0.5, 0.45); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
        c.set_source(g); c.arc(lx, 690, 260, 0, 7); c.fill()
        c.set_source_rgba(*hexc('#1f2229')); c.rectangle(lx - 7, 700, 14, GROUND - 700); c.fill()
        c.rectangle(lx - 18, GROUND - 30, 36, 30); c.fill()
        c.move_to(lx - 28, 660); c.line_to(lx + 28, 660); c.line_to(lx + 18, 715); c.line_to(lx - 18, 715); c.close_path(); c.fill()
        c.set_source_rgba(*hexc('#ffd98a')); c.rectangle(lx - 15, 668, 30, 40); c.fill()
    return s


def street(offset=300, zoom=1.35):
    """Return a 720x1280 cairo surface of the street scene."""
    sky, far, near = make_sky(), make_far(), make_near()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_surface(sky, 0, 0); c.paint()
    c.translate(W / 2, H * 0.55); c.scale(zoom, zoom); c.translate(-offset - 300, -719)
    c.set_source_surface(far, (offset + 300) * 0.7 - 460, 0); c.paint()
    c.set_source_surface(near, 0, 0); c.paint()
    return s
