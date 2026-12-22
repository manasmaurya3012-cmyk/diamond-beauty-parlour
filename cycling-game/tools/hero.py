"""The player, step 2: low-poly skinned mesh with one atlas + baked folds and ambient shade -> hero_raw.glb, hero_bake.npz (painted by hero_tex.py)"""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from hero_man import *
import bpy
T0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; QUICK = '--nobake' in sys.argv
p = man(); J = joints(p); A = 2048; O = POS0; back = ref(p); DY = J['pelvis.L____head'][1] - .73
RIG = [('hips', None, 'pelvis.L', ['root', 'pelvis.L', 'pelvis.R', 'spine05']), ('spine', 'hips', 'spine04', ['spine04', 'spine03']), ('chest', 'spine', 'spine02', ['spine02', 'spine01', 'breast.L', 'breast.R']), ('neck', 'chest', 'neck01', ['neck01', 'neck02']), ('head', 'neck', 'neck03', None)]
end = lambda s: [b for b in BN if b.endswith('.' + s)]
for s in 'LR':
    f = lambda *n: [f'finger{a}-{b}.{s}' for a in range(2, 6) for b in n]
    RIG += [(f'clav{s}', 'chest', f'clavicle.{s}', [f'clavicle.{s}', f'shoulder01.{s}']), (f'uarm{s}', f'clav{s}', f'upperarm01.{s}', [f'upperarm01.{s}', f'upperarm02.{s}']), (f'farm{s}', f'uarm{s}', f'lowerarm01.{s}', [f'lowerarm01.{s}', f'lowerarm02.{s}']),
            (f'hand{s}', f'farm{s}', f'wrist.{s}', [f'wrist.{s}'] + [b for b in end(s) if b.startswith('metac')]), (f'fa{s}', f'hand{s}', f'finger3-1.{s}', f(1)), (f'fb{s}', f'fa{s}', f'finger3-2.{s}', f(2)), (f'fc{s}', f'fb{s}', f'finger3-3.{s}', f(3)),
            (f'ta{s}', f'hand{s}', f'finger1-1.{s}', [f'finger1-1.{s}']), (f'tb{s}', f'ta{s}', f'finger1-2.{s}', [f'finger1-2.{s}', f'finger1-3.{s}']),
            (f'thigh{s}', 'hips', f'upperleg01.{s}', [f'upperleg01.{s}', f'upperleg02.{s}']), (f'shin{s}', f'thigh{s}', f'lowerleg01.{s}', [f'lowerleg01.{s}', f'lowerleg02.{s}']), (f'foot{s}', f'shin{s}', f'foot.{s}', [f'foot.{s}']), (f'toe{s}', f'foot{s}', f'toe3-1.{s}', [b for b in end(s) if b.startswith('toe')])]
RN = [r[0] for r in RIG]; NR = len(RN); R = np.zeros((len(BN), NR))
for i, r in enumerate(RIG):
    for b in (r[3] or []): R[BN.index(b), i] = 1
R[R.sum(1) == 0, RN.index('head')] = 1
TILE = dict(cloth=(0, 0, 1152, 1152), outfit=(1152, 0, 896, 896), face=(1152, 896, 640, 896), shoes=(0, 1152, 512, 512), hand=(0, 1664, 1152, 384), neck=(512, 1152, 640, 512), eye=(1792, 896, 256, 256), plain=(1792, 1160, 128, 128), hair=(0, 0, 1024, 1024), brow=(0, 1024, 512, 256), lash=(512, 1024, 512, 256), card=(0, 1280, 1024, 768), arm=(1152, 1792, 896, 256))
CROP = dict(face=(.62, .12, 1, .88), hand=(0, .82, .8, 1))
def place(uv, t):
    c = CROP.get(t, (0, 0, 1, 1)); x, y, w, h = TILE[t]; m = 2; u = np.clip((uv[:, 0] - c[0]) / (c[2] - c[0]), 0, 1); v = np.clip(((1 - uv[:, 1]) - c[1]) / (c[3] - c[1]), 0, 1); return np.stack([(x + m + u * (w - 2 * m)) / A, 1 - (y + m + v * (h - 2 * m)) / A], 1)   # Blender's v (up)
