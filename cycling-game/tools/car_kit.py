# What the later cars share (car_shola.py came first and has its own): sheet metal with doors and arches, windows, door trim, seats, a cabin, wheels. A car file sets the measures, calls kit() and adds its own face.
# The cabin keeps the same places in every car (see src/enter.js), raised by DZ. So the hinge is at y .60, the driver sits at x -.36, y -.25.
DZ, FZ, W_IN, WX = 0., .150, .715, {'F': .82, 'R': .83}; PAR = {}; PU, SKU = (LACQ, .9), (LACQ, .1)
cut_ = cut
def cut(S, *a, **k):      # without the hair-thin pieces that the seam in the middle of the car can leave
    R = cut_(S, *a, **k); return {n: (P, F[S.at(P)[F][..., 0].max(1) > 2e-3]) if len(F) else (P, F) for n, (P, F) in R.items()}
panel_ = panel
def panel(*a, **k): k.setdefault('mid', 3e-3); return panel_(*a, **k)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mid = lambda L, S_=None: np.concatenate([L, [(L[-1][0], (S_ or BODY).Lv + .1), (L[0][0], (S_ or BODY).Lv + .1)]])      # closes a line drawn from above along the middle of the car
def half(P, r, n=4):      # rounds the corners of an outline that starts and ends on the middle of the car, but not there
    q = P[1:-1]; R = [p for p in rnd([*q, *[(-a, b) for a, b in q[::-1]]], r, n) if p[0] > 1e-6]; i = max(range(len(R)), key=lambda k: abs(R[k][0] - R[k - 1][0]) + abs(R[k][1] - R[k - 1][1])); R = [*R[i:], *R[:i]]; return np.array([(0, P[0][1]), *R, (0, P[-1][1])])
opn = lambda P, S_=None: clean([(S_ or BODY).uv((max(a, 1e-4), y, 3), (0, 0, -1)) for a, y in dense(P, .02, False)])
behind = lambda P, S_=None: clean([(S_ or BODY).uv((max(a, 1e-4), -4., z), (0, 1, 0)) for a, z in dense(P, .02)])
band = lambda z0, z1, u1, u0=0: np.concatenate([level(BODY, z0, u0, u1, 60), level(BODY, z1, u0, u1, 60)[::-1]])
low = lambda f, u0, u1: np.concatenate([level(BODY, f, u0, u1, 80), [(u1 * BODY.Lu, 0), (u0 * BODY.Lu, 0)]])
down = lambda L: np.concatenate([L, [(BODY.Lu + 1, L[-1][1]), (BODY.Lu + 1, -1), (-1, -1), (-1, L[0][1])]])
DARKG = col(.01, .012, .012, .04); TRIM = col(.008, .008, .009, .30); MIRR = col(.8, .82, .84, .03, 1); WOOL = col(.016, .016, .017, .98)
def looks(paint, leather, second, stitch, trim=None, roof=None, skirt=None, lining=None, mirror=None):      # the colours of a car
    g = globals(); g['PNT'] = paint; g['LEA'], g['LEA2'], g['STI'] = leather, second, stitch; g['INL'] = trim if trim is not None else second; g['RPN'] = paint if roof is None else roof; g['SK'] = col(.018, .018, .020, .36) if skirt is None else skirt; g['ROOF'] = col(.03, .03, .031, .95) if lining is None else lining; g['MIC'] = paint if mirror is None else mirror
def flares(G, N, P, up=.22):      # P: (y, z, r0, r1, how far, reach) wings over the wheels stand proud
    x, y, z = G[..., 0], G[..., 1], G[..., 2]; w = ss(.35, .7, N[..., 0]); h = 0 * x
    for y0, z0, r0, r1, a in P: d = np.hypot(y - y0, (z - z0) * .97); h = np.maximum(h, a * (1 - ss(r0, r1, d)) + a * .28 * (1 - ss(r1, r1 + .22, d)))
    return (h * w)[..., None] * np.stack([np.ones_like(x), 0 * x, up * np.ones_like(x)], -1)
def shapes_only():
    if 'shape' not in sys.argv: return
    for S_ in (BODY, TOP): G, NN = S_.G, S_.N; i = np.r_[np.arange(0, S_.nu - 1, 2), S_.nu - 1]; G, NN = G[::2][:, i], NN[::2][:, i]; a, b = G.shape[:2]; P, N = G.reshape(-1, 3), NN.reshape(-1, 3); F = np.array([t for j in range(a - 1) for q in range(j * b, j * b + b - 1) for t in ((q, q + 1, q + b + 1), (q, q + b + 1, q + b))]); [put('body', P * [s, 1, 1], N * [s, 1, 1], F if s > 0 else F[:, ::-1], PNT, (0, 0)) for s in (1, -1)]
    for y, k in ((AY, 'F'), (BY, 'R')): both(lambda s, m: bm_put('body', cyl((.70, y, RW), (WX[k] + .13, y, RW), RW, 40, .02), col(.02, .02, .02, .8), mx=m))
    preview({k: VIEWS[k] for k in ('side', 'f34', 'r34', 'front')}, sys.argv[-1], 760, 400, 10); sys.exit()
def shell(painted, flat, arch=(.052, .056), skz=.20, jz=.88, card=None, ink=True, liner=.52, archk=None, archa=.45):
    """painted: names of panels in the car's colour; flat: {name: (colour, uv)} what the plain far model shows there"""
    st = .050 if FINE else .15; B = 'body'; Ra = [RW + a for a in arch]; WZ = RW + .012; CARD = side(BODY, rnd([(.50, .72 + DZ), (.46, .42 + DZ), (-.36, .42 + DZ), (-.42, .74 + DZ), (-.10, .76 + DZ)], .06, 5)) if card is None else card
    P = PAR['P' + str(FINE)] = cut(BODY, CL, st, [((AY, WZ), Ra[0] + .012, Ra[0] + .16, .026), ((BY, WZ), Ra[1] + .012, Ra[1] + .17, .026)] if FINE else None, lines=[LOW, CARD] if FINE else [LOW]); INK = (down(LOW), SK, SKU) if ink else None; lip, gap = (.016, .0018) if FINE else (0, 0)
    for n in ('rest', *painted): panel(B, BODY, P[n], PNT, PU, gap, lip, ink=INK)
    for s, n in ((1, 'doorR'), (-1, 'doorL')): panel(n if FINE else B, BODY, P['door'], PNT, PU, gap, .078 if FINE else 0, (s,), LEA if FINE else None, ink=INK, backink=(CARD, LEA2, (HIDE, 0)))
    if FINE: X, N, F, rim = panel('_', BODY, P['door'], PNT, lip=0, gap=0); NODE.pop('_'); jamb(B, [(X[a], X[b]) for a, b in rim if not (X[a, 2] > jz and X[b, 2] > jz and abs(X[a, 1] - X[b, 1]) > abs(X[a, 2] - X[b, 2]))], np.array([-.115, 0, 0]), PNT, PU)
    for n, y, R_ in (('archF', AY, Ra[0]), ('archR', BY, Ra[1])):      # a rolled lip and a dark liner
        X, N, F, rim = panel('_', BODY, P[n], DARK, lip=0, gap=0); NODE.pop('_'); q = [(X[a], X[b]) for a, b in rim if max(X[a, 2], X[b, 2]) > skz]
        jamb(B, q, np.array([-.030, 0, 0]), SK if archk is None else archk, SKU); m = sg(26, 10); wo = WX['F' if y == AY else 'R'] + .075; G = [[(x, y + r * math.cos(t), WZ + r * math.sin(t)) for t in np.linspace(-archa, math.pi + archa, m)] for x, r in ((wo, R_ + .010), (liner, R_ + .010), (liner - .005, .02))]; [loft(B, G, DARK, (CARPET, 0), mx=MIR if s < 0 else None, face=(1.2, y, WZ)) for s in (1, -1)]
    r0 = BODY.G[0]; y0, y1 = float(r0[:, 1].min()) + .02, float(r0[:, 1].max()) - .02; ys = np.linspace(y0, y1, sg(64, 24)); w = [float(np.interp(y, r0[:, 1], r0[:, 0])) for y in ys]; w = [min(a, liner - .005) if min(abs(y - AY), abs(y - BY)) < max(Ra) + .03 else a for a, y in zip(w, ys)]; loft(B, [[(s * a, y, FZ + .02 * max(0, abs(y) - 1.7)) for s in (-1, -.5, 0, .5, 1)] for a, y in zip(w, ys)], DARK, face=(0, 0, -5))
    if not FINE: [panel(B, BODY, P[n], k, uv, gap=0, lip=0) for n, (k, uv) in flat.items()]
    return P
