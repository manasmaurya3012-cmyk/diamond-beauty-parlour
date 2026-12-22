"""Sign boards (invented names), blade signs, upstairs windows, crossing stripes, noise -> atlases"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; import glob, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
rng = np.random.default_rng(3); R = random.Random(8); T = SCRATCH + '/tex/'; FD = SCRATCH + '/fonts/'
def F(n, s): return ImageFont.truetype([f for f in sorted(glob.glob(FD + '**/*.ttf', recursive=True)) if n in f.lower()][0], s)
def noise(w, h, b, seed=1): n = np.random.default_rng(seed).random((h, w)); im = Image.fromarray((n * 255).astype('u1')); im = im.filter(ImageFilter.GaussianBlur(b)); a = np.asarray(im).astype('f4'); return (a - a.mean()) / (a.std() + 1e-6)
def save(im, n, q=88): im.save(T + n + '.png'); im.save(OUT + 'tex/' + n + '.webp', quality=q, method=5); print(n, im.size, os.path.getsize(OUT + 'tex/' + n + '.webp') // 1024, 'KB')
# name, font, size, board colour, letter colour, letter spacing, subtitle
SG = [('Maren & Finch Books', 'playfair', 78, (22, 34, 46), (226, 198, 134), 3), ('Tallow Lane Bakery', 'abril', 80, (92, 20, 18), (240, 222, 186), 3), ('COPPER KETTLE COFFEE', 'josefin', 66, (18, 42, 31), (222, 178, 112), 8), ('Juniper Row Florist', 'cormorant', 92, (196, 188, 166), (38, 62, 44), 3), ('BRIGHTWATER PROVISIONS', 'oswald', 66, (18, 18, 20), (228, 226, 218), 9), ('Little Quill Stationers', 'playfair', 74, (36, 48, 62), (236, 230, 212), 3),
      ('Orso & Pell Garden', 'lobster', 86, (92, 62, 34), (244, 228, 190), 2), ('NIGHTJAR RECORDS', 'bebas', 98, (26, 52, 74), (240, 190, 70), 10), ("Halden's Deli", 'alfa', 74, (106, 34, 18), (246, 226, 170), 3), ('OAKHAM RARE PRINTS', 'cinzel', 64, (18, 30, 23), (214, 176, 96), 8), ('Vesper Home', 'josefin', 80, (170, 162, 146), (32, 34, 38), 10), ('Fig & Thistle', 'pacifico', 74, (28, 20, 36), (232, 200, 226), 3)]
def text(d, c, s, f, col, sp):
    w = sum(d.textlength(ch, font=f) for ch in s) + sp * (len(s) - 1); x = c[0] - w / 2
    for ch in s: d.text((x, c[1]), ch, font=f, fill=col, anchor='lm'); x += d.textlength(ch, font=f) + sp
    return w
sg = Image.new('RGB', (1024, 12 * 128))
for i, (s, fn, sz, bg, fg, sp) in enumerate(SG):
    b = Image.new('RGB', (2048, 256), bg); a = np.asarray(b).astype('f4'); a *= (1 + .05 * noise(2048, 256, 5, i)[..., None] + .05 * noise(2048, 256, 60, i + 50)[..., None]); b = Image.fromarray(a.clip(0, 255).astype('u1')); f = F(fn, sz * 2 if False else int(sz * 1.75)); d = ImageDraw.Draw(b)
    sh = Image.new('L', b.size, 0); text(ImageDraw.Draw(sh), (1024 + 5, 128 + 9), s, f, 190, sp * 2); sh = sh.filter(ImageFilter.GaussianBlur(5)); b.paste((0, 0, 0), (0, 0), sh); d = ImageDraw.Draw(b); w = text(d, (1024, 129), s, f, tuple(int(x * .55) for x in fg), sp * 2); text(d, (1023, 125), s, f, fg, sp * 2)
    if i in (0, 3, 9, 11, 2): 
        for u in (-1, 1): x = 1024 + u * (w / 2 + 70); d.line([(x - 34, 128), (x + 34, 128)], fill=fg, width=4); d.ellipse((x - 9, 119, x + 9, 137), fill=fg)
    d.rectangle((0, 0, 2047, 5), fill=tuple(int(x * .5) for x in bg)); sg.paste(b.resize((1024, 128), Image.LANCZOS), (0, 128 * i))
save(sg, 'sign', 90)
BL = ['BOOKS', 'BREAD', 'COFFEE', 'FLOWERS', 'GROCER', 'PAPER', 'GARDEN', 'RECORDS', 'DELI', 'PRINTS', 'HOME', 'WINE']; bl = Image.new('RGB', (1024, 768))
for i, s in enumerate(BL):
    _, fn, _, bg, fg, _ = SG[i]; c = Image.new('RGB', (512, 512), bg); d = ImageDraw.Draw(c); d.rectangle((26, 26, 486, 486), outline=fg, width=7); d.rectangle((40, 40, 472, 472), outline=fg, width=2); f = F(fn, 200)
    while d.textlength(s, font=f) > 370: f = f.font_variant(size=f.size - 4)
    d.text((256, 256), s, font=f, fill=fg, anchor='mm'); [d.line([(150, y), (362, y)], fill=fg, width=3) for y in (150, 362)]; [d.regular_polygon((256, y, 15), 4, fill=fg) for y in (120, 392)]
    a = np.asarray(c).astype('f4') * (1 + .05 * noise(512, 512, 8, i)[..., None]); bl.paste(Image.fromarray(a.clip(0, 255).astype('u1')).resize((256, 256), Image.LANCZOS), (i % 4 * 256, i // 4 * 256))
save(bl, 'blade', 88)
# upstairs windows seen from the street: dim room, ceiling, curtains, blinds, plants, a few lamps on
C = 256; win = Image.new('RGB', (1024, 1024)); X = np.linspace(0, 1, C)[None].repeat(C, 0); Y = np.linspace(0, 1, C)[:, None].repeat(C, 1)
def curtain(a, x0, x1, col, k, seed):
    u = (X - x0) / (x1 - x0); m = (u > 0) & (u < 1); n = noise(C, 1, 0.1, seed)[0]; ph = u * k * 6.28 + 1.4 * np.sin(u * 9 + seed) + .25 * Y * np.sin(u * 14); f = .62 + .26 * np.sin(ph) + .10 * np.sin(ph * 2.3 + 1); f *= .80 + .3 * (1 - Y); a[m] = (np.array(col) * f[..., None])[m]
def lamp(a, x, y, s, col, r): d = np.hypot(X - x, (Y - y) * 1.5); a += np.array(col) * (s * np.exp(-(d / r) ** 1.4))[..., None]
for i in range(16):
    a = np.zeros((C, C, 3), 'f4'); a[:] = np.array([.030, .031, .036]) * (1.25 - .6 * Y)[..., None]; a[Y < .22 - .10 * abs(X - .5)] *= 2.3; a[(abs(X - .72) < .13) & (abs(Y - .42) < .1)] = (.055, .05, .045); lit = i in (1, 4, 7, 10)
    if lit: lamp(a, R.uniform(.3, .7), .34, .50, (1.0, .58, .24), .34); lamp(a, .5, .1, .2, (1, .62, .3), .6); a[(abs(X - .72) < .13) & (abs(Y - .42) < .1)] *= .6
    if i in (0, 1, 6, 9): c = [(.62, .58, .50), (.66, .52, .34), (.58, .60, .62), (.42, .20, .16)][(0, 1, 6, 9).index(i)]; curtain(a, -.02, R.uniform(.22, .34), c, 5, i); curtain(a, R.uniform(.68, .78), 1.02, c, 5, i + 9)
    if i in (2, 10): h = .55 if i == 2 else .3; m = Y < h; s = (Y * 34) % 1; a[m] = (np.array([.60, .57, .50]) * (.45 + .55 * s ** .6)[..., None] * (.9 if i == 2 else 1.1))[m]; [a.__setitem__((abs(X - q) < .004) & m, .25) for q in (.2, .8)]
    if i in (3, 8, 5): h = {3: .62, 8: .28, 5: .45}[i]; m = Y < h; a[m] = (np.array([.66, .61, .50]) * (.86 + .10 * np.cos(X * 3 - 1.5) + .012 * noise(C, C, 1, i))[..., None])[m]; a[(abs(Y - h) < .010)] = (.40, .36, .29)
    if i == 4: curtain(a, -.02, 1.02, (.78, .60, .40), 13, 4)
    if i == 11: curtain(a, -.02, 1.02, (.52, .53, .54), 14, 11)
    if i in (7, 0, 5):
        g = np.zeros((C, C)); 
        for _ in range(60): x0, y0, r, t = .5 + R.gauss(0, .13), .80 + R.gauss(0, .07), R.uniform(.02, .055), R.uniform(-1.2, 1.2); dx, dy = (X - x0) * math.cos(t) + (Y - y0) * math.sin(t), (Y - y0) * math.cos(t) - (X - x0) * math.sin(t); g = np.where((dx / r) ** 2 + (dy / r * 2.6) ** 2 < 1, R.uniform(.4, 1), g)
        a = np.where(g[..., None] > 0, np.array([.05, .10, .035]) * g[..., None] * 1.6, a); m = (abs(X - .5) < .10 - .03 * (Y - .9) * 10) & (Y > .88); a[m] = (.20, .10, .06)
    if i in (12, 13): a[:] = np.array([.05, .05, .055]) + (np.array([.75, .46, .20]) * (.5 + .3 * np.cos((X - .5) * 4)))[..., None] * .5 if False else (.05, .05, .055); lamp(a, .5, .5, .55 if i == 12 else .22, (1, .66, .34), .6)
    im = Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(.6)); win.paste(im, (i % 4 * C, i // 4 * C))
save(win, 'win', 86)
z = Image.new('RGBA', (512, 512)); w = noise(512, 512, 1.6, 5) + .8 * noise(512, 512, 14, 6) + .5 * noise(512, 512, 4, 7); al = np.clip(.72 + .42 * np.tanh(w * 1.1 + .75), 0, 1) * .85; a = np.zeros((512, 512, 4)); a[..., :3] = np.array([196, 192, 180]) + 6 * noise(512, 512, 3, 8)[..., None]; a[..., 3] = np.clip((w + 1.55) * .8, 0, .92) * 255; save(Image.fromarray(a.clip(0, 255).astype('u1')), 'zebra', 84)
def tilenoise(s):
    o = np.zeros((s, s)); 
    for k, g in ((4, 1), (8, .6), (16, .4), (32, .26), (64, .16)):
        r = rng.random((k, k)); r = np.tile(r, (3, 3)); im = np.asarray(Image.fromarray((r * 255).astype('u1')).resize((3 * s, 3 * s), Image.BICUBIC)).astype('f4')[s:2 * s, s:2 * s] / 255; o += g * im
    o = (o - o.mean()) / o.std(); return np.clip(.5 + o * .2, 0, 1)
n = np.stack([tilenoise(256) for _ in range(3)], 2); Image.fromarray((n * 255).astype('u1')).save(OUT + 'noise.webp', quality=92)
sh = Image.new('RGB', (2048, 1024)); [sh.paste(Image.open(SCRATCH + f'/bake/shop{i}.png').convert('RGB').point(lambda v, i=i: min(255, int(v * (1, .95, 1.05, 1.35)[i]))), (i % 2 * 1024, i // 2 * 512)) for i in range(4)]; save(sh, 'shop', 84)

# street furniture plates: two street names, one-way arrow, parking rule
pl = Image.new('RGB', (512, 512), (20, 84, 54)); d = ImageDraw.Draw(pl)
for i, t in enumerate(('ALDER ST', 'FINCH PL')): d.rectangle((6, 128 * i + 6, 505, 128 * i + 121), outline=(230, 236, 230), width=5); f = F('barlow', 96); d.text((256, 128 * i + 66), t, font=f, fill=(236, 240, 236), anchor='mm', stroke_width=2, stroke_fill=(236, 240, 236))
d.rectangle((0, 256, 511, 383), fill=(16, 16, 18)); d.polygon([(24, 284), (400, 284), (400, 264), (496, 320), (400, 376), (400, 356), (24, 356)], fill=(238, 238, 234)); d.text((206, 321), 'ONE WAY', font=F('barlow', 72), fill=(16, 16, 18), anchor='mm', stroke_width=2, stroke_fill=(16, 16, 18))
d.rectangle((0, 384, 511, 511), fill=(236, 236, 230)); d.rectangle((6, 390, 505, 505), outline=(176, 26, 26), width=6); d.text((256, 430), 'NO STANDING', font=F('barlow', 70), fill=(176, 26, 26), anchor='mm', stroke_width=1, stroke_fill=(176, 26, 26)); d.text((256, 480), '8AM - 6PM', font=F('barlow', 40), fill=(176, 26, 26), anchor='mm')
save(pl, 'plate', 88)
J = json.load(open(T + 'materials.json'))
for k, m, w in (('sign', dict(rough=.45, rt=dict(rough=.45)), {}), ('blade', dict(rough=.4, rt=dict(rough=.4)), {}), ('win', dict(rough=.05, rt=dict(rough=.06)), {}), ('shop', dict(rough=.9, rt=dict(rough=.9, emit=1.5)), {}), ('zebra', dict(rough=.7, rt=dict(rough=.7)), {}), ('plate', dict(rough=.4, rt=dict(rough=.4)), {})):
    J['mats'][k] = dict(m, map=k + '.png'); J['textures'][k] = dict(f=f'tex/{k}.webp', srgb=True, repeat=k == 'zebra')
J['mats']['bulb'] = dict(rough=.5, rt=dict(rough=.5, emit=9)); J['mats']['glow'] = dict(rough=.5, rt=dict(emit=1)); J['mats']['leaf'] = dict(rough=.7, map=OUT + 'leaves.webp', rt={}); J['textures']['leaf'] = dict(f='leaves.webp', srgb=True, repeat=False)
json.dump(J, open(T + 'materials.json', 'w'), indent=1)
