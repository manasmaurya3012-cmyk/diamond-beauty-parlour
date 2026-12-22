"""8 distinct pedestrians -> assets/peds.glb + one 1024 atlas each."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from human import *
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
import zlib
# simplified rig used by the game: name, parent, joint, MakeHuman bones merged into it
RIG = [('hips', None, 'pelvis.L', ['root', 'pelvis.L', 'pelvis.R', 'spine05']),
 ('spine', 'hips', 'spine04', ['spine04', 'spine03']),
 ('chest', 'spine', 'spine02', ['spine02', 'spine01', 'breast.L', 'breast.R', 'clavicle.L', 'clavicle.R', 'shoulder01.L', 'shoulder01.R']),
 ('head', 'chest', 'neck02', None)]
for s in 'LR':
    RIG += [(f'uarm{s}', 'chest', f'upperarm01.{s}', [f'upperarm01.{s}', f'upperarm02.{s}']),
            (f'farm{s}', f'uarm{s}', f'lowerarm01.{s}', [f'lowerarm01.{s}', f'lowerarm02.{s}', f'wrist.{s}'] + [b for b in BN if (b.startswith('finger') or b.startswith('metac')) and b.endswith('.' + s)]),
            (f'thigh{s}', 'hips', f'upperleg01.{s}', [f'upperleg01.{s}', f'upperleg02.{s}']),
            (f'shin{s}', f'thigh{s}', f'lowerleg01.{s}', [f'lowerleg01.{s}', f'lowerleg02.{s}']),
            (f'foot{s}', f'shin{s}', f'foot.{s}', [f'foot.{s}'] + [b for b in BN if b.startswith('toe') and b.endswith('.' + s)])]
RN = [r[0] for r in RIG]
R = np.zeros((len(BN), len(RIG)))
for i, r in enumerate(RIG):
    for b in (r[3] or []): R[BN.index(b), i] = 1
R[R.sum(1) == 0, RN.index('head')] = 1

A = 1024
TILES = dict(outfit=(0, 0, 640, 640), coat=(0, 640, 384, 384), face=(640, 0, 384, 512), hand=(640, 512, 384, 128), shoes=(384, 640, 320, 320), hair=(704, 640, 320, 320), eye=(384, 960, 64, 64), brow=(448, 960, 128, 64), plain=(576, 960, 64, 64), hat=(640,960,64,64))
def place(uv, t, crop=(0, 0, 1, 1)):
    x, y, w, h = TILES[t]; u = (uv[:, 0] - crop[0]) / (crop[2] - crop[0]); v = ((1 - uv[:, 1]) - crop[1]) / (crop[3] - crop[1])
    m = 1.5; return np.stack([(x + m + np.clip(u, 0, 1) * (w - 2 * m)) / A, (y + m + np.clip(v, 0, 1) * (h - 2 * m)) / A], 1)
def paste(im, tex, t, crop=(0, 0, 1, 1), tint=None, bright=1, sat=1):
    s = tex if isinstance(tex, Image.Image) else Image.open(MH + 'textures/' + tex); s = s.convert('RGBA'); W0, H0 = s.size
    s = s.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    x, y, w, h = TILES[t]; al = s.getchannel('A'); rgb = s.convert('RGB')
    if al.getextrema()[0] < 250:   # bleed colour under alpha
        bg = Image.new('RGB', rgb.size, tuple(int(c) for c in np.asarray(rgb)[np.asarray(al) >= np.percentile(np.asarray(al), 90)].mean(0))); bg.paste(rgb, mask=al); rgb = bg
    rgb = rgb.resize((w, h), Image.LANCZOS); al = al.resize((w, h), Image.LANCZOS)
    rgb = ImageEnhance.Color(rgb).enhance(sat)
    a = np.asarray(rgb).astype('f4') / 255
    if tint is not None: a = a * np.array(tint)
    a = np.clip(a * bright, 0, 1); im.paste(Image.merge('RGBA', [*Image.fromarray((a * 255).astype('u1')).split(), al]), (x, y))

def cloth_tile(col, style='wool', seed=0, n=384):
    """u=.5 is the front of the body, v runs hem -> collar over the coat's own height."""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[:n, :n]; u = xx / n; v = 1 - yy / n
    big = Image.fromarray((r.random((n, n)) * 255).astype('u1')); b = np.asarray(big.filter(ImageFilter.GaussianBlur(16))).astype('f4'); b = (b - b.mean()) / b.std()
    a = r.normal(0, .055, (n, n)) + .05 * b + .025 * np.sin(yy * 2.1)
    L = 1 + a; f = np.abs(u - .5)
    fold = np.sin(u * 60 + b * 1.3) * np.clip(.45 - v, 0, .45) * .28; L += fold
    if style == 'puff':
        k = (v * 9 + .06 * np.sin(u * 40)) % 1; L *= .62 + .48 * np.sin(np.pi * np.clip(k, .02, .98)) ** .55; L *= 1 - .45 * np.exp(-(f / .006) ** 2)
    else:
        L *= 1 - .5 * np.exp(-((u - .487) / .004) ** 2)                      # overlap edge
        for by in (.52, .62, .72, .82):
            for bx in ((.462, .512) if style == 'trench' else (.500,)): L[((u - bx) / .010) ** 2 + ((v - by) / .012) ** 2 < 1] *= .32
        lap = (v > .80) & (np.abs(f - (v - .80) * .32) < .004); L[lap] *= .5
        if style == 'trench': L[np.abs(v - .50) < .018] *= .78; L[np.abs(np.abs(v - .50) - .018) < .003] *= .5
        for sx in (.41, .59): L[(np.abs(u - sx) < .035) & (np.abs(v - .42) < .004)] *= .45
    L *= .82 + .18 * np.clip(v * 3, 0, 1)
    c = np.array(col)[None, None] * L[..., None]; return Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1'))

