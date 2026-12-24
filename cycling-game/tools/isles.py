# The six islands as data: coast, ring roads, streets, blocks, building plots, bridges. Writes src/isles.js.
# The outlines come from design/islands/isl.json (pixels of the sketch): x = 2.6 px - 1298, y = 1841 - 2.6 py. Metres, x east, y north.
# python3 tools/isles.py [preview.png]      needs shapely, numpy (and pillow for the preview)
import json, math, os, random, sys
import shapely
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity as af
HERE = os.path.dirname(os.path.abspath(__file__)); random.seed(11); U = random.uniform
polys = lambda g: [] if g.is_empty else [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon']
big = lambda g: max(polys(g), key=lambda q: q.area)
rnd = lambda p: [[round(x, 1) + 0, round(y, 1) + 0] for x, y in p]
# ---------------------------------------------------------------- land
L = {}
for name, p in zip(['marina', 'park', 'port', 'city', 'beach', 'airport'], json.load(open(HERE + '/../design/islands/isl.json'))):
    q = Polygon([(2.6 * x - 1298, 1841 - 2.6 * y) for x, y in p]).buffer(0)
    if name == 'marina': q = unary_union([q, box(-268, -2090, -140, -2050), af.scale(Point(-190, -2060).buffer(1), 85, 62), LineString([(66, -2050), (62, -2125)]).buffer(28)])      # the sketch is cut off here
    if name == 'city': q = q.union(Polygon([(100, 80), (150, 60), (158, -60), (158, -190), (120, -262), (60, -300), (60, 60)]).buffer(8))        # room for the shore road beside the old street
    if name == 'port': q = q.union(box(400, -1700, 520, -1240)).difference(box(200, -1760, 400, -1180))                         # a straight quay for the ships
    L[name] = big(q.buffer(6).buffer(-12).buffer(6)).simplify(2.5)
ISLE = ['beach', 'airport', 'city', 'port', 'park', 'marina']
NEED = dict(beach=140, airport=130, city=150, port=150, park=110, marina=110); INSET = dict(beach=60, airport=42, city=42, port=42, park=36, marina=36)
ring = {k: big(big(L[k].buffer(-NEED[k] / 2)).buffer(NEED[k] / 2 - INSET[k])).simplify(1) for k in ISLE}
ring['city'] = big(ring['city'].union(box(0, -186, 115, 152.5)).difference(box(115, -186, 420, 152.5)))
ring['port'] = big(ring['port'].difference(box(300, -1720, 446, -1200)))
# ---------------------------------------------------------------- streets. A line: [vertical?, coordinate, half width, from, to]
COLS = [-555, -445, -335, -225, -115, 0, 115, 225, 335, 445]; CW = [8, 6.5, 6.5, 6.5, 6.5, 0, 6.5, 6.5, 6.5, 8]
ROWS = [-394, -290, -186, -46, 152.5, 306.5, 372, 541, 640, 745, 850, 955]; RH = [8, 5, 5, 5, 4.2, 4.2, 8, 6.5, 5, 5, 5, 8]
I = 1e4
LINES = {
 'city': [[1, x, w, -I, I] for x, w in zip(COLS, CW) if x] + [[1, 0, 6.5, -I, -186], [1, 0, 4.8, -46, 372], [1, 3, 11.5, 372, I]] + [[0, y, w, -I, I] for y, w in zip(ROWS, RH) if y != 372] + [[0, 372, 8, -115, 115]] + [[1, -660, 6, -I, I], [0, -495, 6, -I, I]],
 'beach': [[0, y, 6 if y == 620 else 5, -I, I] for y in (620, 745, 860, 975, 1090, 1205, 1320, 1440, 1550)] + [[1, x, 5, -I, I] for x in (-1000, -885, -770, -655, -540)],
 'airport': [[0, 1350, 6, -I, I]],
 'port': [[0, y, 6, -I, I] for y in (-394, -510, -630, -750, -870, -990, -1110, -1330)] + [[0, -1220, 6, 760, I], [0, -1440, 6, 760, I]] + [[1, 1180, 6, -I, -394], [1, 1065, 6, -1560, -394], [1, 950, 6, -1700, -394], [1, 845, 6, -1700, -394], [1, 740, 6, -1110, -394], [1, 625, 6, -1110, -394], [1, 520, 6, -1110, -394], [1, 770, 6.5, -I, -1110], [1, 1200, 6, -120, I]],
 'park': [[0, -1010, 5, -I, I], [0, -1230, 5, -I, I], [1, -745, 5, -I, I]],
 'marina': [[0, -1760, 5, -I, I], [0, -1900, 5, -I, I], [1, -120, 5, -I, I]] }
LINES['port'] = [l for l in LINES['port'] if not (l[0] == 0 and l[1] == -1330)]
# places that keep streets and houses away: name -> polygon
rc = lambda x, y, w, h: box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
PLOT = dict(market=rc(992, -353, 108, 70), stadium=rc(1143, -262, 186, 206), yard=box(400, -1700, 763, -1116), wheel=Point(-598, -1292).buffer(44), lake=af.scale(Point(-850, -1120).buffer(1), 58, 44), field=box(250, 1356, 900, 1700))
W_RING = 6.5
BR = [  # name, island a, point on its ring, island b, point on its ring, half width, style
 ['sunehri', 'beach', (-700, 745), 'city', (-400, 745), 7.6, 'way'], ['udaan', 'city', (445, 990), 'airport', (445, 1300), 7.6, 'blue'], ['jyoti', 'city', (20, -394), 'port', (870, -394), 8.6, 'jyoti'],
 ['rangoli', 'city', (-632, -560), 'park', (-640, -830), 7.6, 'way'], ['motia', 'park', (-560, -1395), 'marina', (-215, -1640), 7.6, 'way'], ['nilam', 'marina', (60, -1760), 'port', (450, -1735), 7.6, 'way']]
NODES, EDGES = [], []      # node: x, y, a (half width of the north-south street), b, old (i, j) or -1, ring?, signal?
def node(x, y, a, b, old=None, ringn=0): NODES.append([x, y, a, b, old, ringn, 0]); return len(NODES) - 1
JR = [(y, h) for y, h in zip(ROWS, RH) if y != 372]; mid = lambda y: (-6.5, 6.5) if y < -186 else (-4.8, 4.8) if y < 364 else (-8.5, 14.5)
cells = {}
for i in range(9):
    for j in range(len(JR) - 1):
        y0, y1 = JR[j][0] + JR[j][1], JR[j + 1][0] - JR[j + 1][1]; cy = (y0 + y1) / 2; cells[i, j] = [mid(cy)[1] if i == 5 else COLS[i] + CW[i], y0, mid(cy)[0] if i == 4 else COLS[i + 1] - CW[i + 1], y1]
RINGP = {}
def network(k):
    R = ring[k]; ext = LineString(R.exterior.coords); Ln = ext.length; lines = LINES[k]; V = [l for l in lines if l[0]]; H = [l for l in lines if not l[0]]; ev = []      # events on the ring: (position, x, y, a, b, key)
    cross = lambda v, h: h[3] - 1 <= v[1] <= h[4] + 1 and v[3] - 1 <= h[1] <= v[4] + 1; snapped = []
    for v in V:
        for h in H:
            p = Point(v[1], h[1])
            if cross(v, h) and ext.distance(p) < 25: snapped.append((ext.project(p), v[1], h[1], v[2], h[2], (id(v), id(h))))
    for f in BR:
        for isl, pt in ((f[1], f[2]), (f[3], f[4])):
            if isl != k: continue
            A, B = f[2], f[4]; flat = A[0] == B[0] or A[1] == B[1]; q0 = ext.interpolate(ext.project(Point(pt)))
            if flat:
                g = ext.intersection(LineString([(A[0], -3000), (A[0], 3000)] if A[0] == B[0] else [(-3000, A[1]), (3000, A[1])])); o = B if pt == A else A; q0 = min([q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Point'], key=lambda q: math.dist((q.x, q.y), o))
            s = ext.project(q0); near = [q for q in snapped if math.dist((q[1], q[2]), (q0.x, q0.y)) < (26 if flat else 34) and (not flat or abs(q[1 if A[0] == B[0] else 2] - A[0 if A[0] == B[0] else 1]) < .1)]; near.sort(key=lambda q: math.dist((q[1], q[2]), (q0.x, q0.y)))
            if near: f.append((k, near[0][1], near[0][2]))
            else: snapped.append((s, A[0] if flat and A[0] == B[0] else q0.x, A[1] if flat and A[1] == B[1] else q0.y, 6.5, 6.5, ('b', f[0]))); f.append((k, q0.x, q0.y))
    ev = list(snapped); arc = lambda a, b: abs((a - b + Ln / 2) % Ln - Ln / 2)
    for l in lines:
        ln = LineString([(l[1], max(l[3], -3000)), (l[1], min(l[4], 3000))] if l[0] else [(max(l[3], -3000), l[1]), (min(l[4], 3000), l[1])]); g = ext.intersection(ln)
        for q in ([g] if g.geom_type == 'Point' else getattr(g, 'geoms', [])):
            q = q if q.geom_type == 'Point' else q.interpolate(.5, normalized=True); s = ext.project(q)
            if any((id(l) in e[5] and math.dist((e[1], e[2]), (q.x, q.y)) < 60) or math.dist((e[1], e[2]), (q.x, q.y)) < 20 for e in snapped): continue
            ev.append((s, q.x, q.y, l[2] if l[0] else W_RING, W_RING if l[0] else l[2], (id(l),)))
    ev.sort(); path = []
    for i, e in enumerate(ev):                      # the curve between two junctions: a few points in between
        n = ev[(i + 1) % len(ev)]; s0, s1 = e[0], n[0] + (Ln if i == len(ev) - 1 else 0); m = max(2, int((s1 - s0) / 4)); pts = [(e[1], e[2])] + [ext.interpolate((s0 + (s1 - s0) * t / m) % Ln).coords[0] for t in range(1, m)] + [(n[1], n[2])]
        r0, r1 = (16 + 2.6 * ext.distance(Point(p)) for p in (pts[0], pts[-1])); pts = [pts[0]] + [p for p in pts[1:-1] if math.dist(p, pts[0]) > r0 and math.dist(p, pts[-1]) > r1] + [pts[-1]]; c = list(LineString(pts).simplify(1.6).coords)
        out = [c[0]]
        for p in c[1:-1]:
            if math.dist(p, out[-1]) > 17 and math.dist(p, c[-1]) > 17: out.append(p)
        path.append((e, out[1:]))
    ids = []; key = {}
    for e, inner in path:
        n = node(e[1], e[2], e[3], e[4], None, 1); key[round(e[1], 2), round(e[2], 2)] = n; ids.append(n)
        for p in inner: ids.append(node(p[0], p[1], 5, 5, None, 2))
    RP = Polygon([NODES[n][:2] for n in ids]); RINGP[k] = RP; assert RP.is_valid, k
    pair = set()
    for a, b in zip(ids, ids[1:] + ids[:1]):
        A, B = NODES[a], NODES[b]; v = 1 if abs(A[0] - B[0]) < .05 else 0 if abs(A[1] - B[1]) < .05 else 2; EDGES.append([a, b, W_RING, v, k, 1]); pair |= {(a, b), (b, a)}
    # junctions inside, and the streets between all of them
    inn = RP.buffer(-3)
    for v in V:
        for h in H:
            q = (round(v[1], 2), round(h[1], 2))
            if cross(v, h) and q not in key and inn.contains(Point(v[1], h[1])) and not any(p.buffer(2).contains(Point(v[1], h[1])) for p in PLOT.values()): key[q] = node(v[1], h[1], v[2], h[2])
    on = {}
    for (x, y), n in key.items():
        for l in lines:
            if abs((x if l[0] else y) - l[1]) < .05 and l[3] - 1 <= (y if l[0] else x) <= l[4] + 1: on.setdefault(id(l), []).append((y if l[0] else x, n))
    block = unary_union([p.buffer(-2) for p in PLOT.values()])
    for l in lines:
        q = sorted(on.get(id(l), []))
        for (s0, a), (s1, b) in zip(q, q[1:]):
            A, B = NODES[a], NODES[b]; seg = LineString([A[:2], B[:2]])
            if (a, b) in pair or not RP.buffer(1).contains(seg) or seg.intersects(block) or s1 - s0 < 18: continue
            m = seg.interpolate(.5, normalized=True)
            if RP.exterior.distance(m) < 12 and NODES[a][5] and NODES[b][5]: continue
            EDGES.append([a, b, l[2], l[0], k, 0]); pair |= {(a, b), (b, a)}
for k in ISLE: network(k)
for k in ISLE:             # sharp bends of the shore road
    r = [e for e in EDGES if e[4] == k and e[5] == 1]; 
    for a, b in zip(r, r[1:] + r[:1]):
        A, B, C = NODES[a[0]], NODES[a[1]], NODES[b[1]]; t = math.degrees(abs(math.remainder(math.atan2(C[1] - B[1], C[0] - B[0]) - math.atan2(B[1] - A[1], B[0] - A[0]), math.tau)))
        if t > 75: print('bend', k, [round(v) for v in B[:2]], round(t))
        if math.dist(A[:2], B[:2]) < 15: print('short', k, [round(v) for v in A[:2]], round(math.dist(A[:2], B[:2]), 1))
# the old street (x = 0) runs into the avenue (x = 3) in one junction
o0, o3 = (next(i for i, n in enumerate(NODES) if abs(n[0] - x) < .1 and abs(n[1] - 372) < .1) for x in (0, 3))
for e in EDGES: e[0] = o3 if e[0] == o0 else e[0]; e[1] = o3 if e[1] == o0 else e[1]
EDGES = [e for e in EDGES if e[0] != e[1]]; NODES[o0] = None; new = {}; 
for i, n in enumerate(NODES):
    if n: new[i] = len(new)
NODES = [n for n in NODES if n]
for e in EDGES: e[0], e[1] = new[e[0]], new[e[1]]
for n in NODES:            # which of them the old plan already has
    for i, x in enumerate(COLS):
        for j, y in enumerate(ROWS):
            nx = 3 if i == 5 and y >= 364 else x
            if abs(n[0] - nx) < .1 and abs(n[1] - y) < .1 and (j != 6 or 4 <= i <= 6): n[4] = [i, j]
deg = {}
for e in EDGES: deg.setdefault(e[0], []).append(e); deg.setdefault(e[1], []).append(e)
for i, n in enumerate(NODES):
    E = deg.get(i, [])
    if n[4] is None and not n[5] and len(E) >= 4: n[6] = 1
# ---------------------------------------------------------------- blocks: what the streets leave over
road = {}
for k in ISLE:
    r = [LineString([NODES[e[0]][:2], NODES[e[1]][:2]]).buffer(e[2], cap_style='flat') for e in EDGES if e[4] == k] + [Point(n[:2]).buffer(W_RING, 6) for i, n in enumerate(NODES) if n[5] and any(e[4] == k for e in deg.get(i, []))]; road[k] = unary_union(r)
DECK = []; corr = []
for f in BR:
    pa, pb = f[7][1:], f[8][1:]; l = math.dist(pa, pb); u = ((pb[0] - pa[0]) / l, (pb[1] - pa[1]) / l); off = W_RING + 1.5; p0 = (pa[0] + u[0] * off, pa[1] + u[1] * off); p1 = (pb[0] - u[0] * off, pb[1] - u[1] * off); DECK.append([f[0], *rnd([p0, p1]), f[5], f[6], f[1], f[3]]); corr.append(LineString([pa, pb]).buffer(f[5] + .15, cap_style='flat'))
    near = lambda p: min(range(len(NODES)), key=lambda i: math.dist(NODES[i][:2], p)); a, b = near(pa), near(pb); assert math.dist(NODES[a][:2], pa) < 1 and math.dist(NODES[b][:2], pb) < 1; v = 1 if abs(u[0]) < 1e-3 else 0 if abs(u[1]) < 1e-3 else 2; EDGES.append([a, b, 6.5, v, '', 2 + len(DECK) - 1]); print(f[0], 'deck', round(math.dist(p0, p1)), 'water', round(LineString([pa, pb]).difference(unary_union(list(L.values()))).length))
corr_u = unary_union(corr)
inner_city = RINGP['city'].buffer(-W_RING + .3); KEEP = {c: r for c, r in cells.items() if inner_city.contains(box(*r))}; CUT = [r for c, r in cells.items() if c not in KEEP]; kept = unary_union([box(r[0] - 9, r[1] - 9, r[2] + 9, r[3] + 9) for r in KEEP.values()] + [box(-108.5, -181, 108.5, 535)])
assert all((i, j) in KEEP for i in (4, 5) for j in range(2, 7)), 'the old street must stay whole'
def convex(P):      # convex pieces: triangles, merged while the outline stays convex. Returns [points, which edges are real outline]
    P = Polygon(rnd(P.exterior.coords), [rnd(h.coords) for h in P.interiors]).buffer(0); out = []
    for Q in polys(P):
        rim = set(); 
        for r in [Q.exterior, *Q.interiors]:
            c = rnd(r.coords)
            for a, b in zip(c, c[1:]): rim.add((tuple(a), tuple(b))); rim.add((tuple(b), tuple(a)))
        T = []
        for t in shapely.constrained_delaunay_triangles(Q).geoms:
            c = [tuple(p) for p in rnd(t.exterior.coords)[:-1]]; A = sum(c[i][0] * c[(i + 1) % 3][1] - c[(i + 1) % 3][0] * c[i][1] for i in range(3))
            if abs(A) < .02: continue
            T.append(c if A > 0 else c[::-1])
        alive = dict(enumerate(T)); own = {}
        for i, t in alive.items():
            for a, b in zip(t, t[1:] + t[:1]): own[a, b] = i
        ok = lambda c: all((c[(i + 1) % len(c)][0] - c[i][0]) * (c[(i + 2) % len(c)][1] - c[(i + 1) % len(c)][1]) - (c[(i + 1) % len(c)][1] - c[i][1]) * (c[(i + 2) % len(c)][0] - c[(i + 1) % len(c)][0]) > -1e-6 for i in range(len(c)))
        for a, b in sorted(list(own), key=lambda e: -math.dist(*e)):
            i, j = own.get((a, b)), own.get((b, a))
            if i is None or j is None or i == j or len(alive[i]) + len(alive[j]) > 16: continue
            p, q = alive[i], alive[j]; x, y = p.index(a), q.index(b); m = p[x + 1:] + p[:x + 1]; n = q[y + 1:] + q[:y + 1]        # m: b..a, n: a..b
            c = m + n[1:-1]
            if len(set(c)) != len(c) or not ok(c): continue
            alive[i] = c; del alive[j]
            for e in zip(c, c[1:] + c[:1]): own[e] = i
            own.pop((a, b), None); own.pop((b, a), None)
        for c in alive.values():
            if Polygon(c).area > .3: out.append([[list(p) for p in c], [1 if e in rim else 0 for e in zip(c, c[1:] + c[:1])]])
    return out
soft = lambda g, r=3: g.buffer(-r).buffer(r, 2)
SLABS, BLOCKS, LOTS, TREES, SHORE = [], [], [], [], []
def put_slab(k, g, sea=0):
    for c, e in convex(g): SLABS.append([ISLE.index(k), c, e, sea])
PARKS = []
def zone(k, B):
    c = B.representative_point(); x, y = c.x, c.y
    if k == 'city': return 'park' if random.random() < .10 else 'city' if y < -290 or abs(x) > 330 else 'mid'
    if k == 'port': return 'biz' if -1110 < y < -510 else 'town' if y >= -510 else 'shed' if x > 763 and y < -1110 else 'yard'
    return k
CELL = dict(city=(23, 21), mid=(30, 30), biz=(34, 34), town=(24, 22), shed=(62, 46), beach=(25, 25), marina=(26, 24), park=(60, 60), airport=(60, 60)); GAP = dict(city=.8, mid=2, biz=3.2, town=.8, shed=5, beach=5, marina=4)
taken = unary_union([p.buffer(3) for k, p in PLOT.items()])
RES = [box(-206, -548, -170, -516)]      # the roof terrace stands here
for k in ISLE:
    hole = [kept] if k == 'city' else []; g = RINGP[k].difference(unary_union([road[k], corr_u, *hole])).buffer(-.05)
    for B in polys(soft(g)):
        if B.area < 60: continue
        if k == 'airport' and B.area > 2e4: B = soft(B.intersection(box(200, 1100, 950, 1405)).difference(box(0, 1405, 2000, 3000)))            # the airfield itself stays flat
        for B in polys(B):
            put_slab(k, B); z = zone(k, B); lp = polys(B.buffer(-2.75).simplify(.5)); lp = rnd(max(lp, key=lambda q: q.area).exterior.coords[:-1]) if lp else None; bi = len(BLOCKS); BLOCKS.append([ISLE.index(k), z, rnd(B.simplify(.3).exterior.coords[:-1]), lp if B.area > 700 else None])
            if z in ('beach', 'marina', 'airport') and B.area > 300: PARKS.append([ISLE.index(k), [q for G in polys(soft(B.buffer(-5).difference(unary_union([taken, *[box(x - 24, y - 24, x + 24, y + 24) for x, y in [(-975, 639), (-746, 978), (640, 1330), (-138, -1699)]], corr_u.buffer(4), *([box(0, 1346, 2000, 1500)] if k == 'airport' else [])])), 2).simplify(.4)) if G.area > 40 for q in convex(G)]])
            if z in ('yard', 'airport') : continue
            inn = B.buffer(-4).difference(taken); x0, y0, x1, y1 = inn.bounds if not inn.is_empty else (0, 0, 0, 0)
            if inn.is_empty: continue
            if z == 'park':
                for _ in range(int(B.area / (170 if k == 'park' else 90))):
                    p = Point(U(x0, x1), U(y0, y1))
                    if inn.contains(p): TREES.append([p.x, p.y, U(.85, 1.35), 0])
                PARKS.append([ISLE.index(k), convex(B.buffer(-5).simplify(.4)) if B.area > 300 else []]); continue
            cw, ch = CELL[z]; nx, ny = max(1, round((x1 - x0) / cw)), max(1, round((y1 - y0) / ch)); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; gp = GAP[z]
            for i in range(nx):
                for j in range(ny):
                    X, Y = x0 + i * dx, y0 + j * dy; todo = [(X, Y, X + dx, Y + dy, 0)]
                    while todo:
                        a, b, c, d, lv = todo.pop(); q = box(a + gp / 2, b + gp / 2, c - gp / 2, d - gp / 2)
                        if any(q.intersects(r) for r in RES): 
                            continue
                        if inn.contains(q) and q.bounds[2] - q.bounds[0] > 6.5 and q.bounds[3] - q.bounds[1] > 6.5: LOTS.append([ISLE.index(k), z, *[round(v, 2) for v in q.bounds], lv]); continue
                        if lv < 1 and z != 'shed' and inn.intersects(q): mx, my = (a + c) / 2, (b + d) / 2; todo += [(a, b, mx, my, lv + 1), (mx, b, c, my, lv + 1), (a, my, mx, d, lv + 1), (mx, my, c, d, lv + 1)]; continue
                        p = Point((a + c) / 2, (b + d) / 2)
                        if inn.contains(p.buffer(2.2)): TREES.append([p.x, p.y, U(.8, 1.2), 0])
AIR = [ISLE.index('airport'), [q for G in polys(RINGP['airport'].buffer(-W_RING - 3).difference(unary_union([LineString([(300, 1567.7), (830, 1432.3)]).buffer(40, cap_style='square'), box(0, 0, 2000, 1450)])).buffer(-1).buffer(1).simplify(.6)) for q in convex(G)], 1]; PARKS.append(AIR)
# the shore: pavement between the shore road and the sea
SANDW = 42
OPEN = [(586, 494), (487, -950), (156, -1528), (140, -1554), (-188, -550), (-598, -1292)]      # heliport, viewing tower, lighthouse, terrace, wheel: paved around
for k in ISLE:
    out = L[k] if k != 'beach' else L[k].buffer(-SANDW); g = out.difference(unary_union([RINGP[k].buffer(W_RING, 4, join_style='mitre'), corr_u])); gaps = []
    for B in polys(soft(g, 1.2)):
        if B.area > 30: put_slab(k, B, 1)
    keep_ = unary_union([RINGP[k].buffer(W_RING + 4.5, 4, join_style='mitre'), corr_u.buffer(5), taken, *([PLOT['yard'].buffer(30)] if k == 'port' else []), *[Point(p).buffer(26) for p in OPEN]])
    if k != 'beach': PARKS.append([ISLE.index(k), [q for G in polys(soft(L[k].buffer(-12.5).difference(keep_), 2).simplify(.4)) if G.area > 60 for q in convex(G)]])      # grass between the road and the walk by the water
    line = LineString((L[k] if k != 'beach' else L[k].buffer(-SANDW - 4)).buffer(-(9 if k != 'beach' else 0)).exterior.coords) if k != 'port' else LineString(L[k].buffer(-9).exterior.coords); n = int(line.length / 21)
    for i in range(n):
        p = line.interpolate((i + .5) * line.length / n); q = line.interpolate(((i + .5) * line.length / n + 1) % line.length); yaw = math.atan2(q.y - p.y, q.x - p.x)
        if corr_u.buffer(5).contains(p) or RINGP[k].buffer(W_RING + 2).contains(p) or (k == 'port' and PLOT['yard'].buffer(20).contains(p)): continue
        SHORE.append([ISLE.index(k), round(p.x, 1), round(p.y, 1), round(yaw, 3)])
# coast with the openings where bridges leave: [points, open edge?]
COAST = []
for k in ISLE:
    P = L[k]; c = list(P.exterior.coords)[:-1]; c = c if P.exterior.is_ccw else c[::-1]; e = LineString(c + c[:1]); cuts = []
    for q in corr:
        g = e.intersection(q); 
        for s in ([g] if g.geom_type == 'LineString' else getattr(g, 'geoms', [])):
            if s.geom_type == 'LineString' and s.length > 1: cuts += [s.coords[0], s.coords[-1]]
    pts = sorted([(e.project(Point(p)), p) for p in c + cuts]); pts = [p for i, p in enumerate(pts) if i == 0 or p[0] - pts[i - 1][0] > .05]; ring_ = [list(p[1]) for p in pts]; op = []
    for a, b in zip(ring_, ring_[1:] + ring_[:1]): op.append(1 if corr_u.buffer(.3).contains(LineString([a, b])) else 0)
    COAST.append([rnd(ring_), op])
sl = unary_union([Polygon(q[1]) for q in SLABS]).buffer(.02)
for r in RES: print('reserved on pavement', sl.contains(r))
# ---------------------------------------------------------------- write
used = {e[0] for e in EDGES} | {e[1] for e in EDGES}; assert len(used) == len(NODES) or print('unused nodes', len(NODES) - len(used))
adj = {}
for e in EDGES: adj.setdefault(e[0], set()).add(e[1]); adj.setdefault(e[1], set()).add(e[0])
seen, st = {next(iter(used))}, [next(iter(used))]
while st:
    for j in adj[st.pop()]:
        if j not in seen: seen.add(j); st.append(j)
J = lambda v: json.dumps(v, separators=(',', ':'))
N2 = [[round(n[0], 2), round(n[1], 2), n[2], n[3], n[4] or 0, n[5], n[6]] for n in NODES]; E2 = [[e[0], e[1], e[2], e[3], e[5]] for e in EDGES]
def firm(l):      # behind the sand; where the beach bends sharply the shore road keeps its ground
    r = unary_union([LineString([N2[e[0]][:2], N2[e[1]][:2]]).buffer(e[2] + 2.6) for e in E2 if e[4] == 1 and l.contains(Point(N2[e[0]][:2]))])
    g = big(l.buffer(-SANDW - .6)).union(r); return Polygon(big(g).exterior).simplify(.3)
open(HERE + '/../src/isles.js', 'w').write('// The six islands as data, written by tools/isles.py from the outlines in design/islands. Do not edit by hand. Metres, x east, y north.\n// NODES: x, y, half width of the north-south street, of the east-west street, [i, j] of the old plan or 0, 1 on the shore road (2: only a bend), traffic light\n// DRY: the part of each island that is flat ground (all of it, but not the sand of the beach)\n// EDGES: from, to, half width, 1 north-south 0 east-west 2 slanting, 1 shore road (2 + n: bridge n)\n' + ''.join(f'export const {n} = {J(v)};\n' for n, v in [('NAMES', ISLE), ('COAST', COAST), ('DRY', [rnd((L[k] if k != 'beach' else firm(L[k])).exterior.coords[:-1]) for k in ISLE]), ('NODES', N2), ('EDGES', E2), ('DECKS', DECK), ('CUT', [[round(v, 2) for v in r] for r in CUT]), ('SLABS', SLABS), ('BLOCKS', BLOCKS), ('LOTS', LOTS), ('LAWNS', PARKS), ('TREES', [[round(v, 2) for v in t] for t in TREES]), ('SHORE', SHORE)]))
print({k: round(L[k].area / 1e6, 2) for k in ISLE}, 'nodes', len(NODES), 'reached', len(seen), 'edges', len(EDGES), 'slabs', len(SLABS), 'blocks', len(BLOCKS), 'lots', len(LOTS), 'trees', len(TREES), 'cut', len(CUT), 'kept', len(KEEP), 'bytes', os.path.getsize(HERE + '/../src/isles.js'))
if len(sys.argv) > 1:
    from PIL import Image, ImageDraw
    K = .6; X = lambda x: (x + 1300) * K; Y = lambda y: (1750 - y) * K; im = Image.new('RGB', (int(2700 * K), int(3950 * K)), (45, 100, 140)); d = ImageDraw.Draw(im); P = lambda pts, f, o=None: d.polygon([(X(x), Y(y)) for x, y in pts], fill=f, outline=o)
    for k in ISLE: P(L[k].exterior.coords, (225, 205, 150) if k == 'beach' else (70, 70, 74))
    for s in SLABS: P(s[1], (180, 178, 170) if not s[3] else (160, 185, 150), None)
    for r in KEEP.values(): P(box(*r).exterior.coords, (200, 190, 200))
    P(box(-108.5, -181, 108.5, 535).exterior.coords, (210, 190, 190))
    for l in LOTS: P(box(*l[2:6]).exterior.coords, {'biz': (90, 110, 170), 'shed': (150, 150, 160), 'mid': (120, 110, 150)}.get(l[1], (190, 110, 80)))
    for t in TREES: d.ellipse([X(t[0]) - 1, Y(t[1]) - 1, X(t[0]) + 1, Y(t[1]) + 1], fill=(40, 120, 40))
    for e in EDGES: a, b = NODES[e[0]], NODES[e[1]]; d.line([X(a[0]), Y(a[1]), X(b[0]), Y(b[1])], fill=(255, 210, 60) if e[3] == 2 else (255, 255, 255), width=2)
    for n in NODES: r = 3 if n[5] < 2 else 1.5; d.ellipse([X(n[0]) - r, Y(n[1]) - r, X(n[0]) + r, Y(n[1]) + r], fill=(255, 60, 60) if n[5] == 1 else (60, 255, 60) if n[5] == 0 else (255, 160, 0))
    for p in PLOT.values(): d.line([(X(x), Y(y)) for x, y in p.exterior.coords], fill=(255, 0, 255), width=2)
    im.save(sys.argv[1])
