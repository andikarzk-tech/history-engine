"""People of the town. One body, many choices: cast(name) gives the look; person() stands one of them somewhere."""
import numpy as np, math; from toon import *; from man import man, look, HOST; import arm3d
CAST = dict(
    tuan_rumah=HOST,
    penghuni=look(wear='nightshirt', dress='#eee6d4', neck='frill', hat='nightcap', cap='#dfe3ea', cap_tex='stripe', hairdo='bald', hair='#c9c4ba', beard='mutton', age=1.0, belly=12, wide=1.04, jaw=.96, cheek=1.5, nose=1.12, skirt_y=-215, flare=.62, skin='#f2c3a0', iris='#3f5f78', iris2='#6f93ad', shirt='#f4efe2'),
    tukang_cuci=look(wear='dress', dress='#5d7896', dress_tex='stripe', apron_on=1, neck='none', hat='bonnet', scarf='#8c3b3f', scarf_tex='linen', hairdo='bun', hair='#8a4b27', beard='none', wide=1.12, belly=14, bust=15, hips=13, limb=1.12, cheek=4, jaw=1.05, nose=.76, brow=.6, lips=.8, eyes=1.04, lash=1, size=.95, rosy=1.0, skin='#f3c19c', boot='#4a3528'),
    saudagar=look(wear='coat', coat='#3d4152', vest='#8a3038', pants='#5b5a62', pants_tex='stripe', neck='tie', scarf='#2b2b36', scarf_tex='linen', hat='top', cap='#33313a', cap_tex='wool', hairdo='short', hair='#d8d3c8', beard='mutton', belly=30, wide=1.10, limb=1.06, cheek=3.5, jaw=1.10, nose=1.10, age=.8, boot='#2e2724', iris='#4a6a52', iris2='#7a9a78'),
    gadis_bunga=look(wear='dress', dress='#a9595a', dress_tex='linen', shawl=1, coat='#6f7c58', coat_tex='check', neck='none', hat='none', hairdo='braids', hair='#a35a2a', scarf='#3f7fa0', scarf_tex='linen', beard='none', size=.70, head=1.42, eyes=1.16, nose=.56, brow=.5, lash=1, lips=.5, jaw=1.02, cheek=7, skull=1.04, wide=.88, limb=.84, skirt_y=-176, freckles=1, pants='#e9dfca', boot='#5a3d2a', iris='#3f6f4a', iris2='#6ea072'),
    penjual_koran=look(wear='vest', vest='#4f5d73', shirt='#e6dcc4', pants='#7a6248', neck='scarf', scarf='#d08a2e', scarf_tex='linen', hat='cap', cap='#6d5a48', hair='#2f2320', beard='none', size=.78, head=1.34, eyes=1.10, nose=.64, brow=.75, jaw=1.02, cheek=5.5, skull=1.03, wide=.90, limb=.88, freckles=1, skin='#edb98c'),
    nyonya=look(wear='dress', dress='#6a4a78', dress_tex='wool', neck='frill', shirt='#f4ecdc', hat='straw', cap='#d9bd82', cap_tex='linen', scarf='#7a3350', scarf_tex='linen', hairdo='bun', hair='#2e2019', beard='none', waist=11, bust=9, hips=9, wide=.90, limb=.86, jaw=.90, nose=.62, brow=.5, eyes=1.10, cheek=1.5, lash=1, lips=1.0, size=.95, rosy=.6, skin='#f5cfb2', iris='#4b3a7a', iris2='#7c69ad'),
    kuli=look(wear='vest', vest='#6b4a33', shirt='#c9bfa8', pants='#4a4f57', apron_on=1, apron='#8a6a48', neck='scarf', scarf='#2f6b62', hat='bowler', cap='#4a3c34', cap_tex='wool', hairdo='short', hair='#241915', beard='full', wide=1.14, limb=1.16, jaw=1.12, nose=1.06, skin='#8f5c3c', iris='#3a2414', iris2='#6a4526', rosy=.35, boot='#3c2c22'),
)
def person(s, name, x, z, y=0.0, facing=0.0, who=0, **k):
    """Stands a member of the cast at (x, y, z) on the ground, facing = its heading; lengths in the pose are in the host's measure."""
    L = CAST[name]; q = L['size']; s.push(np.eye(3) * q @ Rm((0, 1, 0), facing), (x, y, z)); r = man(s, who=who, L=L, **k); s.pop(); return r
