"""Meshes, poses and camera for toon.c. Units: character 650 high, x = his left, y up, z = forward."""
import ctypes, math, numpy as np, os
_L = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libtoon.so'))
fp = np.ctypeslib.ndpointer(np.float32, flags='C'); ip = np.ctypeslib.ndpointer(np.int32, flags='C'); cf, ci = ctypes.c_float, ctypes.c_int
MAT = np.dtype([(k, 'f4') for k in 'r g b tr tg tb tex_amt tex_scale lit line crease gloss'.split()] + [('tex', 'i4'), ('tex2', 'i4')])
_L.render.argtypes = [ci, ci, cf, cf, cf, ci, ci, fp, fp, fp, ip, ip, ip, ctypes.c_void_p, fp, ci, fp, cf, fp, cf, cf, fp, ci, fp]; _L.set_tex.argtypes = [ci, ci, ci, fp]
V = lambda *a: np.array(a, float)
unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def rot(v, ax, a): ax = unit(np.asarray(ax, float)); v = np.asarray(v, float); return v * math.cos(a) + np.cross(ax, v) * math.sin(a) + np.outer(v @ ax, ax).reshape(v.shape) * (1 - math.cos(a))
def Rm(ax, a): return rot(np.eye(3), ax, a).T            # column matrix: p' = R p
def cr(P, n):
    """Catmull-Rom through rows of P, n samples."""
    P = np.asarray(P, float); m = len(P) - 1; u = np.linspace(0, m, n); i = np.minimum(u.astype(int), m - 1); t = (u - i)[:, None]; g = lambda k: P[np.clip(i + k, 0, m)]
    a, b, c, d = g(-1), g(0), g(1), g(2); return b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
TEXN = {}
def texture(name, arr):                # premultiplied no: rgba float 0..1
    k = TEXN.setdefault(name, len(TEXN)); a = np.ascontiguousarray(arr, np.float32); _L.set_tex(k, a.shape[1], a.shape[0], a); return k
def surf_tex(name, s):                 # cairo ARGB surface -> straight alpha
    s.flush(); a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(s.get_height(), s.get_width(), 4).astype(np.float32) / 255; al = a[..., 3:]; rgb = a[..., 2::-1] / np.maximum(al, 1e-4); return texture(name, np.concatenate([rgb, al], -1))

