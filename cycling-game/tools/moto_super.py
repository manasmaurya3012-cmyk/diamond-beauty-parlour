# What the sport racer and the hyperbike have in common: fairing skins cut from curved sheets, inline four, upside-down fork with two discs, swing arm with one spring, clip-on bars. Read by moto_sport.py and moto_hyper.py
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector as V2_
TW = TH = 2048; S, Y0, Z1 = .00107, -1.08, 1.22      # metres per texel; right side in the upper half of the picture, left side below
def SIDE(P, N): d = (P[:, 1] - Y0) / S; r = P[:, 0] >= 0; return np.stack([np.where(r, d, TW - d) / TW, ((Z1 - P[:, 2]) / S + np.where(r, 0, 1024)) / TH], 1)
_put = bm_put
def bm_put(node, bm, k=None, uv=(0, 0), ang=38, mx=None, shade=None):      # what takes its look from the picture belongs, triangle by triangle, to one side
    _put(node, bm, k, uv, ang, mx, shade)
    if uv is not SIDE: return
    P, N, U, K, F = NODE[node][-1]; L = P[F][:, :, 0].mean(1) < 0
    if not L.any() or L.all(): U[:] = SIDE(np.where(np.array([1, 0, 0]) > 0, -1 if L.all() else 1, P), N); return
    i, j = np.unique(F[L]), np.unique(F[~L]); m = np.zeros(len(P), int); m[i] = np.arange(len(i)); q = np.zeros(len(P), int); q[j] = np.arange(len(j)) + len(i); I = np.concatenate([i, j]); G = np.concatenate([m[F[L]], q[F[~L]]]); A = P[I].copy(); A[:, 0] = np.concatenate([-np.ones(len(i)), np.ones(len(j))]); NODE[node][-1] = [P[I], N[I], SIDE(A, N[I]), K[I], G]
def tps(C):      # smooth sheet through places: (y, z) -> x
    C = np.array(C, float); p, w = C[:, :2], C[:, 2]; n = len(C); U = lambda r2: np.where(r2 > 1e-12, r2 * np.log(r2 + 1e-12), 0); K = U(((p[:, None] - p[None]) ** 2).sum(-1)) + np.eye(n) * 1e-5; A = np.zeros((n + 3, n + 3)); A[:n, :n] = K; A[:n, n] = 1; A[:n, n + 1:] = p; A[n, :n] = 1; A[n + 1:, :n] = p.T; q = np.linalg.solve(A, np.concatenate([w, [0, 0, 0]]))
    def f(y, z): d = (p[:, 0] - y) ** 2 + (p[:, 1] - z) ** 2; return float(U(d) @ q[:n] + q[n] + q[n + 1] * y + q[n + 2] * z)
    return f
def ridge(a, b, h, w): a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); return lambda y, z: h * max(0, 1 - abs((y - a[0]) * d[1] - (z - a[1]) * d[0]) / w)      # a crease along a line
def inside(q, P):
    r = False; x, y = q; n = len(P)
    for i in range(n):
        (a, b), (c, d) = P[i - 1], P[i]
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: r = not r
    return r
def along2(P, step):
    o = []
    for i in range(len(P)): a, b = np.array(P[i - 1], float), np.array(P[i], float); n = max(1, int(np.linalg.norm(b - a) / step + .5)); o += [a + (b - a) * j / n for j in range(n)]
    return o
def skin(node, out, f, k=None, uv=None, holes=(), step=.017, lip=.009, sides=(1, -1), ang=32, back=True):
    """a sheet cut to the outline `out` (places in the sheet's own two measures, in metres), f turns them into space; the edge is folded in by `lip`"""
    uv = SIDE if uv is None else uv; step = step if FINE else .075; V, E = [], []
    for L in [out, *holes]: q = along2(L, step); b = len(V); V += [tuple(p) for p in q]; E += [(b + i, b + (i + 1) % len(q)) for i in range(len(q))]
    A = np.array(out, float); lo, hi = A.min(0), A.max(0); B = np.array(V); j = 0; z = lo[1] + step * .5
    while z < hi[1]:
        y = lo[0] + step * (.25 + .5 * (j % 2))
        while y < hi[0]:
            if inside((y, z), out) and not any(inside((y, z), h) for h in holes) and ((B - (y, z)) ** 2).sum(1).min() > (step * .55) ** 2: V.append((y, z))
            y += step
        z += step * .87; j += 1
    r = delaunay_2d_cdt([V2_(p) for p in V], E, [], 0, 1e-6); v2 = [tuple(p) for p in r[0]]; F = [t for t in r[2] if inside(tuple(np.mean([v2[i] for i in t], 0)), out) and not any(inside(tuple(np.mean([v2[i] for i in t], 0)), h) for h in holes)]; P = [V3(f(*p)) for p in v2]
    N = [V3((0, 0, 0)) for _ in P]; c = V3((0, .25, .60)); w = 0
    for t in F: n = (P[t[1]] - P[t[0]]).cross(P[t[2]] - P[t[0]]); w += n.dot((P[t[0]] + P[t[1]] + P[t[2]]) / 3 - c)
    if w < 0: F = [t[::-1] for t in F]
    for t in F:
        n = (P[t[1]] - P[t[0]]).cross(P[t[2]] - P[t[0]])
        for i in t: N[i] += n
    ed = {}
    for t in F:
        for a, b in zip(t, (*t[1:], t[0])): ed[(a, b)] = 1
    rim = [e for e in ed if (e[1], e[0]) not in ed]; Pi = [p - n.normalized() * lip for p, n in zip(P, N)]
    for s in sides:
        m = MIR if s < 0 else None; bm = bmesh.new(); vs = [bm.verts.new(p) for p in P]; vi = {i: bm.verts.new(Pi[i]) for e in rim for i in e}; [bm.faces.new([vs[i] for i in t]) for t in F]; [bm.faces.new([vs[b], vs[a], vi[a], vi[b]]) for a, b in rim]; bm.verts.index_update(); bm_put(node, bm, k, uv, ang, m)
        if back and FINE: bm = bmesh.new(); vs = [bm.verts.new(p) for p in Pi]; [bm.faces.new([vs[i] for i in t[::-1]]) for t in F]; bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.verts.index_update(); bm_put(node, bm, SATIN, (PLAIN, 0), 60, m)
