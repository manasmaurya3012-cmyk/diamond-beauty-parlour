"""Street furniture and trees for the city, one shared material -> assets/kit.gltf.json"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kitlib import *
import pickle, random; reset(); G = GLB(); R = random.Random(2); RX = lambda a: Matrix.Rotation(a, 3, 'X')
for a in (('green', (.030, .085, .062), .42), ('cream', (.80, .70, .50), .5), ('iron', (.018, .018, .019), .5), ('steel', (.30, .31, .31), .5), ('yellow', (.62, .36, .025), .45), ('blackp', (.012, .012, .013), .55), ('red', (1, .03, .015), .3), ('amber', (1, .42, .02), .3), ('go', (.03, 1, .32), .3), ('wood', (.17, .095, .050), .75), ('tank', (.20, .135, .085), .9), ('tankr', (.10, .09, .085), .9), ('conc', (.36, .35, .33), .9), ('hyd', (.30, .03, .02), .45), ('silverp', (.45, .45, .43), .5), ('mail', (.02, .06, .20), .45), ('blue', (.03, .12, .42), .8), ('gold', (.75, .42, .04), .8), ('fe', (.030, .028, .028), .6), ('bark', (.105, .080, .060), .95), ('chrome', (.7, .7, .7), .25, 1)): surf(*a)
def out(name, obs, dist=.4, tris=None, n=32, k=.85):
    o = join(obs, name); (dec(o, tris) if tris else 0); ao(o, dist, n); G.node(name, [prim(G, o, aok=k)]); return o
# ---- park lantern: fluted green post, cream glass, dark cap
def lamp(s): return [lathe([(.30, 0), (.30, .10), (.24, .16), (.22, .62), (.25, .68), (.16, .80), (.125, 1.0), (.105, 1.25), (.115, 1.30), (.085, 1.36), (.062, 3.05), (.095, 3.10), (.095, 3.16), (.06, 3.22), (.12, 3.34), (.165, 3.40), (.165, 3.44)], 'green', (0, 0, 0), 'Z', s), lathe([(.125, 3.44), (.205, 3.92), (.21, 3.95)], 'cream', (0, 0, 0), 'Z', max(6, s // 2)), lathe([(.235, 3.93), (.235, 3.97), (.17, 4.06), (.09, 4.15), (.05, 4.20), (.065, 4.25), (.02, 4.32), (0, 4.42)], 'iron', (0, 0, 0), 'Z', s)]
L = lamp(16) + [box((.018, .018, .52), (.165 * math.cos(a), .165 * math.sin(a), 3.69), 'green', 0, 1, Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(.15, 3, 'Y')) for a in [k * math.pi / 4 for k in range(8)]] + [tube([(.10 * math.cos(a), .10 * math.sin(a), 1.3), (.066 * math.cos(a), .066 * math.sin(a), 3.0)], .012, 'green', 4, 1) for a in [k * math.pi / 4 for k in range(8)]]
out('lamp', L); out('lamp_lo', lamp(6))
# ---- avenue lamp: tall pole with a curved arm along +x
def pole(s): return [lathe([(.17, 0), (.17, .7), (.11, .78), (.10, 2.2), (.07, 8.2), (0, 8.25)], 'steel', (0, 0, 0), 'Z', s), tube([(0, 0, 7.6), (.5, 0, 8.4), (1.5, 0, 8.75), (2.5, 0, 8.72)], .04, 'steel', 6 if s > 6 else 3, 4 if s > 6 else 2), box((.62, .24, .11), (2.75, 0, 8.70), 'steel', .03, 1), box((.40, .17, .03), (2.78, 0, 8.63), 'cream', 0, 1)]
out('pole', pole(12)); out('pole_lo', pole(5))
# ---- traffic signals: post, arm (length 1 along +x, stretched), and a head whose lenses are told apart by colour
def post(s): return [lathe([(.20, 0), (.20, .55), (.13, .66), (.12, 3.0), (.085, 6.3), (0, 6.38)], 'steel', (0, 0, 0), 'Z', s)]
out('sigpost', post(12) + [box((.34, .26, .34), (0, -.16, 2.45), 'blackp', .03, 1), box((.09, .01, .16), (-.07, -.295, 2.45), 'red', 0, 1), box((.95, .03, .22), (.52, 0, 3.55), 'green', .01, 1)]); out('sigarm', [tube([(0, 0, 5.75), (.12, 0, 5.98), (1, 0, 6.12)], .05, 'steel', 6, 3, radii=[.065, .055, .035]), tube([(0, 0, 6.32), (.5, 0, 6.18)], .015, 'steel', 4, 1)])
def head(s):
    o = [box((.34, .20, 1.04), (0, 0, 0), 'yellow', .03, 1 if s > 8 else 1)]
    for k, c in enumerate(('red', 'amber', 'go')):
        z = .34 - k * .34; o.append(lathe([(.135, -.105), (.12, -.115), (0, -.122)][::-1] if 0 else [(0, .122), (.12, .115), (.135, .100)], c, (0, 0, z), (0, -1, 0), s))
        bm = bmesh.new(); V = [[bm.verts.new((.15 * math.cos(a), -.10 - d, z + .15 * math.sin(a))) for a in lin_a] for d, lin_a in ((0, [math.radians(-20 + 220 * i / 8) for i in range(9)]), (.21, [math.radians(10 + 160 * i / 8) for i in range(9)]))]
        for i in range(8): bm.faces.new((V[0][i], V[0][i + 1], V[1][i + 1], V[1][i])); 
        for i in range(8): q = [bm.verts.new(v.co * 1) for v in (V[0][i], V[1][i], V[1][i + 1], V[0][i + 1])]; bm.faces.new(q)
        o.append(from_bm('v', bm, 'yellow'))
    return o
out('sighead', head(12), .15, k=.6)
# ---- bench, bin, hydrant, post box, cart
o = [box((1.9, .085, .035), (0, -.20 + k * .105, .45), 'wood', .008, 1) for k in range(4)] + [box((1.9, .03, .085), (0, .235 + k * .02, .56 + k * .115), 'wood', .008, 1) for k in range(3)]
for x in (-.85, 0, .85): o += [tube([(x, -.25, 0), (x, -.22, .42), (x, .2, .42), (x, .30, .88)], .022, 'iron', 6, 4), tube([(x, .22, 0), (x, .14, .42)], .022, 'iron', 6, 1), tube([(x, -.22, .42), (x, -.24, .66), (x, .05, .68), (x, .24, .64)], .016, 'iron', 5, 3)]
out('bench', o, .25)
o = [lathe([(.27, .06), (.30, .92), (.33, .95), (.33, 1.0), (.27, 1.02), (.18, .96)], 'iron', (0, 0, 0), 'Z', 14), lathe([(.25, 0), (.25, .06)], 'iron', (0, 0, 0), 'Z', 14), lathe([(.24, .98), (.10, 1.10), (0, 1.12)], 'green', (0, 0, 0), 'Z', 12)] + [tube([(.29 * math.cos(a), .29 * math.sin(a), .1), (.318 * math.cos(a), .318 * math.sin(a), .92)], .013, 'green', 4, 1) for a in [k * math.pi / 9 for k in range(18)]]; out('can', o, .25)
o = [lathe([(.17, 0), (.17, .05), (.12, .09), (.11, .50), (.14, .54), (.14, .58), (.11, .62), (.08, .72), (.03, .76), (.03, .80), (0, .81)], 'hyd', (0, 0, 0), 'Z', 14), lathe([(.055, 0), (.055, .16), (.07, .165), (.07, .20), (0, .205)], 'silverp', (.0, 0, .40), (1, 0, 0), 10), lathe([(.055, 0), (.055, .16), (.07, .165), (.07, .20), (0, .205)], 'silverp', (0, 0, .40), (-1, 0, 0), 10), lathe([(.07, 0), (.07, .15), (.09, .155), (.09, .20), (0, .21)], 'silverp', (0, 0, .36), (0, -1, 0), 10)]; out('hydrant', o, .2)
o = [box((.52, .52, .95), (0, 0, .70), 'mail', .03, 2), lathe([(.26, -.26), (.26, .26)], 'mail', (0, 0, 1.17), 'X', 20), lathe([(0, .26), (.26, .26)], 'mail', (0, 0, 1.17), 'X', 20), lathe([(.26, -.26), (0, -.26)], 'mail', (0, 0, 1.17), 'X', 20), box((.40, .02, .05), (0, -.262, 1.12), 'blackp', .004, 1)] + [box((.05, .05, .24), (x, y, .12), 'mail', 0, 1) for x in (-.22, .22) for y in (-.22, .22)]; out('box', o)
o = [box((1.7, .95, .85), (0, 0, .82), 'silverp', .03, 2), box((1.8, 1.05, .05), (0, 0, 1.27), 'chrome', .01, 1), box((1.72, .02, .50), (0, -.485, .86), 'blue', .01, 1), box((1.5, .02, .12), (0, -.50, .98), 'gold', 0, 1), tube([(.55, 0, 1.2), (.55, 0, 2.45)], .02, 'silverp', 6, 1), box((.5, .5, .3), (-.45, .05, 1.45), 'chrome', .03, 1)] + [lathe([(.26, -.05), (.28, 0), (.26, .05)], 'blackp', (s * .5, y, .28), 'Y', 14) for s in (-1, 1) for y in (-.5, .5)]
bm = bmesh.new(); N = 16; c_ = bm.verts.new((.55, 0, 2.72)); r1 = [bm.verts.new((.55 + .75 * math.cos(2 * math.pi * k / N), .75 * math.sin(2 * math.pi * k / N), 2.56)) for k in range(N)]; r2 = [bm.verts.new((.55 + 1.35 * math.cos(2 * math.pi * k / N), 1.35 * math.sin(2 * math.pi * k / N), 2.22)) for k in range(N)]; r3 = [bm.verts.new((.55 + 1.36 * math.cos(2 * math.pi * k / N), 1.36 * math.sin(2 * math.pi * k / N), 2.04)) for k in range(N)]; me = bpy.data.meshes.new('u'); F = []
for k in range(N): j = (k + 1) % N; F += [(bm.faces.new((c_, r1[k], r1[j])), k), (bm.faces.new((r1[k], r2[k], r2[j], r1[j])), k), (bm.faces.new((r2[k], r3[k], r3[j], r2[j])), k)]
for f, k in F: f.material_index = (k // 2) % 2
bm.normal_update(); u = from_bm('umb', bm, 'blue'); u.data.materials.append(mat('gold')); u2 = copy(u, 'umb2'); u2.data.flip_normals(); out('cart', o + [u, u2], .5)
# ---- roof tank, fire escape (one storey, 3.2 m), roof hut
def tank(s): return [lathe([(1.55, 2.6), (1.48, 5.9), (1.62, 5.92), (.06, 7.1), (0, 7.1)], 'tank', (0, 0, 0), 'Z', s), lathe([(0, 2.55), (1.55, 2.6)], 'tankr', (0, 0, 0), 'Z', s)] + [box((.12, .12, 2.7), (x, y, 1.3), 'iron', 0, 1) for x in (-1, 1) for y in (-1, 1)] + ([lathe([(1.57 - .014 * k, 3.0 + k * .7), (1.57 - .014 * k, 3.05 + k * .7)], 'iron', (0, 0, 0), 'Z', s) for k in range(4)] if s > 9 else [])
out('tank', tank(16), 1); out('tank_lo', tank(7), 1)
def fire(det):      # x along the wall 0..4.4, out towards -y
    W, D, H = 4.4, 1.1, 3.3; b = 'fe'; o = [box((W, D, .05), (W / 2, -D / 2, 0), b, 0, 1)]
    for z in (.5, .95): o += [box((W, .035, .035), (W / 2, -D, z), b, 0, 1)] + [box((.035, D, .035), (x, -D / 2, z), b, 0, 1) for x in (0, W)]
    for k in range(23 if det else 8): n = 22 if det else 7; o.append(box((.02 if det else .035, .02, .95), (W * k / n, -D, .47), b, 0, 1))
    for d in ((-.32, -.86) if det else (-.6,)): o.append(box((.035, .035 if det else .5, math.hypot(W - 1.4, H) if det else math.hypot(W - 1.4, H)), (W / 2, d, H / 2), b, 0, 1, Matrix.Rotation(math.atan2(W - 1.4, H), 3, 'Y')))
    if det: o += [box((.24, .5, .025), (.7 + (W - 1.4) * k / 11, -.59, H * k / 11), b, 0, 1) for k in range(1, 11)]
    return o
out('fire', fire(1), .3, n=12, k=.5); out('fire_lo', fire(0), .3, n=12, k=.5)
# ---- cornice bracket, signs etc. are drawn by the city mesh itself. Trees:
D = pickle.load(open(SCRATCH + '/trees.pkl', 'rb'))
for i, t in enumerate(D):
    a = t['bark']; me = bpy.data.meshes.new('b'); (Pu,), ix = weld([a['p']]); me.from_pydata(Pu.tolist(), [], ix.reshape(-1, 3).tolist()); me.shade_smooth()
    for lv, tr, nc, sc in (('', 900, 230, 1.35), ('_mid', 200, 84, 2.1), ('_lo', 36, 26, 3.3)):
        ob = link('bark', me.copy(), 'bark'); dec(ob, tr); (ao(ob, .5, 12)); pr = [prim(G, ob)]; C = random.Random(i).sample(t['cards'], nc); P, N, U, K = [], [], [], []
        for c, ax, ay, n, dep, v, br in C:
            c, ax, ay = np.array(c), np.array(ax) * sc, np.array(ay) * sc; c = np.array(t['c']) + (c - np.array(t['c'])) * (1 - .05 * sc); q = [c - ax - ay, c + ax - ay, c + ax + ay, c - ax + ay]; P += [q[j] for j in (0, 1, 2, 0, 2, 3)]; N += [n] * 6; u = [(v * .5, 0), (v * .5 + .5, 0), (v * .5 + .5, 1), (v * .5, 1)]; U += [u[j] for j in (0, 1, 2, 0, 2, 3)]; K += [(br * .5, .35 + .65 * dep, 0, 1)] * 6
        P, N, U, K = zup2yup(np.array(P)).astype('f4'), zup2yup(np.array(N)), np.array(U, 'f4'), np.array(K); cl, ix2 = weld([P, np.concatenate([np.round(N * 127), np.zeros((len(N), 1))], 1).astype('f4'), np.round(K * 255).astype('f4'), U]); pr.append(dict(attributes=dict(POSITION=G.add(cl[0], mm=True), NORMAL=G.add(cl[1].astype('i1'), norm=True), COLOR_0=G.add(cl[2].astype('u1'), norm=True), TEXCOORD_0=G.add(cl[3])), indices=G.add(ix2.astype('u2'), 34963), material=G.mat('leaf'))); G.node(f'tree{i}{lv}', pr)
G.save(SCRATCH + '/kit.glb'); tojson(SCRATCH + '/kit.glb', 'kit'); print('tris', G.tris)
