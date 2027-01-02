"""Voice + quiet music + the sounds of the things on screen, all made with numpy, tied to the plan. EPISODE=folder python3 bunyi.py mix.wav"""
import sys, wave, math, numpy as np, putar as E
SR = 48000; N = int(E.DUR * SR); T = np.arange(N) / SR; rng = np.random.default_rng(4); TAU = 2 * np.pi; fx = np.zeros(N)
w_ = wave.open(E.DATA + '/vo.wav'); v = np.frombuffer(w_.readframes(w_.getnframes()), np.int16) / 32768; vo = np.interp(T, np.arange(len(v)) / w_.getframerate(), v); vo = vo / np.abs(vo).max() * .92
def band(lo, hi, n):
    F = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR); F *= np.exp(-.5 * (np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / (np.log(hi / lo) / 2)) ** 2); x = np.fft.irfft(F, n); return x / np.abs(x).std() / 3
def put(t, x, a):
    i = int(t * SR); j = min(N, i + len(x)); fx[max(i, 0):j] += a * x[max(0, -i):j - i] if j > max(i, 0) else 0
def blip(f0, f1, d, k): t = np.arange(int(d * SR)) / SR; return np.sin(TAU * np.cumsum(np.linspace(f0, f1, len(t))) / SR) * np.exp(-t * k) * np.minimum(1, t * 400)
def burst(d, k, lo=2): t = np.arange(int(d * SR)) / SR; return np.convolve(rng.normal(0, 1, len(t)), np.ones(lo) / lo, 'same') * np.exp(-t * k)
e5 = E.e5; soft = lambda n: np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (.05 * SR))
def noise(p, lo, hi, amp, f=lambda x: 1.0):
    n = int((p['b'] - p['a']) * SR); g = np.linspace(0, n / SR, int(n / SR * 100) + 2); put(p['a'], band(lo, hi, n) * np.interp(np.arange(n) / SR, g, [float(f(q)) for q in g]) * soft(n), amp)
def every(p, d, fn, t0=0.0, jit=0.0):
    t = p['a'] + t0
    while t < p['b'] - .03: fn(t + rng.uniform(-jit, jit)) if t >= p['a'] else None; t += d
