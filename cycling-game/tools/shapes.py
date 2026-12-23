"""Shapes for vehicles modelled in Blender: x right, y forward, z up, metres. Parts are collected per node as triangles with their own normals, colour, roughness and metal per corner;
where the alpha of the colour is 0 the picture (atlas) is used, elsewhere uv.x carries the kind of surface (see src/motolook.js) and uv.y a value for it."""
import bpy, bmesh, math, json, base64, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
TAU = 2 * math.pi; bpy.ops.wm.read_factory_settings(use_empty=True)
def pchip(x, y):
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros_like(y); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(q):
        q = np.clip(q, x[0], x[-1]); i = np.clip(np.searchsorted(x, q, side='right') - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]; t2, t3 = t * t, t * t * t
        return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * h[i] * m[i + 1]
    return f
def rnd(P, r=.07, k=5):
    o = []; n = len(P); P = [np.array(p, float) for p in P]
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = (a - b), (c - b); q = min(r, .45 * np.linalg.norm(u), .45 * np.linalg.norm(v)); u, v = b + u / np.linalg.norm(u) * q, b + v / np.linalg.norm(v) * q
        for j in range(k + 1): t = j / k; o.append((1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v)
    return np.array(o)
NODE = {}
def put(node, P, N, F, k=None, uv=None):
    d = NODE.setdefault(node, []); P = np.asarray(P, float); K = np.tile([1., 1., 1., 0.], (len(P), 1)) if k is None else np.zeros((len(P), 4)) + k; d.append([P, np.asarray(N, float), np.zeros((len(P), 2)) + uv, K, np.asarray(F, int)])
def col(r, g, b, rough=.5, metal=0): return np.array([math.sqrt(r), math.sqrt(g), math.sqrt(b), (.02 if metal else .52) + .46 * max(.02, min(.98, rough))])
def bm_put(node, bm, k=None, uv=(0, 0), ang=38, mx=None, shade=None):
    """per-corner normals: faces that meet at less than `ang` degrees are shaded as one. uv: a pair, or a function of the places and normals; shade: colour by normal"""
    if mx is not None:
        bm.transform(mx)
        if mx.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); bm.normal_update(); ca = math.cos(math.radians(ang)); P, N, F, seen = [], [], [], {}
    for f in bm.faces:
        ix = []
        for v in f.verts:
            n = Vector((0, 0, 0))
            for g in v.link_faces:
                if g.normal.dot(f.normal) > ca: n += g.normal * max(g.calc_area(), 1e-9)
            n.normalize(); key = (v.index if v.index >= 0 else id(v), round(n.x, 2), round(n.y, 2), round(n.z, 2))
            if key not in seen: seen[key] = len(P); P.append(v.co[:]); N.append(n[:])
            ix.append(seen[key])
        F += [[ix[0], ix[i], ix[i + 1]] for i in range(1, len(ix) - 1)]
    bm.free(); P = np.array(P).reshape(-1, 3); N = np.array(N).reshape(-1, 3); put(node, P, N, F, shade(P, N) if shade else k, uv(P, N) if callable(uv) else uv)
def grid(R, cyc=True, caps=(0, 0), flip=False):
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in R]; n = len(V[0])
    for i in range(len(V) - 1):
        for j in range(n if cyc else n - 1):
            q = [V[i][j], V[i][(j + 1) % n], V[i + 1][(j + 1) % n], V[i + 1][j]]; bm.faces.new(q[::-1] if flip else q)
    if caps[0]: bm.faces.new(V[0] if flip else V[0][::-1])
    if caps[1]: bm.faces.new(V[-1][::-1] if flip else V[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.verts.index_update(); return bm
def solid(bm): bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def box(c, s, r=.0, seg=1, mx=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    if r: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, affect='EDGES', profile=.5)
    if mx is not None: bm.transform(mx)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts); bm.verts.index_update(); return bm
def lathe(prof, seg=16, axis='z', at=(0, 0, 0), mx=None, cap=True):
    R = [[(r * math.cos(TAU * j / seg), r * math.sin(TAU * j / seg), h) for j in range(seg)] for r, h in prof]; bm = solid(grid(R, caps=(cap and prof[0][0] > 1e-4, cap and prof[-1][0] > 1e-4)))
    M = {'z': Matrix(), 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Rotation(-math.pi / 2, 4, 'X')}[axis]; bm.transform(Matrix.Translation(at) @ (mx or Matrix()) @ M); bm.verts.index_update(); return bm
def tube(pts, r, seg=8, res=5):
    P = [Vector(p) for p in pts]; n = len(P); path = []; rr = []; R = r if isinstance(r, (list, tuple)) else [r] * n
    for i in range(n - 1):
        a, b, c, d = P[i - 1] if i else P[0] * 2 - P[1], P[i], P[i + 1], P[i + 2] if i + 2 < n else P[-1] * 2 - P[-2]
        for j in range(res if n > 2 else 1): t = j / res; path.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); rr.append(R[i] * (1 - t) + R[i + 1] * t)
    path.append(P[-1]); rr.append(R[-1]); rings = []; N = None
    for i, p in enumerate(path):
        T = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); N = T.orthogonal() if N is None else N; N = (N - T * N.dot(T)).normalized(); B = T.cross(N); rings.append([p + (N * math.cos(TAU * j / seg) + B * math.sin(TAU * j / seg)) * rr[i] for j in range(seg)])
    return solid(grid(rings, caps=(1, 1)))