def nose_map(X, yf, yr, p=1.6, off=0.):      # front of the fairing: (a, z), a*4 = share of the half width
    f = pchip(*np.array(yf, float).T)
    def g(a, z): t = min(1.2, abs(a) * 4); y = float(f(z)); return (math.copysign(1, a) * X(yr, z) * t if a else 0, y - (y - yr) * t ** p - off, z)
    return g
def seam(N_, z0, z1): bm_put('body', tube([tuple(V3(N_(0, z)) - V3((0, .0045, 0))) for z in np.linspace(z0, z1, sg(12, 5))], .0035, 6, 1), BLK)      # closes the joint of the two halves
def beam(node, P, w, h, k, uv=(CAST, 0), s=1):      # box section along a path; w, h per place
    G = []; P = [V3(p) for p in P]; n = len(P)
    for i, p in enumerate(P):
        T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); X = V3((1, 0, 0)); X = (X - T * X.dot(T)).normalized(); U_ = T.cross(X).normalized(); a, b = w[i] / 2, h[i] / 2; G.append([tuple(p + X * (x * a) + U_ * (y * b)) for x, y in ((-1, -.75), (-.6, -1), (.6, -1), (1, -.75), (1, .75), (.6, 1), (-.6, 1), (-1, .75))])
    bm_put(node, solid(grid(G, caps=(1, 1))), k, uv=uv, ang=40, mx=MIR if s < 0 else None)
def smooth(P, n): P = np.array(P, float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); f = [pchip(t, P[:, i]) for i in range(P.shape[1])]; return np.stack([g(np.linspace(0, t[-1], n)) for g in f], 1)
def star(node, y, r, n, r1, hub, k, dx=0., split=.10, w=.013, fork_=.45):      # wheel spokes that part into two on their way out
    for i in range(n):
        a = i * TAU / n; rm = hub + (r1 - hub) * fork_; e = lambda q, b: (q * math.sin(b), q * math.cos(b))
        spoke(node, y, r, hub, rm + .012, a, a, dx, dx * .5, w * 1.25, w, .016, .013, k)
        for s in (-1, 1): spoke(node, y, r, rm - .006, r1, a + s * .02, a + s * (split + .16), dx * .5, 0, w * .75, w * .70, .012, .009, k)
