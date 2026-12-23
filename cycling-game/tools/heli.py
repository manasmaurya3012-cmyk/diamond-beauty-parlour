"""The helicopter, modelled in Blender: run with a Python that has bpy, numpy and Pillow. Writes assets/heli.gltf.json and assets/heli*.webp.
Metres. Here x right, y forward, z up; the game has x right, y up, z backward."""
import time; T0 = time.time()
import bpy, bmesh, math, json, base64, os, sys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); TAU = 2 * math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)

# ------------------------------------------------------------------ the body: one smooth surface S(y, a), a = angle round it (0 right side, 90 top)
#        y,    half width, height of the widest line, top, bottom, roundness above, below
ROW = np.array([
 [ 2.62, .004, .93,  .935, .925, 2.0, 2.0], [ 2.60, .13, .93, 1.02, .83, 2.0, 2.0], [ 2.54, .245, .93, 1.10, .74, 2.05, 2.1], [ 2.42, .385, .94, 1.20, .645, 2.1, 2.2], [ 2.22, .54, .955, 1.325, .555, 2.15, 2.35],
 [ 1.95, .675, .98, 1.475, .485, 2.2, 2.5], [ 1.60, .785, 1.01, 1.645, .445, 2.25, 2.6], [ 1.20, .86, 1.05, 1.82, .425, 2.3, 2.7], [ .82, .90, 1.08, 1.965, .42, 2.3, 2.8], [ .50, .915, 1.10, 2.10, .42, 2.25, 2.8],
 [ .22, .92, 1.12, 2.28, .42, 2.1, 2.8], [-.10, .92, 1.13, 2.45, .42, 2.0, 2.8], [-.45, .91, 1.15, 2.555, .425, 1.95, 2.7], [-.85, .875, 1.20, 2.58, .46, 1.92, 2.6], [-1.25, .795, 1.30, 2.54, .575, 1.92, 2.45],
 [-1.65, .665, 1.45, 2.46, .80, 1.95, 2.3], [-2.05, .505, 1.63, 2.375, 1.10, 2.0, 2.15], [-2.45, .365, 1.78, 2.31, 1.38, 2.0, 2.05], [-2.85, .285, 1.875, 2.265, 1.565, 2.0, 2.0], [-3.40, .235, 1.95, 2.24, 1.69, 2.0, 2.0],
 [-4.0, .205, 2.005, 2.235, 1.785, 2.0, 2.0], [-4.5, .175, 2.045, 2.235, 1.855, 2.0, 2.0], [-4.9, .125, 2.07, 2.20, 1.94, 2.0, 2.0]])[::-1]
Y0, Y1 = ROW[0, 0], ROW[-1, 0]
def pchip(x, y):
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros_like(y); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(q):
        q = np.clip(q, x[0], x[-1]); i = np.clip(np.searchsorted(x, q, side='right') - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]; t2, t3 = t * t, t * t * t
        return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * h[i] * m[i + 1]
    return f
PAR = [pchip(ROW[:, 0], ROW[:, k]) for k in range(1, 7)]
def surf(y, a, off=0.):
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); w, zc, zt, zb, nt, nb = [f(y) for f in PAR]; c, s = np.cos(a), np.sin(a); up = s >= 0; n = np.where(up, nt, nb)
    P = np.stack([np.sign(c) * np.abs(c) ** (2 / n) * w, y, zc + np.where(up, zt - zc, zc - zb) * np.sign(s) * np.abs(s) ** (2 / n)], -1)
    return P + normal(y, a) * off if off else P
def normal(y, a):
    e, g = 4e-3, .02; c = np.cos(a); t = surf(np.clip(y + e, Y0, Y1), a) - surf(np.clip(y - e, Y0, Y1), a); r = surf(y, a + g) - surf(y, a - g); n = np.cross(t, r); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    return n * np.where(np.sum(n * np.stack([c, 0 * c, np.sin(a)], -1), -1) < 0, -1, 1)[..., None]
