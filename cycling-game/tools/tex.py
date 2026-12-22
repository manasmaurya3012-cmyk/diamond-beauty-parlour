"""Turn the Poly Haven originals into the game's textures + materials.json for the bake."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; from sky import load
from PIL import Image, ImageFilter
PH = SCRATCH + '/ph/tex/'; T = SCRATCH + '/tex/'; os.makedirs(T, exist_ok=True); os.makedirs(OUT + 'tex', exist_ok=True)
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
def rd(n, k, s): return np.asarray(Image.open(PH + f'{n}_{k}.jpg').convert('RGB').resize((s, s), Image.LANCZOS)).astype('f4') / 255
def wr(a, f, q=84): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(OUT + 'tex/' + f + '.webp', quality=q, method=5)
def flat(d, k):       # remove big blotches so the tile does not show, the shader adds its own at world scale
    im = Image.fromarray((np.clip(np.tile(srgb(d), (3, 3, 1)), 0, 1) * 255).astype('u1')); s = d.shape[0]; lo = np.asarray(im.filter(ImageFilter.GaussianBlur(s / 7))).astype('f4')[s:2 * s, s:2 * s] / 255; lo = lin(lo); return d * (1 - k + k * lo.mean((0, 1)) / np.maximum(lo, .01))
M = {}; W = {}
def mat(name, src, size=1024, mean=None, sat=1, rough=None, ns=1, nrm=True, rmap=True, q=84, fl=.5, con=1, nq=88, **k):
    d = flat(lin(rd(src, 'diff', size)), fl); l = d @ np.array([.2126, .7152, .0722]); d = l[..., None] + (d - l[..., None]) * sat; m = d.mean((0, 1))
    if con != 1: d = m * (np.maximum(d, 1e-4) / m) ** con
    if mean is not None: d = d * (np.array(mean) / d.mean((0, 1)) if np.ndim(mean) else mean / (d.mean((0, 1)) @ [.2126, .7152, .0722]))
    d = np.clip(d, 0, 1); s = srgb(d); wr(s, name, q); Image.fromarray((s * 255 + .5).astype('u1')).save(T + name + '.png'); W[name] = dict(f=f'tex/{name}.webp', srgb=True)
    if nrm: wr(rd(src, 'nor', size), name + '_n', nq); W[name + '_n'] = dict(f=f'tex/{name}_n.webp')
    r = rd(src, 'rough', size)[..., 1]
    if rmap: wr(np.stack([np.ones_like(r), r, np.zeros_like(r)], 2), name + '_r', 76); W[name + '_r'] = dict(f=f'tex/{name}_r.webp')
    M[name] = dict(map=name + '.png', rough=float(rough if rough else r.mean()), rt=dict(rough=1.0 if rmap else float(rough or r.mean()), ns=ns, **k)); print(name, 'mean', d.mean((0, 1)).round(3), 'rough', round(float(r.mean()), 2)); return d
mat('cobble', 'cobblestone_floor_08', mean=.20, sat=.9, ns=1.25, con=1.15)
mat('brick_red', 'red_brick', mean=(.30, .115, .075), ns=1.1, con=1.1, rmap=False); mat('brick_dark', 'red_brick_03', mean=(.185, .085, .066), ns=1.1, rmap=False, con=1.1); mat('brick_pale', 'whitewashed_brick', mean=(.50, .42, .33), rmap=False)
mat('stone', 'beige_wall_001', 512, mean=.80, sat=.4, rmap=False, con=1.6, ns=1.4); mat('plaster', 'painted_plaster_wall', 512, mean=.80, sat=.3, rmap=False, con=1.3); mat('paint', 'plastered_wall_04', 512, mean=.88, sat=0, rmap=False, rough=.5, con=1.7, ns=.5)
mat('wood', 'wood_floor_deck', 512, mean=.42, sat=.35, rmap=False); mat('roof', 'worn_asphalt', 512, mean=.45, sat=.3, rmap=False); mat('asphalt', 'worn_asphalt', 1024, mean=.085, sat=.4, rmap=False, rough=.82, ns=1.2)
mat('bark', 'bark_platanus', 512, mean=(.20, .155, .115), rmap=False, ns=1.3); mat('curb', 'brushed_concrete', 512, mean=.34, sat=.5, rmap=False, rough=.8)
# New York pavement: poured concrete flags with tooled joints, built from a real concrete scan
s = 1024; c = flat(lin(rd('concrete_floor_worn_001', 'diff', s)), .4); g = flat(lin(rd('brushed_concrete', 'diff', s)), .6); l = lambda a: (a @ np.array([.3, .6, .1]))[..., None]; b = l(c) / l(c).mean() * .5 + .5 * (l(g) / l(g).mean()); rng = np.random.default_rng(5)
yy, xx = np.mgrid[0:s, 0:s] / s * 2; cell = (yy.astype(int) * 2 + xx.astype(int)); b = (b ** 1.3) * np.array([1.0, .90, 1.08, .97])[cell][..., None]; e = np.minimum(np.minimum(xx % 1, 1 - xx % 1), np.minimum(yy % 1, 1 - yy % 1)) * 1.5; e = e + .004 * (rng.random((s, s)) - .5)
j = np.clip(1 - (e - .006) / .008, 0, 1); edge = np.exp(-((e - .03) / .022) ** 2) * .10; b = b * (1 - .62 * j[..., None]) * (1 + edge[..., None]) * (1 - .10 * np.exp(-e / .05))[..., None]; spots = np.zeros((s, s))
for _ in range(46): cx, cy, r = rng.random() * s, rng.random() * s, rng.uniform(2.5, 6); spots = np.maximum(spots, np.clip(1.4 - np.hypot(np.arange(s)[None] - cx, (np.arange(s)[:, None] - cy) * rng.uniform(.8, 1.3)) / r, 0, 1))
b = b * (1 - .5 * spots[..., None]); d = b / b.mean() * np.array([.315, .30, .275]); wr(srgb(np.clip(d, 0, 1)), 'sidewalk', 86); Image.fromarray((srgb(np.clip(d, 0, 1)) * 255).astype('u1')).save(T + 'sidewalk.png')
h = -np.clip(1 - (e - .004) / .02, 0, 1) * 9; n = rd('brushed_concrete', 'nor', s) * 2 - 1; n[..., 0] -= (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5; n[..., 1] += (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5; n /= np.linalg.norm(n, axis=2, keepdims=True); wr(n * .5 + .5, 'sidewalk_n', 86)
W['sidewalk'] = dict(f='tex/sidewalk.webp', srgb=True); W['sidewalk_n'] = dict(f='tex/sidewalk_n.webp'); M['sidewalk'] = dict(map='sidewalk.png', rough=.85, rt=dict(rough=.84, ns=.9))
for k, n_ in (('fabric_n', 'rough_linen'), ('leather_n', 'brown_leather'), ('sleeve_n', 'knitted_fleece')): wr(rd(n_, 'nor', 512), k, 86); W[k] = dict(f=f'tex/{k}.webp')
M['fabric'] = dict(rough=.9, rt=dict(rough=.92, ns=.8)); M['metal'] = dict(rough=.5, rt=dict(rough=.46, metal=.25)); M['tile'] = dict(rough=.6, rt=dict(rough=.6, color=[.4, .4, .4])); M['inwall'] = dict(rough=.9, rt=dict(rough=.9, color=[.9, .9, .9]))
# ---- sky: mirrored and turned so the open blue part sits over the road and its glow stays behind-left; sun disc removed
a = load(SCRATCH + '/ph/hdr/sky4k.hdr').astype('f4'); h, w, _ = a.shape; L = a.sum(2); y, x = np.unravel_index(np.argmax(L), L.shape); a = np.roll(a, -x, 1)[:, ::-1]      # sun at column 0, mirrored
fwd = 1 - 960 / 1400; a = np.roll(a, int((.5 - fwd) * w), 1)                                     # forward (+y) in the middle
el = (.5 - (np.arange(h) + .5) / h) * np.pi; up = el > 0; cw = np.cos(el) * np.sin(np.maximum(el, 0)); k = np.array([.2126, .7152, .0722]); lum = np.minimum(a @ k, 40 * np.median((a @ k)[up]))
E = (lum * cw[:, None]).sum() / (cw.sum() * w); a *= .74 / E; l = (a @ k)[..., None]; a = a * np.minimum(1, 3.2 / np.maximum(l, 1e-4)); l = np.minimum(l, 3.2); a = l + (a - l) * .80; a *= np.array([1.05, 1.0, .95])
E = ((a @ k) * cw[:, None]).sum() / (cw.sum() * w); a *= .78 / E; hz = a[int(h * .47):int(h * .49), int(w * .40):int(w * .60)].mean((0, 1)); a[~up] = hz * .4; print('horizon', hz)
R = 6.0; wr(np.sqrt(np.clip(a[int(h * .02):int(h * .52)] / R, 0, 1)), '../sky', 90); sky = dict(range=R, v=[1 - .52, 1 - .02])
b = np.roll(a, -w // 4, 1).reshape(h // 4, 4, w // 4, 4, 3).mean((1, 3)); im = bpy_im = None                      # Blender: u = runtime u - .25
import bpy; im = bpy.data.images.new('s', w // 4, h // 4, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([b[::-1], np.ones((h // 4, w // 4, 1), 'f4')], 2).astype('f4').ravel()); im.filepath_raw = T + 'sky.exr'; im.file_format = 'OPEN_EXR'; im.save()
json.dump(dict(mats=M, sky=T + 'sky.exr', skyrt=sky, horizon=[float(x) for x in hz], textures=W), open(T + 'materials.json', 'w'), indent=1)
Image.fromarray((np.clip(srgb(np.clip(a[int(h * .1):int(h * .52), ::1] * .55, 0, 1)), 0, 1) * 255).astype('u1')).resize((1600, 336)).save(SCRATCH + '/p.jpg'); print(sum(os.path.getsize(OUT + 'tex/' + f) for f in os.listdir(OUT + 'tex')) // 1024, 'KB', os.path.getsize(OUT + 'sky.webp') // 1024)