def obj(name, P, faces, w, fuv=None, uv=None):
    used = np.unique(np.concatenate([np.asarray(f) for f in faces])); mp = -np.ones(len(P), int); mp[used] = np.arange(len(used)); me = bpy.data.meshes.new(name); me.from_pydata(P[used].tolist(), [], [tuple(int(mp[i]) for i in f) for f in faces])
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[np.concatenate([np.asarray(f) for f in fuv])].astype('f4').ravel())
    for i in range(NR):
        if w[used, i].max() > 1e-4: me.attributes.new(f'w{i}', 'FLOAT', 'POINT').data.foreach_set('value', w[used, i].astype('f4'))
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob
def bake_mods(ob, *mods):
    for t, kw in mods:
        m = ob.modifiers.new(t, t)
        for k, v in kw.items(): setattr(m, k, v)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = me
    for f in me.polygons: f.use_smooth = True
    return ob
def low(ob, tris):
    n = sum(len(f.vertices) - 2 for f in ob.data.polygons); return bake_mods(ob, *([('DECIMATE', dict(ratio=tris / n, use_collapse_triangulate=True))] if tris < n else []), ('TRIANGULATE', {}))
def only(*obs):
    for o in sc.objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[-1]
def pick(d, test): ks = [i for i, f in enumerate(d['faces']) if test(d['p'][f], d['uv'][d['fuv'][i]])]; return dict(d, faces=[d['faces'][i] for i in ks], fuv=[d['fuv'][i] for i in ks])
def part(name, d, tris, tile): return low(obj(name, bl(d['p']), d['faces'], d['w'] @ R if d['w'].shape[1] != NR else d['w'], d['fuv'], place(d['uv'], tile)), tris)
def rename(ob, tile): ob['tile'] = tile; return ob
# ---- hoodie: high detail from the drape, low detail for the game
c = np.load(SCRATCH + '/hero_cloth.npz'); hw = c['hw'] @ R; hw /= hw.sum(1, keepdims=True); nk = np.zeros((len(c['dp']), NR)); q = (c['dp'][:, 2] - J['neck01____head'][1] * .1); nk[:, RN.index('neck')] = np.clip(q / .06, 0, .35); nk[:, RN.index('chest')] = 1 - nk[:, RN.index('neck')]
hi = obj('hi', np.concatenate([c['hp'], c['dp']]), [tuple(f) for f in c['hf']] + [tuple(f + len(c['hp'])) for f in c['df']], np.concatenate([hw, nk])); [setattr(f, 'use_smooth', True) for f in hi.data.polygons]
a = low(obj('hoodie', c['hp'], [tuple(f) for f in c['hf']], hw), 3300); b = low(obj('hood', c['dp'], [tuple(f) for f in c['df']], nk), 2100); only(b, a); bpy.ops.object.join(); cl = a
only(cl); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.48, island_margin=.003, area_weight=.7); bpy.ops.object.mode_set(mode='OBJECT')
u = np.zeros(len(cl.data.loops) * 2, 'f4'); cl.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); print('cloth uv', u.min(0), u.max(0)); cl.data.uv_layers[0].data.foreach_set('uv', place(u, 'cloth').astype('f4').ravel()); cl.data.uv_layers[0].name = 'UVMap'
# a turned-in edge, so openings show cloth thickness
import bmesh
bm = bmesh.new(); bm.from_mesh(cl.data); bm.normal_update(); be = [e for e in bm.edges if e.is_boundary]; nr = {v: v.normal.copy() for e in be for v in e.verts}; uvl = bm.loops.layers.uv.active; cu = {(e, v): next(l[uvl].uv.copy() for l in v.link_loops if l.face == e.link_faces[0]) for e in be for v in e.verts}
ex = bmesh.ops.extrude_edge_only(bm, edges=be); nv = [v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)]; src = {}
for e in [g for g in ex['geom'] if isinstance(g, bmesh.types.BMFace)]:
    for l in e.loops: pass
old = list(nr); from mathutils.kdtree import KDTree
kd = KDTree(len(old)); [kd.insert(v.co, i) for i, v in enumerate(old)]; kd.balance()
for v in nv: _, i, _ = kd.find(v.co); v.co -= nr[old[i]] * .006
bm.to_mesh(cl.data); bm.free(); print('hoodie tris', len(cl.data.polygons)); cl = bake_mods(cl, ('TRIANGULATE', {}))
# ---- t-shirt and jeans, only what can ever be seen
o = proxy(find('outfits', 'male_casualsuit04')['file'], p); shirt = lambda q: q[:, 1].min() > .02 and q[:, 1].mean() > .55; NK = J['neck01____head'][1]
comp = np.arange(len(o['p']))
for _ in range(60):
    old = comp.copy()
    for f in o['faces']: comp[f] = comp[f].min()
    if (old == comp).all(): break