def angle(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; w, zc, zt, zb, nt, nb = [f(y) for f in PAR]; up = z >= zc; n = np.where(up, nt, nb)
    c = np.clip(np.abs(x) / np.maximum(w, 1e-4), 0, 1.2) ** (n / 2); s = np.clip(np.abs(z - zc) / np.maximum(np.where(up, zt - zc, zc - zb), 1e-4), 0, 1.2) ** (n / 2); return np.arctan2(np.where(up, s, -s), np.where(x < 0, -c, c))

# ------------------------------------------------------------------ windows and doors, drawn in the side view (y, z)
def rnd(P, r=.07, k=5):
    o = []; n = len(P); P = [np.array(p, float) for p in P]
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = (a - b), (c - b); q = min(r, .45 * np.linalg.norm(u), .45 * np.linalg.norm(v)); u, v = b + u / np.linalg.norm(u) * q, b + v / np.linalg.norm(v) * q
        for j in range(k + 1): t = j / k; o.append((1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v)
    return np.array(o)
WIN = {'screen': rnd([(2.75, 1.18), (2.3, 1.125), (1.88, 1.09), (1.19, 1.60), (1.01, 1.72), (.98, 2.3), (2.75, 2.3)], .06), 'door': rnd([(1.79, 1.07), (1.13, 1.555), (.96, 1.68), (.80, 1.755), (.80, 1.07)], .05), 'brow': rnd([(.93, 1.865), (.93, 2.4), (.64, 2.4), (.64, 1.90)], .05),
       'cab1': rnd([(.64, 1.10), (.64, 1.80), (.03, 1.83), (.03, 1.12)], .09), 'cab2': rnd([(-.13, 1.13), (-.13, 1.82), (-.52, 1.80), (-.86, 1.56), (-.80, 1.20)], .09), 'chin': rnd([(2.62, .80), (2.30, .92), (1.92, .90), (1.98, .66), (2.35, .60), (2.62, .66)], .07)}
INNER = {'screen': .045, 'door': .2, 'cab1': .2, 'cab2': .2, 'brow': .13, 'chin': .10}
DOOR1 = rnd([(1.93, 1.02), (1.14, 1.60), (.98, 1.715), (.73, 1.86), (.73, .56), (1.76, .56), (1.93, .70)], .09); DOOR2 = rnd([(.70, .56), (.70, 1.91), (-.60, 1.92), (-.95, 1.62), (-.90, .56)], .10)

# ------------------------------------------------------------------ parts are collected per node as triangles with their own normals
NODE = {}; SW = {'black': (.925, .90), 'yellow': (.945, .90)}
def put(node, P, N, F, k=None, uv=None):
    d = NODE.setdefault(node, []); P = np.asarray(P, float); K = np.tile([1., 1., 1., 0.], (len(P), 1)) if k is None else np.tile(k, (len(P), 1)).astype(float); d.append([P, np.asarray(N, float), np.zeros((len(P), 2)) + (.5, .97) if uv is None else np.zeros((len(P), 2)) + uv, K, np.asarray(F, int)])
def col(r, g, b, rough=.5, metal=0): return np.array([math.sqrt(r), math.sqrt(g), math.sqrt(b), (.02 if metal else .52) + .46 * max(.02, min(.98, rough))])
BLACK, RUB, DARK, STEEL, ALU, GREY = col(.012, .012, .013, .45), col(.010, .010, .010, .85), col(.022, .022, .024, .75), col(.32, .32, .33, .35, 1), col(.55, .55, .56, .3, 1), col(.09, .09, .095, .6)
def bm_put(node, bm, k=None, uv=None, ang=38, mx=None):
    """per-corner normals: faces that meet at less than `ang` degrees are shaded as one"""
    if mx is not None: bm.transform(mx)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); ca = math.cos(math.radians(ang)); P, N, F, seen = [], [], [], {}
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
    bm.free(); put(node, P, N, F, k, uv)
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
def lathe(prof, seg=16, axis='z', at=(0, 0, 0), mx=None):
    R = [[(r * math.cos(TAU * j / seg), r * math.sin(TAU * j / seg), h) for j in range(seg)] for r, h in prof]; bm = solid(grid(R, caps=(prof[0][0] > 1e-4, prof[-1][0] > 1e-4)))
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
def foil(root, tip, axis='z', n=12, th=.12):
    """wing between two stations: (span position, leading edge, trailing edge, offset); axis z: a fin, axis x: a tailplane"""
    R = []
    for s, le, te, off, k in [root, tip]:
        r = []
        for j in range(n): t = TAU * j / n; u = (1 - math.cos(t)) / 2; h = math.copysign(1, math.sin(t)) * th * k * abs(le - te) * 1.9 * (1.0 * math.sqrt(max(u, 0)) * (1 - u) + .02 * (1 - u)); y = le + (te - le) * u; r.append((off + h, y, s) if axis == 'z' else (s, y, off + h))
        R.append(r)
    return solid(grid(R, caps=(1, 1)))

# ------------------------------------------------------------------ shell with real window openings (Blender booleans)
def mesh_ob(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def ys(a, b, n, dense=()):
    y = np.concatenate([np.linspace(a, b, n)] + [np.asarray(d) for d in dense]); y = np.unique(np.round(y, 4)); return y[np.concatenate([[True], np.diff(y) > .012])]
def loft(y, na, off=0., flip=False):
    a = np.arange(na) * TAU / na - math.pi / 2; R = surf(y[:, None], a[None, :], off); bm = solid(grid(R.tolist(), caps=(1, 1)))
    if flip: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm
NOSE = [2.6195, 2.615, 2.605, 2.59, 2.565, 2.53, 2.48, 2.42, 2.35]; YB = ys(Y0, 2.28, 46, [NOSE]); THICK = .035; YI = ys(-1.02, 2.28, 24, [[2.36, 2.44, 2.50]])
bm = loft(YB, 60); inn = loft(YI, 48, -THICK, True); me = bpy.data.meshes.new('i'); inn.to_mesh(me); inn.free(); no = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
for i, f in enumerate(bm.faces): f.material_index = 1 if i >= no else 0
shell = mesh_ob('shell', bm); mats = [bpy.data.materials.new(n) for n in ('outer', 'inner', 'cut')]
for m in mats[:2]: shell.data.materials.append(m)
bm = bmesh.new()
for k, P in WIN.items():
    for s in (-1, 1):
        A, B = [bm.verts.new((s * INNER[k], y, z)) for y, z in P], [bm.verts.new((s * 1.4, y, z)) for y, z in P]; n = len(P); bm.faces.new(A); bm.faces.new(B[::-1])
        for i in range(n): bm.faces.new((A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); cut = mesh_ob('cut', bm); cut.data.materials.append(mats[2])
def boolean(ob, op):
    m = ob.modifiers.new('b', 'BOOLEAN'); m.object = cut; m.operation = op; m.solver = 'EXACT'
    if hasattr(m, 'material_mode'): m.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); I = np.empty(len(me.loop_triangles), int); me.loop_triangles.foreach_get('material_index', I)
    names = [q.name if q else '' for q in me.materials]; return V.reshape(-1, 3), T.reshape(-1, 3), np.array(names)[I]
def skin(node, V, T, sgn=1, k=None, off=0.):
    """triangles on the body: exact normals and place in the paint picture; the seam runs along the belly"""
    P, F, U, N = [], [], [], []; ids = {}; A = angle(V); NN = normal(V[:, 1], A); Vv = (A + math.pi / 2) / TAU % 1.
    for t in T:
        c = V[t].mean(0); tri = []
        for i in t:
            v = Vv[i]; mid = (math.atan2(c[2] - PAR[1](c[1]), c[0]) + math.pi / 2) / TAU % 1.
            if v < .1 and mid > .5: v += 1
            if v > .9 and mid < .5: v -= 1
            key = (i, v > .5)
            if key not in ids: ids[key] = len(P); P.append(V[i] + NN[i] * off); N.append(NN[i] * sgn); U.append(((V[i][1] - Y0) / (Y1 - Y0), v * .78))
            tri.append(ids[key])
        g = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
        if np.linalg.norm(g) < 1e-9: continue
        F.append(tri if np.dot(g, NN[t].mean(0)) * sgn > 0 else tri[::-1])
    put(node, P, N, F, k, np.array(U))
V, T, I = boolean(shell, 'DIFFERENCE'); print('shell', len(T), {n: int((I == n).sum()) for n in set(I)}); skin('body', V, T[I == 'outer'])
LINER = col(.16, .16, .165, .85); inside = T[I == 'inner']; skin('pit', V, inside, -1, LINER)
def flat(node, V, T, k):
    P, N, F = [], [], []
    for t in T:
        g = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); l = np.linalg.norm(g)
        if l < 1e-9: continue
        F.append([len(P), len(P) + 1, len(P) + 2]); P += list(V[t]); N += [g / l] * 3
    put(node, P, N, F, k)
flat('body', V, T[I == 'cut'], RUB)
pane = mesh_ob('pane', loft(YB, 60, -.010)); pane.data.materials.append(mats[0]); V, T, I = boolean(pane, 'INTERSECT'); skin('glass', V, T[I == 'outer'], 1, col(.02, .025, .03, .05))
# the simple one for far away
y = np.array([Y0, -4.0, -2.85, -2.05, -1.25, -.45, .22, .82, 1.6, 2.22, 2.5, 2.615]); a = np.arange(16) * TAU / 16 - math.pi / 2; G = surf(y[:, None], a[None, :]); n = 16
skin('lo', G.reshape(-1, 3), np.array([t for i in range(len(y) - 1) for j in range(n) for p, q, r, s in [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)] for t in ((p, q, r), (p, r, s))]))

