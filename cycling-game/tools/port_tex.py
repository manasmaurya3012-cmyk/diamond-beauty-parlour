# Textures of the container port, drawn from measurements (no photographs): python3 tools/port_tex.py outdir fontdir [polyhaven dir]
#  box_n.webp  shape of a 40 foot container (side, roof, door end, front end) as a normal map, 128 px to the metre
#  box_m.webp  r: shade in the corners, g: where rust starts, b: bare zinc and rubber instead of paint
#  marks.webp  white lettering: invented names of shipping lines and ships, digits, plates, stripes
#  wear.webp   r: blotches, g: rust runs (vertical), b: fine scratches; repeats
#  quay.webp, quay_n.webp   concrete of the quay, from Poly Haven (CC0)
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, zoom
OUT, FONT = sys.argv[1], sys.argv[2]; PH = sys.argv[3] if len(sys.argv) > 3 else None
S = 128; rs = np.random.RandomState(5)
def trap(x, pitch, a, s):      # 0 on the outer flat, 1 on the inner flat
    u = np.abs(((x / pitch) % 1) - .5) * 2; return np.clip((u - a) / s, 0, 1)
def grid(w, h): W, H = round(w * S), round(h * S); return np.meshgrid((np.arange(W) + .5) / S, (np.arange(H)[::-1] + .5) / S)
def rect(x, y, a, b, c, d, soft=.006): return np.clip((x - a) / soft + .5, 0, 1) * np.clip((b - x) / soft + .5, 0, 1) * np.clip((y - c) / soft + .5, 0, 1) * np.clip((d - y) / soft + .5, 0, 1)
def hole(z, m, x, y, cx, cy, rx, ry, dep=.05):
    q = np.clip((1 - np.hypot((x - cx) / rx, (y - cy) / ry)) * 6, 0, 1); return z - dep * q, np.maximum(m, q)
def castings(z, dark, bare, x, y, L, H):
    for cx in (0, L):
        for cy in (0, H):
            a, b = (0, .178) if cx == 0 else (L - .178, L); c, d = (0, .118) if cy == 0 else (H - .118, H); r = rect(x, y, a, b, c, d); z = z * (1 - r) + .004 * r; z, dark = hole(z, dark, x, y, (a + b) / 2, (c + d) / 2, .040, .062 if L < 3 else .052)
    return z, dark
def side(L=12.192, H=2.591):
    x, y = grid(L, H); m = rect(x, y, .155, L - .155, .155, H - .062); z = -.004 - .036 * trap(x - .155, .278, .27, .23); z = z * m; z -= .012 * rect(x, y, .155, L - .155, .150, .165) ; dark = np.zeros_like(z); z, dark = castings(z, dark, None, x, y, L, H); return z, dark, np.zeros_like(z), x, y
def roof(L=12.192, H=2.438):
    x, y = grid(L, H); m = rect(x, y, .30, L - .30, .075, H - .075); z = -.004 - .020 * trap(x - .3, .209, .30, .2) * rect(x, y, .3, L - .3, .10, H - .10, .03); z = z * m; dark = np.zeros_like(z); z, dark = castings(z, dark, None, x, y, L, H); return z, dark, np.zeros_like(z), x, y
def front(L=2.438, H=2.591):
    x, y = grid(L, H); m = rect(x, y, .16, L - .16, .165, H - .10); z = -.004 - .045 * trap(x - .16, .25, .30, .22); z = z * m; dark = np.zeros_like(z); z, dark = castings(z, dark, None, x, y, L, H); return z, dark, np.zeros_like(z), x, y