on = lambda x, y: BODY.tree.ray_cast(V3((max(abs(x), 1e-4), y, 3)), V3((0, 0, -1)))[0].z
frontat = lambda x, z: BODY.tree.ray_cast(V3((max(abs(x), 1e-4), 4, z)), V3((0, -1, 0)))[0]
backat = lambda x, z: BODY.tree.ray_cast(V3((max(abs(x), 1e-4), -4, z)), V3((0, 1, 0)))[0]
sideat = lambda y, z: BODY.tree.ray_cast(V3((3, y, z)), V3((-1, 0, 0)))[0]
class Bowl:      # round things on a slanted plate, left and right
    def __init__(s, c, x, z): s.M = axes(c, x, z)
    def arc(s, r0, r1, a0, a1, z, k, uv, h=.006, n=16): G = [[(r * math.cos(a), r * math.sin(a), q) for r, q in ((r0, z), (r0, z + h), (r1, z + h), (r1, z))] for a in np.linspace(a0, a1, n)]; full = a1 - a0 > 6.28; [loft('body', G, k, uv, caps=(0, 0) if full else (1, 1), cyc=True, ang=30, mx=(MIR if q < 0 else Matrix()) @ s.M) for q in (1, -1)]
    def lens(s, prof, k, uv=(PLAIN, 0), off=(0, 0), seg=32, node='body'): both(lambda q, m: bm_put(node, lathe(prof, seg), k, uv, mx=(m or Matrix()) @ s.M @ Matrix.Translation((*off, 0))))
def beam(c, r, d=(0, 1, 0), k=None):      # a projector: a chromed ring with a bright lens in it
    b = Bowl(c, (1, 0, 0), d); b.lens([(r * 1.30, -r * .8), (r * 1.30, r * .1), (r * 1.18, r * .2), (r * 1.10, 0), (r, -.04 * r)], CHROME if k is None else k); b.lens([(r * 1.02, -.04 * r), (r * .85, r * .28), (r * .5, r * .46), (0, r * .52)], WHITE, (LAMP, .25)); return b
def blade(u0, u1, o, z, t, k, n, dz=0, taper=True, kind=(CARB, 0), vz=.05, deep=.10):      # a lip that follows the foot of the body from u0 to u1 (0 tail, 1 nose), o wide
    LU = BODY.Lu; L = np.array([BODY.at([(u * LU, vz)])[0] for u in np.linspace(u0, u1, n)]); T = np.gradient(L, axis=0); G = []
    for i, (p, q) in enumerate(zip(L, T)): e = V3((-q[1], q[0], 0)).normalized(); e = -e if e.x * p[0] < 0 or (p[0] < .1 and e.y * p[1] < 0) else e; w_ = o * (min(1, (i + 1) / n * 6, (n - i) / n * 6 if u1 < 1 else 1) if taper else 1); e = V3((0, math.copysign(1, p[1]), 0)) if i == n - 1 and u1 == 1 else e; a = V3((p[0], p[1], z)); G.append([tuple(a - e * deep), tuple(a + e * w_ + V3((0, 0, dz))), tuple(a + e * (w_ - .003) + V3((0, 0, dz + t))), tuple(a - e * deep + V3((0, 0, t)))])
    for r in G:
        for j in range(4):
            if r[j][0] < 1e-3 or r is G[-1] and u1 == 1: r[j] = (0, r[j][1], r[j][2])
    [loft('body', G, k, kind, cyc=True, caps=(1, 0 if u1 == 1 else 1), ang=30, mx=MIR if s < 0 else None) for s in (1, -1)]
def strip(z, u0, u1, r, k, uv=(PLAIN, 0), n=40, off=.0015):      # a line of light or chrome round the body at height z (a number or f(x, y))
    f = z if callable(z) else (lambda x, y: z); Q = loop3(BODY, level(BODY, f, u0, u1, n), off); [bm_put('body', tube([tuple(q * [s, 1, 1]) for q in Q], r, 6, 1), k, uv) for s in (1, -1)]
def trace(L, r, k, uv=(PLAIN, 0), S=None, off=.001, seg=6, closed=True):      # a bead along an outline
    L = np.asarray(L); L = L if closed else L[L[:, 1] < (S or BODY).Lv - .004]
    Q = loop3(S or BODY, L, off); Q = np.concatenate([Q, Q[:1]]) if closed else Q; Q = [p for i, p in enumerate(Q) if i == 0 or np.linalg.norm(p - Q[i - 1]) > 1e-4]; [bm_put('body', tube([tuple(q * [s, 1, 1]) for q in Q], r, seg, 1), k, uv) for s in (1, -1)]
def winglet(z, u0, u1, w, k, rise=.02, t=.006, n=12, uv=(CARB, 0)):      # a small wing that grows out of the side of the body
    L = BODY.at(level(BODY, z if callable(z) else (lambda x, y: z), u0, u1, n)); T = np.gradient(L, axis=0); G = []
    for i, (p, q) in enumerate(zip(L, T)): f = i / (n - 1); e = np.array([q[1], -q[0], 0]); e /= np.linalg.norm(e) + 1e-9; e = -e if e[0] < 0 else e; o = w * math.sin(math.pi * min(.5, .06 + (1 - f) * .62)) * (1 if i else .5); up = np.array([0, 0, rise * (1 - f)]); G.append([tuple(p - e * .02), tuple(p + e * o + up), tuple(p + e * (o - .002) + up + [0, 0, t]), tuple(p - e * .02 + [0, 0, t])])
    [loft('body', G, k, uv, cyc=True, caps=(1, 1), ang=30, mx=MIR if s < 0 else None) for s in (1, -1)]