# ------------------------------------------------------------------ tail: ring with the fan in it, fin, tailplane
FY, FZ, FR = -5.26, 2.08, .50; BL, YE = dict(uv=SW['black']), dict(uv=SW['yellow'])
def ring(seg, node):
    pr = [(FR, -.13), (FR + .015, -.155), (FR + .05, -.17), (FR + .12, -.155), (FR + .19, -.11), (FR + .235, -.05), (FR + .245, 0)]; pr = pr + [(r, -h) for r, h in pr[-2::-1]]
    R = [[(h, FY + r * math.cos(TAU * j / seg), FZ + r * math.sin(TAU * j / seg)) for j in range(seg)] for r, h in pr]; bm_put(node, fix(grid(R)), None, **BL, ang=60)
def fix(bm):      # normals away from the ring's middle line
    for f in bm.faces:
        f.normal_update(); c = f.calc_center_median(); d = Vector((0, c.y - FY, c.z - FZ)); o = d.normalized() * (FR + .12); q = Vector((c.x, d.y - o.y, d.z - o.z))
        if f.normal.dot(q) < 0: f.normal_flip()
    return bm
ring(40, 'body'); ring(14, 'lo')
wall = grid([[(h, FY + FR * math.cos(TAU * j / 40), FZ + FR * math.sin(TAU * j / 40)) for j in range(40)] for h in (-.13, .13)]);
for f in wall.faces:
    f.normal_update(); c = f.calc_center_median()
    if f.normal.dot(Vector((0, c.y - FY, c.z - FZ))) > 0: f.normal_flip()
bm_put('body', wall, col(.03, .03, .032, .4)); bm_put('lo', lathe([(0, -.04), (FR, -.04), (FR, .04), (0, .04)], 14, 'x', (0, FY, FZ)), col(.02, .02, .022, .5))
def smoothfin(node, S, n, k, **kw):
    R = []
    for z, le, te, x, th in S: R.append([(x + math.copysign(1, math.sin(t)) * th * (1.9 * math.sqrt(max((1 - math.cos(t)) / 2, 0)) * (1 - (1 - math.cos(t)) / 2) + .10 * (1 - (1 - math.cos(t)) / 2)), le + (te - le) * (1 - math.cos(t)) / 2, z) for t in [TAU * j / n for j in range(n)]])
    bm_put(node, solid(grid(R, caps=(1, 1))), k, ang=60, **kw)
FIN = [(2.50, -4.66, -5.80, 0, .115), (2.66, -4.92, -5.86, 0, .085), (2.90, -5.22, -5.98, 0, .06), (3.12, -5.46, -6.10, 0, .045), (3.26, -5.64, -6.17, 0, .032), (3.30, -5.80, -6.18, 0, .012)]
smoothfin('body', FIN, 16, None, **BL); smoothfin('lo', [FIN[0], FIN[3], FIN[5]], 6, None, **BL)
smoothfin('body', [(1.42, -5.05, -5.55, 0, .05), (1.24, -5.22, -5.62, 0, .03), (1.20, -5.30, -5.62, 0, .012)], 12, None, **BL)
for s in (-1, 1):      # tailplane with end plates, yellow tips
    bm_put('body', foil((s * .12, -4.02, -4.40, 1.99, 1), (s * .80, -4.10, -4.38, 2.02, 1), 'x', 14), None, **BL, ang=60); bm_put('body', foil((s * .80, -4.10, -4.38, 2.02, 1), (s * .855, -4.13, -4.37, 2.022, .8), 'x', 14), None, **YE, ang=60); bm_put('lo', foil((s * .12, -4.02, -4.40, 1.99, 1), (s * .855, -4.12, -4.37, 2.02, 1), 'x', 6), None, **BL)
    smoothfin('body', [(1.80, -4.20, -4.46, s * .845, .018), (2.02, -4.06, -4.42, s * .855, .022), (2.26, -4.24, -4.52, s * .865, .016), (2.30, -4.32, -4.53, s * .866, .006)], 10, None, **BL)
for t in range(3): u = t * TAU / 3 + .5; bm_put('body', tube([(-.10, FY + math.cos(u) * .10, FZ + math.sin(u) * .10), (-.10, FY + math.cos(u) * (FR + .01), FZ + math.sin(u) * (FR + .01))], .022, 6), DARK)
bm_put('body', lathe([(0, -.17), (.07, -.165), (.125, -.13), (.13, -.03), (0, -.03)], 18, 'x', (0, FY, FZ)), BLACK)
# fan: ten blades, centre at the origin of its own node
bm_put('fan', lathe([(0, .10), (.06, .095), (.12, .06), (.13, -.02), (0, -.02)], 18, 'x'), GREY)
for t in range(10):
    q = Matrix.Rotation(t * TAU / 10, 4, 'X'); bm_put('fan', box((0, 0, 0), (.012, .085, .37), .004, 1), col(.16, .16, .17, .4), mx=q @ Matrix.Translation((.02, 0, .305)) @ Matrix.Rotation(.75, 4, 'Z'))

