"""Ground textures for the city: road wear (cracks, patches, covers), hexagon pavers, lawn, fallen-leaf specks -> assets/city/"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055); R = np.random.default_rng(3); D = OUT + 'city/'
def wr(a, f, q): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(D + f, quality=q, method=6); print(f, os.path.getsize(D + f) // 1024, 'KB')
def wrap(draw, N):
    for ox in (-N, 0, N):
        for oy in (-N, 0, N): draw(ox, oy)
# road wear, 28 m tile, .5 = unchanged
N = 1536; im = Image.new('L', (N, N), 128); d = ImageDraw.Draw(im); px = N / 28
for _ in range(7): x, y, w, h, c = R.random() * N, R.random() * N, R.uniform(1.2, 3) * px, R.uniform(2, 8) * px, int(R.uniform(92, 118)); (w, h) = (h, w) if R.random() < .4 else (w, h); wrap(lambda a, b: (d.rectangle([x + a, y + b, x + w + a, y + h + b], fill=c, outline=72, width=2)), N)
im = im.filter(ImageFilter.GaussianBlur(1)); d = ImageDraw.Draw(im)
def crack(x, y, a, n, w, dep=0):
    P = [(x, y)]
    for i in range(n): a += R.normal(0, .42); x += np.cos(a) * R.uniform(5, 15); y += np.sin(a) * R.uniform(5, 15); P.append((x, y)); (crack(x, y, a + R.choice((-1, 1)) * R.uniform(.6, 1.4), int(n * .45), w * .7, dep + 1) if dep < 2 and R.random() < .10 else 0)
    wrap(lambda ox, oy: d.line([(p + ox, q + oy) for p, q in P], fill=int(74 + 12 * dep), width=max(1, round(w)), joint='curve'), N)
for _ in range(15): crack(R.random() * N, R.random() * N, R.random() * 6.28, int(R.uniform(18, 70)), R.uniform(1.6, 3.2))
for _ in range(5):
    x, y, r = R.random() * N, R.random() * N, .36 * px; wrap(lambda a, b: (d.ellipse([x + a - r * 1.25, y + b - r * 1.25, x + a + r * 1.25, y + b + r * 1.25], fill=104), d.ellipse([x + a - r, y + b - r, x + a + r, y + b + r], fill=60, outline=38, width=2)), N)
    for k in range(-3, 4): wrap(lambda a, b: d.line([x + a - r * .7, y + b + k * r * .24, x + a + r * .7, y + b + k * r * .24], fill=88, width=1), N)
a = np.asarray(im).astype('f4') / 255; n = gaussian_filter(R.random((N, N)), 60, mode='wrap'); n = (n - n.mean()) / n.std(); sp = gaussian_filter((R.random((N, N)) > .9994).astype('f4'), 5, mode='wrap'); a = a + .035 * n - np.clip(sp * 9, 0, .16); wr(a, 'road.webp', 80)
# hexagon pavers: 12 x 7 cells on 2.4 m
s = 1024; c = lin(np.asarray(Image.open(SCRATCH + '/ph/tex/concrete_floor_worn_001_diff.jpg').convert('RGB').resize((s, s))).astype('f4') / 255) @ [.3, .6, .1]; c = c / gaussian_filter(c, 90, mode='wrap'); nx, ny = 12, 7; y, x = np.mgrid[0:s, 0:s] / s; X = x * nx; Y = y * ny * 2 * .8660254 * (1 / 1)      # units of one paver
best = np.full((s, s), 9.); idn = np.zeros((s, s), int); second = np.full((s, s), 9.); H = ny * 2 * .8660254; tone = R.normal(1, .13, 500); 
for j in range(-1, 2 * ny + 1):
    for i in range(-1, nx + 1):
        cx, cy = i + (.5 if j % 2 else 0), j * .8660254; dx, dy = np.abs(X - cx), np.abs(Y - cy); q = np.maximum(dx, dx * .5 + dy * .8660254); m = q < best; second = np.where(m, best, np.minimum(second, q)); idn = np.where(m, (j % (2 * ny)) * nx + i % nx, idn); best = np.where(m, q, best)
g = (.5 - best) * .2; j_ = np.clip(1 - (g - .0035) / .004, 0, 1); a = tone[idn] * (c ** 1.2) * (1 - .55 * j_) * (1 + .10 * np.exp(-((g - .012) / .008) ** 2)); a = a / a.mean(); a = a[..., None] * np.array([.205, .188, .168]); wr(srgb(a), 'hex.webp', 84)
h = gaussian_filter(-j_ * .006 + R.normal(0, .0035, 500)[idn] * 0, 1.0, mode='wrap'); tx, ty = R.normal(0, .035, 500)[idn], R.normal(0, .035, 500)[idn]; k = s / 2.4; nn = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k / 2 + tx, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k / 2 + ty, np.ones((s, s))], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); wr(nn * .5 + .5, 'hex_n.webp', 84)
g = lin(np.asarray(Image.open(SCRATCH + '/tex2/leafy_grass.jpg').convert('RGB').resize((s, s), Image.LANCZOS)).astype('f4') / 255); lo = np.stack([gaussian_filter(g[..., i], 130, mode='wrap') for i in range(3)], 2); g = g / lo * lo.mean((0, 1)); l = g @ [.2126, .7152, .0722]; g = l[..., None] + (g - l[..., None]) * .9; g = g / g.mean((0, 1)) * np.array([.115, .150, .038]); lf = Image.new('RGBA', (s, s)); dd = ImageDraw.Draw(lf)
for _ in range(420): x, y, r, a_ = R.random() * s, R.random() * s, R.uniform(3, 7), R.random() * 6.28; col = [(196, 140, 40), (168, 92, 34), (150, 70, 30), (190, 160, 70)][R.integers(4)]; wrap(lambda ox, oy: dd.polygon([(x + ox + np.cos(a_ + t) * r * (1 if k % 2 else .55), y + oy + np.sin(a_ + t) * r * (1 if k % 2 else .55)) for k, t in enumerate(np.linspace(0, 5.5, 8))], fill=(*col, 255)), s)
L = np.asarray(lf).astype('f4') / 255; g = g * (1 - L[..., 3:]) + lin(L[..., :3]) * L[..., 3:]; wr(srgb(g), 'grass.webp', 80)