# ---------- walking, for anyone ----------
def gait_with(plan, T):
    import re, os, types; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gait.py')).read(); src = re.sub(r'PLAN = \[.*?\]\n', 'PLAN = ' + repr(plan) + '\n', src, count=1, flags=re.S); src = re.sub(r'T = [\d.]+; GRID', f'T = {T}; GRID', src, count=1); m = types.ModuleType('gait_c'); exec(compile(src, 'gait_c', 'exec'), m.__dict__); return m
_W = {}
def stride():
    if not _W: G = gait_with([(1.05, 0), (.66, 105), (.58, 150)] + [(.56, 160)] * 13 + [(.60, 70), (.60, 0)], 11.5); _W.update(G=G, ta=float(G.M[6]), per=1.12, len=320.0, x0=G.at(G.X, float(G.M[6])))
    return _W
def walking(u, arms=None, face=None):
    """u = number of walking cycles so far. -> (distance covered, pose for person(); he faces +x)"""
    w = stride(); G = w['G']; tt = w['ta'] + (u % 1) * w['per']; Q = G.frame(tt); s0 = G.swing(tt); o = V(Q['x'], 0, 0); ft = [(f[0] - o,) + tuple(f[1:4]) for f in (Q['feet'][k] for k in 'nf')]; A = [a if b is None else b for a, b in zip(Q['arms'], arms or (None, None))]
    return Q['x'] - w['x0'] + math.floor(u) * w['len'], dict(pelvis=(0, 295 - Q['drop'], 0), yaw=math.pi / 2, hipyaw=s0 * .12, lean=Q['lean'], twist=-s0 * .13, headr=(s0 * .08, -.62 * Q['lean'], 0), arms=A, feet=ft, hips=[Q['hips']['n'] - o, Q['hips']['f'] - o], hem=(Q['hem'] * 1.3, 0), face=face or dict(smile=.6))
def stroll(s, name, u, x, z, y=0.0, to=1, who=0, **k):
    """Walks along the street: to = +1 or -1."""
    d, P = walking(u, **k); q = CAST[name]['size']; person(s, name, x + to * d * q, z, y=y, facing=0 if to > 0 else math.pi, who=who, **P)
# ---------- more people from the same seven: other colours, hats, hair ----------
COATS = '#4d5a4a #5a4a60 #6d4a3a #45505f #7a6a4c #513f3a'.split(); DRESS = '#6b7f5a #8a5a4a #4f6a7c #7c6a8a #93704a #5a6a70'.split(); HAIRS = '#3a2a20 #8a4b27 #b98a4a #2a201c #6f6a64 #a35a2a'.split(); SKINS = '#f3c19c #e9b48c #c98d62 #f5cfb2 #8f5c3c #f0bd94'.split(); CLOTH = '#c9352d #2f6b62 #d08a2e #3f7fa0 #7a3350 #6a7a3a'.split()
def variant(name, seed):
    import random; r = random.Random(f'{name}{seed}'); new = f'{name}~{seed}'; B = CAST[name]; L = dict(B); c = lambda l: hx_(r.choice(l)); L.update(coat=c(COATS), dress=c(DRESS), vest=c(COATS), pants=c(COATS) if B['wear'] != 'dress' else B['pants'], scarf=c(CLOTH), skin=c(SKINS), wide=B['wide'] * r.uniform(.94, 1.07), size=B['size'] * r.uniform(.95, 1.03), nose=B['nose'] * r.uniform(.85, 1.15), jaw=B['jaw'] * r.uniform(.94, 1.08), cap=c(COATS) if B['hat'] in ('cap', 'bowler') else B['cap'])
    if B['age'] < .5: L['hair'] = c(HAIRS)
    if B['wear'] in ('coat', 'vest') and B['size'] > .9: L['beard'] = r.choice(['none', 'handlebar', 'full', 'mutton', 'walrus']); L['hat'] = r.choice(['cap', 'bowler', 'top', 'bowler']) if B['wear'] == 'coat' else r.choice(['cap', 'bowler'])
    if B['wear'] == 'dress' and B['size'] > .9: L['hat'] = r.choice(['bonnet', 'kerchief', 'straw', 'none'])
    CAST[new] = L; return new
from man import hx as hx_