# ------------------------------------------------------------------ rotor: mast and hub, five thin blades with a swept tip
HUB = 3.08
bm_put('body', lathe([(.30, 2.44), (.27, 2.60), (.20, 2.68), (.12, 2.70), (.085, 2.72), (.075, 2.98)], 20), None, **BL); bm_put('body', lathe([(.0, 2.765), (.17, 2.77), (.185, 2.79), (.185, 2.815), (.17, 2.83), (0, 2.835)], 20), STEEL)
bm_put('rotor', lathe([(0, .105), (.09, .10), (.165, .07), (.19, .03), (.19, -.035), (.12, -.07), (0, -.07)], 22), BLACK)
bm_put('rotor', lathe([(0, .165), (.055, .16), (.075, .10), (0, .10)], 14), STEEL)
def blade(k, node='blades', n=8, full=True):
    q = Matrix.Rotation(k * TAU / 5, 4, 'Z'); z = lambda r: .012 - .018 * (r / 5) ** 2 * 4 * .8; R = []
    for r, c, sw, th in ([(.62, .10, 0, .030), (.80, .165, 0, .024), (1.2, .185, 0, .020), (2.6, .185, 0, .017), (4.0, .18, -.015, .014), (4.45, .175, -.05, .012), (4.72, .15, -.13, .010), (4.92, .10, -.24, .007), (5.0, .035, -.31, .003)] if full else [(.6, .12, 0, .02), (4.5, .175, -.03, .012), (5.0, .05, -.28, .004)]):
        tw = .16 * (1 - r / 5); R.append([(math.cos(t) * c / 2 * math.cos(tw) + sw - .02, r, z(r) + math.sin(t) * th * (1.15 - .5 * math.cos(t + math.pi)) + math.cos(t) * c / 2 * math.sin(tw)) for t in [TAU * j / n for j in range(n)]])
    a = len(R) - 4 if full else len(R); bm_put(node, solid(grid(R[:a + 1] if full else R, caps=(1, 1))), col(.018, .018, .02, .5), mx=q, ang=50)
    if full: bm_put(node, solid(grid(R[a:a + 2], caps=(1, 1))), col(.75, .47, .015, .45), mx=q, ang=50); bm_put(node, solid(grid(R[a + 1:], caps=(1, 1))), col(.018, .018, .02, .45), mx=q, ang=50)
for k in range(5):
    blade(k); q = Matrix.Rotation(k * TAU / 5, 4, 'Z'); bm_put('rotor', box((0, .36, 0), (.11, .50, .062), .022, 2), GREY, mx=q); bm_put('rotor', lathe([(.036, -.055), (.036, .055)], 10, 'z', (0, .22, 0)), STEEL, mx=q); bm_put('rotor', lathe([(.02, -.05), (.02, .05)], 8, 'z', (0, .57, 0)), STEEL, mx=q); bm_put('rotor', tube([(.085, .17, -.27), (.095, .30, -.03)], .011, 6), STEEL, mx=q); bm_put('rotor', tube([(-.06, .20, -.02), (-.10, .46, .0)], .020, 6), DARK, mx=q)

# ------------------------------------------------------------------ on the outside: intakes, exhausts, sponsons, steps, lamps, probes, antennas, handles
def on(y, z, s, off=0.):      # a place on the skin seen from the side
    a = np.linspace(-math.pi / 2, math.pi / 2, 721); P = surf(np.full(721, y), a); i = int(np.argmin(np.abs(P[:, 2] - z))); p = P[i] + normal(np.array(y), np.array(a[i])) * off; n = normal(np.array(y), np.array(a[i])); return Vector((s * p[0], p[1], p[2])), Vector((s * n[0], n[1], n[2]))
def stick(p, n, up=(0, 1, 0)): z = n.normalized(); x = Vector(up).cross(z).normalized(); y = z.cross(x); return Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()
for s in (-1, 1):
    p, n = on(.30, 2.02, s); m = stick(p - n * .03, n)      # intake: a lip round a dark mesh
    O = [[(math.copysign(abs(math.cos(t)) ** .6, math.cos(t)) * a, math.copysign(abs(math.sin(t)) ** .6, math.sin(t)) * b, h) for t in [TAU * j / 20 for j in range(20)]] for a, b, h in [(.135, .245, .0), (.125, .235, .055), (.105, .215, .068), (.092, .20, .055), (.09, .198, .02)]]
    bm_put('body', solid(grid(O)), None, **BL, mx=m, ang=70); bm_put('body', solid(grid([[(x, y, h) for x, y, _ in O[4]] for h in (.018, .022)], caps=(1, 1))), col(.004, .004, .004, .9), mx=m)
    for i in range(7): bm_put('body', box((0, -.165 + i * .055, .040), (.185, .010, .022), 0, mx=None), col(.05, .05, .052, .5), mx=m)
    for i in range(4): bm_put('body', box((-.06 + i * .04, 0, .036), (.006, .39, .010)), col(.05, .05, .052, .5), mx=m)
    # exhaust
    e = tube([(s * .24, -1.02, 2.40), (s * .30, -1.35, 2.47), (s * .38, -1.66, 2.53)], [.12, .125, .115], 16, 5); bm_put('body', e, col(.20, .17, .145, .42, 1)); bm_put('body', lathe([(.095, 0), (.118, .0), (.121, .015), (.097, .02)], 16, 'z', (0, 0, 0)), STEEL, mx=stick(Vector((s * .381, -1.663, 2.531)), Vector((s * .25, -.93, .18)))); bm_put('body', lathe([(0, 0), (.10, .001)], 16), col(.004, .004, .004, .9), mx=stick(Vector((s * .3815, -1.667, 2.5315)), Vector((s * .25, -.93, .18))))
    # wheel housing and step
    bm_put('body', egg([(.62, s * .80, .60, .02, .02), (.50, s * .82, .595, .08, .07), (.22, s * .85, .585, .135, .125), (-.20, s * .87, .58, .155, .165), (-.75, s * .86, .60, .15, .19), (-1.15, s * .80, .66, .13, .165), (-1.50, s * .70, .76, .08, .10), (-1.72, s * .62, .83, .02, .03)], 18, .8), None, **YE, ang=60)
    bm_put('body', box((s * .93, 1.18, .375), (.13, 1.02, .022), .009, 1), BLACK); bm_put('body', box((s * .93, 1.18, .389), (.10, .96, .004)), col(.03, .03, .03, .95))
    for y in (.82, 1.52): bm_put('body', tube([(s * .70, y, .50), (s * .93, y, .37)], .016, 6), DARK)
    # door handles, rail of the sliding door, hinges
    for y, z in ((.86, .98), (.56, .98)): p, n = on(y, z, s, .012); bm_put('body', box((0, 0, 0), (.030, .15, .020), .008, 1), BLACK, mx=stick(p, n))
    for y0, y1, z in ((-.92, -1.62, 1.42),): bm_put('body', tube([on(y, z, s, .006)[0] for y in np.linspace(y0, y1, 5)], .012, 6, 2), DARK)
    for z in (.78, 1.0): p, n = on(1.96, z, s, .006); bm_put('body', box((0, 0, 0), (.05, .030, .018), .006, 1), BLACK, mx=stick(p, n))
    # probe, mirror-like static wick, landing lamp, position lamp
    p, n = on(2.32, 1.04, s); bm_put('body', tube([p, p + n * .07, p + n * .085 + Vector((0, .06, 0)), p + n * .085 + Vector((0, .22, 0))], [.012, .012, .010, .007], 7, 3), ALU)
    p, n = on(2.46, .72, s, -.004); bm_put('body', lathe([(.050, 0), (.056, .008), (.050, .014), (.046, .008)], 16), STEEL, mx=stick(p, n)); bm_put('body', lathe([(.047, .006), (0, .011)], 16), col(.80, .80, .78, .08), mx=stick(p, n))
    bm_put('body', lathe([(.030, 0), (.028, .02), (.016, .034), (0, .038)], 10), col(.65, .015, .01, .1) if s < 0 else col(.01, .42, .10, .1), mx=stick(Vector((s * 1.015, .02, .62)), Vector((s, .15, 0))))
    # wiper
    p, n = on(2.17, 1.255, s, .012); q, m2 = on(1.72, 1.52, s, .014); bm_put('body', tube([p, (p + q) / 2 + n * .010, q], .007, 5, 3), BLACK); bm_put('body', lathe([(.020, -.02), (.020, .008), (0, .012)], 8), BLACK, mx=stick(p, n))