def slats(e0, e1, ts, k, d=.030, h=.020, m=7, w=.012):      # blades across a hollow in the bonnet. e0, e1: its rear and front edge, each (x, y), (x, y)
    for t in ts:
        P = []; 
        for x in np.linspace(e0[0][0] + w, e0[1][0] - w, m): y0, y1 = (float(np.interp(x, [e[0][0], e[1][0]], [e[0][1], e[1][1]])) for e in (e0, e1)); y = y0 + (y1 - y0) * t; P.append((x, y))
        for s in (1, -1): loft('body', [[(s * x, y + a, on(x, y) + b) for x, y in P] for a, b in ((d, -h), (-d * .6, .001), (-d * .8, -.001), (d * .7, -h - .002))], k, face=(.3 * s, 9, 9), ang=30)
def stripe(x0, x1, y0, y1, k, S=None, uv=(LACQ, .9), n=40, m=5):      # a painted stripe along the top, left and right of the middle; x0, x1: numbers or f(y)
    T_ = (S or BODY).tree; f = lambda q: q if callable(q) else (lambda y: q); a, b = f(x0), f(x1); G = []; o = .0012 if FINE else .010; m = m if FINE else 2
    for y in np.linspace(y0, y1, n if FINE else 9): G.append([(x, y, T_.ray_cast(V3((max(x, 1e-4), y, 3)), V3((0, 0, -1)))[0].z + o) for x in np.linspace(a(y), b(y), m)])
    loft('body', G, k, uv, face=(.3, (y0 + y1) / 2, 9), ang=60); loft('body', [[(-x, y, z) for x, y, z in r] for r in G], k, uv, face=(-.3, (y0 + y1) / 2, 9), ang=60)
def scoop(x, y0, y1, w, h, k, mouth=None, uv=(LACQ, .9), p=2.6):      # an intake that rises out of the bonnet, open to the front (y1)
    m = sg(17, 7); G = []
    for t in np.linspace(0, 1, sg(15, 5)): y = y0 + (y1 - y0) * t; W, H = w * (.72 + .28 * t), h * float(ss(-.05, .85, t)); G.append([(x + W * math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)), y - .10 * W * abs(math.cos(a)) * t, on(x + W * math.cos(a), y) - .004 + H * abs(math.sin(a)) ** (2 / p)) for a in np.linspace(0, math.pi, m)])
    for s in (1, -1):
        X = MIR if s < 0 else None; loft('body', G, k, uv, mx=X, face=(x, y0, 9), ang=50); r = G[-1]; c = np.array(r).mean(0); q = [tuple(c + (np.array(v) - c) * [.86, 1, .80] + [0, -.004, .002]) for v in r]; loft('body', [r, q], k, uv, mx=X, face=(x, 9, c[2]), ang=30); loft('body', [q, [(a, b - .09, d - .012) for a, b, d in q]], DARK, mx=X, face=(x, y1 - .05, c[2]), ang=60); g = [(a, b - .06, d) for a, b, d in q]; loft('body', [g, [(a, b, on(a, b) + .002) for a, b, d in g]], DARK if mouth is None else mouth, (MESH_, 0), mx=X, face=(x, 9, c[2]))
def pipes(P, r=.046, k=None, e=1.):      # exhausts: (x, y, z)
    k = col(.42, .40, .38, .20, 1) if k is None else k; q = r / .0475
    for x, y, z in P:
        for s in (-1, 1): S_ = Matrix.Translation((s * x, y, z)) @ Matrix.Diagonal((e, 1, 1, 1)) @ Matrix.Rotation(math.pi, 4, 'Z'); bm_put('body', lathe([(.030 * q, -.12), (.047 * q, -.10), (.0475 * q, .075), (.045 * q, .080), (.041 * q, .076), (.040 * q, -.10)], 28, 'y', cap=False), k, (CAST, 0), mx=S_); bm_put('body', lathe([(.041 * q, 0), (0, .001)], 20, 'y'), DARK, mx=S_ @ Matrix.Translation((0, -.05, 0)))
def wipers(y0, bow=.35, xs=((-.54, .02), (.02, .52)), dy=.05):
    g = lambda x, y: (x, y, TOP.tree.ray_cast(V3((max(1e-4, abs(x)), y, 3)), V3((0, 0, -1)))[0].z + .010)
    for x0, x1 in xs: a, b = y0 - bow * x0 ** 2 - dy * .7, y0 - bow * x1 ** 2 - dy; bm_put('body', tube([g(x0 + (x1 - x0) * t, a + (b - a) * t) for t in np.linspace(0, 1, 7)], .0045, 6, 1), TRIM)
def tailedge(w, y, h, k, uv=(LACQ, .9), p=5, bow=.05, d=.21):      # a small spoiler on the boot
    G = []
    for x in np.linspace(-1, 1, sg(33, 9)): q = w * x; H = h * (1 - abs(x) ** p) + .001; e = -bow * abs(x) ** 3; z = lambda t: on(q, max(t, y + .035)); G.append([(q, y + d - e, z(y + d - e) - .002), (q, y + d * .5 - e, z(y + d * .5 - e) + H * .42), (q, y + .013 - e, z(y + .065 - e) + H), (q, y - e, z(y + .065 - e) + H - .004), (q, y + .008 - e, z(y + .065 - e) + H - .012), (q, y + .053 - e, z(y + .055 - e) - .010)])
    loft('body', G, k, uv, cyc=False, face=(0, y + .1, 5), ang=42)
def bars(P, n, along, k, size, uv=(PLAIN, 0), inset=.02, face=1, skip=(), tilt=0.):      # n slats inside the piece P (front face=1, rear -1). along 'z': upright, 'x': level. size: thick, deep
    X = BODY.at(P[0][np.unique(P[1])]); lo, hi = X.min(0), X.max(0); a, b = (0, 2) if along == 'z' else (2, 0)
    for i in range(n):
        t = lo[a] + (hi[a] - lo[a]) * (i + .5) / n; e = (hi[a] - lo[a]) / n * .8; q = X[abs(X[:, a] - t) < e]
        if len(q) < 2 or i in skip: continue
        z0, z1 = q[:, b].min(), q[:, b].max(); m = sg(9, 3); G = []
        for z in np.linspace(z0 - .004, z1 + .004, m):
            x_, z_ = (t, z) if along == 'z' else (z, t); h = BODY.tree.ray_cast(V3((max(x_, 1e-4), 4 * face, z_)), V3((0, -face, 0)))[0]
            if h is None: continue
            y = h.y - face * inset; T, D_ = size; G.append([(x_ - (T if a == 0 else 0), y, z_ - (T if a == 2 else 0)), (x_ + (T if a == 0 else 0), y, z_ + (T if a == 2 else 0)), (x_ + (T if a == 0 else 0), y - face * D_, z_ + (T if a == 2 else 0)), (x_ - (T if a == 0 else 0), y - face * D_, z_ - (T if a == 2 else 0))])
        if len(G) > 1: [loft('body', G, k, uv, cyc=True, caps=(1, 1), ang=30, mx=MIR if s < 0 else None) for s in (1, -1)]