top = {k for k in np.unique(comp) if o['p'][comp == k][:, 1].max() > 4}; print('outfit pieces', len(np.unique(comp)), 'shirt', len(top))
isT = np.isin(comp, list(top)); o0 = proxy(find('outfits', 'male_casualsuit04')['file'], O); S1 = pick(o, lambda q, u: True); fs = o['faces']
def sel(cond): ks = [i for i, f in enumerate(fs) if cond(isT[f[0]], o0['p'][f])]; return dict(o, faces=[o['faces'][i] for i in ks], fuv=[o['fuv'][i] for i in ks])
tee = sel(lambda t, q: t and np.abs(q[:, 0]).max() < 1.75 and (q[:, 2].mean() > .35 or q[:, 1].max() < .95 or q[:, 1].min() > 5.14)); jeans = sel(lambda t, q: not t and q[:, 1].min() < 1.0)
# inside the V the shirt mesh lies right on the skin (it is painted as skin there)
from mathutils.bvhtree import BVHTree as BV; from mathutils import Vector as Ve
bt = BV.FromPolygons([tuple(v) for v in p], [tuple(int(i) for i in f) for f in body(p, [], [0, 1, 2, 4, 5, 6])['faces']]); tp = tee['p'] = tee['p'].copy(); from collections import Counter as Cn; ec_ = Cn(tuple(sorted((int(f[i]), int(f[(i + 1) % len(f)])))) for f in tee['faces'] for i in range(len(f))); eb_ = np.unique([k for k, v in ec_.items() if v == 1]); eb_ = tp[eb_].copy(); eb_ = eb_[eb_[:, 1] > NK - .6]; dtop = lambda v: np.linalg.norm(eb_ - v, axis=1).min(); vb = NK - 1.02
for i in np.unique(np.concatenate(tee['faces'])):
    x, y, z = tp[i]; e = ((y - vb) * .56 - abs(x)) * .87
    if e > -.04 and z > .1: l, n, _, _ = bt.find_nearest(Ve(tp[i])); w = min(1, (e + .04) / .10); tp[i] = tp[i] * (1 - w) + (np.array(l) + np.array(n) * (.012 if dtop(tp[i]) > .16 else -.05)) * w
obs = [cl, part('tee', tee, 900, 'outfit'), part('jeans', jeans, 1900, 'outfit')]
s = proxy(find('shoes', 'shoes02')['file'], p); obs.append(part('shoes', s, 1500, 'shoes'))
# ---- head and gloved hands from the body
hv = W[:, [i for i, n in enumerate(BN) if n.startswith(('finger', 'metac', 'wrist'))]].sum(1); wr = {k: J[f'wrist.{k}____head'] for k in 'LR'}; el = {k: J[f'lowerarm01.{k}____head'] for k in 'LR'}
def along(q, s): d = wr[s] - el[s]; return ((q - el[s]) @ d) / (d @ d)
B = body(p, [], [0, 1, 2, 4, 5, 6]); head = pick(dict(B, p=O), lambda q, u: u[:, 0].min() > .622 and .13 < 1 - u[:, 1].mean() < .87 and q[:, 1].min() > 5.14 and np.abs(q[:, 0]).max() < 1.6); from mathutils.bvhtree import BVHTree as BV; from mathutils import Vector as Ve
bo = BV.FromPolygons([tuple(v) for v in O], [tuple(int(i) for i in f) for f in head['faces']])
def inner(f):        # the inside of the mouth: never seen, and it can poke through a closed lip
    c = O[f].mean(0); return abs(c[0]) < .46 and 6.28 < c[1] < 6.98 and c[2] > .7 and sum((bo.ray_cast(Ve(c + [jx, jy, .012]), Ve((0, 0, 1)), 2)[3] or 0) > .09 for jx, jy in ((0, 0), (0, .06), (0, -.06), (.04, .03), (-.04, -.03))) >= 2
