"""The motorbikes, modelled in Blender: python tools/moto.py scrambler   (needs bpy, numpy, Pillow). Writes assets/<name>.gltf.json, <name>.webp, <name>_m.webp.
x right, y forward, z up, metres, origin on the ground between the wheels. No real brand, name or badge anywhere."""
import sys, time; T0 = time.time(); sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from shapes import *; import shapes
from mathutils.kdtree import KDTree
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); NAME = sys.argv[1]; Q = 1.; FINE = True
sg = lambda n, lo=5: max(lo, int(round(n * Q)))
# kinds of surface, told to the shader by uv.x: plain, cast metal, vinyl, rubber, pipe (v: how blue the heat has made it), drilled disc, lacquer, lamp, mesh
PLAIN, CAST, VINYL, RUBB, PIPE, DISC, LACQ, LAMP, MESH_ = [(i + .5) / 16 for i in range(9)]
CARB = 9.5 / 16      # woven carbon under lacquer
BLK, SATIN, CASTB, RUB, ALU, STEEL, CHR, GOLD, DARK = col(.012, .012, .013, .28), col(.016, .016, .017, .5), col(.030, .030, .032, .55), col(.013, .013, .013, .88), col(.56, .56, .57, .32, 1), col(.34, .34, .35, .38, 1), col(.72, .72, .73, .12, 1), col(.60, .36, .10, .28, 1), col(.007, .007, .008, .9)
AMBER, RED, WHITE = np.array([1, .62, .05, 1.]), np.array([1, .10, .05, 1.]), np.array([1, 1, 1, 1.])      # alpha 1: a lamp the game can switch on
V3 = Vector; MIR = Matrix.Scale(-1, 4, (1, 0, 0))
def p2(node, make, k, **kw):      # the same on both sides
    for s in (0, 1): bm_put(node, make(), k, mx=MIR if s else None, **kw)
def along(a, b, up=(1, 0, 0)):      # matrix with z from a to b
    a, b = V3(a), V3(b); z = (b - a).normalized(); x = V3(up); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); return Matrix.Translation(a) @ Matrix((x, y, z)).transposed().to_4x4()
def rod(a, b, prof, seg=16):      # turned part between two places; prof: radius, share of the way
    L = (V3(b) - V3(a)).length; return lathe([(r, t * L) for r, t in prof], sg(seg), mx=along(a, b))
def cyl(a, b, r, seg=14, c=.0): L = (V3(b) - V3(a)).length; return lathe([(r - c, 0), (r, c), (r, L - c), (r - c, L)] if c else [(r, 0), (r, L)], sg(seg), mx=along(a, b))
def ringx(prof, seg, x=0, y=0, z=0):      # closed profile (radius, x) turned round the axle
    R = [[(h + x, r * math.sin(TAU * j / seg) + y, r * math.cos(TAU * j / seg) + z) for j in range(seg)] for r, h in list(prof) + [prof[0]]]; return solid(grid(R))
def slab(P, x0, x1, b=.004, seg=1, ax='x'):      # flat shape in the side view with softened edges
    bm = bmesh.new(); vs = [bm.verts.new((x0, y, z)) for y, z in P]; f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(x1 - x0, 0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); solid(bm)
    if b: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .6 and abs(e.verts[0].co.x - e.verts[1].co.x) < 1e-6], offset=b, segments=seg, affect='EDGES', profile=.5)
    bm.verts.index_update(); return bm
def cover(P, x, d, s, rings=((1, 0), (1, .55), (.955, .86), (.86, 1), (.45, 1.04))):      # pillow-shaped cover on a side
    P = np.array(P); c = P.mean(0); R = [[(s * (x + d * h), *(c + (q - c) * k)) for q in P] for k, h in rings]; return solid(grid(R, caps=(0, 1)))
def bolt(node, p, n, r=.006, k=STEEL, h=.005):
    if FINE: bm_put(node, lathe([(r, 0), (r, h), (r * .8, h * 1.25), (r * .55, h * 1.25), (r * .5, h * .5), (0, h * .5)], 6, mx=along(p, V3(p) + V3(n))), k)
def sweep(rows, n, f):      # skin over stations
    return solid(grid([[f(r, TAU * j / n) for j in range(n)] for r in rows], caps=(1, 1)))
