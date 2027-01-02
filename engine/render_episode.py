"""Render one episode: episode.json + out/vo.wav + out/segs.json + out/mouth.json + out/bg_i.jpg/card_i.jpg -> out/final.mp4"""
import json, math, os, random, subprocess, sys
import numpy as np, soundfile as sf, cv2
import cairocffi as cairo
from . import character as ch
from .character import (clamp, lerp, ease, window, hexc, Spring, OPEN, OUT, rrect, fill_out,
                        draw_character, W, H)
from . import bg_fallback

FPS = 30
GROUND = 1110
STAGE_X = 250
FRONT_ACTIONS = {"talk", "point_self", "surprised", "shrug", "think"}
random.seed(11)


def np_to_surface(img_bgr):
    h, w = img_bgr.shape[:2]
    bgra = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2BGRA)
    buf = bytearray(np.ascontiguousarray(bgra).tobytes())
    surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h, w * 4)
    surf._keep = buf
    return surf


def cover(img, w, h):
    ih, iw = img.shape[:2]; s = max(w / iw, h / ih)
    img = cv2.resize(img, (int(iw * s + 0.5), int(ih * s + 0.5)), interpolation=cv2.INTER_AREA)
    y0 = (img.shape[0] - h) // 2; x0 = (img.shape[1] - w) // 2
    return img[y0:y0 + h, x0:x0 + w]


def read_image(path):
    """None when the file is missing or broken (a cut-off download must not stop the episode)."""
    return cv2.imread(path) if path and os.path.exists(path) else None


def load_bg(path):
    img = read_image(path)
    return bg_fallback.street() if img is None else np_to_surface(cover(img, W, H))


def load_card(path):
    img = read_image(path)
    return None if img is None else np_to_surface(cover(img, 400, 400))


class Episode:
    def __init__(s, outdir):
        s.o = outdir
        s.ep = json.load(open(os.path.join(outdir, "episode.json")))
        s.segs = json.load(open(os.path.join(outdir, "segs.json")))
        s.cues = json.load(open(os.path.join(outdir, "mouth.json")))["mouthCues"]
        s.beats = s.ep["beats"]
        n = len(s.beats)
        s.bstart = [max(0.0, s.segs[i]["start"] - 0.2) if i else 0.0 for i in range(n)]
        s.dur = s.segs[-1]["end"] + 1.0
        s.bend = s.bstart[1:] + [s.dur + 1]
        s.bg = [load_bg(os.path.join(outdir, f"bg_{i}.jpg")) for i in range(n)]
        s.card = [load_card(os.path.join(outdir, f"card_{i}.jpg")) if b.get("card") else None for i, b in enumerate(s.beats)]
        s.sfx = []

    def beat_at(s, t):
        for i in range(len(s.beats) - 1, -1, -1):
            if t >= s.bstart[i]: return i
        return 0

    def mouth(s, t):
        for c in s.cues:
            if c["start"] <= t < c["end"]: return c["value"]
        return "X"


