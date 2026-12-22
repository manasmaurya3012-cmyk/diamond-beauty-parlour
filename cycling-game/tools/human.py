"""Builds clothed humans from MakeHuman CC0 data with numpy + Blender (decimate only)."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from PIL import Image
META, BASE = load_pack(MH + 'base.pack'); TM, TG = load_pack(MH + 'targets.pack')
POS0 = BASE['positions'].reshape(-1, 3).astype('f8')
BN = [b['name'] for b in META['bones']]; BD = {b['name']: b for b in META['bones']}
CAT = json.load(open(MH + 'catalog.json'))
NV = len(POS0)
W = np.zeros((NV, len(BN)))
for i in range(NV):
    a, b = BASE['wOff'][i], BASE['wOff'][i + 1]; W[i, BASE['wBone'][a:b]] += BASE['wVal'][a:b]
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
OBJ = '/home/user/makehumancommunity/makehuman/makehuman/data/3dobjs/base.obj'

def obj_groups():
    g = {}; cur = None; 
    for l in open(OBJ):
        if l.startswith('g '): cur = l.split()[1]; g.setdefault(cur, [])
        elif l.startswith('f '): g[cur].append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
    return g
GROUPS = obj_groups()

def target(name, w, p):
    if abs(w) < 1e-4 or name not in TM['targets']: return
    o, n, sc = TM['targets'][name]; s = slice(o, o + n)
    f = lambda c: (np.cumsum(TG[c + 'lo'][s].astype(int) | TG[c + 'hi'][s].astype(int) << 8) % 65536).astype('u2').astype('i2').astype('f8') * sc
    ix = np.cumsum(TG['idx'][s].astype(int)) % 65536        # indices and offsets are both stored as running differences
    np.add.at(p, ix, np.stack([f('x'), f('y'), f('z')], 1) * w)

def macro(sex, race='caucasian', age='young', muscle=.5, weight=.5, height=.5):
    p = POS0.copy()
    target(f'macrodetails/{race}-{sex}-{age}', 1, p)
    mw = dict(minmuscle=max(0, 1 - 2 * muscle), averagemuscle=1 - abs(2 * muscle - 1), maxmuscle=max(0, 2 * muscle - 1))
    ww = dict(minweight=max(0, 1 - 2 * weight), averageweight=1 - abs(2 * weight - 1), maxweight=max(0, 2 * weight - 1))
    for m, a in mw.items():
        for w, b in ww.items():
            target(f'macrodetails/universal-{sex}-{age}-{m}-{w}', a * b, p)
            h = 'maxheight' if height > .5 else 'minheight'
            target(f'macrodetails/height/{sex}-{age}-{m}-{w}-{h}', a * b * abs(2 * height - 1), p)
            target(f'macrodetails/proportions/{sex}-{age}-{m}-{w}-idealproportions', a * b * .6, p)
    return p

def joints(p):
    J = META['joints']; return {k: p[v].mean(0) for k, v in J.items()}

def proxy(file, p):
    m, a = load_pack(MH + file); r = a['refs'].reshape(-1, 3); w = a['weights'].reshape(-1, 3); o = a['offsets'].reshape(-1, 3)
    s = np.ones(3)
    if m.get('scale'):
        for i, (v1, v2, d) in enumerate(m['scale']): s[i] = abs(p[int(v1), i] - p[int(v2), i]) / d
    q = np.einsum('ij,ijk->ik', w, p[r]) + o * s
    ww = np.einsum('ij,ijk->ik', np.maximum(w, 0), W[r]); ww /= np.maximum(ww.sum(1, keepdims=True), 1e-9)
    return dict(p=q, w=ww, faces=split(a['faceVerts'], a['faceSizes']), fuv=split(a['faceUVs'], a['faceSizes']), uv=a['uvs'].reshape(-1, 2), hide=a['deleteVerts'], meta=m)

def split(a, sizes): return np.split(a, np.cumsum(sizes)[:-1])

def body(p, hide, regions):
    fv = BASE['faceVerts'].reshape(-1, 4); fu = BASE['faceUVs'].reshape(-1, 4)
    ok = np.isin(BASE['regions'][fv], regions).all(1)
    if len(hide): ok &= ~np.isin(fv, hide).any(1)
    return dict(p=p, w=W, faces=list(fv[ok]), fuv=list(fu[ok]), uv=BASE['uvs'].reshape(-1, 2))

# ---- posing (linear blend skinning, world-axis rotations about joints) ----
def rot(axis, deg):
    a = np.asarray(axis, 'f8'); a /= np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K

def order():
    out = []
    def go(n):
        if n in out: return
        if BD[n]['parent']: go(BD[n]['parent'])
        out.append(n)
    for n in BN: go(n)
    return out
ORDER = order()

def pose(J, rots):
    """rots: bone -> 3x3 world-space delta applied on top of parent's. Returns per-bone 4x4."""
    M = {}
    for n in ORDER:
        P = M[BD[n]['parent']] if BD[n]['parent'] else np.eye(4)
        L = np.eye(4)
        if n in rots:
            h = J[BD[n]['head']]; L[:3, :3] = rots[n]; L[:3, 3] = h - rots[n] @ h
        M[n] = P @ L
    return np.stack([M[n] for n in BN])

def skin(q, w, M):
    h = np.concatenate([q, np.ones((len(q), 1))], 1); return np.einsum('ij,jkl,il->ik', w, M, h)[:, :3]

def pj(J, M, name, end='head'):
    v = J[BD[name][end]]; return (M[BN.index(name)] @ np.append(v, 1))[:3]

# ---- blender decimation ----
def bpy_mesh(parts, ratio, name='h'):
    import bpy
    me = bpy.data.meshes.new(name); fs = [tuple(int(i) for i in f) for f in parts['faces']]
    used = np.unique(np.concatenate([np.asarray(f) for f in fs])); mp = -np.ones(len(parts['p']), int); mp[used] = np.arange(len(used))
    me.from_pydata([tuple(v) for v in parts['p'][used]], [], [tuple(int(mp[i]) for i in f) for f in fs])
    uvl = me.uv_layers.new(name='UVMap'); flat = parts['uv'][np.concatenate([np.asarray(f) for f in parts['fuv']])]
    uvl.data.foreach_set('uv', flat.astype('f4').ravel())
    w = parts['w'][used]
    if w.shape[1] > 0:
        at = [me.attributes.new(f'w{i}', 'FLOAT', 'POINT') for i in range(w.shape[1])]
        for i, a in enumerate(at): a.data.foreach_set('value', w[:, i].astype('f4'))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if ratio < 1:
        d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True
    ob.modifiers.new('t', 'TRIANGULATE')
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); m2 = ev.to_mesh(); m2.calc_loop_triangles()
    nl = len(m2.loops); lv = np.zeros(nl, 'i4'); m2.loops.foreach_get('vertex_index', lv)
    P = np.zeros(len(m2.vertices) * 3, 'f4'); m2.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
    U = np.zeros(nl * 2, 'f4'); m2.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 2)
    N = np.zeros(len(P) * 3, 'f4'); m2.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    WW = np.zeros((len(P), w.shape[1]), 'f4')
    for i in range(w.shape[1]):
        t = np.zeros(len(P), 'f4'); m2.attributes[f'w{i}'].data.foreach_get('value', t); WW[:, i] = t
    ls = np.zeros(len(m2.polygons), 'i4'); m2.polygons.foreach_get('loop_start', ls); T = (ls[:, None] + np.arange(3)).ravel()
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return dict(p=P[lv][T], n=N[lv][T], uv=U[T], w=WW[lv][T])   # per-corner, 3 per tri
