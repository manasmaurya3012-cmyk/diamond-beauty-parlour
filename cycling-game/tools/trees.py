"""Leaf-cluster card texture (rendered in Cycles) + street-tree skeletons with card placement -> scratch/trees.pkl"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; from bl import *
import pickle, random
def leaf_card(path, seed, res=512):
    reset(); R = random.Random(seed); sc = cycles(48, False); sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = res; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 1.7; l.angle = .3; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.5, .3, 0); col().objects.link(lo)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 1; co = bpy.data.objects.new('c', c); co.location = (0, 0, 5); col().objects.link(co); sc.camera = co
    pal = [(.62, .40, .035), (.70, .50, .05), (.48, .40, .05), (.30, .34, .05), (.74, .42, .04), (.55, .47, .07)]
    ms = []
    for i, p in enumerate(pal):
        m = bpy.data.materials.new(f'l{i}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*p, 1); b.inputs['Roughness'].default_value = .6; tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (*[min(1, x * 1.3) for x in p], 1); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0]); ms.append(m)
    tw = bpy.data.materials.new('twig'); tw.use_nodes = True; tw.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.09, .06, .04, 1)
    def leaf(p, a, L, tilt):
        W = L * R.uniform(.42, .56); bm = bmesh.new(); N = 6; rows = []
        for i in range(N + 1):
            t = i / N; hw = W * .5 * math.sin(math.pi * min(1, t ** .8 * .97 + .03)) ** .8; z = -.10 * L * (t - .3) ** 2 * 4; rows.append([bm.verts.new((-hw, t * L, z + hw * .45)), bm.verts.new((0, t * L, z)), bm.verts.new((hw, t * L, z + hw * .45))])
        for i in range(N): 
            for j in (0, 1): bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.transform(Matrix.Translation(p) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y')); o = from_bm('leaf', bm); o.data.materials.append(R.choice(ms))
    for k in range(10):
        a = R.uniform(-1.1, 1.1) + (k - 4.5) * .22; pts = [Vector((0, -.42, 0))]; L = R.uniform(.55, .8)
        for i in range(1, 6): t = i / 5; pts.append(Vector((math.sin(a) * L * t + R.uniform(-.02, .02), -.42 + math.cos(a * .8) * L * t * 1.05, R.uniform(-.03, .06))))
        o = tube(pts, .004, None, 5, 3, radii=[.008 * (1 - .75 * i / 5) for i in range(6)]); o.data.materials.append(tw)
        for i in range(26):
            t = R.uniform(.15, 1); j = min(4, int(t * 5)); p = pts[j].lerp(pts[j + 1], t * 5 - j) + Vector((0, 0, R.uniform(-.05, .08)))
            if abs(p.x) > .40 or p.y > .40: continue
            leaf(p, -a + R.choice((-1, 1)) * R.uniform(.5, 1.5), R.uniform(.062, .108), (R.uniform(-.7, .5), R.uniform(-.6, .6)))
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
def tree(seed, H=7.2, cards=430, spread=1.0):
    """returns bark arrays (tubes) and card quads (centre, axes, normal, depth 0..1)"""
    R = random.Random(seed); T = []; tips = []
    def branch(p, d, r, L, lv):
        n = 5; pts = [p]; q = p.copy(); dd = d.copy(); rr = [r]
        for i in range(n):
            dd = (dd + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.3, .7))) * (.10 if lv == 0 else .20)).normalized(); q = q + dd * L / n; pts.append(q.copy()); rr.append(r * (1 - .55 * (i + 1) / n) if lv else r * (1 - .35 * (i + 1) / n))
        T.append((pts, rr, (8, 5, 4, 3)[lv]))
        if lv >= 2: tips.extend([(pts[i], lv) for i in range(2, n + 1)])
        if lv < 3:
            k = (7, 4, 3)[lv]
            for i in range(k):
                t = R.uniform(.45 if lv == 0 else .3, 1); j = min(n - 1, int(t * n)); b = pts[j].lerp(pts[j + 1], t * n - j); az = i / k * 6.283 + R.uniform(-.5, .5); up = R.uniform(.55, 1.1) if lv == 0 else R.uniform(.1, .7)
                nd = (Vector((math.cos(az) * spread, math.sin(az) * spread, up)) + dd * .5).normalized(); branch(b, nd, rr[j] * .55, L * (.52 if lv == 0 else .62) * R.uniform(.8, 1.15), lv + 1)
    branch(Vector((0, 0, 0)), Vector((0, 0, 1)), .115, H * .62, 0)
    c = sum((t[0] for t in tips), Vector()) / len(tips); ext = max((t[0] - c).length for t in tips); Q = []
    for i in range(cards):
        p, lv = R.choice(tips); p = p + Vector((R.gauss(0, .16), R.gauss(0, .16), R.gauss(0, .14))); n = (p - c); dep = min(1, n.length / ext); n = (n.normalized() + Vector((R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(-.2, .7))) * .7).normalized()
        f = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.55, .55))).normalized(); x = f.cross(Vector((0, 0, 1))).normalized(); y = x.cross(f); a = R.uniform(-.9, .9); x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a); s = R.uniform(.52, .80)
        Q.append((tuple(p), tuple(x * s * .5), tuple(y * s * .5), tuple(n), dep, R.randrange(2), R.uniform(.82, 1.12)))
    reset(); obs = [tube(pts, 0, "bark", sg, 2 if len(pts) else 1, radii=rr) for pts, rr, sg in T if rr[0] > .013]; o = join(obs, 'bark'); a = arrays(o)['bark']
    return dict(bark=a, cards=Q, c=tuple(c), ext=ext)
if __name__ == '__main__':
    for i in range(2): leaf_card(SCRATCH + f'/bake/leaf{i}.png', i + 3)
    D = [tree(1), tree(5, 6.4, 380, 1.1), tree(9, 8.2, 520, .95)]; pickle.dump(D, open(SCRATCH + '/trees.pkl', 'wb')); print([(len(d['bark']['p']) // 3, len(d['cards']), round(d['ext'], 2), d['c']) for d in D])
    from PIL import Image
    im = Image.new('RGBA', (1024, 512)); [im.paste(Image.open(SCRATCH + f'/bake/leaf{i}.png'), (512 * i, 0)) for i in (0, 1)]; a = np.asarray(im).astype('f4'); al = a[..., 3:] / 255
    m = (a[..., :3] * al).sum((0, 1)) / al.sum(); a[..., :3] = a[..., :3] * (al > .02) + m * (al <= .02); Image.fromarray(a.astype('u1')).save(OUT + 'leaves.webp', quality=88)
