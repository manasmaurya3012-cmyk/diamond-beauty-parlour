"""Assemble the street in Blender, light it (HDRI sky + sun), bake lightmaps / vertex light / light grid / reflection probes with Cycles.
usage: bake.py [quality 0..1]  -> scratch/bake/*.npy + assets"""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; from bl import *
import pickle, random
from PIL import Image
Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1; T0 = time.time()
def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)
B = SCRATCH + os.environ.get('BAKE', '/bake/'); TEX = SCRATCH + '/tex/'
CFG = json.load(open(TEX + 'materials.json')) if os.path.exists(TEX + 'materials.json') else {}
SUN = dict(az=24, el=27, E=9.0, col=(1.0, .70, .42)); SUN.update(CFG.get('sun', {}))
FLAT = dict(cobble=(.22, .20, .18), sidewalk=(.38, .36, .33), curb=(.36, .35, .34), asphalt=(.12, .12, .12), brick_red=(.32, .13, .09), brick_dark=(.17, .09, .07), brick_pale=(.55, .47, .38), stone=(.52, .47, .40), plaster=(.6, .55, .47), paint=(.9, .9, .9), wood=(.45, .33, .22), metal=(.9, .9, .9), roof=(.5, .5, .5), fabric=(.95, .95, .95), tile=(.4, .4, .4), glass=(.03, .035, .04), win=(.06, .06, .065), shop=(.35, .27, .18), inwall=(.9, .9, .9), bulb=(1, .8, .5), zebra=(.55, .54, .5), sign=(.3, .27, .22), blade=(.3, .27, .22), cardark=(.9, .9, .9), carmetal=(.9, .9, .9), glow=(1, 1, 1), leaf=(.6, .45, .08), bark=(.16, .13, .10))
AW = 4096; AH = 2048; LMS = min(1, max(.25, Q ** .5))
def pack(ch):
    k = 1.0
    while True:
        o = sorted(range(len(ch)), key=lambda i: -min(ch[i][0], ch[i][1]) * ch[i][2]); x = y = 0; sh = 0; out = {}; ok = True
        for i in o:
            w, h, d = ch[i]; pw, ph = int(w * d * k) + 5, int(h * d * k) + 5; rot = ph > pw
            if rot: pw, ph = ph, pw
            if pw > AW: ok = False; break
            if x + pw > AW: y += sh; x = 0; sh = 0
            if y + ph > AH: ok = False; break
            out[i] = (x + 2, y + 2, pw - 4, ph - 4, rot); x += pw; sh = max(sh, ph)
        if ok: log('lightmap density scale %.2f' % k); return out
        k *= .97
def quads_mesh(name, Q_, uv1=None, tint=True):
    n = len(Q_); P = np.array([q[0] for q in Q_], 'f4').reshape(-1, 3); U = np.array([q[1] for q in Q_], 'f4').reshape(-1, 2); mats = [q[2] for q in Q_]; names = sorted(set(mats)); T = np.repeat(np.array([q[3] for q in Q_], 'f4'), 4, 0)
    me = bpy.data.meshes.new(name); me.vertices.add(n * 4); me.vertices.foreach_set('co', P.ravel()); me.loops.add(n * 4); me.loops.foreach_set('vertex_index', np.arange(n * 4, dtype='i4')); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype='i4'))
    for m in names: me.materials.append(material(m))
    me.polygons.foreach_set('material_index', np.array([names.index(m) for m in mats], 'i4')); me.update(calc_edges=True)
    u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', U.ravel())
    if uv1 is not None: l = me.uv_layers.new(name='LM'); l.data.foreach_set('uv', uv1.astype('f4').ravel())
    a = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate([T, np.ones((len(T), 1), 'f4')], 1).ravel())
    ob = bpy.data.objects.new(name, me); col().objects.link(ob); return ob