def coat(p, length, puff):
    """Coat from MakeHuman helper-tights + helper-skirt, pushed outwards."""
    hipy = p[13000:14000, 1].mean(); J = joints(p); hip = J['upperleg01.L____head'][1]; knee = J['lowerleg01.L____head'][1]; neck = J['neck01____head'][1]
    F = GROUPS['helper-tights']; Sk = GROUPS['helper-skirt']; wr = J['wrist.L____head'][0]
    cut = hip + (knee - hip) * length
    leg = R[:, [RN.index(x) for x in ('thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR')]].sum(1); lw = W @ leg
    top = [f for f in F if all(p[i, 1] > hip + .1 and lw[i] < .6 and abs(p[i, 0]) < wr * .99 and p[i, 1] < neck + .55 for i in f)]
    sk = [f for f in Sk if all(p[i, 1] > cut and p[i, 1] < hip + 1.1 for i in f)]
    faces = top + sk; q = p.copy()
    n = np.zeros_like(q)
    for f in faces:
        a = q[list(f)]; k = np.cross(a[2] - a[0], a[3] - a[1]) if len(f) == 4 else np.cross(a[1] - a[0], a[2] - a[0])
        for i in f: n[i] += k
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    rib = np.abs(np.sin(q[:, 1] * 4.6)) * puff * .35 if puff > .15 else np.sin(q[:, 0] * 7 + q[:, 1] * 3) * .02
    q = q + n * (.10 + puff + rib)[:, None]
    ww = W @ R; low = np.clip((hip + .6 - q[:, 1]) / 1.5, 0, 1)[:, None]
    # skirt panels: share weight between hips and the leg on that side
    skv = np.unique(np.concatenate([np.array(f) for f in sk])) if sk else np.array([], int)
    side = np.clip(.5 + q[:, 0] / 1.2, 0, 1); h = np.zeros_like(ww); h[:, RN.index('hips')] = 1; l = h * 0; l[:, RN.index('thighL')] = side; l[:, RN.index('thighR')] = 1 - side
    ww[skv] = (h * (1 - .62 * low) + l * .62 * low)[skv]
    lo, hi = q[np.unique(np.concatenate([np.array(f) for f in faces]))][:, 1].min(), neck + .3
    uv = np.stack([np.arctan2(q[:, 0], q[:, 2] - .15) / 6.283 + .5, (q[:, 1] - lo) / (hi - lo)], 1)
    arm = np.abs(q[:, 0]) > 1.75; uv[arm] = np.stack([.15 + .1 * np.sin(q[:, 2]), np.clip((np.abs(q[:, 0]) - 1.7) / 3.2, 0, .95)], 1)[arm]
    K = 20; c0 = J['neck01____head'].copy(); base = len(q); ring = []
    for lv, (y, rr) in enumerate([(-.18, 1.02), (.18, .86), (.62, .80), (.70, .86), (.25, 1.02)]):
        for i in range(K):
            t = i / K * 6.2832; open_ = .10 if abs(((i / K + .5) % 1) - .5) < .06 else 0
            ring.append([c0[0] + np.sin(t) * rr * .98, c0[1] + y - .16 * max(0, np.cos(t)) * (y > 0), c0[2] + .12 + np.cos(t) * rr * .92 + open_])
    q = np.concatenate([q, ring]); cw = np.zeros((len(ring), len(RIG))); cw[:, RN.index('chest')] = 1; ww = np.concatenate([ww, cw])
    uv = np.concatenate([uv, [[.3 + .02 * (i % K), .86 + .02 * (i // K)] for i in range(len(ring))]])
    for lv in range(4):
        for i in range(K): faces.append([base + lv * K + i, base + lv * K + (i + 1) % K, base + (lv + 1) * K + (i + 1) % K, base + (lv + 1) * K + i])
    fu = [np.array(f) for f in faces]
    return dict(p=q, w=ww, faces=[np.array(f) for f in faces], fuv=fu, uv=uv)

def build(cfg, k):
    p = macro(cfg['sex'], cfg.get('race', 'caucasian'), cfg.get('age', 'young'), cfg.get('muscle', .55), cfg.get('weight', .5), cfg.get('height', .55))
    J = joints(p); im = Image.new('RGBA', (A, A), (90, 80, 70, 255)); cs = []
    find = lambda kind, i: next(x for x in CAT[kind] if x['id'] == i)
    def part(d, ratio, tile, crop=(0, 0, 1, 1), sel=None):
        if d['w'].shape[1] != len(RIG): d = dict(d, w=d['w'] @ R)
        if sel is not None:
            ks = [i for i, f in enumerate(d['fuv']) if sel(d['uv'][f].mean(0))]; d = dict(d, faces=[d['faces'][i] for i in ks], fuv=[d['fuv'][i] for i in ks])
        c = bpy_mesh(d, ratio)
        if tile == 'hair':   # decimation can leave needle triangles
            t = c['p'].reshape(-1, 3, 3); lim = d['p'][np.unique(np.concatenate(d['faces']))]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); e = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).max(1)
            good = np.repeat((t[:, :, 1].max(1) <= lim[:, 1].max() + .02) & (a / np.maximum(e, 1e-6) ** 2 > .012), 3); c = {q: v[good] for q, v in c.items()}
        c['uv'] = place(c['uv'], tile, crop); cs.append(c); return len(c['p']) // 3
    o = find('outfits', cfg['outfit']); op = proxy(o['file'], p); hide = op['hide']
    sk = find('skins', cfg['skin'])['material']['diffuse']; cnt = {}
    b = body(p, hide, [0, 1, 2, 4, 5, 6]); b['w'] = W
    HC = (.62, .12, 1, .88)
    cnt['face'] = part(b, .20, 'face', HC, lambda c: c[0] > .63 and .13 < 1 - c[1] < .87)
    cnt['hand'] = part(b, .09, 'hand', (0, .82, .8, 1), lambda c: 1 - c[1] > .83 and c[0] < .75)
    paste(im, sk, 'face', HC); paste(im, sk, 'hand', (0, .82, .8, 1))
    if cfg.get('coat'):
        cd = cfg['coat']; ct = coat(p, cd.get('len', .8), cd.get('puff', .06)); cnt['coat'] = part(ct, .55, 'coat')
        im.paste(cloth_tile(cd['col'], cd.get('st', 'wool'), seed=k), TILES['coat'][:2])
    if cfg.get('coat'):
        hp_ = J['upperleg01.L____head'][1]; kn = J['lowerleg01.L____head'][1]; cy = hp_ + (kn - hp_) * cfg['coat'].get('len', .8) + .35
        ks = [i for i, f in enumerate(op['faces']) if op['p'][f][:, 1].min() < cy or (cfg.get('collar') and op['p'][f][:, 1].min() > J['neck01____head'][1] - .1)]
        op = dict(op, faces=[op['faces'][i] for i in ks], fuv=[op['fuv'][i] for i in ks])
    cnt['outfit'] = part(op, cfg.get('oratio', min(1, (700 if cfg.get('coat') else 1250) / len(op['faces']))), 'outfit')
    if cfg.get('dye'): paste(im, o['material']['dye'] if cfg.get('mode', 'dye') == 'dye' else o['material']['solid'], 'outfit', tint=cfg['dye'], bright=cfg.get('b', 1))
    else: paste(im, o['material']['diffuse'], 'outfit', sat=cfg.get('sat', .8), bright=cfg.get('b', .85))
    if cfg.get('shoes'):
        s = find('shoes', cfg['shoes']); sp = proxy(s['file'], p); cnt['shoes'] = part(sp, .16, 'shoes'); paste(im, s['material']['diffuse'], 'shoes', bright=.8)
    h = find('hair', cfg['hair']); hp = proxy(h['file'], p); top = p[BASE['regions'] == 0][:, 1].max() + .55; ks = [i for i, f in enumerate(hp['faces']) if hp['p'][f][:, 1].max() < top]; hp = dict(hp, faces=[hp['faces'][i] for i in ks], fuv=[hp['fuv'][i] for i in ks]); cnt['hair'] = part(hp, min(1, 420 / len(hp['faces'])), 'hair'); paste(im, h['material']['diffuse'], 'hair', tint=cfg.get('hcol'))
    e = proxy('proxies/eyes_low-poly.pack', p); part(e, 1, 'eye'); paste(im, 'eyes_brown.png', 'eye')
    eb = find('eyebrows', 'eyebrow00%d' % (1 + k % 8)); part(proxy(eb['file'], p), 1, 'brow'); paste(im, eb['material']['diffuse'], 'brow')
    P = np.concatenate([c['p'] for c in cs]); N = np.concatenate([c['n'] for c in cs]); U = np.concatenate([c['uv'] for c in cs]); WW = np.concatenate([c['w'] for c in cs])
    # rest pose -> arms hanging
    rots = {}; 
    for s, sg in (('L', 1), ('R', -1)):
        d = J[BD[f'lowerarm01.{s}']['head']] - J[BD[f'upperarm01.{s}']['head']]; ang = np.degrees(np.arctan2(abs(d[0]), -d[1])); rots[f'uarm{s}'] = rot([0, 0, 1], -sg * (ang - cfg.get('armout', 8 if not cfg.get('coat') else 13)))
        f = J[BD[f'wrist.{s}']['head']] - J[BD[f'lowerarm01.{s}']['head']]; f = rots[f'uarm{s}'] @ f; rots[f'farm{s}'] = rot([0, 0, 1], -sg * np.degrees(np.arctan2(sg * f[0], -f[1])) * .8)
    rots['thighL'] = rot([0, 0, 1], -cfg.get('leg', 6.5)); rots['thighR'] = rot([0, 0, 1], cfg.get('leg', 6.5)); rots['footL'] = rot([0, 0, 1], 5); rots['footR'] = rot([0, 0, 1], -5)
    JP = {r[0]: J[BD[r[2]]['head']].copy() for r in RIG}; JP['hips'][0] = 0
    M = {}
    for r in RIG:
        L = np.eye(4)
        if r[0] in rots: L[:3, :3] = rots[r[0]]; L[:3, 3] = JP[r[0]] - rots[r[0]] @ JP[r[0]]
        M[r[0]] = (M[r[1]] if r[1] else np.eye(4)) @ L
    MM = np.stack([M[n] for n in RN]); P2 = skin(P, WW, MM); N2 = np.einsum('ij,jkl,il->ik', WW, MM[:, :3, :3], N); N2 /= np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9)
    JP = {n: (M[n] @ np.append(JP[n], 1))[:3] for n in RN}
    y0 = P2[:, 1].min(); P2[:, 1] -= y0; P2 *= .1
    for n in JP: JP[n][1] -= y0; JP[n] = JP[n] * .1
    j4 = np.argsort(-WW, 1)[:, :4]; w4 = np.take_along_axis(WW, j4, 1); w4 /= w4.sum(1, keepdims=True)
    (P2, N2, U, j4, w4), ix = weld([P2, N2, U, j4.astype('f4'), w4])
    print(k, cfg['outfit'], 'tris', len(ix) // 3, cnt, 'verts', len(P2), 'height %.2f' % P2[:, 1].max())
    return dict(p=P2, n=N2, uv=U, j=j4, w=w4, i=ix, J=JP, im=im)

CFG = [
 dict(sex='male', race='caucasian', outfit='toigo_male_double-breasted_suit', skin='middleage_caucasian_male', hair='short02', age='young', shoes='shoes04', dye=(.30, .31, .37)),
 dict(sex='female', race='caucasian', outfit='female_casualsuit01', skin='young_caucasian_female', hair='long01', shoes='shoes06', coat=dict(col=(.62, .47, .30), len=.95, st='trench')),
 dict(sex='male', race='african', outfit='male_casualsuit03', skin='young_african_male', hair='afro01', shoes='shoes02', coat=dict(col=(.09, .16, .30), len=.10, puff=.22, st='puff')),
 dict(sex='female', race='asian', outfit='female_casualsuit01', skin='young_asian_female', hair='bob01', shoes='shoes05', coat=dict(col=(.55, .42, .06), len=.08, puff=.20, st='puff')),
 dict(sex='male', race='caucasian', outfit='male_casualsuit03', skin='young_caucasian_male2', hair='short01', shoes='shoes02', coat=dict(col=(.10, .22, .15), len=.14, puff=.10), weight=.6),
 dict(sex='female', race='african', outfit='toigo_female_double-breasted_suit', skin='middleage_african_female', hair='ponytail01', shoes='shoes06', coat=dict(col=(.10, .10, .11), len=1.0)),
 dict(sex='male', race='caucasian', outfit='toigo_male_double-breasted_suit', skin='old_caucasian_male', hair='short04', shoes='shoes04', coat=dict(col=(.33, .30, .27), len=.95), weight=.65, hcol=(1.6, 1.6, 1.7)),
 dict(sex='female', race='caucasian', outfit='female_casualsuit01', skin='young_caucasian_female2', hair='bob02', shoes='shoes05', coat=dict(col=(.42, .10, .09), len=.55)),
]
if __name__ == '__main__':
    only = [int(x) for x in sys.argv[1:]] or range(len(CFG)); g = GLB(); D = []
    for k in only:
        d = build(CFG[k], k); D.append(d); d['im'].convert('RGBA').save(OUT + f'ped{k}.webp', quality=82, method=4)
    for k, d in zip(only, D):
        r = g.node(f'ped{k}', [g.prim(f'ped{k}', d['p'], d['n'], d['i'], d['uv'], joints=d['j'], weights=d['w'])], extras=dict(joints={n: [round(float(x), 4) for x in v] for n, v in d['J'].items()}, rig=[[a, b] for a, b, *_ in RIG]))
    g.save(SCRATCH + '/peds_raw.glb')
