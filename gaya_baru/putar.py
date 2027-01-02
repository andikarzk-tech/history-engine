"""Plays a finished choice: data folder with naskah.json, vo.wav, segs.json, mouth.json -> pictures. Nothing in here knows the topic.
EPISODE=folder python3 putar.py rencana | still t1 t2 ... | tiap (one still for every shot) | kecil k n out | part k n out"""
import os, sys, json, wave, subprocess, time, math, numpy as np; import cairocffi as cairo
import adegan as A, pilih; from adegan import e5
DATA = os.environ['EPISODE']; FPS = 30
def voice():
    segs = json.load(open(DATA + '/segs.json')); w = wave.open(DATA + '/vo.wav'); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; h = int(.01 * sr); q = np.sqrt(np.convolve(a ** 2, np.ones(2 * h) / (2 * h), 'same'))[::h] < .012; P = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i >= 8: P.append((i * .01, j * .01))
        i = max(j, i + 1)
    for s in segs:
        W = s['words']; M = [(0, s['start'], s['start'])]
        for marks in ('.?!', ',;:'):         # full stops first: they make the longer pauses
            for k, (x, b0, b1) in enumerate(W[:-1]):
                if x[-1] in marks:
                    lo = max([m[2] for m in M if m[0] <= k]) + .1; hi = min([m[1] for m in M if m[0] > k + 1] + [s['end']]) - .1; c = [p for p in P if abs((p[0] + p[1]) / 2 - b1) < .55 and p[0] > lo and p[1] < hi]
                    if c: p = max(c, key=lambda p: (p[1] - p[0]) - .25 * abs(p[0] - b1)); M.append((k + 1, p[0], p[1]))
        M.sort(); M.append((len(W), s['end'], s['end'])); N = []
        for (k0, _, s0), (k1, e1, _) in zip(M, M[1:]): L = [W[k][2] - W[k][1] for k in range(k0, k1)]; c = np.append(0, np.cumsum(L)) / max(1e-6, sum(L)) * (e1 - s0) + s0; N += [[W[k][0], float(c[k - k0]), float(c[k - k0 + 1])] for k in range(k0, k1)]
        s['words'] = N
    return segs, len(a) / sr
SEG, DUR = voice(); TOT = int(round(DUR * FPS)); EP = json.load(open(DATA + '/naskah.json')); PLAN = pilih.plan(EP['beats'], SEG, DUR)
_o = dict(A=0, B=.22, C=.50, D=.92, E=.62, F=.34, G=.16, H=.42, X=0); _g = np.arange(0, DUR + 1, 1 / 120); _m = np.zeros_like(_g)
for q_ in json.load(open(DATA + '/mouth.json'))['mouthCues']: _m[(_g >= q_['start']) & (_g < q_['end'])] = _o[q_['value']]
_k = np.exp(-.5 * (np.arange(-14, 15) / 4.2) ** 2); _m = np.convolve(_m, _k / _k.sum(), 'same'); mouth = lambda t: float(np.interp(t, _g, _m))
at = lambda t: next((i for i, p in enumerate(PLAN) if t < p['b']), len(PLAN) - 1)
# ---------- captions ----------
FONT = 'DejaVu Sans'; CY = 366
def groups():
    G = []
    for s in SEG:
        W = s['words']; i = 0
        while i < len(W):
            j = i + 1
            while j < len(W) and j - i < 3 and W[j - 1][0][-1] not in ',.?!;:' and sum(len(x[0]) + 1 for x in W[i:j + 1]) <= 17: j += 1
            G.append(W[i:j]); i = j
    return [(g[0][1], (G[n + 1][0][1] if n + 1 < len(G) and G[n + 1][0][1] - g[-1][2] < .30 else g[-1][2] + .12), g) for n, g in enumerate(G)]
