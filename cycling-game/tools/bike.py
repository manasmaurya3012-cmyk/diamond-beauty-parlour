"""Rider's-eye cockpit + full bike. -> scratch bike_raw.glb (nodes: steer, frame, wheelF, wheelR)"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; from bl import *
import math
reset()
BARY, BARZ = .50, 1.07
def half(s):
    o = []
    # bar: rises out of the stem clamp, sweeps back to the grips
    o.append(tube([(0, BARY, BARZ), (.06 * s, BARY, BARZ), (.13 * s, BARY - .004, BARZ + .012), (.21 * s, BARY - .025, BARZ + .022), (.30 * s, BARY - .062, BARZ + .020), (.385 * s, BARY - .098, BARZ + .016)], .0125, 'alu', 14, 8))
    d = Vector((.085 * s, -.036, -.004)).normalized(); g0 = Vector((.262 * s, BARY - .046, BARZ + .0215)); 
    prof = [(.0128, 0), (.0185, .001), (.0185, .006), (.0158, .008)] + [(.0165 if i % 2 else .0154, .010 + i * .0035) for i in range(30)] + [(.0170, .118), (.0195, .121), (.0195, .128), (.012, .131), (0, .131)]
    o.append(lathe(prof, 'rubber', g0, d, 18))
    # shifter / clamps
    for t, r, w, m in ((-.020, .0215, .014, 'plastic'), (-.041, .0195, .012, 'plastic'), (-.072, .0175, .010, 'plastic')):
        c = g0 + d * t; o.append(lathe([(.0125, 0), (r * .93, 0), (r, .0015), (r, w - .0015), (r * .93, w), (.0125, w)], m, c, d, 20))
    # brake lever
    c = g0 - d * .03; o.append(box((.030, .034, .018), c + Vector((0, .020, -.006)), 'plastic', .005))
    o.append(tube([c + Vector((.004 * s, .036, -.006)), c + Vector((.035 * s, .052, -.012)), c + Vector((.085 * s, .040, -.020)), c + Vector((.135 * s, .015, -.022))], .0045, 'alu', 8, 6, radii=[.0055, .005, .0045, .0055]))
    # cables to the head tube
    for k in range(2):
        o.append(tube([c + Vector((-.012 * s, .034, 0)), c + Vector((-.06 * s, .070 + .02 * k, .012 + .012 * k)), (.09 * s, BARY + .085 + .02 * k, BARZ + .006 + .018 * k), (.045 * s, BARY + .09, BARZ - .06), (.018 * s, BARY + .055, BARZ - .20)], .0027, 'cable', 6, 6))
    return o
S_ = half(1) + half(-1)
# stem + display pod
S_ += [box((.062, .070, .050), (0, BARY, BARZ - .004), 'plastic', .012, 3), box((.118, .082, .030), (0, BARY - .008, BARZ + .034), 'plastic', .010, 3, rot=Matrix.Rotation(math.radians(24), 3, 'X')),
       tube([(0, BARY + .012, BARZ - .02), (0, BARY + .055, BARZ - .19)], .021, 'plastic', 16), tube([(0, BARY + .055, BARZ - .19), (0, BARY + .10, BARZ - .37)], .025, 'paint', 16)]
for sx in (-1, 1):
    for sy in (-1, 1): S_.append(lathe([(.0032, 0), (.0032, .0014), (0, .002)], 'alu', Vector((.052 * sx, BARY - .008, BARZ + .034)) + Matrix.Rotation(math.radians(24), 3, 'X') @ Vector((0, .033 * sy, .0145)), Matrix.Rotation(math.radians(24), 3, 'X') @ Vector((0, 0, 1)), 8))
# screen quad (own material, uv 0..1)
bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); Rm = Matrix.Rotation(math.radians(24), 3, 'X'); c = Vector((0, BARY - .008, BARZ + .034))
f = bm.faces.new([bm.verts.new(c + Rm @ Vector((x * .046, y * .029, .0156))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
for l, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[L].uv = uv
S_.append(from_bm('screen', bm, 'screen'))
# brass bell
b = Vector((-.158, BARY - .012, BARZ + .017)); S_ += [lathe([(.0125, -.006), (.0165, -.006), (.0165, .006), (.0125, .006)], 'plastic', b, 'X', 16), lathe([(.0235, 0), (.0245, .002), (.0240, .006), (.0215, .013), (.0155, .019), (.007, .0218), (.004, .0225), (.004, .0245), (0, .025)], 'brass', b + Vector((0, 0, .019)), Vector((-.15, -.25, 1)), 24),
       tube([b + Vector((.012, -.012, .016)), b + Vector((.028, -.022, .024))], .0025, 'alu', 6)]
# basket: tapered shell with slots
def basket():
    bm = bmesh.new(); w, d, h = .37, .25, .20; o = Vector((0, BARY + .235, BARZ - .27)); K = 9; rows = 6; V = {}
    per = []
    def rr(t, W, D, r=.05):
        pts = []
        for cx, cy, a0 in ((W / 2 - r, D / 2 - r, 0), (-W / 2 + r, D / 2 - r, 90), (-W / 2 + r, -D / 2 + r, 180), (W / 2 - r, -D / 2 + r, 270)):
            for k in range(6): a = math.radians(a0 + k * 18); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts
    rings = []
    for i in range(7):
        t = i / 6; sc = .80 + .20 * t; lift = lambda y: .045 * (y / d + .5) * t
        rings.append([bm.verts.new(o + Vector((x, y, h * t + lift(y)))) for x, y in rr(t, w * sc, d * sc)])
    n = len(rings[0])
    for i in range(6):
        for j in range(n): bm.faces.new((rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]))
    bm.faces.new(rings[0][::-1]); bm.normal_update(); ob = from_bm('basket', bm, 'basket'); modify(ob, solid=.006); 
    rim = tube([o + Vector((x, y, h + .045 * (y / d + .5))) for x, y in rr(1, w, d)], .0085, 'basket', 8, 1, cyc=True); return [ob, rim]
S_ += basket()
b0 = Vector((0, BARY + .235, BARZ - .27)); S_ += [tube([b0 + Vector((-.17, -.11, .205)), b0 + Vector((.0, .02, .215)), b0 + Vector((.17, .115, .245))], .003, 'cable', 6), tube([b0 + Vector((.17, -.11, .205)), b0 + Vector((.0, .02, .219)), b0 + Vector((-.17, .115, .245))], .003, 'cable', 6)]
# fork + headlight + front fender
FA = Vector((0, .93, .335)); 
S_ += [tube([(0, BARY + .10, BARZ - .37), (0, BARY + .145, BARZ - .47)], .032, 'paint', 14)] + [tube([(0, BARY + .13, BARZ - .43), (.05 * s, BARY + .165, BARZ - .46), (.055 * s, .78, .52), (.055 * s, FA.y, FA.z)], .017, 'paint', 10) for s in (1, -1)]
S_ += [lathe([(0, 0), (.030, .004), (.032, .03), (.028, .05)], 'plastic', (0, BARY + .30, BARZ - .33), 'Y', 20), lathe([(.028, .05), (.018, .056), (0, .058)], 'lamp', (0, BARY + .30, BARZ - .33), 'Y', 20)]
def fender(c, a0, a1, r, w=.062):
    bm = bmesh.new(); prev = None
    for i in range(25):
        a = math.radians(a0 + (a1 - a0) * i / 24); row = []
        for j in range(7):
            t = (j / 6 - .5) * 2; rr = r - .022 * t * t; row.append(bm.verts.new((c.x + t * w / 2, c.y + rr * math.cos(a), c.z + rr * math.sin(a))))
        if prev:
            for j in range(6): bm.faces.new((prev[j], prev[j + 1], row[j + 1], row[j]))
        prev = row
    ob = from_bm('fender', bm, 'paint'); return modify(ob, solid=.004)
S_.append(fender(FA, 10, 165, .375))
steer = join(S_, 'steer')
# frame
RA = Vector((0, -.19, .335)); FR = [tube([(0, BARY + .055, BARZ - .19), (0, BARY + .02, .72), (0, .42, .45), (0, .22, .33), (0, .06, .30)], .04, 'paint', 14, 8, radii=[.032, .044, .050, .050, .045]), tube([(0, .10, .30), (0, .02, .62), (0, -.03, .86)], .024, 'paint', 12), tube([(0, -.02, .82), (0, -.055, .95)], .015, 'alu', 10)]
FR += [tube([(0, .08, .31), (.045 * s, -.02, .33), (.06 * s, RA.y, RA.z)], .015, 'paint', 8) for s in (1, -1)] + [fender(RA, 0, 205, .378), lathe([(0, 0), (.075, 0), (.075, .02), (0, .02)], 'plastic', (.03, .08, .30), 'X', 24)]
FR += [box((.17, .24, .05), (0, -.07, .975), 'rubber', .022, 3, taper=(.6, .8)), box((.05, .03, .04), (0, -.565, .52), 'lamp', .006)]
frame = join(FR, 'frame')
def wheel(name):
    o = [lathe([(.302, -.018), (.318, -.022), (.330, -.017), (.337, -.006), (.337, .006), (.330, .017), (.318, .022), (.302, .018)], 'tyre', (0, 0, 0), 'X', 40), lathe([(.300, -.013), (.288, -.012), (.286, 0), (.288, .012), (.300, .013), (.304, 0), (.300, -.013)], 'alu', (0, 0, 0), 'X', 36), lathe([(0, -.05), (.02, -.05), (.02, -.03), (.045, -.028), (.045, .028), (.02, .03), (.02, .05), (0, .05)], 'plastic', (0, 0, 0), 'X', 16)]
    for i in range(18):
        a = i / 18 * 6.2832; q = a + (.45 if i % 2 else -.45); sx = .025 if i % 4 < 2 else -.025
        o.append(tube([(sx, .044 * math.cos(q), .044 * math.sin(q)), (0, .288 * math.cos(a), .288 * math.sin(a))], .0013, 'alu', 4, caps=False))
    return join(o, name)
wF = wheel('wheelF'); wR = wheel('wheelR')
crank = join([box((.018, .024, .17), (.075, 0, -.08), 'alu', .005), box((.018, .024, .17), (-.075, 0, .08), 'alu', .005), box((.09, .07, .022), (.13, 0, -.165), 'rubber', .005), box((.09, .07, .022), (-.13, 0, .165), 'rubber', .005)], 'crank')
sharp(steer, 40); sharp(frame, 40)
wF.location = FA; wR.location = RA; crank.location = (0, .08, .30); bpy.context.view_layer.update()
bake_ao([steer, frame], .18, 64); 
g = GLB()
for ob, ao in ((steer, 1), (frame, 1), (wF, 0), (wR, 0), (crank, 0)):
    a = arrays(ob, color='AO' if ao else None, M=Matrix()); pr = []; t = 0
    for m, d in a.items():
        cols = [zup2yup(d['p']), zup2yup(d['n']), d['uv'] * [1, -1] + [0, 1]] + ([d['c']] if ao else []); cols, ix = weld(cols); t += len(ix) // 3
        pr.append(g.prim(m, cols[0], cols[1], ix, cols[2], color=cols[3] if ao else None))
    l = ob.location; g.node(ob.name, pr, translation=[l.x, l.z, -l.y]); print(ob.name, t)
g.save(SCRATCH + '/bike_raw.glb')
