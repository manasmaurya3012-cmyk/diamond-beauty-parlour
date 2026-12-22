"""Zip hoodie for the player: cut from MakeHuman's helper surface, then draped on the body with Blender's cloth solver.
Writes hero_cloth.npz (high detail meshes with skin weights) for hero.py."""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from hero_man import *
import bpy, bmesh
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; T0 = time.time()
p = man(); J = joints(p); F = [tuple(f) for f in GROUPS['helper-tights']]
DY = J['pelvis.L____head'][1] - .73; HEM, NECK = .02 + DY, J['neck01____head'][1] - .02; J0 = joints(POS0); CUT = .56        # sleeves are pushed up: they end this far down the forearm
O = POS0
leg = W[:, [i for i, n in enumerate(BN) if n.startswith(('upperleg', 'lowerleg', 'foot', 'toe'))]].sum(1); handw = W[:, [i for i, n in enumerate(BN) if n.startswith(('finger', 'metac'))]].sum(1)
wr = {s: J[f'wrist.{s}____head'] for s in 'LR'}; el = {s: J[f'lowerarm01.{s}____head'] for s in 'LR'}
def along(q, s): d = wr[s] - el[s]; return ((q - el[s]) @ d) / (d @ d)          # 1 at the wrist
def keep(f):
    q = p[list(f)]; c = q.mean(0); s = 'L' if c[0] > 0 else 'R'
    c0 = O[list(f)].mean(0)
    if abs(c0[0]) > 2.4: return along(c, s) < CUT
    return .02 < c0[1] < J0['neck01____head'][1] - .02
fs = [f for f in F if keep(f)]; q = p.copy(); n = np.zeros_like(q)
for f in fs:
    a = q[list(f)]; k = np.cross(a[2] - a[0], a[3] - a[1])
    for i in f: n[i] += k
n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
arm = np.clip((np.abs(O[:, 0]) - 1.9) / .8, 0, 1); q += n * (.17 * (1 - arm) + .13 * arm)[:, None]
fr = np.clip((O[:, 2] - .05) / .55, 0, 1) ** .7; h = np.clip((O[:, 1] - .02) / (J0['neck01____head'][1] - .04), 0, 1); gap = np.where(h < .62, .42 + .42 * h / .62, .84 - .30 * (h - .62) / .38)
# open the zip: centre-line vertices are doubled, one for each side
x = np.abs(O[:, 0]); side = np.sign(np.where(x < .03, 1, q[:, 0])); mid = {}; W2 = [W]; Q2 = [q]
for k, f in enumerate(fs):
    if O[list(f)][:, 2].mean() > .2 and O[list(f)][:, 0].mean() < 0:
        g = list(f)
        for j, i in enumerate(f):
            if abs(p[i, 0]) < .03 and abs(p[i, 1]) < 9: g[j] = mid.setdefault(i, NV + len(mid))
        fs[k] = tuple(g)
ix = np.array(list(mid)); q[:, 0] += np.where(x < 2, side * fr * gap * (1 - x / 2.0), 0); dup = q[ix].copy(); dup[:, 0] *= -1; q = np.concatenate([q, dup]); WA = np.concatenate([W, W[ix]])
def mesh(name, P, faces, WW=None):
    used = np.unique(np.concatenate([np.asarray(f) for f in faces])); mp = -np.ones(len(P), int); mp[used] = np.arange(len(used)); me = bpy.data.meshes.new(name)
    me.from_pydata(bl(P[used]).tolist(), [], [tuple(int(mp[i]) for i in f) for f in faces]); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    if WW is not None:
        for b in range(len(BN)):
            if WW[used, b].max() > 1e-4: me.attributes.new(f'w{b}', 'FLOAT', 'POINT').data.foreach_set('value', WW[used, b].astype('f4'))
    return ob
def apply_sub(ob, lv):
    m = ob.modifiers.new('s', 'SUBSURF'); m.levels = lv; m.subdivision_type = 'CATMULL_CLARK'; me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = me
def read(ob):
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', P); return P.reshape(-1, 3), [tuple(f.vertices) for f in me.polygons]
def weights(me):
    w = np.zeros((len(me.vertices), len(BN)), 'f4'); t = np.zeros(len(me.vertices), 'f4')
    for a in me.attributes:
        if a.name[0] == 'w' and a.name[1:].isdigit(): a.data.foreach_get('value', t); w[:, int(a.name[1:])] = t
    return w