def simulate(E):
    dt = 1 / FPS; NF = int(E.dur * FPS)
    x = -90.0 if E.beats[0]["action"] == "walk_in" else STAGE_X
    v = 0.0; phase = 0.0; face = 1; blink_next = 1.0; blink_t = -9
    spr = dict(hR=Spring((58, -188)), hL=Spring((-58, -188)), tilt=Spring((0.0,), 10, 0.8),
               hrot=Spring((0.0,), 12, 0.6), fac=Spring((1.0,), 9, 0.9), jump=Spring((0.0,), 18, 0.4),
               shrug=Spring((0.0,), 12, 0.55), sur=Spring((0.0,), 14, 0.5),
               cam=Spring((360.0, 704.0), 4.0, 0.95), zoom=Spring((1.0,), 5, 0.9))
    last_lift = [0, 0]; out = []
    walk_targets = {}
    for f in range(NF):
        t = f / FPS; b = E.beat_at(t); act = E.beats[b]["action"]; tb = t - E.bstart[b]
        # --- locomotion target
        if act == "walk_in": tgt = STAGE_X
        elif act == "walk":
            if b not in walk_targets: walk_targets[b] = 500.0 if x < 360 else 150.0
            tgt = walk_targets[b]
        elif act == "point_bg": tgt = 200.0
        else: tgt = STAGE_X if abs(x - STAGE_X) > 60 or v != 0 else x
        vdes = clamp((tgt - x) * 3.0, -210, 210)
        if abs(tgt - x) < 2 and abs(v) < 8: vdes = 0
        v = lerp(v, vdes, 0.12); x += v * dt
        ww = clamp((abs(v) - 15) / 90, 0, 1); ww = ease(ww)
        if v > 25: face = 1
        elif v < -25: face = -1
        elif act == "point_bg": face = 1
        phase += math.pi * abs(v) * dt / (140 * ch.CS)
        side_want = 1.0 if (ww > 0.3 or act == "point_bg") else 0.0
        fc = spr["fac"].step([side_want], dt)[0]
        P = {"x": x, "y": GROUND, "walk_w": ww, "shoot_w": 0.0, "face": face, "phase": phase,
             "side": fc > 0.5, "squash": 0.8 + 0.2 * abs(2 * clamp(fc, 0, 1) - 1), "look": 0.0, "act": act, "beat": b}
        feet = []
        for k, ph in enumerate((phase, phase + math.pi)):
            rx = 70 * math.cos(ph) * ww; lift = max(0, -math.sin(ph)) * 42 * ww
            base = (-20 if k == 0 else 20) * (0.15 if P["side"] else 1.0)
            feet.append((base * (1 - 0.6 * ww) + rx, -lift))
            if ww > 0.5 and lift < 1 and last_lift[k] >= 1: E.sfx.append((t, "step"))
            last_lift[k] = lift
        P["footL"], P["footR"] = feet
        breath = math.sin(2 * math.pi * t / 3.1); P["breath"] = breath
        jump = spr["jump"].step([-40 * (act == "surprised") * window(tb, 0.0, 0.3, 0.08)], dt)[0]
        P["hip_h"] = 196 - 7 * abs(math.cos(phase)) * ww + 2 * breath * (1 - ww) - jump - 6 * (act == "shrug")
        P["tilt"] = spr["tilt"].step([0.07 * ww], dt)[0]
        talking = any(sg["start"] - 0.05 < t < sg["end"] for sg in E.segs)
        m = E.mouth(t); P["mouth"] = m
        P["surprise"] = clamp(spr["sur"].step([1.0 if act == "surprised" else 0.0], dt)[0], 0, 1.3)
        P["brow"] = 0.6 if act == "shrug" else (-0.5 if act == "think" else 0.0)
        P["shrug"] = spr["shrug"].step([1.0 if act == "shrug" else 0.0], dt)[0]
        gx, gy = (0.9, 0.0) if P["side"] else (0.15, 0.0)
        if act == "think": gx, gy = 0.6, -0.8
        if act == "point_bg": gx, gy = 0.8, -0.6
        P["gx"], P["gy"] = gx, gy
        if t > blink_next: blink_t = t; blink_next = t + random.uniform(2.2, 4.2)
        bt = (t - blink_t) / 0.14; P["blink"] = math.sin(math.pi * bt) if 0 <= bt <= 1 else 0.0
        op = OPEN.get(m, 0)
        hr_t = 0.06 * math.sin(t * 6.3) * op + 0.03 * math.sin(t * 1.3) + 0.16 * P["shrug"] + (0.12 if act == "think" else 0)
        P["head_rot"] = spr["hrot"].step([hr_t], dt)[0]; P["head_dx"] = 0
        # --- hands (relative to pelvis)
        R = np.array([58.0, 8.0]); L = np.array([-58.0, 8.0])
        g = (1 - ww) * (1.0 if talking else 0.0) * (act == "talk")
        R = R + g * np.array([25 + 14 * math.sin(t * 3.1), -55 + 18 * math.sin(t * 4.3 + 1)])
        L = L + g * np.array([-20 + 10 * math.sin(t * 2.7 + 2), -40 + 12 * math.sin(t * 3.9)])
        if act == "point_self": R = np.array([-5.0, -105.0]); L = np.array([-95.0, -60.0 + 10 * math.sin(t * 3)])
        if act == "surprised": R = np.array([80.0, -245.0]); L = np.array([-80.0, -245.0])
        if act == "shrug": R = np.array([128.0, -95.0]); L = np.array([-128.0, -95.0])
        if act == "think": R = np.array([22.0, -205.0]); L = np.array([30.0, -95.0])
        if P["side"]:
            R = np.array([14.0, 6.0]); L = np.array([2.0, 8.0])
            if act == "point_bg" and ww < 0.5: R = np.array([150.0, -250.0 + 6 * math.sin(t * 5)])
        R = lerp(R, np.array([8 + 36 * math.cos(phase + math.pi), 2.0]), ww)
        L = lerp(L, np.array([2 + 36 * math.cos(phase), 4.0]), ww)
        hip = P["hip_h"]
        P["handR"] = tuple(spr["hR"].step([R[0], R[1] - hip], dt)); P["handL"] = tuple(spr["hL"].step([L[0], L[1] - hip], dt))
        P["tube_ang"] = 0; P["tube_back"] = 0; P["tube_front"] = 0
        # --- camera: close-up when facing viewer, wide otherwise
        close = 1.0 if (act in FRONT_ACTIONS and ww < 0.3) else 0.0
        z_t = lerp(1.0, 1.32, close) + (0.12 if act == "surprised" else 0)
        c_t = (lerp(360, x + 40 * face, close), lerp(704, GROUND - 230, close))
        z = spr["zoom"].step([z_t], dt)[0]
        cx, cy = spr["cam"].step(c_t, dt)
        cx = clamp(cx, 360 / z, W - 360 / z); cy = clamp(cy, 704 / z, H - 576 / z)
        P["cam"] = (cx, cy, z)
        out.append(P)
    return out