def wheels4(RIMC, SPK, tape=None, n=5, big=.160):
    tyre('wf', AY, RW, .060, .212, 0); tyre('wr', BY, RB, .095, .212, 0)
    if FINE:      # rain grooves, dark cuts that sweep back
        for nd, y, r, W, m in (('wf', AY, RW, .060, 12), ('wr', BY, RB, .095, 11)):
            C_ = r - W * .86
            for i in range(m):
                for s in (-1, 1):
                    G = []
                    for j in range(9): u = j / 8; a = s * (.18 + .92 * u); t = (i + (.5 if s > 0 else 0)) * TAU / m + .24 * u ** 1.5; q = C_ + W * .86 * math.cos(a) + .0006; ww = .0042 * math.sin(math.pi * min(1, .12 + u * .95)) ** .5 / r; G.append([(W * math.sin(a) * 1.006, q * math.sin(t + d) + y, q * math.cos(t + d) + r) for d in (-ww, ww)])
                    bm = grid(G, cyc=False); bm.normal_update(); f0 = next(iter(bm.faces)); c0 = f0.calc_center_median(); (bmesh.ops.reverse_faces(bm, faces=bm.faces[:]) if f0.normal.dot(c0 - V3((0, y, r))) < 0 else None); bm_put(nd, bm, DARK)
    for nd, y, r, w in (('wf', AY, RW, .046), ('wr', BY, RB, .078)):
        rimx(nd, y, r, .216, w, RIMC, None); bm_put(nd, ringx([(0, -.046), (.034, -.046), (.038, -.034), (.028, -.014), (.028, .014), (.038, .034), (.034, .046), (0, .046)], sg(24, 10), 0, y, r), SATIN, uv=(LACQ, 0)); star(nd, y, r, n, .203, .028, SPK)
        if tape is not None:
            for s in (-1, 1):
                for a0, a1, c in tape:      # coloured bands on the rim's edge
                    m = max(sg(16, 4), sg(int(64 * (a1 - a0) / TAU), 4)); R = [[(s * (w + .0016), q * math.sin(a0 + (a1 - a0) * j / m) + y, q * math.cos(a0 + (a1 - a0) * j / m) + r) for j in range(m + 1)] for q in (.2125, .2215)]; bm = grid(R, cyc=False); bm.normal_update(); f0 = next(iter(bm.faces)); (bmesh.ops.reverse_faces(bm, faces=bm.faces[:]) if f0.normal.x * s < 0 else None); bm_put(nd, bm, c)
    for s in (-1, 1): disc('wf', AY, RW, s * .068, big, big - .036, .0024, .042, 7, SATIN)
    disc('wr', BY, RB, .072, .112, .080, .0024, .036, 5, SATIN)
    if FINE: [bolt('wf', (s * .0705, AY + .036 * math.sin(a), RW + .036 * math.cos(a)), (s, 0, 0), .005) for s in (-1, 1) for a in np.arange(6) * TAU / 6]
def front4(OUT, INN, CAL, big):      # lower half: bright tubes, feet, radial calipers
    L = 'lower'; m = big - .018
    for s in (-1, 1):
        bm_put(L, rod(fork(.02, s * FX), fork(.44, s * FX), [(.0215, 0), (.0215, 1)], 18), INN); bm_put(L, rod(fork(-.040, s * FX), fork(.085, s * FX), [(.020, 0), (.030, .12), (.031, .55), (.026, .75), (.0245, 1)], 18), SATIN, uv=(CAST, 0)); bm_put(L, cyl(AXF + V3((s * .078, 0, 0)), AXF + V3((s * .138, 0, 0)), .019, 18, .003), STEEL); bm_put(L, cyl(AXF + V3((s * .136, 0, 0)), AXF + V3((s * .142, 0, 0)), .013, 6), CAL)
        a = -1.02; ca = V3((s * .068, AY + (m) * math.sin(a), RW + m * math.cos(a))); R = Matrix.Rotation(-(a + math.pi / 2) + math.pi / 2 * 0, 4, 'X'); R = Matrix.Rotation(-a, 4, 'X')
        bm_put(L, box(ca, (.066, .118, .056), .013, 2, R), CAL, uv=(CAST, 0)); bm_put(L, box(ca + R.to_3x3() @ V3((s * .004, 0, .020)), (.040, .074, .030), .006, 1, R), CAL, uv=(CAST, 0)); f0 = fork(.105, s * FX)
        bm_put(L, box(ca.lerp(f0, .55) + V3((s * .012, 0, 0)), (.018, .100, .034), .004, 1, R), SATIN)
        if FINE:
            for j in (-1, 1): bm_put(L, cyl(ca + R.to_3x3() @ V3((s * .030, j * .029, -.002)), ca + R.to_3x3() @ V3((s * .039, j * .029, -.002)), .0170, 18, .002), SATIN); bolt(L, ca + R.to_3x3() @ V3((s * .010, j * .052, .030)), R.to_3x3() @ V3((0, 0, 1)), .0055)
            [bolt(L, fork(t, s * FX) + V3((0, .029, 0)), (0, 1, 0), .005) for t in (-.018, .010)]
            bm_put(L, tube([ca + V3((s * .018, -.01, .02)), fork(.16, s * (FX + .020)) + V3((0, -.03, 0)), fork(.30, s * (FX + .014)) + V3((0, -.035, 0)), fork(.42, s * FX * .7) + V3((0, -.03, 0))], .0042, 7, 5), RUB, uv=(RUBB, .1))
def guard4(node, k, uv=None, a0=-.95, a1=.78):      # front mudguard: sports shape with side wings reaching to the fork
    G = []; n = sg(24, 7)
    for i in range(n):
        u = i / (n - 1); a = a0 + (a1 - a0) * u; q = RW + .016; e = .074 * (1 - .45 * max(0, u * 2.2 - 1.2) ** 2 - .10 * (1 - u) ** 3); dr = .042 + .050 * math.exp(-((a + .28) / .36) ** 2); G.append([(x * e, AY + math.sin(a) * (q + .010 * (x == 0) - dz * dr), RW + math.cos(a) * (q + .006 * (x == 0) - dz * dr)) for x, dz in ((-1.06, 1), (-1.04, .5), (-1, .2), (-.86, .03), (-.5, -.05), (0, -.10), (.5, -.05), (.86, .03), (1, .2), (1.04, .5), (1.06, 1))])
    bm_put(node, thick(G, .003), k, uv=SIDE if uv is None else uv, ang=36)
