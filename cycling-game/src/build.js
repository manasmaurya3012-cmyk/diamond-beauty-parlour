// A small modelling kit: shapes are written straight into vertex buffers, with colour, roughness and metal per corner (the same packing as the kit models).
// Space: x right, y up, z back (forward is -z), metres.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), va = V(), vb = V(), vc = V();
export class Build {
  constructor() { this.p = []; this.n = []; this.k = []; this.t = []; this.i = []; this.m = new THREE.Matrix4(); this.nm = new THREE.Matrix3(); this.st = []; this.c = [128, 128, 128, 200]; this.part = 0; }
  // colour linear 0..1, roughness, metal
  col(c, r = .6, m = 0) { const q = (v) => Math.round(Math.min(1, Math.sqrt(Math.max(0, v))) * 255); this.c = [q(c[0]), q(c[1]), q(c[2]), Math.round((m ? .02 + .46 * r : .52 + .46 * r) * 255)]; return this; }
  push(x = 0, y = 0, z = 0, yaw = 0, pitch = 0, roll = 0, s = 1) { this.st.push(this.m.clone()); const e = new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(pitch, yaw, roll, 'YXZ')), Array.isArray(s) ? V(...s) : V(s, s, s)); this.m.multiply(e); this.nm.getNormalMatrix(this.m); return this; }
  pop() { this.m.copy(this.st.pop()); this.nm.getNormalMatrix(this.m); return this; }
  v(x, y, z, a, b, c) { va.set(x, y, z).applyMatrix4(this.m); vb.set(a, b, c).applyMatrix3(this.nm).normalize(); this.p.push(va.x, va.y, va.z); this.n.push(vb.x, vb.y, vb.z); this.k.push(...this.c); this.t.push(this.part); return this.p.length / 3 - 1; }
  tri(a, b, c) { va.set(...a); const u = V(...b).sub(va), w = V(...c).sub(va), n = u.cross(w).normalize(); const q = [a, b, c].map((p) => this.v(...p, n.x, n.y, n.z)); this.i.push(...q); return this; }
  quad(a, b, c, d) { const u = V(...c).sub(V(...a)), w = V(...d).sub(V(...b)), n = u.cross(w).normalize(), q = [a, b, c, d].map((p) => this.v(...p, n.x, n.y, n.z)); this.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); return this; }
  both(a, b, c, d) { return this.quad(a, b, c, d).quad(d, c, b, a); }
  // box with softened edges when b > 0. skip: letters of faces to leave out (x X y Y z Z)
  box(x0, y0, z0, x1, y1, z1, b = 0, skip = '') {
    if (x0 > x1) [x0, x1] = [x1, x0]; if (y0 > y1) [y0, y1] = [y1, y0]; if (z0 > z1) [z0, z1] = [z1, z0];
    if (!b) { const F = { X: [[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]], x: [[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], Y: [[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], y: [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], Z: [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], z: [[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]] }; for (const f in F) if (!skip.includes(f)) this.quad(...F[f]); return this; }
    // rounded: a loft of rounded rectangles from bottom to top
    const ring = (y, o) => { const r = Math.max(.001, b - o), a = []; for (const [cx, cz, t] of [[x1 - b, z1 - b, 0], [x0 + b, z1 - b, 1], [x0 + b, z0 + b, 2], [x1 - b, z0 + b, 3]]) for (let k = 0; k <= 2; k++) { const q = (t + k / 2) * Math.PI / 2; a.push([cx + r * Math.cos(q), y, cz + r * Math.sin(q)]); } return a; }; const c = b * .3; return this.loft([ring(y0, b * .7), ring(y0 + c, c), ring(y0 + b, 0), ring(y1 - b, 0), ring(y1 - c, c), ring(y1, b * .7)], { caps: 1, flip: 1 });
  }
  // skin over rings with the same number of points. caps closes the ends
  loft(R, { closed = true, caps = 0, flip = 0, smooth = 1 } = {}) {
    const n = R[0].length, m = R.length, G = [], P = (i, j) => R[i][closed ? (j + n) % n : Math.max(0, Math.min(n - 1, j))]; const sg = flip ? -1 : 1;
    if (smooth) { const N = []; for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) { const a = P(Math.max(0, i - 1), j), b = P(Math.min(m - 1, i + 1), j), c = P(i, j - 1), d = P(i, j + 1); vb.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); vc.set(d[0] - c[0], d[1] - c[1], d[2] - c[2]); vb.cross(vc).multiplyScalar(-sg); if (vb.lengthSq() < 1e-14) vb.set(0, 0, i ? 1 : -1); vb.normalize(); N.push([vb.x, vb.y, vb.z]); } for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) G.push(this.v(...R[i][j], ...N[i * n + j]));
      for (let i = 0; i + 1 < m; i++) for (let j = 0; j < (closed ? n : n - 1); j++) { const a = G[i * n + j], b = G[i * n + (j + 1) % n], c = G[(i + 1) * n + (j + 1) % n], d = G[(i + 1) * n + j]; if (flip) this.i.push(a, c, b, a, d, c); else this.i.push(a, b, c, a, c, d); } }
    else for (let i = 0; i + 1 < m; i++) for (let j = 0; j < (closed ? n : n - 1); j++) { const q = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]; if (flip) q.reverse(); this.quad(...q); }
    if (caps) for (const e of [0, m - 1]) { const r = R[e], c = r.reduce((a, p) => [a[0] + p[0] / n, a[1] + p[1] / n, a[2] + p[2] / n], [0, 0, 0]); for (let j = 0; j < n; j++) { const a = r[j], b = r[(j + 1) % n]; if ((e === 0) !== !!flip) this.tri(c, b, a); else this.tri(c, a, b); } }
    return this;
  }
  // tapered round bar between two points
  bar(a, b, r0, r1 = r0, n = 8, caps = 1) { const d = V(...b).sub(V(...a)), l = d.length(); d.normalize(); const u = Math.abs(d.y) > .9 ? V(1, 0, 0) : V(0, 1, 0), s = V().crossVectors(d, u).normalize(), t = V().crossVectors(s, d), ring = (p, r) => { const o = []; for (let k = 0; k < n; k++) { const q = k / n * 6.2831853, x = Math.cos(q) * r, y = Math.sin(q) * r; o.push([p[0] + s.x * x + t.x * y, p[1] + s.y * x + t.y * y, p[2] + s.z * x + t.z * y]); } return o; }; void l; return this.loft([ring(a, r0), ring(b, r1)], { caps }); }
  // round pipe along a path
  tube(path, r, n = 7, caps = 1) { const R = []; let s0 = null; path.forEach((p, i) => { const a = path[Math.max(0, i - 1)], b = path[Math.min(path.length - 1, i + 1)], d = V(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), s = s0 ? s0.clone().addScaledVector(d, -s0.dot(d)) : Math.abs(d.y) > .9 ? V(1, 0, 0) : V().crossVectors(d, V(0, 1, 0)); s.normalize(); s0 = s; const t = V().crossVectors(s, d), rr = Array.isArray(r) ? r[i] : r, o = []; for (let k = 0; k < n; k++) { const q = k / n * 6.2831853, x = Math.cos(q) * rr, y = Math.sin(q) * rr; o.push([p[0] + s.x * x + t.x * y, p[1] + s.y * x + t.y * y, p[2] + s.z * x + t.z * y]); } R.push(o); }); return this.loft(R, { caps }); }
  // turned on the y axis: [[radius, y]...] from bottom to top
  cyl(x, y, z, r, h, n = 12, r1 = r) { return this.bar([x, y, z], [x, y + h, z], r, r1, n); }
  lathe(prof, n = 16, x = 0, z = 0) { return this.loft(prof.map(([r, y]) => { const o = []; for (let k = 0; k < n; k++) { const q = k / n * 6.2831853; o.push([x + Math.cos(q) * r, y, z + Math.sin(q) * r]); } return o; }), { flip: 1 }); }
  ball(x, y, z, r, n = 12, sy = 1) { const p = []; for (let i = 0; i <= n / 2; i++) { const a = -Math.PI / 2 + i / (n / 2) * Math.PI; p.push([Math.max(.0005, Math.cos(a) * r), y + Math.sin(a) * r * sy]); } return this.lathe(p, n, x, z); }
  // wheel on the x axis
  wheel(x, y, z, r, w, n = 18, rim = [.55, .56, .58]) { const c = this.c; this.push(x, y, z, 0, 0, Math.PI / 2); this.col([.018, .018, .019], .9).lathe([[r * .64, -w / 2], [r * .93, -w / 2], [r, -w * .32], [r, w * .32], [r * .93, w / 2], [r * .64, w / 2]], n); this.col(rim, .35, 1).lathe([[.001, w * .30], [r * .22, w * .32], [r * .26, w * .22], [r * .60, w * .30], [r * .66, w * .48]], n); this.lathe([[r * .66, -w * .48], [r * .60, -w * .30], [r * .26, -w * .22], [r * .22, -w * .32], [.001, -w * .30]], n); this.c = c; return this.pop(); }
  geo() { const g = new THREE.BufferGeometry(), n = this.p.length / 3; g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(this.n.map((x) => Math.round(x * 127))), 3, true)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(this.k), 4, true)); g.userData.part = this.t; g.setIndex(n > 65535 ? new THREE.Uint32BufferAttribute(this.i, 1) : new THREE.Uint16BufferAttribute(this.i, 1)); return g; }
  // one still object with the kit material
  mesh(mat) { const g = this.geo(); g.setAttribute('_k', g.attributes.color); g.deleteAttribute('color'); g.setAttribute('_i', new THREE.BufferAttribute(new Uint8Array(this.p.length / 3 * 4), 4, true)); const m = new THREE.Mesh(g, mat); m.updateMatrix(); return m; }
}
