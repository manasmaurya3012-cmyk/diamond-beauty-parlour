"""The player's body: a MakeHuman CC0 body with its face sliders set in hero_face.json. Shared by hero_cloth.py and hero.py"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from human import *
TX = MH + 'textures/'
find = lambda kind, i: next(x for x in CAT[kind] if x['id'] == i)
AZ = np.array([0, .42, .66, .80, .92, 1.00, 1.30, 1.40, 1.62, 1.74, 2.4, 3.15]); HL = np.array([8.04, 8.05, 7.99, 7.90, 7.66, 7.20, 7.13, 7.44, 7.44, 7.00, 6.72, 6.62])
def hairline(x, z): return np.interp(np.arctan2(np.abs(x), z - .45), AZ, HL)       # lowest hair at that direction round the head
def headscale(p, s):       # the whole head, in proportion, eased in up the neck
    t = np.clip((POS0[:, 1] + .3 * (POS0[:, 2] - .1) - 5.7) / .75, 0, 1); t = (t * t * (3 - 2 * t) * (np.abs(POS0[:, 0]) < 1.4))[:, None]; c = p[META['joints']['head____head']].mean(0); return p + (c - p) * (1 - s) * t
FACE = json.load(open(__file__.rsplit('/', 1)[0] + '/hero_face.json'))      # slider weights, found by matching measured proportions
def man():
    p = macro('male', 'caucasian', 'young', .58, .42, .42) * .9 + macro('male', 'caucasian', 'old', .58, .42, .42) * .1
    for n, w in FACE['w'].items(): target(n, w, p)
    p = headscale(p, FACE['head'])
    return p
_HV = np.where((POS0[:, 1] > 5.2) & (np.abs(POS0[:, 0]) < 1.6))[0]
def ref(p):       # maps points on this man's head back to the standard head, where the hairline and beard are drawn
    from scipy.spatial import cKDTree
    kd = cKDTree(p[_HV]); d = (POS0 - p)[_HV]
    def f(q): dd, ii = kd.query(q, k=5); w = 1 / (dd + .01) ** 2; return q + (d[ii] * w[..., None]).sum(-2) / w.sum(-1)[..., None]
    return f
def bl(q): return np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1) * .1     # MakeHuman decimetres, y up -> Blender metres, z up