def clamps4(OUT, CAP, TOPC):
    T = 'steer'
    for s in (-1, 1):
        bm_put(T, rod(fork(.235, s * FX), fork(.655, s * FX), [(.0230, 0), (.0290, .012), (.0290, .20), (.0275, .23), (.0275, .62), (.0262, .66), (.0262, .985), (.024, 1)], 22), OUT, uv=(LACQ, 0)); bm_put(T, rod(fork(.655, s * FX), fork(.672, s * FX), [(.0215, 0), (.0215, .5), (.013, .6), (.013, 1)], 6), CAP)
    for t, h, k in ((.455, .034, SATIN), (.628, .022, TOPC)):
        c = fork(t) + V3((0, -.026, .004)); M = Matrix.Rotation(RAKE, 4, 'X'); bm_put(T, box(c, (.160, .070, h), .008, 1, M), k, uv=(CAST, 0)); [bm_put(T, rod(fork(t - h / 2, s * FX), fork(t + h / 2, s * FX), [(.035, 0), (.038, .15), (.038, .85), (.035, 1)], 20), k, uv=(CAST, 0)) for s in (-1, 1)]
    st = fork(.640) + V3((0, -.033, 0)); bm_put(T, cyl(st - FD * .01, st + FD * .016, .020, 6, .002), CAP)
def clipons(g0, g1, k=SATIN):      # short bars clamped straight to the fork tubes
    T = 'steer'
    for s in (-1, 1):
        m = lambda p: V3((p[0] * s, p[1], p[2])); c = fork(.590, s * FX); bm_put(T, rod(fork(.572, s * FX), fork(.608, s * FX), [(.034, 0), (.036, .1), (.036, .9), (.034, 1)], 20), k, uv=(CAST, 0)); d = (V3(m(g1)) - V3(m(g0))).normalized(); a = V3(m(g0)) - d * .055; bm_put(T, tube([c + V3((0, -.030, 0)), a, m(g0), m(g1)], .0125, sg(12, 6), sg(5, 2)), k); grips(T, m(g0), m(g1), s); lever(T, a + V3((s * .012, .004, -.004)), s, k, .155); bm_put(T, box(a + d * .034, (.040, .038, .038), .009, 1), BLK)
        if FINE:
            for j, c_ in ((0, col(.5, .02, .01, .4)), (1, col(.4, .4, .4, .5)), (2, col(.35, .22, .02, .5))): bm_put(T, box(a + d * .034 + V3((s * (j - 1) * .010, -.020, .006 - j * .006)), (.008, .006, .007), .0015, 1), c_)
    r = V3((.150, .445, .905)); bm_put(T, tube([(.135, .43, .872), (.150, .455, .890), r], .0055, 7, 3), SATIN); bm_put(T, cyl(r, r + V3((0, 0, .036)), .0185, 16, .003), col(.20, .16, .10, .3)); bm_put(T, cyl(r + V3((0, 0, .036)), r + V3((0, 0, .043)), .020, 16, .002), SATIN)
    if FINE: [bm_put(T, tube([(s * .15, .435, .868), (s * .11, .50, .86), (s * .05, .52, .80), (s * .03, .46, .70)], .0045, 7, 6), RUB, uv=(RUBB, .1)) for s in (-1, 1)]
