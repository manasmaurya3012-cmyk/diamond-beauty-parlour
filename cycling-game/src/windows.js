import { quality } from './quality.js';
// How the windows of every sort of wall are laid out, in metres. The shader uses it to work out exactly how much of a pixel is glass (so far
// walls neither flicker nor turn into blocks), and the relief below puts real sills, lintels, frames and fins on the walls near the player.
import * as THREE from 'three';
import { FAC } from './facades.js';
import { Pool } from './pools.js';
// per bay: bay width, windows, their width, distance between them, shift from the middle; who lives there: 0 flats, 1 offices
const W = { red: [2.3, 1, 1.10, 0, 0, 0], dark: [2.2, 1, 1.06, 0, 0, 0], pale: [2.5, 1, 1.24, 0, 0, 0], browngrid: [2.6, 1, 1.56, 0, 0, 0], limestone: [4.2, 3, 1.02, 1.16, -.01, 1], wedge: [2.4, 1, 1.20, 0, 0, 1], wedgebase: [2.4, 1, 1.48, 0, 0, 1], wedgecrown: [2.4, 1, 1.30, 0, 0, 1], blueglass: [1.5, 1, 1.46, 0, 0, 1], black: [1.5, 1, 1.32, 0, 0, 1], stonegrid: [1.5, 1, 1.10, 0, 0, 1], whitepiers: [1.25, 1, .65, 0, 0, 1], whitehousing: [3.2, 1, 1.90, 0, -.10, 0], banded: [1.2, 1, 1.15, 0, 0, 1], tawny: [3.0, 2, .98, 1.10, -.01, 0], blind: [4.5, 0, 0, 0, 0, 0] };
export const WIN = FAC.map((f) => { const [bay, n, w, p, o, office] = W[f.name]; return { bay, n, w, p, o, office, g: Math.round(f.tw / bay), fh: f.th / f.ny, y0: f.v0 * f.th / f.ny, y1: f.v1 * f.th / f.ny }; });
// mean colour of the bare wall in every picture, for when it is too far away to see the picture itself
export function wallMeans(tex) {
  const { data: d, width: w, height: h } = tex.raw || tex.image, L = Float32Array.from({ length: 256 }, (_, i) => { const v = i / 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; });
  return FAC.map((f, l) => { const m = [0, 0, 0]; let n = 0; for (let y = 0; y < h; y += 3) for (let x = 0; x < w; x += 3) { const k = ((l * h + y) * w + x) * 4; if (d[k + 3] > 60) continue; n++; for (let c = 0; c < 3; c++) m[c] += L[d[k + c]]; } return f.name === 'blueglass' ? new THREE.Vector3(.060, .075, .090) : n ? new THREE.Vector3(...m.map((v) => v / n)) : new THREE.Vector3(.3, .2, .15); });
}
// ---------------------------------------------------------------- relief
class Part { constructor() { this.p = []; this.n = []; this.c = []; this.l = []; this.i = []; }
  // a box on the wall: x along it, y up, z out of it. No back; ends only where asked
  box(x0, x1, y0, y1, z, c, layer = 40, ends = true) { const f = [[[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], [0, 0, 1], 1], [[x0, y1, z], [x1, y1, z], [x1, y1, 0], [x0, y1, 0], [0, 1, 0], 1], [[x0, y0, 0], [x1, y0, 0], [x1, y0, z], [x0, y0, z], [0, -1, 0], .55]]; if (ends) f.push([[x0, y0, 0], [x0, y0, z], [x0, y1, z], [x0, y1, 0], [-1, 0, 0], .9], [[x1, y0, z], [x1, y0, 0], [x1, y1, 0], [x1, y1, z], [1, 0, 0], .9]); for (const [a, b, d, e, n, k] of f) { const i = this.p.length / 3; for (const v of [a, b, d, e]) { this.p.push(...v); this.n.push(...n); this.c.push(...c.map((q) => Math.min(255, Math.sqrt(q * k / 2) * 255)), 0); this.l.push(layer); } this.i.push(i, i + 1, i + 2, i, i + 2, i + 3); } return this; }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.p), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(this.n), 3)); g.setAttribute('_t', new THREE.BufferAttribute(new Uint8Array(this.c), 4, true)); g.setAttribute('_l', new THREE.BufferAttribute(new Float32Array(this.l), 1)); g.setIndex(this.i); return g; } }
