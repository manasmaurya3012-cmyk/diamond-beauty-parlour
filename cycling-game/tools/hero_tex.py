"""The player, step 3: paints the atlas (skin with stubble, fleece, grey jersey, dark denim, gloves) -> assets/man.webp, man_n.webp, man_r.webp, manhair.webp"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from hero_man import *
from PIL import Image, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as blur, distance_transform_edt
A = 2048; G = np.load(SCRATCH + '/hero_geo.npz'); BK = np.load(SCRATCH + '/hero_bake.npz'); names = list(G['names']); p = man(); J = joints(p); y0 = float(G['y0']); NK = J['neck01____head'][1]
TILE = dict(cloth=(0, 0, 1152, 1152), outfit=(1152, 0, 896, 896), face=(1152, 896, 640, 896), shoes=(0, 1152, 512, 512), hand=(0, 1664, 1152, 384), eye=(1792, 896, 256, 256), plain=(1792, 1160, 128, 128)); rg = np.random.default_rng(5)
# where every texel sits on the body (decimetres, y up)
POS = np.full((A, A, 3), np.nan, 'f4'); KID = np.full((A, A), -1, 'i2'); P = G['P'].reshape(-1, 3, 3); P = np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1) * 10; U = G['U'].reshape(-1, 3, 2) * A; U[..., 1] = A - U[..., 1]; K = G['K'][::3]
for t in range(len(P)):
    u = U[t]; x0, y0_ = np.floor(u.min(0) - 1).astype(int).clip(0); x1, y1 = np.ceil(u.max(0) + 1).astype(int).clip(0, A - 1); xx, yy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0_, y1 + 1)); a, b, c = u; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(d) < 1e-9: continue
    X, Y = xx + .5, yy + .5; l0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d; l1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d; l2 = 1 - l0 - l1; e = .06 + 1.2 / max(4, abs(d) ** .5); m = (l0 > -e) & (l1 > -e) & (l2 > -e); inside = (l0 >= 0) & (l1 >= 0) & (l2 >= 0); m &= inside | (KID[yy, xx] < 0)
    POS[yy[m], xx[m]] = l0[m][:, None] * P[t, 0] + l1[m][:, None] * P[t, 1] + l2[m][:, None] * P[t, 2]; KID[yy[m], xx[m]] = K[t]
is_ = {n: KID == i for i, n in enumerate(names)}; is_['neck'] = is_['head'].copy(); is_['neck'][:, 1152:] = False; is_['head'][:, :1152] = False; Q = np.nan_to_num(POS, nan=1e3); AO = BK['ao'].astype('f4') / 255; AO[KID < 0] = 1
C = np.full((A, A, 3), 60., 'f4'); RO = np.full((A, A), .85, 'f4'); ME = np.zeros((A, A), 'f4'); N = np.zeros((A, A, 3), 'f4'); N[..., 2] = 1
noise = lambda s, k=0: (lambda n: n / (n.std() + 1e-6))(blur(np.random.default_rng(k).normal(0, 1, (A, A)).astype('f4'), s, mode='wrap'))
def bump(h, k): gy, gx = np.gradient(h); return -gx * k, gy * k
def tex(f, t, size=None): x, y, w, h = TILE[t]; return np.asarray(Image.open(TX + f).convert('RGB').resize((w, h), Image.LANCZOS)).astype('f4')
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ---- hoodie
m = is_['hoodie']; q = Q[m]; f1, f2, f3 = noise(.8, 1)[m], noise(2.2, 2)[m], noise(14, 3)[m]; L = 1 + .10 * f1 + .035 * f2 + .04 * f3; c = np.load(SCRATCH + '/hero_cloth.npz'); hp = np.stack([c['hp'][:, 0], c['hp'][:, 2], -c['hp'][:, 1]], 1) * 10
from collections import Counter
cn = Counter(tuple(sorted((int(f[i]), int(f[(i + 1) % 4])))) for f in c['hf'] for i in range(4)); bv = np.unique([k for k, v in cn.items() if v == 1]); b = hp[bv]; zipv = b[(b[:, 2] > .55) & (np.abs(b[:, 0]) < 1.6) & (b[:, 1] > .15) & (b[:, 1] < NK - .15)]; print('zip points', len(zipv)); dz = cKDTree(zipv).query(q)[0]
rk = cKDTree(hp); _, ni = rk.query(q); rib = c['rib'][ni]; near_h = cKDTree(np.stack([c['dp'][:, 0], c['dp'][:, 2], -c['dp'][:, 1]], 1) * 10).query(q)[0] < .05
wr = {k: J[f'wrist.{k}____head'] for k in 'LR'}; el = {k: J[f'lowerarm01.{k}____head'] for k in 'LR'}; ang = np.zeros(len(q))
for k, sg in (('L', 1), ('R', -1)):
    d = wr[k] - el[k]; d /= np.linalg.norm(d); u1 = np.cross(d, [0, 1, 0]); u1 /= np.linalg.norm(u1); u2 = np.cross(d, u1); r_ = q - wr[k]; on = q[:, 0] * sg > 2.4; ang[on] = np.arctan2(r_[on] @ u2, r_[on] @ u1) * 34
hemz = np.abs(q[:, 0]) < 2.4; ang[hemz] = (np.arctan2(q[hemz, 0], q[hemz, 2]) * 120); rw = np.where(near_h, 0, rib); L *= 1 + rw * (.24 * np.sin(ang) - .06); edge = np.exp(-((rib - .5) / .16) ** 2) * (~near_h); L *= 1 - .35 * edge
for sg in (-1, 1):                                     # slanted pockets
    a_, b_ = np.array([1.62 * sg, 1.05]), np.array([1.12 * sg, 2.15]); d = b_ - a_; t = np.clip(((q[:, :2] - a_) @ d) / (d @ d), 0, 1); dd = np.linalg.norm(q[:, :2] - a_ - t[:, None] * d, axis=1); fr = q[:, 2] > .5; L[fr & (dd < .022)] *= .35; L[fr & (np.abs(dd - .075) < .010)] *= .72
sh = {k: J[f'upperarm01.{k}____head'] for k in 'LR'}
for k, sg in (('L', 1), ('R', -1)):
    d = el[k] - sh[k]; d /= np.linalg.norm(d); s_ = (q - sh[k]) @ d - .15 + .0; on = (q[:, 0] * sg > 1.2) & (q[:, 1] > 3.2) & ~near_h; L[on & (np.abs(s_) < .018)] *= .55; L[on & (np.abs(np.abs(s_) - .06) < .010)] *= .80
base = np.array([37, 37, 40.]); col = base * L[:, None]; tape = sm(.13, .10, dz) * (~near_h); met = sm(.050, .032, dz) * (~near_h); col = col * (1 - tape[:, None] * .35); col = col * (1 - met[:, None]) + np.array([96, 95, 93.]) * (.92 + .08 * f1[:, None]) * met[:, None]; C[m] = col; RO[m] = .93 - .5 * met; ME[m] = met * .8
n = BK['nor'][m].astype('f4') / 127.5 - 1; n[near_h | (n[:, 2] < .45)] = [0, 0, 1]; AO[m] = np.where(near_h, np.maximum(AO[m], .72), np.maximum(AO[m], .34)); h = noise(1.0, 7) * .5 + noise(.6, 8) * .3; bx, by = bump(h, .16); n[:, 0] += bx[m]; n[:, 1] += by[m]; N[m] = n
# ---- t-shirt and jeans
o = tex('outfit_male_casualsuit04.jpg', 'outfit'); on = tex('outfit_male_casualsuit04_normal.jpg', 'outfit') / 127.5 - 1; x, y, w, h_ = TILE['outfit']; full = np.zeros((A, A, 3), 'f4'); full[y:y + h_, x:x + w] = o; fn = np.zeros((A, A, 3), 'f4'); fn[..., 2] = 1; fn[y:y + h_, x:x + w] = on
m = is_['jeans']; lum = full[m] @ [.3, .59, .11] / 255; lum = np.clip(lum, 0, 1); t = np.clip((lum - .12) / .62, 0, 1) ** 1.25; wv = noise(.7, 21)[m]; col = np.array([36, 40, 48.]) + t[:, None] * np.array([66, 73, 82.]); C[m] = col * (1 + .10 * wv[:, None]); RO[m] = .88; k = fn[m]; k[:, :2] *= 1.25; N[m] = k
m = is_['tee']; f1, f2, f3 = noise(.7, 31)[m], noise(1.6, 32)[m], noise(20, 33)[m]; yy = Q[m][:, 1]; col = np.array([112, 113, 117.]) * (1 + .06 * f1 + .012 * f2 + .015 * f3)[:, None]; collar = np.exp(-((yy - (NK - .02)) / .02) ** 2); tb = c0_ = None; o_ = proxy(find('outfits', 'male_casualsuit04')['file'], p); e_ = Counter(tuple(sorted((int(f[i]), int(f[(i + 1) % len(f)])))) for f in o_['faces'] for i in range(len(f))); bb = np.unique([k for k, v in e_.items() if v == 1]); bb = o_['p'][bb]; bb = bb[(bb[:, 1] > NK - .9) & (np.abs(bb[:, 0]) < 1.1)]; dc = cKDTree(bb).query(Q[m])[0]; col *= (1 - .10 * sm(.20, .17, dc) - .35 * np.exp(-((dc - .19) / .012) ** 2) + .06 * sm(.18, .16, dc) * np.sin(np.arctan2(Q[m][:, 0], Q[m][:, 2]) * 150))[:, None]; C[m] = col; RO[m] = .92; ln = np.stack([blur(fn[..., i], 3) for i in range(2)], -1); logo = 0; k = fn[m]; k[:, :2] = ln[m] * 1.2; fold = noise(16, 35) + .5 * noise(7, 36); bx, by = bump(fold, 1.1); k[:, 0] += bx[m]; k[:, 1] += by[m]; N[m] = k
# ---- shoes
x, y, w, h_ = TILE['shoes']; s_ = tex('outfit_shoes02.jpg', 'shoes'); g_ = s_ @ [.3, .59, .11]; full = np.zeros((A, A, 3), 'f4'); full[y:y + h_, x:x + w] = (g_[..., None] * .82 + s_ * .18) * .78; m = is_['shoes']; C[m] = full[m]; RO[m] = .72
# ---- gloves: thin black leather, stitched
m = is_['gloves']; f1, f2 = noise(.9, 41)[m], noise(3, 42)[m]; C[m] = np.array([42, 41, 42.]) * (1 + .16 * f1 + .10 * f2)[:, None]; RO[m] = .52 + .05 * f2; h = noise(1.2, 43) * .6 + noise(3.2, 44) * .9; bx, by = bump(h, .30); k = np.stack([bx[m], by[m], np.ones(m.sum())], 1); N[m] = k
# ---- face
def stubble(q, lip):
    X, Y, Z = q.T; ax = np.abs(X); line = np.interp(Z, [.2, .70, .92, 1.05, 1.25, 1.5], [6.8, 7.20, 7.00, 6.82, 6.66, 6.60])     # cheek line, sideburn to chin
    jaw = sm(.12, -.16, Y - line) * sm(5.80, 6.35, Y) * sm(.05, .45, Z); ring = np.sqrt((X / .50) ** 2 + ((Y - 6.70) / .30) ** 2); goat = sm(1.18, .95, ring) * sm(6.95, 6.88, Y) * (Z > .8); side = sm(.24, .10, np.abs(Z - .90)) * sm(7.7, 7.2, Y) * (ax > .5) * sm(6.9, 7.0, Y)
    return np.clip(np.maximum.reduce([jaw * .88, goat * .95, side]), 0, 1) * (1 - lip)
x, y, w, h_ = TILE['face']; cr = (.62, .12, 1, .88); full = np.zeros((A, A, 3), 'f4')
for f, k in (('skin_young_caucasian_male.jpg', .62), ('skin_middleage_caucasian_male.jpg', .38)): im = Image.open(TX + f).convert('RGB'); full[y:y + h_, x:x + w] += k * np.asarray(im.crop([int(v * 2048) for v in cr]).resize((w, h_), Image.LANCZOS)).astype('f4')
m = is_['head']; q = Q[m]; c = full[m]; ax = np.abs(q[:, 0]); X, Y, Z = q.T
g_ = c.mean(1, keepdims=True); c = g_ + (c - g_) * .93; c *= np.array([.955, .90, .86]); lip = np.clip((c[:, 0] - c[:, 1] * 1.42 - 4) / 22, 0, 1) * (ax < .42) * (np.abs(Y - 6.66) < .22) * (Z > .9)
bd = stubble(q, lip); dots = np.clip(noise(.50, 51)[m] * .55 + noise(.75, 52)[m] * .25 + .25, 0, 1.5); shade = bd * (.34 + .26 * dots) * (.90 + .18 * np.clip(noise(12, 53)[m], -1, 1)); shade = np.clip(shade, 0, .82); c = c * (1 - shade[:, None]) + np.array([44, 35, 31.]) * shade[:, None]
c = c * (1 - .35 * lip[:, None]) + np.array([128, 82, 72.]) * .35 * lip[:, None]; scalp = sm(-.05, .10, Y - hairline(X, Z) + .02 * noise(1.5, 58)[m]) * ((ax < .80) | (Y > 7.46)); c = c * (1 - .86 * scalp[:, None]) + np.array([30, 25, 22.]) * .86 * scalp[:, None]; c *= (1 + .018 * noise(1.1, 54)[m] + .02 * noise(9, 55)[m])[:, None]; gb = is_['head']; hb = G['hK'] == 1; Pb = G['hP'][hb].reshape(-1, 3, 3); Pb = np.stack([Pb[..., 0], Pb[..., 2], -Pb[..., 1]], -1) * 10; Ub = G['hU'][hb].reshape(-1, 3, 2).copy(); ba = np.asarray(Image.open(TX + 'eyebrows_eyebrow009.png').convert('RGBA').resize((512, 256), Image.LANCZOS)).astype('f4')[..., 3] / 255
w_ = rg.dirichlet((1, 1, 1), (len(Pb), 260)); Sp = np.einsum('tsk,tkc->tsc', w_, Pb).reshape(-1, 3); Su = np.einsum('tsk,tkc->tsc', w_, Ub).reshape(-1, 2); px_ = np.clip(Su[:, 0] * 1024, 0, 511).astype(int); py_ = np.clip((1 - Su[:, 1]) * 2048 - 1024, 0, 255).astype(int); av = ba[py_, px_]; dd, ii = cKDTree(Sp).query(q, k=3, distance_upper_bound=.30); ok = np.isfinite(dd[:, 0]) & (q[:, 2] > .8); ab = np.zeros(len(q)); ab[ok] = np.where(np.isfinite(dd[ok]), av[np.minimum(ii[ok], len(av) - 1)], 0).mean(1) * (dd[ok, 0] < np.percentile(dd[ok, 0], 5) + .16); print('brow texels', (ab > .3).sum()); ab = np.clip(ab * (1.05 + .25 * noise(.6, 71)[m]), 0, .92)[:, None]; c = c * (1 - ab) + np.array([36, 28, 24.]) * ab
C[m] = c; RO[m] = .50 + .12 * bd - .10 * lip + .03 * noise(3, 56)[m]
lum = blur(full @ np.array([.3, .59, .11], 'f4'), .8) - blur(full @ np.array([.3, .59, .11], 'f4'), 5); hh = lum * .045 + noise(1.0, 57) * .10; st = np.zeros((A, A), 'f4'); st[m] = shade; hh += blur(st, .6) * .9; bx, by = bump(hh, .55); N[m] = np.stack([bx[m], by[m], np.ones(m.sum())], 1)
FM = is_['head']; nf = FM & (Q[..., 1] < 6.35) & (Q[..., 1] > 5.9); skin_c = np.median(C[nf], 0) if nf.sum() > 50 else np.array([176, 128, 104.]); print('neck colour', skin_c)
m = is_['neck']; q = Q[m]; bd = stubble(q, np.zeros(len(q))); seam_k = cKDTree(Q[FM][::3]); dn, ni = seam_k.query(q); near = C[FM][::3][ni]; nb_ = (dn < .12) & (bd < .1) & (q[:, 1] < hairline(q[:, 0], q[:, 2]) - .15); fc = np.median(near[nb_], 0); print('joint colour', fc, nb_.sum()); flat = fc * (1 + .02 * noise(1.1, 61)[m] + .03 * noise(8, 62)[m])[:, None]; dots = np.clip(noise(.5, 63)[m] * .5 + .3, 0, 1.5); sh_ = np.clip(bd * (.30 + .36 * dots), 0, .8)[:, None]; hair_n = sm(-.05, .1, q[:, 1] - hairline(q[:, 0], q[:, 2]))[:, None] * (q[:, 2] < .3)[:, None] * .86; flat = flat * (1 - sh_) + np.array([44, 35, 31.]) * sh_; flat = flat * (1 - hair_n) + np.array([30, 25, 22.]) * hair_n; k = np.clip(1 - dn / .22, 0, 1)[:, None]; C[m] = flat * (1 - k) + near * k; RO[m] = .55
AO[is_['eyes']] = np.maximum(AO[is_['eyes']], .80)
x, y, w, h_ = TILE['eye']; e = np.asarray(Image.open(TX + 'eyes_brown.png').convert('RGB').resize((w, h_), Image.LANCZOS)).astype('f4'); full[:] = 0; full[y:y + h_, x:x + w] = (e * .35 + e.mean(-1, keepdims=True) * np.array([1.12, .98, .84]) * .65); m = is_['eyes']; C[m] = full[m]; RO[m] = .30
m = is_['cords']; C[m] = 46 * (1 + .25 * np.sin(Q[m][:, 1] * 260))[:, None] * np.array([1, 1, 1.03]); tip = Q[m][:, 1] < (NK - .55) - 1.62; k = C[m]; k[tip] = [120, 118, 112]; C[m] = k
C *= (.30 + .70 * np.clip(AO * 1.12, 0, 1))[..., None]
ln = np.linalg.norm(N, axis=2, keepdims=True); N /= np.maximum(ln, 1e-6); mask = KID >= 0; ii = distance_transform_edt(~mask, return_distances=False, return_indices=True)
def fill(a): return a[ii[0], ii[1]]
save = lambda a, f, q, s=None: (lambda im: (im.resize((s, s), Image.LANCZOS) if s else im).save(OUT + f, quality=q, method=5))(Image.fromarray(np.clip(a + .5, 0, 255).astype('u1')))
save(fill(C), 'man.webp', 88); save(fill((N * .5 + .5) * 255), 'man_n.webp', 90, 1024); save(np.stack([fill(AO) * 255, fill(RO) * 255, fill(ME) * 255], -1), 'man_r.webp', 84, 512)
# ---- hair sheet, 1024 x 2048 squeezed to 1024 x 1024
H = np.zeros((2048, 1024, 4), 'f4'); r2 = np.random.default_rng(9); st = blur(r2.normal(0, 1, (1024, 1024)), (26, .8)); st = st / st.std() * .5 + .55 * (lambda v: v / v.std())(blur(r2.normal(0, 1, (1024, 1024)), (60, 3.5))); H[:1024, :, :3] = np.array([17, 13, 11.]) + np.clip(.5 + .5 * st, 0, 1.6)[..., None] * np.array([29, 22, 17.])
v_ = 1 - (np.arange(1024)[:, None] + .5) / 1024; H[:1024, :, 3] = 255 * np.clip((v_ - .12 - .035 * np.clip(st, -1.2, 1.5)) / .03, 0, 1)
for f, x, dark in (('eyebrows_eyebrow009.png', 0, .8), ('eyelashes_eyelashes01.png', 512, .5)): a = np.asarray(Image.open(TX + f).convert('RGBA').resize((512, 256), Image.LANCZOS)).astype('f4'); H[1024:1280, x:x + 512, :3] = np.array([38, 29, 24.]) * dark; H[1024:1280, x:x + 512, 3] = a[..., 3]
yy = np.linspace(0, 1, 768)
for k in range(8):
    for s_ in range(46):
        r0 = rg.uniform(.10, .90); r1 = .5 + (r0 - .5) * rg.uniform(.25, .85) + rg.normal(0, .05); wv = rg.normal(0, .02); ln_ = rg.uniform(.62, 1.0); xc = (r0 + (r1 - r0) * yy ** 1.3 + wv * np.sin(yy * 5)) * 128; wd = rg.uniform(1.3, 2.6) * np.clip((ln_ - yy) / .35, 0, 1) ** .6; br = rg.uniform(.35, 1.25) * (.55 + .45 * yy); xs = np.arange(128) + .5;  al = np.clip(wd[:, None] - np.abs(xs[None] - xc[:, None]) + .5, 0, 1); blk = H[1280:, k * 128:(k + 1) * 128]; cl = np.array([18, 14, 11.]) + np.array([42, 32, 25.]) * br[:, None]; blk[..., :3] = blk[..., :3] * (1 - al[..., None]) + cl[:, None] * al[..., None]; blk[..., 3] = np.maximum(blk[..., 3], al * 255)
al = H[..., 3] > 100; ii = distance_transform_edt(~al, return_distances=False, return_indices=True); H[..., :3] = H[..., :3][ii[0], ii[1]]
Image.fromarray(np.clip(H, 0, 255).astype('u1'), 'RGBA').resize((1024, 1024), Image.LANCZOS).save(OUT + 'manhair.webp', quality=88, method=5)