def door(L=2.438, H=2.591):
    x, y = grid(L, H); z = np.zeros_like(x); bare = np.zeros_like(x); dark = np.zeros_like(x)
    for a, b in ((.10, L / 2 - .006), (L / 2 + .006, L - .10)):
        r = rect(x, y, a, b, .15, H - .115); z = z * (1 - r) - .018 * r; g = r - rect(x, y, a + .018, b - .018, .168, H - .133); bare = np.maximum(bare, np.clip(g, 0, 1)); z -= .006 * np.clip(g, 0, 1); dark = np.maximum(dark, .75 * np.clip(g, 0, 1))
        p = rect(x, y, a + .07, b - .07, .24, H - .20); z -= p * .030 * trap(y - .24, .43, .42, .16)
        for bx in ((a + .20, b - .14) if a < L / 2 - .5 else (a + .14, b - .20)):
            q = np.clip(1 - ((x - bx) / .0175) ** 2, 0, 1) ** .5 * (np.abs(x - bx) < .0175) * rect(x, y, 0, L, .05, H - .045, .01); z = np.where(q > 0, np.maximum(z, -.012 + .036 * q), z); bare = np.maximum(bare, (q > 0) * 1.)
            for cy in (.085, H - .075): r = rect(x, y, bx - .055, bx + .055, cy - .045, cy + .045); z = np.maximum(z, r * .026); bare = np.maximum(bare, r)
            for cy in (.52, 1.02, 1.62, 2.12): r = rect(x, y, bx - .045, bx + .045, cy - .028, cy + .028); z = np.maximum(z, r * .030); bare = np.maximum(bare, r * .8)
        hs = 1 if a < L / 2 - .5 else -1
        for bx, cy in (((a + .20), 1.17), ((b - .14), 1.31)) if hs > 0 else (((a + .14), 1.31), ((b - .20), 1.17)):      # handles
            r = rect(x, y, min(bx, bx + .42 * (1 if bx < (a + b) / 2 else -1)), max(bx, bx + .42 * (1 if bx < (a + b) / 2 else -1)), cy - .016, cy + .016); z = np.maximum(z, r * .032); bare = np.maximum(bare, r)
        e = a - .045 if hs > 0 else b + .045
        for cy in (.36, .95, 1.62, 2.24): r = rect(x, y, e - .055, e + .055, cy - .07, cy + .07); z = np.maximum(z, r * .014)
    r = rect(x, y, L / 2 - .012, L / 2 + .012, .15, H - .115); dark = np.maximum(dark, r); z, dark = castings(z, dark, None, x, y, L, H); return z, dark, bare, x, y
AW, AH = 2048, 688; N = np.zeros((AH, AW, 3)); N[:] = (.5, .5, 1); M = np.zeros((AH, AW, 3)); M[..., 0] = 1
def lay(P, X, Y):
    z, dark, bare, x, y = P; h, w = z.shape; pz = np.pad(z, 6, mode='edge'); gy, gx = np.gradient(pz * S); gy, gx = gy[6:-6, 6:-6], gx[6:-6, 6:-6]; l = np.sqrt(gx * gx + gy * gy + 1); n = np.dstack([-gx / l, gy / l, 1 / l]) * .5 + .5
    ao = np.clip(1 - 14 * np.clip(G(z, 5) - z, 0, .1) - 6 * np.clip(G(z, 14) - z, 0, .1), .25, 1) * (1 - .82 * dark); edge = np.clip(np.abs(G(z, 1.2) - G(z, 3)) * 160, 0, 1); f = .5 * edge + .55 * np.exp(-y / .10) + .25 * np.exp(-(y.max() - y) / .05) + .35 * (np.exp(-x / .10) + np.exp(-(x.max() - x) / .10)); seeds = (rs.rand(1, w) ** 9)
    run = np.zeros((h, w)); 
    for _ in range(int(w / 26)): cx, cy, ln, wd, k = rs.randint(w), rs.randint(int(h * .75)), rs.randint(18, 130), rs.uniform(1, 3.2), rs.uniform(.35, 1); yy, xx = np.mgrid[0:h, 0:w][0], np.arange(w)[None]; t = (yy - cy) / ln; run = np.maximum(run, k * np.exp(-((xx - cx) / wd) ** 2) * np.clip(1 - t, 0, 1) * (t >= 0) + k * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (wd * 2.2) ** 2))
    N[Y:Y + h, X:X + w] = n; M[Y:Y + h, X:X + w] = np.dstack([ao, np.clip(f + run, 0, 1), bare]); print(X, Y, w, h)
