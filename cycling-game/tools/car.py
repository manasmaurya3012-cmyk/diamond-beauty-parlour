"""The detailed cars. usage: python car.py <name> [preview]   makes assets/<name>.gltf.json and its picture. The design is in car_<name>.py.
A body is a smooth surface over two measures: u runs from the middle of the tail round the side to the middle of the nose, v from the sill up over the shoulder to the centre line.
It comes from a stack of rings, and is then cut into panels (doors, bonnet, lamps, windows) along lines drawn in side, top or front view. x right, y forward, z up, metres."""
import sys, time; T0 = time.time()
from shapes import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V3 = Vector; NAME = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'assets'); FINE = True; MIR = Matrix.Scale(-1, 4, (1, 0, 0))
say = lambda *a: print(*a, round(time.time() - T0, 1), flush=True)
cur = lambda p: pchip(*np.array(p, float).T)
# ------------------------------------------------------------------ surfaces
class Ring:
    """one line round the car: w half width by y, z height by y, ends F and R, how square the corners are, where they begin"""
    def __init__(s, w, z, F, R, nF=2.4, nR=2.6, cF=.75, cR=.55, zF=None, zR=None): s.w, s.z = cur(w), cur(z); s.F, s.R, s.nF, s.nR, s.cF, s.cR = F, R, nF, nR, cF, cR; s.zF, s.zR = zF, zR
    def at(s, u, U):      # U: where along y the side part has its places
        if u <= U[0][0]: k, E, c, n = u / U[0][0], s.R, s.R + s.cR, s.nR
        elif u >= U[-1][0]: k, E, c, n = (1 - u) / (1 - U[-1][0]), s.F, s.F - s.cF, s.nF
        else: k = None
        if k is None:
            a, b = s.R + s.cR, s.F - s.cF; t = (u - U[0][0]) / (U[-1][0] - U[0][0]); y = float(U_(t, U)); y = a + (y - U[0][1]) / (U[-1][1] - U[0][1]) * (b - a); return [float(s.w(y)), y, float(s.z(y))]
        th = k * math.pi / 2; q = 2 / n; y = c + (E - c) * math.cos(th) ** q; x = float(s.w(c)) * math.sin(th) ** q; return [x, y, float(s.z(y))]
def U_(t, U): return np.interp(t, [(a - U[0][0]) / (U[-1][0] - U[0][0]) for a, _ in U], [b for _, b in U])
def basis(m, t, tight=()):      # weights of m control rows at places t (0..1); rows in tight pull the surface all the way to themselves
    idx = []; [idx.extend([i] * (3 if i in (0, m - 1) else 1 + tight[i] if isinstance(tight, dict) and i in tight else 1)) for i in range(m)]; n = len(idx); W = np.zeros((len(t), m)); s = np.clip(t, 0, 1) * (n - 3); i = np.minimum(s.astype(int), n - 4); f = s - i
    B = np.stack([(1 - f) ** 3, 3 * f ** 3 - 6 * f ** 2 + 4, -3 * f ** 3 + 3 * f ** 2 + 3 * f + 1, f ** 3], 1) / 6
    for j in range(4): np.add.at(W, (np.arange(len(t)), np.array(idx)[i + j]), B[:, j])
    return W