const WHITE = [.72, .69, .62], BROWN = [.32, .21, .15], STONE = [.55, .51, .44], LIME = [.58, .48, .36];
// one bay of one floor; x from the middle of the bay
const KIT = {
  red: (g, w, a, b) => { g.box(-w - .17, w + .17, a - .13, a, .13, WHITE); g.box(-w - .13, w + .13, b, b + .27, .07, WHITE); g.box(-.12, .12, b - .02, b + .33, .13, WHITE); for (const s of [-1, 1]) g.box(Math.min(s * w, s * (w + .07)), Math.max(s * w, s * (w + .07)), a, b, .03, [.66, .64, .58]); },
  dark: (g, w, a, b) => { g.box(-w - .19, w + .19, a - .14, a, .14, BROWN); g.box(-w - .21, w + .21, b, b + .28, .09, BROWN); g.box(-w - .27, w + .27, b + .28, b + .37, .22, BROWN); for (const s of [-1, 1]) g.box(s * (w + .10) - .06, s * (w + .10) + .06, b + .04, b + .28, .16, BROWN); },
  pale: (g, w, a, b) => { g.box(-w - .16, w + .16, a - .12, a, .13, STONE); g.box(-w - .10, w + .10, b, b + .22, .05, [.44, .36, .26]); for (const s of [-1, 1]) g.box(Math.min(s * w, s * (w + .06)), Math.max(s * w, s * (w + .06)), a, b, .03, [.40, .34, .26]); },
  browngrid: (g, w, a, b) => { g.box(-w - .08, w + .08, a - .09, a, .10, [.18, .12, .09]); g.box(-w - .05, w + .05, b, b + .10, .07, [.20, .15, .12]); g.box(-.03, .03, a, b, .02, [.30, .27, .22]); },
  limestone: (g, w, a, b, W) => { const m = W.p + w, e = W.bay / 2; g.box(-e, e, .28, .70, .13, LIME, 40, false); for (const x of [-W.p, 0, W.p]) g.box(x - w - .06, x + w + .06, a - .09, a, .11, LIME); g.box(-m - .1, m + .1, b, b + .12, .11, LIME); for (const x of [-W.p / 2, W.p / 2]) g.box(x - .06, x + .06, a, b, .05, LIME); g.box(e - .30, e, .70, W.fh + .28, .10, LIME); g.box(-e, -e + .30, .70, W.fh + .28, .10, LIME); },
  blueglass: (g, w, a, b, W) => { g.box(W.bay / 2 - .035, W.bay / 2 + .035, 0, W.fh, .11, [.20, .22, .24]); g.box(-W.bay / 2, W.bay / 2, 0, .10, .07, [.20, .22, .24], 40, false); g.box(-W.bay / 2, W.bay / 2, a - .05, a, .05, [.14, .16, .18], 40, false); },
  black: (g, w, a, b, W) => { g.box(W.bay / 2 - .09, W.bay / 2 + .09, 0, W.fh, .20, [.050, .050, .054]); g.box(-W.bay / 2, W.bay / 2, a - .10, a, .08, [.06, .06, .064], 40, false); g.box(-.022, .022, a, b, .02, [.10, .10, .10]); },
  stonegrid: (g, w, a, b, W) => { g.box(-w - .05, w + .05, a - .10, a, .10, [.48, .42, .33]); g.box(W.bay / 2 - .09, W.bay / 2 + .09, 0, W.fh, .07, [.47, .40, .315]); g.box(-W.bay / 2, W.bay / 2, 0, .16, .05, [.45, .38, .30], 40, false); },
  whitepiers: (g, w, a, b, W) => { g.box(w + .02, W.bay / 2, 0, W.fh, .16, [.68, .64, .57]); g.box(-W.bay / 2, -w - .02, 0, W.fh, .16, [.68, .64, .57]); g.box(-w, w, a - .08, a, .06, [.36, .33, .29], 40, false); },
  whitehousing: (g, w, a, b) => { g.box(-w - .15, w - .05, a - .11, a, .12, STONE); g.box(-w - .12, w - .08, b, b + .14, .05, [.58, .55, .50]); g.box(-.13, -.07, a, b, .02, [.24, .24, .24]); },
  banded: (g, w, a, b, W) => { g.box(-W.bay / 2, W.bay / 2, 0, a, .16, [.60, .59, .55], 40, false); g.box(W.bay / 2 - .03, W.bay / 2 + .03, a, b, .05, [.44, .44, .43]); },
  tawny: (g, w, a, b, W) => { for (const x of [-W.p / 2, W.p / 2]) { g.box(x - w - .07, x + w + .07, a - .12, a, .12, [.52, .43, .32]); g.box(x - w - .05, x + w + .05, b, b + .20, .05, [.40, .24, .15]); } },
};
const M = new Float32Array(16);
export class Relief {
  constructor(scene, mat, walls) {
    this.walls = walls; this.R = 50; this.at = [1e9, 0, 0]; this.pools = FAC.map((f, l) => { if (!KIT[f.name]) return null; const g = new Part(), w = WIN[l]; KIT[f.name](g, w.w / 2, w.y0, w.y1, w); return new Pool(scene, g.geo(), mat, 1900); });
    const g = new Part(); g.box(-.34, .34, .02, .46, .34, [.50, .49, .46]); g.box(-.28, .28, .08, .40, .35, [.24, .24, .24]); this.ac = new Pool(scene, g.geo(), mat, 300);
  }
  // every few metres: choose the bays round the camera, on walls that face it
  update(c, force) {
    if (this.R !== quality.tier.relief) { this.R = quality.tier.relief; force = true; } const cx = c.x, cy = -c.z, cz = c.y, A = this.at; if (!force && Math.abs(A[0] - cx) + Math.abs(A[1] - cy) + Math.abs(A[2] - cz) < 4) return; A[0] = cx; A[1] = cy; A[2] = cz; const R = this.R, R2 = R * R; for (const p of this.pools) p?.begin(); this.ac.begin();
    for (const w of this.walls) {
      const dx = cx - w.x, dy = cy - w.y, d = dx * w.nx + dy * w.ny; if (d < .1 || d > R) continue; const s = dx * w.tx + dy * w.ty; if (s < -R || s > w.l + R || cz < w.z0 - R || cz > w.z0 + w.f * w.W.fh + R) continue;
      const bw = w.l / w.n, k = Math.sqrt(R2 - d * d), i0 = Math.max(0, Math.floor((s - k) / bw)), i1 = Math.min(w.n - 1, Math.floor((s + k) / bw)), fh = w.W.fh, pool = this.pools[w.L]; if (!pool) continue;
      const cr = w.cr, up = cr[3] >> 6 === 1, cz0 = (cr[0] * 256 + cr[1]) / 20, reach = Math.max(1, cr[3] & 63), hue = (cr[2] >> 5) * 64, gl = (cr[2] & 31) / 16;      // the floodlight of the wall also falls on its window frames
      for (let f = 0; f < w.f; f++) { const z = w.z0 + f * fh, dz = z + fh / 2 - cz; if (dz > R || dz < -R) continue; const lift = z + fh / 2 - cz0, li = up && lift > 0 ? hue + Math.min(63, gl * Math.exp(-lift / reach) * 32) : 0; for (let i = i0; i <= i1; i++) { const a = (i + .5) * bw, e = a - s; if (d * d + dz * dz + e * e > R2) continue; const X = w.x + w.tx * a, Y = w.y + w.ty * a, sx = bw / w.W.bay; M[0] = w.tx * sx; M[1] = 0; M[2] = -w.ty * sx; M[4] = 0; M[5] = 1; M[6] = 0; M[8] = w.nx; M[9] = 0; M[10] = -w.ny; M[12] = X; M[13] = z; M[14] = -Y; M[15] = 1; pool.put(M, 0, w.c[0], w.c[1], w.c[2], li);
        if (!w.W.office && ((w.seed * 977 + i * 7.13 + f * 3.71) % 1) < .10) { M[0] = w.tx; M[2] = -w.ty; M[13] = z + w.W.y0; const o = w.W.n > 1 ? -w.W.p / 2 * sx : w.W.o; M[12] += w.tx * o; M[14] -= w.ty * o; this.ac.put(M, 0, 1, 1, 1, 0); } } }
    }
    for (const p of this.pools) p?.end(); this.ac.end();
  }
}
