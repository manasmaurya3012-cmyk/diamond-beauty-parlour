"""Takes the noise specks out of the baked sky light: on the ground (assets/lm_amb.webp) and in the slice of light that moving things use (assets/grid.png).
The sky light is "everything" minus "sun only". Under leaves both bakes are noisy, so single texels came out black-blue or orange.
Only small islands that differ from their surroundings are replaced; car shadows, tree pits and wall contact stay as they were baked.
In the grid the places of the parked cars were measured inside the closed body and came out black; they are filled from around the car.
usage: node groundmask.mjs ground.f32 && python3 despeck.py ground.f32 [folder with the untouched lm_amb.webp and grid.png]"""
import os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets') + '/'; SRC = (sys.argv[2] + '/') if len(sys.argv) > 2 else A; LW = np.array([.3, .6, .1], 'f4'); BOX = np.ones((3, 3))
def blur(x, m, s): return nd.gaussian_filter(x * m, s) / np.maximum(nd.gaussian_filter(m.astype('f4'), s), 1e-4)
def clean(a, G):
    """a: h,w,3 picture 0..1, G: the texels that count"""
    h, w, _ = a.shape; b = a.copy(); total = np.zeros((h, w), bool); _, NI = nd.distance_transform_edt(~G, return_indices=True); inside = lambda x: x[NI[0], NI[1]]      # beyond the edge of a strip count its own last texel, not the gutter
    for it in range(3):
        l = b @ LW; ref = nd.median_filter(inside(l), 9); red = b[..., 0] / np.maximum(b[..., 2], .02); rr = nd.median_filter(inside(red), 9)
        odd = G & ((np.abs(l - ref) > .10 * ref + .012) | (np.abs(red - rr) > .12)); lab, n = nd.label(odd, BOX); size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0
        # the corner of a real shadow touches more of the same shadow; a speck stands alone
        m0 = nd.mean(l, lab, np.arange(n + 1)); m0[0] = 0; near = nd.grey_dilation(lab, size=(3, 3)); ring = (near > 0) & ~odd & G; like = ring & (np.abs(l - m0[near]) < .4 * np.abs(m0[near] - ref)); part = np.bincount(near[like], minlength=n + 1) / np.maximum(np.bincount(near[ring], minlength=n + 1), 1)
        speck = odd & (size[lab] <= (26, 14, 8)[it]) & (part[lab] < .15); speck |= G & (red < .70 * rr) & (l < .80 * ref) & (b[..., 2] > .035)      # no real shadow is this blue
        grow = nd.binary_dilation(speck, BOX) & G & ~(odd & ~speck); ok = G & ~grow & (np.abs(l - ref) < .16 * ref + .02)      # never fill from inside a neighbouring shadow
        fill = np.stack([blur(b[..., c], ok, 1.6) for c in range(3)], -1); m = grow & (nd.gaussian_filter(ok.astype('f4'), 1.6) > .02); b[m] = fill[m]; total |= m; print('  pass', it, 'texels', int(m.sum()))
    # what is left is fine grain: smooth it, but not across an edge
    l = b @ LW; s = np.zeros_like(b); k = np.zeros((h, w, 1), 'f4')
    for y in range(-2, 3):
        for x in range(-2, 3): q = np.roll(b, (y, x), (0, 1)); f = np.roll(G, (y, x), (0, 1)) * np.exp(-(x * x + y * y) / 4 - ((q @ LW - l) / .045) ** 2); s += q * f[..., None]; k += f[..., None]
    b = np.where(G[..., None], s / np.maximum(k, 1e-4), b).astype('f4'); print('  changed %.1f%%, largest change of the 21-texel average %.3f' % (100 * total.sum() / G.sum(), np.abs(nd.uniform_filter(np.where(G, b @ LW - a @ LW, 0), 21)).max())); return b
def u8(a): return (np.clip(a, 0, 1) * 255 + .5).astype('u1')

a = np.asarray(Image.open(SRC + 'lm_amb.webp').convert('RGB')).astype('f4') / 255; h, w, _ = a.shape; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
for t in np.fromfile(sys.argv[1], 'f4').reshape(-1, 3, 2): d.polygon([(u * w - .5, (1 - v) * h - .5) for u, v in t], fill=1)
print('ground'); Image.fromarray(u8(clean(a, nd.binary_closing(np.asarray(im) > 0, BOX)))).save(A + 'lm_amb.webp', quality=92, method=6)

g = np.asarray(Image.open(SRC + 'grid.png')).astype('f4') / 255; lab, n = nd.label(g[..., :3].max(2) < .03); size = np.bincount(lab.ravel()); size[0] = 0; hole = nd.binary_dilation(size[lab] >= 24, BOX, iterations=2); print('grid,', int((size >= 24).sum()), 'dark boxes')
o = g.copy(); o[..., :3] = clean(g[..., :3], ~hole); s = g[..., 3]; ref = nd.median_filter(s, 3); lone = (np.abs(s - ref) > .3) & ~hole; o[..., 3] = np.where(lone, ref, s)
for c in range(4):      # from the texels around the box, near ones count most
    f = np.zeros(hole.shape, 'f4'); k = f.copy()
    for sg in (1.2, 2.5, 5, 10, 20): m = nd.gaussian_filter((~hole).astype('f4'), sg); wt = m * 4. ** -np.log2(sg); f += nd.gaussian_filter(o[..., c] * ~hole, sg) / np.maximum(m, 1e-6) * wt; k += wt
    o[..., c] = np.where(hole, f / np.maximum(k, 1e-9), o[..., c])
Image.fromarray(u8(o)).save(A + 'grid.png', optimize=True); print(*(f'{f} {os.path.getsize(A + f) // 1024} KB' for f in ('lm_amb.webp', 'grid.png')))
