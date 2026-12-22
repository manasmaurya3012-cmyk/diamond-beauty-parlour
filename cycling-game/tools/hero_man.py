"""The player's body: a generic adult man from MakeHuman CC0 data (nobody's likeness). Shared by hero_cloth.py and hero.py"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from human import *
TX = MH + 'textures/'
find = lambda kind, i: next(x for x in CAT[kind] if x['id'] == i)
def _nb(i): f = BASE['faceVerts'].reshape(-1, 4); f = f[(f == i).any(1)]; return np.array([k for k in np.unique(f) if k > 1])
AZ = np.array([0, .42, .66, .80, .92, 1.00, 1.30, 1.40, 1.62, 1.74, 2.4, 3.15]); HL = np.array([8.04, 8.05, 7.99, 7.90, 7.66, 7.20, 7.13, 7.44, 7.44, 7.00, 6.72, 6.62])
def hairline(x, z): return np.interp(np.arctan2(np.abs(x), z - .45), AZ, HL)       # lowest hair at that direction round the head
def man():
    a = macro('male', 'caucasian', 'young', .60, .47, .60); b = macro('male', 'caucasian', 'old', .60, .47, .60); p = a * .72 + b * .28
    for n, w in {'chin/chin-width-incr': .35, 'chin/chin-prominent-incr': .25, 'head/head-rectangular': .35, 'head/head-scale-horiz-decr': .15, 'nose/nose-scale-horiz-decr': .2, 'neck/neck-scale-horiz-incr': .3, 'cheek/l-cheek-bones-incr': .3, 'cheek/r-cheek-bones-incr': .3, 'forehead/forehead-scale-vert-decr': .2, 'eyes/l-eye-height2-decr': .25, 'eyes/r-eye-height2-decr': .25, 'mouth/mouth-scale-horiz-incr': .25, 'mouth/mouth-upperlip-volume-decr': .5, 'mouth/mouth-lowerlip-volume-decr': .55, 'cheek/l-cheek-volume-decr': .45, 'cheek/r-cheek-volume-decr': .45, 'head/head-fat-decr': .25, 'chin/chin-height-incr': .2, 'chin/chin-bones-incr': .35, 'eyes/l-eye-scale-decr': .22, 'eyes/r-eye-scale-decr': .22}.items():
        if n not in TM['targets']: print('no target', n)
        target(n, w, p)
    for i, nb in ((0, 6), (1, 6757)): d = p - POS0; k = _nb(i); p[i] = POS0[i] + d[k].mean(0)      # two entries of the packed targets are padding
    return p
def bl(q): return np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1) * .1     # MakeHuman decimetres, y up -> Blender metres, z up