lay(side(), 0, 0); lay(roof(), 0, 340); lay(door(), 1568, 0); lay(front(), 1568, 340)
Image.fromarray((N * 255 + .5).astype('uint8')).save(f'{OUT}/box_n.webp', quality=93, method=6, exact=True); Image.fromarray((M * 255 + .5).astype('uint8')).save(f'{OUT}/box_m.webp', quality=88, method=6)
# ---- lettering
W, H = 2048, 1024; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); F = lambda n, s: ImageFont.truetype(f'{FONT}/{n}.ttf', s); B, SB = 'BarlowCondensed-Bold', 'BarlowCondensed-SemiBold'
names = ['VARNOK', 'OSTRELLA', 'TIDEWREN', 'HALVERIN', 'QUILLMAR', 'BRENNICK', 'SOLVANE', 'KESTRAY']
for i, n in enumerate(names):      # eight fields of 512 x 128, a plain drawn sign in front of every second one
    x, y = i % 4 * 512, i // 4 * 128; f = F(B, 118); w = d.textlength(n, font=f); k = [1, 1.06, .94, 1][i % 4]; g = 76 if i in (1, 3, 4, 6) else 0; X = x + (512 - w - g) / 2
    if i == 1: d.arc((X, y + 34, X + 60, y + 94), 30, 330, fill=255, width=13)
    if i == 3: d.polygon([(X, y + 92), (X + 30, y + 34), (X + 60, y + 92), (X + 44, y + 92), (X + 30, y + 64), (X + 16, y + 92)], fill=255)
    if i == 4: d.rectangle((X, y + 36, X + 58, y + 50), fill=255); d.rectangle((X, y + 58, X + 58, y + 72), fill=255); d.rectangle((X, y + 80, X + 58, y + 94), fill=255)
    if i == 6: d.polygon([(X, y + 64), (X + 30, y + 34), (X + 60, y + 64), (X + 30, y + 94)], outline=255, width=12)
    d.text((X + g, y + 64), n, font=f, fill=255, anchor='lm')
