"""Facade tiles for the city, one strip per map -> assets/city/{fa,fb}.webp (colour), {fam,fbm}.webp (normal x | normal y | opening mask) and src/facades.js (sizes)
Mask: 0 wall, .5 window frame inside the opening, 1 glass. The shader moves the glass back into the wall, so windows have real depth."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom
T = SCRATCH + '/tex/'; os.makedirs(OUT + 'city', exist_ok=True); rng = np.random.default_rng(5)
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
rd = lambda f: np.asarray(Image.open(f).convert('RGB')).astype('f4') / 255
SRC = {}
def src(n):
    if n not in SRC: SRC[n] = lin(rd(T + n + '.png')), (rd(OUT + f'tex/{n}_n.webp') * 2 - 1 if os.path.exists(OUT + f'tex/{n}_n.webp') else None)
    return SRC[n]
class Tile:
    def __init__(s, tw, th, W=1024, H=1024):
        s.tw, s.th, s.W, s.H = tw, th, W, H; s.a = np.ones((H, W, 3), 'f4') * .5; s.h = np.zeros((H, W), 'f4'); s.m = np.zeros((H, W), 'f4'); s.n = np.zeros((H, W, 2), 'f4')
        s.x = (np.arange(W) + .5) / W * tw; s.y = th - (np.arange(H) + .5) / H * th
    def box(s, x0, x1, y0, y1):          # periodic in both directions
        r = lambda v, a, b, p: ((v >= a) & (v < b)) | ((v + p >= a) & (v + p < b)) | ((v - p >= a) & (v - p < b)); return np.ix_(r(s.y, y0, y1, s.th), r(s.x, x0, x1, s.tw))
    def mat(s, n, size, tone, con=1, sel=None, nk=1):        # tone: mean linear colour
        a, nr = src(n); rx, ry = max(1, round(s.tw / size)), max(1, round(s.th / size)); k = a.shape[0]
        iy, ix = np.meshgrid(((np.arange(s.H) + .5) / s.H * ry * k).astype(int) % k, ((np.arange(s.W) + .5) / s.W * rx * k).astype(int) % k, indexing='ij'); f = max(1, int(ry * k / s.H))
        b = np.stack([gaussian_filter(a[..., c], f * .45, mode='wrap') for c in range(3)], 2)[iy, ix]; m = b.mean((0, 1)); q = m * (np.maximum(b, 1e-4) / m) ** con; q = q / q.mean((0, 1)) * np.array(tone)
        d = 0 if nr is None else np.stack([gaussian_filter(nr[..., c], f * .45, mode='wrap') for c in (0, 1)], 2)[iy, ix] * nk
        if sel is None: s.a[:] = q; s.n[:] = d
        else: s.a[sel] = q[sel]; s.n[sel] = d[sel] if nr is not None else 0
    def put(s, bx, col=None, h=None, m=None, flat=True, grain=.05):
        b = s.box(*bx)
        if col is not None: s.a[b] = np.array(col) * (1 + grain * (rng.random(s.a[b].shape[:2]) - .5))[..., None]
        if h is not None: s.h[b] = h
        if m is not None: s.m[b] = m
        if flat: s.n[b] *= .15
    def joints(s, dy, dx=0, w=.018, d=.02, dark=.55, y0=0, y1=99, bond=True):
        g = np.zeros((s.H, s.W), bool); r = np.floor(s.y / dy).astype(int); g |= ((s.y % dy) < w)[:, None]
        if dx: off = (r % 2) * dx / 2 * bond; g |= ((s.x[None] + off[:, None]) % dx) < w
        g &= ((s.y >= y0) & (s.y < y1))[:, None]; s.h[g] -= d; s.a[g] *= dark
        if dx:       # every block a slightly different tone
            c = ((s.x[None] + ((r % 2) * dx / 2 * bond)[:, None]) / dx).astype(int) % max(1, round(s.tw / dx)); t = .90 + .2 * rng.random((400, 60)); k = t[np.broadcast_to(r[:, None] % 400, c.shape), c % 60]; k = np.where(((s.y >= y0) & (s.y < y1))[:, None], k, 1); s.a *= k[..., None]
    def window(s, x0, x1, y0, y1, frame=(.7, .68, .62), f=.055, rail=.5, mull=0, d=.22, glass=(.016, .019, .022), trans=0):
        s.put((x0, x1, y0, y1), frame, -d, .5, True, .02); b = (x0 + f, x1 - f, y0 + f, y1 - f); s.put(b, glass, -d - .03, 1, True, 0); g = [(x0 + (x1 - x0) * (i + 1) / (mull + 1), None) for i in range(mull)]
        for u, _ in g: s.put((u - f * .4, u + f * .4, y0, y1), frame, -d, .5, True, .02)
        if rail: v = y0 + (y1 - y0) * rail; s.put((x0, x1, v - f * .45, v + f * .45), frame, -d + .02, .5, True, .02)
        if trans: v = y0 + (y1 - y0) * trans; s.put((x0, x1, v - f * .6, v + f * .6), frame, -d + .02, .5, True, .02)
    def weather(s, k=.12, streak=.10):
        n = zoom(rng.random((9, 9)), (s.H / 9, s.W / 9), order=1, mode='grid-wrap', grid_mode=True)[:s.H, :s.W]; n = gaussian_filter(n, s.W / 24, mode='wrap'); n = (n - n.mean()) / n.std(); v = gaussian_filter(rng.random((s.H, s.W)), (s.H / 10, 2), mode='wrap'); v = (v - v.mean()) / v.std(); w = s.m < .2; s.a *= np.where(w, np.clip(1 + k * .5 * n + streak * .5 * v, .5, 1.5), 1)[..., None]
    def out(s, W, H, ns=1):
        px = s.W / s.tw; h = gaussian_filter(s.h, .8, mode='wrap'); occ = np.clip(gaussian_filter(h, .09 * px, mode='wrap') - h, 0, .12) / .12; occ2 = np.clip(gaussian_filter(h, .3 * px, mode='wrap') - h, 0, .2) / .2
        a = s.a * (1 - .45 * occ * (s.m < .9) - .15 * occ2)[..., None]; hh = np.where(s.m > .2, gaussian_filter(s.h, 1.2, mode='wrap'), h); gx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) / 2 * px; gy = (np.roll(hh, 1, 0) - np.roll(hh, -1, 0)) / 2 * px; edge = gaussian_filter((s.m > .2).astype('f4'), 1.5, mode='wrap'); kk = np.where((edge > .02) & (edge < .98), .25, 1)
        n = np.stack([np.clip(-gx * kk, -1.6, 1.6), np.clip(-gy * kk, -1.6, 1.6)], 2) * .8 + s.n * ns; n /= np.sqrt(1 + (n ** 2).sum(2, keepdims=True)); fx, fy = s.W // W, s.H // H; r = lambda q: q.reshape(H, fy, W, fx, -1).mean((1, 3)); return srgb(np.clip(r(a), 0, 1)), r(n), r(s.m[..., None])[..., 0]
LIM = (.60, .50, .375); STONE = (.55, .51, .44); L = []
def reg(name, t, nx, ny, y0, y1, depth, blind=.6, ns=1, mode=0, **k): L.append(dict(name=name, out=t.out(512, 512, ns), tw=t.tw, th=t.th, nx=nx, ny=ny, v0=y0 / (t.th / ny), v1=y1 / (t.th / ny), depth=depth, blind=blind, mode=mode))
def grid(t, nx, ny): return [(i * t.tw / nx, j * t.th / ny) for j in range(ny) for i in range(nx)]
# 0 red brick, white stone trim (the rows round the square)
t = Tile(4.6, 6.6); t.mat('brick_red', 1.5, (.33, .105, .062), 1.1); WHT = (.72, .69, .62)
for x, y in grid(t, 2, 2):
    c = x + 1.15; t.put((c - .72, c + .72, y + .78, y + .90), WHT, .07); t.put((c - .68, c + .68, y + 2.72, y + 2.98), WHT, .035); t.put((c - .12, c + .12, y + 2.70, y + 3.04), (.78, .75, .68), .06); t.window(c - .55, c + .55, y + .9, y + 2.72, (.78, .76, .70), .05, .5, 1, .16)
t.weather(.14, .10); reg('red', t, 2, 2, .9, 2.72, .16, .62)
# 1 dark tenement brick with brownstone, black frames
t = Tile(4.4, 6.4); t.mat('brick_dark', 1.1, (.22, .092, .066), 1.1); BS = (.32, .21, .15)
for x, y in grid(t, 2, 2):
    c = x + 1.1; t.put((c - .72, c + .72, y + .70, y + .84), BS, .08); t.put((c - .74, c + .74, y + 2.64, y + 2.92), BS, .06); t.put((c - .80, c + .80, y + 2.92, y + 3.0), BS, .13); t.window(c - .53, c + .53, y + .84, y + 2.64, (.07, .07, .07), .05, .5, 0, .2)
t.weather(.18, .12); reg('dark', t, 2, 2, .84, 2.64, .2)
# 2 pale brick, soldier course
t = Tile(5.0, 6.6); t.mat('brick_pale', 1.67, (.50, .40, .285), 1.0)
for x, y in grid(t, 2, 2):
    c = x + 1.25; t.put((c - .78, c + .78, y + .84, y + .95), STONE, .06); t.a[t.box(c - .7, c + .7, y + 2.6, y + 2.84)] *= .80; t.window(c - .62, c + .62, y + .95, y + 2.6, (.13, .15, .14), .055, .5, 1, .2)
t.weather(.16, .12); reg('pale', t, 2, 2, .95, 2.6, .2)
# 3 dark brown grid tower: small light windows in a deep brown wall
t = Tile(5.2, 6.4); t.mat('brick_dark', 1.3, (.105, .052, .036), 1.0, nk=.8)
for x, y in grid(t, 2, 2):
    c = x + 1.3; t.window(c - .78, c + .78, y + .92, y + 2.50, (.30, .27, .22), .05, 0, 1, .26); t.put((c - .84, c + .84, y + .84, y + .92), (.16, .10, .075), .03)
t.weather(.12, .08); reg('browngrid', t, 2, 2, .92, 2.5, .26, 1.0)
# 4 tan limestone, triple windows under a band course
t = Tile(8.4, 7.6); t.mat('stone', 2.4, (.50, .40, .29), 1.0); t.joints(.633, 1.4, .02, .015, .72)
for x, y in grid(t, 2, 2):
    t.put((x, x + 4.2, y + .28, y + .62), (.56, .46, .34), .08); t.put((x, x + 4.2, y + .62, y + .70), (.44, .35, .26), .14)
    for k in range(3): u = x + .42 + k * 1.16; t.window(u, u + 1.02, y + .92, y + 3.25, (.10, .10, .09), .055, .5, 0, .30); t.put((u - .05, u + 1.07, y + .84, y + .92), (.56, .46, .34), .07)
    t.put((x + .30, x + 3.92, y + 3.25, y + 3.34), (.44, .36, .27), .05)
t.weather(.14, .12); reg('limestone', t, 6, 2, .92, 3.25, .30, .55)
# 5 wedge building, shaft: ornamented terracotta blocks between single windows
TC = (.60, .51, .40); t = Tile(4.8, 7.4); t.mat('stone', 2.4, TC, 1.1); t.joints(.37, .8, .025, .03, .70)
yy, xx = np.meshgrid(t.y, t.x, indexing='ij')
for x, y in grid(t, 2, 2):
    c = x + 1.2; t.put((c - .80, c + .80, y + .42, y + .92), TC, .05); b = t.box(c - .68, c + .68, y + .48, y + .86); u = np.abs((xx - c + t.tw / 2) % t.tw - t.tw / 2); v = (yy - y) % t.th; orn = .035 * np.cos(u * 16) * np.cos((v - .67) * 18); t.h[b] += orn[b]; t.a[b] *= (1 + 5 * orn[b])[..., None]
    t.window(c - .60, c + .60, y + 1.0, y + 3.02, (.13, .10, .075), .05, .5, 0, .30); t.put((c - .78, c + .78, y + .90, y + 1.0), (.66, .57, .45), .12); t.put((c - .76, c + .76, y + 3.02, y + 3.16), (.64, .55, .43), .10)
    b = t.box(x - .28, x + .28, y + .1, y + 3.6); w = np.abs((xx - x + t.tw / 2) % t.tw - t.tw / 2); o2 = .03 * np.cos(w * 11) * (1 + np.cos(yy * 2 * np.pi / (.925 / 1))) * .5; t.h[b] += .03 + o2[b]; t.a[b] *= (1 + 3 * o2[b])[..., None]
t.weather(.16, .16); reg('wedge', t, 2, 2, 1.0, 3.02, .30, .5)
# 6 wedge base: heavy rusticated courses and wide openings
t = Tile(4.8, 7.8); t.mat('stone', 2.4, (.56, .49, .39), 1.1); t.joints(.56, 0, .07, .08, .45)
for x, y in grid(t, 2, 2): c = x + 1.2; t.window(c - .74, c + .74, y + .62, y + 3.2, (.11, .09, .07), .06, .62, 1, .38); t.put((c - .95, c + .95, y + .50, y + .62), (.62, .54, .43), .13); t.put((c - .95, c + .95, y + 3.2, y + 3.5), (.62, .54, .43), .10)
t.weather(.16, .16); reg('wedgebase', t, 2, 2, .62, 3.2, .38, .5)
# 7 wedge crown: tall paired arches
t = Tile(4.8, 8.0); t.mat('stone', 2.4, TC, 1.1); t.joints(.40, .8, .022, .022, .74); yy, xx = np.meshgrid(t.y, t.x, indexing='ij')
for i in range(2):
    c = i * 2.4 + 1.2; R = .72; ar = (np.abs(xx - c) < R) & (yy > .7) & ((yy < 5.7) | ((xx - c) ** 2 + (yy - 5.7) ** 2 < R * R)); o = (np.abs(xx - c) < R + .24) & (yy > .5) & ((yy < 5.7) | ((xx - c) ** 2 + (yy - 5.7) ** 2 < (R + .24) ** 2)); t.a[o] = np.array((.66, .57, .45)); t.h[o] = .10; t.a[ar] = np.array((.13, .10, .075)); t.h[ar] = -.35; t.m[ar] = .5; t.n[o] *= .2
    r2 = R - .07; g = (np.abs(xx - c) < r2) & (yy > .8) & ((yy < 5.7) | ((xx - c) ** 2 + (yy - 5.7) ** 2 < r2 * r2)) & (np.abs(xx - c) > .03) & (np.abs(yy - 3.35) > .42) & (np.abs(yy - 1.9) > .04) & (np.abs(yy - 5.0) > .04); t.a[g] = np.array((.016, .019, .022)); t.m[g] = 1; t.h[g] = -.38
t.put((0, 4.8, 7.0, 7.25), (.66, .57, .45), .16); t.put((0, 4.8, 0, .3), (.66, .57, .45), .14); b = t.box(0, 4.8, 7.25, 8.0); o = .05 * np.cos(xx * 2 * np.pi / .48) * np.cos((yy - 7.6) * 6); t.h[b] += o[b]; t.a[b] *= (1 + 4 * o[b])[..., None]; t.weather(.14, .14); reg('wedgecrown', t, 2, 1, .8, 6.3, .35, .3)
# 8 blue glass tower, thin joints
t = Tile(6.0, 8.0); t.put((0, 6, 0, 8), (.020, .030, .042), 0, 1, True, 0)
for j in range(2): y = j * 4; t.put((0, 6, y, y + .10), (.22, .25, .28), .02, .5, True, 0); t.put((0, 6, y + .10, y + .75), (.05, .065, .08), 0, 1, True, 0)
for i in range(4): t.put((i * 1.5 - .02, i * 1.5 + .02, 0, 8), (.20, .23, .26), .02, .5, True, 0)
reg('blueglass', t, 4, 2, .75, 4, .02, .18, mode=1)
# 9 black tower: projecting steel mullions, dark glass
t = Tile(6.0, 7.6); t.put((0, 6, 0, 7.6), (.014, .015, .016), -.12, 1, True, 0)
for j in range(2): y = j * 3.8; t.put((0, 6, y, y + .85), (.030, .030, .031), -.04, .0, True, .05)
for i in range(4): t.put((i * 1.5 - .09, i * 1.5 + .09, 0, 7.6), (.040, .040, .041), .08, 0, True, .05)
t.weather(.05, .10); reg('black', t, 4, 2, .85, 3.8, .12, .35, mode=2)
# 10 stone skin with a tight grid of square windows
t = Tile(6.0, 7.6); t.mat('stone', 2.0, (.47, .40, .315), .8); t.joints(1.9, 1.5, .022, .015, .70, bond=False)
for x, y in grid(t, 4, 2): t.window(x + .20, x + 1.30, y + .95, y + 2.95, (.16, .15, .13), .045, 0, 0, .14, (.018, .022, .026))
t.weather(.08, .06); reg('stonegrid', t, 4, 2, .95, 2.95, .14, .35)
# 11 white piers, dark strips between
t = Tile(5.0, 7.0); t.mat('plaster', 2.5, (.70, .66, .58), .8)
for x, y in grid(t, 4, 2): t.put((x + .30, x + .95, y, y + 3.5), (.36, .33, .29), -.18, 0); t.window(x + .30, x + .95, y + .95, y + 2.85, (.14, .13, .12), .04, 0, 0, .24)
t.weather(.08, .12); reg('whitepiers', t, 4, 2, .95, 2.85, .24, .5)
# 12 white housing tower with dark square windows
t = Tile(6.4, 6.0); t.mat('brick_pale', 1.6, (.66, .63, .57), .5)
for x, y in grid(t, 2, 2): t.window(x + .55, x + 2.45, y + .75, y + 2.30, (.20, .20, .20), .05, 0, 1, .16); t.put((x + .5, x + 2.5, y + .68, y + .75), (.50, .48, .43), .05); t.put((x + .75, x + 1.35, y + .42, y + .66), (.12, .12, .12), -.03)
t.weather(.10, .12); reg('whitehousing', t, 2, 2, .75, 2.3, .16, .7)
# 13 glass storeys between white slabs
t = Tile(6.0, 6.6); t.put((0, 6, 0, 6.6), (.018, .023, .027), -.35, 1, True, 0)
for j in range(2): y = j * 3.3; t.put((0, 6, y, y + .55), (.60, .59, .55), .04, 0); [t.put((i * 1.2 - .025, i * 1.2 + .025, y + .55, y + 3.3), (.45, .45, .44), -.3, .5, True, 0) for i in range(5)]
t.weather(.06, .08); reg('banded', t, 5, 2, .55, 3.3, .35, .45, mode=2)
# 14 tawny pre-war brick, paired windows
t = Tile(6.0, 6.4); t.mat('brick_red', 1.5, (.37, .20, .115), .9)
for x, y in grid(t, 2, 2):
    for k in (0, 1): u = x + .45 + k * 1.1; t.window(u, u + .98, y + .88, y + 2.55, (.30, .28, .24), .05, .5, 0, .2); t.put((u - .04, u + 1.02, y + .78, y + .88), (.52, .43, .32), .06)
t.weather(.16, .12); reg('tawny', t, 4, 2, .88, 2.55, .2, .65)
# 15 blind side wall
t = Tile(4.5, 4.5); t.mat('brick_dark', 1.5, (.26, .135, .095), 1.0); t.weather(.32, .22); reg('blind', t, 1, 1, 0, 0, 0)

# ---------------- street level, 9 x 4.5 m each
signs = Image.open(T + 'sign.png').convert('RGB'); shops = Image.open(T + 'shop.png').convert('RGB'); B = []
def paste(t, im, bx):
    x0, x1, y0, y1 = bx; W, H = int((x1 - x0) / t.tw * t.W), int((y1 - y0) / t.th * t.H); a = lin(np.asarray(im.resize((W, H), Image.LANCZOS)).astype('f4') / 255); X, Y = int(x0 / t.tw * t.W), int((1 - y1 / t.th) * t.H); s = np.s_[Y:Y + H, X:X + W]; t.a[s] = a[:t.a[s].shape[0], :t.a[s].shape[1]]; t.n[s] = 0; return s
def shopfront(t, x0, x1, col, sg, inn, door, top=3.2):
    c = np.array(col); c2 = np.minimum(1, c * 1.5 + .02); t.put((x0, x1, 0, 4.15), c, .04); t.put((x0, x0 + .32, 0, 4.0), c, .10); t.put((x1 - .32, x1, 0, 4.0), c, .10); [t.put((a + .07, a + .25, .5, 2.9), c2, .13) for a in (x0, x1 - .32)]
    W, H = shops.size; q = shops.crop(((inn % 2) * W // 2 + 4, (inn // 2) * H // 2 + 4, (inn % 2 + 1) * W // 2 - 4, (inn // 2 + 1) * H // 2 - 4)); cw = q.size[0]; ar = (x1 - x0) / 7.; q = q.crop((int(cw * (.5 - ar / 2)), 0, int(cw * (.5 + ar / 2)), q.size[1])) if ar < 1 else q
    s = paste(t, q, (x0 + .34, x1 - .34, .1, top)); t.h[s] = -.25; t.m[s] = 1; d0 = x0 + (x1 - x0) * door
    t.put((x0 + .32, d0, 0, .55), c, .02, 0); t.put((d0 + 1.05, x1 - .32, 0, .55), c, .02, 0)
    for a, b in ((x0 + .32, d0), (d0 + 1.05, x1 - .32)):
        n = max(1, round((b - a) / 1.5)); [t.put((a + (b - a) * i / n - .03, a + (b - a) * i / n + .04, .55, top), c2, -.1, .5) for i in range(n + 1)]; t.put((a, b, .5, .6), c2, .06, 0)
    t.put((x0 + .32, x1 - .32, 2.55, 2.63), c2, -.1, .5); [t.put((a, a + .1, 0, 2.55), c2, -.12, .5) for a in (d0, d0 + .95)]; t.put((d0, d0 + 1.05, 0, .3), c2, -.12, .5)
    t.put((x0, x1, top, 3.98), c, .16); t.put((x0, x1, 3.98, 4.15), c2, .26); W, H = signs.size; r = signs.crop((0, sg * H // 12 + 2, W, (sg + 1) * H // 12 - 2)); hh = .62; ww = min(x1 - x0 - .4, hh * 8 * .9); k = ww / (hh * 8); r = r.crop((int(W * (.5 - k / 2)), 0, int(W * (.5 + k / 2)), r.size[1])); m = (x0 + x1) / 2; s = paste(t, r, (m - ww / 2, m + ww / 2, top + .07, top + .07 + hh)); t.h[s] = .17
def base(): t = Tile(9, 4.5, 2048, 1024); t.mat('stone', 2.25, (.42, .35, .27), 1); return t
def regb(name, t): B.append(dict(name=name, out=t.out(1024, 512, .7)))
rows = [((.05, .13, .09), 2, 2, .42), ((.30, .055, .05), 1, 1, .15), ((.075, .125, .17), 0, 0, .7), ((.05, .05, .055), 4, 3, .4), ((.55, .52, .47), 10, 2, .2), ((.36, .10, .04), 8, 1, .5)]
for k in range(3):
    t = base()
    for i in (0, 1): c, sg, inn, dr = rows[k * 2 + i]; shopfront(t, i * 4.5 + .05, i * 4.5 + 4.45, c, sg, inn, dr)
    t.put((0, 9, 4.2, 4.5), STONE, .12); t.weather(.10, .08); regb('shops%d' % k, t)
t = base(); t.mat('stone', 2.25, (.50, .41, .30), 1); t.joints(.5, 1.5, .02, .02, .7)        # 3: big stone-framed plate windows
for i in range(3):
    x = i * 3 + .38; W, H = shops.size; q = shops.crop(((i % 2) * W // 2 + 4, 4, (i % 2 + 1) * W // 2 - 4, H // 2 - 4)); s = paste(t, q.crop((int(q.size[0] * .2), 0, int(q.size[0] * .75), q.size[1])), (x, x + 2.24, .5, 3.5)); t.h[s] = -.3; t.m[s] = 1; BR = (.10, .085, .065)
    for a in (0, .73, 1.48, 2.2): t.put((x + a, x + a + .05, .4, 3.5), BR, -.2, .5)
    t.put((x, x + 2.25, 2.7, 2.78), BR, -.2, .5); t.put((x, x + 2.25, 3.44, 3.52), BR, -.2, .5); t.put((x - .02, x + 2.27, 0, .5), (.36, .30, .23), .03)
t.put((0, 9, 3.85, 4.05), (.56, .46, .34), .16); t.weather(.12, .10); regb('plate', t)
# 4: office lobby: granite piers, bronze frames, and through the glass a lit hall with a desk, lifts and plants
def photo(t, f, size, tone, bx, con=1, nk=1):      # a Poly Haven picture on one part of a tile
    q = SCRATCH + '/ph/tex/' + f; im = lin(np.asarray(Image.open(q + '_diff.jpg').convert('RGB').resize((1024, 1024))).astype('f4') / 255); nr = np.asarray(Image.open(q + '_nor.jpg').convert('RGB').resize((1024, 1024))).astype('f4') / 127.5 - 1; b = t.box(*bx); iy, ix = np.meshgrid(((-t.y / size) % 1 * 1024).astype(int) % 1024, ((t.x / size) % 1 * 1024).astype(int) % 1024, indexing='ij')
    g = im.mean(2, keepdims=True); g = (g + (im - g) * .4); m = g / g.mean((0, 1)); t.a[b] = (m[iy, ix] ** con * np.array(tone))[b]; t.n[b] = (nr[iy, ix][..., :2] * nk)[b]
t = base(); t.put((0, 9, 0, 4.5), (.02, .022, .025), -.3, 1); X, Y_ = np.meshgrid(t.x, t.y)
hall = np.zeros((t.H, t.W, 3), 'f4'); wd = (.88 + .12 * np.sin(X * 2 * np.pi / .09) * np.cos(X * 3.1)) * (.55 + .45 * np.clip((Y_ - .9) / 2.2, 0, 1)); hall[:] = np.array((.30, .175, .085)); hall *= wd[..., None]; hall[(X % .75) < .02] *= .45                 # panelled back wall
fl = Y_ < 1.05; hall[fl] = (np.array((.33, .30, .26)) * (.35 + .65 * (Y_ / 1.05) ** 1.3)[..., None])[fl]; hall[fl & ((((X - 4.5) / (1.55 - Y_ * .9)) % 1.0) < .015)] *= .7; ce = Y_ > 2.98; hall[ce] = (np.array((.42, .38, .32)) * (1.25 - .35 * (Y_ - 2.98))[..., None])[ce]
for yy, r in ((3.10, .035), (3.24, .055), (3.46, .085)):
    for i in range(int(9 / (r * 14)) + 1): d = np.hypot((X - (i + .5) * r * 14), (Y_ - yy) * 2.6); hall[d < r] = (1.5, 1.25, .9); hall += np.exp(-(d / (r * 2.2)) ** 2)[..., None] * np.array((.35, .26, .15))
for c in (1.0, 2.0): b = (np.abs(X - c) < .40) & (Y_ > 1.02) & (Y_ < 2.55); hall[b] = (np.array((.36, .33, .29)) * (.75 + .35 * np.cos((X - c) * 9))[..., None])[b]; hall[b & (np.abs(X - c) < .008)] = .05; hall[(np.abs(np.abs(X - c) - .43) < .03) & (Y_ > 1.02) & (Y_ < 2.6)] = (.12, .09, .05); d = np.hypot(X - c, Y_ - 2.72); hall[d < .05] = (1.2, .8, .35)      # lifts
b = (X > 6.4) & (X < 8.5) & (Y_ > .55) & (Y_ < 1.45); hall[b] = (np.array((.46, .43, .38)) * (.75 + .25 * np.sin(X * 5 + Y_ * 9))[..., None])[b]; hall[(X > 6.3) & (X < 8.6) & (Y_ >= 1.45) & (Y_ < 1.53)] = (.10, .07, .045); hall[(X > 6.5) & (X < 8.4) & (Y_ > 1.9) & (Y_ < 2.55)] = (.12, .16, .15)      # desk, picture
r5 = np.random.default_rng(3)
for px in (3.55, 5.45, 8.75, .35):       # plants in pots
    hall[(np.abs(X - px) < .17 - (.75 - Y_) * .08) & (Y_ > .35) & (Y_ < .75)] = (.40, .36, .30)
    for k in range(70): a = r5.uniform(-1.3, 1.3); l = r5.uniform(.35, 1.0); u = np.clip(((X - px) * np.sin(a) + (Y_ - .75) * np.cos(a)) / l, 0, 1); d = np.hypot(X - px - np.sin(a) * l * u, Y_ - .75 - np.cos(a) * l * u + .18 * u * u); hall[d < .035 * np.sin(np.pi * np.clip(u, .02, .98))] = np.array((.05, .13, .035)) * r5.uniform(.6, 1.7)
hall *= .62; g = t.m > .9; t.a[g] = hall[g]; BZ = (.095, .072, .048)
for i in range(4): x = i * 3; photo(t, 'granite_tile', 1.5, (.115, .108, .104), (x - .34, x + .34, 0, 4.5), 1.6, .8); b = t.box(x - .34, x + .34, 0, 4.5); t.h[b] = .10; t.m[b] = 0
for i in range(3):
    for a in (.34, 1.02, 1.95, 2.62): t.put((i * 3 + a, i * 3 + a + .055, 0, 3.6), BZ, -.05, .5)
    t.put((i * 3 + .34, i * 3 + 2.66, 2.62, 2.69), BZ, -.05, .5); t.put((i * 3 + .34, i * 3 + 2.66, 0, .16), BZ, -.02, 0)
for d0 in (4.02,): [t.put((a, a + .07, .0, 2.62), BZ, -.03, .5) for a in (4.08, 4.46, 4.53, 4.93)]; [t.put((a, a + .03, .85, 1.35), (.62, .52, .34), .02, 0) for a in (4.40, 4.63)]; t.put((4.08, 5.0, 0, .30), BZ, -.03, 0)
photo(t, 'granite_tile', 1.5, (.15, .142, .135), (0, 9, 3.6, 4.5), 1.6, .8); b = t.box(0, 9, 3.6, 4.5); t.h[b] = .08; t.m[b] = 0; t.put((0, 9, 3.58, 3.66), BZ, .16, 0); t.put((0, 9, 4.36, 4.5), (.30, .27, .23), .2, 0); regb('lobby', t)
t = base(); t.mat('plaster', 2.25, (.70, .67, .60), .8); t.joints(.45, 0, .03, .02, .75)           # 5: white stone ground floor of a brick house row
for c in (1.15, 3.45, 7.85): t.window(c - .56, c + .56, 1.25, 3.25, (.78, .76, .70), .05, .5, 1, .18); t.put((c - .72, c + .72, 1.12, 1.25), WHT, .08)
t.put((5.0, 6.6, 0, 3.9), (.74, .71, .64), .10); t.put((5.22, 6.38, .35, 3.0), (.05, .12, .08), -.25, 0); [t.put((5.32 + k * .5, 5.74 + k * .5, a, b), (.065, .15, .10), -.22, 0) for k in (0, 1) for a, b in ((.5, 1.2), (1.35, 2.3))]; t.put((5.22, 6.38, 2.5, 3.0), (.02, .02, .02), -.27, 1); t.put((5.0, 6.6, 0, .35), (.55, .53, .48), .2); t.put((0, 9, 3.95, 4.3), WHT, .13); t.weather(.08, .12); regb('house', t)
t = base(); t.mat('stone', 2.25, (.44, .37, .29), 1.1); t.joints(.75, 0, .08, .07, .5)           # 6: rusticated stone with small openings
for i in range(3): c = i * 3 + 1.5; t.window(c - .75, c + .75, .9, 3.3, (.11, .10, .08), .06, .6, 1, .35); t.put((c - .95, c + .95, 3.3, 3.62), (.50, .43, .34), .11); t.put((c - .95, c + .95, .74, .9), (.50, .43, .34), .13)
t.put((0, 9, 4.05, 4.4), (.52, .44, .34), .2); t.weather(.16, .16); regb('rustic', t)
t = base(); t.mat('brick_dark', 1.5, (.19, .09, .066), 1); photo(t, 'painted_metal_shutter', 2.4, (.20, .215, .225), (.8, 4.2, 0, 3.3), 1.5, 1.2); t.h[t.box(.8, 4.2, 0, 3.3)] = -.2; [t.put((x, x + .09, 0, 3.3), (.11, .115, .12), -.16, 0) for x in (.8, 4.11)]; t.put((.8, 4.2, 0, .12), (.10, .105, .11), -.17, 0); t.put((2.42, 2.58, .30, .38), (.35, .33, .28), -.16, 0); t.put((.6, 4.4, 3.3, 3.6), (.34, .30, .25), .06); t.put((5.6, 6.7, 0, 2.3), (.085, .14, .115), -.2, 0); t.put((5.6, 5.68, 0, 2.3), (.06, .10, .08), -.15, 0); t.put((6.62, 6.7, 0, 2.3), (.06, .10, .08), -.15, 0); [t.put((5.80, 6.50, a, b), (.10, .165, .135), -.215, 0) for a, b in ((.35, 1.0), (1.15, 2.05))]; t.put((6.48, 6.54, 1.02, 1.12), (.45, .42, .34), -.12, 0); t.put((5.5, 6.8, 2.3, 2.5), (.34, .30, .25), .05); t.window(7.4, 8.4, 1.4, 2.6, (.2, .2, .2), .05, 0, 1, .2); t.put((0, 9, 3.9, 4.1), (.34, .30, .25), .08); t.weather(.2, .2); regb('service', t)
def save(R, nm, W, H):
    a = np.concatenate([r['out'][0] for r in R]); n = np.concatenate([r['out'][1] for r in R]); m = np.concatenate([r['out'][2] for r in R]); f = OUT + 'city/' + nm; Image.fromarray((a.clip(0, 1) * 255 + .5).astype('u1')).save(f + '.webp', quality=86, method=6); Image.fromarray((np.concatenate([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, m], 1).clip(0, 1) * 255 + .5).astype('u1')).save(f + 'm.webp', quality=82, method=6); print(nm, len(R), os.path.getsize(f + '.webp') // 1024, os.path.getsize(f + 'm.webp') // 1024, 'KB')
save(L, 'fa', 512, 512); save(B, 'fb', 1024, 512)
r = lambda v: round(float(v), 4)
open(os.path.dirname(os.path.abspath(__file__)) + '/../src/facades.js', 'w').write('// written by tools/facades.py\nexport const FAC = ' + json.dumps([{k: (r(v) if isinstance(v, float) else v) for k, v in l.items() if k != 'out'} for l in L]) + ';\nexport const BASE = ' + json.dumps([b['name'] for b in B]) + ';\n')
g = lambda a: (np.clip(srgb(lin(a) * 1.5), 0, 1) * 255).astype('u1'); I = [Image.fromarray(g(l['out'][0])).resize((330, 330)) for l in L]; o = Image.new('RGB', (330 * 6, 330 * 3 + 330 * 2)); [o.paste(i, (k % 6 * 330, k // 6 * 330)) for k, i in enumerate(I)]; [o.paste(Image.fromarray(g(b['out'][0])).resize((494, 247)), (k % 4 * 495, 990 + k // 4 * 250)) for k, b in enumerate(B)]; o.save(SCRATCH + '/fac.jpg')
