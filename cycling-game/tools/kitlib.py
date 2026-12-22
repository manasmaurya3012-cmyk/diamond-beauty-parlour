"""Shared by drive.py, kit.py and arch.py: one vertex-coloured material for everything. Colour is stored as sqrt(linear), alpha holds the surface: below .5 metal, above .5 not, the rest is roughness."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; from bl import *
PAL = {}
def surf(name, col, rough=.7, metal=0): PAL[name] = (np.array(col, 'f8'), (.02 + rough * .46) if metal else (.52 + rough * .46)); mat(name); return name
def dec(ob, tris):
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if n > tris: m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; m.use_collapse_triangulate = True; modify2(ob)
    return ob
def modify2(ob):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = me
def ao(ob, dist=.4, n=24, k=.8):
    others = [o for o in bpy.data.objects if o.type == 'MESH' and o != ob]; st = [o.hide_render for o in others]
    for o in others: o.hide_render = True
    bake_ao([ob], dist, n)
    for o, h in zip(others, st): o.hide_render = h
def prim(G, ob, matname='kit', keep=None, aok=.85, uvs=False, part=None):
    """one primitive with position, i8 normal, colour*AO and surface; atlas: names whose colour stays white (tinted later) and keep their uv"""
    a = arrays(ob, color='AO' if 'AO' in ob.data.color_attributes else None); P, N, C, U = [], [], [], []
    for m, d in a.items():
        base = m.split('.')[0]; col, sf = PAL.get(base, (np.array([.5, .5, .5]), .85)); o = (1 - aok + aok * np.clip(d['c'][:, :1], 0, 1)) if 'c' in d else np.ones((len(d['p']), 1)); c = np.sqrt(np.clip(col[None] * o, 0, 1)); s = np.full((len(c), 1), 0. if keep == base else sf); P.append(d['p']); N.append(d['n']); C.append(np.concatenate([c, s], 1)); U.append(d['uv'] * [1, -1] + [0, 1] if keep == base else np.full((len(c), 2), -1.))
    P, N, C, U = map(np.concatenate, (P, N, C, U)); n8 = np.concatenate([np.round(zup2yup(N) * 127), np.zeros((len(N), 1))], 1); cols = [zup2yup(P).astype('f4'), n8.astype('f4'), np.round(C * 255).astype('f4')] + ([U.astype('f4')] if uvs else []); cols, ix = weld(cols)
    at = dict(POSITION=G.add(cols[0], mm=True), NORMAL=G.add(cols[1].astype('i1'), norm=True), COLOR_0=G.add(cols[2].astype('u1'), norm=True))
    if uvs: at['TEXCOORD_0'] = G.add(cols[3])
    G.tris = getattr(G, 'tris', 0) + len(ix) // 3; print(f'  {ob.name}: {len(ix) // 3} tris {len(cols[0])} verts'); ix = ix.astype('u2' if ix.max() < 65535 else 'u4'); return dict(attributes=at, indices=G.add(ix, 34963), material=G.mat(matname))
def copy(ob, name): o = ob.copy(); o.data = ob.data.copy(); o.name = name; col().objects.link(o); return o
def tojson(src, name):
    import base64; b = open(src, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); bn = b[28 + n:28 + n + struct.unpack_from('<I', b, 20 + n)[0]]; j['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(bn).decode(); json.dump(j, open(OUT + name + '.gltf.json', 'w'), separators=(',', ':')); print(name, os.path.getsize(OUT + name + '.gltf.json') // 1024, 'KB')
