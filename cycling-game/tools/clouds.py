# Tileable cloud map for the moving sky. R: billowing cloud height, G: fine wisps, B: large patches (where clouds gather). usage: python3 tools/clouds.py
import numpy as np
from PIL import Image
N = 512
def noise(per, seed):                      # periodic gradient noise with `per` cells
    r = np.random.default_rng(seed); a = r.random((per, per)) * 2 * np.pi; g = np.stack([np.cos(a), np.sin(a)], -1); x = np.arange(N) / N * per; X, Y = np.meshgrid(x, x); i, j = X.astype(int), Y.astype(int); u, v = X - i, Y - j
    f = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    d = lambda di, dj: (g[(j + dj) % per, (i + di) % per] * np.stack([u - di, v - dj], -1)).sum(-1)
    U, V = f(u), f(v); return (d(0, 0) * (1 - U) + d(1, 0) * U) * (1 - V) + (d(0, 1) * (1 - U) + d(1, 1) * U) * V
def cell(per, seed):                       # periodic Worley: round puffs
    r = np.random.default_rng(seed); p = r.random((per, per, 2)); x = np.arange(N) / N * per; X, Y = np.meshgrid(x, x); i, j = X.astype(int), Y.astype(int); m = np.full((N, N), 9.)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            q = p[(j + b) % per, (i + a) % per]; m = np.minimum(m, np.hypot(i + a + q[..., 0] - X, j + b + q[..., 1] - Y))
    return 1 - np.clip(m, 0, 1)
fbm = lambda p, s, o, k=.5: sum(noise(p << i, s + i) * k ** i for i in range(o))
n1 = lambda a: (a - a.min()) / (a.max() - a.min())
puff = cell(7, 1) * .5 + cell(15, 2) * .28 + cell(31, 3) * .15 + cell(63, 4) * .07
R = n1(n1(fbm(4, 10, 6)) * .75 + n1(puff) * .55); G = n1(fbm(12, 30, 5, .6)); B = n1(fbm(2, 50, 4))
Image.fromarray((np.stack([R, G, B], -1) * 255).astype('uint8')).save('assets/clouds.webp', quality=88)