bm_put('body', lathe([(0, .062), (.03, .056), (.048, .03), (.05, 0), (.05, -.02)], 14, 'z', (0, -.72, 2.595)), col(.65, .015, .01, .12)); bm_put('body', lathe([(0, -.045), (.03, -.04), (.045, -.01), (.045, .02)], 12, 'z', (0, -.15, .415)), col(.65, .015, .01, .12))      # beacons
bm_put('body', lathe([(.020, 0), (.018, -.02), (0, -.028)], 8, 'y', (0, -6.165, 3.20)), col(.8, .8, .8, .1))
def fin(p, h, c, up=1, sweep=.6): z0 = p[2]; smoothfin('body', [(z0 - .01 * up, p[1] + c / 2, p[1] - c / 2, p[0], .012), (z0 + up * h * .8, p[1] + c / 2 - h * sweep, p[1] - c / 2 - h * sweep * .5, p[0], .009), (z0 + up * h, p[1] + c / 2 - h * sweep * 1.25, p[1] - c / 2 - h * sweep * .6, p[0], .004)], 8, col(.72, .72, .70, .4) if up < 0 else BLACK)
fin((0, -2.75, 2.27), .17, .15); fin((0, -3.35, 2.235), .13, .12); fin((.0, .62, .425), .15, .15, -1); fin((0, -.75, .455), .12, .13, -1); fin((0, -3.05, 1.63), .12, .12, -1)
bm_put('body', lathe([(.055, 0), (.05, .018), (0, .026)], 14, 'z', (0, -2.50, 2.30)), col(.72, .72, .70, .4)); bm_put('body', tube([(0, -2.25, 2.33), (.0, -2.40, 2.62), (0, -2.62, 2.88)], [.007, .005, .003], 5, 3), BLACK)
bm_put('body', box((0, .84, 2.02), (.014, .16, .16), .004, 1, Matrix.Rotation(-.5, 4, 'X')), BLACK); bm_put('body', box((0, 2.44, .565), (.012, .14, .13), .004, 1, Matrix.Rotation(.5, 4, 'X')), BLACK)      # wire cutters
for i in range(5):      # louvres behind the mast
    for s in (-1, 1): p, n = on(-.62 - i * .10, 2.30, s, .004); bm_put('body', box((0, 0, 0), (.20, .035, .014), .004, 1), BLACK, mx=stick(p, n))
# lo: exhaust, wheels
for s in (-1, 1): bm_put('lo', egg([(.62, s * .80, .60, .02, .02), (-.20, s * .87, .58, .155, .165), (-1.72, s * .62, .83, .02, .03)], 6), None, **YE); bm_put('lo', lathe([(.16, -.05), (.16, .05)], 8, 'x', (s * .88, -.72, .17)), RUB)
bm_put('lo', lathe([(.14, -.10), (.14, .10)], 8, 'x', (0, 1.58, .15)), RUB); bm_put('lo', lathe([(.30, 2.4), (.12, 2.7), (.08, 3.05), (0, 3.18)], 8), BLACK)

# ------------------------------------------------------------------ wheels; every leg turns round its own origin
def wheel(node, x, y, z, r, w):
    bm_put(node, lathe([(r * .62, -w / 2), (r * .9, -w / 2), (r, -w * .28), (r, w * .28), (r * .9, w / 2), (r * .62, w / 2)], 20, 'x', (x, y, z)), RUB); bm_put(node, lathe([(0, -w * .36), (r * .22, -w * .42), (r * .5, -w * .30), (r * .64, -w * .42), (r * .64, w * .42), (r * .5, w * .30), (r * .22, w * .42), (0, w * .36)], 16, 'x', (x, y, z)), ALU)
GN, GM = (0, 1.58, .62), (.88, -.52, .64)
wheel('gearN', -.075, 0, .15 - GN[2], .15, .075); wheel('gearN', .075, 0, .15 - GN[2], .15, .075); bm_put('gearN', tube([(0, .02, .02), (0, .0, -.24)], .032, 10), col(.62, .62, .60, .4)); bm_put('gearN', tube([(0, 0, -.22), (0, 0, .15 - GN[2])], .021, 10), ALU); bm_put('gearN', tube([(-.10, 0, .15 - GN[2]), (.10, 0, .15 - GN[2])], .018, 8), STEEL); bm_put('gearN', tube([(0, .24, .02), (0, .02, -.20)], .014, 7), STEEL)
for s, nm in ((-1, 'gearL'), (1, 'gearR')):
    wheel(nm, s * .0, -.20, .17 - GM[2], .17, .10); bm_put(nm, tube([(0, .0, .02), (0, -.10, -.24), (0, -.20, .17 - GM[2] + .02)], [.034, .032, .024], 10, 3), col(.62, .62, .60, .4)); bm_put(nm, tube([(s * -.07, -.20, .17 - GM[2]), (s * .06, -.20, .17 - GM[2])], .020, 8), STEEL); bm_put(nm, tube([(0, .22, .03), (0, -.06, -.17)], .014, 7), STEEL); bm_put(nm, box((s * .075, -.02, -.13), (.010, .20, .26), .004, 1), None, **YE)
# lamp under the nose: turns about its own centre, looks along +y
bm_put('body', lathe([(.06, .50), (.075, .44), (.07, .405), (0, .40)], 14, 'z', (0, 2.05, 0)), BLACK)
bm_put('lamp', lathe([(0, -.115), (.06, -.10), (.10, -.05), (.115, .02), (.112, .085), (.095, .095), (.092, .06), (0, .05)], 20, 'y'), BLACK); bm_put('lamp', lathe([(.092, .064), (.05, .078), (0, .083)], 18, 'y'), col(.85, .85, .82, .06)); bm_put('lamp', box((0, 0, .09), (.03, .05, .09), .006), DARK)