class Scene:
    def __init__(s): s.P, s.N, s.U, s.T, s.M, s.I, s.dec, s.nv, s.mats, s.mk = [], [], [], [], [], [], [], 0, [], {}; s.eye = None; s.xf = [(np.eye(3), np.zeros(3))]
    def mat(s, name, col=None, back=None, tex=None, amt=1, scale=1 / 256, lit=1, line=1, crease=0, gloss=.10, tex2=None):
        if name not in s.mk:
            b = back or tuple(.55 * c for c in col[:3]); s.mk[name] = len(s.mats); s.mats.append(tuple(col[:3]) + tuple(b[:3]) + (amt, scale, lit, line, crease, gloss, TEXN.get(tex, -1), TEXN.get(tex2, -1)))
        return s.mk[name]
    def push(s, R=np.eye(3), t=(0, 0, 0)): R0, t0 = s.xf[-1]; s.xf.append((R0 @ R, R0 @ np.asarray(t, float) + t0))
    def pop(s): s.xf.pop()
    def add(s, P, N, U, T, mat, iid, decal=False):
        R, t = s.xf[-1]; P = np.asarray(P, float).reshape(-1, 3) @ R.T + t; N = np.asarray(N, float).reshape(-1, 3) @ R.T; T = np.asarray(T, np.int32).reshape(-1, 3)
        s.P.append(P); s.N.append(N); s.U.append(np.asarray(U, float).reshape(-1, 2)); (s.dec if decal else s.T).append((T + s.nv, mat, iid)); s.nv += len(P)
    def grid(s, G, mat, iid, U=None, wrap=False, flip=False, decal=False, caps=(False, False)):
        """G: rows x columns x 3 points. wrap closes the columns."""
        G = np.asarray(G, float); r, c = G.shape[:2]
        if wrap: G = np.concatenate([G, G[:, :1]], 1); c += 1
        du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0)
        if wrap: du[:, 0] = du[:, -1] = (G[:, 1] - G[:, -2]) / 2
        N = np.cross(du, dv); bad = np.linalg.norm(N, axis=-1) < 1e-7
        if bad.any(): ctr = G.mean((0, 1)); alt = np.cross(du, np.gradient(G, axis=0)); N[0][bad[0]] = (G[0] - G[min(3, r - 1)].mean(0))[bad[0]] * (1 if not flip else -1); N[-1][bad[-1]] = (G[-1] - G[max(-4, -r)].mean(0))[bad[-1]] * (1 if not flip else -1)
        N = unit(N) * (-1 if flip else 1)
        if U is None:
            a = np.concatenate([np.zeros((r, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=-1), 1)], 1); k = a[:, -1:].max() / 1.0; u = np.linspace(0, 1, c)[None] * np.ones((r, 1)) * k
            v = np.concatenate([np.zeros((1, c)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=-1), 0)], 0).mean(1, keepdims=True) * np.ones((1, c)); U = np.stack([u, v], -1)
        i = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)[None]).ravel(); T = np.concatenate([np.stack([i, i + 1, i + c], 1), np.stack([i + 1, i + c + 1, i + c], 1)])
        s.add(G, N, U, T, mat, iid, decal)
        for k, on in zip((0, -1), caps):
            if on: ring = G[k][:-1] if wrap else G[k]; ctr = ring.mean(0); m = len(ring); n = np.cross(ring[m // 3] - ring[0], ring[2 * m // 3] - ring[0]); q = ctr - G[1 if k == 0 else -2].mean(0); n = unit(n) * (1 if n @ q > 0 else -1); s.add(np.vstack([ctr, ring]), np.tile(n, (m + 1, 1)), np.vstack([ctr, ring])[:, [0, 2]], [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)], mat, iid)
    def tube(s, C, R, mat, iid, n=20, rn=24, up=(0, 0, 1), squash=None, round_=(False, False), smooth=True, decal=False, sq=2.0):
        """Limb along the points C with radii R (one each or (side, front) pairs); up = where angle 0 points."""
        C = np.asarray(C, float); R = np.asarray(R, float); R = np.stack([R, R], 1) if R.ndim == 1 else R
        if smooth and len(C) > 2: C, R = cr(C, rn), cr(R, rn)
        else: u = np.linspace(0, len(C) - 1, rn); k = np.arange(len(C)); C = np.stack([np.interp(u, k, C[:, j]) for j in range(3)], 1); R = np.stack([np.interp(u, k, R[:, j]) for j in range(2)], 1)
        for e, on in zip((0, -1), round_):
            if on:                     # hemispherical end
                d = unit(C[0] - C[1]) if e == 0 else unit(C[-1] - C[-2]); a = np.linspace(.06, 1.35, 6); c0, r0 = C[e], R[e]; cc = c0 + d * (np.cos(a) * r0.mean())[:, None]; rr_ = np.sin(a)[:, None] * r0
                C, R = (np.vstack([cc, C]), np.vstack([rr_, R])) if e == 0 else (np.vstack([C, cc[::-1]]), np.vstack([R, rr_[::-1]]))
        T = unit(np.gradient(C, axis=0)); A = np.zeros_like(C); a = np.asarray(up, float); 
        for i in range(len(C)): a = a - T[i] * (a @ T[i]); a = a / (np.linalg.norm(a) + 1e-9); A[i] = a
        B = np.cross(A, T); th = np.linspace(0, 2 * math.pi, n, endpoint=False); ct, st = np.cos(th), np.sin(th)
        if sq != 2: k = (np.abs(ct) ** sq + np.abs(st) ** sq) ** (-1 / sq); ct, st = ct * k, st * k
        G = C[:, None] + A[:, None] * ct[None, :, None] * R[:, 1, None, None] + B[:, None] * st[None, :, None] * R[:, 0, None, None]
        s.grid(G, mat, iid, wrap=True, caps=(not round_[0], not round_[1]), decal=decal, flip=True); return C, A, B, R
    def ball(s, c, r, mat, iid, R=np.eye(3), n=18, lat=(0, math.pi), decal=False):
        """Ellipsoid (or a cap of one around +y of R)."""
        r = np.ones(3) * r; a = np.linspace(lat[0] + 1e-3, lat[1] - 1e-3, max(5, n // 2 + 1)); b = np.linspace(0, 2 * math.pi, n + 1); D = np.stack([np.sin(a)[:, None] * np.sin(b), np.cos(a)[:, None] * np.ones_like(b), np.sin(a)[:, None] * np.cos(b)], -1); G = D * r
        U = np.stack([b[None] * np.ones((len(a), 1)) * r[0], a[:, None] * np.ones_like(b) * r[1]], -1); N = unit(D / r); m = len(b); i = (np.arange(len(a) - 1)[:, None] * m + np.arange(m - 1)[None]).ravel()
        s.add(G.reshape(-1, 3) @ R.T + np.asarray(c), N.reshape(-1, 3) @ R.T, U, np.concatenate([np.stack([i, i + 1, i + m], 1), np.stack([i + 1, i + m + 1, i + m], 1)]), mat, iid, decal)
    def ink(s, pts, w, normal, mat=None, n=None, taper=True, lift=.6):
        """Drawn line lying on a surface. normal: one direction or one per point."""
        P = np.asarray(pts, float); n = n or max(6, 5 * len(P)); Q = cr(P, n) if len(P) > 2 else P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]; N = np.asarray(normal, float); N = np.tile(N, (n, 1)) if N.ndim == 1 else unit(cr(N, n)); T = unit(np.gradient(Q, axis=0)); B = np.cross(N, T)
        W = (w / 2) * (np.sin(np.linspace(.18, math.pi - .18, n)) ** .7 if taper else np.ones(n)); G = np.stack([Q + N * lift - B * W[:, None], Q + N * lift + B * W[:, None]], 1); s.grid(G, s.mat('inkline', (.125, .08, .07), lit=0, line=0) if mat is None else mat, 0, decal=True, flip=True)
    def render(s, W, H, cam, light=(-.55, .72, .62), ss=2, sun=None, shadow=1536, box=None, lw=1.75, tones=None, fog=None, bg=None):
        """cam: (eye, target, focal length in image widths, roll). light: direction towards the light, world."""
        eye, tgt, fl, roll = cam; eye, tgt = np.asarray(eye, float), np.asarray(tgt, float); fw = unit(tgt - eye); up = V(0, 1, 0) if abs(fw[1]) < .995 else V(0, 0, 1) * (-np.sign(fw[1]) * -1); r = unit(np.cross(fw, up)); u = np.cross(r, fw)
        if roll: r, u = r * math.cos(roll) + u * math.sin(roll), u * math.cos(roll) - r * math.sin(roll)
        R = np.stack([r, u, fw]); P = np.concatenate(s.P); Pc = (P - eye) @ R.T; Nc = np.concatenate(s.N) @ R.T; L = unit(np.asarray(light, float)); Lc = R @ L
        lst = s.T + s.dec; T = np.concatenate([a for a, _, _ in lst]); M = np.concatenate([np.full(len(a), m) for a, m, _ in lst]); I = np.concatenate([np.full(len(a), i) for a, _, i in lst]); nm = sum(len(a) for a, _, _ in s.T)
        ctr, rad = box if box else ((P.min(0) + P.max(0)) / 2, np.linalg.norm(P.max(0) - P.min(0)) / 2); a1 = unit(np.cross(V(0, 1, .01), L)); a2 = np.cross(L, a1); k = shadow / 2 / rad   # shadow map frame
        A = np.stack([a1 * k, a2 * k, -L]); b = np.array([shadow / 2, shadow / 2, 0]) - A @ np.asarray(ctr); SM = np.concatenate([A @ R.T, (A @ eye + b)[:, None]], 1)
        w, h = W * ss, H * ss; out = np.zeros((H, W, 4), np.float32); s.depth = np.zeros((H, W), np.float32); _L.set_depth(s.depth.ctypes.data_as(ctypes.c_void_p)); F = lambda a: np.ascontiguousarray(a, np.float32); J = lambda a: np.ascontiguousarray(a, np.int32); tones = tones or ((.56, .46, .58), (1.06, 1.02, .96), (1, .86, .62)); m = np.array(s.mats, MAT)
        _L.render(w, h, fl * w, w / 2, h / 2, len(T), nm, F(Pc), F(Nc), F(np.concatenate(s.U)), J(T), J(M), J(I), m.ctypes.data, F(Lc), shadow, F(SM), 3.0, F(np.ravel(tones)), lw, fog[0] if fog else 0, F(fog[1] if fog else (0, 0, 0)), ss, out)
        if bg is not None: out[..., :3] = out[..., :3] + bg * (1 - out[..., 3:]); out[..., 3] = 1
        return np.clip(out, 0, 1)
