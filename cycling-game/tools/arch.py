"""The marble arch of the square: two detail levels -> assets/arch.gltf.json. Front faces -y (south). Origin on the ground at the middle."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kitlib import *
import random; R = random.Random(4); reset(); M = 'marble'; surf('marble', (.60, .565, .50), .8); surf('marbled', (.40, .375, .33), .85); surf('panel', (.55, .515, .455), .8)
W2, D2, OP, SP, ZT = 9.4, 3.3, 4.6, 11.3, 17.5       # half width, half depth, half opening, spring line, underside of the frieze
def grid(P, m, flip=False, name='g'):        # P[i][j] -> smooth-less quads
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in P]
    for i in range(len(V) - 1):
        for j in range(len(V[0]) - 1): f = (V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]); bm.faces.new(f[::-1] if flip else f)
    bm.normal_update(); return from_bm(name, bm, m, False)
lin_ = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
def ring(prof, m, x0=-W2, x1=W2, y0=-D2, y1=D2, name='ring', n=1):       # moulding that runs round a rectangle, prof: (out, z)
    out = []
    for (ax, ay), (bx, by), (nx, ny) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
        tx, ty = (bx - ax), (by - ay); L = math.hypot(tx, ty); tx /= L; ty /= L; k = max(1, int(L / 1.2)) if n else 1; out.append(grid([[(ax + tx * (-o + (L + 2 * o) * i / k) + nx * o, ay + ty * (-o + (L + 2 * o) * i / k) + ny * o, z) for i in range(k + 1)] for o, z in prof], m))
    return out
def cap(x0, x1, y0, y1, z, m): return grid([[(x, y, z) for x in lin_(x0, x1, 8)] for y in lin_(y0, y1, 3)], m, True)
def body(det):
    o = []; q = 9 if det else 3
    for s in (-1, 1):                         # piers: four faces
        a, b = (OP, W2) if s > 0 else (-W2, -OP); zs = lin_(0, SP, 12 if det else 4)
        for y, f in ((-D2, False), (D2, True)): o.append(grid([[(x, y, z) for z in zs] for x in lin_(a, b, 7 if det else 2)], M, f))
        for x, f in ((s * OP, s < 0), (s * W2, s > 0)): o.append(grid([[(x, y, z) for z in zs] for y in lin_(-D2, D2, 6 if det else 2)], M, not f))
        o.append(grid([[(s * W2, y, z) for z in lin_(SP, ZT, 5)] for y in lin_(-D2, D2, 6 if det else 2)], M, s < 0))
        for y, f in ((-D2, False), (D2, True)): o.append(grid([[(x, y, z) for z in lin_(SP, ZT, 6 if det else 2)] for x in lin_(a, b, 7 if det else 2)], M, f))
        o += [r for r in ring([(.62, 0), (.62, 1.15), (.52, 1.3), (.36, 1.42), (.36, 3.05), (.44, 3.12), (.50, 3.34), (.34, 3.44), (.12, 3.62), (0, 3.7)], M, a, b)]        # stepped plinth
        o += ring([(0, SP - .75), (.06, SP - .72), (.08, SP - .42), (.22, SP - .34), (.28, SP - .16), (.36, SP - .12), (.36, SP), (.04, SP + .08)], M, a, b)               # band at the spring line
        if det:
            for y, sy in ((-D2, -1), (D2, 1)): o += [box((.10, .10, 6.1), (x, y + sy * .02, 7.1), M, .03, 1) for x in (a + .55, b - .55)] + [box((b - a - 1.0, .10, .10), ((a + b) / 2, y + sy * .02, z), M, .03, 1) for z in (4.05, 10.15)]
    A = 28 if det else 12; th = [math.pi * i / A for i in range(A + 1)]
    for y, f in ((-D2, True), (D2, False)): o.append(grid([[(OP * math.cos(t), y, SP + OP * math.sin(t) + (ZT - SP - OP * math.sin(t)) * j / 4) for j in range(5)] for t in th], M, f))
    ri = OP + (.26 if det else 0); o.append(grid([[(ri * math.cos(t), y, SP + ri * math.sin(t)) for y in lin_(-D2, D2, 10 if det else 2)] for t in th], 'marbled' if det else M, True))
    def arc(r0, r1, y0, y1, m):         # one stone hoop, four faces
        p = lambda r, t, y: (r * math.cos(t), y, SP + r * math.sin(t)); return [grid([[p(r0, t, y0), p(r0, t, y1)] for t in th], m, True), grid([[p(r0, t, y0), p(r1, t, y0)] for t in th], m, True), grid([[p(r0, t, y1), p(r1, t, y1)] for t in th], m, False), grid([[p(r1, t, y0), p(r1, t, y1)] for t in th], m, False)]
    if det:
        for i in range(7): y = -D2 + .02 + (2 * D2 - .04 - .30) * i / 6; o += arc(OP, OP + .3, y, y + .30, M)        # coffer ribs
        for i in range(1, 19): t = math.pi * i / 19; o.append(box((.30, 2 * D2, .30), ((OP + .15) * math.cos(t), 0, SP + (OP + .15) * math.sin(t)), M, 0, 1, Matrix.Rotation(math.pi / 2 - t, 3, 'Y')))
        for i in range(18):
            for j in range(6): t = math.pi * (i + .5) / 19 + math.pi / 38 * 1; t = math.pi * (i + 1.5) / 19 if i < 18 else t; o.append(lathe([(.17, 0), (.13, .06), (.05, .08), (0, .12)], M, ((OP + .27) * math.cos(t), -D2 + .32 + (j + .5) * (2 * D2 - .34) / 6 - .03, SP + (OP + .27) * math.sin(t)), (-math.cos(t), 0, -math.sin(t)), 7))
    for sy in (-1, 1):
        y = sy * D2
        for r0, r1, d in ((OP, OP + .34, .10), (OP + .34, OP + .62, .17), (OP + .62, OP + .80, .26)): o += arc(r0, r1, min(y, y + sy * d), max(y, y + sy * d), M)                                       # archivolt
        o.append(box((.95, .62, 1.95), (0, y + sy * .22, SP + OP + .82), M, .07, 2, None, (.72, 1)));
        if det: o += [lathe([(.0, -.1), (.30, .0), (.34, .22), (.20, .42), (.0, .50)], M, (0, y + sy * .62, SP + OP + .55), 'Z', 12), lathe([(0, 0), (.13, .05), (.14, .2), (0, .3)], M, (0, y + sy * .74, SP + OP + 1.02), 'Z', 8)] + [tube([(0, y + sy * .6, SP + OP + .8), (s * .45, y + sy * .62, SP + OP + 1.25), (s * .95, y + sy * .5, SP + OP + 1.05), (s * 1.12, y + sy * .42, SP + OP + .55)], .1, M, 6, 3, radii=[.10, .17, .15, .04]) for s in (-1, 1)]          # eagle on the keystone
    # entablature, attic
    o += ring([(0, ZT - .02), (.10, ZT), (.10, ZT + .28), (.16, ZT + .30), (.16, ZT + .58), (.26, ZT + .66), (.26, ZT + .78), (.08, ZT + .82), (.08, ZT + 1.85), (.20, ZT + 1.92), (.24, ZT + 2.05), (.40, ZT + 2.12), (.40, ZT + 2.36), (1.0, ZT + 2.42), (1.02, ZT + 2.62), (1.14, ZT + 2.72), (1.16, ZT + 2.86), (.30, ZT + 2.98), (.05, ZT + 3.0)], M)
    ZA = ZT + 3.0; o += ring([(.12, ZA), (.12, ZA + .4), (0, ZA + .5), (0, ZA + 2.5), (.10, ZA + 2.55), (.30, ZA + 2.72), (.42, ZA + 2.78), (.44, ZA + 2.98), (.1, ZA + 3.08), (.1, ZA + 3.3), (-.3, ZA + 3.3)], M); o.append(cap(-W2, W2, -D2, D2, ZA + 3.28, M))
    if det:
        for sy in (-1, 1):
            y = sy * (D2 + .08); n = 13
            for i in range(n): x = (i - (n - 1) / 2) * 1.4; o.append(lathe([(.40, 0), (.42, .07), (.33, .10), (.28, .04), (.16, .05), (.12, .11), (0, .13)], M, (x, y, ZT + 1.33), (0, sy, 0), 16)); o.append(box((.10, .10, .86), (x + .7, y + sy * .03, ZT + 1.33), M, .02, 1)) if i < n - 1 else 0
            for i in range(46): o.append(box((.21, .20, .20), (-W2 - .25 + i * (2 * W2 + .5) / 45, sy * (D2 + .46), ZT + 2.25), M, 0, 1))
            o.append(box((10.4, .10, 1.7), (0, sy * D2, ZA + 1.5), 'panel', .03, 1)); [o.append(box((8.6 - 1.7 * (k % 2), .02, .13), (0, sy * (D2 + .055), ZA + 2.02 - k * .34), 'marbled', 0, 1)) for k in range(4)]
            for x in (-8.4, -5.9, 5.9, 8.4): o.append(box((.55, .16, 2.0), (x, sy * D2, ZA + 1.5), M, .03, 1))
        for sx in (-1, 1):
            for i in range(17): o.append(box((.20, .21, .20), (sx * (W2 + .46), -D2 - .2 + i * (2 * D2 + .4) / 16, ZT + 2.25), M, 0, 1))
    return o
# ---- sculpture
b = open(SCRATCH + '/peds_raw.glb', 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; g = json.loads(b[20:20 + n]); bo = 28 + n
def rd(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; return np.frombuffer(b, t, a['count'] * k, bo + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
def human(i, tris):
    nd = [x for x in g['nodes'] if x['name'] == f'ped{i}'][0]; p = g['meshes'][nd['mesh']]['primitives'][0]; P = rd(p['attributes']['POSITION']); ix = rd(p['indices']).reshape(-1, 3); (Pu,), w = weld([P]); me = bpy.data.meshes.new('h'); me.from_pydata([(x, -z, y) for x, y, z in Pu.tolist()], [], w[ix].tolist()); me.shade_smooth(); ob = link('h', me, M); return dec(ob, tris)      # faces -y
def place(ob, M4): ob.data.transform(M4); ob.data.update(); return ob
def trophy(x, z, sy, k):          # armour, shields and standards
    y = sy * (D2 + .10); o = []
    for i, a in enumerate((-.72, -.42, -.16, .16, .42, .72)): L = 2.5 - abs(a) * .9; o.append(tube([(x + math.sin(a) * .3, y, z + 1.5), (x + math.sin(a) * L, y + sy * .05, z + 1.3 + math.cos(a) * L)], .05, M, 5, 1)); o.append(box((.34, .10, .62), (x + math.sin(a) * L * .86, y + sy * .06, z + 1.3 + math.cos(a) * L * .84), M, .05, 1, Matrix.Rotation(a, 3, 'Y')))
    h = human(1 if k else 4, 1700); place(h, Matrix.Translation((x, y + sy * .12, z)) @ Matrix.Rotation(0 if sy < 0 else math.pi, 4, 'Z') @ Matrix.Scale(1.62, 4)); o.append(h)
    for s in (-1, 1): o.append(lathe([(.62, 0), (.60, .10), (.42, .20), (.18, .24), (.14, .34), (0, .38)], M, (x + s * .95, y, z + .85), (s * .2, sy, .1), 16)); o.append(tube([(x + s * .3, y + sy * .2, z + 2.5), (x + s * .85, y + sy * .28, z + 2.05), (x + s * 1.35, y + sy * .12, z + 2.4)], .1, M, 6, 4, radii=[.05, .15, .05]))
    o.append(box((3.3, .55, .30), (x, sy * (D2 + .18), z - .12), M, .05, 2)); return o
def victory(s, sy):               # winged figure lying along the arch
    a = 1.02; r = OP + 1.75; cx, cz = s * r * math.cos(a), SP + r * math.sin(a) * .97; y = sy * (D2 + .10); o = []; h = human(3, 1500); t = -s * .72
    place(h, Matrix.Translation((cx, y + sy * .06, cz)) @ Matrix.Rotation(t, 4, 'Y') @ Matrix.Translation((0, 0, -1.4)) @ Matrix.Rotation(0 if sy < 0 else math.pi, 4, 'Z') @ Matrix.Diagonal((1.55, .9, 1.55, 1))); o.append(h); d = Vector((math.sin(t), 0, math.cos(t)))
    for w, (ang, L0) in enumerate(((1.15, 1.75), (1.75, 1.45))):
        for i in range(8): an = t + s * (ang + i * .13); L = L0 * (1 - .07 * i); p0 = Vector((cx, y, cz)) + d * .55; e = p0 + Vector((math.sin(an), 0, math.cos(an))) * L; o.append(tube([p0, p0.lerp(e, .5) + Vector((0, sy * .10, .06)), e], .1, M, 5, 2, radii=[.07, .14, .03]))
    p0 = Vector((cx, y + sy * .2, cz)) + d * .9; o.append(tube([p0, p0 + Vector((-s * .75, 0, .72))], .05, M, 6, 1, radii=[.03, .10])); return o
hi = body(1)
for sy in (-1, 1):
    for s in (-1, 1): hi += trophy(s * 7.0, SP + .34, sy, s > 0) + victory(s, sy)
G = GLB(); h = join(hi, 'arch'); sharp(h, 40); ao(h, 1.6, 40); G.node('arch', [prim(G, h, aok=.7)]); l = join(body(0), 'arch_lo'); ao(l, 1.6, 32); G.node('arch_lo', [prim(G, l, aok=.7)])
G.save(SCRATCH + '/arch.glb'); tojson(SCRATCH + '/arch.glb', 'arch')
