// The player on foot: walking, running, jumping, and getting on and off the bike.
import { K, mountTargets, proneTargets, flyTargets, kneelTargets, mixTargets, sitTargets, swimTargets } from './hero.js';
import { wave } from './sea.js';
import { SEA } from './plan.js';
import { stick } from './input.js';
import { ease, wrap } from './physics.js';
import { chase } from './cars.js';
import { playCar } from './enter.js';
import * as THREE from 'three';
export const BODY = [[0, 0, .28]];
const UP = new THREE.Vector3(0, 1, 0), sm = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export class Walker {
  constructor(hero, world) { this.hero = hero; this.mesh = hero.mesh; this.world = world; this.kind = 'player'; this.r = .28; this.shape = BODY; this.seq = null; Object.assign(this, { x: 0, z: 0, yaw: 0, cy: 0, el: .10, v: 0, y: 0, h: 0, vx: 0, vz: 0, air: null, off: .38 }); this.q = new THREE.Quaternion(); this.o = new THREE.Vector3(); }
  get ph() { return this.hero.ph * Math.PI * 2; } get moving() { return this.v > .3; }
  // the height of the water here: none in the metro
  get lv() { return this.cabin || this.gy < SEA && this.metro?.dry(this.x, this.z) ? -99 : SEA; }
  put(x, z, yaw, y) { this.cabin = null; this.sat = 0; this.x = x; this.z = z; this.yaw = this.cy = yaw; this.vx = this.vz = this.v = this.h = 0; this.air = null; this.seq = null; this.off = .38; this.el = .10; this.y = this.gy = this.world.height(x, z, y); this.swim = this.gy < this.lv - 1.15 ? .01 : 0; if (this.swim) this.y = this.gy = SEA; this.w = this.av = this.wind = 0; this.hero.ghost(false); this.mesh.visible = true; this.hero.fade = 0; this.hero.m.reset(); this.pose(.001); }
  jump() { if (this.seq?.k === 'sit') { this.stand(); return; } if (this.seq || this.air !== null || this.cabin || this.wind > 0 || this.hero.m.jump?.s === 'wind' || this.fight?.busy) return; const l = this.ledge(); if (l) { this.vault(l); return; } if (this.swim) return; this.wind = this.hero.m.leap(this.v); }
  // v: speed along the facing
  pose(dt, look = 0) {
    const h = this.hero, acc = (this.v - (this.pv ?? this.v)) / Math.max(dt, .008); this.pv = this.v; h.walk(dt, this.v, { air: this.air === null ? null : 1 - (this.air + 3.25) / 6.5, turn: this.w || 0, acc, look }); h.m.plant(dt, this.x, this.z, this.yaw + Math.PI, h.mesh.scale.x, this.vx, this.vz, this.w || 0); this.fight?.over(h); this.life?.over(h);
    h.place(this.o.set(this.x, this.y + this.h, this.z), this.q.setFromAxisAngle(UP, this.yaw + Math.PI)); h.apply(dt);
  }
  // The stick says where to go and how fast. The body turns that way at a human pace and always walks the way it faces, like a real person: big changes of direction slow it down first, and from a standstill it steps round on the spot.
  update(dt, look) {
    const looked = Math.abs(look.x) + Math.abs(look.y) > 1e-4; this.hold = looked ? .9 : Math.max(0, (this.hold || 0) - dt); this.cy -= look.x; this.el = Math.max(-.55, Math.min(1.1, this.el + look.y)); look.x = look.y = 0; if (this.seq) return this.play(dt); if (this.swim) return this.stroke(dt);
    if (this.fight?.busy) { const F = this.fight; this.fp && (this.cy += wrap(this.yaw - this.cy) * Math.min(1, dt * 6)); F.move(dt); const x0 = this.x, z0 = this.z; this.move(dt); const g = Math.hypot(this.x - x0, this.z - z0) / dt; this.v = ease(this.v, F.dodge ? 0 : Math.min(1.2, g), 12, dt); this.w = 0; this.ground(dt); this.pose(dt); return; }
    const m = Math.min(1, Math.hypot(stick.x, stick.y)), dip = Math.max(0, Math.min(1, (this.lv - this.gy) / 1.1)), slow = (1 - .55 * dip) * (this.fight?.bw > .3 ? .45 : 1) * (this.tired || 1), want = slow * (m < .10 ? 0 : m < .85 ? .55 + (m - .10) * 1.5 : 1.7 + (m - .85) / .15 * 2.2), a = Math.atan2(-stick.x, -stick.y) + this.cy, air = this.air !== null; let v = this.v0 || 0, d = 0, near = 0;
    if (this.fp) {      // through the player's own eyes: face where you look, step any way
      const tx = -Math.sin(a) * want, tz = -Math.cos(a) * want, g = air ? 1 : 7; this.vx = ease(this.vx, tx, g, dt); this.vz = ease(this.vz, tz, g, dt); const w = wrap(this.cy - this.yaw); this.w = w / Math.max(dt, .01) * .5; this.yaw = this.cy; v = Math.hypot(this.vx, this.vz);
    } else {
      if (want) { d = wrap(a - this.yaw); const s = Math.abs(d), pace = v > .5 ? 1 - .72 * sm(.5, 1.9, s) : 1 - sm(.9, 1.6, s), top = (5.2 - Math.min(2.4, v * .62)) * (air ? .25 : 1), wt = Math.max(-top, Math.min(top, d * (v > 2 ? 5 : 6.5))); this.w = ease(this.w, wt, 11, dt); v += Math.max(-(5.2 * dt), Math.min((v < 1.5 ? 3.4 : 2.6) * dt, (want * pace - v) * (1 - Math.exp(-dt * 12)))) * (air ? .2 : 1); near = Math.max(-.7, Math.min(.7, d)) * .8; }
      else { this.w = ease(this.w, 0, 14, dt); if (!air) v = Math.max(0, v - Math.min(v, (1.1 + v * 3.4) * dt)); }
      this.yaw += this.w * dt; this.vx = -Math.sin(this.yaw) * v; this.vz = -Math.cos(this.yaw) * v;
      if (want && !this.hold) this.cy += Math.sin(wrap(this.yaw - this.cy)) * Math.min(1, v / 1.6) * 1.15 * dt * (Math.cos(wrap(this.yaw - this.cy)) > -.75 ? 1 : 0);      // the view drifts round behind the player by itself
    }
    if (this.wind > 0) { this.wind -= dt; if (this.wind <= 0) { this.air = 3.25; this.h = 0; this.left = true; } }
    if (this.air !== null) { this.h += this.air * dt - 4.9 * dt * dt; this.air -= 9.8 * dt; if (this.h <= 0 && this.air < 0) this.touch(); if (this.seq || this.swim) return; }
    const x0 = this.x, z0 = this.z; this.move(dt); const got = Math.min(6, Math.hypot(this.x - x0, this.z - z0) / dt); this.v0 = Math.min(v, got + .25 + (v - got) * .6); this.v = ease(this.v, Math.min(v, got), 18, dt);
    this.ground(dt); if (this.seq || this.swim) return; if (dip > .1 && this.v > .5 && Math.random() < dt * 14 * this.v) this.fx?.spray(this.x, SEA, this.z, 1, 1.2, .5); this.pose(dt, near);
  }
  floor(y) { return this.cabin ? this.y : this.world.height(this.x, this.z, y); }
  // the ground under the feet. Stepping over an edge starts a fall; water deeper than the chest starts a swim
  ground(dt) {
    const H = this.floor(this.gy + this.h); if (this.air !== null) { if (H !== this.gy) { this.h += this.gy - H; this.gy = H; if (this.h <= 0) { if (this.air < 0) this.touch(); else this.h = 0; } } }
    else if (H < this.gy - .55 && !(H < this.lv - 1.1 && this.gy < this.lv - .6)) { this.h = this.gy - H; this.gy = H; this.air = 0; this.hero.m.jump = null; }
    else this.gy = ease(this.gy, H, 14, dt); this.y = this.gy; if (this.gy < this.lv - 1.1 && this.gy + this.h < this.lv - 1.0) this.dive();
  }
  touch() { const v = -this.air; this.h = 0; this.air = null; this.landed = true; if (this.gy < this.lv - 1.1) return; if (v > 8.2) { this.hurt?.({ vy: -v }); if (v > 9.8 || this.fight?.hp <= 0) this.fall(this.x, this.z, this.yaw, this.vx, this.vz, .1, this.gy, .1); } }
  dive() { const v = -(this.air ?? 0); this.swim = .01; this.air = null; this.h = 0; this.gy = this.y = SEA; this.hero.blendFrom(.35); this.hero.m.jump = null; this.splash = Math.min(1, .25 + v / 10); this.fx?.spray(this.x, SEA, this.z, 10 + v * 2 | 0, 1.5 + v * .35, .8); this.v0 = this.v = Math.min(1, this.v); this.sk = 0; }
  // swimming: the stick works as on land, slower and with wider turns
  stroke(dt) {
    this.swim += dt; const m = Math.min(1, Math.hypot(stick.x, stick.y)), want = m < .1 ? 0 : .5 + m * 1.35, a = Math.atan2(-stick.x, -stick.y) + this.cy; let v = this.v0 || 0; if (want) { const d = wrap(a - this.yaw); this.w = ease(this.w || 0, Math.max(-2.4, Math.min(2.4, d * 3.4)), 6, dt); v += Math.max(-dt * 1.4, Math.min(dt * 1.5, want * (Math.abs(d) > 1.6 ? .3 : 1) - v)); if (!this.hold && !this.fp) this.cy += Math.sin(wrap(this.yaw - this.cy)) * .8 * dt; } else { this.w = ease(this.w || 0, 0, 4, dt); v = Math.max(0, v - dt * .9 * (.4 + v)); }
    this.yaw += this.w * dt; const x0 = this.x, z0 = this.z; this.vx = -Math.sin(this.yaw) * v; this.vz = -Math.cos(this.yaw) * v; this.y = SEA; this.move(dt); const H = this.world.height(this.x, this.z, SEA); if (H > SEA - 1.0) { if (H < SEA + .5) { this.swim = 0; this.gy = this.y = H; this.hero.blendFrom(.4); this.hero.m.reset(); this.v0 = v * .5; this.pose(dt); return; } this.x = x0; this.z = z0; }
    const got = Math.hypot(this.x - x0, this.z - z0) / dt; this.v0 = Math.min(v, got + .3); this.v = ease(this.v, got, 8, dt); this.push = want > .8 && got < want * .35 ? (this.push || 0) + dt : 0; if (this.push > .35) { const l = this.ledge(); if (l) { this.vault(l); return; } }
    this.sk = ease(this.sk || 0, want ? 1 : 0, 2.6, dt); this.sph = (this.sph || 0) + dt * (2.0 + this.v * 2.1); const hy = this.wy = ease(this.wy ?? SEA, wave(this.x, this.z), 7, dt), h = this.hero; h.place(this.o.set(this.x, hy, this.z), this.q.setFromAxisAngle(UP, this.yaw + Math.PI)); h.solve(swimTargets(h, this.sph, this.sk)); h.apply(dt); if (Math.random() < dt * (1.5 + this.v * 7)) this.fx?.spray(this.x - Math.sin(this.yaw) * (.6 - 1.4 * Math.random()), hy, this.z - Math.cos(this.yaw) * (.6 - 1.4 * Math.random()), 1, .9 + this.v * .3, .5); if (Math.floor(this.sph / Math.PI) !== this.snd) { this.snd = Math.floor(this.sph / Math.PI); this.stroked = this.v > .5; }
  }
  // something low ahead to climb over or onto: a railing, a wall, a kerb of a pier. Gives the spot behind it
  ledge() {
    if (this.cabin) return null;
    const W = this.world, s = -Math.sin(this.yaw), c = -Math.cos(this.yaw), y0 = this.swim ? SEA : this.gy, at = (d) => [this.x + s * d, this.z + c * d]; let top = null;
    if (!this.swim) { for (let d = .1; d < .85; d += .1) { const [x, z] = at(d), q = W.hit(x, z, .22, this, (o) => o.kind !== 'person'); if (q) { const o = q.s, t = o.hi !== undefined && o.lo < y0 + .9 ? o.hi : o.type === 'car' && o.m < 2.1 && Math.abs(o.v) < .5 ? y0 + 1.45 : o.h; if (t === undefined || t > y0 + 1.75) return null; top = Math.max(top ?? -99, t); } } if (top === null) return null; }
    for (let d = .5; d < (this.swim ? 3.2 : 3.0); d += .1) { const [x, z] = at(d), H = W.height(x, z, y0 + (this.swim ? 2.5 : 1.2)), wet = H < this.lv - 1.2; if (this.swim ? H < SEA + .3 : false) continue; if (W.hit(x, z, .27, { y: wet ? SEA : H }, null)) continue; if (!this.swim && d < .7) continue; if (this.swim && W.hit(x, z, .27, { y: H })) continue; return { x, z, y: wet ? SEA + 1.0 : H, top: Math.max(top ?? H, H), wet, d }; } return null;
  }
  vault(l) { const h = this.hero; h.m.jump = null; this.wind = 0; this.air = null; this.seq = { k: 'vault', b: null, l, t: 0, T: this.swim ? 1.9 : .75 + Math.min(.6, l.d * .18), x: this.x, z: this.z, y: this.swim ? this.wy ?? SEA : this.gy, wet: !!this.swim, A: h.read(), hy: h.mesh.position.y }; this.push = 0; this.vx = this.vz = 0; if (this.swim) this.splash = .3; this.swim = 0; }
  climb(dt) {
    const q = this.seq, l = q.l, h = this.hero; q.t += dt; const u = Math.min(1, q.t / q.T), up = sm(0, q.wet ? .55 : .42, u), on = q.wet ? sm(.42, .80, u) : sm(.10, .92, u), dn = sm(q.wet ? .75 : .5, 1, u), low = q.wet ? l.y : Math.max(l.top - .52, q.y + .1), y = (q.y + (low - q.y) * up) * (1 - dn) + l.y * dn; this.x = q.x + (l.x - q.x) * on; this.z = q.z + (l.z - q.z) * on; this.y = this.gy = y; const kn = kneelTargets(h), hang = swimTargets(h, 0, 0); hang.hands.L.w.set(.22 / K, (l.y - y + .08) / K, .42 / K); hang.hands.R.w.set(-.22 / K, (l.y - y + .08) / K, .42 / K);
    if (!q.B) { h.m.reset(); h.walk(.001, 0, {}); q.B = h.read(h.p); } let T; if (q.wet) { hang.hip.y += up * .55; T = u < .5 ? mixTargets(q.A, hang, sm(0, .2, u)) : mixTargets(hang, kn, sm(.5, .72, u)); if (u > .74) T = mixTargets(kn, q.B, sm(.76, 1, u)); } else { kn.hip.y += .16; kn.feet.L.a.y += .30; kn.feet.R.a.y += .22; kn.hands.L.w.set(.2 / K, .62 / K, .30 / K); kn.hands.R.w.set(-.2 / K, .62 / K, .30 / K); T = mixTargets(mixTargets(q.A, kn, sm(0, .34, u)), q.B, sm(.62, 1, u)); }
    h.place(this.o.set(this.x, y, this.z), this.q.setFromAxisAngle(UP, this.yaw + Math.PI)); h.solve(T); h.apply(dt); this.v = this.v0 = 0; if (u >= 1) { this.seq = null; h.blendFrom(.15); h.m.reset(); this.gx = this.gz = undefined; if (l.wet) { this.gy = this.world.height(this.x, this.z, SEA); this.h = l.y - this.gy; this.air = 0; } }
  }
  // sits down on s: { x, y, z, yaw, seat } where (x, y, z) is the floor below the seat and yaw the way the sitter looks. The place may move, like a train
  sit(s) { const h = this.hero; h.m.jump = null; this.wind = 0; this.air = null; this.h = 0; this.seq = { k: 'sit', b: null, s, t: 0, u: 0, up: false, from: [this.x, this.y, this.z, this.yaw], A: h.read() }; this.sat = 0; }
  stand() { const q = this.seq; if (q?.k === 'sit' && q.u >= 1) { q.up = true; q.t = 0; } }
  seated(dt) {
    const q = this.seq, s = q.s, h = this.hero, f = .46, S = Math.sin(s.yaw), C = Math.cos(s.yaw); q.t += dt; q.u = Math.max(0, Math.min(1, q.u + dt / (q.up ? -.9 : 1.25))); const u = q.u, a = sm(0, .45, u), b = sm(.40, 1, u); if (!q.B) { h.m.reset(); h.walk(.001, 0, {}); q.B = h.read(h.p); q.B.hip.z += f / K; for (const e of ['L', 'R']) { q.B.feet[e].a.z += f / K; q.B.hands[e].w.z += f / K; } }
    const T = sitTargets(h, { seat: s.seat || .45, lean: s.lean || 0, look: Math.max(-1.1, Math.min(1.1, wrap(this.cy - s.yaw))) * .8 }), st = q.up ? q.B : a < 1 ? mixTargets(q.A, q.B, a) : q.B, P = mixTargets(st, T, b); P.pitch += .55 * Math.sin(Math.PI * b); this.y = this.gy = s.y; const k = q.up ? 1 : a, bx = s.x - S * 0, bz = s.z - C * 0;
    if (k < 1) { const x0 = q.from[0] + Math.sin(q.from[3]) * 0, z0 = q.from[2]; const A = mixTargets(q.A, q.A, 0); void A; this.yaw = q.from[3] + wrap(s.yaw - q.from[3]) * k; const ox = bx + S * 0, oz = bz; this.x = x0 + (ox - S * f - x0) * k; this.z = z0 + (oz - C * f - z0) * k; h.place(this.o.set(this.x, s.y, this.z), this.q.setFromAxisAngle(UP, this.yaw + Math.PI)); h.m.reset(); h.walk(dt, k < .95 ? .7 : 0, {}); h.apply(dt); return; }
    this.x = bx - S * f * (1 - b); this.z = bz - C * f * (1 - b); this.yaw = s.yaw; h.place(this.o.set(bx, s.y, bz), this.q.setFromAxisAngle(UP, s.yaw + Math.PI)); h.solve(P); h.apply(dt); this.sat = b; if (q.up && u <= 0) { this.x = bx - S * f; this.z = bz - C * f; this.seq = null; this.sat = 0; h.blendFrom(.15); h.m.reset(); this.v = this.v0 = this.vx = this.vz = 0; this.gx = this.gz = undefined; this.stood = true; }
  }
  move(dt, skip) {
    if (this.cabin) { this.x += this.vx * dt; this.z += this.vz * dt; this.metro.inside(this); return; } const yy = this.y; if (this.air !== null) this.y = this.gy + this.h; const row = this.seq?.row, f = skip ? (s) => s !== skip && !(row && s.kind === 'player') : null, n = Math.max(1, Math.ceil(Math.hypot(this.vx, this.vz) * dt / .08)), x0 = this.x, z0 = this.z; for (let i = 0; i < n; i++) { this.x += this.vx * dt / n; this.z += this.vz * dt / n; if (!this.world.solve(this, BODY, (c) => { const q = this.vx * c.nx + this.vz * c.nz; if (q < 0) { this.vx -= q * c.nx; this.vz -= q * c.nz; if (c.s.kind === 'person') { c.s.shove?.(this, .4, c); this.met = true; } } }, this, f)) { this.x = this.gx ?? x0; this.z = this.gz ?? z0; this.vx = this.vz = 0; break; } this.gx = this.x; this.gz = this.z; } this.y = yy; this.metro?.outside(this);
  }
  // ---- on and off the bike. A point beside the bike: l metres to its left, f forward
  by(b, l, f) { const s = Math.sin(b.yaw), c = Math.cos(b.yaw); return [b.x - c * l - s * f, b.z + s * l - c * f]; }
  clear(b, sd) { return [.60, .95].every((l) => { const [x, z] = this.by(b, l * sd, .05); return !this.world.hit(x, z, .27, this, (s) => s !== b); }); }
  // in a row of parked two-wheelers: sideways between them, and in from the back wheel
  squeeze(b, sd) { return [-1.4, -.6, .05].every((f) => { const [x, z] = this.by(b, .55 * sd, f); return !this.world.hit(x, z, .2, this, (s) => s !== b && s.kind !== 'player'); }); }
  mount(b) {
    const s = Math.sin(b.yaw), c = Math.cos(b.yaw), dx = this.x - b.x, dz = this.z - b.z, l = -(dx * c - dz * s), f = -(dx * s + dz * c); let sd = l >= -.12 ? 1 : -1, row = false; if (!this.clear(b, sd)) { sd = -sd; if (!this.clear(b, sd)) { row = true; if (!this.squeeze(b, sd)) { sd = -sd; if (!this.squeeze(b, sd)) return false; } } }
    const w = []; if (row) { if (f > -1.2) w.push([f > .3 && Math.abs(l) < 2 ? Math.sign(l || sd) * .55 : l * .5, -1.45]); w.push([sd * .55, -1.4], [sd * .55, .05]); } else if (l * sd < .85) { const e = f > .1 ? Math.max(f, 1.45) : Math.min(f, -.95); if (l * sd < -.5 || Math.abs(f - .05) < 1) w.push([Math.max(-1.02, Math.min(1.02, l)), e]); w.push([sd * 1.02, e]); } w.push([sd * .98, .05], [sd * .60, .05]); this.seq = { k: 'go', b, sd, w, t: 0, row }; this.hero.m.jump = null; this.wind = 0; this.air = null; this.h = 0; return true;
  }
  dismount(b) { let sd = this.clear(b, 1) ? 1 : this.clear(b, -1) ? -1 : this.squeeze(b, 1) ? 1 : this.squeeze(b, -1) ? -1 : 0; if (!sd) return false; b.side = sd; this.seq = { k: 'stop', b, sd, t: 0 }; [this.x, this.z] = [b.x, b.z]; this.cy = b.cy ?? b.yaw; this.off = 0; this.el = .13; return true; }
  // knocked down or thrown off: flies, slides, lies a moment and gets up again
  fall(x, z, yaw, vx, vz, up = 2.6, y, h0 = .45) { const h = this.hero; h.ghost(false); h.mesh.visible = true; const from = h.shown ? h.read() : null; this.x = x; this.z = z; this.yaw = yaw; this.vx = vx; this.vz = vz; this.w = this.wind = 0; this.air = null; this.h = 0; h.m.jump = null; this.gy = this.y = this.floor(y); this.off = .2; this.el = .22; this.seq = { k: 'fall', t: 0, h: h0, vy: up, lie: 0, from, b: null }; this.gx = this.gz = undefined; this.gy0 = this.y; }
  tumble(dt) {
    const q = this.seq, h = this.hero; q.t += dt; const k = Math.min(1, q.t / .22); let T;
    if (!q.lie) { q.vy -= 9.8 * dt; q.h += q.vy * dt; if (q.h <= 0) { q.h = 0; q.lie = .001; this.landed = true; this.hurt?.(q); } }
    else { q.lie += dt; const s = Math.exp(-dt * 4.2); this.vx *= s; this.vz *= s; }
    this.move(dt); { const H = this.floor(this.gy + q.h); if (H < this.gy - .5) { q.h += this.gy - H; this.gy = H; if (q.lie) { q.lie = 0; q.vy = 0; } } else this.gy = ease(this.gy, H, 14, dt); this.y = this.gy; if (H < this.lv - 1.1 && this.gy + q.h < this.lv - .6) { this.seq = null; this.air = q.vy; this.dive(); this.done = 'up'; return; } }
    if (!q.lie) { T = flyTargets(h, 0); if (q.from) T = mixTargets(q.from, T, sm(0, 1, k)); }
    else if (q.lie < .25) T = mixTargets(flyTargets(h, 0), proneTargets(h), sm(0, .22, q.lie)); else if (q.lie < 1.25) T = proneTargets(h);
    else if (q.lie < 2.0) { this.vx = this.vz = 0; T = mixTargets(proneTargets(h), kneelTargets(h), sm(1.25, 2.0, q.lie)); const a = Math.sin(Math.PI * sm(1.25, 2.0, q.lie)); T.hip.y += a * .10; }
    else { if (!q.up) { h.m.reset(); h.walk(.001, 0, {}); q.up = h.read(h.p); } T = mixTargets(kneelTargets(h), q.up, sm(2.05, 2.75, q.lie)); }
    this.h = q.h; h.place(this.o.set(this.x, this.y + q.h, this.z), this.q.setFromAxisAngle(UP, this.yaw + Math.PI)); h.solve(T); h.apply(dt); this.v = this.v0 = 0;
    if (this.stay && q.lie > 1.2) q.lie = 1.2; if (q.lie > 2.8) { this.h = 0; h.blendFrom(.15); h.m.reset(); this.seq = null; this.done = 'up'; }
  }
  // the standing pose beside the bike, as targets in the bike's frame
  beside(b, sd, live) { const h = this.hero; if (!live) { h.m.reset(); h.walk(.001, 0, {}); } const t = h.read(live ? undefined : h.p), o = new THREE.Vector3(sd * .60, 0, .05).divideScalar(h.mesh.scale.x); t.hip.add(o); for (const s of ['L', 'R']) { t.feet[s].a.add(o); t.hands[s].w.add(o); } return t; }
  play(dt) {
    const q = this.seq, b = q.b, h = this.hero; if (q.k === 'fall') return this.tumble(dt); if (q.k === 'vault') return this.climb(dt); if (q.car) return playCar(this, dt); if (q.k === 'sit') return this.seated(dt); q.t += dt; b.camdt = dt;
    if (q.k === 'go') { if (b.down) { b.down = Math.max(0, b.down - dt * 2.2); b.idle(); }
      const [l, f] = q.w[0], [x, z] = this.by(b, l, f), dx = x - this.x, dz = z - this.z, d = Math.hypot(dx, dz), last = q.w.length === 1, sp = Math.min(1.5, .25 + d * (last ? 2.6 : 5)); this.vx = ease(this.vx, d ? dx / d * sp : 0, 12, dt); this.vz = ease(this.vz, d ? dz / d * sp : 0, 12, dt); const x0 = this.x, z0 = this.z; if (d < sp * dt * 1.2) { this.x = x; this.z = z; } else { this.move(dt, b); } this.v = ease(this.v, Math.max(0, -(Math.sin(this.yaw) * (this.x - x0) + Math.cos(this.yaw) * (this.z - z0)) / dt), 12, dt);
      const face = last || (q.w.length === 2 && d < .5) ? b.yaw : Math.atan2(-dx, -dz), w = wrap(face - this.yaw), tn = Math.max(-4 * dt, Math.min(4 * dt, w * Math.min(1, dt * 8))); this.w = tn / dt; this.yaw += tn; this.gy = this.y = ease(this.y, this.world.height(this.x, this.z, this.gy), 14, dt); this.pose(dt);
      if (last ? d < .012 && Math.abs(w) < .03 : d < .10) { if (!last) q.w.shift(); else { this.yaw = b.yaw; this.x = x; this.z = z; this.v = this.vx = this.vz = 0; this.pose(.001); this.w = 0; Object.assign(q, { k: 'on', t: 0, A: this.beside(b, q.sd, true), y: this.y }); b.footSide = b.side = q.sd; b.fd = 1; } } else if (q.t > 6) { this.seq = null; this.failed = true; }
      return;
    }
    if (q.k === 'stop') { b.update(dt); this.x = b.x; this.z = b.z; this.y = b.y; if (b.fd > .985 && b.footSide === q.sd && Math.abs(b.v) < .02) { b.v = 0; Object.assign(q, { k: 'off', t: 0, A: this.beside(b, q.sd, false) }); } else if (q.t > 2.5) b.v = 0; return; }
    if (q.k === 'on' || q.k === 'off') {
      const T = q.k === 'on' ? 1.75 : 1.55, u = Math.min(1, q.t / T), e = q.k === 'on' ? u : 1 - u; b.prop(sm(.04, .30, e)); b.st = b.ln = 0; b.root.updateMatrixWorld(true); this.o.copy(b.root.position); this.q.setFromAxisAngle(UP, b.yaw + Math.PI); { const p = this.o.clone(), r = this.q.clone(); b.seat(h); p.lerp(h.mesh.position, sm(.6, 1, e)); r.slerp(h.mesh.quaternion, sm(.6, 1, e)); h.place(p, r); }
      const B = h.bikeTargets(b, 0, 1); h.solve(mountTargets(h, q.A, B, q.sd, e, b.over)); h.apply(dt); const [x, z] = this.by(b, q.sd * .60 * (1 - sm(.1, .7, e)), .05 * (1 - e)); this.x = x; this.z = z; this.gy = this.y = b.y; this.yaw = b.yaw; this.off = .38 * (1 - sm(.1, .9, e)); this.v = 0;
      if (u >= 1) { if (q.k === 'on') { this.seq = null; this.done = 'on'; } else { h.blendFrom(.2); Object.assign(q, { k: 'away', t: 0 }); h.m.reset(); this.w = this.v = this.v0 = 0; this.done = 'off'; } } return;
    }
    // step clear of the bike before the stick takes over
    const [x, z] = this.by(b, q.sd * .98, .05), dx = x - this.x, dz = z - this.z, d = Math.hypot(dx, dz), sp = Math.min(.9, .2 + d * 4, q.t * 5); if (d < .015 || q.t > 1.5) { this.seq = null; this.vx = this.vz = 0; } else { this.vx = dx / d * sp; this.vz = dz / d * sp; this.x += dx / d * Math.min(d, sp * dt); this.z += dz / d * Math.min(d, sp * dt); } this.v = 0; this.gy = this.y = ease(this.y, this.world.height(this.x, this.z, this.gy), 14, dt); this.pose(dt);
  }
  camera(cam, inside, S) {
    this.fp = !!inside;    if (inside && this.sat > .9 && this.seq) { const s = this.seq.s; this.hero.ghost(true); cam.position.set(s.x - Math.sin(s.yaw) * .12, s.y + (s.seat || .45) + .76, s.z - Math.cos(s.yaw) * .12); cam.rotation.set(-this.el, this.cy, 0, 'YXZ'); cam.fov = S.fov + 8; return; } if (inside && this.swim && !this.seq) { this.hero.ghost(true); cam.position.set(this.x, (this.wy ?? SEA) + .30, this.z); cam.rotation.set(-this.el, this.cy, Math.sin(this.sph || 0) * .02, 'YXZ'); cam.fov = S.fov + 6; return; } if (inside && !this.seq) { this.hero.ghost(true); const k = Math.min(1, this.v / 1.4) * S.bob; cam.position.set(this.x + Math.cos(this.cy) * Math.sin(this.ph) * .014 * k, this.y + this.h + 1.64 + Math.cos(this.ph * 2) * .014 * k, this.z); cam.rotation.set(-this.el, this.cy, 0, 'YXZ'); cam.fov = S.fov + 6; return; }
    this.hero.ghost(false); this.mesh.visible = true; const cy = this.swim ? (this.wy ?? SEA) + .55 : this.y + this.h + 1.22 - .30 * (this.sat || 0); chase(cam, this.world, this.x, cy, this.z, this.cy, this.el, 3.1, this, .26, this.off); cam.fov = S.fov + 2; if (!this.swim && cam.position.distanceTo(this.o.set(this.x, this.y + 1.45 - .4 * (this.sat || 0), this.z)) < .5) this.mesh.visible = false;
  }
}