def draw_bg(c, E, t, b):
    def paint(i, alpha):
        tb = t - E.bstart[i]; kb = 1.0 + 0.04 * clamp(tb / max(1, E.bend[i] - E.bstart[i]), 0, 1.3)
        c.save(); c.translate(W / 2, H / 2); c.scale(kb, kb); c.translate(-W / 2, -H / 2)
        c.set_source_surface(E.bg[i], 0, 0); c.paint_with_alpha(alpha); c.restore()
    fade = clamp((t - E.bstart[b]) / 0.3, 0, 1)
    if b > 0 and fade < 1: paint(b - 1, 1.0)
    paint(b, ease(fade) if b > 0 else 1.0)


def draw_card(c, E, t, b, P):
    surf = E.card[b]
    if surf is None: return
    a0, a1 = E.bstart[b] + 0.35, E.bend[b] - 0.1
    w = window(t, a0, a1, 0.2)
    if w < 0.01: return
    pop = 1 + 0.12 * math.sin(math.pi * clamp((t - a0) / 0.3, 0, 1))
    cx = 470 if P["x"] < 360 else 250
    c.save(); c.translate(cx, 560); c.rotate(0.04 if cx > 360 else -0.04); s = (0.4 + 0.6 * ease(w)) * pop; c.scale(s, s)
    c.set_source_rgba(0, 0, 0, 0.35 * w); rrect(c, -208, -198, 424, 424, 14); c.fill()
    c.set_source_rgba(*hexc('#f7f0e1', w)); rrect(c, -218, -218, 436, 436, 14); c.fill()
    kb = 1.0 + 0.06 * clamp((t - a0) / 3, 0, 1)
    c.save(); rrect(c, -200, -200, 400, 400, 6); c.clip(); c.scale(kb, kb); c.set_source_surface(surf, -200, -200); c.paint_with_alpha(w); c.restore()
    c.set_source_rgba(*hexc('#1c1717', w)); c.set_line_width(5); rrect(c, -218, -218, 436, 436, 14); c.stroke()
    c.restore()


def build_words(E):
    out = []
    for sg in E.segs:
        a, b = sg["start"], sg["end"]; ws = sg["text"].split(); L = [len(w) + 2 for w in ws]; tot = sum(L); acc = a; chunk = []
        for w, l in zip(ws, L):
            d = (b - a) * l / tot; chunk.append([w, acc, acc + d]); acc += d
        for i in range(0, len(chunk), 3):
            grp = chunk[i:i + 3]; out.append((grp[0][1], grp[-1][2] + 0.04, grp))
    return out


def draw_ui(c, E, t, words):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for a, b, grp in words:
        if a <= t < b:
            fs = 52; c.set_font_size(fs)
            texts = [w.upper().strip(",.?!;:") for w, _, _ in grp]
            widths = [c.text_extents(x + " ")[4] for x in texts]
            if sum(widths) > 620:
                c.set_font_size(fs * 620 / sum(widths)); widths = [c.text_extents(x + " ")[4] for x in texts]
            x = W / 2 - sum(widths) / 2; y = 240
            pop = 1 + 0.12 * (1 - ease((t - a) / 0.12))
            c.save(); c.translate(W / 2, y); c.scale(pop, pop); c.translate(-W / 2, -y)
            for (w, wa, wb), txt, wd in zip(grp, texts, widths):
                act = wa <= t < wb + 0.05
                c.move_to(x, y); c.text_path(txt)
                c.set_source_rgba(*OUT); c.set_line_width(11); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
                c.set_source_rgba(*(hexc('#ffd84a') if act else (1, 1, 1, 1))); c.fill(); x += wd
            c.restore(); break
    b = E.beat_at(t); txt = E.beats[b].get("title_card")
    if txt:
        tw = window(t, E.bstart[b] + 0.2, E.bend[b] - 0.1, 0.2)
        if tw > 0.01:
            sc = 0.6 + 0.4 * ease(tw); txt = txt.upper()[:28]
            c.save(); c.translate(W / 2, 115); c.scale(sc, sc); c.rotate(-0.03)
            c.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(36)
            ext = c.text_extents(txt); bw = ext[4] + 70
            rrect(c, -bw / 2, -48, bw, 96, 18); c.set_source_rgba(*hexc('#f4e7c8', tw)); c.fill_preserve()
            c.set_source_rgba(*hexc('#1c1717', tw)); c.set_line_width(7); c.stroke()
            c.move_to(-ext[4] / 2, 14); c.set_source_rgba(*hexc('#7a2a20', tw)); c.show_text(txt); c.new_path()
            c.restore()


