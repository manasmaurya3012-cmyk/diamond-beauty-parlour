"""Real stone, metal, canvas and roofing photographs (Poly Haven, CC0) for every plain surface of the city -> assets/city/{wall,walln}.webp, one 512 px tile per layer.
Colour is stored relative to its own mean (128 = no change), so the building's own colour still counts. walln: normal x, normal y, roughness"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from PIL import Image
from scipy.ndimage import gaussian_filter
P = SCRATCH + '/ph/tex/'; N = 512; C = []; M = []
rd = lambda f, m='RGB': np.asarray(Image.open(P + f + '.jpg').convert(m).resize((N, N), Image.LANCZOS)).astype('f4') / 255
def lay(n, con, sat, flat=60, nk=1., crop=None):   # con: contrast, sat: how much of the photo's own colour stays, flat: removes blotches that would repeat
    a = rd(n + '_diff') ** 2.2; nr = rd(n + '_nor')[..., :2] * 2 - 1; r = rd(n + '_rough', 'L') if os.path.exists(P + n + '_rough.jpg') else np.full((N, N), .8, 'f4')
    if flat: a = a / np.stack([gaussian_filter(a[..., c], flat, mode='wrap') for c in range(3)], 2)
    a = a / a.mean((0, 1)); g = a.mean(2, keepdims=True); a = (g + (a - g) * sat) ** con; a /= a.mean((0, 1)); C.append(np.clip((a / 2) ** (1 / 2.2) * 255 * 1., 0, 255)); M.append(np.dstack([np.clip(nr * nk, -1, 1) * 127.5 + 127.5, r * 255])); print(n, 'contrast %.2f' % g.std())
lay('marble_01', 1.6, .5, 150, 1.5)          # 0 marble ashlar: the arch
lay('concrete_wall_008', 1.25, .4, 40, 1.2)    # 1 cast stone: cornices, bands, parapets  (joints every 1.2 m)
lay('rusty_painted_metal', .38, .4, 50, .8)    # 2 weathered metal: copper roofs, cladding
lay('bitumen', 1.2, .5, 60, 1.)                # 3 flat roofs
lay('rough_linen', 1.1, .3, 40, 1.)            # 4 canvas: awnings
lay('plastered_wall_04', 1.6, .4, 30, 1.6)     # 5 fine grain, seen on every stone and brick wall from close by
os.makedirs(OUT + 'city', exist_ok=True)
for q, n, k in ((C, 'wall', 84), (M, 'walln', 84)): f = OUT + f'city/{n}.webp'; Image.fromarray(np.concatenate(q).round().astype('u1')).save(f, quality=k, method=6); print(n, os.path.getsize(f) // 1024, 'KB')
