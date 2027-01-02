import subprocess, time; import street as ST; from street import *; import gait
FOG = (17000, (.78, .54, .47)); YY, XX = np.mgrid[0:1920, 0:1080]; VIG = (1 - .38 * np.clip((np.hypot((XX - 540) / 1080, (YY - 900) / 1920) - .30) / .42, 0, 1) ** 1.6)[..., None].astype(np.float32)
blink = lambda t: max([0] + [1 - abs(t - b) / .10 for b in (.7, 2.9, 5.3, 8.3, 11.2, 14.0, 16.8)])
def figure(s, t, log=None, mo=None):
    Q = gait.frame(t); r, m, b = Q['run'], Q['move'], Q['brt']; s0 = gait.swing(t); ft = [Q['feet'][k][:4] for k in 'nf']
    man(s, pelvis=(Q['x'], 295 - Q['drop'] + .8 * b * (1 - m), 0), yaw=math.pi / 2, hipyaw=s0 * math.radians(7 + 3 * r), lean=Q['lean'], side=0, twist=-s0 * (.13 + .09 * r), headr=(s0 * (.08 + .05 * r), -.62 * Q['lean'] + .012 * math.sin(2 * math.pi * gait.at(gait.K, t - .05)) * m, 0), arms=Q['arms'], feet=ft, hips=[Q['hips']['n'], Q['hips']['f']],
        hem=(Q['hem'] * 1.3, 0), shrug=(1.2 * b * (1 - m), 1.2 * b * (1 - m)), face=dict(squint=max(0, blink(t)), smile=.8 - .5 * r, brow=.2 + .3 * r, mouth=.30 * r * (.6 + .4 * math.sin(math.pi * gait.at(gait.K, t))) if mo is None else mo), log=log); return Q
CX = gait.gs(gait.X, .30)
def shots(t):
    """-> camera, towards the light, opposite terrace standing?"""
    x = gait.at(CX, t); side = lambda d=0: ((x + d, 420, 2750), (x + d, 462, 0), 2.75, 0)
    for a, b, c, L, so in ((0, 4.6, side(60), (.42, .8, .85), False), (4.6, 6.5, ((x + 1300, 360, 170), (x + 20, 410, 75), 1.45, 0), (.75, .8, .5), True), (6.5, 9.9, side(60), (.42, .8, .85), False), (9.9, 11.3, ((x - 1300, 560, 260), (x + 150, 430, 95), 1.45, 0), (-.8, .8, .4), True), (11.3, 12.7, ((x + 620, 1750, 620), (x + 40, 200, 20), 1.5, 0), (-.5, 1, .4), True), (12.7, 13.8, ((x + 1050, 60, 130), (x + 20, 480, 60), 1.3, 0), (.6, .8, .7), True), (13.8, 99, side(40), (.42, .8, .85), False)):
        if a <= t < b: return c, L, so
def frame(t, Wd=1080, Hd=1920, ss=2, log=None):
    cam, L, so = shots(t); s = Scene(); s.eye = cam[0]; Q = figure(s, t, log); ex = cam[0][0]; x = Q['x']; fwd = np.sign(cam[1][0] - ex) if so else 0; x0, x1 = (x - 1900, x + 1900) if not so else ((min(ex, x) - (15000 if fwd < 0 else 500), max(ex, x) + (15000 if fwd > 0 else 500)) if cam[0][1] < 900 else (x - 3500, x + 3500)); street(s, x0, x1, t, so, fwd if so else 0)
    I = s.render(Wd, Hd, cam, light=L, ss=ss, box=(V(x, 300, 0), 900), shadow=1800, fog=FOG, lw=1.6, bg=sky(Wd, Hd, cam), tones=((.50, .42, .60), (1.03, .97, .92), (1, .80, .52)))[..., :3]
    I = lamp_glow(I, cam, x0, x1, so, s.depth); return np.clip(I * (VIG if Wd == 1080 else 1), 0, 1)
if __name__ == '__main__':
    textures2()
    if sys.argv[1] == 'part':
        k0, kn = int(sys.argv[2]), int(sys.argv[3]); N = int(16.9 * 30); log = []; ff = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p p{k0:02d}.mp4'.split(), stdin=subprocess.PIPE)
        for i in range(N * k0 // kn, N * (k0 + 1) // kn): ff.stdin.write((frame(i / 30, log=log) * 255).astype(np.uint8).tobytes())
        ff.stdin.close(); ff.wait(); print('part', k0, 'legs reach', all(log))
    else:
        from PIL import Image
        for i, t in enumerate(sys.argv[1:]): a = time.time(); I = frame(float(t), 540, 960); print(t, round(time.time() - a, 2), 's'); Image.fromarray((I * 255).astype(np.uint8)).save(f'f{i}.png')
        n = len(sys.argv) - 1; o = Image.new('RGB', (544 * min(4, n), 964 * ((n + 3) // 4))); [o.paste(Image.open(f'f{i}.png'), (544 * (i % 4), 964 * (i // 4))) for i in range(n)]; o.save('z.png')
