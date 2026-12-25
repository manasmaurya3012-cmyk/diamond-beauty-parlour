// Physics in layers: fixed boxes and circles in a grid, plus moving bodies (people, vehicles). Movers are sets of circles that get pushed out of whatever they touch.
// A shape may say from which height to which it reaches (lo, hi) or how tall it is (h); a body on a bridge, on a roof or below the street only meets what is at its own height.
// top: how high a pole, tree or kerbside thing really reaches. On foot it only matters from 3 m up; aircraft use the true height of everything.
// The ground is a base height plus decks: { x0, z0, x1, z1, at(x, z) }, such as bridges, stairs, platforms and roofs. low: only for somebody who is already down there.
export const G = 9.81;
const CELL = 4, key = (i, j) => i * 100003 + j;
export class World {
  constructor() { this.grid = new Map(); this.bodies = []; this.base = () => 0; this.dg = new Map(); this.pits = []; }
  // guard: may something solid be here? set by level.js (land.js)
  guard = null;
  deck(d) { if (this.guard && !this.guard(d.x0, d.z0, d.x1, d.z1, d)) return d; const D = 16; for (let i = Math.floor(d.x0 / D); i <= Math.floor(d.x1 / D); i++) for (let j = Math.floor(d.z0 / D); j <= Math.floor(d.z1 / D); j++) { const k = key(i, j); let c = this.dg.get(k); if (!c) this.dg.set(k, c = []); c.push(d); } return d; }
  // height of whatever carries somebody whose feet are at y; without y the topmost open surface
  height(x, z, y) {
    const c = this.dg.get(key(Math.floor(x / 16), Math.floor(z / 16))); if (!c) return this.base(x, z); let b = this.base(x, z), best = -1e9, low = 1e9; const st = (y ?? 1e6) + .62;
    for (const d of c) { if (x < d.x0 || x > d.x1 || z < d.z0 || z > d.z1) continue; if (d.pit) { if (y !== undefined) b = -1e9; continue; } if (d.low && y === undefined || d.top && (y === undefined || y < d.h - 1.2)) continue; const h = d.at ? d.at(x, z) : d.h; if (h === undefined) continue; if (h <= st) best = Math.max(best, h); else low = Math.min(low, h); }
    if (b <= st && (y === undefined || y > -1.4 || b < -1.4)) best = Math.max(best, b); return best > -1e8 ? best : low < 1e8 ? low : Math.max(b, -40);
  }
  put(s, x0, z0, x1, z1) { if (this.guard && !this.guard(x0, z0, x1, z1, s)) return; for (let i = Math.floor(x0 / CELL); i <= Math.floor(x1 / CELL); i++) for (let j = Math.floor(z0 / CELL); j <= Math.floor(z1 / CELL); j++) { const k = key(i, j); let c = this.grid.get(k); if (!c) this.grid.set(k, c = []); c.push(s); } }
  rect(x0, z0, x1, z1, kind = 'wall', o) { this.put({ x0, z0, x1, z1, kind, ...o }, x0, z0, x1, z1); }
  // takes a box out again, for the few big things that travel (port cranes)
  drop(s) { for (let i = Math.floor(s.x0 / CELL); i <= Math.floor(s.x1 / CELL); i++) for (let j = Math.floor(s.z0 / CELL); j <= Math.floor(s.z1 / CELL); j++) { const c = this.grid.get(key(i, j)), n = c ? c.indexOf(s) : -1; if (n >= 0) c.splice(n, 1); } }
  // convex outline [[x, z]...] in any order of turning
  poly(pts, kind = 'wall', o) { let a = 0; pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; a += p[0] * q[1] - q[0] * p[1]; }); if (a < 0) pts = pts.slice().reverse(); const E = pts.map((p, i) => { const q = pts[(i + 1) % pts.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [p[0], p[1], (q[0] - p[0]) / l, (q[1] - p[1]) / l, l]; }), X = pts.map((p) => p[0]), Z = pts.map((p) => p[1]); this.put({ E, kind, ...o }, Math.min(...X), Math.min(...Z), Math.max(...X), Math.max(...Z)); }
  circle(x, z, r, kind = 'pole', o) { this.put({ x, z, r, kind, ...o }, x - r, z - r, x + r, z + r); }
  // body: { x, z, yaw, hx, hz, round, kind } is a rounded box, { x, z, r, kind } a circle. add/remove at any time, move freely
  add(b) { this.bodies.push(b); return b; }
  remove(b) { const i = this.bodies.indexOf(b); if (i >= 0) this.bodies.splice(i, 1); }
  // signed gap between a circle and one shape; o receives the push-out normal
  gap(s, x, z, r, o) {
    if (s.r !== undefined) { const dx = x - s.x, dz = z - s.z, d = Math.hypot(dx, dz) || 1e-6; o.nx = dx / d; o.nz = dz / d; return d - r - s.r; }
    if (s.E) { let inn = -1e9, best = 1e9, bx = 0, bz = 1; for (const [px, pz, tx, tz, l] of s.E) { const dx = x - px, dz = z - pz, d = dx * tz - dz * tx; if (d > inn) { inn = d; if (d <= 0 && best > 1e8) { bx = tz; bz = -tx; } } if (d > 0) { const t = Math.max(0, Math.min(l, dx * tx + dz * tz)), ex = dx - tx * t, ez = dz - tz * t, q = Math.hypot(ex, ez); if (q < best) { best = q; bx = ex / (q || 1); bz = ez / (q || 1); } } } o.nx = bx; o.nz = bz; return (inn <= 0 ? inn : best) - r; }
    if (s.hx !== undefined) {
      const c = Math.cos(s.yaw), n = Math.sin(s.yaw), dx = x - s.x, dz = z - s.z, lx = dx * c - dz * n, lz = dx * n + dz * c, q = s.round || 0, g = this.box(lx, lz, s.hx - q, s.hz - q, o), a = o.nx, b = o.nz; o.nx = a * c + b * n; o.nz = -a * n + b * c; return g - r - q;
    }
    if (s.shape) { const n = Math.sin(s.yaw), c = Math.cos(s.yaw); let m = 1e9, bx = 0, bz = 1; for (const [f, d, q] of s.shape) { const dx = x - s.x + n * f - c * d, dz = z - s.z + c * f + n * d, l = Math.hypot(dx, dz) || 1e-6; if (l - q < m) { m = l - q; bx = dx / l; bz = dz / l; } } o.nx = bx; o.nz = bz; return m - r; }      // a bike or a motorbike: a row of circles
    const cx = (s.x0 + s.x1) / 2, cz = (s.z0 + s.z1) / 2; return this.box(x - cx, z - cz, (s.x1 - s.x0) / 2, (s.z1 - s.z0) / 2, o) - r;
  }
  box(x, z, hx, hz, o) {
    const qx = Math.abs(x) - hx, qz = Math.abs(z) - hz, sx = x < 0 ? -1 : 1, sz = z < 0 ? -1 : 1;
    if (qx <= 0 && qz <= 0) { if (qx > qz) { o.nx = sx; o.nz = 0; return qx; } o.nx = 0; o.nz = sz; return qz; }
    const a = Math.max(qx, 0), b = Math.max(qz, 0), d = Math.hypot(a, b); o.nx = a / d * sx; o.nz = b / d * sz; return d;
  }
  meets(s, y) { if (y == null) return s.lo === undefined || (s.lo < 1 && s.hi > .2); if (s.lo !== undefined) return y + 1.7 > s.lo && y < s.hi - .12; if (y < -2.7) return false; return s.h === undefined ? s.top === undefined || y < Math.max(3, s.top) : y < s.h - .35; }
  // everything solid between the heights y0 and y1 near a point, for aircraft. Each comes once
  air(x, z, r, y0, y1, skip) {
    const L = [], n = this.stamp = (this.stamp || 0) + 1, i0 = Math.floor((x - r) / CELL), i1 = Math.floor((x + r) / CELL), j0 = Math.floor((z - r) / CELL), j1 = Math.floor((z + r) / CELL);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const c = this.grid.get(key(i, j)); if (c) for (const s of c) { if (s.n === n) continue; s.n = n; if (this.tip(s) > y0 && (s.lo ?? -1e9) < y1) L.push(s); } }
    for (const b of this.bodies) if (b !== skip && !b.ghost && Math.abs(b.x - x) < r + 7 && Math.abs(b.z - z) < r + 7 && (b.y || 0) < y1 && (b.y || 0) + 1.7 > y0) L.push(b);
    return L;
  }
  tip(s) { if (s.yaw !== undefined || s.kind === 'person') return (s.y || 0) + 1.7; return s.hi ?? s.h ?? s.top ?? 1e9; }
  // is there a floor of a bridge or a platform between two heights? Roofs do not count, they stand on walls
  lid(x, z, y0, y1) { const c = this.dg.get(key(Math.floor(x / 16), Math.floor(z / 16))); if (c) for (const d of c) { if (d.top || d.pit || d.low || x < d.x0 || x > d.x1 || z < d.z0 || z > d.z1) continue; const h = d.at ? d.at(x, z) : d.h; if (h > y0 && h < y1) return true; } return false; }
  each(x, z, r, skip, fn) {
    const y = skip ? skip.y : this.qy, i0 = Math.floor((x - r) / CELL), i1 = Math.floor((x + r) / CELL), j0 = Math.floor((z - r) / CELL), j1 = Math.floor((z + r) / CELL);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const c = this.grid.get(key(i, j)); if (c) for (const s of c) if (this.meets(s, y) && !(s.holes && s.holes.some((h) => Math.hypot(x - h[0], z - h[1]) < h[2]))) fn(s); }
    for (const b of this.bodies) if (b !== skip && !b.ghost && Math.abs(b.x - x) < r + 7 && Math.abs(b.z - z) < r + 7 && (y == null || Math.abs((b.y || 0) - y) < 2.3)) fn(b);
  }
  // deepest overlap of a circle, or null
  hit(x, z, r, skip, filter) { let best = null; const o = {}; this.each(x, z, r, skip, (s) => { if (filter && !filter(s)) return; const g = this.gap(s, x, z, r, o); if (g < 0 && (!best || g < best.g)) best = { g, nx: o.nx, nz: o.nz, s }; }); return best; }
  // clear distance from a point to the nearest thing, up to max
  room(x, z, max, skip, filter) { let m = max; const o = {}; this.each(x, z, max, skip, (s) => { if (filter && !filter(s)) return; m = Math.min(m, this.gap(s, x, z, 0, o)); }); return m; }
  // pushes a rigid set of circles [[forward, side, radius]...] out of everything. m: { x, z, yaw }. touch(contact) once per contact
  solve(m, circles, touch, skip = m, filter = null) {
    for (let it = 0; it < 10; it++) {
      let best = null, at = 0; const s = Math.sin(m.yaw), c = Math.cos(m.yaw);
      for (let i = 0; i < circles.length; i++) { const [f, d, r] = circles[i], h = this.hit(m.x - s * f + c * d, m.z - c * f - s * d, r, skip, filter); if (h && (!best || h.g < best.g)) { best = h; at = i; } }
      if (!best) return true; const p = -best.g + .0005; m.x += best.nx * p; m.z += best.nz * p; touch?.(best, circles[at], p);
    }
    return false;
  }
  free(m, circles, skip = m, filter = null) { const s = Math.sin(m.yaw), c = Math.cos(m.yaw); return circles.every(([f, d, r]) => !this.hit(m.x - s * f + c * d, m.z - c * f - s * d, r - .004, skip, filter)); }
}
// second-order follower: natural ease in and out, w = speed, z = damping
export class Spring { constructor(w, z = 1, x = 0) { this.w = w; this.z = z; this.x = x; this.v = 0; } to(t, dt) { this.v += ((t - this.x) * this.w * this.w - 2 * this.z * this.w * this.v) * dt; this.x += this.v * dt; return this.x; } set(x) { this.x = x; this.v = 0; } }
export const ease = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
export const wrap = (a) => a - Math.round(a / 6.283185307) * 6.283185307;