step = lambda t: put(t, burst(.07, 60, 10) + .5 * np.pad(blip(150, 90, .06, 50), (0, int(.07 * SR) - int(.06 * SR))), .26)
crackle = lambda p, a=.08, q=.06, t0=0: [put(t, burst(.02, 220), rng.uniform(.3, 1.2) * a) for t in np.arange(p['a'] + t0, p['b'], .01) if rng.random() < q]
def scene(p):
    s, ev, d = p['show'], p['ev'], p['b'] - p['a']; at = p['a'] + ev
    if s in ('twist_dolly', 'tub_close', 'washday_wide', 'host_wash'): noise(p, 350, 2200, .11 if s != 'host_wash' else .035, lambda x: abs(math.cos(TAU * .78 * (x - ev) + math.pi / 2)) ** 1.5)
    if s == 'show_dolly': put(at - .1, burst(.16, 18, 6), .08)
    if s == 'light_fire': put(at - .02, burst(.35, 9, 3), .16); crackle(p, .09, .07, ev + .2); noise(p, 250, 1400, .05, lambda x: e5((x - ev) / .6))
    if s in ('boil_wash', 'meat_turns', 'baste', 'kitchen_wide', 'host_kitchen', 'dog_waits'): q = .35 if s in ('host_kitchen', 'dog_waits') else 1; crackle(p, .07 * q, .045); noise(p, 250, 1400, .035 * q)
    if s == 'boil_wash': [put(t, blip(f, f * 1.7, .06, 45), rng.uniform(.02, .07)) for t in np.arange(p['a'], p['b'], .01) if rng.random() < .16 for f in [rng.uniform(180, 520)]]
    if s in ('mangle_start', 'squeeze_water', 'washday_wide'): t0 = ev if s == 'mangle_start' else 0; every(p, 1 / 6.2, lambda t: put(t, burst(.03, 160, 4), .05 if s != 'washday_wide' else .025), t0); noise(p, 700, 5000, .07, lambda x: 0 if s == 'washday_wide' else e5((x - ev - .3) / .9) if s == 'mangle_start' else .7 + .6 * e5((x - ev + .2) / .5))
    if s in ('rain_window', 'hang_indoors'): noise(p, 1500, 9000, .075 if s == 'rain_window' else .032)
    if s == 'days_pass': every(p, .95, lambda t: put(t, np.sin(TAU * 1100 * np.arange(int(.05 * SR)) / SR) * np.exp(-np.arange(int(.05 * SR)) / SR * 90), .05), (ev - .25) % .95); every(p, .475, lambda t: put(t, burst(.02, 200), .05), 0)
    if s == 'hang_indoors':
        for i in range(3): h0 = max(.05, ev - .1); t0 = p['a'] + h0 + 1.75 * (i + .12) / 3; n = int(.32 * SR); t = np.arange(n) / SR; put(t0, np.sin(TAU * (620 + 120 * t / .32) * t + 3 * np.sin(TAU * 31 * t)) * np.sin(np.pi * t / .32) ** 2, .028); put(t0, burst(.25, 14, 12), .10)
    if s in ('dog_runs', 'kitchen_wide'): a = .07 if s == 'dog_runs' else .02; every(p, .118, lambda t: put(t, burst(.03, 120, 8), a), 0, .008); every(p, 1.0, lambda t: put(t, blip(310, 250, .22, 14), a * .35), .3)
    if s == 'dog_runs': every(p, .36, lambda t: put(t, band(900, 3500, int(.13 * SR)) * np.hanning(int(.13 * SR)), .035), .1)
    if s in ('baste', 'kitchen_wide'): n = int(1.3 * SR); put(at - .05, band(2500, 9000, n) * np.minimum(1, np.arange(n) / (.08 * SR)) * np.exp(-np.arange(n) / SR * 2.2), .10 if s == 'baste' else .05)
    if s == 'dog_waits': put(at, blip(520, 780, .22, 9), .035)
    if s in ('host_walks', 'carry_pole', 'host_strolls'): every(p, .56, step, .28)
    if s == 'host_runs': every(p, .33, step, .1)
    if s == 'crowd': noise(p, 180, 900, .06, lambda x: 1 + .25 * math.sin(x * 5)); [every(p, .56 + .03 * i, lambda t: put(t, burst(.05, 80, 12), .05), .1 * i) for i in range(5)]
    if s in ('host_street', 'news_boy', 'flower_girl'): every(p, .58, lambda t: put(t, burst(.05, 80, 12), .035), .2); every(p, .61, lambda t: put(t, burst(.05, 80, 12), .025), .45)
    if s == 'tap_window': [put(p['a'] + ev + 2.1 * j + .35 * i, blip(2600, 2350, .09, 55)[:int(.06 * SR)] + .5 * burst(.06, 130), .20) for j in range(-1, 4) for i in range(3) if 0 <= ev + 2.1 * j + .35 * i < d]
    if s == 'sleeper_wakes': [put(p['a'] + ev + o, blip(2600, 2350, .06, 55), .14) for o in (-1.2, -.85, -.5) if ev + o > 0]; put(at - .08, burst(.28, 16, 3), .09)
    if s == 'lamp_lit': put(at - .04, burst(.5, 8, 9), .38); noise(p, 400, 1600, .04, lambda x: e5((x - ev) / .5))
    if s == 'lamp_out': put(at - .03, burst(.2, 22, 14), .14)
    if s == 'news_boy': every(p, 1 / 1.8, lambda t: put(t, band(2500, 9000, int(.14 * SR)) * np.hanning(int(.14 * SR)), .045), ev % .55)
    if s == 'flower_girl': put(at - .3, band(1500, 6000, int(.3 * SR)) * np.hanning(int(.3 * SR)), .04)
for p in E.PLAN: scene(p); p['set'] == 'street' and noise(p, 110, 520, .030, lambda x: 1 + .3 * math.sin((x + p['a']) * 1.3))
def music():
    m = np.zeros(N); beat = 60 / 92; P = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 52, 55, 64], [55, 59, 62, 67]]; t0 = 0; k = 0
    while t0 < E.DUR:
        ch = P[(k // 4) % 4]
        for j, n in enumerate(ch[:3] if k % 2 == 0 else [ch[3], ch[1]]): f = 440 * 2 ** ((n - 69) / 12); t = np.arange(int(1.1 * SR)) / SR; x = (np.sin(TAU * f * t) + .35 * np.sin(2 * TAU * f * t) + .12 * np.sin(3 * TAU * f * t)) * np.exp(-t * 3.4) * np.minimum(1, t * 300); i = int((t0 + j * .028) * SR); e = min(N, i + len(x)); m[i:e] += .5 * x[:max(0, e - i)]
        if k % 4 == 0: f = 440 * 2 ** ((ch[0] - 12 - 69) / 12); t = np.arange(int(2.2 * SR)) / SR; x = np.sin(TAU * f * t) * np.exp(-t * 1.3) * np.minimum(1, t * 200); i = int(t0 * SR); e = min(N, i + len(x)); m[i:e] += .6 * x[:max(0, e - i)]
        t0 += beat; k += 1
    return m / np.abs(m).max()
duck = 1 - .35 * np.clip(np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same') * 9, 0, 1); mix = vo + (.95 * fx + .085 * music()) * duck; f = int(.35 * SR); mix[-f:] *= np.linspace(1, 0, f); mix /= max(1, np.abs(mix).max() / .95)
o = wave.open(sys.argv[1], 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close(); q = lambda x: round(float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)), 1); print('voice', q(vo), 'dB  sounds', q(fx * duck), 'dB  music', q(.085 * music()), 'dB')