def greenhouse(glass=('win', 'quart', 'screen', 'rear'), frame=None, ceil=.024, rk=(LACQ, .9), wide={}, ink=None, more={}):
    st = .055 if FINE else .16; B = 'body'; P = cut(TOP, CT, st); lip, gap = (.018, .0015) if FINE else (0, 0); FK = TRIM if frame is None else frame; panel(B, TOP, P['rest'], RPN, rk, gap, lip, back=ROOF if FINE else None, thick=ceil, ink=ink); [panel(B, TOP, P[n], k_, uv_, 0, lip, back=ROOF if FINE else None, thick=ceil) for n, (k_, uv_) in more.items()]
    if not FINE: [panel(B, TOP, P[n], DARKG, (GLASS, .9), gap=0, lip=0) for n in glass]; panel(B, TOP, P['frame'], FK, (LACQ, .1), gap=0, lip=0); return P
    for s, n in ((1, 'R'), (-1, 'L')): panel('door' + n, TOP, P['frame'], FK, (LACQ, .1), gap, .022, (s,), TRIM); panel('glass' + n, TOP, P['win'], DARKG, (GLASS, .5), 0, 0, (s,), off=-.007)
    fr = TOP.at(CT['frame']); q = CT['frame'][(fr[:, 2] > fr[:, 2].min() + .12) & ~inside_(CT['frame'], CT['screen'])]; t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; q = [loop3(TOP, q + t[:, ::-1] * [d, -d], -ceil - .003) for d in (-.013, .013)]
    [loft(B, [[tuple(p * [s, 1, 1]) for p in r] for r in q], ROOF, face=(0, -.2, fr[:, 2].min()), ang=60) for s in (1, -1)]      # the rubber round the door
    for n in glass:
        if n == 'win': continue
        panel('glass', TOP, P[n], DARKG, (GLASS, .5), 0, 0, off=-.006); X, N, F, rim = panel('_', TOP, P[n], DARKG, lip=0, gap=0); NODE.pop('_'); In = {}      # a black edge, printed on the glass
        for a, b in rim:
            t = X[b] - X[a]; q = np.cross(N[a] + N[b], t); q /= np.linalg.norm(q) + 1e-12
            for i in (a, b): In.setdefault(i, []).append(q)
        w_ = wide.get(n, .030 if n in ('screen', 'rear') else .014)
        for a, b in rim:
            if max(X[a, 0], X[b, 0]) < .02 and abs(X[a, 0] - X[b, 0]) < abs(X[a, 1] - X[b, 1]) + abs(X[a, 2] - X[b, 2]): continue      # the seam in the middle
            e = lambda i: X[i] + (lambda v: v / max(.5, np.linalg.norm(v) ** 2))(np.mean(In[i], 0)) * w_; Q = np.array([X[a], X[b], e(b), e(a)]); Q[:, 0] = np.where(X[[a, b, b, a], 0] < 1e-3, 0, Q[:, 0]); nn = N[a]
            for o, sg_ in ((-.004, 1), (-.009, -1)):
                for s in (1, -1): M = np.array([s, 1, 1]); f = np.array([[0, 1, 2], [0, 2, 3]]); f = f if sg_ * s > 0 else f[:, ::-1]; put(B, (Q + nn * o) * M, np.tile(nn * sg_, (4, 1)) * M, f, TRIM, (LACQ, .1))
    return P
def door_parts(mirror=(.935, .565, .972), size=(1, 1, 1), foot=(.735, .575, .912), p=.75, handle=(-.375, .735), hk=None, x=.775, arm=.018, flush=True, sill=.842, hl=.150):
    sx, sy, sz = size; z = DZ
    for s, n in ((1, 'doorR'), (-1, 'doorL')):
        m = MIR if s < 0 else None; q = lambda bm, k, uv=(PLAIN, 0): bm_put(n, bm, k, uv, mx=m); c = V3(mirror); G = []
        for y, w_, h_ in ((-.046, .086, .050), (-.044, .092, .056), (-.010, .094, .058), (.030, .084, .050), (.052, .060, .034), (.062, .026, .012)): G.append([(c.x + math.copysign(abs(math.cos(t)) ** p, math.cos(t)) * w_ * sx, c.y + y * sy - .25 * math.cos(t) * w_ * sx, c.z + math.copysign(abs(math.sin(t)) ** p, math.sin(t)) * h_ * sz) for t in [TAU * j / sg(28, 10) for j in range(sg(28, 10))]])
        loft(n, G, MIC, (LACQ, .9), cyc=True, caps=(0, 1), ang=60, mx=m); r = [(c.x + (p_[0] - c.x) * .95, p_[1] + .010, c.z + (p_[2] - c.z) * .92) for p_ in G[0]]; loft(n, [G[0], r], TRIM, cyc=True, mx=m, face=tuple(c)); bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p_) for p_ in r]); bm.normal_update(); (bmesh.ops.reverse_faces(bm, faces=[f]) if f.normal.y > 0 else None); xs = [p_[0] for p_ in r]; zs = [p_[2] for p_ in r]; mu = (lambda P, N, s=s: np.stack([(13.01 + .98 * ((.66 + .32 * (np.abs(P[:, 0]) - min(xs)) / (max(xs) - min(xs))) if s < 0 else (.34 - .32 * (np.abs(P[:, 0]) - min(xs)) / (max(xs) - min(xs))))) / 16, .08 + .84 * (P[:, 2] - min(zs)) / (max(zs) - min(zs))], 1)); bm_put(n, bm, MIRR, mu, mx=m)
        f0 = V3(foot) if foot[2] is not None else V3((foot[0], foot[1], on(foot[0], foot[1]) - .006)); e = V3((c.x - .055 * sx, c.y + .002, c.z - .037 * sz)); q(tube([f0, f0.lerp(e, .5) + V3((0, 0, -.006)), e], [arm * 1.2, arm * .9, arm], 8, 3), TRIM, (LACQ, .1))
        o = sideat(*handle); K_ = PNT if hk is None else hk
        if flush: q(box(o + V3((.002, 0, 0)), (.010, hl, .026), .004, 2), K_, PU); q(box(o + V3((.0035, 0, -.018)), (.004, hl, .010), .001, 1), DARK)
        else: q(box(o + V3((-.001, 0, 0)), (.004, hl * .8, .040), .0015, 1), DARK); q(tube([o + V3((0, -hl * .5, .002)), o + V3((.022, -hl * .42, .003)), o + V3((.028, 0, .003)), o + V3((.022, hl * .42, .003)), o + V3((0, hl * .5, .002))], [.010, .010, .010, .010, .010], 8, 4), K_, PU if hk is None else (PLAIN, 0))
        q(egg([(-.33, x - .015, z + .585, .022, .022), (-.30, x - .022, z + .588, .038, .030), (-.05, x - .025, z + .590, .042, .032), (.15, x - .020, z + .600, .036, .030), (.33, x - .005, z + .620, .022, .022)], sg(16, 8), .8), LEA, (HIDE, 0)); q(tube([(x - .035, .12, z + .665), (x - .052, .20, z + .672), (x - .035, .28, z + .680)], .008, 8, 5), ALU, (CAST, 0)); q(box((x - .012, .20, z + .675), (.012, .12, .034), .005, 2), TRIM); q(lathe([(.088, 0), (.090, .008), (.084, .012), (.080, .007), (0, .004)], 32, 'x', at=(x - .004, .40, z + .42), mx=Matrix.Rotation(math.pi, 4, 'Z')), TRIM, (MESH_, 0)); q(box((x - .045, .03, sill + z), (.030, .94, .022), .008, 2), LEA, (HIDE, 0)); q(box((x - .058, .10, z + .612), (.018, .11, .008), .002, 1), TRIM); [q(box((x - .060, .07 + .03 * i, z + .619), (.012, .018, .008), .002, 1), SATIN) for i in range(3)]
        q(tube([(x - .016, -.36, z + .775), (x - .012, -.10, z + .770), (x - .012, .20, z + .765), (x - .016, .46, z + .752)], .0022, 5, 3), STI); q(box((x - .006, .02, z + .728), (.010, .74, .020), .003, 1), INL, INLU)
