"""Collision map from the real geometry: everything standing between ankle and head height -> assets/collide.json
{ rects: [x0,y0,x1,y1 ...], circles: [x,y,r ...] } in centimetres, street coordinates (y runs down the street). Parked cars are separate bodies (world.json colliders)."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
import pickle
from scipy import ndimage as nd
D = pickle.load(open(SCRATCH + '/street.pkl', 'rb')); PR = pickle.load(open(SCRATCH + '/props.pkl', 'rb'))
RES = .08; X0, X1, Y0, Y1 = -58, 58, -34, 368; LO, HI = .36, 1.75
nx, ny = round((X1 - X0) / RES), round((Y1 - Y0) / RES); occ = np.zeros((nx, ny), bool)
def paint(T):                                            # T: n,3,3 triangles; sample each one densely, keep samples in the height band
    T = T[(T[:, :, 2].max(1) > LO) & (T[:, :, 2].min(1) < HI)]
    if not len(T): return
    e = np.maximum(np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 0], axis=1)), np.linalg.norm(T[:, 2] - T[:, 1], axis=1)); k = np.clip(np.ceil(e / (RES * .6)), 1, 700).astype(int); k = 2 ** np.ceil(np.log2(k)).astype(int)
    for m in np.unique(k):
        a, b = np.meshgrid(np.arange(m + 1) / m, np.arange(m + 1) / m); s = a + b <= 1 + 1e-9; a, b = a[s], b[s]; t = T[k == m]
        for i in range(0, len(t), max(1, 3000000 // len(a))):
            c = t[i:i + max(1, 3000000 // len(a))]; p = c[:, 0, None] + (c[:, 1] - c[:, 0])[:, None] * a[None, :, None] + (c[:, 2] - c[:, 0])[:, None] * b[None, :, None]; p = p.reshape(-1, 3); p = p[(p[:, 2] > LO) & (p[:, 2] < HI)]
            ix = ((p[:, 0] - X0) / RES).astype(int); iy = ((p[:, 1] - Y0) / RES).astype(int); q = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny); occ[ix[q], iy[q]] = True
Q = np.array([q[0] for q in D['LM']] + [q[0] for q in D['DT']]); paint(Q[:, [0, 1, 2]]); paint(Q[:, [0, 2, 3]]); street = occ.copy()
for o in PR:
    if o['mat'] != 'leaf' and not o['name'].startswith('car') and o['name'] not in ('peri', 'cala'): paint(o['p'].reshape(-1, 3, 3))
def disc(r): k = int(np.ceil(r / RES)); a, b = np.mgrid[-k:k + 1, -k:k + 1]; return a * a + b * b <= (r / RES) ** 2
grow = lambda m, r: nd.distance_transform_edt(~m) * RES <= r
# what a 27 cm wide disc starting on the road can reach is open; gaps, recesses and house interiors behind it are filled in
lab, _ = nd.label(~grow(occ, .27)); start = lab[int((0 - X0) / RES), int((0 - Y0) / RES)]; reach = grow(lab == start, .27); solid = ~reach
lab, n = nd.label(solid); box = nd.find_objects(lab); circ = []; big = np.zeros_like(solid)
for i, b in enumerate(box):
    w, h = [(q.stop - q.start) * RES for q in b]; a = lab[b] == i + 1
    if a.sum() < 3: continue
    cx, cy = X0 + (b[0].start + b[0].stop) / 2 * RES, Y0 + (b[1].start + b[1].stop) / 2 * RES
    if max(w, h) < .9 and max(w, h) / min(w, h) < 1.7: circ += [round(cx * 100), round(cy * 100), round(max(.06, (w + h) / 4 - .02) * 100)]
    else: big[b] |= a
shell = big & grow(reach, .7); rect = []; todo = shell.copy()
for i, j in np.argwhere(shell):                          # greedy cover: overlapping solid cells is fine, reachable cells never
    if not todo[i, j]: continue
    best = None
    y1 = j
    while y1 + 1 < ny and big[i, y1 + 1] and y1 - j < 600: y1 += 1
    x1 = i
    while x1 + 1 < nx and big[x1 + 1, j:y1 + 1].all(): x1 += 1
    a = (x1 - i + 1) * (y1 - j + 1); x2 = i
    while x2 + 1 < nx and big[x2 + 1, j]: x2 += 1
    y2 = j
    while y2 + 1 < ny and big[i:x2 + 1, y2 + 1].all(): y2 += 1
    if (x2 - i + 1) * (y2 - j + 1) > a: x1, y1 = x2, y2
    todo[i:x1 + 1, j:y1 + 1] = False; rect += [round((X0 + i * RES) * 100), round((Y0 + j * RES) * 100), round((X0 + (x1 + 1) * RES) * 100), round((Y0 + (y1 + 1) * RES) * 100)]
# walking line on each pavement: the widest way between the tree pits and the shop fronts, one point every half metre
dist = nd.distance_transform_edt(~solid) * RES; ys = np.arange(-24, 324.1, .5); path = []; clear = []
for side in (-1, 1):
    xs = np.arange(5.0, 8.8, RES); c = np.array([dist[((side * xs - X0) / RES).astype(int), int((y - Y0) / RES)] for y in ys]); cost = 1 / np.maximum(c, .04) ** 2 + .5 * np.abs(xs - 6.5); cost[c < .34] += 400
    acc = cost.copy(); back = np.zeros(cost.shape, int); step = np.abs(xs[:, None] - xs[None]); step = np.where(step > .41, 1e6, 25 * step ** 2)
    for i in range(1, len(ys)): t = acc[i - 1][None] + step; back[i] = t.argmin(1); acc[i] += t.min(1)
    k = [acc[-1].argmin()]
    for i in range(len(ys) - 1, 0, -1): k.append(back[i][k[-1]])
    k = np.array(k[::-1]); x = xs[k]
    at = lambda x: np.array([dist[int((side * a - X0) / RES), int((y - Y0) / RES)] for a, y in zip(x, ys)]); print('  raw', at(x).min().round(2), ys[at(x) < .3][:20])
    for _ in range(6): q = nd.gaussian_filter1d(x, .8); x = np.where(at(q) >= np.minimum(at(x), .42), q, x)      # smooth, but never closer than 42 cm
    cl = np.array([dist[int((side * a - X0) / RES), int((y - Y0) / RES)] for a, y in zip(x, ys)]); print('path', side, 'clearance min', cl.min().round(2), 'below 30cm:', (cl < .30).sum()); path.append((side * x * 100).round().astype(int).tolist()); clear.append((np.minimum(cl, 2.5) * 100).round().astype(int).tolist())
json.dump(dict(rects=rect, circles=circ, y0=-24, step=.5, paths=path, clear=clear), open(OUT + 'collide.json', 'w'), separators=(',', ':')); print('rects', len(rect) // 4, 'circles', len(circ) // 3, os.path.getsize(OUT + 'collide.json') // 1024, 'KB')
from PIL import Image
im = np.full((nx, ny), 255, 'u1'); im[solid] = 150; im[occ] = 0; Image.fromarray(im).save(SCRATCH + '/occ.png')
