"""Blender modelling helpers. Coordinates: x right, y forward, z up (metres)."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def col(): return bpy.context.scene.collection
def mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); return m
def link(name, me, m=None):
    ob = bpy.data.objects.new(name, me); col().objects.link(ob)
    if m: me.materials.append(mat(m))
    return ob
def from_bm(name, bm, m=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    return link(name, me, m)
def tube(pts, r, m, seg=10, res=6, name='tube', cyc=False, caps=True, radii=None):
    """Swept tube through a Catmull-Rom path."""
    P = [Vector(p) for p in pts]; n = len(P); path = []; rr = []
    R = radii or [r] * n
    rng = range(n if cyc else n - 1)
    for i in rng:
        a, b, c, d = (P[(i - 1) % n] if cyc or i > 0 else P[i] * 2 - P[i + 1]), P[i], P[(i + 1) % n], (P[(i + 2) % n] if cyc or i + 2 < n else P[i + 1] * 2 - P[i])
        k = res if n > 2 else 1
        for j in range(k):
            t = j / k; path.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); rr.append(R[i] * (1 - t) + R[(i + 1) % n] * t)
    if not cyc: path.append(P[-1]); rr.append(R[-1])
    bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); rings = []; N = None; dist = 0; ds = []
    m_ = len(path)
    for i, p in enumerate(path):
        T = ((path[(i + 1) % m_] if cyc or i + 1 < m_ else p) - (path[i - 1] if cyc or i else p)).normalized()
        if N is None: N = T.orthogonal().normalized()
        N = (N - T * N.dot(T)).normalized(); B = T.cross(N)
        if i: dist += (p - path[i - 1]).length
        ds.append(dist); rings.append([bm.verts.new(p + (N * math.cos(a) + B * math.sin(a)) * rr[i]) for a in [2 * math.pi * j / seg for j in range(seg)]])
    for i in range(m_ if cyc else m_ - 1):
        A, B2 = rings[i], rings[(i + 1) % m_]
        for j in range(seg):
            f = bm.faces.new((A[j], A[(j + 1) % seg], B2[(j + 1) % seg], B2[j]))
            for l, (u, v) in zip(f.loops, ((j, 0), (j + 1, 0), (j + 1, 1), (j, 1))): l[L].uv = (u / seg * 6.283 * rr[i], ds[i] if not v else (ds[(i + 1) % m_] if (i + 1) < m_ else ds[i] + .05))
    if caps and not cyc: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bm.normal_update(); return from_bm(name, bm, m)
def box(size, loc, m, bevel=.004, seg=2, rot=None, taper=None, name='box', smooth=True):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if taper and v.co.z < 0: v.co.x *= taper[0]; v.co.y *= taper[1]
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, affect='EDGES', profile=.7)
    M = Matrix.Translation(loc) @ (rot.to_4x4() if rot else Matrix()); bm.transform(M); boxuv(bm); return from_bm(name, bm, m, smooth)
def boxuv(bm, s=1):
    L = bm.loops.layers.uv.verify(); bm.normal_update()
    for f in bm.faces:
        n = f.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co; l[L].uv = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[a]
def lathe(profile, m, loc=(0, 0, 0), axis='Z', seg=24, name='lathe'):
    """profile: [(r, h)]"""
    bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); R = []
    rot = {'Z': Matrix(), 'X': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'Y': Matrix.Rotation(-math.pi / 2, 4, 'X')}[axis] if isinstance(axis, str) else Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix().to_4x4()
    for r, h in profile: R.append([bm.verts.new((r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), h)) for j in range(seg)] if r > 1e-6 else [bm.verts.new((0, 0, h))])
    for i in range(len(R) - 1):
        A, B = R[i], R[i + 1]
        for j in range(seg):
            k = (j + 1) % seg; vs = [A[j % len(A)], A[k % len(A)], B[k % len(B)], B[j % len(B)]]; vs = list(dict.fromkeys(vs))
            if len(vs) > 2:
                f = bm.faces.new(vs)
                for l in f.loops: l[L].uv = (j / seg, i / len(R))
    bm.transform(Matrix.Translation(loc) @ rot); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return from_bm(name, bm, m)
def join(obs, name):
    obs = [o for o in obs if o]; bpy.ops.object.select_all(action='DESELECT') if bpy.context.object else None
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    with bpy.context.temp_override(active_object=obs[0], object=obs[0], selected_objects=obs, selected_editable_objects=obs): bpy.ops.object.join()
    obs[0].name = name; return obs[0]
def modify(ob, **mods):
    """apply subsurf / decimate / edge split"""
    if 'sub' in mods: m = ob.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = mods['sub']
    if 'solid' in mods: m = ob.modifiers.new('so', 'SOLIDIFY'); m.thickness = mods['solid']; m.offset = mods.get('offset', -1)
    if 'dec' in mods: m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = mods['dec']
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); old = ob.data; ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old); return ob
def arrays(ob, angle=None, color=None, uv1=None, M=None):
    """triangulated per-corner arrays grouped by material: {mat: dict(p,n,uv,c,uv1)} in Blender space"""
    me = ob.data; me.calc_loop_triangles(); T = len(me.loop_triangles); nl = len(me.loops)
    if not T: return {}
    tl = np.zeros(T * 3, 'i4'); me.loop_triangles.foreach_get('loops', tl); tm = np.zeros(T, 'i4'); me.loop_triangles.foreach_get('material_index', tm)
    lv = np.zeros(nl, 'i4'); me.loops.foreach_get('vertex_index', lv); P = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
    N = np.zeros(nl * 3, 'f4'); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)
    W = np.array(M if M is not None else ob.matrix_world); P = P @ W[:3, :3].T + W[:3, 3]; N = N @ np.linalg.inv(W[:3, :3]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    def uvs(name):
        if name not in me.uv_layers: return np.zeros((nl, 2), 'f4')
        a = np.zeros(nl * 2, 'f4'); me.uv_layers[name].data.foreach_get('uv', a); return a.reshape(-1, 2)
    U = uvs('UVMap'); U1 = uvs(uv1) if uv1 else None; C = None
    if color:
        ca = me.color_attributes[color]; C = np.zeros(len(ca.data) * 4, 'f4'); ca.data.foreach_get('color', C); C = C.reshape(-1, 4)
        if ca.domain == 'POINT': C = C[lv]
    out = {}
    for i in np.unique(tm):
        s = tl.reshape(-1, 3)[tm == i].ravel(); d = dict(p=P[lv][s], n=N[s], uv=U[s])
        if C is not None: d['c'] = C[s]
        if U1 is not None: d['uv1'] = U1[s]
        out[me.materials[i].name if len(me.materials) else 'none'] = d
    return out
def sharp(ob, deg=35):
    import math
    me = ob.data
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(deg))
def cycles(samples=32, denoise=False):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = denoise; sc.cycles.use_adaptive_sampling = False; return sc
def bake_ao(obs, dist=.3, samples=48):
    """vertex-colour AO into attribute 'AO'"""
    cycles(samples)
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.light_settings.distance = dist
    for o in obs:
        if 'AO' not in o.data.color_attributes: o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT')
        o.data.color_attributes.active_color = o.data.color_attributes['AO']
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