# what the cloth lies on: the t-shirt and jeans, plus the bare neck and arms
o = proxy(find('outfits', 'male_casualsuit04')['file'], p); o0 = proxy(find('outfits', 'male_casualsuit04')['file'], POS0)['p']; col = mesh('body', np.concatenate([p, o['p']]), [f for f in body(p, [], [0, 1, 2, 4, 5, 6])['faces']] + [f + len(p) for f in o['faces'] if np.abs(o0[f][:, 0]).max() < 1.75 or o0[f][:, 1].max() < 1]); col.modifiers.new('c', 'COLLISION'); col.collision.thickness_outer = .004; col.collision.cloth_friction = 12; col.collision.use_culling = False
ob = mesh('hoodie', q, fs, WA); apply_sub(ob, 2); me = ob.data
# start clear of everything underneath
from mathutils.bvhtree import BVHTree
from mathutils import Vector
tree = BVHTree.FromObject(col, bpy.context.evaluated_depsgraph_get()); nb = [[] for _ in me.vertices]; [(nb[a].append(b), nb[b].append(a)) for a, b in (e.vertices for e in me.edges)]
V = np.array([v.co for v in me.vertices]); fix = np.zeros(len(V), bool)
def clear(V, m, rounds=6):
    for it in range(rounds):
        push = 0
        for i, v in enumerate(V):
            l, nn, _, _ = tree.find_nearest(Vector(v))
            d = (Vector(v) - l).dot(nn)
            if d < m: V[i] = l + nn * m if d > -.001 else np.array(l) + np.array(nn) * m; fix[i] = True; push += 1
        if it < rounds - 1: S2 = np.array([V[a].mean(0) for a in nb]); V = np.where(fix[:, None], V * .5 + S2 * .5, V)
    for it in range(3): S2 = np.array([V[a].mean(0) for a in nb]); V = V * .5 + S2 * .5
    print('pushed', push); return V
me.vertices.foreach_set('co', clear(V, .011).astype('f4').ravel()); me.update(); P0, FH = read(ob); mh = np.stack([P0[:, 0], P0[:, 2], -P0[:, 1]], 1) * 10
print('cloth verts', len(P0), 'faces', len(FH)); cuff = np.zeros(len(P0))
for s, sg in (('L', 1), ('R', -1)): on = mh[:, 0] * sg > 2.4; cuff[on] = np.clip((along(mh, s)[on] - (CUT - .14)) / .05, 0, 1)
hem = np.clip((HEM + .72 - mh[:, 1]) / .12, 0, 1) * (np.abs(mh[:, 0]) < 2.4); rib = np.maximum(cuff, hem)
g = ob.vertex_groups.new(name='rib'); [g.add([i], float(v), 'REPLACE') for i, v in enumerate(rib) if v > 0]
hold = np.clip((mh[:, 1] - (NECK - .34)) / .15, 0, 1) * (np.abs(mh[:, 0]) < 1.4); hold = np.maximum(hold, np.where(cuff > .99, .0, 0)); g = ob.vertex_groups.new(name='pin'); [g.add([i], float(v), 'REPLACE') for i, v in enumerate(hold) if v > 0]
def cloth(ob, pin, shrink=None, frames=45, press=0, bend=.5, lo=-.05, hi=.12, selfc=False):
    c = ob.modifiers.new('cl', 'CLOTH'); s = c.settings; s.quality = 7; s.mass = .25; s.air_damping = 1.5; s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness = 4; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = 6; s.bending_damping = .6; s.vertex_group_mass = pin; s.pin_stiffness = 2
    if shrink: s.vertex_group_shrink = shrink
    s.shrink_min = lo; s.shrink_max = hi
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    cs = c.collision_settings; cs.use_collision = True; cs.distance_min = .005; cs.collision_quality = 3; cs.use_self_collision = selfc; cs.self_distance_min = .004
    c.point_cache.frame_start = 1; c.point_cache.frame_end = frames; sc.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    P, FF = read(ob); print(ob.name, 'draped %.0fs' % (time.time() - T0), 'moved cm', (np.linalg.norm(P - np.array([v.co for v in ob.data.vertices]), axis=1).mean() * 100).round(2)); return P, FF
def calm(P, F, nb, base):                         # iron out the odd spike the solver leaves
    for it in range(12):
        S2 = np.array([P[a].mean(0) if a else P[i] for i, a in enumerate(nb)]); bad = np.linalg.norm(P - S2, axis=1) > base; P[bad] = S2[bad]
    print('ironed', bad.sum()); return P