# ------------------------------------------------------------------ inside
FL = .555; SEATX, SEATY = .40, .92
bm_put('pit', box((0, .62, FL - .02), (1.62, 3.3, .04)), col(.060, .060, .063, .95))
def seat(x, y, node='pit', c=col(.030, .030, .034, .8), c2=col(.42, .26, .012, .7)):
    bm_put(node, box((x, y, FL + .10), (.34, .34, .18), .03, 1), DARK); bm_put(node, box((x, y + .02, FL + .245), (.45, .46, .11), .045, 2), c); t = Matrix.Rotation(.16, 4, 'X'); bm_put(node, box((x, y - .245, FL + .56), (.44, .10, .62), .045, 2, t), c); bm_put(node, box((x, y - .310, FL + .935), (.24, .075, .17), .035, 2, t), c)
    for s in (-1, 1): bm_put(node, box((x + s * .195, y - .17, FL + .52), (.055, .05, .46), .02, 1, t), c); bm_put(node, box((x + s * .085, y - .192, FL + .60), (.035, .012, .50), 0, 1, t), c2)
for s in (-1, 1): seat(s * SEATX, SEATY)
for x in (-.48, 0, .48): seat(x, -.62)
P_ = [(1.62, .56), (1.62, 1.19), (1.57, 1.235), (1.60, 1.275), (1.72, 1.285), (2.02, 1.13), (2.18, .98), (2.18, .60)]      # instrument panel with its hood
def slab(x0, x1, taper=1.): return solid(grid([[(x * (1 if y < 1.9 else taper), y, z) for y, z in P_] for x in (x0, -.3, .3, x1)], caps=(1, 1)))
bm_put('pit', slab(-.60, .60, .72), col(.040, .040, .043, .9), ang=30); bm_put('pit', box((0, 1.22, FL + .13), (.19, .86, .26), .03, 1), col(.026, .026, .028, .8)); bm_put('pit', box((0, 1.40, FL + .275), (.165, .40, .02), .006), col(.045, .045, .048, .6))
rng = np.random.default_rng(4)
for i in range(8):
    for j in range(3): c = [(.5, .5, .48), (.45, .30, .02), (.30, .30, .32)][int(rng.integers(3))]; bm_put('pit', box((-.05 + j * .05, 1.24 + i * .045, FL + .290), (.026, .020, .014)), col(*c, .5))
for x in (-.40, .0, .40):      # screen frames; the pictures are drawn by the game
    bm_put('pit', box((x, 1.606, 1.085), (.335 if x else .30, .018, .235), .008, 1), col(.012, .012, .013, .5))
    for i in range(5): bm_put('pit', box((x - .11 + i * .055, 1.594, .977), (.026, .010, .010)), GREY)
def quad(x, w, z, h, y, u0, u1): put('screen', [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, -1, 0)] * 4, [(0, 1, 2), (0, 2, 3)], col(0, 0, 0, .3), np.array([(u0, 0), (u1, 0), (u1, 1), (u0, 1)]))
quad(-.40, .300, 1.095, .19, 1.5955, .667, 1); quad(0, .266, 1.095, .19, 1.5955, .333, .667); quad(.40, .300, 1.095, .19, 1.5955, 0, .333)
bm_put('pit', lathe([(0, .055), (.04, .05), (.055, 0), (.055, -.05)], 14, 'z', (0, 1.74, 1.30)), BLACK)      # compass
for s in (-1, 1):
    x = s * SEATX; bm_put('pit', tube([(x, 1.34, FL), (x, 1.36, FL + .22), (x, 1.24, FL + .40), (x, 1.215, FL + .49)], .014, 8, 4), GREY); bm_put('pit', tube([(x, 1.217, FL + .48), (x, 1.205, FL + .56), (x, 1.225, FL + .605)], [.021, .023, .018], 9, 3), BLACK)
    x = s * SEATX - .27; bm_put('pit', tube([(x, .72, FL + .10), (x, .98, FL + .235), (x, 1.13, FL + .315)], .015, 8, 3), GREY); bm_put('pit', tube([(x, 1.05, FL + .272), (x, 1.15, FL + .325)], .024, 9), BLACK)
    for q in (-.10, .10): bm_put('pit', box((s * SEATX + q, 1.60, FL + .12), (.085, .03, .15), .008, 1, Matrix.Rotation(-.5, 4, 'X')), GREY)
bm_put('pit', box((0, .74, 1.905), (.23, .34, .05), .015, 1, Matrix.Rotation(-.22, 4, 'X')), DARK)      # overhead switches
for i in range(4):
    for j in range(4): bm_put('pit', box((-.09 + j * .06, .66 + i * .055, 1.895 - i * .0125), (.012, .012, .03)), col(.5, .5, .48, .5))
# a pilot for the machine that flies by itself
SK, SU, HE = col(.42, .25, .17, .6), col(.020, .030, .065, .85), col(.62, .63, .65, .25); x, y, z = SEATX, SEATY, FL + .32
def limb(pts, r, c, seg=9): bm_put('pilot', tube(pts, r, seg, 4), c)
limb([(x, y - .06, z - .02), (x, y - .09, z + .18), (x, y - .125, z + .40), (x, y - .12, z + .52)], [.155, .16, .175, .07], SU, 12); limb([(x, y - .12, z + .49), (x, y - .10, z + .62)], [.055, .05], SK); bm_put('pilot', lathe([(0, .125), (.06, .115), (.105, .06), (.118, 0), (.112, -.06), (.085, -.10), (0, -.105)], 16, 'z', (x, y - .10, z + .70)), HE); bm_put('pilot', box((x, y - .015, z + .70), (.17, .07, .075), .03, 2), col(.01, .012, .015, .08)); bm_put('pilot', box((x, y - .01, z + .615), (.11, .09, .08), .03, 1), SK)
for s in (-1, 1):
    limb([(x + s * .09, y - .02, z + .02), (x + s * .11, y + .22, z + .09), (x + s * .11, y + .40, z + .08), (x + s * .11, y + .52, z - .10), (x + s * .11, y + .62, z - .27)], [.085, .08, .062, .052, .042], SU); bm_put('pilot', box((x + s * .11, y + .68, z - .28), (.09, .24, .07), .025, 1), BLACK)
