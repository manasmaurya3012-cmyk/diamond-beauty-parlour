"""Shop interiors: four real 3D scenes built from Poly Haven models, rendered in Cycles -> 2x2 atlas. usage: shops.py <0..3>"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; from bl import *
import random, glob
from PIL import Image
PH = SCRATCH + '/ph/'; K = int(sys.argv[1]); R = random.Random(K + 7); reset(); sc = bpy.context.scene; LIB = {}
def load(n, only=None):
    """import once, join, z-up, feet on the floor, centred"""
    key = (n, only)
    if key not in LIB:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PH + f'mod/{n}/{n}.gltf'); obs = [o for o in bpy.data.objects if o not in before]
        ms = [o for o in obs if o.type == 'MESH' and (only is None or any(o.name.startswith(x) for x in only))]
        for o in bpy.context.selected_objects: o.select_set(False)
        for o in obs:
            if o not in ms: bpy.data.objects.remove(o)
        for o in ms: o.select_set(True)
        bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if len(ms) > 1: bpy.ops.object.join()
        o = ms[0]; b = np.array([v[:] for v in o.bound_box]); lo, hi = b.min(0), b.max(0); o.data.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); o.data.update(); al = glob.glob(PH + f'mod/{n}/*alpha.*')
        if al:
            for m in o.data.materials:
                if 'pot' in m.name.split('_')[-1] or 'bark' in m.name: continue
                nt = m.node_tree; b_ = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(al[0]); im.image.colorspace_settings.name = 'Non-Color'; nt.links.new(im.outputs[0], b_.inputs['Alpha'])
        o.hide_render = True; o.location = (0, -50, 0); LIB[key] = (o.data, hi - lo); 
    return LIB[key]
def put(n, x, y, z, rz=0, s=1, only=None, h=None, w=None):
    me, sz = load(n, only); s = h / sz[2] if h else w / sz[0] if w else s; o = bpy.data.objects.new(n, me); o.location = (x, y, z); o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3; col().objects.link(o); return sz * s
def mt(c, r=.6, tex=None, sc_=1, em=0, metal=0):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal
    if tex:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(PH + f'tex/{tex}_diff.jpg'); t.projection = 'BOX'; t.projection_blend = .1; co = m.node_tree.nodes.new('ShaderNodeTexCoord'); mp = m.node_tree.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sc_,) * 3; L = m.node_tree.links; mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*c, 1); L.new(co.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); L.new(t.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], b.inputs['Base Color'])
    if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
    return m
def cube(x0, x1, y0, y1, z0, z1, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1))); o = from_bm('c', bm); o.data.materials.append(m); return o
def light(x, y, z, e, s=.6, c=(1, .74, .46), rx=0): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = s; l.color = c; o = bpy.data.objects.new('a', l); o.location = (x, y, z); o.rotation_euler = (rx, 0, 0); col().objects.link(o)
W, H = 7.2, 3.6; X = W / 2; dark = mt((.75, .5, .32), .5, 'dark_wooden_planks', .7); oak = mt((1.0, .82, .62), .5, 'wood_floor_deck', .6); wallc = [(.16, .20, .19), (.62, .52, .40), (.55, .50, .44), (.42, .46, .38)][K]
cube(-X - .2, X + .2, 1.0, 1.1, -.1, H, mt((1, .9, .8), .8, 'red_brick', .7) if K == 2 else mt(wallc, .8)); cube(-X - .2, X + .2, -3, 1.1, -.1, 0, oak); cube(-X - .2, X + .2, -3, 1.1, H, H + .1, mt((.8, .74, .65), .9)); [cube(s * X - .05, s * X + .05, -3, 1.1, 0, H, mt(wallc, .8)) for s in (-1, 1)]
def shelf(x0, x1, zs, d=.32, m=dark, uprights=True, y=1.0):
    for z in zs: cube(x0, x1, y - d, y, z - .03, z, m)
    if uprights:
        n = max(1, round((x1 - x0) / 1.0))
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; cube(x - .02, x + .02, y - d, y, 0, max(zs), m)
if K == 0:      # bookshop
    zs = [.12, .48, .84, 1.20, 1.56, 1.92, 2.28, 2.66]; shelf(-X + .05, X - .05, zs)
    cs = [(.35, .05, .04), (.05, .12, .22), (.06, .18, .10), (.60, .50, .32), (.10, .08, .07), (.45, .24, .06), (.62, .58, .52), (.22, .08, .16), (.05, .22, .26), (.55, .10, .06)]; bm_ = [mt(c, .55) for c in cs]
    for z in zs[:-1]:
        x = -X + .1
        while x < X - .15:
            if abs((x + X - .05) % 1.0) < .03: x += .035; continue
            if R.random() < .035: x += R.uniform(.05, .22); continue
            w = R.uniform(.018, .05); h = R.uniform(.19, .30); d = R.uniform(.15, .22); cube(x, x + w, .72, .72 + d, z, z + h, R.choice(bm_)); x += w + .0015
    for i, x in enumerate((-2.1, .2, 2.4)):
        put('WoodenTable_01', x, -.55, 0, h=.72)
        for k in range(16): a, b = R.uniform(-.5, .5), R.uniform(-.28, .28); [cube(x + a - .08, x + a + .08, -.55 + b - .11, -.55 + b + .11, .72 + j * .032, .75 + j * .032, R.choice(bm_)) for j in range(R.randrange(1, 6))]
    put('potted_plant_01', X - .55, .1, 0, h=1.5); put('sofa_02', -X + 1.0, -.2, 0, .5, h=.8)
if K == 1:      # bakery / deli
    cube(-X, X, .98, 1.0, .9, 2.2, mt((.80, .78, .72), .18)); shelf(-X + .3, X - .3, [1.15, 1.62, 2.10], .34, oak, False)
    for z in (1.15, 1.62, 2.10):
        x = -X + .5
        while x < X - .5:
            c = R.random()
            if c < .45: x += put('croissant', x, .82, z, R.uniform(0, 3), w=.17)[0] + .03; [put('croissant', x - .1, .74, z + .06, R.uniform(0, 3), w=.16) for _ in (0,)]
            elif c < .62: put('wooden_bowl_01', x + .1, .82, z, w=.26); [put('food_apple_01', x + .1 + R.uniform(-.06, .06), .82 + R.uniform(-.06, .06), z + .05, h=.08) for _ in range(5)]; x += .32
            elif c < .85: h = R.uniform(.2, .3); cube(x, x + .13, .72, .86, z, z + h, mt(R.choice([(.55, .12, .06), (.70, .52, .22), (.10, .22, .16), (.75, .68, .55), (.12, .14, .30)]), .5)); x += .15
            else: put('ceramic_vase_01', x + .1, .82, z, h=.28); x += .28
    cnt = mt((.12, .20, .17), .4); cube(-X + .3, X - 1.6, -.55, .05, 0, .55, cnt); cube(-X + .3, X - 1.6, -.55, .05, .52, .56, oak); cube(-X + .3, X - 1.6, -.6, .1, 1.12, 1.17, mt((.72, .70, .66), .2))
    for z in (.58, .86):
        cube(-X + .32, X - 1.62, -.5, .02, z - .01, z, mt((.7, .7, .7), .3, metal=.8)); x = -X + .45
        while x < X - 1.75: k_ = R.random(); (put('croissant', x, -.3, z, R.uniform(0, 3), w=.17) if k_ < .6 else cube(x - .07, x + .07, -.4, -.2, z, z + R.uniform(.05, .11), mt(R.choice([(.62, .34, .12), (.80, .62, .40), (.35, .10, .08), (.75, .70, .62), (.30, .14, .06)]), .6))); x += .19
    for i in range(5): cube(-X + .7 + i * .95, -X + 1.45 + i * .95, .93, .96, 2.45, 3.0, mt((.035, .04, .035), .8)); [cube(-X + .78 + i * .95, -X + .78 + i * .95 + R.uniform(.3, .58), .92, .93, 2.52 + k * .085, 2.535 + k * .085, mt((.75, .73, .66), .8)) for k in range(5)]
if K == 2:      # coffee, records, homeware
    shelf(-X + .3, -.4, [.5, 1.0, 1.5, 2.0, 2.45], .34, oak); shelf(.5, X - .3, [1.5, 2.0, 2.45], .32, oak, False)
    for z, x0, x1 in [(z, -X + .4, -.5) for z in (.5, 1.0, 1.5, 2.0)] + [(z, .6, X - .4) for z in (1.5, 2.0)]:
        x = x0
        while x < x1 - .15:
            c = R.random()
            if c < .22: x += put('ceramic_vase_01', x + .1, .82, z, h=R.uniform(.24, .34))[0] + .06
            elif c < .45: x += put('ceramic_vase_03', x + .1, .82, z, h=R.uniform(.2, .3))[0] + .06
            elif c < .60: x += put('potted_plant_04', x + .1, .82, z, R.uniform(0, 3), h=.32)[0] + .06
            elif c < .8: x += put('wine_bottles_01', x + .16, .84, z, h=.31, only=('wine_bottles_01_bordeaux',))[0] + .05
            else: n = R.randrange(4, 10); [cube(x + i * .022, x + i * .022 + .018, .72, .95, z, z + .31, mt([R.uniform(.05, .6) for _ in range(3)], .6)) for i in range(n)]; x += n * .022 + .05
    cube(.4, X - .3, -.3, .35, 0, 1.0, mt((.09, .13, .15), .5)); cube(.35, X - .25, -.35, .4, 1.0, 1.05, oak); [put('ceramic_vase_03', .8 + i * .22, 0, 1.05, h=.13) for i in range(6)]; cube(2.2, 2.85, -.2, .25, 1.05, 1.48, mt((.6, .6, .62), .22, metal=1)); put('wooden_display_shelves_01', -2.2, -.7, 0, h=1.0); put('pachira_aquatica_01', -X + .5, -.5, 0, h=1.8, only=('pachira_aquatica_01_bark_a', 'pachira_aquatica_01_leaves_a'))
    for i in range(4): put('hanging_industrial_lamp', -2.4 + i * 1.6, -.3, H - 1.15, h=1.1)
if K == 3:      # florist
    shelf(-X + .2, X - .2, [.55, 1.15, 1.75], .40, dark); P = [('calathea_orbifolia_01', ('calathea_orbifolia_01_a',)), ('potted_plant_04', None), ('flower_gazania', ('flower_gazania_a_LOD0',)), ('periwinkle_plant', ('periwinkle_plant_02_LOD0',)), ('periwinkle_plant', ('periwinkle_plant_01_LOD0',)), ('flower_gazania', ('flower_gazania_b_LOD0',))]
    for y0, zs in ((.80, (0, .55, 1.15, 1.75)), (.2, (0,)), (-.5, (0,))):
        for z in zs:
            x = -X + .4 + R.random() * .2
            while x < X - .3:
                n, o = R.choice(P); h = R.uniform(.34, .52) if z or y0 > .5 else R.uniform(.5, .95); h = min(h, .54) if z else h; pot = n not in ('potted_plant_02', 'potted_plant_04'); ph = h * .42 if pot else 0
                if pot: put('planter_pot_clay', x, y0, z, h=ph)
                s = put(n, x, y0, z + ph * .85, R.uniform(0, 6), only=o, h=h - ph * .85); x += max(.22, min(.6, s[0] * .8)) + .06
    for i in range(5): put('hanging_industrial_lamp', -2.8 + i * 1.4, 0, H - 1.0, h=.95)
for x in (-2.6, -.9, .9, 2.6): light(x, -.4, H - .25, 34, .5); light(x, .35, H - .3, 14, .3)
light(0, -3.4, 1.8, 40, 3, (.65, .8, 1), math.pi / 2)
if K in (0, 1):
    for i in range(4): put('hanging_industrial_lamp', -2.7 + i * 1.8, -.5, H - 1.0, h=.95)
c = bpy.data.cameras.new('c'); c.lens = 50; c.sensor_width = 36; co = bpy.data.objects.new('c', c); co.location = (0, -9, 1.75); co.rotation_euler = (math.pi / 2, 0, 0); c.lens = 36 * (9 + .5) / 7.0; col().objects.link(co); sc.camera = co
cycles(44 if K == 3 else 110, True); sc.cycles.transparent_max_bounces = 10; sc.render.resolution_x, sc.render.resolution_y = 1024, 512; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .35; sc.cycles.max_bounces = 5; w = bpy.data.worlds.new('w'); sc.world = w; sc.render.filepath = SCRATCH + f'/bake/shop{K}.png'; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