def engine4(k, gold):      # inline four, leaning forward: case, covers, block, head, cooler, throttle bodies
    B = 'body'; case = rnd([(.255, .300), (.265, .400), (.225, .500), (.080, .530), (-.090, .520), (-.150, .440), (-.135, .300), (-.050, .235), (.170, .230)], .05, sg(5, 2)); bm_put(B, slab(case, -.142, .142, .012, 2), k, uv=(CAST, 0))
    for s, y, z, r, d in ((1, -.015, .385, .094, .042), (1, .150, .350, .055, .034), (-1, .130, .375, .084, .046), (-1, -.075, .400, .050, .024)):
        circ = [(y + r * math.cos(a) * 1.02, z + r * math.sin(a)) for a in np.linspace(0, TAU, sg(32, 12), endpoint=False)]; bm_put(B, cover(circ, .138, d, s, ((1.07, 0), (1.07, .30), (1.0, .34), (.96, .70), (.88, .92), (.72, 1), (.70, .93), (.40, .93))), k, uv=(CAST, 0)); bm_put(B, ringx([(r * .69, s * (d + .135)), (r * .72, s * (d + .135)), (r * .72, s * (d + .140)), (r * .69, s * (d + .140))], sg(32, 12), 0, y, z), gold)
        [bolt(B, (s * .1525, y + r * 1.035 * math.cos(a), z + r * 1.02 * math.sin(a)), (s, 0, 0), .0055) for a in np.arange(8) * TAU / 8 + .2]
    M = Matrix.Translation((0, .150, .490)) @ Matrix.Rotation(-.42, 4, 'X'); bm_put(B, box((0, 0, .075), (.330, .170, .170), .012, 1), k, mx=M, uv=(CAST, 0)); bm_put(B, box((0, 0, .200), (.350, .190, .085), .014, 2), k, mx=M, uv=(CAST, 0)); bm_put(B, box((0, 0, .262), (.330, .170, .045), .016, 2), SATIN, mx=M, uv=(CAST, 0))
    if FINE:
        for j in range(5): bm_put(B, box((0, 0, .015 + j * .026), (.338, .178, .005), .001, 1), k, mx=M, uv=(CAST, 0))
        for s in (-1, 1): [bolt(B, M @ V3((s * .176, y, .205)), (s, 0, 0), .006) for y in (-.06, 0, .06)]
    R = Matrix.Translation((0, .412, .575)) @ Matrix.Rotation(.20, 4, 'X'); bm_put(B, box((0, 0, 0), (.340, .030, .270), .005, 1), None, mx=R, shade=lambda P, N: np.where((np.abs(N[:, 1]) > .8)[:, None], col(.09, .09, .095, .5, 1), SATIN), uv=lambda P, N: np.stack([np.where(np.abs(N[:, 1]) > .8, MESH_, PLAIN), np.zeros(len(P))], 1))      # cooler
    for s in (-1, 1): bm_put(B, box((s * .178, 0, 0), (.026, .038, .250), .010, 1), SATIN, mx=R); bm_put(B, tube([(s * .165, .39, .68), (s * .185, .30, .70), (s * .17, .20, .66)], .014, sg(10, 5), sg(5, 2)), RUB, uv=(RUBB, .1))
    bm_put(B, box((0, -.10, .655), (.300, .26, .14), .02, 1), SATIN); bm_put(B, box((0, .040, .725), (.250, .50, .110), .03, 2), SATIN)      # air box
def headers(col_, path_end, r=.0185, hot=(.24, .62)):      # four pipes round the front of the engine into one; bluer near the head
    B = 'body'; bl = lambda P, N: np.stack([np.full(len(P), PIPE), np.clip((P[:, 2] - hot[0]) / (hot[1] - hot[0]), 0, 1)], 1); E = path_end[0]
    for x in (-.120, -.042, .042, .120): bm_put(B, tube([(x, .270, .610), (x * 1.02, .330, .590), (x * 1.0, .352, .500), (x * .92, .338, .380), (x * .62 + E[0] * .3, .270, .262), (x * .30 + E[0] * .7, .150, .205), (x * .10 + E[0], E[1] + .02, E[2])], r, sg(14, 6), sg(6, 2)), col_, uv=bl, ang=60)
    bm_put(B, tube(path_end, .029, sg(18, 7), sg(6, 2)), col_, uv=bl, ang=60)