class Surf:
    def __init__(s, rings, U, nu=420, nv=200, cols=30, tight={}, disp=None):
        us = np.concatenate([np.linspace(0, U[0][0], 9)[:-1], np.linspace(U[0][0], U[-1][0], cols), np.linspace(U[-1][0], 1, 10)[1:]]); C = np.array([[r.at(u, U) for u in us] for r in rings]); C[:, 0, 0] = C[:, -1, 0] = 0
        # round the car: a smooth line through the places; upwards: a B-spline pulled by the rings
        t = us; q = np.linspace(0, 1, nu); D = np.stack([[np.interp(q, t, C[j, :, a]) for a in range(3)] for j in range(len(rings))]); G = np.einsum('vj,jau->vua', basis(len(rings), np.linspace(0, 1, nv), tight), D)
        k = np.array([1, 4, 6, 4, 1]) / 16      # take the corners of the polyline out
        for _ in range(3):
            for sym in (1,): E = np.concatenate([G[:, 2:0:-1] * [-1, 1, 1], G, G[:, -2:-4:-1] * [-1, 1, 1]], 1); G = sum(k[i] * E[:, i:i + G.shape[1]] for i in range(5))
        s.G = G; s.nu, s.nv = nu, nv; s.nrm()
        if disp: s.G = G + disp(G, s.N); s.G[-1, :, 0] = 0; s.nrm()
        s.Lu = np.linalg.norm(np.diff(s.G, axis=1), axis=2).sum(1).max(); s.Lv = np.linalg.norm(np.diff(s.G, axis=0), axis=2).sum(0).max(); P = s.G.reshape(-1, 3); F = [(a, a + 1, a + nu + 1, a + nu) for j in range(nv - 1) for a in range(j * nu, j * nu + nu - 1)]; s.tree = BVHTree.FromPolygons(P.tolist(), F); s.F = F
    def nrm(s):
        G = s.G; pad = lambda A, ax: np.concatenate([A.take([1], ax) , A, A.take([-2], ax)], ax); m = np.array([-1, 1, 1]); E = np.concatenate([G[:, 1:2] * m, G, G[:, -2:-1] * m], 1); du = E[:, 2:] - E[:, :-2]; dv = np.gradient(G, axis=0); dv[-1, :, 2] = 0 * dv[-1, :, 2]; dv[-1] = np.stack([-np.ones(G.shape[1]), 0 * G[-1, :, 0], 0 * G[-1, :, 0]], 1); N = np.cross(du, dv); l = np.linalg.norm(N, axis=2, keepdims=True); s.N = N / np.maximum(l, 1e-9); s.N[:, [0, -1], 0] = 0; s.N[-1, :, 0] = 0
        if s.N[s.nv // 3, s.nu // 2, 0] < 0: s.N = -s.N
    def at(s, uv, A=None):      # places given in metres over the sheet
        A = s.G if A is None else A; x = np.clip(np.asarray(uv, float) / [s.Lu, s.Lv], 0, 1) * [s.nu - 1, s.nv - 1]; i = np.minimum(x.astype(int), [s.nu - 2, s.nv - 2]); f = x - i; a, b = f[:, :1], f[:, 1:]; u, v = i[:, 0], i[:, 1]
        return (A[v, u] * (1 - a) + A[v, u + 1] * a) * (1 - b) + (A[v + 1, u] * (1 - a) + A[v + 1, u + 1] * a) * b
    def uv(s, p, d):      # where a line from p along d first meets the sheet
        h = s.tree.ray_cast(V3(p), V3(d))
        if h[0] is None: return None
        return s.inv(h[0], h[2])
    def inv(s, p, f):
        a = s.F[f][0]; j, i = divmod(a, s.nu); A, B, C, D = (np.array(s.G[j + y, i + x]) for y, x in ((0, 0), (0, 1), (1, 1), (1, 0))); p = np.array(p); x = y = .5
        for _ in range(8): q = (A * (1 - x) + B * x) * (1 - y) + (D * (1 - x) + C * x) * y; e = p - q; X = (B - A) * (1 - y) + (C - D) * y; Y = (D - A) * (1 - x) + (C - B) * x; J = np.stack([X, Y], 1); r = np.linalg.lstsq(J, e, rcond=None)[0]; x += r[0]; y += r[1]
        return ((i + min(1, max(0, x))) / (s.nu - 1) * s.Lu, (j + min(1, max(0, y))) / (s.nv - 1) * s.Lv)
    def near(s, p): h = s.tree.find_nearest(V3(p)); return s.inv(h[0], h[2])
def dense(P, step, closed=True):
    o = []; n = len(P)
    for i in range(n if closed else n - 1): a, b = np.array(P[i], float), np.array(P[(i + 1) % n], float); k = max(1, int(np.linalg.norm(b - a) / step + .5)); o += [a + (b - a) * j / k for j in range(k)]
    return np.array(o if closed else o + [np.array(P[-1], float)])
def side(S, P, step=.02, x=3.): return clean([S.uv((x, y, z), (-1, 0, 0)) for y, z in dense(P, step)])      # a line drawn in side view, laid on the sheet
def top(S, P, step=.02, z=3.): return clean([S.uv((max(a, 1e-4), y, z), (0, 0, -1)) for a, y in dense(P, step)])
def front(S, P, step=.02, y=4., s=1): return clean([S.uv((max(a, 1e-4), y * s, z), (0, -s, 0)) for a, z in dense(P, step)])
def along(S, c, d, ex, P, step=.012):      # drawn on a tilted plate at c, thrown along d
    d = V3(d).normalized(); ex = (V3(ex) - d * V3(ex).dot(d)).normalized(); ey = d.cross(ex); ey = ey if ey.z > 0 else -ey; return clean([S.uv(tuple(V3(c) + ex * a + ey * b - d * 1.5), tuple(d)) for a, b in dense(P, step)])
def clean(L): L = [p for p in L if p is not None]; return np.array([p for i, p in enumerate(L) if math.dist(p, L[i - 1]) > 1e-4])
def circle(r, n=40, c=(0, 0), e=1, p=2.): return [(c[0] + r * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), c[1] + r * e * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t))) for t in np.linspace(0, TAU, n, endpoint=False)]
def inside_(Q, P):      # many places in one outline
    P = np.asarray(P); x, y = Q[:, 0], Q[:, 1]; r = np.zeros(len(Q), bool); a = P; b = np.roll(P, 1, 0)
    for (ax, ay), (bx, by) in zip(a, b):
        c = (ay > y) != (by > y)
        if c.any(): r ^= c & (x < (bx - ax) * (y - ay) / ((by - ay) or 1e-12) + ax)
    return r
def cut(S, loops, step=.045, fine=None, edge=.022, box=None, lines=()):
    """cuts the sheet S along the loops {name: outline}. gives {name: (places uv, triangles)}, the rest under 'rest'. box: the part of the sheet that is wanted, as (u0, v0, u1, v1)"""
    u0, v0, u1, v1 = box or (0, 0, S.Lu, S.Lv); B = [np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]], float)]; V, E = [], []
    def add(L): b = len(V); V.extend(map(tuple, L)); E.extend((b + i, b + (i + 1) % len(L)) for i in range(len(L)))
    add(dense(B[0], step)); sn = lambda L: (lambda q: np.stack([np.where(q[:, 0] > u1 - .004, u1, np.where(q[:, 0] < u0 + .004, u0, q[:, 0])), np.where(q[:, 1] > v1 - .004, v1, q[:, 1])], 1))(np.clip(np.asarray(L, float), [u0, v0], [u1, v1])); [add(sn(L)) for L in loops.values()]
    for L in lines: b = len(V); L = sn(L); V.extend(map(tuple, L)); E.extend((b + i, b + i + 1) for i in range(len(L) - 1))
    Q = []; j = 0; v = v0 + step / 2
    while v < v1:
        Q += [(u, v) for u in np.arange(u0 + step * (.25 + .5 * (j % 2)), u1, step)]; v += step * .87; j += 1
    if fine:
        for c, r0, r1, st in fine:      # rings of closer places, round a wheel say: middle and radii in side view
            for r in np.arange(r0, r1, st): Q += [q for q in side(S, [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(-.35, math.pi + .35, int(r * 3.8 / max(st, .02)))], 9)[:-1]]
    kd = KDTree(len(V)); [kd.insert((*p, 0), i) for i, p in enumerate(V)]; kd.balance(); keep = []
    for q in Q:
        if u0 < q[0] < u1 and v0 < q[1] < v1 and kd.find((*q, 0))[2] > edge * .6: keep.append(tuple(q))
    if fine:
        k2 = KDTree(len(keep)); [k2.insert((*p, 0), i) for i, p in enumerate(keep)]; k2.balance(); dead = set()
        for i in range(len(keep) - 1, -1, -1):
            if i not in dead: dead.update(j for _, j, _ in k2.find_range((*keep[i], 0), .016) if j < i)
        keep = [p for i, p in enumerate(keep) if i not in dead]
    r = delaunay_2d_cdt([Vector(p) for p in V + keep], E, [], 0, 1e-6); P = np.array([tuple(p) for p in r[0]]); F = np.array([t for t in r[2]]); C = P[F].mean(1); own = np.array(['rest'] * len(F), dtype=object)
    for n, L in loops.items(): own[inside_(C, L)] = n
    ok = (C[:, 0] > u0) & (C[:, 0] < u1); G = S.at(P); a = np.linalg.norm(np.cross(G[F[:, 1]] - G[F[:, 0]], G[F[:, 2]] - G[F[:, 0]]), axis=1); ok &= a > 1e-9; return {n: (P, F[(own == n) & ok]) for n in ['rest', *loops]}
