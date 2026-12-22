// Motorbikes and scooters. They share the way of getting on and off, and the rider's seat, with the bicycle.
import * as THREE from 'three';
import { Bike, SHAPE, PARKED } from './bike.js';
import { moto } from './vehicles.js';
import { Pool } from './pools.js';
import { shared } from './materials.js';
import { keys } from './input.js';
import { Spring, ease, wrap } from './physics.js';
const PAINT = [[.42, .02, .015], [.02, .06, .20], [.018, .018, .02], [.50, .20, .02], [.50, .50, .48], [.03, .16, .11]], V = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1);
const KINDS = {
  moto: { a: 7.2, top: 52, b: 9.5, g: 9.5, wb: 1.44, eye: [0, 1.47, .26], peg: [.20, .415, .22], tilt: .10, over: [-.02, -.34, 1.02, .8], saddle: { S: [0, .955, .20], A: [.05, .90, .16], pitch: .46, neck: .40, foot: [.27, -.05] } },
  scooter: { a: 3.6, top: 23, b: 7, g: 7.5, wb: 1.26, eye: [0, 1.49, .34], peg: [.115, .325, -.22], tilt: 0, over: undefined, saddle: { S: [0, .925, .34], A: [.04, .90, .24], pitch: .12, neck: .10, foot: [.25, -.02] } },
};
export class Motos {
  constructor(scene, mat, hands, world, list) {
    this.world = world; this.list = []; this.kinds = {}; for (const k in KINDS) { const g = moto(k === 'scooter'); this.kinds[k] = { ...KINDS[k], ...g, kind: k, pool: { body: new Pool(scene, g.body, mat, 16, { shadow: true, receive: true }), bars: new Pool(scene, g.bars, mat, 16, { shadow: true, receive: true }), wf: new Pool(scene, g.wf, mat, 16, { shadow: true }), wr: new Pool(scene, g.wr, mat, 16, { shadow: true }) } }; }
    const G = () => new THREE.Group(), r = this.rig = { root: G(), lean: G(), pitch: G(), body: G(), steer: G(), wf: G(), wr: G(), pedal: { L: G(), R: G() }, hands: hands.clone() }; scene.add(r.root); r.root.add(r.lean); r.lean.add(r.pitch); r.pitch.add(r.body); r.body.add(r.steer, r.wr, r.pedal.L, r.pedal.R); r.steer.add(r.wf, r.hands); r.hands.position.set(0, -.7, .55); r.hands.visible = false;
    for (const [k, x, y, yaw, c] of list) this.add(k, x, y, yaw, PAINT[c % PAINT.length]);
  }
  add(k, x, y, yaw, tint) { const m = new Moto(this, this.kinds[k], x, -y, yaw, tint); this.list.push(m); return m; }
  reach(x, z) { let b = null, d = 1.9; for (const m of this.list) { const q = Math.hypot(m.x - x, m.z - z); if (q < d && Math.abs(m.v) < 1.5) { d = q; b = m; } } return b; }
  repair(m) { m.hp = 100; m.off = false; }
  tick(x, z, dt = 0, fx, cam) { for (const m of this.also ? [...this.list, this.also] : this.list) { if (m.slide && m.sv) { const v = m.sv, s = Math.exp(-dt * 3.5); if (m.down) m.down = Math.min(1, m.down + dt * 3.5); m.x += v.x * dt; m.z += v.z * dt; this.world.solve(m, m.shape, null, m, (q) => q.type !== 'car' || !q.state); v.x *= s; v.z *= s; m.idle(); if (Math.hypot(v.x, v.z) < .1 && (!m.down || m.down >= 1)) { m.sv = null; m.slide = 0; } } if (m.hp < 45 && m.in && fx && (m.sm = (m.sm || 0) + dt * 4) > 1) { m.sm = 0; fx.smoke(m.x, m.y + .6, m.z, m.hp < 15 ? .8 : .3, .5); } }
    for (const m of this.list) { const q = m.on || Math.hypot(m.x - x, m.z - z) < 40; if (q !== !!m.in) { m.in = q; if (q) { this.world.add(m); if (!m.on) m.idle(); } else this.world.remove(m); } } }
  draw(cam, glow) {
    for (const k in this.kinds) for (const p in this.kinds[k].pool) this.kinds[k].pool[p].begin(); const dark = shared.uNight.value > .12;
    for (const m of this.list) { const d = Math.hypot(m.x - cam.position.x, m.z - cam.position.z); if (d > 130) continue; if (!m.mx || m.on || m.dirty) m.pose(); const p = m.K.pool, t = m.tint; for (const n of ['body', 'bars', 'wf', 'wr']) p[n].put(m.mx[n].elements, 0, t[0], t[1], t[2], m.brk > .2 ? 1 : 0); if (dark && m.on && !m.off) { const s = m.K.st; V.set(0, .30, -.2).applyMatrix4(m.mx.bars); glow.put(V.x, V.y, V.z, 2.2, 2.1, 1.8, .6); V.set(0, m.K.sc ? .67 : .9, m.K.sc ? .88 : .94).applyMatrix4(m.mx.body); glow.put(V.x, V.y, V.z, m.brk > .2 ? 2.4 : .9, .06, .03, .4); void s; } }
    for (const k in this.kinds) for (const p in this.kinds[k].pool) this.kinds[k].pool[p].end();
  }
}
export class Moto {
  constructor(M, K, x, z, yaw, tint) { this.M = M; this.K = K; this.world = M.world; this.kind = 'player'; this.kind2 = K.kind; this.shape = PARKED; this.tint = tint; Object.assign(this, { x, z, yaw, y: undefined, v: 0, st: 0, k: 0, ped: 0, brk: 0, w: 0, wv: 0, cad: 0, ln: 0, slope: 0, hit: 0, thud: 0, bump: 0, dive: 0, fd: 1, footSide: 1, side: 1, spin: 0, bar: .42, pr: 0, down: 0, wheelieTime: 0, bestWheelie: 0, rpm: .1, hp: 100 }); this.lean2 = new Spring(9, .8); this.turn = new Spring(9, 1); this.fork = new Spring(14, .45); this.tilt = { L: 0, R: 0 }; this.saddle = K.saddle; this.over = K.over; this.dirty = true; }
  get root() { return this.M.rig.root; } get steer() { return this.M.rig.steer; } get pedal() { return this.M.rig.pedal; } get body() { return this.M.rig.body; } get hands() { return this.M.rig.hands; }
  ride() { const s = Math.sin(this.yaw), c = Math.cos(this.yaw), W = this.world, y = this.y, a = -this.K.zf, b = -this.K.zr; return [W.height(this.x - s * a, this.z - c * a, y), W.height(this.x - s * b, this.z - c * b, y)]; }
  ride_(on) { this.on = on; this.hands.visible = false; this.fd = 1; if (!on) { this.v = this.st = this.k = this.w = this.wv = this.ped = this.brk = 0; this.turn.set(0); this.lean2.set(0); this.fork.set(0); this.idle(); } }
  idle() { const [hf, hr] = this.ride(); this.y = (hf + hr) / 2; this.slope = Math.atan2(hf - hr, this.K.wb); this.prop(this.on ? 1 : 0); this.pose(); }
  prop(e) { this.pr = e; this.shape = e < 1 ? PARKED : SHAPE; this.pose(); }
  // sets the one shared rig to this machine and reads where every part is
  pose() {
    const r = this.M.rig, K = this.K; r.root.position.set(this.x, this.y ?? 0, this.z); r.root.rotation.y = this.yaw; r.lean.rotation.z = this.down ? 1.32 * this.down : this.ln + .16 * (1 - this.pr); r.lean.position.y = .16 * this.down; r.pitch.position.z = K.zr; r.body.position.z = -K.zr; r.pitch.rotation.x = this.slope + this.w - this.dive * .02; r.steer.position.set(...K.st); r.steer.rotation.set(0, this.on ? this.bars || 0 : .38 * (1 - this.pr), 0); r.wf.position.set(0, K.r - K.st[1], K.zf - K.st[2]); r.wr.position.set(0, K.r, K.zr); r.wf.rotation.x = r.wr.rotation.x = -this.spin;
    for (const [s, q] of [['L', -1], ['R', 1]]) { r.pedal[s].position.set(q * K.peg[0], K.peg[1], K.peg[2]); } r.root.updateMatrixWorld(true); const m = this.mx ||= { body: new THREE.Matrix4(), bars: new THREE.Matrix4(), wf: new THREE.Matrix4(), wr: new THREE.Matrix4() }; m.body.copy(r.body.matrixWorld); m.bars.copy(r.steer.matrixWorld); m.wf.copy(r.wf.matrixWorld); m.wr.copy(r.wr.matrixWorld); this.dirty = false;
  }
  draw() {}
  seat(h, dt) { this.pose(); Bike.prototype.seat.call(this, h, dt); }
  behind(cam, look, dt, S) { Bike.prototype.behind.call(this, cam, look, dt, S); cam.fov += Math.min(1, Math.max(0, this.v - 9) / 34) * 9; }
  update(dt) {
    const k = keys, K = this.K, g = 9.81, sp = Math.abs(this.v), v0 = this.v, weak = .55 + .45 * Math.max(0, this.hp) / 100; this.t = (this.t || 0) + dt; this.pr = 1; this.shape = SHAPE;
    if (!k.brake) { this.fresh = sp < .3; this.held = 0; this.rev = false; } else if (sp < .1) this.held = (this.held || 0) + dt; if (k.brake && !k.pedal && sp < .1 && (this.fresh || this.held > .3)) this.rev = true; if (k.pedal) this.rev = false;
    this.ped = ease(this.ped, k.pedal ? 1 : 0, 6, dt); this.brk = ease(this.brk, k.brake && !this.rev ? 1 : 0, 9, dt); const grip = K.g * (this.slick || 1); let a = this.rev ? (this.v > -1.3 ? -2 : 0) : k.pedal ? K.a * weak * this.ped * Math.max(0, 1 - (Math.max(0, this.v) / K.top) ** 1.6) : 0; if (!k.pedal && !this.rev) a -= Math.sign(this.v) * (.7 + .02 * sp); a -= Math.sign(this.v) * .0011 * sp * sp; const b = this.brk * Math.min(K.b, grip * 1.05) * dt; let v = this.v + a * dt; v = b && Math.abs(v) <= b ? 0 : v - Math.sign(v) * b; if (!k.pedal && !this.rev && Math.abs(v) < .06) v = 0; if (v0 > 0 && v < 0 && !this.rev) v = 0; this.v = v; const acc = (v - v0) / dt;
    const ask = k.left - k.right, rate = ask ? (Math.sign(ask) !== Math.sign(this.st) && Math.abs(this.st) > .02 ? 6 : 2.6) : 4.4; this.st += Math.max(-rate * dt, Math.min(rate * dt, ask - this.st)); const most = Math.min(.52, grip * .82 / Math.max(sp, 1) ** 2); let want = this.st * (.45 + .55 * Math.abs(this.st)) * most; if (this.assist !== false && !ask && this.v > 4 && Math.abs(this.st) < .3) { const e = wrap(this.yaw - Math.round(this.yaw / (Math.PI / 2)) * Math.PI / 2); if (Math.abs(e) < .16) want -= e * Math.min(.10, 1.3 / this.v); } this.k = this.turn.to(want, dt); this.lean2.to(Math.atan(want * sp * sp / g), dt); this.ln = this.lean2.x;
    const n = Math.max(1, Math.ceil(sp * dt / .08)), rear = K.zr; let shove = 0;
    for (let i = 0; i < n; i++) {
      const h = dt / n; let rx = this.x + Math.sin(this.yaw) * rear, rz = this.z + Math.cos(this.yaw) * rear; this.yaw += this.v * this.k * h; rx -= Math.sin(this.yaw) * this.v * h; rz -= Math.cos(this.yaw) * this.v * h; this.x = rx - Math.sin(this.yaw) * rear; this.z = rz - Math.cos(this.yaw) * rear;
      const ok = this.world.solve(this, SHAPE, (c, at, p) => { const fx = -Math.sin(this.yaw), fz = -Math.cos(this.yaw), into = this.v * (fx * c.nx + fz * c.nz); if (into >= 0) return; const cos = Math.abs(fx * c.nx + fz * c.nz), side = c.nx * Math.cos(this.yaw) - c.nz * Math.sin(this.yaw); if (-into > .8) { this.thud = Math.max(this.thud, Math.min(1, -into / 9)); this.hit = Math.max(this.hit, Math.min(1, -into / 9)); this.last = c.s; c.s.shove?.(this, -into, c); } if (-into > 6 && cos > .5 && c.s.kind !== 'person') { this.crash = { v: this.v, into: -into, s: c.s, nx: c.nx, nz: c.nz, x: this.x - c.nx * .5, z: this.z - c.nz * .5 }; this.hp = Math.max(0, this.hp + into * 1.8); } this.v *= Math.max(0, 1 - cos * cos * (c.s.kind === 'person' ? .35 : 1)); if (cos > .8 && -into > 1.2 && c.s.kind !== 'person') this.v = into * Math.sign(v0 || 1) * .1; if (Math.abs(at[0]) > .3) shove += Math.sign(at[0]) * -side * Math.min(p, .06); });
      this.yaw += Math.max(-.05, Math.min(.05, shove)); shove = 0; if (this.world.free(this, SHAPE)) { this.ox = this.x; this.oz = this.z; this.oyaw = this.yaw; } else if (!ok) { if (this.ox !== undefined) { this.x = this.ox; this.z = this.oz; this.yaw = this.oyaw; } this.v = 0; break; }
    }
    const [hf, hr] = this.ride(), y = (hf + hr) / 2; if (y < this.y - .7) { this.fall = (this.fall || 0) + 9.8 * dt; this.y -= this.fall * dt; if (this.y < y) this.y = y; } else { if (this.fall > 4) { this.thud = Math.max(this.thud, Math.min(1, this.fall / 10)); this.fork.v += this.fall * .3; } this.fall = 0; this.y = ease(this.y, y, 30, dt); } this.slope = ease(this.slope, Math.atan2(hf - hr, K.wb), 26, dt); this.hf = hf;
    // front wheel up under full throttle
    const pull = k.wheelie && this.v > 3 && k.pedal && !K.sc ? 1 : 0; this.pull = ease(this.pull || 0, pull, 6, dt); if (this.w > 0 || this.pull > .1) { const gr = -g / 1.35 * Math.max(0, Math.cos(this.w) * .7 - Math.sin(this.w)), lift = this.pull * (-gr + (.55 + .05 * Math.sin(this.t * 2) - this.w) * 13 - this.wv * 5); this.wv += (gr + lift - this.brk * 9) * dt; this.w = Math.max(0, Math.min(.75, this.w + this.wv * dt)); if (this.w <= 0) { if (this.wv < -.6) { this.land = Math.min(1, -this.wv / 3); this.fork.v += this.land; } this.wv = 0; } } if (this.w > .15) { this.wheelieTime += dt; this.bestWheelie = Math.max(this.bestWheelie, this.wheelieTime); } else this.wheelieTime = 0;
    this.fork.to(Math.max(-1, Math.min(1, -acc / 7)), dt); this.dive = this.fork.x; this.hit *= Math.exp(-dt * 5); this.spin += this.v * dt / K.r; this.bars = ease(this.bars || 0, Math.max(-.45, Math.min(.45, Math.atan(this.k * K.wb) * (sp > 6 ? 1.3 : 1) + (sp < 1 ? this.st * .3 * (1 - sp) : 0))), 14, dt); const G = [0, .16, .30, .46, .64, .82, 1.01], u = sp / K.top; this.gear ||= 1; if (u > G[this.gear] * .95 && this.gear < 6) this.gear++; else if (this.gear > 1 && u < G[this.gear - 1] * .7) this.gear--; this.rpm = ease(this.rpm, .18 + .78 * Math.min(1, u / G[this.gear]) + (k.pedal ? .08 : 0), 9, dt);
    const still = sp < .5 && !k.pedal && !this.rev; this.fd = ease(this.fd, still ? 1 : 0, still ? 7 : 9, dt); this.footSide = this.side; if (this.hero) this.seat(this.hero, dt); else this.pose();
  }
  camera(cam, cfg, look) {
    this.hero?.ghost(true); this.hands.visible = true; this.cy = this.yaw; cam.fov = cfg.fov + Math.min(8, Math.max(0, this.v) * .2); const b = Math.sin((this.t || 0) * 47) * Math.min(1, Math.abs(this.v) / 30) * .002; V.set(this.K.eye[0], this.K.eye[1] + b - this.hit * .03, this.K.eye[2] - this.hit * .08 - this.dive * .02 + .16); this.M.rig.body.updateWorldMatrix(true, false); V.applyMatrix4(this.M.rig.body.matrixWorld); cam.position.copy(V); this.look = ease(this.look || 0, Math.max(-.2, Math.min(.2, this.k * 2.2 + this.st * .05)), 5, this.camdt || .016); cam.rotation.set(-.19 + (look?.y || 0) + this.slope * .5 + this.w * .5, this.yaw + this.look + (look?.x || 0), this.ln * .55, 'YXZ');
  }
}
void Q; void S; void ONE;
