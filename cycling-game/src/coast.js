// The shape of the six islands for everybody who asks: is there land here, how far is the shore, how deep is the sand, where do walls and railings run, and the bridges between them.
// The outlines come from isles.js. Metres, x east, y north, like the plan.
import { COAST, DRY, DECKS, NAMES } from './isles.js';
export const WORLD = { x0: -1420, y0: -2360, x1: 1460, y1: 1860 }, SEA = -2.4;
const sm = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
export const COAST_ = COAST.map((c) => c[0]);
// ---------------------------------------------------------------- inside or outside: the outline cut into strips of 8 m
const ST = 8, N0 = Math.ceil((WORLD.y1 - WORLD.y0) / ST), rows = Array.from({ length: N0 }, () => []);
COAST.forEach(([P], k) => P.forEach((p, i) => { const q = P[(i + 1) % P.length]; for (let r = Math.floor((Math.min(p[1], q[1]) - WORLD.y0) / ST); r <= Math.floor((Math.max(p[1], q[1]) - WORLD.y0) / ST); r++) rows[r].push([p[0], p[1], q[0], q[1], k]); }));
// number of the island under a point, or -1
export function isle(x, y) { const r = rows[Math.floor((y - WORLD.y0) / ST)]; if (!r) return -1; let w = 0; for (const [a, b, c, d, k] of r) if ((b > y) !== (d > y) && x < a + (y - b) / (d - b) * (c - a)) w ^= 1 << k; return w ? 31 - Math.clz32(w) : -1; }
// is this the firm ground behind the beach of the first island (and not sand)?
const firm = Array.from({ length: N0 }, () => []); DRY[0].forEach((p, i) => { const q = DRY[0][(i + 1) % DRY[0].length]; for (let r = Math.floor((Math.min(p[1], q[1]) - WORLD.y0) / ST); r <= Math.floor((Math.max(p[1], q[1]) - WORLD.y0) / ST); r++) firm[r].push([p[0], p[1], q[0], q[1]]); });
export function inland(x, y) { let w = false; for (const [a, b, c, d] of firm[Math.floor((y - WORLD.y0) / ST)] || []) if ((b > y) !== (d > y) && x < a + (y - b) / (d - b) * (c - a)) w = !w; return w; }
// ---------------------------------------------------------------- distance to the shore, positive on land, every four metres and up to 63 m; the sea reads the same picture
export const FIELD = (() => {
  const D = 4, w = Math.ceil((WORLD.x1 - WORLD.x0) / D), h = Math.ceil((WORLD.y1 - WORLD.y0) / D), f = new Float32Array(w * h).fill(63), own = new Uint8Array(w * h).fill(255);
  COAST.forEach(([P], k) => P.forEach((p, i) => { const q = P[(i + 1) % P.length], dx = q[0] - p[0], dy = q[1] - p[1], l = dx * dx + dy * dy || 1, c = (v, o) => Math.floor((v - o) / D), M = 63; for (let j = Math.max(0, c(Math.min(p[1], q[1]) - M, WORLD.y0)); j <= Math.min(h - 1, c(Math.max(p[1], q[1]) + M, WORLD.y0)); j++) for (let n = Math.max(0, c(Math.min(p[0], q[0]) - M, WORLD.x0)); n <= Math.min(w - 1, c(Math.max(p[0], q[0]) + M, WORLD.x0)); n++) { const x = WORLD.x0 + (n + .5) * D - p[0], y = WORLD.y0 + (j + .5) * D - p[1], u = Math.max(0, Math.min(1, (x * dx + y * dy) / l)), d = Math.hypot(x - dx * u, y - dy * u); if (d < f[j * w + n]) { f[j * w + n] = d; own[j * w + n] = k; } } }));
  const px = new Uint8Array(w * h * 2); for (let j = 0; j < h; j++) for (let n = 0; n < w; n++) { const i = j * w + n; if (isle(WORLD.x0 + (n + .5) * D, WORLD.y0 + (j + .5) * D) < 0) f[i] = -f[i]; px[i * 2] = Math.round(127.5 + f[i] * 2); px[i * 2 + 1] = own[i] === 0 ? 255 : 0; }
  return { D, w, h, f, own, px };
})();
export function dist(x, y) { const { D, w, h, f } = FIELD, u = Math.max(0, Math.min(w - 1.001, (x - WORLD.x0) / D - .5)), v = Math.max(0, Math.min(h - 1.001, (y - WORLD.y0) / D - .5)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = j * w + i; return (f[k] * (1 - a) + f[k + 1] * a) * (1 - b) + (f[k + w] * (1 - a) + f[k + w + 1] * a) * b; }
export const beachAt = (x, y) => { const { D, w, h, own } = FIELD, i = Math.floor((x - WORLD.x0) / D), j = Math.floor((y - WORLD.y0) / D); return i >= 0 && j >= 0 && i < w && j < h && own[j * w + i] === 0; };
// ---------------------------------------------------------------- the beach goes round the whole first island: SAND.w metres of sand, then on under the water
export const SAND = { w: 42, out: 34, d: .056 };
export const sand = (d) => .10 - (SAND.w - d) * SAND.d;
// ---------------------------------------------------------------- bridges. A straight line from p to q; s runs along it, t to its right
const STYLE = { sunehri: { top: 11, ramp: 150, led: [1, .60, .24] }, udaan: { top: 13, ramp: 135, blue: 1 }, jyoti: { top: 14.5, ramp: 170, jyoti: 1 }, rangoli: { top: 10, ramp: 125, led: [.95, .30, .55] }, motia: { top: 12, ramp: 160, led: [.25, .85, .80] }, nilam: { top: 11, ramp: 140, led: [1, .60, .24] } };
export const NAME = { sunehri: 'Sunehri Bridge', udaan: 'Udaan Bridge', jyoti: 'Jyoti Bridge', rangoli: 'Rangoli Bridge', motia: 'Motia Bridge', nilam: 'Nilam Bridge' };
export const WAYS = DECKS.map(([id, p, q, w]) => { const L = Math.hypot(q[0] - p[0], q[1] - p[1]), ux = (q[0] - p[0]) / L, uy = (q[1] - p[1]) / L; return { id, name: NAME[id], x: p[0], y: p[1], ux: Math.abs(ux) < 1e-3 ? 0 : ux, uy: Math.abs(uy) < 1e-3 ? 0 : uy, L, w, yaw: Math.atan2(uy, ux), ...STYLE[id] }; });
export const wayAt = (b, s) => b.top * sm(s / b.ramp) * sm((b.L - s) / b.ramp);
export const way = (id) => WAYS.find((b) => b.id === id);
// ---------------------------------------------------------------- wooden docks and jetties: root on the land, direction, length, half width. kind: y yachts, s small floating jetty
export const DOCKS = [];
const cross = (x, y, ux, uy) => { let s = 0; while (s < 260 && isle(x + ux * s, y + uy * s) >= 0) s += .25; return s; };      // how far it is to the water
const dock = (kind, x, y, ux, uy, L) => { const s = cross(x, y, ux, uy); DOCKS.push({ kind, x: x + ux * s, y: y + uy * s, ux, uy, L, w: 1.6 }); };
for (const y of [-1800, -1845, -1890, -1935, -1980]) dock('y', -230, y, -1, 0, 62);
for (const y of [-470, -505]) dock('s', -120, y, 1, 0, 44); dock('y', -770, -1560, 0, -1, 34); dock('s', 380, 600, 1, 0, 44);
export const LIGHT = { x: 158, y: -1546, r: 13 };      // on the widest part of its headland, 22 m from the water
export const PIER = (() => { const y = 700; let x = -1040; while (dist(x, y) > SAND.w + 1.5) x -= .5; return { x, y, L: 176, w: 9, z: .15, head: 60, hw: 34 }; })();
// ---------------------------------------------------------------- the edge of the land in pieces: { a, b, open }. open 0: wall and railing, 1: a bridge leaves here, 2: a dock, 3: sand
export const EDGES = []; COAST.forEach(([P, op], k) => P.forEach((p, i) => {
  const q = P[(i + 1) % P.length]; if (k === 0) return void EDGES.push({ a: p, b: q, open: 3, k }); if (op[i]) return void EDGES.push({ a: p, b: q, open: 1, k }); if (Math.hypot(p[0] - LIGHT.x, p[1] - LIGHT.y) < 60) { const n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 3), g = (u) => [p[0] + (q[0] - p[0]) * u / n, p[1] + (q[1] - p[1]) * u / n]; for (let j = 0; j < n; j++) { const a = g(j), b = g(j + 1); EDGES.push({ a, b, open: Math.hypot((a[0] + b[0]) / 2 - LIGHT.x, (a[1] + b[1]) / 2 - LIGHT.y) < LIGHT.r + .6 ? 2 : 0, k }); } return; } const cut = [];
  for (const d of DOCKS) { const f = (v) => (v[0] - d.x) * -d.uy + (v[1] - d.y) * d.ux, g = (v) => (v[0] - d.x) * d.ux + (v[1] - d.y) * d.uy, a = f(p), b = f(q); if (Math.min(Math.abs(g(p)), Math.abs(g(q))) > 90 || (a > d.w && b > d.w) || (a < -d.w && b < -d.w) || Math.abs(b - a) < 1e-6) continue; let u0 = (-d.w - a) / (b - a), u1 = (d.w - a) / (b - a); if (u0 > u1) [u0, u1] = [u1, u0]; u0 = Math.max(0, u0); u1 = Math.min(1, u1); const m = (u0 + u1) / 2, X = [p[0] + (q[0] - p[0]) * m, p[1] + (q[1] - p[1]) * m]; if (u1 > u0 && Math.abs(g(X)) < 6) cut.push([u0, u1]); }
  cut.sort((a, b) => a[0] - b[0]); const at = (u) => [p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u]; let u = 0; for (const [a, b] of cut) { if (a > u) EDGES.push({ a: at(u), b: at(a), open: 0, k }); EDGES.push({ a: at(a), b: at(b), open: 2, k }); u = b; } if (u < 1) EDGES.push({ a: at(u), b: q, open: 0, k });
}));
// ---------------------------------------------------------------- building something in its own space and putting it down turned: x, y of the origin, turn a (against the clock)
export class Frame {
  constructor(x, y, a = 0) { this.x = x; this.y = y; this.a = a; this.c = Math.cos(a); this.s = Math.sin(a); this.sq = Math.min(Math.abs(this.c), Math.abs(this.s)) < 1e-6; if (this.sq) { this.c = Math.round(this.c); this.s = Math.round(this.s); } }
  pt(u, v) { return [this.x + u * this.c - v * this.s, this.y + u * this.s + v * this.c]; }
  // a list of [x, y, ...] whose items are put down turned
  list(L) { return { push: (...A) => A.forEach((q) => { const p = this.pt(q[0], q[1]); L.push([p[0], p[1], ...q.slice(2)]); }) }; }
  // the physics of the place: same calls as World, in local space (x, z = -y)
  world(W) {
    const F = this, P = (x, z) => { const p = F.pt(x, -z); return [p[0], -p[1]]; };
    return { W, rect(x0, z0, x1, z1, k, o) { const q = [[x0, z0], [x1, z0], [x1, z1], [x0, z1]].map((p) => P(...p)); if (F.sq) W.rect(Math.min(q[0][0], q[2][0]), Math.min(q[0][1], q[2][1]), Math.max(q[0][0], q[2][0]), Math.max(q[0][1], q[2][1]), k, o); else W.poly(q, k, o); }, circle(x, z, r, k, o) { W.circle(...P(x, z), r, k, o); }, poly(p, k, o) { W.poly(p.map((q) => P(...q)), k, o); },
      deck(d) { const q = [[d.x0, d.z0], [d.x1, d.z0], [d.x1, d.z1], [d.x0, d.z1]].map((p) => P(...p)), X = q.map((p) => p[0]), Z = q.map((p) => p[1]), { at, h } = d, o = { ...d, x0: Math.min(...X), x1: Math.max(...X), z0: Math.min(...Z), z1: Math.max(...Z) }; if (at || !F.sq) o.at = (x, z) => { const a = x - F.x, b = -z - F.y, u = a * F.c + b * F.s, v = -a * F.s + b * F.c; if (u < d.x0 || u > d.x1 || -v < d.z0 || -v > d.z1) return undefined; return at ? at(u, -v) : h; }; return W.deck(o); },
      hit: (x, z, ...r) => W.hit(...P(x, z), ...r), height: (x, z, y) => W.height(...P(x, z), y) };
  }
}
export const isleName = (x, y) => NAMES[isle(x, y)] || null;