PAN = {}      # panels as they are cut, kept for the inside
def panel(node, S, piece, k, uv=(0, 0), gap=.0018, lip=.010, sides=(1, -1), back=None, off=0., thick=0., keep=None, lipk=None, mid=1e-4, ink=None, backink=None):
    """one piece of the sheet as sheet metal: its edge drawn in by gap, folded inwards by lip; back: colour of an inner skin; off: moved along its normals"""
    P, F = piece; use = np.unique(F); m = -np.ones(len(P), int); m[use] = np.arange(len(use)); P, F = P[use], m[F]; X, N = S.at(P), S.at(P, S.N); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; f = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); s = np.sign((f * N[F].mean(1)).sum(1)); F = np.where(s[:, None] < 0, F[:, ::-1], F)
    ed = {(a, b) for t in F for a, b in zip(t, (*t[1:], t[0]))}; rim = [(a, b) for a, b in ed if (b, a) not in ed]; rim = [(a, b) for a, b in rim if not (X[a, 0] < mid and X[b, 0] < mid)]; In = np.zeros_like(X); cnt = np.zeros(len(X))
    for a, b in rim: t = X[b] - X[a]; l = np.linalg.norm(t); n = np.cross(N[a] + N[b], t); n /= np.linalg.norm(n) + 1e-12; In[a] += n; In[b] += n; cnt[a] += 1; cnt[b] += 1
    q = np.linalg.norm(In, axis=1); e = q > 1e-6; In[e] /= q[e][:, None]; d = np.where(cnt > 1, np.minimum(2.2, 2 / np.maximum(q, .7)), 1.) * gap; X = X + In * d[:, None] * e[:, None] + N * off; c0 = X[:, 0] < mid; X[S.at(P)[:, 0] < mid, 0] = 0
    PS = [(X, N, F, k)]
    if lip and rim:
        r = np.array(rim); i = np.unique(r); w = -np.ones(len(X), int); w[i] = np.arange(len(i)); A = X[i]; I = In[i] / (np.linalg.norm(In[i], axis=1)[:, None] + 1e-9); Bk = A - N[i] * (lip if np.isscalar(lip) else lip(A)[:, None]); Bk[A[:, 0] == 0, 0] = 0; n = len(i); NN = np.concatenate([-I * .8 + N[i] * .6, -I * 1.]); NN /= np.linalg.norm(NN, axis=1)[:, None] + 1e-9; a, b = w[r[:, 0]], w[r[:, 1]]; PS.append((np.concatenate([A, Bk]), NN, np.concatenate([np.stack([b, a, a + n], 1), np.stack([b, a + n, b + n], 1)]), k if lipk is None else lipk))
    if back is not None: PS.append((X - N * (thick or lip or .004) * np.where(c0[:, None], [0., 1., 1.], 1.), -N, F[:, ::-1], back))
    uvq = P; two = lambda F_, base, I, k_: [(F_, k_, uv)] if I is None else (lambda m: [(F_[~m], k_, uv), (F_[m], I[1], I[2])])(inside_(base[F_].mean(1), I[0]))
    for n_, (X_, N_, F_, k_) in enumerate(PS):
        bk = back is not None and n_ == len(PS) - 1; base = uvq if len(X_) == len(uvq) and (n_ == 0 or bk) else np.concatenate([uvq[i], uvq[i]])
        for F2, k2, uv2 in two(F_, base, backink if bk else ink, k_):
            if not len(F2): continue
            w = np.unique(F2); m = np.zeros(len(X_), int); m[w] = np.arange(len(w)); F2 = m[F2]; Xw, Nw = X_[w], N_[w]
            for sd in sides: M = np.array([sd, 1, 1]); put(node, Xw * M, Nw * M, F2 if sd > 0 else F2[:, ::-1], k2, uv2(Xw * M, Nw * M) if callable(uv2) else uv2)
    if keep: PAN[keep] = (X, N, F, rim)
    return X, N, F, rim
def loop3(S, L, off=0.): P = S.at(L); return P + S.at(L, S.N) * off
def hoop(node, A, B, k, uv=(0, 0), sides=(1, -1), inwards=True, ang=40):      # a band between two closed lines of the same length
    c = np.mean(np.concatenate([A, B]), 0); bm = grid([[tuple(p) for p in A], [tuple(p) for p in B]]); bm.normal_update(); s = sum(f.normal.dot(V3(c) - f.calc_center_median()) * f.calc_area() for f in bm.faces)
    if (s > 0) != inwards: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    P = bm
    for sd in sides: bm_put(node, P.copy(), k, uv, ang, MIR if sd < 0 else None)
    P.free()
def both(f):      # the same thing left and right
    for s in (1, -1): f(s, MIR if s < 0 else None)
