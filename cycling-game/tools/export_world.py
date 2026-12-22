"""street + props + baked light -> assets/world_raw.glb, light textures, world.json   (BAKE=/bake/ or /bakehq/)"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
import pickle, bpy; from mathutils.kdtree import KDTree
from PIL import Image
B = SCRATCH + os.environ.get('BAKE', '/bake/'); D = pickle.load(open(SCRATCH + '/street.pkl', 'rb')); PR = pickle.load(open(SCRATCH + os.environ.get('PROPS', '/props.pkl'), 'rb')); J = json.load(open(SCRATCH + '/tex/materials.json')); SJ = json.load(open(B + 'sun.json'))
sd = np.array(SJ['sun']); E = SJ['E']; SC = np.array(SJ['col']) * E / np.pi; R = 4.0; GR = 4.0; PRr = 7.0; LW = np.array([.2126, .7152, .0722]); SL = SC @ LW
enc = lambda a, r=R: np.sqrt(np.clip(a, 0, r) / r)
def mask(sun, ndl): return np.where(ndl > .03, np.clip((sun @ LW) / (SL * np.maximum(ndl, .06)), 0, 1), 0)
def webp(a, f, q): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(OUT + f, quality=q, method=6); print(f, os.path.getsize(OUT + f) // 1024, 'KB')
class W(GLB):
    def cprim(s, mat, p, n, uv=None, uv1=None, bake=None, tint=None, light=None):
        if mat.split('|')[1] in ('cardark', 'carmetal', 'metal', 'glow'): uv = None
        cols = [zup2yup(p).astype('f4'), zup2yup(n).astype('f4')]; keys = []
        for k, a in (('TEXCOORD_0', uv), ('TEXCOORD_1', uv1), ('_BAKE', bake), ('_TINT', tint), ('_LIGHT', light)):
            if a is not None: keys.append(k); cols.append(a.astype('f4'))
        cols, ix = weld(cols); at = dict(POSITION=s.add(cols[0], mm=True), NORMAL=s.add(cols[1]))
        for k, a in zip(keys, cols[2:]):
            if k in ('_BAKE', '_TINT', '_LIGHT'): a = np.concatenate([a, np.zeros((len(a), 4 - a.shape[1]), 'f4')], 1); at[k] = s.add((np.clip(a, 0, 1) * 255 + .5).astype('u1'), norm=True)
            else: at[k] = s.add(a)
        s.tris = getattr(s, 'tris', 0) + len(ix) // 3; return dict(attributes=at, indices=s.add(ix.astype('u2' if ix.max() < 65535 else 'u4'), 34963), material=s.mat(mat))
G = W(); TRI = [0, 1, 2, 0, 2, 3]; q2t = lambda a: a[:, TRI].reshape(-1, a.shape[-1]); CH = 48
flipv = lambda u: np.stack([u[:, 0], u[:, 1]], 1)          # textures are uploaded bottom-up, so Blender v stays as it is
# ---- lightmapped walls and ground
Q = D['LM']; P = np.array([q[0] for q in Q]); U = np.array([q[1] for q in Q]); T = np.array([q[3] for q in Q], 'f8'); M = np.array([q[2] for q in Q]); uv1 = np.load(B + 'lm_uv.npy').reshape(-1, 4, 2); n = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); ndl = n @ sd
sun = np.load(B + 'lm_sun.npy').astype('f4'); al = np.load(B + 'lm_all.npy').astype('f4'); h, w, _ = sun.shape; nm = np.zeros((h, w), 'f4')
for i in range(len(Q)):
    u0, v0 = uv1[i].min(0); u1, v1 = uv1[i].max(0); x0, x1, y0, y1 = int(u0 * w) - 2, int(u1 * w + 1) + 2, int((1 - v1) * h) - 2, int((1 - v0) * h + 1) + 2; nm[max(y0, 0):y1, max(x0, 0):x1] = max(ndl[i], 0)
half = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3)); amb = np.maximum(al - half(sun), 0); amb = np.minimum(amb, R); sm = mask(sun, nm); webp(enc(amb), 'lm_amb.webp', 92); Image.fromarray((sm * 255 + .5).astype('u1')).save(OUT + 'lm_sun.webp', quality=88, method=6); print('lm_sun', os.path.getsize(OUT + 'lm_sun.webp') // 1024, 'amb mean', amb.mean((0, 1)))
yc = P[:, :, 1].mean(1); keep = P[:, :, 1].max(1) <= 361.6      # the city takes over from here
for m in np.unique(M):
    for c in np.unique(yc[M == m] // CH):
        s = (M == m) & (yc // CH == c) & keep
        if not s.any(): continue
        G.node(f'lm_{m}_{int(c)}', [G.cprim('lm|' + m, q2t(P[s]), np.repeat(n[s], 6, 0), q2t(U[s]), q2t(uv1[s]), tint=np.repeat(T[s], 6, 0))])
# ---- small street parts, light per corner
Q = D['DT']; P = np.array([q[0] for q in Q]); U = np.array([q[1] for q in Q]); T = np.array([q[3] for q in Q], 'f8'); M = np.array([q[2] for q in Q]); n = np.load(B + 'dt_n.npy').astype('f8'); L = np.load(B + 'dt.npy').astype('f8').reshape(-1, 4, 6); amb = np.maximum(L[..., :3] - L[..., 3:], 0); msk = mask(L[..., 3:], (n @ sd)[:, None]); bk = np.concatenate([enc(amb), msk[..., None]], 2)
yc = P[:, :, 1].mean(1); e1 = np.linalg.norm(P[:, 1] - P[:, 0], axis=1); e2 = np.linalg.norm(P[:, 3] - P[:, 0], axis=1); small = (np.minimum(e1, e2) < .135) & ~np.isin(M, ['win', 'glass', 'sign', 'fabric', 'bulb', 'curb']) & (np.maximum(e1, e2) < 6)
far = yc > 316
for m in np.unique(M):
    for c in np.unique(yc[M == m] // CH):
        for sm_ in (False, True):
            s = (M == m) & (yc // CH == c) & (small == sm_) & ~(far & small) & (P[:, :, 1].min(1) < 361.6)
            if s.any(): G.node(f'vc_{m}_{int(c)}' + ('~95' if sm_ else ''), [G.cprim('vc|' + m, q2t(P[s]), np.repeat(n[s], 6, 0), q2t(U[s]), bake=q2t(bk[s]), tint=np.repeat(T[s], 6, 0))])
print('street tris', G.tris); t0 = G.tris
# ---- props
solid = [o for o in PR if o['mat'] != 'leaf' and o['lod'] != 'lo']; BK = pickle.load(open(B + 'props.pkl', 'rb')); far_cut = lambda o: o['lod'] or o['p'][:, 1].mean() > 361.6; near = {}; grp = {}
def corner(o, b):
    b = b.astype('f8'); key = np.concatenate([np.round(o['p'], 3), np.round(o['n'], 1)], 1).astype('f4'); v = np.ascontiguousarray(key).view(np.dtype((np.void, 24))).ravel(); _, inv = np.unique(v, return_inverse=True); c = np.bincount(inv); b = np.stack([np.bincount(inv, b[:, i]) / c for i in range(6)], 1)[inv]     # one light value per shared corner
    return np.concatenate([enc(np.maximum(b[:, :3] - b[:, 3:], 0)), mask(b[:, 3:], o['n'].astype('f8') @ sd)[:, None]], 1)
for o, b in zip(solid, BK):
    assert len(o['p']) == len(b)
    if not far_cut(o): o['b'] = corner(o, b)
PR = [o for o in PR if not far_cut(o) or o['mat'] == 'leaf']; solid = [o for o in solid if not far_cut(o)]     # parked cars are live vehicles
for o in solid:
    if o['lod'] == 'hi': near.setdefault(o['car'], []).append(o)
for o in PR:
    if o['lod'] == 'lo':
        H = near[o['car']]; hp = np.concatenate([q['p'] + q['n'] * .15 for q in H]); hb = np.concatenate([q['b'] for q in H]); st = 3; kd = KDTree(len(hp[::st])); [kd.insert(p, i) for i, p in enumerate(hp[::st].tolist())]; kd.balance(); o['b'] = np.array([np.mean([hb[i * st] for _, i, _ in kd.find_n(p, 4)], 0) for p in (o['p'] + o['n'] * .15).tolist()])
    if o['lod']: grp.setdefault(f"car{o['car']}~{o['lod']}", {}).setdefault(o['mat'], []).append(o)
    elif o['mat'] != 'leaf':
        y = o['p'][:, 1].mean(); far_ = 42 if o['name'] in ('peri', 'cala', 'shrub') else 64 if o['name'] in ('crate', 'chair', 'table', 'bag', 'can', 'box1', 'board', 'bench', 'box3') else 110 if o['name'] == 'pits' else 0
        grp.setdefault(f'pr{far_}_{int(y // 24)}~{far_}' if far_ else f'pr_{int(y // CH)}', {}).setdefault(o['mat'], []).append(o)
for g, d in grp.items(): G.node(g, [G.cprim('vc|' + m, *[np.concatenate([o[k] for o in L]) for k in ('p', 'n', 'uv')], bake=np.concatenate([o['b'] for o in L]), tint=np.concatenate([o['tint'] for o in L]) / (3.2 if m == 'glow' else 1)) for m, L in d.items()])
lv = [o for o in PR if o['mat'] == 'leaf']; LF = np.load(B + 'leaf.npy').astype('f8'); k = 0; ch = {}
for o in lv:
    m = len(o['p']) // 6; l = LF[k:k + m]; k += m; col = l[:, :3] * 1.15 + l[:, 3:] * .62; o['l'] = np.concatenate([enc(np.repeat(col, 6, 0) * o['tint'], 2 * R), np.tile([.0, 0, 1, 0, 1, 1], m)[:, None] * .8 + .2], 1); ch.setdefault(int(o['p'][:, 1].mean() // CH), []).append(o)
for c, L in ch.items(): G.node(f'leaf_{c}', [G.cprim('vc|leaf', *[np.concatenate([o[k] for o in L]) for k in ('p', 'n', 'uv')], light=np.concatenate([o['l'] for o in L]))])
print('prop tris', G.tris - t0); G.save(SCRATCH + '/world_raw.glb')
# ---- light grid, probes, meta
g = np.load(B + 'grid.npy').astype('f8'); a = np.maximum(g[..., :3] - g[..., 3:], 0); Image.fromarray((np.clip(np.concatenate([enc(a, GR), mask(g[..., 3:], sd[2])[..., None]], 2), 0, 1) * 255 + .5).astype('u1')).save(OUT + 'grid.png'); print('grid amb', a[:, 30:42].mean((0, 1)))
PRY = (20, 90, 152, 230)
for i in range(4): webp(enc(np.roll(np.load(B + f'probe{i}.npy').astype('f4'), 0, 1), PRr), f'probe{i}.webp', 90)
hz = np.array(J['horizon']); C = [c for c in json.load(open(SCRATCH + '/colliders.json'))]
meta = dict(textures=J['textures'], mats={k: v.get('rt', {}) for k, v in J['mats'].items()}, lm=dict(amb='lm_amb.webp', sun='lm_sun.webp', range=R), grid=dict(f='grid.png', range=GR, box=[-9, -26, 9, 330]), probes=[dict(f=f'probe{i}.webp', y=y) for i, y in enumerate(PRY)], probeRange=PRr, sky=J['skyrt'], sun=dict(dir=[float(x) for x in sd], E=E, col=SJ['col']), fog=[.92, .86, .76], fogSun=[1.7, 1.25, .80], exposure=.62, colliders=C, stands=json.load(open(SCRATCH + '/stands.json')), sizes={})
json.dump(meta, open(OUT + 'world.json', 'w'), separators=(',', ':'))
