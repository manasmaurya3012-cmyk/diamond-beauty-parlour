"""Gloved hands gripping the bar + forearms. -> scratch hands_raw.glb (three.js space, node 'hands')"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from human import *
p = macro('male', 'caucasian', 'young', .6, .5, .6) * .1; J = joints(p); reg = BASE['regions']
fv = BASE['faceVerts'].reshape(-1, 4); fu = BASE['faceUVs'].reshape(-1, 4); uv0 = BASE['uvs'].reshape(-1, 2)
g = GLB(); prims = {}
def nrm(v): return v / np.linalg.norm(v)
def run(s):
    sg = 1 if s == 'L' else -1            # MakeHuman left is +x when facing +z; rider faces -z so L -> screen left
    jh = lambda b, e='head': J[BD[f'{b}.{s}'][e]]
    wrist = jh('wrist'); k2, k5, k3 = jh('finger2-1'), jh('finger5-1'), jh('finger3-1')
    d = nrm(k3 - wrist); across = k2 - k5; across = nrm(across - d * (across @ d))          # towards the index finger
    n = nrm(np.cross(d, across)) * 1.0
    tip = jh('finger1-3', 'tail')
    if n @ (tip - (k2 + wrist) / 2) < 0: n = -n                                              # palm side (thumb sits on it)
    rots = {}
    curl = np.cross(d, n)                                                                      # rotates d towards n
    for f, (a, b, c) in {2: (52, 72, 42), 3: (58, 76, 46), 4: (62, 78, 48), 5: (64, 74, 46)}.items():
        ax = nrm(curl)
        rots[f'finger{f}-1.{s}'] = rot(ax, a); rots[f'finger{f}-2.{s}'] = rot(ax, b); rots[f'finger{f}-3.{s}'] = rot(ax, c)
    # thumb folds under the bar towards the index
    t0 = nrm(jh('finger1-2') - jh('finger1-1')); goal = nrm(n * .80 + d * .62 + across * .25)
    ax = np.cross(t0, goal); ang = np.degrees(np.arccos(np.clip(t0 @ goal, -1, 1))); rots[f'finger1-1.{s}'] = rot(ax, ang * .75)
    ax2 = nrm(np.cross(goal, -across * .35 + d * .5 + n * .1)); rots[f'finger1-2.{s}'] = rot(ax2, 26); rots[f'finger1-3.{s}'] = rot(ax2, 30)
    # forearm bends at the wrist relative to the hand
    M = {}; 
    for b in ORDER:
        if not b.endswith('.' + s) or not (b.startswith('finger') or b.startswith('metac') or b.startswith('wrist')): continue
        par = BD[b]['parent']; P = M.get(par, np.eye(4)); L = np.eye(4)
        if b in rots: h = J[BD[b]['head']]; L[:3, :3] = rots[b]; L[:3, 3] = h - rots[b] @ h
        M[b] = P @ L
    # hand frame -> bar frame (three.js: x right, y up, -z forward)
    side = -1 if s == 'L' else 1
    out = nrm(np.array([.085 * side, -.004, .036])); grip = np.array([.262 * side, 1.07 + .0215, -(.50 - .046)]) + out * .058
    A = -out                                                                               # index side points to the stem
    fwd = np.array([0, -.30, -1.]); fwd = nrm(fwd - A * (fwd @ A)); dn = np.cross(fwd, A); dn = dn if dn[1] < 0 else -dn
    src = np.stack([d, across, n], 1); dst = np.stack([fwd, A, dn], 1); Rm = dst @ src.T
    if np.linalg.det(Rm) < 0: print('MIRROR', s)
    # grip centre in hand space: under the knuckles
    kc = (k2 + jh('finger3-1') + jh('finger4-1') + k5) / 4; gc = kc + d * .010 + n * .0295
    H = np.eye(4); H[:3, :3] = Rm; H[:3, 3] = grip - Rm @ gc
    el = J[BD[f'lowerarm01.{s}']['head']]; fa = nrm(el - wrist); w_t = Rm @ wrist + H[:3, 3]
    want = nrm(np.array([.30 * side, -.16, 1.])); cur = Rm @ fa; ax = np.cross(cur, want); an = np.degrees(np.arccos(np.clip(cur @ want, -1, 1)))
    F = np.eye(4); q = rot(ax, an); F[:3, :3] = q; F[:3, 3] = w_t - q @ w_t; F = F @ H
    Ma = np.stack([(H @ M[b]) if b in M else F for b in BN])
    ok = np.isin(reg[fv], [5, 6]).all(1) & (np.sign(p[fv][:, :, 0].mean(1)) == sg)
    near = (p[fv].mean(1) - el) @ (-fa); ok &= near > .035
    faces = fv[ok]; fuv = fu[ok]; q0 = skin(p, W, Ma)
    N = np.zeros_like(q0)
    for f in faces:
        c = np.cross(q0[f[2]] - q0[f[0]], q0[f[3]] - q0[f[1]]); N[f] += c
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    t = (p - wrist) @ fa                                                                    # distance up the forearm from the wrist
    def emit(name, sel, off, sub, tile):
        import bpy
        fs = faces[sel]; fq = fuv[sel]; P2 = q0 + N * (off(t)[:, None]); part = dict(p=P2, w=np.zeros((NV, 1)), faces=list(fs), fuv=list(fq), uv=uv0 * tile)
        # smooth with one level of subdivision through Blender
        me = bpy.data.meshes.new('x'); used = np.unique(fs); mp = -np.ones(NV, int); mp[used] = np.arange(len(used))
        me.from_pydata(P2[used].tolist(), [], mp[fs].tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', (uv0[fq.ravel()] * tile).astype('f4').ravel())
        for pl in me.polygons: pl.use_smooth = True
        ob = bpy.data.objects.new('x', me); bpy.context.scene.collection.objects.link(ob)
        if sub: m = ob.modifiers.new('s', 'SUBSURF'); m.levels = sub; m2 = ob.modifiers.new('d', 'DECIMATE'); m2.ratio = .42
        import bl; bl.modify(ob); a = bl.arrays(ob); d_ = list(a.values())[0]
        prims.setdefault(name, []).append(d_)
    ft = t[faces].mean(1)
    fing = lambda t: np.full_like(t, .0022)
    emit('glove', ft < .055, lambda t: np.where(t > .02, .0055 + .002 * np.sin(t * 900), .0020), 1, 14)
    emit('skin', (ft > .040) & (ft < .13), lambda t: t * 0, 0, 1)
    emit('sleeve', ft > .095, lambda t: .013 + .0028 * np.sin(t * 190 + 1) + .004 * np.exp(-((t - .10) / .008) ** 2), 1, 10)
for s in 'LR': run(s)
pr = []
for k, L in prims.items():
    P, N, U = (np.concatenate([d[q] for d in L]) for q in ('p', 'n', 'uv')); c, ix = weld([P, N, U]); print(k, len(ix) // 3, P.min(0).round(2), P.max(0).round(2)); pr.append(g.prim(k, c[0], c[1], ix, c[2]))
g.node('hands', pr); g.save(SCRATCH + '/hands_raw.glb')