def back4(ARMC, SPR, gold, link_col=STEEL):      # swing arm with braces, chain, spring in the middle, rear caliper
    A, CX = 'arm', -.112; pv = V3((0, PV_[0], PV_[1]))
    for s in (-1, 1):
        path = smooth([(s * .098, pv.y, pv.z), (s * .112, pv.y - .13, pv.z + .012), (s * .132, pv.y - .27, pv.z - .006), (s * .134, BY + .02, RB + .010), (s * .134, BY - .050, RB)], sg(12, 5)); n = len(path); beam(A, path, [.030] * n, list(np.interp(np.linspace(0, 1, n), [0, .35, .8, 1], [.085, .078, .056, .050])), ARMC, (PLAIN, 0))
        path = smooth([(s * .100, pv.y - .09, pv.z + .045), (s * .118, pv.y - .22, pv.z + .098), (s * .134, pv.y - .37, pv.z + .070), (s * .134, BY + .03, RB + .035)], sg(10, 4)); n = len(path); beam(A, path, [.022] * n, [.030] * n, ARMC, (PLAIN, 0))
        bm_put(A, box((s * .137, BY - .004, RB), (.034, .078, .048), .006, 1), ALU, uv=(CAST, 0)); bm_put(A, cyl((s * .152, BY, RB), (s * .166, BY, RB), .0185, 6, .002), gold); bm_put(A, cyl((s * .150, BY - .045, RB), (s * .150, BY - .075, RB), .006, 8), STEEL)
    bm_put(A, cyl((-.110, pv.y, pv.z), (.110, pv.y, pv.z), .030, 18, .002), SATIN); bm_put(A, box((0, pv.y - .110, pv.z + .040), (.200, .070, .070), .014, 1), ARMC, uv=(CAST, 0)); bm_put(A, cyl((-.14, BY, RB), (.14, BY, RB), .011, 10), STEEL)
    ca = V3((.082, BY + .098, RB + .048)); bm_put(A, box(ca, (.046, .086, .050), .010, 1, Matrix.Rotation(.45, 4, 'X')), gold, uv=(CAST, 0)); bm_put(A, tube([(.10, -.60, .36), (.118, -.40, .42), (.110, -.20, .42)], .004, sg(6, 4), sg(5, 2)), RUB)
    F = (pv.y + .088, pv.z + .004); chain('chain', F, .036, (BY, RB), .098, CX); sprocket('wr', BY, RB, .098, CX, 42, gold); sprocket('body', *F, .036, CX, 15, STEEL, 0) if FINE else None
    if FINE: NODE.setdefault('link', []); link('link', Matrix(), 0, .0159)
    G = [[(x, y, z + dz) for x, dz in ((CX - .022, -.026), (CX - .020, -.004), (CX - .010, 0), (CX + .012, 0))] for y, z in ((-.27, .462), (-.38, .466), (-.52, .458), (-.64, .446), (-.72, .432))]; bm_put(A, thick(G, .003), SATIN, uv=(CAST, 0), ang=50)
    G = []; n = sg(18, 6)      # mudguard close over the tyre
    for i in range(n): a = 1.28 - 1.42 * i / (n - 1); q = RB + .018; w = .100 * (.86 + .14 * math.sin(math.pi * i / (n - 1))); G.append([(x * w, BY + math.sin(a) * (q - dz), RB + math.cos(a) * (q - dz)) for x, dz in ((-1.05, .075), (-1.02, .035), (-.82, .008), (-.3, 0), (.3, 0), (.82, .008), (1.02, .035), (1.05, .075))])
    bm_put(A, thick(G, .003), col(.02, .02, .021, .3), uv=(CARB, 0), ang=50)
    S0, S1 = SHK; L_ = (V3(S0) - V3(S1)).length; K = 'shock'; bm_put(K, lathe([(.008, -.012), (.008, -L_ + .012)], sg(12, 6)), CHR); bm_put(K, lathe([(.010, 0), (.026, -.016), (.029, -.030), (.029, -.075), (.018, -.080), (.018, -.13), (.008, -.135)], sg(20, 8)), gold); bm_put(K, lathe([(.008, -L_ + .05), (.031, -L_ + .046), (.031, -L_ + .036), (.012, -L_ + .03), (.010, -L_)], sg(20, 8)), SATIN); helix(K, L_ - .125, .0270, .0055, 7, SPR, -.080)
def pegs4(P):      # rear sets: plates, pegs, levers. P: the peg's end (x, y, z)
    B = 'body'
    for s in (-1, 1):
        bm_put(B, slab(rnd([(P[1] + .085, P[2] + .115), (P[1] + .110, P[2] + .055), (P[1] + .020, P[2] - .030), (P[1] - .040, P[2] - .025), (P[1] - .035, P[2] + .025), (P[1] + .030, P[2] + .105)], .018, sg(4, 2)), s * .150, s * .160, .003), SATIN, uv=(CAST, 0)); bm_put(B, cyl((s * .158, P[1], P[2]), (s * P[0], P[1], P[2]), .0115, 14, .002), STEEL, uv=(CAST, 0)); bm_put(B, cover(rnd([(P[1] + .055, P[2] + .125), (P[1] - .035, P[2] + .110), (P[1] - .050, P[2] + .030), (P[1] + .010, P[2] + .020)], .02, sg(4, 2)), .160, .004, s), col(.02, .02, .021, .3), uv=(CARB, 0))
        if FINE: [bm_put(B, cyl((s * (.170 + i * .009), P[1], P[2]), (s * (.174 + i * .009), P[1], P[2]), .0135, 14), SATIN) for i in range(int((P[0] - .175) / .009))]; [bolt(B, (s * .160, P[1] + a, P[2] + b), (s, 0, 0), .007) for a, b in ((.080, .095), (.090, .058))]
        bm_put(B, tube([(s * .166, P[1] + .005, P[2] - .012), (s * .172, P[1] + .080, P[2] - .010), (s * .176, P[1] + .150, P[2] + .006)], .0065, sg(8, 5), sg(5, 2)), STEEL); bm_put(B, cyl((s * .170, P[1] + .150, P[2] + .008), (s * .212, P[1] + .150, P[2] + .008), .0085, 10, .002), RUB if s < 0 else STEEL)