def bolt(node, c, d, r, k, h=.4): bm_put(node, lathe([(0, 0), (r, 0), (r, r * h), (r * .8, r * h * 1.4), (0, r * h * 1.4)], 6, 'z', mx=Vector((0, 0, 1)).rotation_difference(V3(d)).to_matrix().to_4x4()), k, mx=Matrix.Translation(V3(c)))
def rod(a, b, prof, seg=14, cap=True): a, b = V3(a), V3(b); d = b - a; l = d.length; bm = lathe([(r, h * l) for r, h in prof], seg, 'z', cap=cap); bm.transform(Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()); bm.verts.index_update(); return bm
def cyl(a, b, r, seg=14, bev=0.): l = (V3(b) - V3(a)).length or 1; e = bev / l; return rod(a, b, [(0, 0), (r - bev, 0), (r, e), (r, 1 - e), (r - bev, 1), (0, 1)] if bev else [(0, 0), (r, 0), (r, 1), (0, 1)], seg)
def thickp(G, t, cyc=False):      # an open skin made solid
    G = [[V3(p) for p in r] for r in G]; m = len(G[0]); N = [[None] * m for _ in G]
    for i in range(len(G)):
        for j in range(m): N[i][j] = ((G[min(i + 1, len(G) - 1)][j] - G[max(i - 1, 0)][j]).cross(G[i][min(j + 1, m - 1)] - G[i][max(j - 1, 0)])).normalized()
    return solid(grid([[tuple(p) for p in r] + [tuple(p - n * t) for p, n in list(zip(r, q))[::-1]] for r, q in zip(G, N)], caps=(1, 1)))