limb([(x + .19, y - .10, z + .42), (x + .24, y + .02, z + .20), (x + .13, y + .20, z + .16), (x + .02, y + .28, z + .20)], [.062, .052, .042, .034], SU); limb([(x - .19, y - .10, z + .42), (x - .27, y - .04, z + .18), (x - .28, y + .12, z + .05), (x - .27, y + .20, z + .01)], [.062, .052, .042, .034], SU)
for p in ((x, y + .295, z + .21), (x - .27, y + .22, z)): bm_put('pilot', box(p, (.07, .09, .08), .028, 1), BLACK)

print('modelled', round(time.time() - T0))
# ------------------------------------------------------------------ how much open sky each place sees
def merge(n): L = NODE[n]; o = 0; A = [[], [], [], [], []]; [(A[i].append(x[i] + (0 if i < 4 else sum(len(q[0]) for q in L[:k])))) for k, x in enumerate(L) for i in range(5)]; return [np.concatenate(a) for a in A]
AT = {'fan': (0, FY, FZ), 'rotor': (0, 0, HUB), 'blades': (0, 0, HUB), 'gearN': GN, 'gearL': (-GM[0], GM[1], GM[2]), 'gearR': GM, 'lamp': (0, 2.05, .335)}; MESH = {n: merge(n) for n in NODE}
def tree(ns, at=False): P, F, o = [], [], 0; [(P.append(MESH[n][0] + (AT.get(n, (0, 0, 0)))), F.append(MESH[n][4])) for n in ns]; c = np.cumsum([0] + [len(p) for p in P[:-1]]); return BVHTree.FromPolygons(np.concatenate(P).tolist(), np.concatenate([f + k for f, k in zip(F, c)]).tolist())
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
OUTB = tree(['body', 'glass']); INB = tree(['body', 'pit'])
for n, tr, far, lo in (('pit', INB, .9, .45), ('body', OUTB, .5, .35), ('rotor', None, 0, 1), ('pilot', INB, .5, .4)):
    if tr is None: continue
    M = MESH[n]; own = M[3][:, 3] > .015; P = M[0][own]; k = ao(tr if n != 'pilot' else tree(['pilot', 'pit']), P, M[1][own], far); k = lo + (1 - lo) * k; M[3][np.ix_(own, [0, 1, 2])] *= np.sqrt(k)[:, None]; print(n, 'ao', k.min(), k.mean())
print('ao for paint', round(time.time() - T0)); W, H = 2048, 1024; HB = int(H * .78); gu, gv = 384, 150; yy = Y0 + (np.arange(gu) + .5) / gu * (Y1 - Y0); aa = (np.arange(gv) + .5) / gv * TAU - math.pi / 2; GP = surf(yy[None, :], aa[:, None], .001); GN_ = normal(np.broadcast_to(yy[None, :], (gv, gu)), np.broadcast_to(aa[:, None], (gv, gu))); AOI = ao(OUTB, GP.reshape(-1, 3), GN_.reshape(-1, 3), .55, .012).reshape(gv, gu)
AOI = np.asarray(Image.fromarray((np.clip(AOI, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)).resize((W, HB), Image.BICUBIC)).astype(float) / 255

print('paint', round(time.time() - T0))
# ------------------------------------------------------------------ paint: every texel knows its place on the body, the design is drawn in the side view
yy = Y0 + (np.arange(W) + .5) / W * (Y1 - Y0); aa = (np.arange(HB) + .5) / HB * TAU - math.pi / 2; TP = surf(yy[None, :], aa[:, None]); X, Y, Z = TP[..., 0], TP[..., 1], TP[..., 2]; SIDE = np.where(X >= 0, 1, -1); PX = .0052
SD, Ys, Zs = {}, Y[::2, ::2].astype(np.float32), Z[::2, ::2].astype(np.float32)
def sd(P):      # signed distance to a polygon in the side view, inside negative; worked out at half size and remembered
    P = np.asarray(P, np.float32); key = P.tobytes()
    if key in SD: return SD[key]
    d = np.full(Ys.shape, 1e9, np.float32); c = np.zeros(Ys.shape, bool)
    for i in range(len(P)):
        (ax, ay), (bx, by) = P[i - 1], P[i]; ex, ey = bx - ax, by - ay; wx, wy = Ys - ax, Zs - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9), 0, 1); np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2, out=d)
        if ay != by: c ^= ((ay > Zs) != (by > Zs)) & (Ys < (bx - ax) * (Zs - ay) / (by - ay) + ax)
    SD[key] = np.asarray(Image.fromarray(np.where(c, -1, 1).astype(np.float32) * np.sqrt(d)).resize((W, HB), Image.BILINEAR)); return SD[key]
cov = lambda d, w=PX: np.clip(.5 - d / w / 1.6, 0, 1)
def curve(pts, w):      # a sweeping band with a width that changes: points (y, z), widths
    P = np.array(pts, float); t = np.linspace(0, len(P) - 1, 60); f = [pchip(np.arange(len(P), dtype=float), P[:, k]) for k in (0, 1)]; W_ = pchip(np.arange(len(w), dtype=float), np.array(w, float)); Q = np.stack([f[0](t), f[1](t)], 1); d = np.gradient(Q, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); q = W_(t)[:, None] / 2; return np.concatenate([Q + n * q, (Q - n * q)[::-1]])
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FONT = FONT if os.path.exists(FONT) else None
def text(s, y0, z0, h, slant=.0, squeeze=.86, side=0):
    f = ImageFont.truetype(FONT, 160) if FONT else ImageFont.load_default(160); b = f.getbbox(s); im = Image.new('L', (b[2] - b[0] + 20, b[3] - b[1] + 20)); ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), s, font=f, fill=255); im = np.asarray(im.filter(ImageFilter.GaussianBlur(2))).astype(float) / 255; px = h / (b[3] - b[1])
    v = im.shape[0] - 10 - (Z - z0) / px; o = 0
    for sg in (1, -1):
        if side and sg != side: continue
        u = ((Y - y0) * sg - slant * (Z - z0)) / (px * squeeze) + im.shape[1] / 2; i, j = np.clip(v.astype(int), 0, im.shape[0] - 1), np.clip(u.astype(int), 0, im.shape[1] - 1); ok = (u > 0) & (u < im.shape[1]) & (v > 0) & (v < im.shape[0]) & (SIDE == sg); o = o + np.where(ok, im[i, j], 0)
    return np.clip(o, 0, 1)