INLU = (PLAIN, 0)
def raised(f):      # makes f's parts of the cabin in the first car's places and lifts them by DZ
    a = {n: len(NODE.get(n, [])) for n in ('inside', 'mirror')}; f()
    for n, i in a.items():
        for d in NODE.get(n, [])[i:]: d[0][:, 2] += DZ
def seats(rear=None, w=.50, back=.66, rec=.36, belts=None, btop=(.570, 1.075)):
    I = 'inside'; B_ = RED * [1, 1, 1, 0] + [0, 0, 0, .8]
    for s in (-1, 1):
        seat(I, (s * .36, .10, .335), LEA, LEA2, w, back, rec, stitch=STI); [bm_put(I, box((s * .36 + d, -.14, .215), (.03, .52, .05), .006, 1), SATIN, (CAST, 0)) for d in (-.17, .17)]; bm_put(I, box((s * .15, -.32, .37), (.020, .03, .12), .005, 1), BLK); bm_put(I, box((s * .15, -.32, .432), (.022, .034, .02), .004, 1), B_)
        G = [[(s * x, y + d, z) for d in (-.022, .022)] for x, y, z in ((*[btop[0], -.60], btop[1]), ((btop[0] + .710) / 2, -.59, .88), (.690, -.575, .60), (.700, -.575, .34))]; [loft(I, G, BLK if belts is None else belts, (CARPET, 0), face=(f, -.5, .7)) for f in (-9, 9)]
        if rear is None: P = [(-.62, .385), (-.72, .355), (-.86, .345), (-.95, .365), (-.99, .45), (-1.06, .62), (-1.13, .78), (-1.16, .84), (-1.22, .86)]; x = lambda t: s * (.085 + .45 * t); w_ = lambda t: .035 * (2 * abs(t - .5)) ** 3; loft(I, [[(x(t), y + w_(t) * .7, z + w_(t)) for t in np.linspace(0, 1, 9)] for y, z in P], LEA, (HIDE, 0), face=(s * .3, .5, 2), ang=60); loft(I, [[(x(t), y + .004, z + .004) for t in np.linspace(.2, .8, 5)] for y, z in P[1:7]], LEA2, (SUEDE, 0), face=(s * .3, .5, 2), ang=60)
def aft(yend, rows=((-.78, .335, .36, .50),), floor=(-1.15, .36), hub=None, side_=.735, top=.80, w=.72):      # behind the front seats of a tall car: floor, walls, wheel boxes, more rows of seats (y, z, x, width)
    I = 'inside'; y1, zf = floor; loft(I, [[(x, y, z) for x in (-w, 0, w)] for y, z in ((-.60, .205), (y1 + .10, .205), (y1, .23), (y1 - .02, zf), (yend, zf))], WOOL, (CARPET, 0), face=(0, 0, 5), ang=30)
    for s in (1, -1):
        loft(I, [[(s * w, y, z) for z in (.18, .45, .62, top - .02)] for y in np.linspace(-.50, yend, 9)], LEA2, (HIDE, 0), face=(0, -1.2, .5)); loft(I, [[(s * x, y, z) for x, z in ((w - .012, top - .035), (w - .010, top - .004), (w + .02, top + .004), (side_ + .10, top))] for y in np.linspace(-.50, yend, 9)], LEA, (HIDE, 0), face=(0, -1.2, 3), ang=60); bm_put(I, box((s * (w - .010), (-.60 + y1) / 2 - .02, .60), (.05, .60, .05), .018, 3), LEA, (HIDE, 0)); bm_put(I, box((s * (w - .004), -.95, .70), (.012, .52, .022), .003, 1), INL, INLU)
        if hub: hy, hz, hr, hx = hub; loft(I, [[(s * x, hy + hr * math.cos(t), hz - DZ + hr * math.sin(t)) for t in np.linspace(0, math.pi, 17)] for x in (hx, w)], WOOL, (CARPET, 0), face=(s * .6, hy, 9), ang=40); c_ = [(s * hx, hy + r_ * math.cos(t), hz - DZ + r_ * math.sin(t)) for r_ in (hr, .02) for t in np.linspace(0, math.pi, 17)]; loft(I, [c_[:17], c_[17:]], WOOL, (CARPET, 0), face=(0, hy, .6))
        for y, z, x, w_ in rows: seat(I, (s * x, y, z), LEA, LEA2, w_, .62, .34, stitch=STI); bm_put(I, box((s * x, y - .26, z - .11), (w_ * .8, .44, .10), .01, 1), WOOL, (CARPET, 0))
        loft(I, [[(s * x, y + d, z) for d in (-.024, .024)] for x, y, z in ((w + .02, -1.33, .72), (w - .015, -1.35, .98), (w - .05, -1.37, 1.24))], BLK, (CARPET, 0), face=(0, -1.3, .9))
    loft(I, [[(x, yend, z) for x in (-w, 0, w)] for z in (.15, top)], LEA2, (HIDE, 0), face=(0, 0, .5)); loft(I, [[(x, y, top - .002) for x in (-w - .05, 0, w + .05)] for y in (yend, yend - .10)], LEA, (HIDE, 0), face=(0, yend, 5))
def sidestep(y0, y1, x, z, w=.13, k=None, rubber=True):      # a board to step on along the sill
    k = SK if k is None else k
    for s in (1, -1): X = MIR if s < 0 else None; bm_put('body', box((x, (y0 + y1) / 2, z), (w, y1 - y0, .035), .012, 2 if FINE else 1), k, (CAST, 0), mx=X); (bm_put('body', box((x + .01, (y0 + y1) / 2, z + .018), (w * .62, (y1 - y0) * .94, .006), .002, 1), col(.02, .02, .02, .9), (RUBB, 0), mx=X), [bm_put('body', box((x - w * .5, y, z + .005), (.12, .05, .03), .006, 1), BLK, mx=X) for y in np.linspace(y0 + .2, y1 - .2, 3)]) if FINE and rubber else None