def oval(r, a): y, w, zc, zt, zb, nt, nb = r; c, s = math.cos(a), math.sin(a); e = nt if s >= 0 else nb; return (math.copysign(abs(c) ** (2 / e), c) * w, y, zc + (zt - zc if s >= 0 else zc - zb) * math.copysign(abs(s) ** (2 / e), s))
def rows_of(R, n): R = np.array(sorted(R)); f = [pchip(R[:, 0], R[:, k]) for k in range(1, 7)]; t = np.linspace(0, 1, n); y = R[0, 0] + (R[-1, 0] - R[0, 0]) * (t - .10 * np.sin(TAU * t) / TAU * 2); return [[q] + [float(g(q)) for g in f] for q in y], f

# ------------------------------------------------------------------ parts every bike has
def tyre(node, y, r, w, rim, blocks=0, sipes=0):
    """w: half width. The tread is an arc across; blocks: number round the wheel"""
    h = .009 if blocks else 0; R0 = r - h; W = w; C = R0 - W * .86; arc = lambda a, o=0: ((W + o) * math.sin(a), C + (W + o) * .86 * math.cos(a) + o * .14)      # across, radius
    prof = [(rim - .004, -W * .62), (rim + .010, -W * .70), (rim + .030, -W * .93), (C, -W)] + [arc(a)[::-1] for a in np.linspace(-1.35, 1.35, sg(13, 7))] + [(C, W), (rim + .030, W * .93), (rim + .010, W * .70), (rim - .004, W * .62)]
    n = sg(64, 24); R = [[(x, q * math.sin(TAU * j / n) + y, q * math.cos(TAU * j / n) + r) for j in range(n)] for q, x in prof]; bm_put(node, solid(grid(R)), RUB, uv=(RUBB, .2), ang=50)
    if FINE:
        for s in (-1, 1):      # raised line and letters' bed on the wall
            bm_put(node, ringx([(rim + .021, s * W * .84), (rim + .024, s * (W * .88 + .0015)), (rim + .027, s * W * .90)], 48, 0, y, r), RUB, uv=(RUBB, .2))
    if not blocks: return
    def block(t, dt, a0, a1, sk=0.):
        v = []
        for o, i in ((-.001, 0), (h, .0016)):
            for (a, b) in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                aa = (a1 if b else a0) + (-i if b else i) / W; tt = t + a * (dt - i / r) + (sk * (.5 if b else -.5)); x, q = arc(aa, o); v.append((x, q * math.sin(tt) + y, q * math.cos(tt) + r))
        bm = bmesh.new(); v = [bm.verts.new(p) for p in v]; [bm.faces.new([v[i] for i in f]) for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; return solid(bm)
    N = blocks if FINE else blocks // 2; st = TAU / N
    for i in range(N):
        t = i * st; k = 1
        for s in (-1, 1):
            a = lambda u, v_: (u, v_) if s > 0 else (-v_, -u)
            bm_put(node, block(t + (st / 2 if s > 0 else 0), st * .36, *a(.035, .40), .10 * s), RUB, uv=(RUBB, .9))
            bm_put(node, block(t + (0 if s > 0 else st / 2), st * .30, *a(.47, .84), .06 * s), RUB, uv=(RUBB, .9))
            bm_put(node, block(t + (st / 2 if s > 0 else 0), st * .34, *a(.93, 1.27)), RUB, uv=(RUBB, .9))
def rimx(node, y, r, rim, w, k, lip=None):
    P = [(rim + .006, -w), (rim + .006, -w + .006), (rim - .006, -w + .012), (rim - .016, -w * .45), (rim - .016, w * .45), (rim - .006, w - .012), (rim + .006, w - .006), (rim + .006, w), (rim - .004, w), (rim - .013, w - .010), (rim - .027, w * .45), (rim - .029, 0), (rim - .027, -w * .45), (rim - .013, -w + .010), (rim - .004, -w)]
    bm_put(node, ringx(P, sg(56, 20), 0, y, r), k, uv=(LACQ, 0), ang=45)
    if lip is not None and FINE:
        for s in (-1, 1): bm_put(node, ringx([(rim + .0065, s * w), (rim + .0065, s * (w + .0012)), (rim - .0045, s * (w + .0012)), (rim - .0045, s * w)], 56, 0, y, r), lip)
def spoke(node, y, r, r0, r1, a0, a1, x0, x1, w0, w1, t0, t1, k):      # cast spoke that bends from one angle to another
    R = []
    for i in range(sg(7, 3)):
        u = i / (sg(7, 3) - 1); q = r0 + (r1 - r0) * u; a = a0 + (a1 - a0) * u ** 1.3; x = x0 + (x1 - x0) * u; w = w0 + (w1 - w0) * math.sin(u * math.pi / 2) + .010 * max(0, u - .85) / .15; t = t0 + (t1 - t0) * u; e, n = V3((0, math.sin(a), math.cos(a))), V3((0, math.cos(a), -math.sin(a)))
        R.append([tuple(V3((x + X * t, y, r)) + e * q + n * (S * w)) for S, X in ((-1, -.55), (-.62, -1), (.62, -1), (1, -.55), (1, .55), (.62, 1), (-.62, 1), (-1, .55))])
    bm_put(node, solid(grid(R)), k, uv=(LACQ, 0), ang=50)
def disc(node, y, r, x, R1, R0, t, carrier, arms, k=ALU, bobbins=True):
    bm_put(node, ringx([(R0, x - t), (R1, x - t), (R1, x + t), (R0, x + t)], sg(60, 20), 0, y, r), col(.40, .40, .41, .30, 1), uv=(DISC, (R1 - R0) * 4))
    for i in range(arms):
        a = i * TAU / arms; e, n = V3((0, math.sin(a), math.cos(a))), V3((0, math.cos(a), -math.sin(a))); c = V3((x, y, r))
        if FINE: bm_put(node, solid(grid([[tuple(c + e * q + n * (S * w) + V3((X * t * .9, 0, 0))) for S, X in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, w in ((carrier, .016), (carrier + (R0 - carrier) * .5, .007), (R0 + .003, .010))])), k)
        if bobbins and FINE: bm_put(node, cyl(c + e * (R0 + .001) - V3((t * 1.6, 0, 0)), c + e * (R0 + .001) + V3((t * 1.6, 0, 0)), .0075, 10, .001), STEEL)
def helix(node, L, R, r, turns, k, z0=0.):
    n = sg(14, 6) * turns; bm_put(node, tube([(R * math.cos(TAU * i / sg(14, 6)), R * math.sin(TAU * i / sg(14, 6)), z0 - L * i / n) for i in range(n + 1)], r, sg(7, 4), 1), k, uv=(LACQ, 0))
def grips(node, a, b, s):      # rubber grip from a (inside) to b (bar end), with the weight at the end
    a, b = V3(a), V3(b); L = (b - a).length; pr = [(.0115, 0), (.0185, .012), (.0185, .03)]
    if FINE:
        for i in range(12): t = .06 + i * .072; pr += [(.0166, t), (.0174, t + .012), (.0174, t + .050), (.0166, t + .062)]
    pr += [(.0168, .93), (.0195, .95), (.0195, .985), (.013, 1)]; bm_put(node, rod(a, b, pr, 14), RUB, uv=(RUBB, .1)); d = (b - a).normalized(); bm_put(node, rod(b, b + d * .026, [(.013, 0), (.0165, .15), (.0165, .8), (.012, 1)], 14), SATIN)
def lever(node, p, s, k, L=.165):      # p: the clamp on the bar; lever in front of the grip
    p = V3(p); a = p + V3((s * .012, .036, -.004)); q = [a, a + V3((s * .045, .012, -.006)), a + V3((s * .10, .006, -.012)), a + V3((s * (L - .02), -.004, -.016)), a + V3((s * L, .003, -.017))]
    bm_put(node, tube(q, [.0075, .0065, .0055, .005, .0065], sg(8, 4), sg(4, 2)), k); bm_put(node, box(p + V3((0, .018, 0)), (.034, .036, .024), .005, 1), SATIN)
def mirror(node, base, head, s, rad=.052):      # round mirror on a stem
    base, head = V3(base), V3(head); m = base.lerp(head, .55) + V3((s * -.006, -.008, .012)); bm_put(node, tube([base, m, head + V3((0, .012, -.004))], .0055, sg(8, 4), sg(5, 2)), BLK); n = V3((-s * .10, -1, .06)).normalized(); M = along(head - n * .010, head + n)
    bm_put(node, lathe([(0, -.012), (rad * .55, -.009), (rad * .9, .001), (rad, .009), (rad, .0125), (rad - .003, .0135)], sg(28, 12), mx=M), BLK, uv=(LACQ, 0)); bm_put(node, lathe([(rad - .003, .0132), (0, .0136)], sg(28, 12), mx=M), col(.62, .66, .70, .03, 1))
def blinker(node, p, d, s, look=1):      # short stalk and a slim lamp; look: 1 shines forward, -1 backward
    p = V3(p); q = p + V3(d); bm_put(node, tube([p, p.lerp(q, .6), q], .0065, sg(7, 4), 2), RUB, uv=(RUBB, .1)); bm_put(node, egg([(q.y - .020, q.x + s * .012, q.z, .010, .008), (q.y - .012 * look, q.x + s * .014, q.z, .024, .015), (q.y + .010 * look, q.x + s * .014, q.z, .025, .016)], sg(12, 6)), BLK); bm_put(node, egg([(q.y + .0095 * look, q.x + s * .014, q.z, .0235, .0145), (q.y + .017 * look, q.x + s * .014, q.z, .017, .009)], sg(12, 6)), AMBER, uv=(LAMP, 0))
LINKS = []
def chain(node, F, rf, B, rb, x):      # F, B: middles (y, z) of the sprockets; writes the still chain and the path the game moves the links along
    F, B = V3((*F, 0)).to_2d(), V3((*B, 0)).to_2d(); d = F - B; L = d.length; al = math.atan2(d.y, d.x); be = math.asin((rb - rf) / L); up = al + math.pi / 2 - be; dn = al - math.pi / 2 + be; e = lambda c, r, a: (c.x + r * math.cos(a), c.y + r * math.sin(a))
    pts = [e(B, rb, up + (dn + TAU - up) * i / 20) for i in range(21)] + [e(F, rf, dn + (up - dn) * i / 10) for i in range(11)]; pts.append(pts[0]); P = np.array(pts); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = int(round(s[-1] / .0159 / 2)) * 2; n = n if FINE else 24; at = lambda u: V3((x, float(np.interp(u % s[-1], s, P[:, 0])), float(np.interp(u % s[-1], s, P[:, 1]))))
    LINKS[:] = [float(s[-1]), n, float(x), [[round(float(a), 4), round(float(-b), 4)] for b, a in P]]      # path as (height, back)
    for i in range(0 if FINE else n):      # near by, the game lays the links itself so that they run
        a, b = at(i / n * s[-1]), at((i + 1) / n * s[-1]); c = (a + b) / 2; t = (b - a).normalized(); M = Matrix.Translation(c) @ Matrix((V3((1, 0, 0)), t, V3((1, 0, 0)).cross(t))).transposed().to_4x4(); link(node, M, i % 2, (b - a).length)
def link(node, M, out, l):
    w = .0085 if out else .0062
    if not FINE: bm_put(node, box((0, 0, 0), (.014, l, .012)), col(.10, .09, .07, .45, 1), mx=M); return
    for s in (-1, 1): bm_put(node, box((s * w, 0, 0), (.0017, l * 1.55, .0125), .0022 if False else 0), col(.30, .27, .20, .35, 1), mx=M)
    bm_put(node, lathe([(.0050, -.0066), (.0050, .0066)], 6, 'x', at=(0, -l / 2, 0)), STEEL, mx=M)
def sprocket(node, y, z, r, x, teeth, k, holes=5):
    n = teeth * (4 if FINE else 1); R = []
    for h in (-.003, .003): R.append([(x + h, y + (r + (.0045 if j % 4 in (0, 1) else -.004) * FINE) * math.sin(TAU * j / n), z + (r + (.0045 if j % 4 in (0, 1) else -.004) * FINE) * math.cos(TAU * j / n)) for j in range(n)])
    i = [[(x + h, y + r * .66 * math.sin(TAU * j / n), z + r * .66 * math.cos(TAU * j / n)) for j in range(n)] for h in (-.003, .003)]; bm_put(node, solid(grid([i[0], R[0], R[1], i[1], i[0]])), k)
    for j in range(holes):
        a = j * TAU / holes; e, m = V3((0, math.sin(a), math.cos(a))), V3((0, math.cos(a), -math.sin(a))); c = V3((x, y, z)); bm_put(node, solid(grid([[tuple(c + e * q + m * (S * w) + V3((X * .003, 0, 0))) for S, X in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, w in ((r * .25, .015), (r * .70, .011))])), k)
rect_uv = lambda c, ex, ey, u, v, w, h: (lambda P, N: np.stack([(u + w * (.5 + (P - np.array(c)) @ np.array(ex))) / TW, (v + h * (.5 - (P - np.array(c)) @ np.array(ey))) / TH], 1))
def thick(G, t):      # an open skin made solid
    G = [[V3(p) for p in r] for r in G]; m = len(G[0]); N = [[None] * m for _ in G]
    for i in range(len(G)):
        for j in range(m): N[i][j] = ((G[min(i + 1, len(G) - 1)][j] - G[max(i - 1, 0)][j]).cross(G[i][min(j + 1, m - 1)] - G[i][max(j - 1, 0)])).normalized()
    return solid(grid([[tuple(p) for p in r] + [tuple(p - n * t) for p, n in list(zip(r, q))[::-1]] for r, q in zip(G, N)], caps=(1, 1)))
def ringm(prof, seg, M): bm = solid(grid([[(r * math.cos(TAU * j / seg), r * math.sin(TAU * j / seg), h) for j in range(seg)] for r, h in list(prof) + [prof[0]]])); bm.transform(M); return bm
def inward(bm, c):      # faces turned towards a place
    bm.normal_update(); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(V3(c) - f.calc_center_median()) < 0]); return bm
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def word(s, size, slant=.0, gap=0):      # letters as a grey picture
    f = ImageFont.truetype(FONT, size * 4); w = sum(f.getlength(c) + gap * 4 for c in s); im = Image.new('L', (int(w) + size * 2, size * 6)); d = ImageDraw.Draw(im); x = size
    for c in s: d.text((x, size * .5), c, font=f, fill=255); x += f.getlength(c) + gap * 4
    im = im.transform(im.size, Image.AFFINE, (1, slant, -slant * size * 3, 0, 1, 0), Image.BICUBIC); return im.crop(im.getbbox()).resize([max(1, q // 4) for q in im.crop(im.getbbox()).size], Image.LANCZOS)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'moto_' + NAME + '.py')).read())

# ------------------------------------------------------------------ build twice: in full, and a plain one for far away
paint(); META = build(); HI = {n: merge(L) for n, L in NODE.items()}; NODE.clear(); links = list(LINKS); [NODE.pop(k) for k in list(NODE)]; Q, FINE = .20, False; build(); at = META['at']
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
LO = []; ALL = sum(len(m[4]) for n, L in NODE.items() for m in L)
for n, L in NODE.items():
    m = merge([thin(q, int(len(q[4]) * (5200 if q[3][:, 3].max() > 0 else 16000) / ALL)) for q in L])
    if n in ('glass', 'link'): continue
    if n == 'shock':
        for s in (-1, 1)[:META['shockN']]: a, b = V3(META['shock'][0]), V3(META['shock'][1]); a.x *= s; b.x *= s; M = along(a, b) @ Matrix.Rotation(math.pi, 4, 'X'); T = np.array(M); LO.append([m[0] @ T[:3, :3].T + T[:3, 3], m[1] @ T[:3, :3].T, m[2], m[3].copy(), m[4]])
    else: LO.append(m)
MESH = {n: m for n, m in HI.items()}; MESH['lo'] = merge([[q.copy() for q in m] for m in LO]); u = MESH['lo'][2]; u[np.abs(u[:, 0] - DISC) < 1e-6, 0] = PLAIN
print('built', round(time.time() - T0, 1), {n: len(m[4]) for n, m in MESH.items()})
still = [m for n, m in HI.items() if n not in ('glass', 'link', 'shock')]; TR = tree(still)
for n, m in MESH.items():
    if n in ('glass', 'link'): continue
    P, N = m[0], m[1]
    if n == 'shock': k = .75 * np.ones(len(P))
    else:
        key = np.unique(np.round(np.concatenate([P * 700, N * 3], 1)).astype(int), axis=0, return_index=True, return_inverse=True); k = ao(tree(LO) if n == 'lo' else TR, P[key[1]], N[key[1]], .22, .0025)[key[2].reshape(-1)]
    k = .30 + .70 * np.clip(k, 0, 1); k = np.where(m[3][:, 3] > .99, 1, k); m[3][:, :3] *= np.sqrt(k)[:, None]
print('light', round(time.time() - T0, 1)); META['chain'] = links; META['shock'] = [[a[0], a[2], -a[1]] for a in META['shock']]; META.pop('at')
for n in list(MESH):      # every moving part turns about its own origin
    if n in at: MESH[n][0] = MESH[n][0] - np.array(at[n])
tot = write(os.path.join(OUT, NAME + '.gltf.json'), MESH, at, META); print('total', tot, os.path.getsize(os.path.join(OUT, NAME + '.gltf.json')), round(time.time() - T0, 1))