# ------------------------------------------------------------------ surfaces that are not painted by a picture: uv.x is the kind (see src/carlook.js), uv.y a value for it
KIND = lambda k: (k + .5) / 16
PLAIN, CAST, HIDE, RUBB, CARB, DISC, LACQ, GLASS, MESH_, CARPET, SUEDE, DIAL, LAMP = [KIND(i) for i in range(13)]
sg = lambda n, lo=None: n if FINE else (lo or max(3, n // 3))
lampk = lambda r, g, b: np.array([math.sqrt(r), math.sqrt(g), math.sqrt(b), 1.])      # a lamp; its uv.y says which: .05 daylight ring, .25 beam, .45 blinker, .65 tail, .75 brake, .85 reverse
WHITE, AMBER, RED = lampk(.86, .88, .90), lampk(.80, .28, .03), lampk(.45, .012, .010)
BLK = col(.010, .010, .011, .42); SATIN = col(.022, .022, .024, .34); STEEL = col(.55, .55, .56, .26, 1); CHROME = col(.75, .75, .76, .10, 1); RUB = col(.020, .020, .021, .82); DARK = col(.004, .004, .004, .9); ALU = col(.60, .60, .61, .34, 1)
def level(S, f, u0=0, u1=1, n=160):      # the line on the sheet where its height is f(x, y), from below
    o = []
    for u in np.linspace(u0, u1, n):
        q = S.at(np.stack([np.full(S.nv * 2, u * S.Lu), np.linspace(0, S.Lv, S.nv * 2)], 1)); d = q[:, 2] - np.array([f(a, b) for a, b in q[:, :2]]); j = np.argmax(d > 0); j = max(j, 1); t = d[j - 1] / (d[j - 1] - d[j]) if d[j] != d[j - 1] else 0; o.append((u * S.Lu, (j - 1 + np.clip(t, 0, 1)) / (S.nv * 2 - 1) * S.Lv))
    return np.array(o)
def belt(T, B):      # where the top comes out of the body: the line on both sheets
    a, b = [], []
    for i in range(T.nu):
        G = T.G[:, i]; h = np.array([(lambda r: r[0].z if r[0] is not None else -9)(B.tree.ray_cast(V3((max(p[0], 1e-4), p[1], 3)), V3((0, 0, -1)))) for p in G[:T.nv * 3 // 4]]); d = G[:len(h), 2] - h; w = np.nonzero(d <= 0)[0]
        if not len(w) or w[-1] + 1 >= len(d): continue
        j = w[-1]; t = d[j] / (d[j] - d[j + 1]); v = (j + t) / (T.nv - 1) * T.Lv; u = i / (T.nu - 1) * T.Lu; p = T.at([(u, v)])[0]; q = B.uv((max(p[0], 1e-4), p[1], 3), (0, 0, -1))
        if q: a.append((u, v)); b.append(q)
    return np.array(a), np.array(b)
def wheelhole(S, y0, z0, r, e=1.):      # an arch, open at the bottom
    P = []; [P.append(q) for t in np.linspace(-.6, math.pi + .6, 90) for q in [S.uv((3, y0 + r * math.cos(t), z0 + r * e * math.sin(t)), (-1, 0, 0))] if q]; return np.array(P + [(P[-1][0], 0), (P[0][0], 0)])
def pocket(node, S, piece, depth, kw, kf=None, uvw=(PLAIN, 0), uvf=(PLAIN, 0), d=None, sides=(1, -1), mid=1e-3):      # a hollow in the shape of a piece: walls and, with kf, a floor. d: which way it goes
    X, N, F, rim = panel('_', S, piece, kw, lip=0, gap=0); NODE.pop('_'); D_ = -N * depth if d is None else np.tile(np.array(d, float) / np.linalg.norm(d) * depth, (len(X), 1)); Y = X + D_; Y[X[:, 0] < mid, 0] = 0
    for a, b in rim:
        if X[a, 0] < mid and X[b, 0] < mid: continue
        n = np.cross(X[b] - X[a], D_[a]); n /= np.linalg.norm(n) + 1e-9
        for s in sides: M = np.array([s, 1, 1]); f = np.array([[0, 1, 2], [0, 2, 3]]); f = f if np.dot(np.cross(X[b] - X[a], Y[b] - X[a]), n) > 0 else f[:, ::-1]; put(node, np.array([X[a], X[b], Y[b], Y[a]]) * M, np.tile(n, (4, 1)) * M, f if s > 0 else f[:, ::-1], kw, uvw)
    if kf is not None:
        for s in sides: M = np.array([s, 1, 1]); put(node, Y * M, N * M, F if s > 0 else F[:, ::-1], kf, uvf)
    return X, N, F, rim
def word(node, s, size, mx, k, uv=(PLAIN, 0), deep=.003, wide=1.1):      # raised letters. mx puts the text's plane (x right, y up, z out) into place
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = deep / 2; c.align_x = 'CENTER'; c.space_character = wide; c.resolution_u = 2; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(o); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm_put(node, bm, k, uv, 30, mx)
def axes(c, x, z): x, z = V3(x).normalized(), V3(z).normalized(); y = z.cross(x).normalized(); x = y.cross(z); return Matrix.Translation(V3(c)) @ Matrix((x, y, z)).transposed().to_4x4()
def jamb(node, rim3, d, k, uv=(PLAIN, 0), sides=(1, -1)):      # the reveal behind an opening: every edge drawn inwards by d
    for a, b in rim3:
        a, b = np.array(a), np.array(b); c, e = a + d, b + d; n = np.cross(b - a, d); n /= np.linalg.norm(n) + 1e-9
        for s in sides: M = np.array([s, 1, 1]); put(node, np.array([a, b, e, c]) * M, np.tile(n, (4, 1)) * M, np.array([[0, 1, 2], [0, 2, 3]]) if s > 0 else np.array([[0, 2, 1], [0, 3, 2]]), k, uv)
def tufts(node, P, w, k, n=3): pass
def loft(node, rows, k, uv=(PLAIN, 0), cyc=False, caps=(0, 0), ang=40, mx=None, face=None):      # rows of places; face: a place the outside looks at
    bm = grid(rows, cyc=cyc, caps=caps)
    if face is None and (cyc or caps[0]): solid(bm)
    elif face is not None:
        bm.normal_update(); s = sum(f.normal.dot(V3(face) - f.calc_center_median()) * f.calc_area() for f in bm.faces)
        if s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm_put(node, bm, k, uv, ang, mx)
def spin_(prof, seg, y=0, z=0, a0=0, a1=TAU):      # turned about the x axis: prof (r, x)
    full = abs(a1 - a0 - TAU) < 1e-6; m = seg if full else seg + 1; return [[(x, y + r * math.sin(a0 + (a1 - a0) * j / seg), z + r * math.cos(a0 + (a1 - a0) * j / seg)) for j in range(m)] for r, x in prof]
def tyre(node, R, r, w, k=RUB):      # w: half width; outside is +x
    s = [(r - .012, .80), (r + .004, .93), (r + (R - r) * .25, 1.0), (r + (R - r) * .60, 1.02), (R - .022, .965), (R - .008, .88), (R - .002, .74), (R, .55), (R, 0)]; pr = [(a, b * w) for a, b in s]; pr = pr + [(a, -b) for a, b in pr[::-1][1:]]
    if not FINE: pr = [pr[i] for i in (1, 3, 6, 10, 13, 15)]
    n = sg(72, 18); loft(node, spin_(pr, n), k, (RUBB, .9), cyc=True, face=None, ang=50)
    if FINE:
        for x in (-.48, -.16, .16, .48): loft(node, spin_([(R + .0006, x * w - .0045), (R + .0006, x * w + .0045)], n), DARK, (RUBB, .1), cyc=True, face=None)
        for i in range(56):
            for s in (-1, 1):
                a = TAU * (i + .5 * (s > 0)) / 56; q = [(s * w * x, (rr + .0008) * math.sin(a + d + sk), (rr + .0008) * math.cos(a + d + sk)) for x, rr, sk, d in ((.60, R, 0, -.009), (.60, R, 0, .009), (.90, R - .008, .05, .007), (.90, R - .008, .05, -.007))]; bm = grid([q[:2], q[3:1:-1]], cyc=False); bm.normal_update(); f = next(iter(bm.faces)); (bmesh.ops.reverse_faces(bm, faces=[f]) if f.normal.dot(V3((0, math.sin(a), math.cos(a)))) < 0 else None); bm_put(node, bm, DARK, (RUBB, .1))
def disc(node, r0, r1, x, k=STEEL):      # drilled disc with its bell
    n = sg(48, 14); loft(node, spin_([(r0, x - .013), (r1, x - .013), (r1, x + .013), (r0, x + .013), (r0, x - .013)], n), k, (DISC, 0), cyc=True); loft(node, spin_([(r0 + .004, x + .008), (r0 - .012, x + .030), (.05, x + .034), (0.001, x + .034)], n), BLK, cyc=True, face=(1, 0, 0), ang=30)
def caliper(node, r, x, a, k, s=1, w=.052):      # sits on the disc at angle a (0 up, + forward)
    G = []; m = sg(9, 4)
    for i in range(m):
        t = a + (i / (m - 1) - .5) * .92; e = abs(i / (m - 1) - .5) * 2; ro = r + .018 - .014 * e ** 4; ri = r - .058 + .010 * e ** 4; h = w * (1 - .22 * e ** 4); G.append([(x + q * h, p * math.sin(t), p * math.cos(t)) for q, p in ((-1, ri), (-1, ro - .012), (-.75, ro), (.55, ro), (.95, ro - .012), (1, ri + .02), (.85, ri))])
    loft(node, G, k, (LACQ, 0), cyc=True, caps=(1, 1), ang=36, mx=MIR if s < 0 else None)
    if FINE: [bolt(node, (s * (x + w * .98), (r - .025) * math.sin(a + d), (r - .025) * math.cos(a + d)), (s, 0, 0), .007, STEEL) for d in (-.30, .30)]
def wheel_text(): pass
def seat(node, c, k, k2, w=.52, back=.62, rec=.30, head=True, stitch=None, uv=(HIDE, 0), uv2=(SUEDE, 0)):      # a sports seat: cushion and back with raised sides. c: the front of the hollow where one sits, on the floor side
    x0, y0, z0 = c; h = w / 2; n = sg(11, 5)
    def rows(P, out):      # P: (place along the middle, normal, half width, height of the wings)
        G = []
        for (y, z), (ny, nz), hw, wing, crown in P:
            r = []
            for i in range(n * 2 - 1):
                t = i / (n - 1) - 1; a = abs(t); q = wing * float(ss_(.50, .82, a)) - wing * .75 * float(ss_(.90, 1, a)) + crown * (1 - min(1, a / .55) ** 2) * (a < .55); r.append((x0 + t * hw, y + ny * q, z + nz * q))
            G.append(r)
        return G
    ss_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); m = sg(12, 5); cu = []
    for i in range(m):
        t = i / (m - 1); y = y0 + .02 - .50 * t; z = z0 + .035 - .055 * t - .05 * (1 - min(1, t / .14)) ** 2; cu.append(((y, z), (0, 1), h * (1 - .06 * (1 - t)), .055, .010))
    G = rows(cu, 1); loft(node, G, k, uv, face=(x0, y0 - .2, 3), ang=60); und = [[(p[0], p[1], z0 - .10) for p in r] for r in G]; edge = [G[0]] + []; loft(node, [G[0], [(p[0], p[1] - .02, z0 - .09) for p in G[0]]], k, uv, face=(x0, 9, z0)); [loft(node, [[r[j] for r in G], [(r[j][0] * 1 - (0 if j else 0), r[j][1], z0 - .10) for r in G]], k, uv, face=(x0 + (9 if j else -9), y0, z0)) for j in (0, -1)]
    by, bz = y0 - .46, z0 + .02; d = (-math.sin(rec), math.cos(rec)); nn = (math.cos(rec), math.sin(rec)); bk = []; m = sg(16, 6)
    for i in range(m):
        t = i / (m - 1); l = back * t; hw = h * float(np.interp(t, [0, .2, .55, .75, .86, 1], [.92, 1.0, 1.02, .86, .60, .46])); wing = float(np.interp(t, [0, .25, .6, .8, 1], [.06, .085, .080, .035, .02])); cr = .014 * math.sin(math.pi * min(1, t * 1.6)); f = .03 * math.exp(-((t - .28) / .16) ** 2) + (.03 * ss_(.80, .92, t)); bk.append(((by + d[0] * l + nn[0] * f, bz + d[1] * l + nn[1] * f), nn, hw, wing, cr))
    G = rows(bk, 1); loft(node, G, k, uv, face=(x0, 9, bz + 3), ang=60); T = .085; Bk = [[(x0 + (p[0] - x0) * .97, q[0][0] - nn[0] * (T * math.sin(math.pi * min(1, .25 + j / (m - 1) * .75)) ** .5 + .01), q[0][1] - nn[1] * T * .8) for p in r] for j, (r, q) in enumerate(zip(G, bk))]; loft(node, Bk, k2, uv, face=(x0, -9, bz), ang=60); [loft(node, [[r[j] for r in G], [r[j] for r in Bk]], k, uv, face=(x0 + (9 if j else -9), by, bz + .3)) for j in (0, -1)]; loft(node, [G[-1], Bk[-1]], k, uv, face=(x0, by, 9))
    for A, lo_, hi_ in ((rows(cu, 1), .1, .93), (rows(bk, 1), .07, .72)):      # softer middle in another cloth, with lines across
        a, b = int(lo_ * len(A)), max(int(hi_ * len(A)), int(lo_ * len(A)) + 2); q0, q1 = (n - 1) - int((n - 1) * .46), (n - 1) + int((n - 1) * .46) + 1; e = (0, 1) if A[0][0][2] == A[0][0][2] and A is not None and lo_ == .1 else nn; loft(node, [[(p[0], p[1] + e[0] * .003, p[2] + e[1] * .003) for p in r[q0:q1]] for r in A[a:b]], k2, uv2, face=(x0, y0 + 1, z0 + 3), ang=60)
        if FINE and stitch is not None:
            for r in A[a:b:1]: bm_put(node, tube([(p[0], p[1] + e[0] * .0035, p[2] + e[1] * .0035) for p in r[q0:q1:2]], .0016, 4, 2), stitch, (PLAIN, 0))
            for j in (q0, q1 - 1): bm_put(node, tube([(r[j][0], r[j][1] + e[0] * .004, r[j][2] + e[1] * .004) for r in A[a:b]], .0018, 4, 2), stitch, (PLAIN, 0))
def steering(node, R, k, k2, trim, spokes=(math.pi, 0, math.pi * 1.5), flat=0.):      # the wheel lies in its own plane: x right, y away from the driver, z up
    n = sg(56, 20); G = []
    for j in range(n):
        a = TAU * j / n; th = .0155 + .0025 * math.exp(-((abs(math.cos(a)) - .82) / .12) ** 2); c = V3((math.cos(a), 0, math.sin(a))); q = R if math.sin(a) > -.9 or not flat else R; G.append([tuple(c * (q + th * math.cos(b)) + V3((0, th * 1.08 * math.sin(b), 0))) for b in [TAU * i / sg(12, 6) for i in range(sg(12, 6))]])
    bm = grid(G + [G[0]], cyc=True); bm.normal_update(); s = sum(f.normal.dot(f.calc_center_median() - V3((c.x, 0, c.z)).normalized() * R) for f in bm.faces for c in (f.calc_center_median(),)); (bmesh.ops.reverse_faces(bm, faces=bm.faces[:]) if s < 0 else None); bm_put(node, bm, k, (SUEDE, 0), 70)
    if FINE: loft(node, [[(p[0] * 1.0, p[1] - .0004, p[2]) for p in r] for r in [[tuple(V3((math.cos(a), 0, math.sin(a))) * (R + .0162 * math.cos(b)) + V3((0, .0176 * math.sin(b), 0))) for b in [TAU * i / 12 for i in range(12)]] for a in (math.pi / 2 - .05, math.pi / 2 + .05)]], trim, (PLAIN, 0), cyc=True, face=(0, -.3, R * 1.4))
    for a in spokes:
        for s in (-1, 1):
            c, t = V3((math.cos(a), 0, math.sin(a))), V3((-math.sin(a), 0, math.cos(a))); P = [(.050, .030, .012), (R * .45, .016, .016), (R * .80, .015, .008), (R - .006, .022, .004)]; loft(node, [[tuple(c * r + t * (s * (o + q * .0055)) + V3((0, -d + e * .003, 0))) for q, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, o, d in P], k2, (CAST, 0), cyc=True, caps=(1, 1), ang=30)
    bm_put(node, lathe([(0, -.030), (.036, -.030), (.046, -.026), (.052, -.014), (.052, .010), (.030, .045), (.026, .09), (0, .09)], sg(32, 10), 'y'), k, (HIDE, 0))
def grille(node, S_pts, k, uv=(MESH_, 0)): pass
def preview(views, out, w=760, h=400, spp=24, only=None, glass=.10):      # quick pictures while modelling: {name: (camera, target, lens)}
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = 'AgX'
    W_ = bpy.data.worlds.new('w'); sc.world = W_; W_.use_nodes = True; nt = W_.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.10, .10, .10, 1); e[1].position = 1; e[1].color = (1.1, 1.15, 1.25, 1)
    for p_, c_ in ((.02, (.16, .15, .14, 1)), (.10, (.55, .55, .56, 1)), (.30, (.50, .54, .60, 1)), (.55, (.9, .95, 1.0, 1))): q = e.new(p_); q.color = c_
    def mat(n):
        m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; a = N.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'C'; N.links.new(a.outputs[0], b.inputs['Base Color']); return m, b, N
    for n, L in NODE.items():
        if only and n not in only: continue
        P, N, U_v, K, F = merge(L); cls = {}; R_ = np.where(K[:, 3] < .5, (K[:, 3] - .02) / .46, (K[:, 3] - .52) / .46); mt = (K[:, 3] < .5) & (K[:, 3] > .01); key = np.round(R_ * 6).astype(int) * 2 + mt; key[np.floor(U_v[:, 0] * 16) == 7] = 99; fk = key[F[:, 0]]; me = bpy.data.meshes.new(n); me.from_pydata(P.tolist(), [], F.tolist()); ca = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([K[:, :3] ** 2, np.ones((len(K), 1))], 1).reshape(-1)); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
        ks = list(np.unique(fk)); 
        for k in ks:
            m, b, NT_ = mat(n + str(k)); b.inputs['Roughness'].default_value = max(.03, (k // 2) / 6); b.inputs['Metallic'].default_value = float(k % 2); b.inputs['Coat Weight'].default_value = 1. if (k // 2) in (2, 3) and not k % 2 else 0
            if k == 99:
                b.inputs['Roughness'].default_value = .02; b.inputs['Metallic'].default_value = 0; tr = NT_.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.75, .8, .8, 1); mx = NT_.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = glass; NT_.links.new(tr.outputs[0], mx.inputs[1]); NT_.links.new(b.outputs[0], mx.inputs[2]); NT_.links.new(mx.outputs[0], NT_.nodes['Material Output'].inputs[0])
            me.materials.append(m)
        me.polygons.foreach_set('material_index', [ks.index(k) for k in fk]); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.normals_split_custom_set_from_vertices((N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)).tolist())
    g = bpy.data.meshes.new('g'); g.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); sc.collection.objects.link(o); m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .12, .12, 1); g.materials.append(m)
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.2; l.angle = .1; o = bpy.data.objects.new('s', l); o.rotation_euler = (.7, .5, .3); sc.collection.objects.link(o); cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    for n, (c, t, f) in views.items(): cam.location = c; cam.rotation_euler = (V3(t) - V3(c)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = f; cd.clip_start = .02; sc.render.filepath = os.path.join(out, NAME + '_' + n + '.png'); bpy.ops.render.render(write_still=True)
    say('pictures')
VIEWS = {'side': ((9, 0, .9), (0, 0, .62), 62), 'f34': ((4.0, 5.6, 1.45), (0, .1, .55), 48), 'r34': ((4.2, -5.4, 1.7), (0, -.1, .55), 48), 'front': ((0, 8, .9), (0, 0, .62), 75), 'top': ((.01, 0, 11), (0, 0, 0), 62), 'rear': ((0, -8, .9), (0, 0, .62), 75)}
exec(open(os.path.join(HERE, 'car_' + NAME + '.py')).read())

def assemble():      # everything where it belongs, for a picture
    q = lambda n, M: [bm_ for bm_ in [NODE.get(n)] if bm_] and [d.__setitem__(0, d[0] @ np.array(M)[:3, :3].T + np.array(M)[:3, 3]) or d.__setitem__(1, d[1] @ np.array(M)[:3, :3].T) for d in NODE[n]]
    import copy
    for k, y in (('F', AY), ('R', BY)):
        W_ = NODE.pop('w' + k)
        for s, e in ((1, 'R'), (-1, 'L')): M = Matrix.Translation((s * WX[k], y, RW)) @ (Matrix() if s > 0 else Matrix.Rotation(math.pi, 4, 'Z')); NODE['w' + k + e] = copy.deepcopy(W_); q('w' + k + e, M); q('c' + k + e, Matrix.Translation((s * WX[k], y, RW)))
    q('steer', Matrix.Translation(WHC) @ Matrix.Rotation(WHT, 4, 'X'))
if 'look' in sys.argv:
    META = build(); say('built', {n: sum(len(d[4]) for d in L) for n, L in NODE.items()}, sum(len(d[4]) for L in NODE.values() for d in L)); assemble(); a = sys.argv[sys.argv.index('look') + 1:]
    if 'open' in a:
        for s, n in ((1, 'R'), (-1, 'L')):
            c = np.array([s * PIV[0], PIV[1], 0]); M = np.array(Matrix.Rotation(s * 1.05, 3, 'Z'))
            for k in ('door' + n, 'glass' + n):
                for d in NODE[k]: d[0] = (d[0] - c) @ M.T + c; d[1] = d[1] @ M.T
    VIEWS.update(json.load(open(os.path.join(a[0], 'views.json')))); preview({k: VIEWS[k] for k in a[1].split(',')}, a[0], 900, 500, int(a[2]) if len(a) > 2 and a[2].isdigit() else 14); sys.exit()
# ------------------------------------------------------------------ build twice: in full, and a plain one for far away
META = build(); at = META.pop('at'); HI = {n: merge(L) for n, L in NODE.items()}; NODE.clear(); FINE = False; build(); say('built')
def thin(m, goal):      # a piece with fewer triangles: every corner takes its look from the nearest old one that faces the same way
    n = len(m[4]); keep = max(goal, 10 if n < 60 else 16)
    if n <= keep: return m
    key, inv = np.unique(np.round(m[0] * 4000).astype(int), axis=0, return_inverse=True); inv = inv.reshape(-1); at_ = np.zeros((len(key), 3)); at_[inv] = m[0]; T = inv[m[4]]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    if not len(T): return [m[0][:0], m[1][:0], m[2][:0], m[3][:0], m[4][:0]]
    me = bpy.data.meshes.new('t'); me.from_pydata(at_.tolist(), [], T.tolist()); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = keep / len(T); d.use_collapse_triangulate = True; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V_ = np.array([v.co for v in e.vertices]); F = np.array([p.vertices for p in e.polygons]); bpy.data.objects.remove(o)
    if not len(F): return m
    P = V_[F].reshape(-1, 3); f = np.cross(V_[F[:, 1]] - V_[F[:, 0]], V_[F[:, 2]] - V_[F[:, 0]]); f /= np.linalg.norm(f, axis=1)[:, None] + 1e-12; f = np.repeat(f, 3, 0); kd = KDTree(len(m[0])); [kd.insert((*(p + q * .02),), i) for i, (p, q) in enumerate(zip(m[0], m[1]))]; kd.balance(); I = np.array([kd.find(tuple(p + q * .02))[1] for p, q in zip(P, f)]); N = m[1][I]; bad = (N * f).sum(1) < .3; N = np.where(bad[:, None], f, N)
    A = np.concatenate([P, N, m[2][I], m[3][I]], 1); U, w = np.unique(np.round(A, 5), axis=0, return_inverse=True); return [U[:, :3], U[:, 3:6], U[:, 6:8], U[:, 8:12], w.reshape(-1, 3).astype(m[4].dtype)]
def slim(L, goal): n = sum(len(m[4]) for m in L); return merge([thin(q, int(len(q[4]) * goal / n)) for q in L]) if n > goal else merge(L)
MESH = dict(HI); MESH['loW'] = slim(NODE.pop('wF'), 620); NODE.pop('wR'); LO = [m for L in NODE.values() for m in L]; MESH['far'] = slim([[q.copy() for q in m] for m in LO], 900); MESH['lo'] = slim(LO, 9000)
def place(m, M): T = np.array(M); return [m[0] @ T[:3, :3].T + T[:3, 3], m[1] @ T[:3, :3].T, m[2], m[3], m[4]]
SPOT = {'steer': Matrix.Translation(WHC) @ Matrix.Rotation(WHT, 4, 'X')}; whole = [place(m, SPOT.get(n, Matrix())) for n, m in HI.items() if n not in ('wF', 'wR') and n[0] != 'c' and not n.startswith('glass')]; TR = tree(whole); say('ready', {n: len(m[4]) for n, m in MESH.items()})
def light(n):
    m = MESH[n]; P, N = m[0], m[1]
    if n.startswith('glass') or n == 'mirror': return n, None
    if n in SPOT: q = place(m, SPOT[n]); P, N = q[0], q[1]
    _, i, w = np.unique(np.round(np.concatenate([P * 500, N * 2.5], 1)).astype(int), axis=0, return_index=True, return_inverse=True); own = n[0] in 'wc' or n == 'loW'; k = ao(tree([m]) if own else TR, P[i], N[i], .12 if own else .45, .004)[w.reshape(-1)]; return n, k
import multiprocessing as mp
with mp.get_context('fork').Pool(4) as pool: LIGHT = pool.map(light, sorted(MESH, key=lambda n: -len(MESH[n][0])), chunksize=1)
for n, k in LIGHT:
    if k is None: continue
    m = MESH[n]; k = .22 + .78 * np.clip(k, 0, 1); k = np.where(m[3][:, 3] > .99, 1, k); m[3][:, :3] = m[3][:, :3] * np.sqrt(k)[:, None]
for n in MESH:
    if n in at and n != 'steer': MESH[n][0] = MESH[n][0] - np.array(at[n])      # every moving part turns about its own origin
v3 = lambda p: [p[0], p[2], -p[1]]; META = {'L': float(BODY.G[..., 1].max() - BODY.G[..., 1].min()), 'W': float(BODY.G[..., 0].max() * 2), 'H': float(TOP.G[..., 2].max()), 'wr': RW, 'axF': AY, 'axR': BY, 'xF': WX['F'], 'xR': WX['R'], 'eye': v3(EYE), 'steer': v3(WHC), 'tilt': WHT, 'grip': .178, 'pivot': v3(PIV), 'dial': PAR['dial'], 'nav': PAR['nav'], 'mir': PAR['mir'], **EXTRA}
tot = write(os.path.join(OUT, NAME + '.gltf.json'), MESH, at, META); say('total', tot, os.path.getsize(os.path.join(OUT, NAME + '.gltf.json')))