def rails(x, y0, y1, k, h=.045, r=.013, feet=3):      # rails along the roof; x: f(y)
    zt = lambda y: TOP.tree.ray_cast(V3((x(y), y, 3)), V3((0, 0, -1)))[0].z; Y_ = np.linspace(y0, y1, 13 if FINE else 5); P = [(x(y0), y0 - .05, zt(y0) - .002)] + [(x(y), y, zt(y) + h) for y in Y_] + [(x(y1), y1 + .05, zt(y1) - .002)]
    for s in (1, -1):
        X = MIR if s < 0 else None; bm_put('body', tube(P, r, 8 if FINE else 4, 2 if FINE else 1), k, (CAST, 0), mx=X)
        if FINE: [bm_put('body', box((x(y), y, zt(y) + h * .45), (.018, .07, h), .004, 1), BLK, mx=X) for y in np.linspace(y0, y1, feet + 2)[1:-1]]
def cabin(style=0, nav=(.03, .494, .838, .262, .076), gauge=None, vents='round', back=True, zcowl=0., ycowl=1.):
    """style 0: long shelf; 1: layered, turned to the driver, wide low screen; 2: tall and square, like a working car's. nav: x, y, z, w, h of the screen"""
    I = 'inside'; W_ = W_IN; X0 = -.36; ys = [.93, .84, .72, .55, .20, -.20, -.50, -.60]; zf = lambda y: .205 + max(0, y - .62) * 1.05; R = []; k = W_ / .735 * 1.028
    for y in ys: z = zf(y); t = .37 if y < .5 else .37 + (y - .5) * .4; R.append([(-W_, y, .40), (-W_, y, z + .03), (-W_ + .03, y, z), (-.16, y, z), (-.125, y, z + .04), (-.105, y, t - .02), (-.08, y, t), (.08, y, t), (.105, y, t - .02), (.125, y, z + .04), (.16, y, z), (W_ - .03, y, z), (W_, y, z + .03), (W_, y, .40)])
    loft(I, R, WOOL, (CARPET, 0), face=(0, 0, 5), ang=30); loft(I, [[(x, .93, z) for x in (-W_, -.3, .3, W_)] for z in (.35, .75)], WOOL, (CARPET, 0), face=(0, 0, .5)); [loft(I, [[(s * W_, y, z) for y in (.93, .60)] for z in (.22, .84)], WOOL, (CARPET, 0), face=(0, .7, .5)) for s in (1, -1)]
    if back:
        [loft(I, [[(s * .70, -.50, z), (s * .64, -.72, z), (s * .58, -1.24, z)] for z in (.22, .60, .93)], WOOL, (CARPET, 0), face=(0, -.7, .6)) for s in (1, -1)]; loft(I, [[(x, -.60, z) for x in (-.62, 0, .62)] for z in (.22, .385)], WOOL, (CARPET, 0), face=(0, 5, .3)); loft(I, [[(-.09, y, z + .03), (.09, y, z + .03)] for y, z in ((-.62, .385), (-.95, .37), (-1.13, .78), (-1.22, .87))], LEA, (HIDE, 0), face=(0, 0, 2)); loft(I, [[(-.66, y, z), (0, y, z + .02), (.66, y, z)] for y, z in ((-1.20, .862), (-1.40, .905), (-1.70, .925))], WOOL, (CARPET, 0), face=(0, 0, 3))
    sec = {0: [(1.10, .880), (.98, .902), (.70, .925), (.56, .930), (.515, .922), (.500, .905), (.502, .880), (.515, .866), (.512, .800), (.518, .790), (.545, .700), (.575, .640), (.62, .612), (.80, .600)],
        1: [(1.10, .885), (.98, .905), (.72, .922), (.60, .920), (.545, .908), (.520, .892), (.522, .872), (.560, .858), (.535, .806), (.505, .792), (.520, .720), (.570, .650), (.62, .612), (.80, .600)],
        2: [(1.10, .890), (.98, .915), (.70, .940), (.54, .945), (.500, .938), (.486, .920), (.486, .890), (.498, .880), (.498, .800), (.486, .790), (.490, .700), (.530, .640), (.60, .612), (.80, .600)]}[style]; sec = [(y if y < .75 else .75 + (y - .75) * ycowl, z) for y, z in sec]
    bow, dip = ((.10, .025), (.12, .035), (.03, .008))[style]; xs = np.linspace(-.735, .735, sg(41, 15)); G = [[(x * k, y - bow * abs(x / .735) ** 3 * (y < .75) + (.0 if y < .75 else -.16 * ycowl * (x / .735) ** 2), z - dip * abs(x / .735) ** 4 + zcowl * (y > .75)) for y, z in sec] for x in xs]; col_ = lambda a, b, k_, uv: loft(I, [r[a:b] for r in G], k_, uv, face=(0, 0, 1.6 if a < 5 else .8) if a < 3 else (0, -2, .8), ang=50); col_(0, 6, LEA, (HIDE, 0)); col_(5, 8, LEA, (HIDE, 0)); col_(7, 9, INL, INLU); col_(8, 11 if style == 1 else 14, LEA, (HIDE, 0)); col_(10, 14, LEA2 if style == 1 else LEA, (HIDE, 0)) if style == 1 else None; [bm_put(I, tube([tuple(V3(r[j]) + V3((0, -.002, o))) for r in G[::2]], .0018, 5, 1), STI) for j, o in ((6, -.004), (4, .002))]
    dyx = lambda x: -bow * abs(x / k / .735) ** 3; c = V3((X0, .455, .910)); H = []; pw, tw, th_ = ((.55, 1, 1), (.40, .98, .94), (.30, 1.0, .98))[style]      # hood over the dials
    for y, gx, gz in ((.62, .205, .060), (.50, .212, .072), (.425, .215, .078), (.420, .212, .075), (.425, .205, .068), (.50, .200, .062)): H.append([(c.x + gx * tw * math.copysign(abs(math.cos(t)) ** pw, math.cos(t)), y, c.z - .010 + (gz + .010) * th_ * abs(math.sin(t)) ** pw) for t in np.linspace(0, math.pi, sg(29, 11))])
    loft(I, H[:4], LEA, (HIDE, 0), face=(X0, .5, 3), ang=50); loft(I, H[3:], DARK, face=(X0, .4, .90)); loft(I, [[(X0 - .21, y, .894), (X0 + .21, y, .894)] for y in (.421, .52)], DARK, face=(X0, .4, 2)); loft(I, [[(X0 - .208, .460, z), (X0 + .208, .460, z)] for z in (.86 if style == 1 else .88, .968)], DARK, face=(X0, -2, .93)); loft(I, [[(X0 - .214, .4215, z), (X0 + .214, .4215, z)] for z in (.862, .8945)], LEA, (HIDE, 0), face=(X0, -2, .88)); loft(I, [[(X0 - .214, y, .862), (X0 + .214, y, .862)] for y in (.4215, .53)], LEA, (HIDE, 0), face=(X0, .4, -2))
    gauge = gauge or [(-.156, .030), (-.083, .034), (0, .043), (.083, .034), (.156, .030)]; PAR['gauge'] = [list(map(float, g)) for g in gauge]
    for gx, r in gauge: bm_put(I, lathe([(r + .0045, 0), (r + .0045, .008), (r + .001, .009), (r, .002)], 32, 'y', at=(X0 + gx, .4585, .938), mx=Matrix.Rotation(math.pi, 4, 'Z')), CHROME)
    PAR['dial'] = [X0, .4590, .938 + DZ, .40, .10, 0.]; nx, ny, nz_, nw, nh = nav; bm_put(I, box((nx, ny, nz_), (nw, .020, nh), .006, 2), TRIM); PAR['nav'] = [nx, ny - .011, nz_ + DZ, nw - .016, nh - .010]
    if nz_ + nh / 2 > .93: bm_put(I, box((nx, ny + .04, nz_ - .02), (nw * .5, .07, nh * .7), .010, 2), TRIM)      # a screen that stands on the shelf
    vx = (-.655 * k, .655 * k) + ((.215, .315) if nx + nw / 2 < .18 else ()); face_ = lambda x: .508 + dyx(x) - (.0 if style != 1 else -.012)
    for x in vx:
        if vents == 'round': bm_put(I, lathe([(.036, -.01), (.037, .012), (.031, .016), (.029, .004), (.012, .002), (.010, .010), (0, .011)], 28, 'y', at=(x, face_(x), .834), mx=Matrix.Rotation(math.pi, 4, 'Z')), ALU, (CAST, 0)); [bm_put(I, box((x, face_(x) - .008, .834 + .012 * j), (.054, .012, .002)), BLK) for j in (-1, 0, 1)]
        else: w_ = .086 if abs(x) < .4 else .074; bm_put(I, box((x, face_(x) + .002, .834), (w_ + .008, .022, .056), .005, 2), ALU if vents == 'chrome' else SATIN, (CAST, 0)); bm_put(I, box((x, face_(x) - .0085, .834), (w_, .004, .048), .001, 1), DARK); [bm_put(I, box((x, face_(x) - .010, .834 + .011 * j), (w_ - .004, .008, .002)), SATIN) for j in (-1.5, -.5, .5, 1.5)]
    lowy = {0: .528, 1: .520, 2: .492}[style]
    for x in (-.055, .03, .115): bm_put(I, lathe([(.021, 0), (.020, .018), (.017, .021), (0, .021)], 24, 'y', at=(x, lowy, .755), mx=Matrix.Rotation(math.pi, 4, 'Z')), ALU, (CAST, 0)); bm_put(I, box((x, lowy - .022, .768), (.002, .002, .010)), RED * [1, 1, 1, 0] + [0, 0, 0, .8])
    [bm_put(I, box((-.04 + .035 * i, lowy + .018, .700), (.026, .016, .014), .003, 1), SATIN) for i in range(5)]
    dy = lambda x, z: float(np.interp(z, [q[1] for q in sec[9:13]][::-1], [q[0] for q in sec[9:13]][::-1])) + dyx(x); bm_put(I, tube([(x, dy(x, z) - .0005, z) for x, z in dense([(.24, .775), (.62, .775), (.62, .655), (.24, .655), (.24, .775)], .04, False)], .0022, 5, 1), DARK); bm_put(I, box((.43, dy(.43, .752) - .006, .752), (.06, .012, .012), .003, 1), ALU, (CAST, 0))
    if style == 1: loft(I, [[(s * .150, .56, .70), (s * .150, .30, .42), (s * .115, .05, .385)] for s in (-1, 1)], TRIM, (LACQ, .1), face=(0, 0, 3)); [loft(I, [[(s * .150, .56, .70), (s * .150, .30, .42), (s * .115, .05, .385)], [(s * .150, .60, .40), (s * .150, .30, .30), (s * .118, .05, .30)]], LEA2, (HIDE, 0), face=(s * 3, .3, .4)) for s in (-1, 1)]
    ck = {0: (TRIM, (CARB, 0)), 1: (TRIM, (LACQ, .1)), 2: (INL, INLU)}[style]; bm_put(I, box((0, .10, .378), (.15, .62, .02), .008, 2), *ck)
    if style != 2 and not PAR.get('auto'): bm_put(I, lathe([(.045, 0), (.034, .02), (.018, .06), (.0, .06)], 20, at=(0, .27 if style != 1 else .20, .385)), LEA, (HIDE, 0)); gy = .27 if style != 1 else .20; bm_put(I, cyl((0, gy, .42), (0, gy - .008, .530), .0065, 10), STEEL); bm_put(I, lathe([(0, -.030), (.016, -.028), (.024, -.008), (.0255, .008), (.018, .024), (0, .028)], 24, at=(0, gy - .009, .548)), PAR.get('knob', LEA2), (HIDE, 0))
    else: bm_put(I, box((0, .22, .405), (.060, .090, .040), .010, 2), LEA, (HIDE, 0)); bm_put(I, box((0, .225, .450), (.034, .060, .060), .012, 3), ALU, (CAST, 0)); bm_put(I, lathe([(.028, 0), (.028, .016), (.024, .020), (0, .020)], 28, at=(0, .10, .386)), ALU, (CAST, 0))
    if style == 2 or PAR.get('auto'): bm_put(I, box((0, -.26, .455), (.17, .34, .13), .020, 3), LEA, (HIDE, 0))      # arm rest
    else: bm_put(I, tube([(.05, -.10, .40), (.05, .00, .425), (.05, .075, .440)], [.012, .010, .013], 10, 4), LEA, (HIDE, 0))
    [bm_put(I, lathe([(.040, 0), (.042, .006), (.036, .007), (.035, -.03), (0, -.03)], 24, at=(0, (-.19 if style != 2 and not PAR.get('auto') else .00) - .095 * j, .388)), SATIN) for j in (0, 1)]
    for x, w_, y, z in ((X0 + .10, .055, .70, .315), (X0 + .0, .075, .68, .335), (X0 - .10, .06, .68, .335)): bm_put(I, box((x, y, z), (w_, .010, .085 if w_ < .06 else .062), .004, 2, Matrix.Rotation(-.55, 4, 'X')), ALU, (DISC, .5)); bm_put(I, tube([(x, y + .01, z), (x, y + .06, z + .10), (x, y + .13, z + .22)], .008, 8, 4), BLK)
    a = V3((0, math.cos(WHT), math.sin(WHT))); wc = V3(WHC) - V3((0, 0, DZ)); bm_put(I, rod(wc + a * .055, wc + a * .42, [(.034, 0), (.046, .03), (.050, .30), (.040, 1)], 18), LEA, (HIDE, 0)); [bm_put(I, tube([wc + a * .085, wc + a * .080 + V3((s * .08, 0, .004)), wc + a * .066 + V3((s * .150, 0, .012))], [.007, .006, .009], 8, 4), TRIM) for s in (-1, 1)]
    zr = lambda x, y: TOP.tree.ray_cast(V3((max(2e-3, abs(x)), y, 3)), V3((0, 0, -1)))[0].z - DZ
    rz = zr(0, .235); mz = min(PAR.get('mz', 1.150), rz - .085); c = V3((0, .235, mz)); bm_put(I, tube([(0, .200, zr(0, .200) - .022), (0, .235, (rz + mz) / 2 + .02), (0, .243, mz + .015)], .007, 8, 4), TRIM); M = axes(c, (1, .08, 0), (0, -1, -.10)); G = [[(math.copysign(abs(math.cos(t)) ** .5, math.cos(t)) * w_, math.copysign(abs(math.sin(t)) ** .6, math.sin(t)) * h, z) for t in [TAU * j / 28 for j in range(28)]] for w_, h, z in ((.05, .012, -.026), (.112, .030, -.016), (.118, .034, 0), (.116, .032, .004))]; loft(I, G, TRIM, cyc=True, caps=(1, 0), mx=M, ang=60); bm = bmesh.new(); bm.faces.new([bm.verts.new((p[0], p[1], .003)) for p in G[3]]); bm_put('mirror', bm, MIRR, lambda P, N: np.stack([(13.01 + .98 * (.5 - .22 * P[:, 0] / .117)) / 16, .5 + .42 * (P[:, 2] - mz) / .034], 1), mx=M)
    PAR['mir'] = [0, .235, mz + DZ, .232, .064]; vy = PAR.get('visor', .01)
    for s in (-1, 1): a = math.atan((zr(s * .3, vy + .05) - zr(s * .3, vy - .05)) / .10); b = math.atan((zr(s * .4, vy) - zr(s * .2, vy)) / .2); bm_put(I, box((s * .30, vy, zr(s * .3, vy) - .040), (.27, .12, .009), .004, 2, Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(-b, 4, 'Y')), ROOF, (SUEDE, 0))
    bm_put(I, box((0, vy - .09, zr(0, vy - .09) - .034), (.10, .07, .012), .004, 1), col(.5, .5, .48, .4))