ks = [i for i, f in enumerate(head['faces']) if not inner(f)]; print('mouth faces dropped', len(head['faces']) - len(ks)); head = dict(head, faces=[head['faces'][i] for i in ks], fuv=[head['fuv'][i] for i in ks]); print('head quads', len(head['faces']), 'regions', np.unique(BASE['regions']))
hs_ = {tuple(sorted(int(i) for i in f)) for f in head['faces']}
nk_ = pick(dict(B, p=O), lambda q, u: 5.14 < q[:, 1].mean() < 7.3 and np.abs(q[:, 0]).max() < 1.6); ks = [i for i, f in enumerate(nk_['faces']) if tuple(sorted(int(v) for v in f)) not in hs_]
def turn(a): return a[0] + (a - a[0] + np.pi) % (2 * np.pi) - np.pi
def seam(f): return turn(np.arctan2(O[f][:, 0], O[f][:, 2] - .35))
nf = [nk_['faces'][i] for i in ks]; nu = np.concatenate([np.stack([seam(f) / 7.6 + .5, (O[f][:, 1] - 5) / 2.6], 1) for f in nf]); nk_ = dict(p=p, w=W, faces=nf, fuv=list(np.arange(len(nu)).reshape(-1, 4)), uv=nu); print('neck quads', len(nf)); hu_ = place(B['uv'], 'face'); obs.append(low(obj('head', bl(p), head['faces'] + nf, W @ R, list(head['fuv']) + [f + len(hu_) for f in nk_['fuv']], np.concatenate([hu_, place(nu, 'neck')])), 4900))     # one mesh, so the jaw has no gap
g = pick(B, lambda q, u: abs(q[:, 0].mean()) > 2.4 and along(q.mean(0), 'L' if q[0, 0] > 0 else 'R') > .915); vn = np.zeros_like(p)
for f in g['faces']:
    k = np.cross(p[f[2]] - p[f[0]], p[f[3]] - p[f[1]])
    for i in f: vn[i] += k
vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); q = p + vn * .016; ob = part('gloves', dict(g, p=q), 2300, 'hand'); print('glove quads', len(g['faces'])); obs.append(ob)
# bare forearms between the pushed-up sleeves and the gloves
af = pick(B, lambda q, u: abs(q[:, 0].mean()) > 2.4 and .28 < along(q.mean(0), 'L' if q[0, 0] > 0 else 'R') < .99); au = []
for f in af['faces']:
    s = 'L' if p[f[0], 0] > 0 else 'R'; d = wr[s] - el[s]; d /= np.linalg.norm(d); a1 = np.cross(d, [0, 0, 1]); a1 /= np.linalg.norm(a1); a2 = np.cross(d, a1); r_ = p[f] - el[s]; au.append(np.stack([(along(p[f], s) - .22) / .84 * .48 + (.51 if s == 'R' else .01), turn(np.arctan2(r_ @ a1, r_ @ a2)) / 7.6 + .5], 1))
obs.append(low(obj('arms', bl(p), af['faces'], W @ R, list(np.arange(len(af['faces']) * 4).reshape(-1, 4)), place(np.concatenate(au), 'arm')), 520)); print('forearm quads', len(af['faces']))
e = proxy('proxies/eyes_low-poly.pack', p); obs.append(part('eyes', e, 400, 'eye'))
# ---- hood cords
cw = np.zeros((1, NR)); cw[0, RN.index('chest')] = 1; from mathutils.bvhtree import BVHTree; tr = BVHTree.FromObject(hi, bpy.context.evaluated_depsgraph_get()); P = []; Fc = []; Uc = []
for sg in (-1, 1):
    b0 = len(P); K = 5; N = 12
    for i in range(N):
        t = i / (N - 1); z = (NK - .55) * .1 - t * (.20 if sg > 0 else .175); x = sg * (.060 + .012 * t + .003 * np.sin(t * 9)); l = tr.ray_cast((x, -.4, z), (0, 1, 0), 1)[0]; y = (l[1] if l else -.1) - .0045; r = .0024 if t < .9 else .0032
        P += [[x + np.cos(k / K * 6.283) * r, y + np.sin(k / K * 6.283) * r, z] for k in range(K)]
    for i in range(N - 1): Fc += [[b0 + i * K + k, b0 + i * K + (k + 1) % K, b0 + (i + 1) * K + (k + 1) % K, b0 + (i + 1) * K + k][::-1] for k in range(K)]
