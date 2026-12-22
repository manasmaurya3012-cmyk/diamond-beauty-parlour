"""Everything that stands in the street: parked cars, trees, Poly Haven furniture, traffic lights. -> scratch/props.pkl (world-space triangles) + prop atlas"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; from bl import *
import pickle, random, glob
from PIL import Image
R = random.Random(21); PH = SCRATCH + '/ph/mod/'; T = SCRATCH + '/tex/'; OUTL = []; COL = []; D = pickle.load(open(SCRATCH + '/street.pkl', 'rb'))
def dec(ob, tris):
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if n > tris: m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; m.use_collapse_triangulate = True
    return n
def soup(ob):
    """evaluated mesh -> {material name: (p, n, uv)} corner arrays"""
    dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); k = len(me.loop_triangles); lt = np.zeros(k * 3, 'i4'); me.loop_triangles.foreach_get('loops', lt); vi = np.zeros(k * 3, 'i4'); me.loop_triangles.foreach_get('vertices', vi); mi = np.zeros(k, 'i4'); me.loop_triangles.foreach_get('material_index', mi)
    v = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); nn = np.zeros(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', nn); nn = nn.reshape(-1, 3); u = np.zeros(len(me.loops) * 2, 'f4'); uvl = me.uv_layers.get('UVMap') or me.uv_layers.active; (uvl.data.foreach_get('uv', u) if uvl else 0); u = u.reshape(-1, 2); M = np.array(ob.matrix_world); P = v[vi] @ M[:3, :3].T + M[:3, 3]; N = nn[lt] @ np.linalg.inv(M[:3, :3]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); out = {}
    for i, s in enumerate(ob.material_slots): m = np.repeat(mi == i, 3); (out.__setitem__(s.material.name, (P[m], N[m], u[lt][m])) if m.any() else 0)
    return out
def rot(a, s=1): c, q = math.cos(a), math.sin(a); return np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]], 'f8') * s
def add(name, mat, p, n, uv, tint, at, a=0, s=1, lod=''):
    M = rot(a); t = np.broadcast_to(np.array(tint, 'f4'), p.shape).copy(); OUTL.append(dict(name=name, mat=mat, p=(p * s @ M.T + np.array(at)).astype('f4'), n=(n @ M.T).astype('f4'), uv=uv.astype('f4'), tint=t, lod=lod))
# ------------------------------------------------ cars, two levels of detail
bpy.ops.wm.open_mainfile(filepath=SCRATCH + '/cars.blend'); CARS = {}
PART = dict(well=(.012, .012, .012), trimP=(.030, .030, .032), tyre=(.022, .022, .022), dark=(.02, .02, .02), chrome=(.80, .80, .80), rim=(.52, .53, .55), taxi=(.95, .72, .30))
for o in [x for x in bpy.data.objects if x.type == 'MESH']:
    for lv, n in (('hi', 99999), ('lo', 2000)):
        o.modifiers.clear(); dec(o, n); s = soup(o); g = {'car': [], 'cardark': [], 'carmetal': []}
        for m, (p, nn, u) in s.items():
            m = m.split('.')[0]; k = 'car' if m == 'car' else 'carmetal' if m in ('chrome', 'rim') else 'cardark'; g[k].append((p, nn, u, np.broadcast_to(np.array(PART.get(m, (1, 1, 1)), 'f4'), p.shape)))
        CARS[o.name, lv] = {k: tuple(np.concatenate([a[i] for a in v]) for i in range(4)) for k, v in g.items() if v}
names = sorted({k[0] for k in CARS}); print(names, {k: sum(len(a[0]) // 3 for a in v.values()) for k, v in CARS.items()}); CARD = {n: (CARS[n, 'hi']['car'][0].min(0), CARS[n, 'hi']['car'][0].max(0)) for n in names}; print({k: (a.round(2).tolist(), b.round(2).tolist()) for k, (a, b) in CARD.items()})
PAINT = [(.46, .46, .45), (.055, .058, .065), (.30, .31, .33), (.10, .14, .22), (.30, .035, .030), (.045, .10, .085), (.36, .33, .28), (.50, .50, .49), (.16, .17, .18), (.05, .07, .13), (.40, .19, .06)]
HYD = [(1, 33), (-1, 72), (1, 111), (-1, 197), (1, 236)]; last = None; ncar = 0
for side in (-1, 1):
    y = 6.0 if side > 0 else 9.5
    while y < 292:
        if 141 - 4.8 < y < 163.5: y = 165.5; continue
        if y > 288: break
        if any(s == side and abs(y + 2.3 - h) < 3.9 for s, h in HYD): y += 1.2; continue
        if R.random() < .40: y += R.uniform(3.5, 7.5); continue
        k = R.choices(('sedan', 'suv', 'hatch', 'van', 'sedan_taxi'), (4, 4, 3, 1.2, 1.3))[0]
        if k == last: k = 'suv' if k != 'suv' else 'sedan'
        last = k; lo, hi = CARD[k]; L = hi[1] - lo[1]; W = hi[0] - lo[0]; x = side * (4.62 - W / 2 + R.uniform(-.10, .04)); c = R.choice(PAINT); c = (.90, .52, .03) if k == 'sedan_taxi' else (.55, .55, .54) if k == 'van' and R.random() < .6 else c; a = R.gauss(0, .009); yc = y + L / 2; z = .07 * (1 - (x / 4.8) ** 2)
        for lv in ('hi', 'lo'):
            for m, (p, n, u, t) in CARS[k, lv].items(): add(f'car{ncar}', 'car_' + k if m == 'car' else m, p, n, u, np.array(c) if m == 'car' else t, (x, yc, z), a, 1, lv); OUTL[-1]['car'] = ncar
        COL.append([round(float(v), 3) for v in (x, -yc, W / 2 * .97, L / 2)]); ncar += 1; y += L + R.uniform(.75, 1.7)
print('cars', ncar)
# ------------------------------------------------ Poly Haven models -> one shared 4x4 atlas
reset(); CELL = {}; diff = Image.new('RGBA', (2048, 2048), (90, 85, 80, 255)); nor = Image.new('RGB', (1024, 1024), (128, 128, 255)); arm = Image.new('RGB', (1024, 1024), (255, 200, 0)); LIB = {}
def cell(uri, folder, alpha):
    if uri not in CELL:
        i = len(CELL); assert i < 16, uri; CELL[uri] = i; x, y = i % 4, i // 4; b = PH + folder + '/textures/' + uri.split('/')[-1]; d = Image.open(b).convert('RGB').resize((512, 512), Image.LANCZOS); al = Image.new('L', (512, 512), 255)
        if alpha: al = Image.open(alpha).convert('L').resize((512, 512), Image.LANCZOS); a = np.asarray(d).astype('f4'); w = (np.asarray(al).astype('f4') / 255)[..., None]; mean = (a * w).sum((0, 1)) / w.sum(); d = Image.fromarray((a * w + mean * (1 - w)).astype('u1'))
        d.putalpha(al); diff.paste(d, (x * 512, y * 512))
        for im, k in ((nor, 'nor_gl'), (arm, 'arm')):
            f = b.replace('_diff_', f'_{k}_'); (im.paste(Image.open(f).convert('RGB').resize((256, 256), Image.LANCZOS), (x * 256, y * 256)) if os.path.exists(f) else print('no', f))
    return CELL[uri]
def lib(key, folder, only, tris, alpha=False, centre=True):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PH + f'{folder}/{folder}.gltf'); obs = [o for o in bpy.data.objects if o not in before]; ms = [o for o in obs if o.type == 'MESH' and (only is None or o.name.split('.')[0] in only)]; P = []
    tot = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in ms); al = (glob.glob(PH + folder + '/*alpha.*') or [None])[0] if alpha else None; bpy.context.view_layer.update()
    for o in ms:
        me = o.data; 
        if not alpha: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
        dec(o, max(30, int(tris * sum(len(p.vertices) - 2 for p in me.polygons) / tot)))
        for m, (p, n, u) in soup(o).items():
            mt = bpy.data.materials[m]; im = next((x.image for x in mt.node_tree.nodes if x.type == 'TEX_IMAGE' and '_diff_' in x.image.name + x.image.filepath), None)
            if im is None: print('skip', m); continue
            c = cell(im.filepath.replace('\\', '/').split('/')[-1], folder, al); u = u.reshape(-1, 3, 2); u = u - np.floor(u.min(1, keepdims=True) + 1e-4); u = np.clip(u, .003, .997).reshape(-1, 2); P.append((p, n, np.stack([(c % 4 + u[:, 0]) / 4, 1 - (c // 4 + 1 - u[:, 1]) / 4], 1), 'glass' in m or 'bulb' in m))
    p = np.concatenate([a[0] for a in P]); lo, hi = p.min(0), p.max(0); off = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) if centre else 0; g = np.concatenate([np.full(len(a[0]), a[3]) for a in P]); LIB[key] = (p - off, np.concatenate([a[1] for a in P]), np.concatenate([a[2] for a in P]), 'propleaf' if alpha else 'prop', hi - lo, g); print(key, len(p) // 3, 'tris', (hi - lo).round(2), tot)
    for o in obs: bpy.data.objects.remove(o)
fh = 'fire_hydrant'; lib('hydrant', fh, (fh + '_aged', *[f'{fh}_cap_0{i}_aged' for i in (1, 2, 3)]), 900); lib('can', 'metal_trash_can', ('metal_trash_can_rust', 'metal_trash_can_rust_handle_left', 'metal_trash_can_rust_handle_right'), 500); lib('bag', 'trashbag', None, 170); lib('box1', 'planter_box_01', None, 260); lib('box3', 'planter_box_03', None, 300); lib('util', 'utility_box_02', None, 360); lib('crate', 'wooden_crate_01', None, 170)
tc = 'outdoor_table_chair_set_01'; lib('chair', tc, (tc + '_chair_01',), 460); lib('table', tc, (tc + '_table',), 280); lib('board', 'standing_chalkboard_01', None, 260); lib('bench', 'painted_wooden_bench', None, 420); lib('lamp', 'street_lamp_01', None, 1100); lib('shrub', 'shrub_03', ('shrub_03_a',), 300, True); lib('cala', 'calathea_orbifolia_01', ('calathea_orbifolia_01_a',), 330, True); lib('peri', 'periwinkle_plant', ('periwinkle_plant_02_LOD0', 'periwinkle_plant_01_LOD0'), 260, True)
def put(k, x, y, z, a=0, s=1, h=None, tint=(1, 1, 1)):
    p, n, u, m, sz, g = LIB[k]; s = h / sz[2] if h else s
    if g.any(): add(k, m, p[~g], n[~g], u[~g], tint, (x, y, z), a, s); add(k, 'glow', p[g], n[g], u[g], (2.6, 1.75, .95), (x, y, z), a, s)
    else: add(k, m, p, n, u, tint, (x, y, z), a, s)
class Q:        # quads for painted metal parts
    def __init__(s): s.d = {}
    def quad(s, P, mat, tint, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        P = np.array(P, 'f8'); n = np.cross(P[1] - P[0], P[3] - P[0]); n = n / np.linalg.norm(n); i = [0, 1, 2, 0, 2, 3]; s.d.setdefault(mat, []).append((P[i], np.repeat(n[None], 6, 0), np.array(uv, 'f8')[i], np.broadcast_to(np.array(tint, 'f8'), (6, 3))))
    def box(s, a, b, mat, t):
        x0, y0, z0 = a; x1, y1, z1 = b
        for f in (((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))): s.quad(f, mat, t)
    def tube(s, a, b, r0, r1, mat, t, k=10):
        a, b = np.array(a, 'f8'), np.array(b, 'f8'); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); e = lambda q: u * math.cos(q) + v * math.sin(q)
        for i in range(k):
            q0, q1 = i / k * 2 * math.pi, (i + 1) / k * 2 * math.pi; P = [a + e(q0) * r0, a + e(q1) * r0, b + e(q1) * r1, b + e(q0) * r1]; s.quad(P, mat, t); p, n, uu, tt = s.d[mat][-1]; n = n.copy(); N0, N1 = e(q0), e(q1); sg = 1 if n[0] @ N0 > 0 else -1
            if sg < 0: P = P[::-1]; s.d[mat].pop(); s.quad(P, mat, t); p, n, uu, tt = s.d[mat][-1]; N = [N0, N1, N1, N0][::-1]
            else: N = [N0, N1, N1, N0]
            N = np.array(N); s.d[mat][-1] = (p, N[[0, 1, 2, 0, 2, 3]], uu, tt)
    def emit(s, name, at=(0, 0, 0), a=0):
        for m, L in s.d.items(): p, n, u, t = [np.concatenate([q[i] for q in L]) for i in range(4)]; add(name, m, p, n, u, t, at, a)
# ------------------------------------------------ trees
TR = pickle.load(open(SCRATCH + '/trees.pkl', 'rb')); BK = []
for t in TR:
    b = t['bark']; k = len(b['p']) // 3; me = bpy.data.meshes.new('b'); (Pu,), ix = weld([b['p'].astype('f4')]); me.from_pydata(Pu.tolist(), [], ix.reshape(-1, 3).tolist()); l = me.uv_layers.new(name='u'); l.data.foreach_set('uv', b['uv'].astype('f4').ravel()); me.shade_smooth(); o = bpy.data.objects.new('b', me); me.materials.append(bpy.data.materials.new('bark')); col().objects.link(o); dec(o, 1500); BK.append(soup(o)['bark'] if 'bark' in soup(o) else list(soup(o).values())[0]); bpy.data.objects.remove(o)
LEAF = []
def tree(k, x, y, z, a, s, hue):
    p, n, u = BK[k]; add('tree', 'bark', p, n, u, (1, 1, 1), (x, y, z), a, s); M = rot(a, s); M1 = rot(a); P = []; U = []; N = []; Ti = []
    for c, ax, ay, nn, dep, v, br in TR[k]['cards']:
        c, ax, ay = (np.array(q) for q in (c, ax, ay)); q = [c - ax - ay, c + ax - ay, c + ax + ay, c - ax + ay]; P += [q[i] for i in (0, 1, 2, 0, 2, 3)]; u0 = v * .5; uv = [(u0 + .002, .002), (u0 + .498, .002), (u0 + .498, .998), (u0 + .002, .998)]; U += [uv[i] for i in (0, 1, 2, 0, 2, 3)]; N += [nn] * 6; Ti += [[h * br * (.62 + .38 * dep) for h in hue]] * 6
    OUTL.append(dict(name='tree', mat='leaf', p=(np.array(P) @ M.T + np.array([x, y, z])).astype('f4'), n=(np.array(N) @ M1.T).astype('f4'), uv=np.array(U, 'f4'), tint=np.array(Ti, 'f4'), lod=''))
HUE = [(1, 1, 1), (1.08, .90, .80), (.92, 1.02, .9), (1.05, .98, .85)]; pit = Q(); TREES = []
for side in (-1, 1):
    y = -8 if side > 0 else 0
    while y < 296:
        if 139 < y < 166: y = 167 + R.uniform(0, 3); continue
        yy = y
        while any(s == side and abs(yy - h) < 2 for s, h in HYD): yy += 1
        k = R.randrange(3); x = side * (5.74 + R.uniform(-.05, .1)); s = R.uniform(.88, 1.12); tree(k, x, yy, .12, R.uniform(0, 6.28), s, R.choice(HUE)); TREES.append((side, yy)); w = .62
        pit.quad([(x - w, yy - w, .176), (x + w, yy - w, .176), (x + w, yy + w, .176), (x - w, yy + w, .176)], 'bark', (.42, .38, .34), ((0, 0), (.8, 0), (.8, .8), (0, .8)))
        for sx, sy, ex, ey in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            a, b = np.array([x + sx * w, yy + sy * w, .15]), np.array([x + ex * w, yy + ey * w, .15]); b_ = (.05, .05, .055)
            pit.tube(a + [0, 0, .40], b + [0, 0, .40], .014, .014, 'metal', b_, 4); pit.tube(a, a + [0, 0, .46], .018, .018, 'metal', b_, 5); [pit.tube(a + (b - a) * j / 7, a + (b - a) * j / 7 + [0, 0, .40], .008, .008, 'metal', b_, 3) for j in range(1, 7)]
        if R.random() < .6: [put('peri', x + R.uniform(-.35, .35), yy + R.uniform(-.4, .4), .17, R.uniform(0, 6), h=R.uniform(.22, .36)) for _ in range(2)]
        y += R.uniform(14, 19)
for g in [p for p in D['PROPS'] if p[0] == 'gardentree']: tree(R.randrange(3), g[1], g[2], .15, g[4], R.uniform(.95, 1.2), R.choice(HUE)); [put('shrub', g[1] + R.uniform(-2.6, 3), g[2] + R.uniform(-3, 3), .15, R.uniform(0, 6), h=R.uniform(.5, .95)) for _ in range(5)]
# ------------------------------------------------ furniture
free = lambda s, y, r=1.6: all(not (ss == s and abs(yy - y) < r) for ss, yy in TREES + USED); USED = [(s, h) for s, h in HYD]
for s, h in HYD: put('hydrant', s * 5.35, h, .155, math.pi / 2 * s, h=.80, tint=(1.0, .95, .9))
for s in (-1, 1):
    y = 14 if s < 0 else 26
    while y < 296:
        if 143 < y < 162: y += 20; continue
        yy = y
        while not free(s, yy, 1.3): yy += .5
        put('lamp', s * 5.32, yy, .155, 0, h=4.6); USED.append((s, yy)); y += 37
    for i in range(7):      # trash day piles at the curb
        y = R.uniform(8, 285)
        if 142 < y < 164 or not free(s, y, 1.8): continue
        USED.append((s, y)); n = R.randrange(3, 7)
        for j in range(n): put('bag', s * (5.45 + R.uniform(-.2, .25)), y + (j - n / 2) * .40, .155 + (.26 if j % 3 == 2 else 0), R.uniform(0, 6), h=R.uniform(.42, .62), tint=(1, 1, 1))
        if R.random() < .6: put('can', s * 5.5, y + n * .22 + .35, .155, R.uniform(0, 6))
    for y in ((58, 126, 210) if s < 0 else (52, 97, 183, 262)):
        yy = y
        while not free(s, yy, 1.2): yy += .6
        put('util', s * 5.4, yy, .155, s * math.pi / 2, 1.0, tint=(.9, .95, .9)); USED.append((s, yy))
for q in D['PROPS']:
    if q[0] != 'shop': continue
    _, o, u, n, w, name, inn, du = q; o, u, n = (np.array(v, 'f8') for v in (o, u, n)); ang = math.atan2(n[1], n[0]); at = lambda a, d, z=.012: o + u * a + n * d + np.array([0, 0, z + .0])
    if not (-26 < o[1] < 302): continue
    def pp(k, a, d, z=.012, r=0, **kw): c = at(a, d, z); put(k, c[0], c[1], c[2], ang + r, **kw)
    fr = math.pi / 2
    for a in (du - .42, du + 1.42):
        if .5 < a < w - .5:
            b = R.choice(('box1', 'box3')) if name % 2 else 'box3'; top = LIB[b][4][2] * .82
            pp(b, a, .48, .012, fr, s=.62 if b == 'box3' else .78); zt = LIB[b][4][2] * (.62 if b == 'box3' else .78) * .86; [pp(R.choice(('shrub', 'cala', 'shrub')), a + e, .48, zt, R.uniform(0, 6), h=R.uniform(.38, .62)) for e in (-.12, .12)]
    if inn in (1, 2) and w > 8.4:
        for a in np.arange(1.4, w - 1, 2.3):
            if abs(a - du - .5) < 1.3: continue
            r = R.uniform(-.25, .25); pp('table', a, 1.0, .012, r, tint=(1, 1, 1)); pp('chair', a - .66, 1.0, .012, r + fr * 1.0 + R.uniform(-.3, .3)); pp('chair', a + .66, 1.0, .012, r - fr + R.uniform(-.3, .3))
    elif inn == 3:
        for j in range(6):
            a = .7 + j * (w - 1.4) / 5
            if abs(a - du - .5) < .9: continue
            pp('crate', a, .55, .012, fr + R.uniform(-.1, .1), s=.9); [pp(R.choice(('cala', 'peri', 'shrub')), a + e, .55 + R.uniform(-.08, .08), .29, R.uniform(0, 6), h=R.uniform(.34, .55)) for e in (-.2, .05, .24)]
    elif inn == 0: pp('bench', w * .5 + (1.6 if abs(du - w * .5) < 1.2 else 0), .55, .012, fr + math.pi); pp('crate', .9, .5, .012, fr); pp('crate', .95, .5, .30, fr + .1)
    if name % 3 != 2: pp('board', du + (-1.1 if du > 1.6 else 2.0), 2.1, .012, fr + R.uniform(-.3, .3) + fr, s=.72)
    for a, d in ((du - 1.1, -.55), (du + 2.1, -.55), (du - 2.0, -.6), (du + 3.0, -.5)):      # window display
        if .8 < a < w - .8:
            k = {0: 'crate', 1: 'crate', 2: 'cala', 3: 'shrub'}[inn]; pp(k, a, d, .52, R.uniform(-.2, .2) + fr, **(dict(s=.62) if k == 'crate' else dict(h=.6)))
            if k == 'crate': pp('peri', a, d, .70, 0, h=.35)
# ------------------------------------------------ traffic lights, street signs
def plate(q, c, u, h, row, back=True):
    c, u = np.array(c, 'f8'), np.array(u, 'f8'); z = np.array([0, 0, h / 2]); v0, v1 = 1 - (row + 1) / 4 + .004, 1 - row / 4 - .004; uv = ((0, v0), (1, v0), (1, v1), (0, v1)); q.quad([c - u - z, c + u - z, c + u + z, c - u + z], 'plate', (1, 1, 1), uv)
    if back: k = np.cross(u, (0, 0, 1)); k = k / np.linalg.norm(k) * .012; c = c - k; q.quad([c + u - z, c - u - z, c - u + z, c + u + z], 'plate', (1, 1, 1), uv)
def signal(q, x, y, z, lit):
    yel = (.62, .40, .03); q.box((x - .16, y, z), (x + .16, y + .22, z + 1.02), 'metal', yel)
    for i, c in enumerate(((3.0, .10, .05), (2.6, 1.3, .08), (.12, 2.6, 1.1))):
        zc = z + .84 - i * .33; on = i == lit; q.tube((x, y - .012, zc), (x, y - .002, zc), .115, .115, 'metal', (.02, .02, .02), 12); K = 12; col_ = c if on else tuple(v * .012 for v in c)
        for j in range(0, K, 2): a = [j / K * 6.283 + e * 6.283 / K for e in (0, 1, 2)]; q.quad([(x, y - .014, zc), *[(x + .105 * math.cos(t), y - .014, zc + .105 * math.sin(t)) for t in a]], 'glow', col_)
        for j in range(7): a, b = (j / 7 * math.pi * 1.1 - .15, (j + 1) / 7 * math.pi * 1.1 - .15); P = [(x + .135 * math.cos(b), y, zc + .135 * math.sin(b)), (x + .135 * math.cos(a), y, zc + .135 * math.sin(a)), (x + .135 * math.cos(a), y - .20, zc + .135 * math.sin(a)), (x + .135 * math.cos(b), y - .20, zc + .135 * math.sin(b))]; q.quad(P, 'metal', yel); q.quad(P[::-1], 'metal', (.05, .05, .04))
for cy, near in ((159, 146), (312.6, 300)):
    q = Q(); gr = (.17, .19, .17); X, Y = 5.45, cy + 1.2; q.tube((X, Y, .1), (X, Y, .7), .19, .15, 'metal', gr, 12); q.tube((X, Y, .7), (X, Y, 6.1), .10, .075, 'metal', gr, 12); q.tube((X, Y, 5.5), (1.2, Y, 6.0), .06, .045, 'metal', gr, 8); q.tube((X, Y, 4.6), (3.6, Y, 5.68), .022, .022, 'metal', gr, 6); signal(q, 1.5, Y - .30, 4.98, 2); signal(q, 4.3, Y - .30, 4.68, 2); signal(q, X, Y - .42, 2.9, 2)
    plate(q, (3.0, Y - .09, 5.32), (.62, 0, 0), .30, 0 if cy < 200 else 1); plate(q, (X - .02, Y - .11, 4.15), (.44, 0, 0), .24, 2)
    q.tube((-5.45, near - 1.4, .1), (-5.45, near - 1.4, 3.3), .035, .035, 'metal', (.22, .23, .22), 8); plate(q, (-5.45, near - 1.45, 3.12), (.44, 0, 0), .22, 0 if cy < 200 else 1); plate(q, (-5.45, near - 1.45, 2.80), (.42, 0, 0), .21, 2); q.emit('signal')
q = Q()
for s, y in ((1, 18), (-1, 38), (1, 74), (-1, 102), (1, 176), (-1, 222), (1, 248)):
    yy = y
    while not free(s, yy, 1.1): yy += .5
    q.tube((s * 5.2, yy, .1), (s * 5.2, yy, 2.7), .028, .028, 'metal', (.30, .31, .30), 7); plate(q, (s * 5.2, yy - .035, 2.42), (.24, 0, 0), .40, 3); USED.append((s, yy))
q.emit('signs'); pit.emit('pits')
# split long merged parts by position so they can be culled
F = []
for o in OUTL:
    if o['name'] in ('pits', 'signs', 'signal') and len(o['p']):
        t = o['p'].reshape(-1, 3, 3)[:, :, 1].mean(1) // 48
        for k in np.unique(t): m = np.repeat(t == k, 3); F.append(dict(o, p=o['p'][m], n=o['n'][m], uv=o['uv'][m], tint=o['tint'][m]))
    else: F.append(o)
RS = random.Random(5); ST = []
for s in (-1, 1):
    y = 10
    while y < 290:
        if not (142 < y < 163) and free(s, y, 1.5) and free(s, y + .85, 1.5): ST.append([s, round(y, 2)]); y += RS.uniform(16, 30)
        else: y += .5
json.dump(ST, open(SCRATCH + '/stands.json', 'w')); print('stands', len(ST))
diff.save(T + 'prop.png'); diff.save(OUT + 'tex/prop.webp', quality=86, method=5); nor.save(OUT + 'tex/prop_n.webp', quality=88); arm.save(OUT + 'tex/prop_r.webp', quality=82); [o['p'].__iadd__(np.array([0, -1.5, 0], o['p'].dtype)) for o in F if o['name'] == 'board' and any(abs(o['p'][:, 1].mean() - y) < 1 and o['p'][:, 0].mean() > 0 for y in (72.3, 239.7))]; pickle.dump(F, open(SCRATCH + '/props.pkl', 'wb')); json.dump(COL, open(SCRATCH + '/colliders.json', 'w'))
J = json.load(open(T + 'materials.json')); J['mats'].update(prop=dict(map='prop.png', rough=.7, rt=dict(rough=1, metal=1)), propleaf=dict(map='prop.png', rough=.7, rt=dict(rough=.75, cut=.4, two=1))); W = J['textures']; W['prop'] = dict(f='tex/prop.webp', srgb=True, repeat=False); W['prop_n'] = dict(f='tex/prop_n.webp', repeat=False); W['prop_r'] = dict(f='tex/prop_r.webp', repeat=False)
for k in ('sedan', 'suv', 'hatch', 'van', 'sedan_taxi'): Image.open(OUT + f'car_{k}.webp').save(T + f'car_{k}.png'); J['mats']['car_' + k] = dict(map=f'car_{k}.png', rough=.4, rt={}); W['car_' + k] = dict(f=f'car_{k}.webp', srgb=True, repeat=False); W[f'car_{k}_m'] = dict(f=f'car_{k}_m.webp', repeat=False)
J['mats']['cardark'] = dict(rough=.7, rt=dict(rough=.72, two=1)); J['mats']['carmetal'] = dict(rough=.3, rt=dict(rough=.26, metal=1)); json.dump(J, open(T + 'materials.json', 'w'), indent=1)
from collections import Counter; C = Counter()
for o in F: C[o['mat'], o['lod']] += len(o['p']) // 3
print(C, sum(C.values()), 'cells', len(CELL))