def material(name):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links; c = CFG.get('mats', {}).get(name, {}); b.inputs['Roughness'].default_value = c.get('rough', .8)
    if name == 'glass':
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.82, .85, .84, 1); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; mx = nt.nodes.new('ShaderNodeMixShader'); fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.6; L.new(fr.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0]); return m
    at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'tint'; mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; f = c.get('map'); al = None
    if f and os.path.exists(f if f[0] == '/' else TEX + f):
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f if f[0] == '/' else TEX + f); im.image.alpha_mode = 'CHANNEL_PACKED'; L.new(im.outputs[0], mul.inputs[6]); al = im.outputs[1]
        if name in ('win', 'shop', 'sign', 'blade', 'zebra', 'leaf'): pass
    else: mul.inputs[6].default_value = (*FLAT.get(name, (.5, .5, .5)), 1)
    L.new(at.outputs[0], mul.inputs[7]); L.new(mul.outputs[2], b.inputs['Base Color'])
    if name in ('win', 'shop', 'bulb', 'glow'):
        s = dict(win=.25, shop=1.6, bulb=26, glow=2)[name]; L.new(mul.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = s
    if name == 'win': b.inputs['Roughness'].default_value = .03; b.inputs['IOR'].default_value = 1.8
    if name in ('leaf', 'zebra', 'propleaf') and al:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); L.new(al, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    if name == 'metal': b.inputs['Roughness'].default_value = .5
    return m
def exploded(name, P, N=None, inset=.14, off=.004):
    """bake-only copy: every quad shrunk towards its centre so corner samples never sit inside a neighbour"""
    c = P.reshape(-1, 4, 3); ctr = c.mean(1, keepdims=True); e1 = c[:, 1] - c[:, 0]; e2 = c[:, 3] - c[:, 0]; n = np.cross(e1, e2); bad = np.linalg.norm(n, axis=1) < 1e-9; n2 = np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 1]); n[bad] = n2[bad]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    p = (ctr + (c - ctr) * (1 - inset) + n[:, None] * off).reshape(-1, 3).astype('f4'); k = len(c); me = bpy.data.meshes.new(name); me.vertices.add(k * 4); me.vertices.foreach_set('co', p.ravel()); me.loops.add(k * 4); me.loops.foreach_set('vertex_index', np.arange(k * 4, dtype='i4')); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * 4, 4, dtype='i4')); me.materials.append(material('white')); me.update(calc_edges=True); return bakeonly(name, me), n
def bakeonly(name, me):
    ob = bpy.data.objects.new(name, me); col().objects.link(ob)
    for a in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'): setattr(ob, 'visible_' + a, False)
    me.color_attributes.new('bake', 'FLOAT_COLOR', 'CORNER'); return ob
def sel(ob):
    for x in bpy.context.selected_objects: x.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
def setup(mode):
    """'sun' = direct sun only, 'all' = everything"""
    sc = bpy.context.scene; W_.inputs[1].default_value = 0 if mode == 'sun' else 1; SUNL.energy = SUN['E']
def bake_v(ob, mode, spp):
    cycles(max(1, int(spp * Q))); setup(mode); sel(ob); ob.data.color_attributes.active_color = ob.data.color_attributes['bake']; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'} if mode == 'sun' else {'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    a = np.zeros(len(ob.data.loops) * 4, 'f4'); ob.data.color_attributes['bake'].data.foreach_get('color', a); return a.reshape(-1, 4)[:, :3]
def bake_i(ob, mode, spp, w, h):
    cycles(max(1, int(spp * Q))); setup(mode); sel(ob); im = bpy.data.images.new('b', w, h, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for ms in ob.data.materials:
        n = ms.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; n.name = 'BK'; ms.node_tree.nodes.active = n
    ob.data.uv_layers.active = ob.data.uv_layers['LM']; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'} if mode == 'sun' else {'DIRECT', 'INDIRECT'}, margin=3, use_clear=True)
    for ms in ob.data.materials: ms.node_tree.nodes.remove(ms.node_tree.nodes['BK'])
    a = np.zeros(w * h * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1, :, :3]

# ------------------------------------------------------------------ scene
reset(); sc = bpy.context.scene; D = pickle.load(open(SCRATCH + '/street.pkl', 'rb')); random.seed(4)
d = np.array([-math.sin(math.radians(SUN['az'])) * math.cos(math.radians(SUN['el'])), -math.cos(math.radians(SUN['az'])) * math.cos(math.radians(SUN['el'])), math.sin(math.radians(SUN['el']))])   # towards the sun: behind-left
SUNL = bpy.data.lights.new('sun', 'SUN'); SUNL.angle = math.radians(.9); SUNL.color = SUN['col']; so = bpy.data.objects.new('sun', SUNL); so.rotation_mode = 'QUATERNION'; so.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d)); col().objects.link(so)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; W_ = w.node_tree.nodes['Background']
if CFG.get('sky'):
    e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(CFG['sky']); w.node_tree.links.new(e.outputs[0], W_.inputs[0])    # already rotated, sun removed