def screen(rows, n=16):      # bubble: rows of (y in the middle, z, half width, how far the edges lie back)
    R = smooth(rows, sg(14, 5)); m = sg(n, 6); G = [[(w * math.sin(b), y - d * (1 - math.cos(b)) / (1 - math.cos(1.45)), z - .012 * (1 - math.cos(b))) for b in np.linspace(-1.45, 1.45, m)] for y, z, w, d in R]; bm = grid(G, cyc=False); bm.normal_update(); f = bm.faces[:][len(bm.faces) // 2 + m // 2]
    if f.normal.y < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm_put('glass', bm, WHITE, ang=80); bm = grid([[(x * .985, y - .004, z) for x, y, z in r] for r in G], cyc=False); bm.normal_update(); f = bm.faces[:][len(bm.faces) // 2 + m // 2]; (bmesh.ops.reverse_faces(bm, faces=bm.faces[:]) if f.normal.y > 0 else None); bm_put('glass', bm, WHITE, ang=80); return G
def meta4(g0, g1, lamp, tail):
    H = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]; g0, g1 = V3(g0), V3(g1); pv = (0, PV_[0], PV_[1]); O = (0, 0, 0)
    return dict(at={'steer': tuple(SH), 'lower': tuple(SH), 'mirL': O, 'mirR': O, 'glass': O, 'wf': (0, AY, RW), 'wr': (0, BY, RB), 'arm': pv, 'chain': pv, 'stand': (-.112, -.030, .240)}, shock=[V3(q) for q in SHK], r=RW, rr=RB, zf=-AY, zr=-BY, st=H(SH), rake=RAKE, pivot=H(pv), axle=H((0, BY, RB)), shockN=1, sprocket=.098, grip=[H(g0.lerp(g1, .42) - SH), H(g0.lerp(g1, .86) - SH)], lamp=H(lamp), tail=H(tail), fixed=1, smoke=.34)
def stand4(): PV = V3((-.112, -.030, .240)); ft = V3((-.268, .050, .036)); bm_put('stand', tube([PV, PV.lerp(ft, .5) + V3((-.012, 0, -.006)), ft], .0095, sg(10, 5), sg(4, 2)), SATIN); bm_put('stand', box(ft + V3((-.006, .008, -.002)), (.040, .058, .010), .003, 1, Matrix.Rotation(.16, 4, 'Y')), SATIN)
def plate4(top, pc, name):      # number plate on its arm, blinkers beside it
    B = 'body'; pn = V3((0, -1, .24)).normalized(); up = V3((0, .24, 1)).normalized(); pc = V3(pc); M = along(pc, pc + pn); bm_put(B, tube([top, V3(top).lerp(pc, .55) + V3((0, .02, 0)), pc + V3((0, .012, .03))], .011, sg(8, 5), sg(5, 2)), SATIN); q = PLATE; bm_put(B, box((0, 0, 0), (.178, .100, .004), 0), None, mx=M, uv=lambda P, N: np.where(((N @ np.array(pn)) > .5)[:, None], rect_uv(pc, V3((1, 0, 0)) / .178, up / .100, *q)(P, N), np.array(((DASH[0] + 3) / TW, (DASH[1] + 3) / TH)))); [blinker(B, (s * .030, pc.y + .030, pc.z + .078), (s * .070, -.004, .004), s, -1) for s in (-1, 1)]
class Livery:      # the picture: drawn twice as large in places of the side view, then halved; words are set separately so that both sides read well
    def __init__(s, base, rough=24): s.C = Image.new('RGB', (4096, 2048), base); s.R = Image.new('L', (4096, 2048), rough); s.d, s.r = ImageDraw.Draw(s.C), ImageDraw.Draw(s.R); s.T = []
    def xy(s, P): return [((y - Y0) / S * 2, (Z1 - z) / S * 2) for y, z in P]
    def poly(s, P, c, rough=None):
        s.d.polygon(s.xy(P), fill=c); (s.r.polygon(s.xy(P), fill=rough) if rough is not None else None)
    def line(s, P, c, w): P = s.xy(smooth(P, 60)); s.d.line(P, fill=c, width=int(w / S * 2), joint='curve')
    def band(s, P, Q_, c): s.poly(list(map(tuple, smooth(P, 50))) + list(map(tuple, smooth(Q_, 50)))[::-1], c)      # area between two curves
    def text(s, im, y, z, c, ang=0.): s.T.append((im, y, z, c, ang))
    def save(s, extra):
        a, b = (q.resize((2048, 1024), Image.LANCZOS) for q in (s.C, s.R)); C = Image.new('RGB', (TW, TH)); R = Image.new('L', (TW, TH)); C.paste(a, (0, 0)); R.paste(b, (0, 0)); C.paste(a.transpose(Image.FLIP_LEFT_RIGHT), (0, 1024)); R.paste(b.transpose(Image.FLIP_LEFT_RIGHT), (0, 1024))
        for im, y, z, c, ang in s.T:
            for k in (0, 1): w = im.rotate(ang if k == 0 else -ang, expand=True, resample=Image.BICUBIC); x = (y - Y0) / S; x = x if k == 0 else TW - x; C.paste(c, (int(x - w.width / 2), int((Z1 - z) / S + 1024 * k - w.height / 2)), w)
        extra(ImageDraw.Draw(C), ImageDraw.Draw(R)); C.save(os.path.join(OUT, NAME + '.webp'), quality=92, method=6); M = Image.merge('RGB', (Image.new('L', R.size, 0), R, Image.new('L', R.size, 0))); M.resize((1024, 1024), Image.BOX).save(os.path.join(OUT, NAME + '_m.webp'), quality=88, method=6)
PLATE, DASH = (1720, 720, 320, 180), (1720, 1744, 320, 180)      # places in the picture that the wheels leave free
def dash_plate(num, name, tint):      # screen of the clocks and the number plate
    def f(d, r):
        F = lambda n: ImageFont.truetype(FONT, n); x, y, w, h = PLATE; d.rounded_rectangle([x, y, x + w, y + h], 16, fill=(232, 190, 40)); r.rectangle([x - 4, y - 4, x + w + 4, y + h + 4], fill=90); d.rounded_rectangle([x + 10, y + 10, x + w - 10, y + h - 10], 12, outline=(17, 17, 18), width=5); d.text((x + w / 2, y + 62), num, font=F(56), fill=(17, 17, 18), anchor='mm'); d.text((x + w / 2, y + 126), name, font=F(38), fill=(17, 17, 18), anchor='mm')
        x, y, w, h = DASH; d.rectangle([x, y, x + w, y + h], fill=(5, 7, 10)); r.rectangle([x - 4, y - 4, x + w + 4, y + h + 4], fill=20)
        for i in range(26): t = i / 25; d.polygon([(x + 16 + i * 11, y + 62 - 26 * t), (x + 24 + i * 11, y + 62 - 26 * t), (x + 24 + i * 11, y + 74), (x + 16 + i * 11, y + 74)], fill=(230, 50, 30) if t > .82 else tint if t < .3 else (52, 58, 66))
        d.text((x + w / 2, y + 124), name, font=F(34), fill=(236, 240, 244), anchor='mm'); d.text((x + 20, y + 160), 'KESAR BAY', font=F(14), fill=tint, anchor='lm'); d.text((x + w - 20, y + 160), 'RACE', font=F(16), fill=(236, 240, 244), anchor='rm'); d.text((x + w - 18, y + 20), 'x1000', font=F(12), fill=(150, 156, 164), anchor='rm')
    return f
def dash4(c, n, w=.150, h=.084):
    c, n = V3(c), V3(n).normalized(); up = n.cross(V3((1, 0, 0))); up = up if up.z > 0 else -up; M = Matrix.Translation(c) @ Matrix((V3((1, 0, 0)), up, V3((1, 0, 0)).cross(up))).transposed().to_4x4(); bm_put('body', box((0, 0, -.012), (w + .016, h + .016, .024), .006, 1), SATIN, mx=M); q = DASH; bm = bmesh.new(); vs = [bm.verts.new(c + V3((1, 0, 0)) * (a * w / 2) + up * (b * h / 2) + n * .0008) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = bm.faces.new(vs); bm.normal_update()
    if f.normal.dot(n) < 0: f.normal_flip()
    bm.verts.index_update(); bm_put('body', bm, None, uv=rect_uv(c, V3((1, 0, 0)) / w, up / h, *q))
def wing(node, a, b, ca, cb, th, k, uv, s, sweep_=.0, tw=.0, end=None):      # small wing from a (root) to b (tip): chord, thickness, how far the tip lies back; end: height of the upright plate
    R = []; pf = [(.5, 0), (.44, .42), (.25, .85), (0, 1), (-.28, .72), (-.5, .08), (-.5, -.08), (-.28, -.42), (0, -.5), (.25, -.45), (.44, -.28)]; a, b = V3(a), V3(b); n = sg(8, 3)
    for i in range(n): u = i / (n - 1); c = a.lerp(b, u); l = ca + (cb - ca) * u; q = th * (1 - .45 * u); R.append([(s * c.x, c.y - sweep_ * u * u + p * l, c.z + tw * u * u + h * q + p * l * .10) for p, h in pf])
    bm_put(node, solid(grid(R, caps=(1, 1))), k, uv=uv, ang=50)
    if end: c = b + V3((0, -sweep_, tw)); P = rnd([(c.y + cb * .62, c.z - end * .30), (c.y + cb * .20, c.z + end * .75), (c.y - cb * .72, c.z + end), (c.y - cb * .60, c.z - end * .35)], .012, sg(4, 2)); bm_put(node, slab(P, s * c.x - .0025, s * c.x + .0025, .0015), k, uv=uv)
    return [tuple(V3((s * a.lerp(b, u).x, a.lerp(b, u).y - sweep_ * u * u + .5 * (ca + (cb - ca) * u), a.lerp(b, u).z + tw * u * u + .05 * (ca + (cb - ca) * u)))) for u in np.linspace(.04, .98, sg(7, 3))]