def wheels(spokes, rr=.262, w=(.122, .140), lip=.206, rim=None, barrel=None, disc_=(.120, .194), cal=None, cw=.052, hub=None, dish=.70, seg=60, lipk=(CAST, 0), slots=0, cap=None):
    """spokes(node, ox, kind): draws them; ox: how far out the rim's face is. rr: rim radius, lip: inner edge of the outer ring"""
    for n, w_ in (('wF', w[0]), ('wR', w[1])):
        tyre(n, RW, rr, w_); m = sg(seg, 14); ox = w_ * .96; BK = col(.10, .10, .104, .40, 1) if barrel is None else barrel; RM = col(.42, .42, .43, .24, 1) if rim is None else rim
        loft(n, spin_([(rr - .012, -w_ * .9), (rr - .030, -w_ * .7), (rr - .030, ox * .62), (lip, ox * dish)], m), BK, (CAST, 0), cyc=True, ang=30)
        loft(n, spin_([(rr - .010, ox - .012), (rr + .004, ox - .002), (rr - .002, ox + .003), (rr - .010, ox), (lip, ox * .93), (lip - .006, ox * .90), (lip - .006, ox * .60)], m), RM, lipk, cyc=True, face=(9, 0, 0), ang=30)
        spokes(n, ox)
        H = RM if hub is None else hub; bm_put(n, lathe([(.060, ox * .30), (.060, ox * .48), (.052, ox * .54), (.036, ox * .56), (.030, ox * .56 + .006), (0, ox * .56 + .008)], sg(36, 10), 'x'), H, (CAST, 0))
        if FINE: bm_put(n, lathe([(.029, ox * .56 + .006), (.028, ox * .56 + .011), (0, ox * .56 + .012)], 24, 'x'), BLK if cap is None else cap, (LACQ, 0)); [bolt(n, (ox * .54, .047 * math.sin(TAU * i / 5), .047 * math.cos(TAU * i / 5)), (1, 0, 0), .007, STEEL) for i in range(5)]; disc(n, *disc_, .0)
    if FINE:
        C = col(.03, .035, .045, .35) if cal is None else cal
        for s, q in ((1, 'R'), (-1, 'L')): caliper('cF' + q, disc_[1], 0, -1.35, C, s, cw); caliper('cR' + q, disc_[1] - .006, 0, 1.35, C, s, cw * .92)
