"""peds_raw.glb -> assets/peds.glb : same figures plus a light version of each for the distance"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; import bpy; from mathutils.kdtree import KDTree
b = open(SCRATCH + '/peds_raw.glb', 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; g = json.loads(b[20:20 + n]); bo = 20 + n + 8
def rd(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; r = np.frombuffer(b, t, a['count'] * k, bo + v.get('byteOffset', 0) + a.get('byteOffset', 0)); return r.reshape(-1, k) if k > 1 else r
G = GLB()
for nd in g['nodes']:
    if 'mesh' not in nd: continue
    prims = {'': [], '_lo': []}
    for p in g['meshes'][nd['mesh']]['primitives']:
        at = p['attributes']; P, N, U, Jn, Wt = [rd(at[k]).copy() for k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0')]; ix = rd(p['indices']).reshape(-1, 3); m = g['materials'][p['material']]['name']; prims[''].append(G.prim(m, P, N, ix, U, joints=Jn, weights=Wt))
        (Pu,), w = weld([P]); me = bpy.data.meshes.new('m'); me.from_pydata(Pu.tolist(), [], w[ix].tolist()); l = me.uv_layers.new(name='u'); l.data.foreach_set('uv', U[ix.ravel()].astype('f4').ravel()) if len(me.loops) == ix.size else print('loops differ', len(me.loops), ix.size); me.shade_smooth(); o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 1500 / max(len(ix), 1500); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles()
        T = np.array([t.loops[:] for t in e.loop_triangles]).ravel(); vi = np.array([l_.vertex_index for l_ in e.loops]); co = np.array([v.co[:] for v in e.vertices]); cn = np.array([c.vector[:] for c in e.corner_normals]); uv = np.array([x.uv[:] for x in e.uv_layers[0].data]); kd = KDTree(len(P)); [kd.insert(q, i) for i, q in enumerate(P.tolist())]; kd.balance(); near = np.array([kd.find(q)[1] for q in co.tolist()])
        (p2, n2, u2, j2, w2), i2 = weld([co[vi][T], cn[T], uv[T], Jn[near][vi][T].astype('f4'), Wt[near][vi][T]]); prims['_lo'].append(G.prim(m, p2, n2, i2, u2, joints=j2, weights=w2)); print(nd['name'], len(ix), '->', len(T) // 3)
    for s in ('', '_lo'): G.node(nd['name'] + s, prims[s], extras=nd['extras'])
G.save(OUT + 'peds.glb')