Uc = np.array([[.1 + .8 * (k % 5) / 5, .95 - .9 * ((k // 5) % 12) / 11] for k in range(len(P))]); P = np.array(P); obs.append(low(obj('cords', P, Fc, np.repeat(cw, len(P), 0), Fc, place(Uc, 'plain')), 9999))
for ob in obs: print(ob.name, len(ob.data.polygons), end=' | ')
print('%.0fs' % (time.time() - T0))
# ---- hair (own material with alpha)
from mathutils import Vector
k_ = np.unique(np.concatenate(B['faces'])); k_ = k_[O[k_, 1] > 6.6]; hc = np.linalg.lstsq(np.c_[O[k_], np.ones(len(k_))], p[k_], rcond=None)[0].T @ np.array([0, 7.72, .5, 1]); fs_ = [f for f in B['faces'] if (O[f][:, 1] > hairline(O[f][:, 0], O[f][:, 2]) - .32).all() and (O[f][:, 1] > hairline(O[f][:, 0], O[f][:, 2]) - .04).any() and O[f][:, 1].mean() > 6.45 and (np.abs(O[f][:, 0]).max() < .79 or O[f][:, 1].min() > 7.46)]
topn_ = lambda q: np.clip((q[:, 1] - 7.85) / .40, 0, 1); q = p.copy(); d = q - hc; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); T_ = topn_(O); e_ = np.clip((O[:, 1] - hairline(O[:, 0], O[:, 2])) / .40, 0, 1); q += d * (.010 + e_ * (.012 + .115 * T_ + .07 * T_ * np.clip(O[:, 2] - .6, 0, 1)))[:, None]
def cap_uv(f): x, y, z = O[f].T; h_ = hairline(x, z); vv = np.where(y > h_, .12 + .88 * (y - h_) / (8.47 - h_), .12 + .12 * (y - h_) / .25); a = turn(np.arctan2(x, z - .45)); return np.stack([np.clip(a / 7 + .5, 0, 1), np.clip(vv, 0, 1)], 1)
cu_ = np.concatenate([cap_uv(f) for f in fs_]); hs = [part('hair', dict(p=q, w=W, faces=fs_, fuv=list(np.arange(len(cu_)).reshape(-1, 4)), uv=cu_), 1400, 'hair')]; print('cap quads', len(fs_))
eb = find('eyebrows', 'eyebrow009'); hs.append(part('brow', proxy(eb['file'], p), 300, 'brow')); el_ = find('eyelashes', 'eyelashes01'); la_ = proxy(el_['file'], p); ey = e['p'][:, 1]; ec = (ey.min() + ey.max()) / 2; kf = [i for i, f in enumerate(la_['faces']) if la_['p'][f][:, 1].mean() > ec + .01]; la_['faces'] = [la_['faces'][i] for i in kf]; la_['fuv'] = [la_['fuv'][i] for i in kf]; hs.append(part('lash', la_, 300, 'lash'))
# short strand cards: sides lie flat, the top stands up and is swept back
rg = np.random.default_rng(11); hd_ = [tuple(int(i) for i in f) for f in B['faces'] if O[f][:, 1].min() > 6]; ht = BVHTree.FromPolygons([tuple(v) for v in bl(p)], hd_); cen = bl(hc[None])[0]; P = []; F2 = []; U2 = []; cards = 0; tries = 0
NC, NF = 1040, 110        # the last NF make the ragged little fringe
while cards < NC + NF and tries < 60000:
    tries += 1; fg = cards >= NC; d = rg.normal(0, 1, 3) if not fg else np.array([rg.uniform(-1, 1), -1.15, rg.uniform(.35, 1.1)]); d /= np.linalg.norm(d); hit, n, _, _ = ht.ray_cast(Vector(cen + d * .3), Vector(-d), .4)
    if hit is None: continue
    x, y, z = back(np.array([hit[0] * 10, hit[2] * 10, -hit[1] * 10])); hl = hairline(x, z)
    if y < hl + .02 or abs(x) > .84 or (y < 7.86 and rg.random() < .35): continue
    if fg and (y > hl + .11 or z < .62): continue
    T = np.clip((y - 7.82) / .38, 0, 1); T = T * T * (3 - 2 * T); fr = np.clip((z - .55) / .7, 0, 1)
    if (y < 7.75 and z > .72 and not fg): continue
    L = .0085 + T * (.009 + .011 * fr) + rg.uniform(-.003, .005); n = np.array(d) * .7 + np.array(n) * .3; n /= np.linalg.norm(n)
    flow = np.array([np.sign(x) * .10 * T + rg.normal(0, .30), .55 + .40 * T, -(1 - T) * .85]); flow = np.array([rg.normal(0, .35), -.25, -1.]) if fg else flow; L = rg.uniform(.012, .019) if fg else L; flow -= n * (flow @ n); flow /= np.linalg.norm(flow); side = np.cross(n, flow); wd = rg.uniform(.0042, .0070); K = 3 if T > .3 else 2; b0 = len(P); tl = rg.integers(0, 8)
    stand = .22 if fg else .12 + T * (.16 + .36 * fr); pt = np.array(hit) + n * (.001 + .004 * T); di = n * stand + flow * (1 - .55 * T * fr); di /= np.linalg.norm(di)
    for k in range(K + 1):
        t = k / K; ww = wd * (1 - .3 * t); P += [pt - side * ww, pt + side * ww]; U2 += [[tl / 8 + .004, 1 - t], [(tl + 1) / 8 - .004, 1 - t]]; di = di + flow * (.30 + .18 * T) - n * .06; di /= np.linalg.norm(di); pt = pt + di * L / K
        if k: f_ = [b0 + 2 * k - 2, b0 + 2 * k - 1, b0 + 2 * k + 1, b0 + 2 * k]; F2.append(f_ if np.cross(P[f_[1]] - P[f_[0]], P[f_[2]] - P[f_[0]]) @ (P[f_[0]] - cen) > 0 else f_[::-1])
    cards += 1
print('cards', cards, tries); wq = np.zeros((len(P), NR)); wq[:, RN.index('head')] = 1; hs.append(low(obj('cards', np.array(P), F2, wq, F2, place(np.array(U2), 'card')), 99999))
for ob in hs: print(ob.name, len(ob.data.polygons), end=' | ')
print()
def arrays(obs):
    out = []
    for k, ob in enumerate(obs):
        me = ob.data; n = len(me.loops); lv = np.zeros(n, 'i4'); me.loops.foreach_get('vertex_index', lv); P = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', P); N = np.zeros(len(P), 'f4'); me.vertices.foreach_get('normal', N); U = np.zeros(n * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', U)
        w = np.zeros((len(me.vertices), NR), 'f4'); t = np.zeros(len(w), 'f4')
        for a in me.attributes:
            if a.name[0] == 'w' and a.name[1:].isdigit(): a.data.foreach_get('value', t); w[:, int(a.name[1:])] = t
        ls = np.zeros(len(me.polygons), 'i4'); me.polygons.foreach_get('loop_start', ls); ix = (ls[:, None] + np.arange(3)).ravel(); out.append((P.reshape(-1, 3)[lv][ix], N.reshape(-1, 3)[lv][ix], U.reshape(-1, 2)[ix], w[lv][ix], np.full(len(ix), k)))
    return [np.concatenate(x) for x in zip(*out)]
ONM = [o_.name for o_ in obs]; man_, hair_ = arrays(obs), arrays(hs); r_ = hair_[0] - cen; r_ /= np.linalg.norm(r_, axis=1, keepdims=True); m_ = (hair_[4] == 0) | (hair_[4] == 3); hair_[1][m_] = r_[m_] * .8 + hair_[1][m_] * np.sign((hair_[1][m_] * r_[m_]).sum(1, keepdims=True)) * .35; hair_[1][:] /= np.linalg.norm(hair_[1], axis=1, keepdims=True); y0 = man_[0][:, 2].min(); bm_ = B; vn2 = np.zeros_like(p); HF = head['faces'] + nf
for f in HF:
    k = np.cross(p[f[2]] - p[f[0]], p[f[3]] - p[f[1]])
    for i in f: vn2[i] += k
vn2 /= np.maximum(np.linalg.norm(vn2, axis=1, keepdims=True), 1e-9); from scipy.spatial import cKDTree; use = np.unique(np.concatenate(HF)); m_ = np.isin(man_[4], [i for i, o_ in enumerate(ONM) if o_ in ('head', 'neck')]); dd, ii = cKDTree(bl(p[use])).query(man_[0][m_], k=16); hn = bl(vn2[use])[ii] * 10; hn /= np.maximum(np.linalg.norm(hn, axis=2, keepdims=True), 1e-9); ok = (hn * man_[1][m_][:, None]).sum(2) > .35; ww = np.where(ok & (np.cumsum(ok, 1) <= 3), 1 / (dd + 1e-5), 0); nn = (hn * ww[..., None]).sum(1) + man_[1][m_] * 1e-3  # only points that face the same way: the inside of the lips lies close behind the skin; man_[1][m_] = nn / np.linalg.norm(nn, axis=1, keepdims=True)
print('sole', y0, 'height', hair_[0][:, 2].max() - y0)
g = GLB(); JP = {r[0]: J[r[2] + '____head'] * .1 - [0, y0, 0] for r in RIG}; JP['hips'] = JP['hips'] * [0, 1, 1]; EX = {k: J[f'{b}____{e}'] * .1 - [0, y0, 0] for k, b, e in [('tipL', 'finger3-3.L', 'tail'), ('tipR', 'finger3-3.R', 'tail'), ('ttL', 'finger1-3.L', 'tail'), ('ttR', 'finger1-3.R', 'tail'), ('toeEndL', 'toe3-1.L', 'tail'), ('toeEndR', 'toe3-1.R', 'tail'), ('crown', 'head', 'tail'), ('idxL', 'finger2-1.L', 'head'), ('idxR', 'finger2-1.R', 'head'), ('pinL', 'finger5-1.L', 'head'), ('pinR', 'finger5-1.R', 'head')]}
def prim(name, a):
    P, N, U, w, _ = a; P = np.stack([P[:, 0], P[:, 2] - y0, -P[:, 1]], 1); N = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); U = np.stack([U[:, 0], 1 - U[:, 1]], 1); j = np.argsort(-w, 1)[:, :4]; w4 = np.take_along_axis(w, j, 1); w4[w4 < .02] = 0; w4 /= w4.sum(1, keepdims=True); (P, N, U, j, w4), ix = weld([P, N, U, j.astype('f4'), w4]); print(name, 'tris', len(ix) // 3, 'verts', len(P)); return g.prim(name, P, N, ix, U, joints=j, weights=w4)
X = dict(joints={n: [round(float(x), 4) for x in v] for n, v in {**JP}.items()}, ends={n: [round(float(x), 4) for x in v] for n, v in EX.items()}, rig=[[a, b] for a, b, *_ in RIG]); g.node('man', [prim('man', man_)], extras=X); hair_[2][:, 0] *= 2; kb = np.repeat((hair_[4][::3] != 1) & (hair_[4][::3] != 2), 3); g.node('manhair', [prim('manhair', [x[kb] for x in hair_])]); g.save(SCRATCH + '/hero_raw.glb')
fe = c['hp']; np.savez(SCRATCH + '/hero_geo.npz', P=man_[0], N=man_[1], U=man_[2], K=man_[4], names=[o.name for o in obs], y0=y0, hP=hair_[0], hU=hair_[2], hN=hair_[1], hK=hair_[4])
if QUICK: sys.exit()
# ---- baking
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False
def target_img(ob, name):
    im = bpy.data.images.new(name, A, A, float_buffer=True, is_data=True); m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; ob.data.materials.clear(); ob.data.materials.append(m); return im
def px(im): a = np.zeros(A * A * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(A, A, 4)[::-1]
im = target_img(cl, 'nor'); hi.data.materials.append(bpy.data.materials.new('h')); only(hi, cl)
for ob in obs + hs: ob.hide_render = ob is not cl
bpy.ops.object.bake(type='NORMAL', use_selected_to_active=True, cage_extrusion=.010, max_ray_distance=.03, margin=6); nor = px(im); print('normal %.0fs' % (time.time() - T0))
hi.hide_render = True
for ob in obs + hs: ob.hide_render = False
for ob in hs: ob.hide_render = True
sc.world = bpy.data.worlds.new('w'); sc.cycles.samples = 24; only(*obs); bpy.ops.object.join(); al = bpy.context.view_layer.objects.active; im = target_img(al, 'ao'); sc.world.light_settings.distance = .22; only(al); bpy.ops.object.bake(type='AO', margin=6); ao = px(im)
np.savez_compressed(SCRATCH + '/hero_bake.npz', nor=(np.clip(nor[..., :3], 0, 1) * 255 + .5).astype('u1'), ao=(np.clip(ao[..., 0], 0, 1) * 255).astype('u1')); print('ao %.0fs' % (time.time() - T0))