def shadow(c, P):
    c.save(); c.translate(P["x"], GROUND + 6); c.scale(70 * ch.CS * 1.5, 12)
    c.arc(0, 0, 1, 0, 7); c.set_source_rgba(0, 0, 0, 0.28); c.fill(); c.restore()


def render(outdir):
    E = Episode(outdir); Ps = simulate(E)
    for i in range(1, len(E.beats)):
        if E.card[i] is not None: E.sfx.append((E.bstart[i] + 0.35, "whoosh"))
        if E.beats[i].get("title_card"): E.sfx.append((E.bstart[i] + 0.2, "pop"))
    vid = os.path.join(outdir, "video_noaudio.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    words = build_words(E)
    for f, P in enumerate(Ps):
        t = f / FPS; b = P["beat"]; cx, cy, z = P["cam"]
        c.new_path(); c.save(); c.set_source_rgb(0, 0, 0); c.paint()
        c.translate(W / 2, H * 0.55); c.scale(z, z); c.translate(-cx, -cy)
        draw_bg(c, E, t, b); shadow(c, P); draw_character(c, P)
        c.restore()
        draw_card(c, E, t, b, P); draw_ui(c, E, t, words)
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    mix_audio(E, outdir)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", os.path.join(outdir, "mix.wav"), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", os.path.join(outdir, "final.mp4")], check=True)


def put(out, i, sig, g=1.0):
    """Mix sig into out from sample i; whatever falls past the end is dropped."""
    j = min(len(out), i + len(sig))
    if 0 <= i < j: out[i:j] += g * sig[:j - i]


def music(n, sr, rng):
    """Soft royalty-free procedural music bed (plucked chords, 96 bpm)."""
    out = np.zeros(n); beat = 60 / 96
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    t0 = 0.0; k = 0
    while t0 < n / sr:
        chord = prog[(k // 4) % 4]
        for j, note in enumerate(chord if k % 2 == 0 else chord[::-1][:2]):
            f0 = 440 * 2 ** ((note - 69) / 12); L = int(beat * 1.6 * sr); tt = np.arange(L) / sr
            sig = (np.sin(2 * np.pi * f0 * tt) + 0.3 * np.sin(4 * np.pi * f0 * tt)) * np.exp(-tt * 3.2)
            put(out, int((t0 + j * 0.03) * sr), sig, 0.5)
        if k % 4 == 0:
            f0 = 440 * 2 ** ((chord[0] - 12 - 69) / 12); L = int(beat * 3.5 * sr); tt = np.arange(L) / sr
            sig = np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 1.2); put(out, int(t0 * sr), sig, 0.6)
        t0 += beat; k += 1
    return out / (np.abs(out).max() + 1e-9)


def mix_audio(E, outdir):
    vo, sr = sf.read(os.path.join(outdir, "vo.wav"))
    if vo.ndim > 1: vo = vo.mean(1)
    n = int((E.dur + 0.2) * sr); mix = np.zeros(n); put(mix, 0, vo)
    rng = np.random.default_rng(1)
    def add(t0, sig, g): put(mix, int(t0 * sr), sig, g)
    for t0, kind in E.sfx:
        L = int({"step": 0.09, "whoosh": 0.35, "pop": 0.12}[kind] * sr); tt = np.arange(L) / sr
        if kind == "step":
            sig = np.convolve(rng.normal(0, 1, L) * np.exp(-tt * 60), np.ones(30) / 30, "same"); add(t0, sig, 0.3)
        elif kind == "whoosh":
            sig = np.convolve(rng.normal(0, 1, L), np.ones(12) / 12, "same") * np.sin(np.pi * tt / tt[-1]) ** 2; add(t0, sig, 0.25)
        elif kind == "pop":
            sig = np.sin(2 * np.pi * (500 + 900 * tt / tt[-1]) * tt) * np.exp(-tt * 30); add(t0, sig, 0.25)
    mix += 0.07 * music(n, sr, rng)
    fade = int(0.6 * sr); mix[-fade:] *= np.linspace(1, 0, fade)
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    sf.write(os.path.join(outdir, "mix.wav"), mix, sr)


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "out")