else: W_.inputs[0].default_value = (.55, .75, 1.15, 1)
mw = bpy.data.materials.new('white'); mw.use_nodes = True
PK = pack(D['CH']); uv1 = []
for P, uv, m, t, ch, c4 in D['LM']:
    x, y, pw, ph, rot = PK[ch]; c = c4[:, ::-1] if rot else c4; uv1.append(np.stack([(x + c[:, 0] * pw) / AW, 1 - (y + (1 - c[:, 1]) * ph) / AH], 1))
uv1 = np.array(uv1).reshape(-1, 2); lm = quads_mesh('lm', D['LM'], uv1); dt = quads_mesh('dt', D['DT']); log('meshes')
props = pickle.load(open(SCRATCH + '/props.pkl', 'rb')) if os.path.exists(SCRATCH + '/props.pkl') else []
props = [o for o in props if o['lod'] != 'lo']   # far cars copy their light from the near ones at export
PO = []
for i, o in enumerate(props):       # triangle soups already in world space
    k = len(o['p']) // 3; me = bpy.data.meshes.new(o['name']); me.vertices.add(k * 3); me.vertices.foreach_set('co', o['p'].astype('f4').ravel()); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', np.arange(k * 3, dtype='i4')); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * 3, 3, dtype='i4')); me.materials.append(material(o['mat'])); me.update(calc_edges=True)
    u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', o['uv'].astype('f4').ravel()); a = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); t = np.ones((k * 3, 4), 'f4'); t[:, :3] = o.get('tint', (1, 1, 1)); a.data.foreach_set('color', t.ravel()); ob = bpy.data.objects.new(o['name'], me); col().objects.link(ob); PO.append(ob)
