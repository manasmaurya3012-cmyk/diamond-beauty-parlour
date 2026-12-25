import { quality } from './quality.js';
// Pedestrians: skinned MakeHuman figures with a gait driven in code (hip, knee, ankle and arm curves).
import * as THREE from 'three';
import { bake } from './materials.js';
import { wrap } from './physics.js';
export function makeSkinned(node, material) {
  const src = node.isMesh ? node : node.children.find((c) => c.isMesh) || node; const { joints, rig } = node.userData; const bones = {}, list = [];
  for (const [n, p] of rig) { const b = new THREE.Bone(); b.name = n; const j = joints[n], q = p ? joints[p] : [0, 0, 0]; b.position.set(j[0] - q[0], j[1] - q[1], j[2] - q[2]); b.userData.rest = b.position.clone(); bones[n] = b; list.push(b); if (p) bones[p].add(b); }
  const m = new THREE.SkinnedMesh(src.geometry, material); m.add(bones.hips); m.updateMatrixWorld(true); m.bind(new THREE.Skeleton(list)); m.frustumCulled = false; return { mesh: m, bones };
}
const S = Math.sin;
export function gait(b, ph, amp, idle) {      // ph in radians, amp 0..1.2; +x rotation swings a limb backwards (figures face +z)
  for (const [s, o] of [['L', 0], ['R', Math.PI]]) {
    const p = ph + o; b['thigh' + s].rotation.x = -(.40 * S(p) + .10) * amp; b['shin' + s].rotation.x = (.14 + .52 * Math.max(0, S(p + 1.15)) ** 1.6 + .10 * Math.max(0, S(p - 1.2))) * amp * 1.6;
    b['foot' + s].rotation.x = (-.16 * S(p + .3) - .10) * amp; b['uarm' + s].rotation.x = (.34 * S(p) + .02) * amp; b['farm' + s].rotation.x = -(.22 + .16 * Math.max(0, -S(p))) * (amp * .8 + .2);
  }
  b.hips.position.y = b.hips.userData.rest.y - (.016 + .016 * Math.cos(2 * ph)) * amp; b.hips.rotation.y = .07 * S(ph) * amp; b.chest.rotation.y = -.12 * S(ph) * amp; b.hips.rotation.z = .03 * Math.cos(ph) * amp; b.spine.rotation.x = .03 * amp + .012 * S(idle); b.head.rotation.y = .28 * S(idle * .37) * (1 - amp * .6); b.head.rotation.x = .05 + .04 * S(idle * .53);
}
export class Crowd {
  take(p) { this.world.remove(p); p.gone = true; p.mesh.visible = false; return { k: p.k, hue: p.hue, sc: p.mesh.scale.x, x: p.x, z: p.z, yaw: p.ry ?? 0, y: p.y ?? this.world.height(p.x, p.z) }; }
  scare(x, z, r, sec = 6) { for (const p of this.list) { const d = Math.hypot(p.x - x, p.z - z); if (d > r || p.gone) continue; p.fear = sec * (.7 + .6 * p.hue); p.fx = x; p.fz = z; } }
  constructor(scene, nodes, lows, texs, stands, world, ways) {
    this.list = []; let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647; const K = nodes.length; let n = 0;
    const hue = [0xffffff, 0xc9d0dc, 0xe0c9b4]; const mats = texs.map((t) => hue.map((c) => bake(new THREE.MeshStandardMaterial({ map: t, color: c, roughness: .82, alphaTest: .45, side: THREE.DoubleSide }), 'dyn', { sky: false, tint: false, key: 'ped' })));
    const put = (o) => { const k = (n * 3 + (n / K | 0)) % K, { mesh, bones } = makeSkinned(nodes[k], mats[k][(n / K | 0) % 3]), hq = [.1, .5, .9][(n / K | 0) % 3]; n++; mesh.scale.setScalar(.95 + rnd() * .08); mesh.receiveShadow = false; scene.add(mesh); const l = lows[k], far = (l.isMesh ? l : l.children.find((c) => c.isMesh)).geometry; this.list.push({ mesh, b: bones, hi: mesh.geometry, lo: far, k, hue: hq, ph: rnd() * 6.28, t: rnd() * 50, ...o }); };
    // each pavement has one measured walking line; people keep a place on it and never share a spot
    this.world = world; this.ways = this.fine(ways); const L = this.len = 300, Y0 = this.y0 = -8;
    for (const side of [-1, 1]) { let y = 4 + rnd() * 6; while (y < 292) { const m = rnd() < .35 ? 2 : 1, v = 1.12 + rnd() * .2; for (let j = 0; j < m; j++) put({ side, s: y, off: m > 1 ? (j ? .29 : -.29) : (rnd() - .5) * .3, pair: m > 1 ? j : -1, v, dir: side, still: false }); if (m > 1) { const [a, b] = this.list.slice(-2); a.mate = b; b.mate = a; } y += 9 + rnd() * 11; } }
    for (const [side, y] of stands) { const a = this.spot(side * 5.42, -y), b = this.spot(side * 5.6, -(y + .85)); if (a) put({ side, x: a[0], z: a[1], still: true, yaw: Math.PI + side * .5 }); if (rnd() < .7 && b && (!a || Math.hypot(a[0] - b[0], a[1] - b[1]) > .62)) put({ side, x: b[0], z: b[1], still: true, yaw: side * -.35 }); }
    for (const p of this.list) { p.kind = 'person'; p.r = .25; p.dx = p.dz = p.sx = p.sz = 0; p.sp = p.still ? 0 : p.v; p.shove = (m, v, c) => { p.sx -= c.nx * Math.min(2.2, .6 + v * .5); p.sz -= c.nz * Math.min(2.2, .6 + v * .5); p.wait = .9; }; if (!p.still) { this.place(p); } p.hx0 = p.x; p.hz0 = p.z; world.add(p); }
    // two walkers who start too close are spread out
    for (const p of this.list) if (!p.still) for (let i = 0; i < 40 && this.list.some((q) => q !== p && Math.hypot(q.x - p.x, q.z - p.z) < q !== p.mate && 1.3); i++) for (const o of [p, p.mate]) if (o) { o.s += .3; this.place(o); }
  }
  // the walking lines at 10 cm steps, each point moved sideways to the spot with the most shoulder room
  fine(W) {
    const f = { y0: W.y0, step: .1, paths: [[], []], clear: [[], []] }, still = (s) => !s.kind || s.kind !== 'person' && s.kind !== 'player' && s.kind !== 'car'; this.ways = W;
    for (const a of [0, 1]) for (let i = 0; i <= (W.paths[a].length - 1) * 5; i++) { const y = W.y0 + i * .1, [x] = this.way(a ? 1 : -1, y); let best = x, c = this.world.room(x, -y, 2.5, null, still); if (c < .34) for (let d = -.3; d <= .3; d += .02) { const q = this.world.room(x + d, -y, 2.5, null, still) - Math.abs(d) * .05; if (q > c) { c = q; best = x + d; } } f.paths[a].push(best * 100); f.clear[a].push(c * 100); }
    for (const P of f.paths) for (let k = 0; k < 2; k++) for (let i = 1; i < P.length - 1; i++) P[i] = (P[i - 1] + 2 * P[i] + P[i + 1]) / 4; return f;
  }
  // nearest open place to stand
  spot(x, z) { for (let r = 0; r < 1.6; r += .1) for (let a = 0; a < 6.28; a += .5) { const u = x + Math.cos(a) * r, w = z + Math.sin(a) * r; if (Math.abs(u) > 5.2 && this.world.room(u, w, .5) >= .30 && Math.abs(this.way(x < 0 ? -1 : 1, -w)[0] - u) > .88) return [u, w]; } return null; }
  way(side, y) { const W = this.ways, a = side < 0 ? 0 : 1, f = Math.max(0, Math.min(W.paths[a].length - 1.001, (y - W.y0) / W.step)), i = f | 0, t = f - i, P = W.paths[a], C = W.clear[a]; return [(P[i] + (P[i + 1] - P[i]) * t) / 100, (C[i] + (C[i + 1] - C[i]) * t) / 100]; }
  place(p) {       // where the pavement is too narrow for two, one friend drops back
    let y = p.s; const fit = (y) => { const [x, c] = this.way(p.side, y), room = Math.max(0, c - .30); return [x, Math.max(-room, Math.min(room, p.off))]; }; let [x, o] = fit(y);
    if (p.pair === 1) { const m = Math.min(Math.abs(o), Math.abs(fit(y - p.dir * .45)[1]), Math.abs(fit(y + p.dir * .3)[1])); y -= p.dir * (Math.abs(p.off) - m) * 4; [x, o] = fit(y); } p.x = x + o; p.z = -y;
  }
  update(dt, me, cam) {
    if (cam.position.z > 110 || cam.position.z < -430 || Math.abs(cam.position.x) > 90) { if (!this.away) { this.away = true; for (const p of this.list) p.mesh.visible = false; } return; } this.away = false;
    const cx = cam.position.x, cz = cam.position.z, fx = -Math.sin(cam.rotation.y), fz = -Math.cos(cam.rotation.y), near = this.near ||= []; near.length = 0;
    for (const p of this.list) { p.d = Math.hypot(p.x - cx, p.z - cz); if (p.gone && p.d > 85) { p.gone = false; p.fear = 0; this.world.add(p); } p.front = (p.x - cx) * fx + (p.z - cz) * fz; if (p.d < 90) near.push(p); }
    // people hold back for whoever is just ahead of them; a pair keeps one pace
    for (const p of this.list) { if (p.still) continue; p.hold = p.v; for (const q of this.list) if (q !== p && q !== p.mate && q.side === p.side) { const a = (p.z - q.z) * p.dir, b = Math.abs(q.x - p.x); if (a > 0 && a < 1.6 && b < .56) p.hold = Math.min(p.hold, Math.max(0, (a - .66) * 2)); } if (p.fear > 0) { p.fear -= dt; p.hold = 3.2; const w = (p.z - p.fz) < 0 ? 1 : -1; if (p.dir !== w) { p.dir = w; if (p.mate) p.mate.dir = w; } } if (p.wait > 0 || p.stop) p.hold = 0; p.stop = false; }
    for (const p of this.list) {
      if (p.gone) { p.mesh.visible = false; continue; } const far = p.d > 40; let go = p.still ? 0 : p.mate ? Math.min(p.hold, p.mate.hold) : p.hold;
      if (p.wait > 0) { p.wait -= dt; go = 0; }
      // step aside for a bike that is close and coming this way, or standing on the line
      let ax = 0, az = 0; const mx = p.x - me.x, mz = p.z - me.z, md = Math.hypot(mx, mz);
      if (md < (me.wide ? 9 + Math.abs(me.v) : 7)) {
        const s = Math.sin(me.yaw), c = Math.cos(me.yaw), along = -(mx * s + mz * c), side = mx * c - mz * s, sg = side === 0 ? p.side : Math.sign(side), want = (me.wide || .82) - Math.abs(side);
        const coming = me.v > .4 && along > -.6 && along < 1.4 + (me.wide ? me.hz : 0) + me.v * 1.0, back = me.v < -.1 && along < .6 && along > -2.2, block = !p.still && along > -1 && along < 1.4 && (p.z - me.z) * p.dir > -.3 && (p.z - me.z) * p.dir < 2.4;
        if (want > 0 && (coming || back || block)) { const k = Math.min(1, want * 3) * (coming ? (me.wide ? 2.6 : 1.9) : 1.1); ax = c * sg * k; az = -s * sg * k; p.alarm = coming && md < 3 ? 1 : p.alarm || 0; if (md < 1.5 && (coming || back)) { go = 0; p.stop = true; } }
      }
      p.alarm = Math.max(0, (p.alarm || 0) - dt * 1.5); p.sx = p.sx * Math.exp(-dt * 5); p.sz *= Math.exp(-dt * 5);
      const X0 = p.x, Z0 = p.z; p.sp += (go - p.sp) * Math.min(1, dt * 6);
      if (p.pair === 1) { p.s = p.mate.s; p.sp = p.mate.sp; } else if (!p.still && p.sp > .01) {
        p.s += p.dir * p.sp * dt; if (p.s > this.y0 + this.len + 4 || p.s < this.y0 - 4) { const ns = p.s - p.dir * (this.len + 8); if ((p.d > 70 || p.front < -2) && !this.list.some((q) => q !== p && q !== p.mate && q.side === p.side && Math.abs(-q.z - ns) < 2.4)) p.s = ns; else { p.s -= p.dir * p.sp * dt; p.sp = 0; } }
      }
      const ox = p.dx, oz = p.dz; p.dx += (ax + p.sx) * dt; p.dz += (az + p.sz) * dt; if (!ax && !az && (p.dx || p.dz)) { const e = Math.exp(-dt * (p.still ? .5 : .9)), l = Math.hypot(p.dx, p.dz); p.dx *= e; p.dz *= e; if (l < .004) p.dx = p.dz = 0; }
      if (p.still) { p.x = p.hx0 + p.dx; p.z = p.hz0 + p.dz; } else { this.place(p); p.x += p.dx; p.z += p.dz; }
      if (p.dx || p.dz || (!far && md < 3)) {       // off the measured line: check walls, other people and the bike
        const m = { x: p.x, z: p.z, yaw: 0 }; if (!this.world.solve(m, ONE, null, p) || this.touches(m, me)) { p.x = X0; p.z = Z0; if (!p.still && p.pair !== 1) p.s -= p.dir * p.sp * dt; p.dx = ox; p.dz = oz; if (!p.still) { p.sp = 0; p.stop = true; } } else { p.dx += m.x - p.x; p.dz += m.z - p.z; p.x = m.x; p.z = m.z; }
      }
      const mvx = p.x - X0, mvz = p.z - Z0, mv = Math.min(3.6, Math.hypot(mvx, mvz) / Math.max(dt, .001)); p.mv = (p.mv || 0) + (mv - (p.mv || 0)) * Math.min(1, dt * 8);
      const vis = p.d < 78 * Math.min(1, quality.tier.lod + .15) && p.front > -3; p.mesh.visible = vis; if (!vis) continue; p.t += dt;
      const face = p.mv > .35 && mv > .05 ? Math.atan2(mvx, mvz) : p.still ? (p.alarm > .3 ? Math.atan2(-mx, -mz) : p.yaw) : (p.dir > 0 ? Math.PI : 0); p.ry = p.ry === undefined ? face : p.ry + wrap(face - p.ry) * Math.min(1, dt * 6); p.ph += p.mv * dt * 4.35;
      const y = this.world.height(p.x, p.z); p.y = p.y === undefined ? y : p.y + (y - p.y) * Math.min(1, dt * 10);
      p.mesh.position.set(p.x, p.y, p.z); p.mesh.rotation.y = p.ry; p.mesh.castShadow = p.d < 13; const gm = p.d < 17 ? p.hi : p.lo; if (p.mesh.geometry !== gm) p.mesh.geometry = gm; if (p.d < 40 || (p.f = !p.f)) gait(p.b, p.ph, Math.min(1.1, .05 + p.mv * .72), p.t);
    }
  }
  touches(m, me) { const s = Math.sin(me.yaw), c = Math.cos(me.yaw); return me.shape.some(([f, d, r]) => { const a = me.x - s * f + c * d, b = me.z - c * f - s * d; return Math.hypot(m.x - a, m.z - b) < r + .25; }); }
}
const ONE = [[0, 0, .25]];

// a few hair strands came out of the simplifier as long needles that stick up from the head; they are folded away
export function trim(mesh) {
  let g = null; mesh.traverse((o) => { if (o.geometry) g = o.geometry; }); if (!g || !g.index || !g.attributes.skinIndex) return; const I = g.index.array, X = g.attributes.position, J = g.attributes.skinIndex, v = [0, 1, 2].map(() => new THREE.Vector3()), out = [];
  for (let i = 0; i < I.length; i += 3) { if (J.getX(I[i]) !== 3) continue; v.forEach((q, j) => q.fromBufferAttribute(X, I[i + j])); const l = Math.max(v[0].distanceTo(v[1]), v[1].distanceTo(v[2]), v[2].distanceTo(v[0])); if (l < .045) continue; const h = v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0])).length() / l; if (h < l / 7) out.push(i); }
  if (out.length > 120) return; for (const i of out) I[i + 1] = I[i + 2] = I[i]; g.index.needsUpdate = true;
}
