// Motor boats and helicopters the player can use.
import * as THREE from 'three';
import { HeliKit } from './heli.js';
import { speedboat } from './harbour.js';
import { sitTargets } from './hero.js';
import { chase } from './cars.js';
import { keys, stick } from './input.js';
import { ease, wrap } from './physics.js';
import { wave } from './sea.js';
import { shared } from './materials.js';
import { DOCKS, WORLD } from './coast.js';
const M = new THREE.Matrix4(), M2 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), HALF = new THREE.Quaternion(0, 1, 0, 0), ONE = new THREE.Vector3(1, 1, 1);
const CEIL = 900;      // the tallest mast ends at 494 m
const HULL = [[.7, 1.15, .15, 2.8], [-1, 1.15, .15, 2.8], [-3, .5, 1.2, 2.8], [-5.2, .7, 1.2, 3.2], [0, 4.7, 2.85, 3.35]];      // helicopter: [forward, radius, from, to]
const PILOT = [.40, .555, -.92];      // helicopter: the pilot's seat on the cabin floor
const FL = .60, SEAT = [-.475, .30];      // boat: floor, driver's seat [x, z]
export class Craft {
  constructor(scene, P, world, kit, kitCity, wheel, hero, helis) {
    this.scene = scene; this.kitM = kit; this.helis = new HeliKit(...helis); this.world = world; this.list = []; this.P = P; this.hero = hero; const B = [[[.70, .70, .69], [.03, .13, .32]], [[.62, .60, .55], [.42, .05, .03]], [[.05, .06, .07], [.62, .30, .03]]]; // one at the end of a dock on every shore
    [1, 3, 5, 6, 7, 8].forEach((k, i) => { const d = DOCKS[k], e = d.L + 1.85; this.boat(scene, speedboat(...B[i % 3]).mesh(kit), d.x + d.ux * e, -(d.y + d.uy * e), Math.atan2(d.uy, d.ux)); });
    const h = P.places.find((p) => p.k === 'heli'), pads = [[h.x, .19, -h.y, 0]]; for (const b of P.blds) if (b.padAt) pads.push([b.padAt[0], b.padAt[2], -b.padAt[1], 1.57]); else if (b.heli) { const t = b.tiers[b.tiers.length - 1], c = b.pts.reduce((a, p) => [a[0] + p[0] / b.pts.length, a[1] + p[1] / b.pts.length], [0, 0]); pads.push([c[0], t.h + .03, -c[1], 1.57]); } pads.push([735, .02, -1400, 1.57]); this.pads = pads;
    for (const [x, y, z, yaw] of pads) this.heli(scene, 0, x, y, z, yaw);
    this.wheel = wheel; wheel.visible = false; scene.add(wheel); wheel.userData.sea = 'boat'; wheel.matrixAutoUpdate = true;
  }
  boat(scene, mesh, x, z, yaw) { const o = { k: 'boat', kind: 'car', kind2: 'boat', mesh, x, z, yaw, v: 0, y: -2.4, hx: 1.2, hz: 3.3, round: .9, w: 0, pt: 0, rl: 0, shape: [[2.4, 0, .55], [1.3, 0, .9], [0, 0, 1.16], [-1.3, 0, 1.16], [-2.2, 0, 1.1]], hp: 100, m: 1.4 }; mesh.castShadow = true; mesh.matrixAutoUpdate = false; mesh.frustumCulled = false; mesh.userData.sea = 'boat', scene.add(mesh); this.list.push(o); this.world.add(o); return o; }
  heli(scene, police, x, y, z, yaw) {
    const m = this.helis.make(police); scene.add(m.root); m.root.userData.sea = 'air'; const o = { k: 'heli', kind: 'car', kind2: 'heli', mesh: m.root, m3: m, x, z, y, yaw, vx: 0, vz: 0, vy: 0, v: 0, w: 0, pt: 0, rl: 0, vp: 0, vr: 0, gear: 1, tq: 0, spin: x % 1, rpm: 0, hx: .95, hz: 2.2, round: .6, shape: [[0, 0, 4.6], [-4.6, 0, 1.1]], low: [[.6, 0, 1.15], [-1, 0, 1.15], [-4.4, 0, .9]], hp: 100, m: 2.2, ground: true }; this.list.push(o); this.world.add(o); this.pose(o); return o;
  }
  // the police machine: same helicopter in white and blue, never one to get into
  spare() { const o = this.heli(this.scene, 1, 0, -900, 0, 0); this.list.splice(this.list.indexOf(o), 1); this.world.remove(o); return o; }
  reach(x, z, y) { let b = null, d = 1e9; for (const o of this.list) { const g = this.world.gap(o, x, z, 0, {}), h = Math.abs((o.k === 'boat' ? -1.8 : o.y) - y); if (g < (o.k === 'boat' ? 2 : 1.7) && h < 2.6 && Math.abs(o.v) < 1 && g < d) { d = g; b = o; } } return b; }
  enter(o) { this.me = o; o.cy = o.yaw; o.st = 0; o.ped = 0; }
  // where to step out: nearest free firm ground beside it
  door() {
    const o = this.me, W = this.world; if (o.k === 'heli' && !o.ground) return null; const y = o.k === 'boat' ? -1.9 : o.y; for (let r = 1.5; r < 5.4; r += .35) for (let i = 0; i < 24; i++) { const a = o.yaw + i / 24 * 6.2832 + Math.PI / 2, x = o.x + Math.sin(a) * r * (o.k === 'heli' ? 1 : 1), z = o.z + Math.cos(a) * r, h = W.height(x, z, y + 1.9); if (h < -2.45 || Math.abs(h - y) > 2.3 || W.gap(o, x, z, .3, {}) < .1) continue; const old = W.qy; W.qy = h; const bad = W.hit(x, z, .3, { y: h }); W.qy = old; if (!bad) return [x, z, h]; } return null;
  }
  leave() { const o = this.me; this.me = null; o.v = o.k === 'boat' ? 0 : o.v; this.wheel.visible = false; this.hero.ghost(false); this.beheaded(false); }
  // ---------------------------------------------------------------- driving a boat: it has no brakes, only water
  sail(dt) {
    const o = this.me, k = keys, W = this.world; o.ped = ease(o.ped, k.pedal ? 1 : 0, 2.2, dt); const sp = Math.abs(o.v), pl = Math.min(1, sp / 8), v0 = o.v; let a = k.pedal ? 5.2 * o.ped : k.brake ? (o.v > .4 ? -4.2 : o.v > -3 ? -2 : 0) : 0; a -= o.v * (.16 + .012 * sp) + Math.sign(o.v) * Math.min(.1, sp); o.v += a * dt; o.rev = k.brake && o.v < .1;
    const ask = k.left - k.right; o.st = ease(o.st, ask, 3.2, dt); o.w = ease(o.w, o.st * Math.min(1, sp / 3.5) * (1.05 - .45 * pl) * Math.sign(o.v || 1), 2.6, dt); o.yaw += o.w * dt; o.rpm = ease(o.rpm || 0, .15 + .7 * o.ped + .1 * pl, 4, dt);
    const n = Math.max(1, Math.ceil(sp * dt / .25)); for (let i = 0; i < n; i++) { const px = o.x, pz = o.z; o.x -= Math.sin(o.yaw) * o.v * dt / n; o.z -= Math.cos(o.yaw) * o.v * dt / n; W.solve(o, o.shape, (q) => { const into = o.v * (-Math.sin(o.yaw) * q.nx - Math.cos(o.yaw) * q.nz); if (into < 0) { if (-into > 1.5) { this.bang = Math.min(1, -into / 9); } o.v *= -into > 1 ? -.18 : .5; } }); if (o.shape.some(([f]) => W.base(o.x - Math.sin(o.yaw) * f, o.z - Math.cos(o.yaw) * f) > -2.95)) { o.x = px; o.z = pz; if (Math.abs(o.v) > 2) this.bang = .4; o.v *= -.15; this.aground = true; } }
    this.edge(o); o.acc = ease(o.acc || 0, (o.v - v0) / dt, 4, dt);
    if (sp > 5 && Math.random() < dt * sp * 2.2) { const q = Math.random() < .5 ? -1 : 1, f = 1.6 - Math.random() * 2.5; this.fx?.spray(o.x - Math.sin(o.yaw) * f + Math.cos(o.yaw) * q * 1.2, wave(o.x, o.z) + .1, o.z - Math.cos(o.yaw) * f - Math.sin(o.yaw) * q * 1.2, 1, sp * .16, .3); }
  }
  edge(o) { const m = 260, x = Math.max(WORLD.x0 - m, Math.min(WORLD.x1 + m, o.x)), z = Math.max(-WORLD.y1 - m, Math.min(-WORLD.y0 + m, o.z)); if (x !== o.x || z !== o.z) { o.x = x; o.z = z; this.limit = true; } }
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
    const o = this.me, W = this.world, up = keys.pedal - keys.brake, soft = (v) => { const a = Math.max(0, Math.abs(v) - .10) / .90; return Math.sign(v) * a * (.45 + .55 * a); }; o.rpm = Math.min(1, o.rpm + dt * (.05 + .95 * o.rpm * (1.12 - o.rpm))); const lift = o.rpm > .82; if (!lift && up > 0) this.warm = true;      // the rotor starts slowly, then gathers speed
    if (!lift) o.vy = 0; o.hold = up ? (o.hold || 0) + dt : 0;
    // the longer Up or Down is held the faster it goes; near the ground it sinks gently
    const room = this.alt ?? 0, vy = !lift || !up ? 0 : up > 0 ? 7 + 11 * Math.min(1, o.hold / 3) : -Math.min(6 + 10 * Math.min(1, o.hold / 3), 2.2 + room * .55); o.vy = ease(o.vy, vy, 2.2, dt); if (o.vy > 0) o.vy = Math.min(o.vy, Math.max(0, (CEIL - o.y) * .5)); if (o.y > CEIL - 1 && up > 0) this.high = true;
    const air = !o.ground, sx = air ? soft(stick.x) : 0, sy = air ? -soft(stick.y) : 0, fast = Math.hypot(o.vx, o.vz); o.w = ease(o.w, -sx * (1.25 - .45 * Math.min(1, fast / 40)), 3, dt); if (air) o.yaw += o.w * dt; o.pt = ease(o.pt, -sy * .34, 1.8, dt); o.rl = ease(o.rl, o.w * (.10 + .32 * Math.min(1, fast / 25)), 2, dt);
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), side = o.vx * c - o.vz * s; let f = -(o.vx * s + o.vz * c); const want = sy > 0 ? sy * 46 : sy * 18; f += (want - f) * (1 - Math.exp(-dt * (sy ? .7 : 1.0))); const sd = side * Math.exp(-dt * 1.4); if (air) { o.vx = -s * f + c * sd; o.vz = -c * f - s * sd; } else { o.vx *= Math.exp(-dt * 6); o.vz *= Math.exp(-dt * 6); f *= .8; } o.v = f;
    const n = Math.max(1, Math.ceil(Math.hypot(o.vx, o.vz) * dt / .5)); if (air) for (let i = 0; i < n; i++) { o.x += o.vx * dt / n; o.z += o.vz * dt / n; this.clear(o, o.y, .5 + 7 * dt / n); }
    // what is under the skids: the ground, a roof, or the flat top of anything else that is big enough
    let g = -1e9; for (const [a, b] of [[1.2, .9], [1.2, -.9], [-1.2, .9], [-1.2, -.9], [0, 0]]) g = Math.max(g, W.height(o.x - s * a + c * b, o.z - c * a - s * b, o.y)); if (g < -2.35) g = -2.2; if (o.vy > 0 && W.lid(o.x, o.z, o.y + 1, o.y + 3.6)) o.vy = 0; let y = o.y + o.vy * dt;
    if (o.vy < 0 && y > g) { const T = this.touch(o, y); for (const q of T) if (q.hull && q.s.kind === 'wall' && q.top <= o.y + .5 && (q.s.gear ? o.jam > 5 : q.g < -1.2)) g = Math.max(g, q.top); const q = y > g && T.find((k) => k.s.kind !== 'person' && k.top < o.y + 3.6 + .4); if (q && q.g < -.3) { y = o.y; o.vy = 0; const p = Math.min(5 * dt, .05 - q.g), k = q.s; let a = q.nx, b = q.nz; if (k.gear) { a = o.x - (k.x ?? (k.x0 + k.x1) / 2); b = o.z - (k.z ?? (k.z0 + k.z1) / 2); const l = Math.hypot(a, b); if (l < .3) { a = c; b = -s; } else { a /= l; b /= l; } } o.x += a * p; o.z += b * p; o.jam = (o.jam || 0) + dt; } } if (o.vy > .5 || Math.hypot(o.vx, o.vz) > 3) o.jam = 0;      // coming down onto an edge: it slips off sideways first. Caught between two small things (a tank and a pump house) for a second, the rotor gives way so it can always land
    o.y = y; if (o.y <= g) { if (!o.ground && o.vy < -.2) o.m3.land(-o.vy); if (o.vy < -4.5) this.bang = .5; o.y = g; o.vy = Math.max(0, o.vy); if (g >= -2.1) { if (fast > 6) o.vx *= .9, o.vz *= .9; o.ground = up <= 0 || !lift; } } else if (o.y > g + .05) o.ground = false; if (up > 0 && lift) o.ground = false; this.edge(o); this.alt = o.y - g;
    if (this.alt < 9 && o.rpm > .5 && Math.random() < dt * 22 * (1 - this.alt / 9)) { const a = Math.random() * 6.28, r = 3 + Math.random() * 3; if (g < -2.1) this.fx?.spray(o.x + Math.sin(a) * r, -2.3, o.z + Math.cos(a) * r, 2, 2.4, 1); else this.fx?.add({ x: o.x + Math.sin(a) * r, y: g + .2, z: o.z + Math.cos(a) * r, vx: Math.sin(a) * 6, vy: .8, vz: Math.cos(a) * 6, life: 1.1, s0: .5, s1: 2.2, c: [.45, .42, .36], a: .16 }); }
  }
  // what the eye sees of the flying: nose down to gather speed, nose up to lose it, a lean into the turn, small movements in the hover, wheels in and out
  sway(o, dt, alt, air, up) {
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), f = -(o.vx * s + o.vz * c), a = dt ? (f - (o.f0 ?? f)) / dt : 0; o.f0 = f; o.t = (o.t || 0) + dt; o.ac = ease(o.ac || 0, Math.max(-14, Math.min(14, a)), 2.2, dt); const h = air ? 1 - .75 * Math.min(1, Math.abs(f) / 25) : 0, t = o.t, k = air ? 1 : 0;
    o.vp = ease(o.vp, o.pt * .55 - o.ac * .011 * k + h * (.014 * Math.sin(t * 1.13) + .009 * Math.sin(t * 2.3 + 1)) + (up > 0 && air ? .025 : 0), 3, dt); o.vr = ease(o.vr, o.rl + h * (.016 * Math.sin(t * .93 + 2) + .008 * Math.sin(t * 1.9)), 3, dt); o.tq = ease(o.tq, o.rpm * (.30 + (air ? .22 : 0) + .24 * Math.max(0, up) - .12 * Math.max(0, -up) + .12 * Math.min(1, Math.abs(f) / 46)), 2, dt);
    o.fold = !air || alt < 5 || alt < 15 && up < 0 ? 0 : alt > 7 ? 1 : o.fold || 0; o.gear += Math.max(-dt / 1.7, Math.min(dt / 1.5, 1 - o.fold - o.gear));
  }
  pose(o, dt = 0, d = 0) {
    if (o.k === 'heli') { if (o !== this.me && o.rpm > 0) { o.rpm = Math.max(0, o.rpm - dt * .16); const g = this.world.height(o.x, o.z, o.y); if (o.y > g + .02) o.y = Math.max(g, o.y - dt * 4); o.pt = ease(o.pt, 0, 2, dt); o.rl = ease(o.rl, 0, 2, dt); } const me = o === this.me, air = me && !o.ground; this.sway(o, dt, air ? this.alt : 0, air, me ? keys.pedal - keys.brake : 0); o.m3.pose(o, dt, d, me && this.inside); o.mesh.updateMatrixWorld(true); return; }
    const s = Math.sin(o.yaw), c = Math.cos(o.yaw), f = 2.3, h0 = wave(o.x - s * f, o.z - c * f), h1 = wave(o.x + s * f, o.z + c * f), h2 = wave(o.x + c * 1.1, o.z - s * 1.1), h3 = wave(o.x - c * 1.1, o.z + s * 1.1), sp = Math.abs(o.v), k = dt ? 1 - Math.exp(-dt * 5) : 1; const y = (h0 + h1) / 2 + .02 + Math.min(.22, sp * .014), pt = Math.atan((h0 - h1) / 2 / f) * (1 - .4 * Math.min(1, sp / 14)) + Math.min(.11, sp * .008) + (o.acc || 0) * .010, rl = Math.atan((h2 - h3) / 2.2) * .5 + o.w * Math.min(1, sp / 10) * .34; o.wy = (o.wy ?? y) + (y - (o.wy ?? y)) * k; o.pt += (pt - o.pt) * k; o.rl += (rl - o.rl) * k; M.compose(V.set(o.x, o.wy, o.z), Q.setFromEuler(E.set(o.pt, o.yaw, o.rl, 'YXZ')), ONE); o.mesh.matrix.copy(M); o.mesh.matrixWorld.copy(M); o.mesh.matrixWorldNeedsUpdate = false;
  }
  update(dt, cam, harbour) {
    this.dt = dt; if (!this.me) this.inside = false;
    const o = this.me; if (o) { if (o.k === 'boat') this.sail(dt); else this.hover(dt); } for (const q of this.list) { const d = Math.hypot(q.x - cam.position.x, q.z - cam.position.z); q.mesh.visible = d < 900; if (d < 900) this.pose(q, dt, d); } harbour.mine = o && o.k === 'boat' ? { x: o.x, z: o.z, yaw: o.yaw, v: Math.abs(o.v) } : null;
    if (o && o.k === 'heli') this.crew(o, dt); if (o && o.k === 'boat') { const h = this.hero, w = this.wheel; M2.makeTranslation(SEAT[0], FL, SEAT[1]).premultiply(o.mesh.matrixWorld); M2.decompose(V, Q, S_); h.place(V, Q.multiply(HALF)); const t = o.w * .5, H = (s) => [s * .17 * Math.cos(t), .50 + s * .17 * Math.sin(t), .52]; h.solve(sitTargets(h, { seat: .32, knee: .50, lean: .02, hands: { L: H(1), R: H(-1) }, curl: 1.1, look: 0 })); h.apply(dt); M2.compose(V.set(SEAT[0], FL + .52, SEAT[1] - .62), Q.setFromEuler(E.set(-.45, 0, 0)), ONE).premultiply(o.mesh.matrixWorld); w.visible = true; M2.decompose(w.position, w.quaternion, w.scale); w.children[0].rotation.z = o.w * 1.4; w.children[1].rotation.z = o.w * .5; }
  }
  // seen from the seat: the player's own arms and legs, without the head the eye sits in
  beheaded(on) { const h = this.hero, k = on ? .001 : 1; if (h.b.head.scale.x !== k) { h.b.head.scale.setScalar(k); h.hair.visible = !on; } h.mesh.visible = true; }
  // the player in the right-hand seat, a hand on the stick and one on the lever; the screens
  crew(o, dt) {
    const h = this.hero; M2.makeTranslation(PILOT[0], PILOT[1], PILOT[2]).premultiply(o.m3.up.matrixWorld); M2.decompose(V, Q, S_); h.place(V, Q.multiply(HALF)); const up = keys.pedal - keys.brake; o.lv = ease(o.lv || 0, up, 4, dt); h.solve(sitTargets(h, { seat: .32, knee: .52, lean: .0, hands: { L: [.27, .34 + .03 * o.lv, .20], R: [0 - o.rl * .10, .56, .30 - o.pt * .10] }, curl: 1.15, look: Math.max(-.5, Math.min(.5, o.w * .35)) })); h.apply(dt);
    if ((this.scrT = (this.scrT || 0) - dt) < 0) { this.scrT = this.inside ? .1 : .6; this.helis.draw(o, this.alt || 0, this.mapCv ||= document.getElementById('map')); } o.m3.p.screen.children[0].material = o.rpm > .12 ? this.helis.scr : this.helis.off;
  }
  // after dark: lamps on every machine, and the searchlight of the one that is flying. The police lamp comes first
  lights(glow, time, night, look, cam) {
    const o = this.me, b = this.police, on = !!(b && b.mesh.visible && !b.go), mine = o && o.k === 'heli' && !o.ground && o.y > 4; shared.uHp.value.w = 0; if (o && o.k === 'heli' || o?.m3) o.m3.aim(look.x * .8, Math.max(-1.2, -.52 + look.y), mine && night > .25 && !(on && b.near < 200) ? 1 : 0, this.dt); if (night < .02) return;
    for (const q of this.list) if (q.k === 'heli' && q.mesh.visible && q.rpm > .05) q.m3.lights(glow, q, time); if (on || b?.mesh.visible) { b.m3.lights(glow, b, time); } if (on && b.near < 260) b.m3.shine(night); else if (o?.m3?.lamp > .02) o.m3.shine(night);
  }
  // the police machine is flown by law.js; here it only gets its looks. s: the place it lights up
  bird(h, dt, s, cam) { h.rpm = 1; h.gear = 0; h.v = Math.hypot(h.vx, h.vz); const a = Math.hypot(s[0] - h.x, s[1] - h.z); h.vp = -(h.vx * -Math.sin(h.yaw) + h.vz * -Math.cos(h.yaw)) * .008; h.vr = ease(h.vr, 0, 2, dt); h.m3.aim(0, -Math.atan2(h.y, Math.max(a, 1)) - h.vp, h.go ? 0 : 1, dt); h.m3.pose(h, dt, Math.hypot(h.x - cam.position.x, h.y - cam.position.y, h.z - cam.position.z), false); h.mesh.updateMatrixWorld(true); }
  // the loudest helicopter for the ear at cam: how fast it turns, how loud, how hard it works, heard from inside
  hear(cam) { let b = { k: 0, g: 0, q: 0, in: 0 }; for (const o of this.police?.mesh.visible ? [...this.list, this.police] : this.list) { if (o.k !== 'heli' || !(o.rpm > .01)) continue; const d = Math.hypot(o.x - cam.position.x, o.y - cam.position.y, o.z - cam.position.z), g = o === this.me ? 1 : Math.max(0, 1 - d / 260) ** 2 * 1.1; if (g > b.g) b = { k: o.rpm, g: Math.min(1, g), q: o.tq || .5, in: o === this.me && this.inside ? 1 : 0 }; } return b; }
  camera(cam, inside, look, dt, fov) {
    const o = this.me, boat = o.k === 'boat'; if (boat) { this.hero.ghost(inside); this.hero.mesh.visible = !inside; this.wheel.children[1].visible = inside; } else { this.inside = inside; this.beheaded(inside); }
    if (inside) { if (boat) V.set(SEAT[0], FL + 1.20, SEAT[1] - .02).applyMatrix4(o.mesh.matrixWorld); else V.set(PILOT[0], 1.60, PILOT[2] - .06).applyMatrix4(o.m3.up.matrixWorld); cam.position.copy(V); if (boat) cam.rotation.set(-.10 + look.y + o.pt * .7, o.yaw + look.x + o.w * .12, o.rl * .7, 'YXZ'); else { Q.setFromEuler(E.set(o.vp, o.yaw, o.vr, 'YXZ')); cam.quaternion.setFromEuler(E.set(-.20 + look.y, look.x + o.w * .08, 0, 'YXZ')).premultiply(Q); } cam.fov = fov + (boat ? 8 : 14); return; }
    o.cy += wrap(o.yaw - o.cy) * (1 - Math.exp(-dt * 2.4)); const sp = Math.min(1, Math.abs(o.v) / 40); chase(cam, this.world, o.x, boat ? o.wy + 1.5 : o.y + 2.4, o.z, o.cy + look.x, Math.max(-.12, (boat ? .20 : .16) - look.y), boat ? 7.2 + sp * 2 : 12.5 + sp * 3, o, .3); cam.fov = fov + 4 + sp * 8;
  }
}
const S_ = new THREE.Vector3();
