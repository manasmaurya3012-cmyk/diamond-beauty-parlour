"""read Radiance HDR with Blender, find the sun, preview the anti-solar view"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; import bpy
from PIL import Image, ImageDraw
def load(p):
    im = bpy.data.images.load(p); w, h = im.size; a = np.zeros(w * h * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1, :, :3]
if __name__ == '__main__':
    rows = []
    for p in sys.argv[1:]:
        a = load(p); h, w, _ = a.shape; l = a.sum(2); y, x = np.unravel_index(np.argmax(l), l.shape); el = 90 - (y + .5) / h * 180; r = np.roll(a, w // 2 - x + w // 2, 1); m = np.median(r[h // 4:h // 2]); t = r[int(h * .17):int(h * .52)] / m * .32; t = t / (1 + t * .25)
        im = Image.fromarray((np.clip(t, 0, 1) ** (1 / 2.2) * 255).astype('u1')).resize((1400, 245)); ImageDraw.Draw(im).text((8, 4), f'{p.split("/")[-1]} sun el {el:.0f}', fill=(255, 0, 0)); rows.append(im)
    o = Image.new('RGB', (1400, 249 * len(rows))); [o.paste(r, (0, 249 * i)) for i, r in enumerate(rows)]; o.save(SCRATCH + '/p.jpg')