def spoke(n, a, R, D, X, Hw, k, uv=(CAST, 0), face=None, thick=.026, bev=.006):      # one arm at angle a: radii R, offsets sideways D, places X outwards, half widths Hw. face: another colour for the front, turned bright
    t = V3((0, math.cos(a), -math.sin(a))); G = []; c = lambda r, d, x: V3((x, r * math.sin(a), r * math.cos(a))) + t * d
    for r, d, x, h in zip(R, D, X, Hw): p = c(r, d, x); G.append([tuple(p + t * h * u + V3((q, 0, 0))) for u, q in ((-1, -thick), (-.94, -bev), (-.72, 0), (.72, 0), (.94, -bev), (1, -thick))])
    loft(n, G, k, uv, cyc=True, caps=(1, 1), ang=36)
    if face is not None and FINE: loft(n, [[tuple(V3(p) + V3((.0008, 0, 0))) for p in g[2:4]] for g in G], face, uv, face=(9, 0, 0), ang=60)
def lugs(pts=0): pass
def kit_build(outside, wheel, extra=lambda P: None, **k):
    P = shell(PAINTED, FLAT, **k.get('shell', {})); outside(P) if FINE else None; T = greenhouse(**k.get('top', {})); extra(P)
    if FINE: door_parts(**k.get('door', {})); raised(lambda: (seats(**k.get('seats', {})), cabin(**k.get('cabin', {})), aft(**k['aft']) if 'aft' in k else None))
    if FINE: steering('steer', .178, k.get('rim', col(.022, .022, .024, .95)), k.get('spk', SATIN), STI, k.get('spokes', (math.pi, 0, math.pi * 1.5)))
    wheel(); a, h, _ = EXTRA['lamp']; EXTRA['lamp'] = [a, h, -frontat(a, h).y - .01]; a, h, _ = EXTRA['tail']; EXTRA['tail'] = [a, h, -BODY.tree.ray_cast(V3((a, -4, h)), V3((0, 1, 0)))[0].y + .01]; EXTRA['gauge'] = PAR.get('gauge', EXTRA.get('gauge')); return {'at': {'doorR': PIV, 'doorL': (-PIV[0], *PIV[1:]), 'glassR': PIV, 'glassL': (-PIV[0], *PIV[1:])}}
def seatmeta(): return {'seat': [-.36, .435 + DZ, .245], 'pull': [.72, .67 + DZ, -.20], 'open': 1.12, 'pedal': [.70, .27 + DZ], 'up': DZ}
def drv(eye=0., wh=-.36): g = globals(); g['EYE'] = (-.36, -.41, 1.078 + DZ + eye); g['WHC'] = (-.36, .115, .782 + DZ); g['WHT'] = wh; g['PIV'] = (.80, .598, .62 + DZ)