def egg(rows, n=14, p=.85): return solid(grid([[(cx + math.copysign(abs(math.cos(t)) ** p, math.cos(t)) * w, y, cz + math.copysign(abs(math.sin(t)) ** p, math.sin(t)) * h) for t in [TAU * j / n for j in range(n)]] for y, cx, cz, w, h in rows], caps=(1, 1)))
def egg(rows, n=14, p=.85): return solid(grid([[(cx + math.copysign(abs(math.cos(t)) ** p, math.cos(t)) * w, y, cz + math.copysign(abs(math.sin(t)) ** p, math.sin(t)) * h) for t in [TAU * j / n for j in range(n)]] for y, cx, cz, w, h in rows], caps=(1, 1)))
D = np.array([[math.sqrt(1 - ((i + .5) / 26)) * math.cos(i * 2.39996), math.sqrt(1 - ((i + .5) / 26)) * math.sin(i * 2.39996), math.sqrt((i + .5) / 26)] for i in range(26)])
def ao(tr, P, N, far, eps=.006):
    o = np.ones(len(P))
    for i in range(len(P)):
        n = Vector(N[i]); t = n.orthogonal().normalized(); b = n.cross(t); p = Vector(P[i]) + n * eps; h = 0
        for a, c, d in D:
            r = tr.ray_cast(p, t * a + b * c + n * d, far)
            if r[0] is not None: h += 1 - .6 * r[3] / far
        o[i] = 1 - h / len(D)
    return o
def merge(L):
    o = np.cumsum([0] + [len(q[0]) for q in L[:-1]]); return [np.concatenate([q[i] + (o[k] if i == 4 else 0) for k, q in enumerate(L)]) for i in range(5)]
def tree(Ms): o = np.cumsum([0] + [len(m[0]) for m in Ms[:-1]]); return BVHTree.FromPolygons(np.concatenate([m[0] for m in Ms]).tolist(), np.concatenate([m[4] + k for m, k in zip(Ms, o)]).tolist())
def write(path, MESH, AT, extra=None):
    J = {'asset': {'version': '2.0'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'materials': [{'name': 'm'}]}; B = bytearray()
    def view(a, target, stride=None, **k):
        while len(B) % 4: B.append(0)
        v = {'buffer': 0, 'byteOffset': len(B), 'byteLength': a.nbytes, 'target': target}
        if stride: v['byteStride'] = stride
        J['bufferViews'].append(v); B.extend(a.tobytes()); J['accessors'].append({'bufferView': len(J['bufferViews']) - 1, **k}); return len(J['accessors']) - 1
    tot = 0
    for n, (P, N, U, K, F) in MESH.items():
        P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); N = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); U = np.clip(U, 0, 1)
        q = np.concatenate([np.round(P * 4000), np.round(N * 100), np.round(U * 65535 / 2), np.round(K * 255)], 1).astype(int); _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); P, N, U, K, F = P[first], N[first], U[first], K[first], inv[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        lo, hi = P.min(0), P.max(0); sc = float((hi - lo).max()) / 2 / 32767; ce = (lo + hi) / 2; p = np.zeros((len(P), 4), np.int16); p[:, :3] = np.round((P - ce) / sc); nn = np.zeros((len(P), 4), np.int8); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9); nn[:, :3] = np.round(N * 127); c = len(P)
        at = {'POSITION': view(p, 34962, 8, componentType=5122, count=c, type='VEC3', min=p[:, :3].min(0).tolist(), max=p[:, :3].max(0).tolist()), 'NORMAL': view(nn, 34962, 4, componentType=5120, normalized=True, count=c, type='VEC3'), 'TEXCOORD_0': view(np.round(U * 65535).astype(np.uint16), 34962, 4, componentType=5123, normalized=True, count=c, type='VEC2'), 'COLOR_0': view(np.round(np.clip(K, 0, 1) * 255).astype(np.uint8), 34962, 4, componentType=5121, normalized=True, count=c, type='VEC4')}
        big = c > 65535; ix = view(F.astype(np.uint32 if big else np.uint16).reshape(-1), 34963, componentType=5125 if big else 5123, count=F.size, type='SCALAR'); J['meshes'].append({'name': n, 'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}); a = AT.get(n, (0, 0, 0)); J['nodes'].append({'name': n, 'mesh': len(J['meshes']) - 1, 'translation': [float(x) for x in ce], 'scale': [sc] * 3, 'extras': {'at': [float(a[0]), float(a[2]), float(-a[1])], **((extra or {}) if n == 'body' else {})}}); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1); print(n, len(F), 'tris', c, 'verts'); tot += len(F)
    J['buffers'] = [{'byteLength': len(B), 'uri': 'data:application/octet-stream;base64,' + base64.b64encode(bytes(B)).decode()}]; json.dump(J, open(path, 'w'), separators=(',', ':')); return tot
