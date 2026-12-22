"""Cars you can drive: body without wheels (two detail levels), a wheel, and a cabin with dashboard, doors, pillars and steering wheel for each body -> assets/cars.gltf.json"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kitlib import *; import cars; from cars import SPEC, build, crv
import pickle
def pal():
    for n, c, r, m in (('car', (1, 1, 1), .4, 0), ('well', (.012,) * 3, .9, 0), ('trimP', (.030, .030, .032), .6, 0), ('tyre', (.024,) * 3, .9, 0), ('dark', (.02,) * 3, .7, 0), ('chrome', (.80,) * 3, .16, 1), ('rim', (.52, .53, .55), .3, 1), ('taxi', (.95, .72, .30), .4, 0),
                       ('soft', (.030, .031, .034), .62, 0), ('soft2', (.075, .070, .064), .7, 0), ('cloth', (.055, .055, .058), .95, 0), ('roofl', (.34, .33, .31), .95, 0), ('gloss', (.012, .012, .013), .16, 0), ('silver', (.42, .42, .43), .3, 1), ('glow', (.05, .16, .24), .2, 0), ('leatherb', (.028, .026, .025), .45, 0), ('orange', (.75, .22, .02), .3, 0)): surf(n, c, r, m)
reset(); pal(); G = GLB(); meta = {}
for kind, taxi in (('sedan', 0), ('suv', 0), ('hatch', 0), ('van', 0), ('sedan', 1)):
    ob, c, (sc, zt, zbelt, hw) = build(kind, taxi, wheels=False); nm = ob.name; lo = copy(ob, nm + '_lo'); ao(ob, .5, 24); G.node(nm, [prim(G, ob, 'car', keep='car', uvs=True)]); dec(lo, 900); ao(lo, .5, 24); G.node(nm + '_lo', [prim(G, lo, 'car', keep='car', uvs=True)]); L, W = c['L'], c['W']; hl = L / 2
    meta[nm] = dict(L=L, W=W, wr=c['wr'], axF=hl - c['fo'], axR=hl - c['fo'] - c['wb'], x=W / 2 - .125)
    if taxi: continue
    # ---- cabin
    cowl = {'sedan': 1.10, 'suv': 1.04, 'hatch': 1.06, 'van': 1.93}[kind]; rf = {'sedan': .30, 'suv': .34, 'hatch': .38, 'van': 1.22}[kind]; zc = float(zt(cowl)); zb = float(zbelt(rf)); top = float(zt(rf)) - .06; xi = W / 2 - .10; ex = -.36 if kind != 'van' else -.44; ey = rf - .40; ez = top - (.235 if kind != 'van' else .42); o = []
    prof = [(cowl + .06, zc - .06), (cowl - .16, zc - .035), (cowl - .42, zc - .045), (cowl - .50, zc - .075), (cowl - .515, zc - .13), (cowl - .47, zc - .17), (cowl - .46, zc - .36), (cowl - .36, zc - .52), (cowl - .1, zc - .70)]
    bm = bmesh.new(); nseg = 14; R = []
    for i in range(nseg + 1): u = i / nseg * 2 - 1; bow = .05 * u * u; R.append([bm.verts.new((u * xi, y + bow * (1 if j < 7 else 0), z - .02 * u * u)) for j, (y, z) in enumerate(prof)])
    for a, b in zip(R[:-1], R[1:]):
        for j in range(len(prof) - 1): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); d = from_bm('dash', bm, 'soft'); o.append(d); yd = cowl - .50
    o.append(box((xi * 2 - .10, .012, .035), (0, yd - .012, zc - .155), 'silver', .004, 1)); o.append(box((.42, .20, .10), (ex, yd + .09, zc - .02), 'soft', .045, 3))      # hood over the instruments
    o.append(box((.36, .015, .125), (ex, yd - .012, zc - .085), 'gloss', .006, 1)); o.append(box((.27, .02, .165), (.04 if kind != 'van' else 0, yd - .035, zc - .06), 'gloss', .010, 2))
    for x in (-xi + .10, xi - .10, .04 - .20, .04 + .20): o.append(box((.115, .02, .06), (x, yd - .012, zc - .115), 'gloss', .008, 1)); o += [box((.10, .012, .004), (x, yd - .024, zc - .135 + k * .014), 'silver', 0) for k in range(4)]
    o.append(box((.26, .95, .30), (.04, cowl - .98, .46 + c['zb'] * .5), 'soft', .04, 2)); o.append(box((.22, .14, .02), (.04, cowl - .80, .62 + c['zb'] * .5), 'gloss', .006, 1)); o.append(lathe([(.012, 0), (.012, .09), (.028, .10), (.030, .13), (.018, .15), (0, .152)], 'gloss', (.04, cowl - .82, .62 + c['zb'] * .5), 'Z', 12)); o += [lathe([(.022, 0), (.020, .018), (0, .02)], 'silver', (.04 + k * .08, yd - .045, zc - .215), (0, -1, .15), 14) for k in (-1, 0, 1)]
    for s in (-1, 1):
        y0, y1 = -1.15, cowl - .25; o.append(box((.05, y1 - y0, zb - .30), (s * (xi + .005), (y0 + y1) / 2, (zb + .30) / 2), 'soft', .02, 2)); o.append(box((.07, y1 - y0 + .2, .035), (s * (xi - .005), (y0 + y1) / 2, zb + .005), 'soft', .014, 2)); o.append(box((.075, .62, .07), (s * (xi - .045), ey + .12, zb - .23), 'soft2', .02, 2)); o.append(box((.02, .16, .03), (s * (xi - .03), ey + .42, zb - .12), 'silver', .008, 2)); o.append(box((.03, .70, .20), (s * (xi - .025), ey + .1, zb - .36), 'cloth', .012, 1))
        xt = float(hw(rf)) - .03 - c['tum'] - .035; o.append(tube([(s * (xi + .015), cowl + .12, zc - .05), (s * (xi * .55 + xt * .45), cowl * .52 + rf * .48, zc * .5 + top * .5 + .015), (s * xt, rf + .02, top - .02), (s * (xt + .01), rf - .35, top - .015), (s * (xt + .01), -1.1, top - .03)], .03, 'roofl', 8, 5, radii=[.050, .040, .036, .034, .034])); o.append(tube([(s * xi, ey - .42, zb), (s * (xt + .03), ey - .46, top)], .06, 'roofl', 8, 1))
        o.append(box((.34, .025, .13), (s * .36, rf - .06, top - .045), 'roofl', .012, 2, Matrix.Rotation(-.35, 3, 'X')))
    o.append(box(((xi - .16) * 2, rf + 1.15, .03), (0, (rf - 1.15) / 2, top + .015), 'roofl', .01, 1)); o.append(box((.24, .035, .068), (0, rf + .13, top - .115), 'gloss', .014, 3)); o.append(box((.20, .006, .050), (0, rf + .110, top - .115), 'silver', .004, 1)); o.append(tube([(0, rf + .14, top - .1), (0, rf + .16, top - .02)], .01, 'gloss', 6, 1)); o.append(box((xi * 2, 2.6, .02), (0, cowl - 1.3, c['zb'] + .10), 'cloth', 0))
    o.append(box((.50, .50, .16), (-ex, ey - .06, .42 + c['zb'] * .6), 'cloth', .06, 3)); o.append(box((.50, .14, .62), (-ex, ey - .36, .78 + c['zb'] * .6), 'cloth', .06, 3, Matrix.Rotation(-.16, 3, 'X'))); o.append(box((.26, .10, .17), (-ex, ey - .44, 1.20 + c['zb'] * .6 - .06), 'cloth', .04, 3))
    cab = join(o, 'cabin_' + kind); ao(cab, .45, 40); G.node(cab.name, [prim(G, cab, 'kit')]); wy, wz = ey + .43, min(zc - .055, ez - .30); meta[nm]['eye'] = [ex, ey, ez]; meta[nm]['wheel'] = [ex, wy, wz]; meta[nm]['screen'] = [ex, yd - .022, zc - .085, .34, .115]; meta[nm]['nav'] = [.04 if kind != 'van' else 0, yd - .047, zc - .06, .25, .145]
meta['sedan_taxi'].update({k: meta['sedan'][k] for k in ('eye', 'wheel', 'screen', 'nav')})
# ---- steering wheel, facing +y, turned about y
o = [tube([(.182 * math.cos(a), 0, .182 * math.sin(a)) for a in [2 * math.pi * k / 24 for k in range(24)]], .0155, 'leatherb', 10, 2, cyc=True), box((.15, .05, .11), (0, .012, -.005), 'soft', .025, 3), box((.10, .018, .030), (-.115, .008, .0), 'soft', .008, 2), box((.10, .018, .030), (.115, .008, .0), 'soft', .008, 2), box((.032, .018, .11), (0, .008, -.115), 'silver', .008, 2), lathe([(.016, 0), (.015, .004), (0, .005)], 'silver', (0, -.014, .0), (0, -1, 0), 16)]
sw = join(o, 'steering'); ao(sw, .2, 32); G.node('steering', [prim(G, sw)])
# ---- road wheel, radius .335, outside towards +x
r = .335
def wheel(sg, det):
    o = [lathe([(r * .70, -.10), (r * .93, -.105), (r, -.075), (r, .075), (r * .93, .105), (r * .70, .10)], 'tyre', (0, 0, 0), 'X', sg), lathe([(r * .70, .100), (r * .66, .092), (r * .64, .02), (.05, .01), (0, .01)], 'dark', (0, 0, 0), 'X', sg), lathe([(0, -.09), (r * .72, -.10)], 'dark', (0, 0, 0), 'X', sg)]
    for k in range(10 if det else 5):
        a = k / 10 * 6.2832 + (.10 if k % 2 else -.10) + .2 if det else k / 5 * 6.2832; b = (k // 2) * 2 / 10 * 6.2832 + .3 if det else a; o.append(tube([(.072, .03 * math.cos(b), .03 * math.sin(b)), (.078, r * .4 * math.cos(a), r * .4 * math.sin(a)), (.092, r * .67 * math.cos(a), r * .67 * math.sin(a))], .019 if det else .04, 'rim', 4 if det else 3, 1, caps=False))
    o.append(lathe([(r * .70, .101), (r * .655, .096)], 'rim', (0, 0, 0), 'X', sg)); return o
w = join(wheel(24, 1), 'wheel'); ao(w, .1, 24); G.node('wheel', [prim(G, w)]); w = join(wheel(12, 0), 'wheel_lo'); ao(w, .1, 24); G.node('wheel_lo', [prim(G, w)])
G.save(SCRATCH + '/drive.glb'); tojson(SCRATCH + '/drive.glb', 'cars'); print('tris', G.tris)
# ---- the cars that stood in the baked street
PR = pickle.load(open(SCRATCH + '/props.pkl', 'rb')); CO = json.load(open(SCRATCH + '/colliders.json')); park = {}
for q in PR:
    if q['lod'] == 'lo' and q['mat'].startswith('car_'): park[q['car']] = [CO[q['car']][0], -CO[q['car']][1], q['mat'][4:], [round(float(v), 3) for v in q['tint'][0]]]
json.dump(dict(spec=meta, street=[park[k] for k in sorted(park)]), open(OUT + 'cars.json', 'w'), separators=(',', ':')); print(len(park), meta['sedan'])