GRP = groups()
def caption(I, t):
    for a, b, g in GRP:
        if a <= t < b:
            Hd, Wd = I.shape[:2]; k = Wd / 1080; h = int(200 * k); y0 = int((CY - 130) * k); S = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wd, h); c = cairo.Context(S); c.scale(k, k); c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); fs = 84; X = [x[0].upper().strip(',.?!;:"“”') for x in g]; c.set_font_size(fs); ws = [c.text_extents(x + ' ')[4] for x in X]; tot = sum(ws) - c.text_extents(' ')[4]
            if tot > 880: fs *= 880 / tot; c.set_font_size(fs); ws = [c.text_extents(x + ' ')[4] for x in X]; tot = sum(ws) - c.text_extents(' ')[4]
            p = 1 + .10 * (1 - e5((t - a) / .13)); c.translate(540, 130); c.scale(p, p); x = -tot / 2; c.set_line_join(cairo.LINE_JOIN_ROUND)
            for (wd, wa, wb), tx, l in zip(g, X, ws): c.new_path(); c.move_to(x, 0); c.text_path(tx); c.set_source_rgba(.07, .05, .06, 1); c.set_line_width(17); c.stroke_preserve(); on = wa <= t < wb + .04; c.set_source_rgba(*((1, .85, .29, 1) if on else (1, 1, 1, 1))); c.fill(); x += l
            S.flush(); M = np.frombuffer(bytes(S.get_data()), np.uint8).reshape(h, -1, 4)[:, :Wd].astype(np.float32) / 255; al = M[..., 3:]; I = I.copy(); I[y0:y0 + h] = I[y0:y0 + h] * (1 - al) + M[..., 2::-1]; return I
    return I
def frame(t, Wd=1080, info=None):
    i = at(t); p = PLAN[i]; return caption(A.draw(p['show'], t - p['a'], p['ev'], p['b'] - p['a'], t, mouth(t), p['gesture'], i, p['rep'], W_=Wd, info=info), t)
def pipe(out, W, fps, crf): return subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{W * 1920 // 1080} -r {fps} -i - -c:v libx264 -preset medium -crf {crf} -pix_fmt yuv420p {out}'.split(), stdin=subprocess.PIPE)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'rencana':
        for p in PLAN: print(f"{p['a']:5.2f}-{p['b']:5.2f}  {p['show']:14s} ev {p['ev']:.2f} '{p['word']}' {p['gesture'] if p['show'] in A.SPEAKS else ''}  | {EP['beats'][p['line'] - 1]['line']}")
        sys.exit()
    A.textures_all()
    if m in ('part', 'kecil'):               # core k of n: its own stretch, cut so that every core has the same work
        k, n, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; W, fps, crf = (1080, FPS, 19) if m == 'part' else (432, 15, 20); T = int(round(DUR * fps)); c = np.cumsum([2.1 if PLAN[at(i / fps)]['show'] == 'crowd' else 1.0 for i in range(T)]); lim = lambda q: int(np.searchsorted(c, c[-1] * q / n)) if 0 < q < n else 0 if q == 0 else T; ff = pipe(out, W, fps, crf); info = []; t0 = time.time(); a, b = lim(k), lim(k + 1)
        for i in range(a, b): ff.stdin.write((frame(i / fps, W, info) * 255).astype(np.uint8).tobytes())
        ff.stdin.close(); ff.wait(); Q = [(round(q[0], 1), round(q[1]), round(q[2]), round((a + i) / fps, 2)) for i, f in enumerate(info) for q in f] or [(0, 0, 0, 0)]; print(out, b - a, 'frames', round(time.time() - t0), 's; hand miss', max((q[0], q[3]) for q in Q), 'elbow', max((q[1], q[3]) for q in Q), 'wrist', max((q[2], q[3]) for q in Q))
    else:
        from PIL import Image; L = [float(q) for q in sys.argv[3:]] if m == 'still' else [p['a'] + min(p['ev'] + .15, p['b'] - p['a'] - .05) for p in PLAN]; P = [Image.fromarray((frame(t, 540) * 255).astype(np.uint8)).resize((360, 640)) for t in L]; n = len(P); c = min(7, n); o = Image.new('RGB', (364 * c, 644 * ((n + c - 1) // c))); [o.paste(p, (364 * (i % c), 644 * (i // c))) for i, p in enumerate(P)]; o.save(sys.argv[2])
