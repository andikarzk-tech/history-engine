"""Voice + quiet music + sounds made by the things on screen, all from numpy. -> out/mix.wav"""
import episode as E, cuci as C, numpy as np, wave, sys
SR = 48000; N = int(E.DUR * SR); T = np.arange(N) / SR; rng = np.random.default_rng(4); out = sys.argv[1]
w_ = wave.open(E.DATA + '/vo.wav'); v = np.frombuffer(w_.readframes(w_.getnframes()), np.int16) / 32768; vo = np.interp(T, np.arange(len(v)) / w_.getframerate(), v); vo = vo / np.abs(vo).max() * .92
def band(lo, hi):
    F = np.fft.rfft(rng.normal(0, 1, N)); f = np.fft.rfftfreq(N, 1 / SR); F *= np.exp(-.5 * (np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / (np.log(hi / lo) / 2)) ** 2); x = np.fft.irfft(F, N); return x / np.abs(x).std() / 3
g = np.arange(0, E.DUR + .05, .01); env = lambda f: np.interp(T, g, np.convolve(np.pad([float(f(t)) for t in g], 4, 'edge'), np.ones(9) / 9, 'valid'))
sh = lambda *k: (lambda t: 1.0 if E.shot(t) in k else 0.0); fx = np.zeros(N)
def hit(t, x, a):
    i = int(t * SR); j = min(N, i + len(x)); fx[i:j] += a * x[:j - i] if 0 <= i < N else 0
def blip(f0, f1, d, k): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR) * np.exp(-t * k) * np.minimum(1, t * 400)
def burst(d, k, lo=2): t = np.arange(int(d * SR)) / SR; return np.convolve(rng.normal(0, 1, len(t)), np.ones(lo) / lo, 'same') * np.exp(-t * k)
swish = lambda t: abs(E.dolly_ep(t)[1]) ** 1.5 * (1 if E.shot(t) in (1, 4, 5) else .45 if E.shot(t) in (10, 11) else 0); fx += .11 * band(350, 2200) * env(swish)
fx += .050 * band(250, 1400) * env(lambda t: C.FIRE(t) * (1 if E.shot(t) == 2 else .7 if E.shot(t) == 3 else 0)); hit(E.T_LIT - .02, burst(.35, 9, 3), .16)
for t in np.arange(E.T_LIT + .2, E.S3, .01):
    if rng.random() < .07: hit(t, burst(.02, 220), rng.uniform(.03, .12))
for t in np.arange(E.S2b, E.S3, .01):
    if rng.random() < .16: f = rng.uniform(180, 520); hit(t, blip(f, f * 1.7, .06, 45), rng.uniform(.02, .07))
c = np.array([C.crank(t) for t in g]) * 10 / (2 * np.pi); n0 = np.floor(c)
for i in np.nonzero(np.diff(n0) > 0)[0]:
    if E.S4 < g[i] < E.S5: hit(g[i], burst(.03, 160, 4) + blip(900, 700, .03, 130)[:len(burst(.03, 160, 4))] * .5, .06)
fx += .085 * band(700, 5000) * env(lambda t: C.FLOW(t) * .5 * (E.shot(t) in (6, 7)))
fx += .075 * band(1500, 9000) * env(lambda t: (1.0 if E.shot(t) == 8 else .42) * E.rainy(t))
for i in range(E.NPULL):
    t0 = E.H0 + (E.H1 - E.H0) * (i + .12) / E.NPULL; d = .32; t = np.arange(int(d * SR)) / SR; hit(t0, np.sin(2 * np.pi * (620 + 120 * t / d) * t + 3 * np.sin(2 * np.pi * 31 * t)) * np.sin(np.pi * t / d) ** 2, .028); hit(t0, burst(.25, 14, 12), .10)
ts = E.w(6, 4) + .33; hit(ts, burst(.5, 9, 3), .13)
for i in range(5): hit(ts + .1 + .07 * i, blip(700 + 130 * i, 1300 + 90 * i, .05, 60), .03)
for t in (.5, .95, 1.5, 2.15): hit(t, blip(900, 1700, .05, 70), .05)
def music():
    m = np.zeros(N); beat = 60 / 92; P = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 52, 55, 64], [55, 59, 62, 67]]; t0 = 0; k = 0
    while t0 < E.DUR:
        ch = P[(k // 4) % 4]
        for j, n in enumerate(ch[:3] if k % 2 == 0 else [ch[3], ch[1]]):
            f = 440 * 2 ** ((n - 69) / 12); t = np.arange(int(1.1 * SR)) / SR; x = (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 3.4) * np.minimum(1, t * 300); i = int((t0 + j * .028) * SR); e = min(N, i + len(x)); m[i:e] += .5 * x[:max(0, e - i)]
        if k % 4 == 0: f = 440 * 2 ** ((ch[0] - 12 - 69) / 12); t = np.arange(int(2.2 * SR)) / SR; x = np.sin(2 * np.pi * f * t) * np.exp(-t * 1.3) * np.minimum(1, t * 200); i = int(t0 * SR); e = min(N, i + len(x)); m[i:e] += .6 * x[:max(0, e - i)]
        t0 += beat; k += 1
    return m / np.abs(m).max()
duck = 1 - .35 * np.clip(np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same') * 9, 0, 1); mix = vo + (.95 * fx + .085 * music()) * duck; f = int(.35 * SR); mix[-f:] *= np.linspace(1, 0, f); mix /= max(1, np.abs(mix).max() / .95)
o = wave.open(out, 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close(); q = lambda x: round(float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)), 1); print('voice', q(vo), 'dB  sounds', q(fx * duck), 'dB  music', q(.085 * music()), 'dB')