f = F(SB, 62)      # digits: ten cells of 32 x 64 from (0, 256), prefixes from (384, 256), each 128 wide
for i in range(10): d.text((i * 32 + 16, 288), str(i), font=f, fill=255, anchor='mm')
for i, n in enumerate(['VNKU', 'OSTU', 'TWRU', 'HLVU', 'QLMU', 'BRNU', 'SLVU', 'KSRU']): d.text((384 + i * 128 + 64, 288), n, font=F(SB, 60), fill=255, anchor='mm')
f = F(SB, 21)      # weights, 256 x 128 at (0, 320)
for i, t in enumerate(['MAX GROSS   32,500 KG', '                     71,650 LB', 'TARE            3,870 KG', 'PAYLOAD    28,630 KG', 'CU CAP        67.7 CU M']): d.text((8, 334 + i * 24), t, font=f, fill=255, anchor='lm')
d.text((272, 384), '45G1', font=F(SB, 74), fill=255, anchor='lm')
for i in range(16): d.polygon([(512 + i * 64, 448), (544 + i * 64, 448), (576 + i * 64, 384), (544 + i * 64, 384)], fill=255)      # stripes 1024 x 64 at (512, 384)
SH = ['HALVERIN BAY', 'TIDEWREN STAR', 'OSTRELLA', 'BAY CITY']      # ships' names, 1024 x 128 from y 448
for i, n in enumerate(SH): d.text((i % 2 * 1024 + 512, 448 + i // 2 * 128 + 64), n, font=F(B, 122), fill=255, anchor='mm')
for i in range(10): d.text((i * 96 + 48, 704 + 72), str(i), font=F(B, 150), fill=255, anchor='mm')      # large digits 96 x 144 at (0, 704)
for i, t in enumerate(['NO ACCESS', 'KEEP CLEAR', 'SWL 65 T', 'BERTH']): d.text((976 + i % 2 * 512 + 256, 704 + i // 2 * 72 + 36), t, font=F(B, 68), fill=255, anchor='mm')
for i in range(12): d.text((i * 40 + 20, 880), str(i * 2 + 6 if i * 2 + 6 < 100 else ''), font=F(SB, 34), fill=255, anchor='mm')      # draught marks, 40 x 48 from (0, 856)
d.ellipse((520, 860, 600, 940), outline=255, width=8); d.rectangle((500, 896, 620, 904), fill=255); d.rectangle((640, 860, 646, 940), fill=255); [d.rectangle((646, 860 + k * 18, 690, 865 + k * 18), fill=255) for k in range(5)]
d.polygon([(720, 940), (720, 860), (740, 860), (740, 900), (780, 860), (800, 880), (760, 920), (800, 940)], fill=255); d.ellipse((820, 860, 900, 940), outline=255, width=8); d.line((832, 872, 888, 928), fill=255, width=8); d.line((888, 872, 832, 928), fill=255, width=8)
im.save(f'{OUT}/marks.webp', quality=86, method=6)
# ---- wear, repeating
n = 512
def noise(cells, seed, sx=1, sy=1):
    r = np.random.RandomState(seed); o = np.zeros((n, n)); a = 1; t = 0
    for k in range(5):
        c = cells * 2 ** k
        if c * max(sx, sy) > n / 2: break
        g = r.rand(max(1, c * sy), max(1, c * sx)); g = np.pad(g, 4, mode='wrap'); z = zoom(g, (n / (g.shape[0] - 8), n / (g.shape[1] - 8)), order=3, mode='grid-wrap', grid_mode=True); py, px = round(4 * n / (g.shape[0] - 8)), round(4 * n / (g.shape[1] - 8)); o += a * z[py:py + n, px:px + n]; t += a; a *= .55
    o /= t; return (o - o.min()) / (o.max() - o.min())
A = noise(4, 1); st = noise(2, 2, 24, 1) * .6 + noise(3, 3, 8, 1) * .4; run = np.zeros((n, n)); yy = np.arange(n)[:, None]; xx = np.arange(n)[None]
for _ in range(120): cx, cy, ln, wd, k = rs.randint(n), rs.randint(n), rs.randint(30, 300), rs.uniform(.8, 4), rs.uniform(.3, 1); t = ((yy - cy) % n) / ln; dx = (xx - cx + n / 2) % n - n / 2; run = np.maximum(run, k * np.exp(-(dx / wd) ** 2) * np.clip(1 - t, 0, 1) ** 1.3)
sc = noise(40, 7); L = Image.new('L', (n * 3, n * 3), 0); q = ImageDraw.Draw(L)
for _ in range(150): x, y, a, l = rs.randint(n), rs.randint(n), rs.normal(0, .5), rs.randint(6, 70); [q.line((x + i * n, y + j * n, x + i * n + np.cos(a) * l, y + j * n + np.sin(a) * l), fill=int(rs.uniform(70, 230)), width=1) for i in range(3) for j in range(3)]
L = np.asarray(L)[n:2 * n, n:2 * n] / 255.; Image.fromarray((np.dstack([A, np.clip(run * .85 + .25 * st, 0, 1), np.clip(sc * .5 + L * .6, 0, 1)]) * 255).astype('uint8')).save(f'{OUT}/wear.webp', quality=85, method=6)
if PH:
    a = Image.open(f'{PH}/concrete_floor_worn_001_diff.jpg').convert('RGB'); a.resize((768, 768), 1).save(f'{OUT}/quay.webp', quality=80, method=6); Image.open(f'{PH}/concrete_floor_worn_001_nor_gl.jpg').convert('RGB').resize((768, 768), 1).save(f'{OUT}/quay_n.webp', quality=82, method=6)