log('props', len(props), sum(len(o['p']) for o in props) // 3, 'tris')
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.cycles.sample_clamp_indirect = 4
what = sys.argv[2].split(',') if len(sys.argv) > 2 else ['lm', 'dt', 'props', 'grid', 'probes', 'ref']
if 'lm' in what:
    s = bake_i(lm, 'sun', 24, int(AW * LMS), int(AH * LMS)); np.save(B + 'lm_sun.npy', s.astype('f2')); log('lm sun', s.max())
    a = bake_i(lm, 'all', 200, int(AW * LMS) // 2, int(AH * LMS) // 2); np.save(B + 'lm_all.npy', a.astype('f2')); log('lm all')
    np.save(B + 'lm_uv.npy', uv1)
if 'dt' in what:
    ex, n = exploded('dtb', np.array([q[0] for q in D['DT']], 'f4')); s = bake_v(ex, 'sun', 16); log('dt sun'); a = bake_v(ex, 'all', 130); np.save(B + 'dt.npy', np.concatenate([a, s], 1).astype('f2')); np.save(B + 'dt_n.npy', n.astype('f4')); log('dt all')
if 'props' in what and props:
    solid = [o for o in props if o['mat'] != 'leaf']; P = np.concatenate([o['p'] for o in solid]).astype('f4'); N = np.concatenate([o['n'] for o in solid]).astype('f4'); (Pu, Nu), ix = weld([P, N])
    me = bpy.data.meshes.new('pb'); me.from_pydata((Pu + Nu * .012).tolist(), [], ix.reshape(-1, 3).tolist()); me.materials.append(material('white')); me.normals_split_custom_set_from_vertices(Nu.tolist()); ob = bakeonly('pb', me)
    lv = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', lv); assert (lv == ix).all(); s = bake_v(ob, 'sun', 12); a = bake_v(ob, 'all', 90); r = np.concatenate([a, s], 1); k = 0; out = []
    for o in solid: out.append(r[k:k + len(o['p'])].astype('f2')); k += len(o['p'])
    pickle.dump(out, open(B + 'props.pkl', 'wb')); log('props', len(P) // 3)
    lv = [o for o in props if o['mat'] == 'leaf']; P = np.concatenate([o['p'] for o in lv]).reshape(-1, 6, 3); c = P.mean(1); n = np.concatenate([o['n'] for o in lv]).reshape(-1, 6, 3)[:, 0].astype('f8')
    def probe(nm, n):       # one tiny triangle per leaf card, facing n
        u = np.cross(n, (.31, .17, .93)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(n, u); c2 = c + n * .10; q = np.stack([c2 + u * .05, c2 - u * .03 + v * .04, c2 - u * .03 - v * .04], 1).reshape(-1, 3); me = bpy.data.meshes.new(nm); me.from_pydata(q.tolist(), [], np.arange(len(q)).reshape(-1, 3).tolist()); me.materials.append(material('white')); return bakeonly(nm, me)
    a = bake_v(probe('l1', n), 'all', 60).reshape(-1, 3, 3).mean(1); a0 = bake_v(probe('l2', n), 'sun', 10).reshape(-1, 3, 3).mean(1); s = bake_v(probe('l3', np.repeat(d[None], len(c), 0)), 'sun', 10).reshape(-1, 3, 3).mean(1); np.save(B + 'leaf.npy', np.concatenate([np.maximum(a - a0, 0), s], 1).astype('f4')); log('leaves', len(c))
if 'grid' in what:          # light volume slice 1.1 m above ground, sampled by everything that moves
    G = (-9, -26, 9, 330); gw, gh = 72, 1424; me = bpy.data.meshes.new('grid'); me.from_pydata([(G[0], G[1], 1.1), (G[2], G[1], 1.1), (G[2], G[3], 1.1), (G[0], G[3], 1.1)], [], [(0, 1, 2, 3)]); l = me.uv_layers.new(name='LM'); l.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], 'f4')); me.materials.append(material('white')); ob = bakeonly('grid', me)
    s = bake_i(ob, 'sun', 32, gw, gh); a = bake_i(ob, 'all', 256, gw, gh); np.save(B + 'grid.npy', np.concatenate([a, s], 2).astype('f2')); bpy.data.objects.remove(ob); log('grid')
def cam(loc, tgt=None, pano=False, lens=20):
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); co.location = loc; col().objects.link(co); sc.camera = co
    if pano: c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; co.rotation_euler = (math.pi / 2, 0, 0)
    else: c.lens = lens; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def render(path, w, h, spp, exr=False):
    cycles(max(4, int(spp * Q)), True); setup('all'); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'AgX' if not exr else 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR' if exr else 'PNG'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
if 'probes' in what:
    for i, (x, y) in enumerate(((.6, 20), (.6, 90), (.6, 152), (.6, 230))): cam((x, y, 1.5), pano=True); render(B + f'probe{i}.exr', 512, 256, 160, True); im = bpy.data.images.load(B + f'probe{i}.exr'); im.colorspace_settings.name = 'Non-Color'; a = np.zeros(512 * 256 * 4, 'f4'); im.pixels.foreach_get(a); np.save(B + f'probe{i}.npy', a.reshape(256, 512, 4)[::-1, :, :3].astype('f2'))
    log('probes')
if 'ref' in what:
    for i, (l, t) in enumerate((((.6, 2, 1.62), (.3, 30, 2.6)), ((.6, 128, 1.62), (0, 160, 2.6)), ((-1, 60, 1.6), (9, 72, 4)), ((0, -20, 34), (0, 60, 0)))): cam(l, t); render(B + f'ref{i}.png', 960, 540, 64)
    log('ref')
json.dump(dict(sun=[float(x) for x in d], E=SUN['E'], col=SUN['col']), open(B + 'sun.json', 'w'))