def livery(c1, c2, t1, t2, words):
    C = np.ones(Y.shape + (3,)) * c1; R = np.full(Y.shape, .10); mix = lambda m, c: C * (1 - m[..., None]) + np.array(c) * m[..., None]
    band = rnd([(2.9, 1.03), (1.95, .985), (.72, 1.01), (-.30, 1.045), (-1.18, 1.20), (-1.62, 1.50), (-.98, 1.86), (-.2, 1.93), (.80, 1.90), (1.15, 1.99), (1.35, 2.4), (2.9, 2.4)], .10)
    C = mix(cov(sd(band)), c2); C = mix(cov(sd(curve([(-2.55, 2.42), (-1.72, 1.95), (-1.42, 1.25), (-1.30, .55), (-1.22, .30)], [.62, .40, .27, .20, .16]))), c2); C = mix(cov(sd(curve([(-1.42, 2.62), (-1.22, 2.05), (-1.02, 1.05), (-.92, .30)], [.03, .075, .06, .045]))), c2)
    C = mix(cov(sd(np.array([(-2.05, 2.7), (-1.98, 1.9), (-2.30, 1.2), (-2.30, .9), (-6, .9), (-6, 2.7)]))), c2); C = mix(cov(Z - .492 - .10 * np.clip(-.9 - Y, 0, 9)), c2)
    C = mix(cov(sd(curve([(-2.22, 2.06), (-3.0, 2.085), (-4.2, 2.10), (-4.75, 2.12)], [.035, .030, .022, .010]))), c1)
    for s, y, z, h, on_y, sl in words: C = mix(text(s, y, z, h, sl), t1 if on_y else t2)
    line = np.zeros(Y.shape); hi = np.zeros(Y.shape)
    def seam(d, w=.0085, k=1.): nonlocal line, hi; line = np.maximum(line, cov(np.abs(d) - w / 2) * k); hi = np.maximum(hi, cov(np.abs(d - .009) - .003) * .5 * k)
    for P in (DOOR1, DOOR2): seam(sd(P))
    for P in ([(.95, 2.03), (.95, 2.5), (-.30, 2.7), (-.30, 1.98)], [(-.34, 1.98), (-.34, 2.7), (-1.30, 2.7), (-1.30, 2.02)], [(-1.05, .75), (-1.05, 1.15), (-1.40, 1.25), (-1.45, .85)], [(2.30, .56), (2.30, .30), (.9, .30), (.9, .47)], [(-2.62, 0), (-2.62, 3), (-2.66, 3), (-2.66, 0)], [(-4.62, 0), (-4.62, 3), (-4.66, 3), (-4.66, 0)]): seam(sd(rnd(P, .05)), .0075, .8)
    riv = np.zeros(Y.shape)
    for P, st in ((DOOR2, .06),): pass
    for y in (-2.56, -2.72, -4.56): t = (aa[:, None] / TAU * 60) % 1; riv = np.maximum(riv, cov(np.sqrt((Y - y) ** 2 + ((t - .5) * .024) ** 2) - .0035))
    cap = np.hypot(Y + .62, Z - 1.02); seam(np.where(SIDE < 0, 9, cap - .062), .007)
    C *= (1 - .78 * line - .35 * riv)[..., None]; C += (hi * (1 - line) * .07)[..., None] * np.array([1, 1, 1]); R = np.maximum(R, line * .6)
    rub = np.zeros(Y.shape)
    for k, P in WIN.items(): d = np.where(np.abs(X) < INNER[k] - .012, 9, sd(P)); rub = np.maximum(rub, cov(d - .016)); G = cov(d + .004); C = mix(cov(d - .016), (.010, .010, .010)); C = mix(G, (.012, .018, .024)); R = np.where(d < .016, .5, R); R = np.where(d < -.004, .04, R)
    dirt = np.clip((.62 - Z) * 1.2, 0, .25) + np.clip(np.exp(-((Y + 1.9) / .5) ** 2) * np.clip(Z - 2.25, 0, 1) * 2, 0, .35); C *= (1 - .35 * dirt)[..., None]
    A = .42 + .58 * AOI; C = C * A[..., None]; return C, np.clip(R + .10 * dirt, .04, 1)
def finish(name, C, R, sw):
    full = np.zeros((H, W, 3)); rr = np.full((H, W), .10); full[:HB], rr[:HB] = C, R; full[HB:] = sw[0]
    full[HB:, int(W * .935):] = sw[1]; s = np.where(full <= .0031308, full * 12.92, 1.055 * np.maximum(full, 1e-9) ** (1 / 2.4) - .055); Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)[::1]).save(os.path.join(OUT, name + '.webp'), quality=90, method=6); return rr
YEL, BLK, WHT, NAVY = (.86, .44, .004), (.0075, .0075, .0085), (.70, .71, .72), (.010, .022, .075)
C, R = livery(YEL, BLK, BLK, YEL, [('KESAR BAY AIR', .08, .825, .10, 1, .16), ('KB 07', -3.35, 1.845, .16, 0, .14)]); rr = finish('heli', C, R, (BLK, YEL))
Image.fromarray(np.stack([np.zeros_like(rr), np.clip(rr, 0, 1), np.zeros_like(rr)], -1).__mul__(255).astype(np.uint8)).save(os.path.join(OUT, 'heli_m.webp'), quality=88, method=6)
C, R = livery(WHT, NAVY, NAVY, WHT, [('POLICE', .08, .795, .15, 1, .10), ('POLICE', -3.30, 1.85, .15, 0, .10)]); finish('heli_p', C, R, (NAVY, WHT))

print('write', round(time.time() - T0))
# ------------------------------------------------------------------ write
J = {'asset': {'version': '2.0'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'materials': [{'name': 'heli'}]}; B = bytearray()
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
    big = c > 65535; ix = view(F.astype(np.uint32 if big else np.uint16).reshape(-1), 34963, componentType=5125 if big else 5123, count=F.size, type='SCALAR'); J['meshes'].append({'name': n, 'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}); a = AT.get(n, (0, 0, 0)); J['nodes'].append({'name': n, 'mesh': len(J['meshes']) - 1, 'translation': [float(x) for x in ce], 'scale': [sc] * 3, 'extras': {'at': [float(a[0]), float(a[2]), float(-a[1])]}}); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1); print(n, len(F), 'tris', c, 'verts'); tot += len(F)
J['buffers'] = [{'byteLength': len(B), 'uri': 'data:application/octet-stream;base64,' + base64.b64encode(bytes(B)).decode()}]; json.dump(J, open(os.path.join(OUT, 'heli.gltf.json'), 'w'), separators=(',', ':')); print('total', tot, [(f, os.path.getsize(os.path.join(OUT, f))) for f in ('heli.gltf.json', 'heli.webp', 'heli_m.webp', 'heli_p.webp')])
