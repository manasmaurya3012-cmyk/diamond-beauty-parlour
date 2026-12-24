// City crowd: the walking cycle of each figure is baked once into a texture, then hundreds of people cost one draw call per figure.
import { gate } from './land.js';
import * as THREE from 'three';
import { bake } from './materials.js';
import { gait } from './peds.js';
import { Pool } from './pools.js';
import { rng } from './plan.js';
const F = 14, WID = 1024;
function bakeWalk(node) {      // positions and normals of all frames: rows of 1024 vertices; the last frame stands
  const src = node.isMesh ? node : node.children.find((c) => c.isMesh) || node, g = src.geometry, { joints, rig } = node.userData, B = {}, L = []; for (const [n, p] of rig) { const b = new THREE.Bone(), j = joints[n], q = p ? joints[p] : [0, 0, 0]; b.position.set(j[0] - q[0], j[1] - q[1], j[2] - q[2]); b.userData.rest = b.position.clone(); B[n] = b; L.push(b); if (p) B[p].add(b); }
  B.hips.updateMatrixWorld(true); const inv = L.map((b) => b.matrixWorld.clone().invert()), P = g.attributes.position, N = g.attributes.normal, J = g.attributes.skinIndex, W = g.attributes.skinWeight, n = P.count, rows = Math.ceil(n / WID), H = rows * 2 * (F + 1), o = new Uint16Array(WID * H * 4), hf = THREE.DataUtils.toHalfFloat, M = L.map(() => new Float32Array(16)), m = new THREE.Matrix4(), one = hf(1);
  const p = new Float32Array(n * 3), q = new Float32Array(n * 3), j4 = new Uint8Array(n * 4), w4 = new Float32Array(n * 4); for (let i = 0; i < n; i++) { p[i * 3] = P.getX(i); p[i * 3 + 1] = P.getY(i); p[i * 3 + 2] = P.getZ(i); q[i * 3] = N.getX(i); q[i * 3 + 1] = N.getY(i); q[i * 3 + 2] = N.getZ(i); let s = 0; for (let k = 0; k < 4; k++) { j4[i * 4 + k] = J.getComponent(i, k); s += w4[i * 4 + k] = W.getComponent(i, k); } for (let k = 0; k < 4; k++) w4[i * 4 + k] /= s || 1; }
  for (let f = 0; f <= F; f++) {
    gait(B, f < F ? f / F * 6.28318 : 0, f < F ? 1.02 : .05, 1.3); if (f === F) { B.farmL.rotation.x = -.35; B.farmR.rotation.x = -.2; } B.hips.updateMatrixWorld(true); L.forEach((b, i) => M[i].set(m.multiplyMatrices(b.matrixWorld, inv[i]).elements));
    for (let i = 0; i < n; i++) { let x = 0, y = 0, z = 0, a = 0, b = 0, c = 0; const px = p[i * 3], py = p[i * 3 + 1], pz = p[i * 3 + 2], nx = q[i * 3], ny = q[i * 3 + 1], nz = q[i * 3 + 2]; for (let k = 0; k < 4; k++) { const w = w4[i * 4 + k]; if (!w) continue; const e = M[j4[i * 4 + k]]; x += w * (e[0] * px + e[4] * py + e[8] * pz + e[12]); y += w * (e[1] * px + e[5] * py + e[9] * pz + e[13]); z += w * (e[2] * px + e[6] * py + e[10] * pz + e[14]); a += w * (e[0] * nx + e[4] * ny + e[8] * nz); b += w * (e[1] * nx + e[5] * ny + e[9] * nz); c += w * (e[2] * nx + e[6] * ny + e[10] * nz); }
      let t = ((f * 2 * rows + (i / WID | 0)) * WID + i % WID) * 4; o[t] = hf(x); o[t + 1] = hf(y); o[t + 2] = hf(z); o[t + 3] = one; t += rows * WID * 4; o[t] = hf(a); o[t + 1] = hf(b); o[t + 2] = hf(c); o[t + 3] = one; }
  }
  const t = new THREE.DataTexture(o, WID, H, THREE.RGBAFormat, THREE.HalfFloatType); t.needsUpdate = true; return { g, t, rows };
}
function pedMaterial(map, v) {
  const m = bake(new THREE.MeshStandardMaterial({ map, roughness: .82, alphaTest: .45, side: THREE.DoubleSide }), 'city', { key: 'vat', sky: false, tint: false, vpars: 'attribute vec4 _i; varying vec3 vHue; uniform highp sampler2D uV; uniform int uR; vec3 vat(int f, int k){ int i = gl_VertexID; return texelFetch(uV, ivec2(i % 1024, (f*2 + k)*uR + i/1024), 0).xyz; } vec3 pose(int k){ float t = fract(_i.x)*14.; int a = int(t); vec3 w = mix(vat(a, k), vat((a + 1) % 14, k), fract(t)); return mix(vat(14, k), w, _i.y); }', vmain: 'transformed = pose(0); vHue = _i.z < .33 ? vec3(1.) : _i.z < .66 ? vec3(.62, .68, .80) : vec3(.86, .66, .52);', pars: 'varying vec3 vHue;', albedo: 'diffuseColor.rgb *= vHue;', uniforms: { uV: { value: v.t }, uR: { value: v.rows } } });
  const f = m.onBeforeCompile; m.onBeforeCompile = (s) => { f(s); s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(pose(1));'); }; return m;
}
const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), ONE = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
export class People {
  constructor(scene, nodes, lows, texs, P, world, blob) {
    this.world = world; this.blob = blob; this.kinds = nodes.map((n, i) => ({ hi: null, lo: null, n, l: lows[i], t: texs[i] })); this.scene = scene; for (const k of this.kinds) { const lo = bakeWalk(k.l), hi = bakeWalk(k.n); k.lo = new Pool(scene, lo.g, pedMaterial(k.t, lo), 60); k.hi = new Pool(scene, hi.g, pedMaterial(k.t, hi), 14, { receive: true }); }
    this.loops = []; const L = (pts) => { if (!gate('walk', [pts], (q) => q, 'way').length) return; const n = pts.length, seg = pts.map((p, i) => { const q = pts[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [p[0], p[1], (q[0] - p[0]) / l, (q[1] - p[1]) / l, l]; }); this.loops.push({ seg, len: seg.reduce((a, s) => a + s[4], 0), x: pts.reduce((a, p) => a + p[0], 0) / n, y: pts.reduce((a, p) => a + p[1], 0) / n, r: Math.max(...pts.map((p) => Math.hypot(p[0] - pts[0][0], p[1] - pts[0][1]))) }); };
    for (const b of P.blocks) if (b.loop) L(b.loop);
    for (const b of P.blocks) if (b.walk && b.x1 - b.x0 > 8) { const i = b.inset || 2.75; L([[b.x0 + i, b.y0 + i], [b.x1 - i, b.y0 + i], [b.x1 - i, b.y1 - i], [b.x0 + i, b.y1 - i]]); }
    L([[-2.9, -70], [2.9, -70], [2.9, -53.5], [-2.9, -53.5]].reverse()); L([[-2.6, -150], [2.6, -150], [2.6, -53.6], [-2.6, -53.6]]); L([[-19.5, -174], [19.5, -174], [19.5, -56], [-19.5, -56]]); L([[-9, -140], [9, -140], [9, -80], [-9, -80]]); L([[-23, 422], [-11, 412], [-11, 529], [-20, 529]]);
    const R = this.R = rng(9); this.list = []; for (const [x, y, yaw] of gate('stand', P.stands, undefined, 'way')) this.list.push({ still: true, x, z: -y, hx: x, hz: -y, yaw, k: R() * 8 | 0, hue: R(), ph: R(), sc: .94 + R() * .1 }); for (let i = 0; i < 56; i++) this.list.push({ x: 1e6, z: 0, k: R() * 8 | 0, hue: R(), ph: R(), v: 1.1 + R() * .35, sc: .94 + R() * .1, off: (R() - .5) * .9, fresh: true });
    for (const p of this.list) Object.assign(p, { kind: 'person', r: .25, dx: 0, dz: 0, sx: 0, sz: 0, m: p.still ? 0 : 1, shove: (m, v, c) => { p.sx -= c.nx * Math.min(4, 1 + v * .5); p.sz -= c.nz * Math.min(4, 1 + v * .5); p.wait = 1.1; } });
  }
  at(l, s) { s = ((s % l.len) + l.len) % l.len; for (const g of l.seg) { if (s <= g[4]) return [g[0] + g[2] * s, g[1] + g[3] * s, g[2], g[3]]; s -= g[4]; } const g = l.seg[0]; return [g[0], g[1], g[2], g[3]]; }
  spawn(p, cx, cy, fx, fy, first) { const R = this.R; if (!this.close || Math.hypot(cx - this.cx, cy - this.cy) > 25) { this.cx = cx; this.cy = cy; this.close = this.loops.filter((l) => Math.hypot(l.x - cx, l.y - cy) < l.r + 112); } if (!this.close.length) return false; for (let t = 0; t < 14; t++) { const l = this.close[R() * this.close.length | 0]; if (Math.hypot(l.x - cx, l.y - cy) > l.r + 85) continue; const s = R() * l.len, [x, y] = this.at(l, s), d = Math.hypot(x - cx, y - cy); if (d > 88 || d < (first ? 6 : 24)) continue; if (!first && d < 62 && (x - cx) * fx + (y - cy) * fy > 0) continue; p.l = l; p.s = s; p.dir = R() < .5 ? 1 : -1; p.dx = p.dz = 0; return true; } return false; }
  // hands one figure over to somebody who needs a full person
  take(p) { this.off(p); const o = { k: p.k, hue: p.hue, sc: p.sc, x: p.x, z: p.z, yaw: p.ry ?? 0, y: this.world.height(p.x, p.z) }; p.gone = true; if (!p.still) { p.x = 1e6; p.gone = false; } return o; }
  scare(x, z, r, sec = 6) { for (const p of this.list) { const d = Math.hypot(p.x - x, p.z - z); if (d > r || p.gone) continue; p.fear = sec * (.7 + .6 * p.hue); p.fx = x; p.fz = z; } }
  update(dt, me, cam, far, many = 1) {
    const e = cam.matrixWorld.elements, cx = cam.position.x, cz = cam.position.z, fx = -e[8], fz = -e[10], W = this.world; for (const k of this.kinds) { k.hi.begin(); k.lo.begin(); } const wide = me.wide || .82, sn = Math.sin(me.yaw), cs = Math.cos(me.yaw); const first = this.jump === undefined || Math.hypot(cx - this.jump[0], cz - this.jump[1]) > 60; this.jump = [cx, cz]; let idx = 0;
    for (const p of this.list) {
      idx++; let d = Math.hypot(p.x - cx, p.z - cz); if (!p.still && d > 96) { if (idx > this.list.length * many || !this.spawn(p, cx, -cz, fx, -fz, first)) { this.off(p); continue; } p.x = 1e5; p.fear = 0; } else if (d > 130) { this.off(p); p.gone = false; continue; } if (p.gone) continue;
      const mx = p.x - me.x, mz = p.z - me.z, md = Math.hypot(mx, mz); let go = p.still ? 0 : p.v, ax = 0, az = 0; if (p.wait > 0) { p.wait -= dt; go = 0; }
      if (p.fear > 0) { p.fear -= dt; const ux = p.x - p.fx, uz = p.z - p.fz, ul = Math.hypot(ux, uz) || 1; if (p.still) { ax = ux / ul * 2.6; az = uz / ul * 2.6; } else { const [, , tx, ty] = this.at(p.l, p.s); if ((tx * ux - ty * uz) * p.dir < -.2 * ul) p.dir = -p.dir; go = p.wait > 0 ? 0 : 3.3; } }
      if (md < 14 && me.v !== undefined) { const along = -(mx * sn + mz * cs), side = mx * cs - mz * sn, sg = side < 0 ? -1 : 1, want = wide - Math.abs(side), run = Math.abs(me.v), ahead = me.v >= 0 ? along : -along; if (want > 0 && run > .5 && ahead > -1 && ahead < 2.2 + run * 1.1) { const k = Math.min(1, want * 2.5) * (me.wide ? 2.6 + run * .22 : 1.8); ax = cs * sg * k; az = -sn * sg * k; if (md < 3) go = 0; } else if (!p.still && md < 1.15 && run < .5) { const [, , tx, ty] = this.at(p.l, p.s); if (-(mx * tx - mz * ty) * p.dir > .1) { const q = -mx * ty - mz * tx; void q; ax = (mz * 0 + ty * p.dir) * .9; az = (tx * p.dir) * .9; go *= .6; } } }
      p.sx *= Math.exp(-dt * 4); p.sz *= Math.exp(-dt * 4); const X0 = p.x, Z0 = p.z; p.sp = (p.sp || 0) + (go - (p.sp || 0)) * Math.min(1, dt * 6); p.dx += (ax + p.sx) * dt; p.dz += (az + p.sz) * dt; if (!ax && !az && !(p.still && Math.hypot(p.dx, p.dz) > 4)) { const q = Math.exp(-dt * .5); p.dx *= q; p.dz *= q; }
      let face = p.yaw; if (p.still) { p.x = p.hx + p.dx; p.z = p.hz + p.dz; } else { p.s += p.dir * p.sp * dt; const [x, y, tx, ty] = this.at(p.l, p.s); p.x = x + ty * p.off * p.dir + p.dx; p.z = -(y - tx * p.off * p.dir) + p.dz; face = Math.atan2(tx * p.dir, -ty * p.dir); }
      if (md < 14 && (p.dx || p.dz || !p.still)) { const m = { x: p.x, z: p.z, yaw: 0 }; if (W.solve(m, C1, null, p, STATIC)) { if (Math.abs(m.x - p.x) + Math.abs(m.z - p.z) > .001) { p.dx += m.x - p.x; p.dz += m.z - p.z; p.x = m.x; p.z = m.z; } } else { p.x = X0; p.z = Z0; } }
      const vx = p.x - X0, vz = p.z - Z0, v = Math.min(5, Math.hypot(vx, vz) / dt); if (v > .35 && v < 4.9) face = Math.atan2(vx, vz); p.mv = X0 > 9e4 ? go : (p.mv || 0) + (v - (p.mv || 0)) * Math.min(1, dt * 8); p.ph += p.mv * dt * .69; p.ry = p.ry === undefined || X0 > 9e4 ? face : p.ry + Math.atan2(Math.sin(face - p.ry), Math.cos(face - p.ry)) * Math.min(1, dt * 7); d = Math.hypot(p.x - cx, p.z - cz);
      if (md < 14) { if (!p.on) { p.on = true; W.add(p); } } else if (p.on) { p.on = false; W.remove(p); }
      if ((p.x - cx) * fx + (p.z - cz) * fz < -2 || d > far) continue; const y = W.height(p.x, p.z); M4.compose(V.set(p.x, y, p.z), Q.setFromAxisAngle(UP, p.ry), ONE.setScalar(p.sc)); (d < 13 ? this.kinds[p.k].hi : this.kinds[p.k].lo).put(M4.elements, 0, p.ph + (p.still ? 0 : 0), Math.min(1, p.mv / 1.1), p.hue, 0); if (d < 45) { M4.compose(V.set(p.x, y + .012, p.z), Q, ONE.set(.34, 1, .30)); this.blob.put(M4.elements, 0, .42, 0, 0, 0); }
    }
    for (const k of this.kinds) { k.hi.end(); k.lo.end(); }
  }
  off(p) { if (p.on) { p.on = false; this.world.remove(p); } }
}
const C1 = [[0, 0, .25]], STATIC = (s) => (s.kind !== 'person' || s.actor) && s.kind !== 'player';