import os; CF = SCRATCH + '/hero_body_cloth.npz'
if '--hood' in sys.argv and os.path.exists(CF): d = np.load(CF); PH, FH = d['P'], [tuple(f) for f in d['F']]
else: PH, FH = cloth(ob, 'pin', 'rib', 36, bend=1.2, lo=-.045, hi=.10); PH = calm(PH, FH, nb, .0045); np.savez(CF, P=PH, F=np.array(FH))
WH = weights(me)
ob.modifiers.clear(); ob.data.vertices.foreach_set('co', PH.ravel()); ob.data.update(); ob.modifiers.new('c', 'COLLISION'); ob.collision.thickness_outer = .004; ob.collision.cloth_friction = 15
# hood, folded down behind the neck: a pouch sewn along the neckline
c0 = J['neck01____head']; A = 61; B = 35; ring = np.linspace(-2.62, 2.62, A); Hp = []; cy = -c0[2] * .1 + .005; ht = BVHTree.FromPolygons([tuple(v) for v in PH], [tuple(int(i) for i in f) for f in FH]); prof = []
for t in ring:                                  # t = 0 at the back; the garment's outline going down from the neckline in that direction
    d = np.array([np.sin(t), np.cos(t)]); pts = []
    for z in np.arange(NECK * .1 + .02, NECK * .1 - .24, -.004):
        l = ht.ray_cast(Vector((0, cy, z)), Vector((d[0], d[1], 0)), .45)[0]
        if l is not None: pts.append([np.hypot(l[0], l[1] - cy), z])
    if len(pts) < 20: prof.append(None); continue
    pts = np.array(pts); pts[:, 0] = np.maximum.accumulate(pts[:, 0]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; g = np.linspace(0, .22, 60); prof.append(np.stack([np.interp(g, L, pts[:, 0]), np.interp(g, L, pts[:, 1])], 1))
ok = [i for i, q in enumerate(prof) if q is not None]; print('profiles', len(ok)); prof = np.array([prof[min(ok, key=lambda j: abs(j - i))] for i in range(A)])
for it in range(6): prof[1:-1] = prof[1:-1] * .5 + (prof[:-2] + prof[2:]) * .25; prof[:, 1:-1] = prof[:, 1:-1] * .5 + (prof[:, :-2] + prof[:, 2:]) * .25
def at(k, L): q = prof[k]; f = np.clip(L / .22 * 59, 0, 58.99); i = int(f); v = q[i] + (q[i + 1] - q[i]) * (f - i); tg = q[min(59, i + 3)] - q[max(0, i - 3)]; tg /= np.linalg.norm(tg); return v, np.array([-tg[1], tg[0]])
for k, t in enumerate(ring):
    d = np.array([np.sin(t), np.cos(t)]); bk = np.clip((np.cos(t) + .80) / 1.8, 0, 1); dep = .024 + .131 * bk ** 2; th = .012 + .050 * bk; up = .008 + .030 * bk
    for s in np.linspace(0, 1, B):               # neckline -> down the back -> round the fold -> up to the open rim
        if s < .36: u = s / .36; v, n2 = at(k, dep * u); v = v + n2 * (.009 * min(1, u * 4) + .004)
        elif s < .52: u = (s - .36) / .16; v, n2 = at(k, dep + .012 * np.sin(np.pi * u)); v = v + n2 * (.013 + th * (1 - np.cos(np.pi * u)) / 2)
        else:
            u = (s - .52) / .48; L = dep - (dep + up) * u; v, n2 = at(k, max(0, L)); n2 = n2 * (1 - u * .3) + np.array([0, 1]) * .3 * u; v = v + n2 * (.013 + th * (1 - .25 * u ** 2)) + np.array([-.10, 1]) * max(0, -L)
        Hp.append([d[0] * v[0], cy + d[1] * v[0], v[1]])
Hp = np.array(Hp); r = np.random.default_rng(3); Hp += r.normal(0, .0004, Hp.shape); fh = [(a * B + b, a * B + b + 1, (a + 1) * B + b + 1, (a + 1) * B + b) for a in range(A - 1) for b in range(B - 1)]
me2 = bpy.data.meshes.new('hood'); me2.from_pydata(Hp.tolist(), [], fh); hd = bpy.data.objects.new('hood', me2); sc.collection.objects.link(hd); g = hd.vertex_groups.new(name='pin')
for a in range(A):
    e = abs(ring[a]) / 2.62; g.add([a * B, a * B + 1], 1, 'REPLACE')
    if e > .97: g.add([a * B + b for b in range(2, B)], .8, 'REPLACE')
sc.frame_set(1); PD, FD = cloth(hd, 'pin', None, 32, press=0, bend=2, lo=-.02, hi=0, selfc=False)
n2 = [[] for _ in PD]; [(n2[f[i]].append(f[(i + 1) % 4])) for f in FD for i in range(4)]; PD = calm(PD, FD, n2, .009)
np.savez(SCRATCH + '/hero_cloth.npz', hp=PH, hf=np.array(FH), hw=WH, rib=rib, dp=PD, df=np.array(FD), d0=Hp, ring=ring, B=B)
print('done %.0fs' % (time.time() - T0))
