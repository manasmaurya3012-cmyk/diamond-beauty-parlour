// Motor boats and helicopters the player can use.
import * as THREE from 'three';
import { heli } from './vehicles.js';
import { speedboat } from './harbour.js';
import { sitTargets } from './hero.js';
import { chase } from './cars.js';
import { keys, stick } from './input.js';
import { ease, wrap } from './physics.js';
import { wave } from './sea.js';
import { shared } from './materials.js';
import { JETTY, WORLD } from './far.js';
const M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), HALF = new THREE.Quaternion(0, 1, 0, 0), ONE = new THREE.Vector3(1, 1, 1);
const CEIL = 900;      // the tallest mast ends at 494 m
const HULL = [[.7, 1.15, .15, 2.8], [-1, 1.15, .15, 2.8], [-3, .5, 1.2, 2.8], [-5.2, .7, 1.2, 3.2], [0, 4.7, 2.85, 3.35]];      // helicopter: [forward, radius, from, to]
const FL = .60, SEAT = [-.475, .30];      // boat: floor, driver's seat [x, z]
export class Craft {
  constructor(scene, P, world, kit, kitCity, wheel, hero) {
    this.scene = scene; this.kitM = kit; this.world = world; this.list = []; this.P = P; this.hero = hero; const B = [[[.70, .70, .69], [.03, .13, .32]], [[.62, .60, .55], [.42, .05, .03]], [[.05, .06, .07], [.62, .30, .03]]]; JETTY.forEach(([x], i) => this.boat(scene, speedboat(...B[i % 3]).mesh(kit), x, 473.75, Math.PI / 2));
    const h = P.places.find((p) => p.k === 'heli'), pads = [[h.x, .19, -h.y, 0, [.03, .09, .24]]]; for (const b of P.blds) if (b.heli) { const t = b.tiers[b.tiers.length - 1], c = b.pts.reduce((a, p) => [a[0] + p[0] / b.pts.length, a[1] + p[1] / b.pts.length], [0, 0]); pads.push([c[0], t.h + .03, -c[1], 1.57, [.42, .02, .015]]); } pads.push([-1140, .02, -500, 1.57, [.50, .24, .03]]); this.pads = pads;
    for (const [x, y, z, yaw, c] of pads) this.heli(scene, heli(c), kit, x, y, z, yaw);
    this.wheel = wheel; wheel.visible = false; scene.add(wheel); wheel.matrixAutoUpdate = true;
  }
  boat(scene, mesh, x, z, yaw) { const o = { k: 'boat', kind: 'car', kind2: 'boat', mesh, x, z, yaw, v: 0, y: -2.4, hx: 1.2, hz: 3.3, round: .9, w: 0, pt: 0, rl: 0, shape: [[2.4, 0, .55], [1.3, 0, .9], [0, 0, 1.16], [-1.3, 0, 1.16], [-2.2, 0, 1.1]], hp: 100, m: 1.4 }; mesh.castShadow = true; mesh.matrixAutoUpdate = false; mesh.frustumCulled = false; scene.add(mesh); this.list.push(o); this.world.add(o); return o; }
  heli(scene, g, kit, x, y, z, yaw) {
    const mk = (q) => { const n = q.isBufferGeometry ? q : q.geo(); n.setAttribute('_k', n.attributes.color); n.deleteAttribute('color'); n.setAttribute('_i', new THREE.BufferAttribute(new Uint8Array(n.attributes.position.count * 4), 4, true)); const m = new THREE.Mesh(n, kit); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m; }, G = new THREE.Group(), body = mk(g.body), rotor = mk(g.rotor), tail = mk(g.tail), pit = mk(g.cockpit); rotor.position.set(0, 3.08, 0); tail.position.set(.12, 2.10, 5.72); pit.visible = false; pit.castShadow = false;
    const disc = new THREE.Mesh(new THREE.CircleGeometry(5, 40).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { k: { value: 0 }, a: { value: 0 }, uAmbK: shared.uAmbK }, vertexShader: 'varying vec2 p; void main(){ p = position.xz; gl_Position = projectionMatrix*modelViewMatrix*vec4(position, 1.); }', fragmentShader: 'varying vec2 p; uniform float k, a; uniform vec3 uAmbK; void main(){ float r = length(p)/5., t = atan(p.y, p.x) + a, s = .5 + .5*cos(t*3.); gl_FragColor = vec4(uAmbK*.05 + step(.93, r)*vec3(.25, .20, .03)*uAmbK, k*(.14 + .22*pow(s, 5.))*step(.03, r)*(1. - smoothstep(.985, 1., r))); }' })); disc.position.copy(rotor.position); disc.visible = false; disc.renderOrder = 7;
    G.add(body, rotor, tail, pit, disc); scene.add(G); const o = { k: 'heli', kind: 'car', kind2: 'heli', mesh: G, body, rotor, tail, pit, disc, x, z, y, yaw, vx: 0, vz: 0, vy: 0, v: 0, w: 0, pt: 0, rl: 0, spin: 0, rpm: 0, hx: .95, hz: 2.2, round: .6, shape: [[0, 0, 4.6], [-4.6, 0, 1.1]], low: [[.6, 0, 1.15], [-1, 0, 1.15], [-4.4, 0, .9]], hp: 100, m: 2.2, ground: true }; this.list.push(o); this.world.add(o); this.pose(o); return o;
  }
  // the police machine: same helicopter in white and blue, never one to get into
  spare() { const o = this.heli(this.scene, heli([.55, .57, .60], [.02, .05, .16]), this.kitM, 0, -900, 0, 0); this.list.splice(this.list.indexOf(o), 1); this.world.remove(o); return o; }
  reach(x, z, y) { let b = null, d = 1e9; for (const o of this.list) { const g = this.world.gap(o, x, z, 0, {}), h = Math.abs((o.k === 'boat' ? -1.8 : o.y) - y); if (g < (o.k === 'boat' ? 2 : 1.7) && h < 2.6 && Math.abs(o.v) < 1 && g < d) { d = g; b = o; } } return b; }
  enter(o) { this.me = o; o.cy = o.yaw; o.st = 0; o.ped = 0; }
  // where to step out: nearest free firm ground beside it
  door() {
    const o = this.me, W = this.world; if (o.k === 'heli' && !o.ground) return null; const y = o.k === 'boat' ? -1.9 : o.y; for (let r = 1.5; r < 5.4; r += .35) for (let i = 0; i < 24; i++) { const a = o.yaw + i / 24 * 6.2832 + Math.PI / 2, x = o.x + Math.sin(a) * r * (o.k === 'heli' ? 1 : 1), z = o.z + Math.cos(a) * r, h = W.height(x, z, y + 1.9); if (h < -2.45 || Math.abs(h - y) > 2.3 || W.gap(o, x, z, .3, {}) < .1) continue; const old = W.qy; W.qy = h; const bad = W.hit(x, z, .3, { y: h }); W.qy = old; if (!bad) return [x, z, h]; } return null;
  }
  leave() { const o = this.me; this.me = null; o.v = o.k === 'boat' ? 0 : o.v; this.wheel.visible = false; if (o.pit) { o.pit.visible = false; } this.hero.ghost(false); }
  // ---------------------------------------------------------------- driving a boat: it has no brakes, only water
  sail(dt) {
    const o = this.me, k = keys, W = this.world; o.ped = ease(o.ped, k.pedal ? 1 : 0, 2.2, dt); const sp = Math.abs(o.v), pl = Math.min(1, sp / 8), v0 = o.v; let a = k.pedal ? 5.2 * o.ped : k.brake ? (o.v > .4 ? -4.2 : o.v > -3 ? -2 : 0) : 0; a -= o.v * (.16 + .012 * sp) + Math.sign(o.v) * Math.min(.1, sp); o.v += a * dt; o.rev = k.brake && o.v < .1;
    const ask = k.left - k.right; o.st = ease(o.st, ask, 3.2, dt); o.w = ease(o.w, o.st * Math.min(1, sp / 3.5) * (1.05 - .45 * pl) * Math.sign(o.v || 1), 2.6, dt); o.yaw += o.w * dt; o.rpm = ease(o.rpm || 0, .15 + .7 * o.ped + .1 * pl, 4, dt);
    const n = Math.max(1, Math.ceil(sp * dt / .25)); for (let i = 0; i < n; i++) { const px = o.x, pz = o.z; o.x -= Math.sin(o.yaw) * o.v * dt / n; o.z -= Math.cos(o.yaw) * o.v * dt / n; W.solve(o, o.shape, (q) => { const into = o.v * (-Math.sin(o.yaw) * q.nx - Math.cos(o.yaw) * q.nz); if (into < 0) { if (-into > 1.5) { this.bang = Math.min(1, -into / 9); } o.v *= -into > 1 ? -.18 : .5; } }); if (o.shape.some(([f]) => W.base(o.x - Math.sin(o.yaw) * f, o.z - Math.cos(o.yaw) * f) > -2.95)) { o.x = px; o.z = pz; if (Math.abs(o.v) > 2) this.bang = .4; o.v *= -.15; this.aground = true; } }
    this.edge(o); o.acc = ease(o.acc || 0, (o.v - v0) / dt, 4, dt);
    if (sp > 5 && Math.random() < dt * sp * 2.2) { const q = Math.random() < .5 ? -1 : 1, f = 1.6 - Math.random() * 2.5; this.fx?.spray(o.x - Math.sin(o.yaw) * f + Math.cos(o.yaw) * q * 1.2, wave(o.x, o.z) + .1, o.z - Math.cos(o.yaw) * f - Math.sin(o.yaw) * q * 1.2, 1, sp * .16, .3); }
  }
  edge(o) { const m = 260, x = Math.max(WORLD.x0 - m, Math.min(WORLD.x1 + m, o.x)), z = Math.max(-WORLD.y1 - 60, Math.min(-WORLD.y0 + m * 1.6, o.z)); if (x !== o.x || z !== o.z) { o.x = x; o.z = z; this.limit = true; } }
  // ---------------------------------------------------------------- flying: the stick tilts and turns, Up and Down climb and sink. It holds its height by itself.
  // The machine is two solids: the cabin with its tail, up to 2.8 m, and the rotor above it. Each meets only what really stands at its own height.
  touch(o, y) {
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), L = this.world.air(o.x, o.z, 6.5, y + .15, y + 3.4, o), q = {}, R = []; if (!L.length) return R;
    for (const [f, r, a, b] of HULL) { const x = o.x - s * f, z = o.z - c * f; for (const k of L) { if (r > 2 && o.jam > 1 && (k.gear || k.kind === 'pole')) continue; const top = this.world.tip(k); if (top <= y + a || (k.lo ?? -1e9) >= y + b) continue; const g = this.world.gap(k, x, z, r, q); if (g < 0) R.push({ g, nx: q.nx, nz: q.nz, s: k, top, hull: r < 2 }); } }
    return R.sort((m, n) => m.g - n.g);
  }
  // moves out of whatever it overlaps by at most `most` metres and loses only the speed that points into it, so it slides along walls
  clear(o, y, most) {
    let left = most; for (let i = 0; i < 6; i++) {
      const T = this.touch(o, y); if (!T.length) return true;
      for (const q of T) { if (q.s.kind === 'person') { q.s.shove?.(o, 4, q); continue; } const v = o.vx * q.nx + o.vz * q.nz; if (v < 0) { if (v < -5) { this.bang = Math.min(1, -v / 18); o.hp = Math.max(0, o.hp + v * .9); } o.vx -= v * q.nx; o.vz -= v * q.nz; } }
      const q = T.find((k) => k.s.kind !== 'person'); if (!q) return true; const p = Math.min(left, .002 - q.g); o.x += q.nx * p; o.z += q.nz * p; left -= p; if (left <= 1e-4) return false;
    } return false;
  }
  hover(dt) {
    const o = this.me, W = this.world, up = keys.pedal - keys.brake, soft = (v) => { const a = Math.max(0, Math.abs(v) - .10) / .90; return Math.sign(v) * a * (.45 + .55 * a); }; o.rpm = ease(o.rpm, 1, .75, dt); const lift = o.rpm > .82; if (!lift) o.vy = 0; o.hold = up ? (o.hold || 0) + dt : 0;
    // the longer Up or Down is held the faster it goes; near the ground it sinks gently
    const room = this.alt ?? 0, vy = !lift || !up ? 0 : up > 0 ? 7 + 11 * Math.min(1, o.hold / 3) : -Math.min(6 + 10 * Math.min(1, o.hold / 3), 2.2 + room * .55); o.vy = ease(o.vy, vy, 2.2, dt); if (o.vy > 0) o.vy = Math.min(o.vy, Math.max(0, (CEIL - o.y) * .5)); if (o.y > CEIL - 1 && up > 0) this.high = true;
    const air = !o.ground, sx = air ? soft(stick.x) : 0, sy = air ? -soft(stick.y) : 0, fast = Math.hypot(o.vx, o.vz); o.w = ease(o.w, -sx * (1.25 - .45 * Math.min(1, fast / 40)), 3, dt); if (air) o.yaw += o.w * dt; o.pt = ease(o.pt, -sy * .34, 1.8, dt); o.rl = ease(o.rl, o.w * (.10 + .32 * Math.min(1, fast / 25)), 2, dt);
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), side = o.vx * c - o.vz * s; let f = -(o.vx * s + o.vz * c); const want = sy > 0 ? sy * 46 : sy * 18; f += (want - f) * (1 - Math.exp(-dt * (sy ? .7 : 1.0))); const sd = side * Math.exp(-dt * 1.4); if (air) { o.vx = -s * f + c * sd; o.vz = -c * f - s * sd; } else { o.vx *= Math.exp(-dt * 6); o.vz *= Math.exp(-dt * 6); f *= .8; } o.v = f;
    const n = Math.max(1, Math.ceil(Math.hypot(o.vx, o.vz) * dt / .5)); if (air) for (let i = 0; i < n; i++) { o.x += o.vx * dt / n; o.z += o.vz * dt / n; this.clear(o, o.y, .5 + 7 * dt / n); }
    // what is under the skids: the ground, a roof, or the flat top of anything else that is big enough
    let g = -1e9; for (const [a, b] of [[1.2, .9], [1.2, -.9], [-1.2, .9], [-1.2, -.9], [0, 0]]) g = Math.max(g, W.height(o.x - s * a + c * b, o.z - c * a - s * b, o.y)); if (g < -2.35) g = -2.2; if (o.vy > 0 && W.lid(o.x, o.z, o.y + 1, o.y + 3.6)) o.vy = 0; let y = o.y + o.vy * dt;
    if (o.vy < 0 && y > g) { const T = this.touch(o, y); for (const q of T) if (q.hull && q.s.kind === 'wall' && q.top <= o.y + .5 && (q.s.gear ? o.jam > 5 : q.g < -1.2)) g = Math.max(g, q.top); const q = y > g && T.find((k) => k.s.kind !== 'person' && k.top < o.y + 3.6 + .4); if (q && q.g < -.3) { y = o.y; o.vy = 0; const p = Math.min(5 * dt, .05 - q.g), k = q.s; let a = q.nx, b = q.nz; if (k.gear) { a = o.x - (k.x ?? (k.x0 + k.x1) / 2); b = o.z - (k.z ?? (k.z0 + k.z1) / 2); const l = Math.hypot(a, b); if (l < .3) { a = c; b = -s; } else { a /= l; b /= l; } } o.x += a * p; o.z += b * p; o.jam = (o.jam || 0) + dt; } } if (o.vy > .5 || Math.hypot(o.vx, o.vz) > 3) o.jam = 0;      // coming down onto an edge: it slips off sideways first. Caught between two small things (a tank and a pump house) for a second, the rotor gives way so it can always land
    o.y = y; if (o.y <= g) { if (o.vy < -4.5) this.bang = .5; o.y = g; o.vy = Math.max(0, o.vy); if (g >= -2.1) { if (fast > 6) o.vx *= .9, o.vz *= .9; o.ground = up <= 0 || !lift; } } else if (o.y > g + .05) o.ground = false; if (up > 0 && lift) o.ground = false; this.edge(o); this.alt = o.y - g;
    if (this.alt < 9 && o.rpm > .5 && Math.random() < dt * 22 * (1 - this.alt / 9)) { const a = Math.random() * 6.28, r = 3 + Math.random() * 3; if (g < -2.1) this.fx?.spray(o.x + Math.sin(a) * r, -2.3, o.z + Math.cos(a) * r, 2, 2.4, 1); else this.fx?.add({ x: o.x + Math.sin(a) * r, y: g + .2, z: o.z + Math.cos(a) * r, vx: Math.sin(a) * 6, vy: .8, vz: Math.cos(a) * 6, life: 1.1, s0: .5, s1: 2.2, c: [.45, .42, .36], a: .16 }); }
  }
  pose(o, dt = 0) {
    if (o.k === 'heli') { if (o !== this.me && o.rpm > 0) { o.rpm = Math.max(0, o.rpm - dt * .16); const g = this.world.height(o.x, o.z, o.y); if (o.y > g + .02) o.y = Math.max(g, o.y - dt * 4); o.pt = ease(o.pt, 0, 2, dt); o.rl = ease(o.rl, 0, 2, dt); } o.spin += o.rpm * 34 * dt; o.mesh.position.set(o.x, o.y, o.z); o.mesh.rotation.set(o.pt, o.yaw, o.rl, 'YXZ'); o.rotor.rotation.y = o.spin; o.tail.rotation.x = o.spin * 3; const b = Math.max(0, Math.min(1, (o.rpm - .35) * 2.2)); o.disc.visible = b > 0; o.disc.material.uniforms.k.value = b; o.disc.material.uniforms.a.value = o.spin * .13; o.rotor.visible = b < .8; o.mesh.updateMatrixWorld(true); return; }
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), f = 2.3, h0 = wave(o.x - s * f, o.z - c * f), h1 = wave(o.x + s * f, o.z + c * f), h2 = wave(o.x + c * 1.1, o.z - s * 1.1), h3 = wave(o.x - c * 1.1, o.z + s * 1.1), sp = Math.abs(o.v), k = dt ? 1 - Math.exp(-dt * 5) : 1; const y = (h0 + h1) / 2 + .02 + Math.min(.22, sp * .014), pt = Math.atan((h0 - h1) / 2 / f) * (1 - .4 * Math.min(1, sp / 14)) + Math.min(.11, sp * .008) + (o.acc || 0) * .010, rl = Math.atan((h2 - h3) / 2.2) * .5 + o.w * Math.min(1, sp / 10) * .34; o.wy = (o.wy ?? y) + (y - (o.wy ?? y)) * k; o.pt += (pt - o.pt) * k; o.rl += (rl - o.rl) * k; M.compose(V.set(o.x, o.wy, o.z), Q.setFromEuler(E.set(o.pt, o.yaw, o.rl, 'YXZ')), ONE); o.mesh.matrix.copy(M); o.mesh.matrixWorld.copy(M); o.mesh.matrixWorldNeedsUpdate = false;
  }
  update(dt, cam, harbour) {
    const o = this.me; if (o) { if (o.k === 'boat') this.sail(dt); else this.hover(dt); } for (const q of this.list) { const d = Math.hypot(q.x - cam.position.x, q.z - cam.position.z); q.mesh.visible = d < 900; if (d < 900) this.pose(q, dt); } harbour.mine = o && o.k === 'boat' ? { x: o.x, z: o.z, yaw: o.yaw, v: Math.abs(o.v) } : null;
    if (o && o.k === 'boat') { const h = this.hero, w = this.wheel; M2.makeTranslation(SEAT[0], FL, SEAT[1]).premultiply(o.mesh.matrixWorld); M2.decompose(V, Q, S_); h.place(V, Q.multiply(HALF)); const t = o.w * .5, H = (s) => [s * .17 * Math.cos(t), .50 + s * .17 * Math.sin(t), .52]; h.solve(sitTargets(h, { seat: .32, knee: .50, lean: .02, hands: { L: H(1), R: H(-1) }, curl: 1.1, look: 0 })); h.apply(dt); M2.compose(V.set(SEAT[0], FL + .52, SEAT[1] - .62), Q.setFromEuler(E.set(-.45, 0, 0)), ONE).premultiply(o.mesh.matrixWorld); w.visible = true; M2.decompose(w.position, w.quaternion, w.scale); w.children[0].rotation.z = o.w * 1.4; w.children[1].rotation.z = o.w * .5; }
  }
  camera(cam, inside, look, dt, fov) {
    const o = this.me, boat = o.k === 'boat'; if (boat) { this.hero.ghost(inside); this.hero.mesh.visible = !inside; this.wheel.children[1].visible = inside; } else o.pit.visible = inside, o.disc.visible = o.disc.visible && !(inside && look.y < .1 && false);
    if (inside) { if (boat) V.set(SEAT[0], FL + 1.20, SEAT[1] - .02).applyMatrix4(o.mesh.matrixWorld); else V.set(-.36, 1.52, -.42).applyMatrix4(o.mesh.matrixWorld); cam.position.copy(V); cam.rotation.set((boat ? -.10 : -.16) + look.y + o.pt * .7, o.yaw + look.x + o.w * .12, o.rl * .7, 'YXZ'); cam.fov = fov + (boat ? 8 : 12); return; }
    o.cy += wrap(o.yaw - o.cy) * (1 - Math.exp(-dt * 2.4)); const sp = Math.min(1, Math.abs(o.v) / 40); chase(cam, this.world, o.x, boat ? o.wy + 1.5 : o.y + 2.4, o.z, o.cy + look.x, Math.max(-.12, (boat ? .20 : .16) - look.y), boat ? 7.2 + sp * 2 : 12.5 + sp * 3, o, .3); cam.fov = fov + 4 + sp * 8;
  }
}
const S_ = new THREE.Vector3();
