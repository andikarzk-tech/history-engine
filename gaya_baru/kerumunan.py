"""A busy street. python3 kerumunan.py N t1 t2 ...  |  N part A B out.mp4  |  waktu (how long 1, 5 and 15 people take)"""
import sys, time, subprocess; import street as ST; from street import *; import man as MAN; from orang import *; from jalan3 import FOG, VIG
import random
ADULT = ['tukang_cuci', 'saudagar', 'nyonya', 'kuli']; KID = ['gadis_bunga', 'penjual_koran']; XC = 2 * HW + GAP + 900
def crowd(N):
    """[(name, lane, start, direction, phase, speed)]; the host is always the first."""
    r = random.Random(5); L = [('tuan_rumah', -400, 0, 1, .0, .95)]; lanes = [(-600, -1, .88), (-205, 1, .97), (-400, 1, .95), (90, -1, .9), (330, 1, 1.0)]; base = ['tukang_cuci', 'gadis_bunga', 'saudagar', 'nyonya', 'penjual_koran', 'kuli']; slot = {-600: 420, -205: 330, -400: -560, 90: 150, 330: -500}
    for i in range(N - 1):
        n = base[i % 6]; n = n if i < 6 else variant(n, i); z, to, v = lanes[i % 5]; L.append((n, z + r.uniform(-18, 18), slot[z], to, r.random(), v)); slot[z] -= r.uniform(560, 800)
    return L
def frame(t, N, Wd=1080, Hd=1920, ss=2):
    s = Scene(); x = XC + 262 * (t - 3); cam = ((x + 1180, 620, 700), (x - 40, 400, -250), 1.5, 0); s.eye = np.array(cam[0], float); a = time.time()
    for i, (n, z, x0, to, ph, pace) in enumerate(crowd(N)):
        q = CAST[n]['size']; u = ph + pace / q * t / 1.12; u0 = ph + pace / q * 3 / 1.12; d0 = walking(u0)[0] * CAST[n]['size']; stroll(s, n, u, XC + x0 - to * d0, z, y=KH if z < ZN + KERB else 0, to=to, who=i, face=dict(smile=.7 if i % 3 else .3, brow=.2 + .1 * (i % 4), squint=max(0, 1 - abs((t + i * .77) % 3.1 - .3) / .09)))
    b = time.time(); street(s, x - 9000, x + 2300, t, True, -1); I = s.render(Wd, Hd, cam, light=(.55, .8, .75), ss=ss, box=(V(x - 300, 400, -150), 1900), shadow=3072, fog=FOG, lw=1.6, bg=sky(Wd, Hd, cam), tones=((.50, .42, .60), (1.03, .97, .92), (1, .80, .52)))[..., :3]; c = time.time()
    return np.clip(lamp_glow(I, cam, x - 9000, x + 2300, True, s.depth) * (VIG if Wd == 1080 else 1), 0, 1), b - a, c - b
if __name__ == '__main__':
    textures2(); MAN.textures()
    if sys.argv[1] == 'waktu':
        for N in (1, 5, 15, 30):
            T = [frame(2 + .7 * k, N)[1:] for k in range(3)]; print(N, 'orang: bentuk %.2f s, gambar %.2f s per frame' % tuple(np.median(np.array(T), 0)), flush=True)
    elif len(sys.argv) > 2 and sys.argv[2] == 'part':
        N, a, b, out = int(sys.argv[1]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; ff = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p {out}'.split(), stdin=subprocess.PIPE)
        for i in range(a, b): ff.stdin.write((frame(i / 30, N)[0] * 255).astype(np.uint8).tobytes())
        ff.stdin.close(); ff.wait(); print(out)
    else:
        from PIL import Image; out = [Image.fromarray((frame(float(t), int(sys.argv[1]), 540, 960)[0] * 255).astype(np.uint8)) for t in sys.argv[2:]]; o = Image.new('RGB', (544 * len(out), 960)); [o.paste(p, (544 * i, 0)) for i, p in enumerate(out)]; o.save('y.png')
