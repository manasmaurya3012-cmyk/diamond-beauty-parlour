// Cycles standing about. There is one real cycle to ride (bike.js) and many that only stand; they are drawn as instances of one still picture of it.
// Whoever takes one of them changes places with the real one: it appears there, and where the real one stood an ordinary one is left. So every cycle stays where it was put down.
import * as THREE from 'three';
import { ashore } from './land.js';
import { PARKED } from './bike.js';
import { Pool, thin } from './pools.js';
import { quality } from './quality.js';
const PAINT = [[.27, .31, .33], [.30, .025, .02], [.02, .10, .28], [.03, .20, .11], [.55, .30, .02], [.50, .49, .45]], M = new THREE.Matrix4(), N = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1);
// one shape of all that is seen of a group of meshes, relative to `base`, with the colours of their materials in the corners (see KA in pools.js)
export function still(root, base) {
  root.updateMatrixWorld(true); const I = base.matrixWorld.clone().invert(), P = [], G = [], K = [], U = [], X = [], n3 = new THREE.Matrix3(); root.traverseVisible((o) => {
    if (!o.isMesh || !o.geometry.index) return; const g = o.geometry, p = g.attributes.position, n = g.attributes.normal, k = g.attributes.color, m = o.material, at = P.length / 3; M.multiplyMatrices(I, o.matrixWorld); n3.getNormalMatrix(M); const paint = m.userData.paint, c = m.map ? [.02, .02, .02] : m.color.toArray(), r = m.roughness ?? .5, a = paint ? 0 : (m.metalness > .5 ? .02 : .52) + .46 * Math.min(1, r);
    for (let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i).applyMatrix4(M); P.push(V.x, V.y, V.z); V.fromBufferAttribute(n, i).applyMatrix3(n3).normalize(); G.push(V.x, V.y, V.z); for (let j = 0; j < 3; j++) K.push(Math.sqrt(Math.min(1, (paint ? 1 : c[j]) * (k && m.vertexColors ? k.getComponent(i, j) : 1)))); K.push(a); U.push(.5, .5); } for (let i = 0; i < g.index.count; i++) X.push(at + g.index.getX(i)); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(G.map((x) => Math.round(x * 127))), 3, true)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(K.map((x) => Math.round(x * 255))), 4, true)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(X); return g;
}
export class Cycles {
  constructor(scene, bike, mat, world, L, far) {
    this.world = world; this.bike = bike; this.list = []; this.near = []; const o = { shadow: true, receive: true }, pr = bike.pitch.rotation.x; bike.hands.visible = false; bike.pitch.rotation.x = 0; const g = this.shape = still(bike.root, bike.lean); bike.pitch.rotation.x = pr;
    this.pool = [new Pool(scene, g, mat, 3, o), new Pool(scene, thin(g, far?.cycle?.[0]), mat, 40, o), new Pool(scene, thin(g, far?.cycle?.[1]), mat, 90)];
    L.forEach(([x, y, yaw, c], i) => { if (i) { [x, y] = ashore('cycle', x, y); this.list.push(this.make(x, -y, yaw, c)); } }); const [x, y, yaw, c] = L[0]; Object.assign(bike, { x, z: -y, yaw }); this.paint(c); this.home = [x, y, yaw, c];
  }
  make(x, z, yaw, c) { const s = { cycle: 1, kind: 'player', x, z, yaw, c, y: undefined, slope: 0, down: 0, bent: 0, shape: PARKED, loose: true, slick: 1 }; s.shove = (o, v, q) => { s.sv = { x: -q.nx * v * .8, z: -q.nz * v * .8 }; s.slide = 1; if (v > 2) s.down ||= .01; }; s.bend = (k) => { s.bent = Math.min(1, k); }; return s; }
  // the player's own cycle back where a new game finds it; and where it was left, for the saved game
  home_() { this.put(...this.home); }
  put(x, y, yaw, c, h) { const b = this.bike; if (b.bent) b.bend(0); Object.assign(b, { x, z: -y, yaw, y: h, down: 0, v: 0, sv: null, slide: 0 }); this.paint(c || 0); b.idle(); }
  where() { const b = this.bike; return [b.x, -b.z, b.yaw].map((v) => +v.toFixed(2)).concat(b.c || 0, +(b.y || 0).toFixed(2)); }
  // the closest one to a point, the real one or one of the others
  close(x, z) { let q = this.bike, d = Math.hypot(q.x - x, q.z - z); for (const s of this.list) { const e = Math.hypot(s.x - x, s.z - z); if (e < d - 1) { d = e; q = s; } } return q; }
  paint(c) { this.bike.c = c; for (const m of this.bike.paints) m.color.setRGB(...PAINT[c % PAINT.length]); }
  // the frame of one that stands or lies
  place(s) { const W = this.world, a = Math.sin(s.yaw), c = Math.cos(s.yaw), hf = W.height(s.x - a * .93, s.z - c * .93, s.y), hr = W.height(s.x + a * .19, s.z + c * .19, s.y); s.y = hr; s.slope = Math.atan2(hf - hr, 1.12); s.mx = (s.mx || new THREE.Matrix4()).compose(V.set(s.x, s.y, s.z), Q.setFromEuler(E.set(0, s.yaw, 0)), ONE); s.mx.multiply(N.compose(V.set(0, .10 * s.down, 0), Q.setFromEuler(E.set(s.slope, 0, s.down ? -1.36 * s.down - .13 * (1 - s.down) : .13, 'ZXY')), ONE)); }
  reach(x, z) { let b = null, d = 1.9; for (const s of this.near) { const q = Math.hypot(s.x - x, s.z - z); if (q < d) { d = q; b = s; } } return b; }
  // the real cycle and this one change places
  take(s) { const b = this.bike, o = { x: b.x, z: b.z, yaw: b.yaw, y: b.y, down: b.down ? 1 : 0, bent: b.bent || 0, c: b.c }, q = { ...s }; b.sv = null; b.slide = 0; Object.assign(b, { x: q.x, z: q.z, yaw: q.yaw, y: q.y, down: q.down ? 1 : 0, v: 0 }); this.paint(q.c); if ((b.bent || 0) !== q.bent) b.bend(q.bent); b.idle(); b.root.visible = true; Object.assign(s, o, { sv: null, slide: 0, mx: null }); if (s.in && Math.hypot(s.x - b.x, s.z - b.z) > 25) { s.in = false; this.world.remove(s); } this.t = 0; return b; }
  tick(x, z, dt, cam) {
    const p = cam.position; if ((this.t = (this.t || 0) - dt) <= 0 || !(Math.hypot(p.x - this.x, p.z - this.z) < 15)) { this.t = 5; this.x = p.x; this.z = p.z; const r = 90 * Math.max(.5, quality.tier.lod) + 20, old = this.near; this.near = this.list.filter((s) => Math.abs(s.x - p.x) < r && Math.abs(s.z - p.z) < r); for (const s of old) if (s.in && !this.near.includes(s)) { s.in = false; this.world.remove(s); } }
    for (const s of this.near) { const q = Math.abs(s.x - x) < 25 && Math.abs(s.z - z) < 25; if (q !== !!s.in) { s.in = q; if (q) { if (!s.mx) this.place(s); this.world.add(s); } else this.world.remove(s); }
      if (s.slide && s.sv) { const v = s.sv, k = Math.exp(-dt * 3.5); if (s.down) s.down = Math.min(1, s.down + dt * 3.5); s.x += v.x * dt; s.z += v.z * dt; this.world.solve(s, PARKED, null, s, (q) => q.type !== 'car' || !q.state); v.x *= k; v.z *= k; this.place(s); if (Math.hypot(v.x, v.z) < .1 && (!s.down || s.down >= 1)) { s.sv = null; s.slide = 0; } } }
  }
  draw(cam) {
    const p = this.pool, k = quality.tier.lod, cx = cam.position.x, cz = cam.position.z, e = cam.matrixWorld.elements, fx = -e[8], fz = -e[10], h = Math.hypot(fx, fz) || 1; for (const q of p) q.begin();
    for (const s of this.near) { const dx = s.x - cx, dz = s.z - cz, d = Math.hypot(dx, dz); if (d > 90 * k || d > 4 && (dx * fx + dz * fz) / h < d * .25 - 1.5) continue; if (!s.mx) this.place(s); const t = PAINT[s.c % PAINT.length]; (d < 7 && quality.tier.ql && p[0].n < 3 ? p[0] : d < 26 * k ? p[1] : p[2]).put(s.mx.elements, 0, t[0], t[1], t[2], 0); } for (const q of p) q.end();
  }
}
