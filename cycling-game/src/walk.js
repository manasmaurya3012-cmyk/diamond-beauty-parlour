// The player on foot: walking, running, jumping, and getting on and off the bike.
import { mountTargets } from './hero.js';
import { stick } from './input.js';
import { ease, wrap } from './physics.js';
import { chase } from './cars.js';
import * as THREE from 'three';
export const BODY = [[0, 0, .28]];
const UP = new THREE.Vector3(0, 1, 0), sm = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export class Walker {
  constructor(hero, world) { this.hero = hero; this.mesh = hero.mesh; this.world = world; this.kind = 'player'; this.r = .28; this.shape = BODY; this.seq = null; Object.assign(this, { x: 0, z: 0, yaw: 0, cy: 0, el: .10, v: 0, y: 0, h: 0, vx: 0, vz: 0, air: null, off: .38 }); this.q = new THREE.Quaternion(); this.o = new THREE.Vector3(); }
  get ph() { return this.hero.ph * Math.PI * 2; }
  put(x, z, yaw) { this.x = x; this.z = z; this.yaw = this.cy = yaw; this.vx = this.vz = this.v = this.h = 0; this.air = null; this.seq = null; this.off = .38; this.el = .10; this.y = this.gy = this.world.height(x, z); this.hero.ghost(false); this.mesh.visible = true; this.hero.fade = 0; this.pose(.001); }
  jump() { if (this.seq || this.air !== null || this.wind > 0) return; this.wind = this.v > 2 ? .05 : .12; this.hero.want = this.v > 2 ? .3 : .62; }
  pose(dt, turn = 0) { const h = this.hero; h.walk(dt, this.v, this.air, turn); h.place(this.o.set(this.x, this.y + this.h, this.z), this.q.setFromAxisAngle(UP, this.yaw + Math.PI)); h.apply(dt); }
  update(dt, look) {
    this.cy -= look.x; this.el = Math.max(-.55, Math.min(1.1, this.el + look.y)); look.x = look.y = 0; if (this.seq) return this.play(dt);
    const m = Math.min(1, Math.hypot(stick.x, stick.y)), sp = m < .08 ? 0 : m < .85 ? .5 + m * 1.4 : 1.7 + (m - .85) / .15 * 2.9, a = Math.atan2(-stick.x, -stick.y) + this.cy, tx = -Math.sin(a) * sp, tz = -Math.cos(a) * sp, grip = this.air !== null ? 1.2 : sp ? 7 : 10; this.vx = ease(this.vx, tx, grip, dt); this.vz = ease(this.vz, tz, grip, dt);
    if (this.wind > 0) { this.wind -= dt; if (this.wind <= 0) { this.air = 3.25; this.h = 0; this.hero.want = 0; this.hero.lead = this.hero.ph > .25 && this.hero.ph < .75 ? 'R' : 'L'; this.left = true; } }
    if (this.air !== null) { this.h += this.air * dt - 4.9 * dt * dt; this.air -= 9.8 * dt; if (this.h <= 0 && this.air < 0) { this.hero.want = this.v > 2 ? .25 : .5; this.rest = .11; this.h = 0; this.air = null; this.landed = true; } } else if (this.rest > 0) { this.rest -= dt; if (this.rest <= 0) this.hero.want = 0; }
    const x0 = this.x, z0 = this.z; this.move(dt); const v = Math.min(6, Math.hypot(this.x - x0, this.z - z0) / dt); this.v = ease(this.v, v, 10, dt); let turn = 0; if (sp > .1) { const w = wrap(a - this.yaw); this.yaw += w * (1 - Math.exp(-dt * 9)); turn = Math.max(-.22, Math.min(.22, w * this.v * .10)); } this.tn = ease(this.tn || 0, turn, 6, dt);
    this.gy = ease(this.gy, this.world.height(this.x, this.z), 14, dt); this.y = this.gy; this.pose(dt, this.tn);
  }
  move(dt, skip) {
    const f = skip ? (s) => s !== skip : null, n = Math.max(1, Math.ceil(Math.hypot(this.vx, this.vz) * dt / .08)), x0 = this.x, z0 = this.z; for (let i = 0; i < n; i++) { this.x += this.vx * dt / n; this.z += this.vz * dt / n; if (!this.world.solve(this, BODY, (c) => { const q = this.vx * c.nx + this.vz * c.nz; if (q < 0) { this.vx -= q * c.nx; this.vz -= q * c.nz; if (c.s.kind === 'person') { c.s.shove?.(this, .4, c); this.met = true; } } }, this, f)) { this.x = this.gx ?? x0; this.z = this.gz ?? z0; this.vx = this.vz = 0; break; } this.gx = this.x; this.gz = this.z; }
  }
  // ---- on and off the bike. A point beside the bike: l metres to its left, f forward
  by(b, l, f) { const s = Math.sin(b.yaw), c = Math.cos(b.yaw); return [b.x - c * l - s * f, b.z + s * l - c * f]; }
  clear(b, sd) { return [.60, .95].every((l) => { const [x, z] = this.by(b, l * sd, .05); return !this.world.hit(x, z, .27, this, (s) => s !== b); }); }
  mount(b) {
    const s = Math.sin(b.yaw), c = Math.cos(b.yaw), dx = this.x - b.x, dz = this.z - b.z, l = -(dx * c - dz * s), f = -(dx * s + dz * c); let sd = l >= -.12 ? 1 : -1; if (!this.clear(b, sd)) { sd = -sd; if (!this.clear(b, sd)) return false; }
    const w = []; if (l * sd < .85) { const e = f > .1 ? Math.max(f, 1.45) : Math.min(f, -.95); if (l * sd < -.5 || Math.abs(f - .05) < 1) w.push([Math.max(-1.02, Math.min(1.02, l)), e]); w.push([sd * 1.02, e]); } w.push([sd * .98, .05], [sd * .60, .05]); this.seq = { k: 'go', b, sd, w, t: 0 }; this.hero.want = 0; this.air = null; this.h = 0; return true;
  }
  dismount(b) { let sd = this.clear(b, 1) ? 1 : this.clear(b, -1) ? -1 : 0; if (!sd) return false; b.side = sd; this.seq = { k: 'stop', b, sd, t: 0 }; [this.x, this.z] = [b.x, b.z]; this.cy = b.cy ?? b.yaw; this.off = 0; this.el = .13; return true; }
  // the standing pose beside the bike, as targets in the bike's frame
  beside(b, sd, live) { const h = this.hero; if (!live) { const p = h.ph; h.crouch = h.cv = h.fl = 0; h.walk(.001, 0, null); h.ph = p; } const t = h.read(live ? undefined : h.p), o = new THREE.Vector3(sd * .60, 0, .05).divideScalar(h.mesh.scale.x); t.hip.add(o); for (const s of ['L', 'R']) { t.feet[s].a.add(o); t.hands[s].w.add(o); } return t; }
  play(dt) {
    const q = this.seq, b = q.b, h = this.hero; q.t += dt; b.camdt = dt;
    if (q.k === 'go') {
      const [l, f] = q.w[0], [x, z] = this.by(b, l, f), dx = x - this.x, dz = z - this.z, d = Math.hypot(dx, dz), last = q.w.length === 1, sp = Math.min(1.5, .25 + d * (last ? 2.6 : 5)); this.vx = ease(this.vx, d ? dx / d * sp : 0, 12, dt); this.vz = ease(this.vz, d ? dz / d * sp : 0, 12, dt); const x0 = this.x, z0 = this.z; if (d < sp * dt * 1.2) { this.x = x; this.z = z; } else { this.move(dt, b); } this.v = ease(this.v, Math.hypot(this.x - x0, this.z - z0) / dt, 10, dt);
      const face = last || (q.w.length === 2 && d < .5) ? b.yaw : Math.atan2(-dx, -dz), w = wrap(face - this.yaw); this.yaw += Math.max(-4.5 * dt, Math.min(4.5 * dt, w * Math.min(1, dt * 9))); this.gy = this.y = ease(this.y, this.world.height(this.x, this.z), 14, dt); this.pose(dt);
      if (last ? d < .012 && Math.abs(w) < .03 : d < .10) { if (!last) q.w.shift(); else { this.yaw = b.yaw; this.x = x; this.z = z; this.v = this.vx = this.vz = 0; this.pose(.001); Object.assign(q, { k: 'on', t: 0, A: this.beside(b, q.sd, true), y: this.y }); b.footSide = b.side = q.sd; b.fd = 1; } } else if (q.t > 6) { this.seq = null; this.failed = true; }
      return;
    }
    if (q.k === 'stop') { b.update(dt); this.x = b.x; this.z = b.z; this.y = b.y; if (b.fd > .985 && b.footSide === q.sd && Math.abs(b.v) < .02) { b.v = 0; Object.assign(q, { k: 'off', t: 0, A: this.beside(b, q.sd, false) }); } else if (q.t > 2.5) b.v = 0; return; }
    if (q.k === 'on' || q.k === 'off') {
      const T = q.k === 'on' ? 1.75 : 1.55, u = Math.min(1, q.t / T), e = q.k === 'on' ? u : 1 - u; b.prop(sm(.04, .30, e)); b.st = b.ln = 0; b.root.updateMatrixWorld(true); this.o.copy(b.root.position); this.q.setFromAxisAngle(UP, b.yaw + Math.PI); { const p = this.o.clone(), r = this.q.clone(); b.seat(h); p.lerp(h.mesh.position, sm(.6, 1, e)); r.slerp(h.mesh.quaternion, sm(.6, 1, e)); h.place(p, r); }
      const B = h.bikeTargets(b, 0, 1); h.solve(mountTargets(h, q.A, B, q.sd, e)); h.apply(dt); const [x, z] = this.by(b, q.sd * .60 * (1 - sm(.1, .7, e)), .05 * (1 - e)); this.x = x; this.z = z; this.gy = this.y = b.y; this.yaw = b.yaw; this.off = .38 * (1 - sm(.1, .9, e)); this.v = 0;
      if (u >= 1) { if (q.k === 'on') { this.seq = null; this.done = 'on'; } else { h.blendFrom(.2); Object.assign(q, { k: 'away', t: 0 }); this.done = 'off'; } } return;
    }
    // step clear of the bike before the stick takes over
    const [x, z] = this.by(b, q.sd * .98, .05), dx = x - this.x, dz = z - this.z, d = Math.hypot(dx, dz), sp = Math.min(.9, .2 + d * 4, q.t * 5); if (d < .015 || q.t > 1.5) { this.seq = null; this.vx = this.vz = 0; } else { this.x += dx / d * Math.min(d, sp * dt); this.z += dz / d * Math.min(d, sp * dt); } this.v = ease(this.v, d < .015 ? 0 : sp, 10, dt); this.gy = this.y = ease(this.y, this.world.height(this.x, this.z), 14, dt); this.pose(dt);
  }
  camera(cam, inside, S) {
    if (inside && !this.seq) { this.hero.ghost(true); const k = Math.min(1, this.v / 1.4) * S.bob; cam.position.set(this.x + Math.cos(this.cy) * Math.sin(this.ph) * .014 * k, this.y + this.h + 1.64 + Math.cos(this.ph * 2) * .014 * k, this.z); cam.rotation.set(-this.el, this.cy, 0, 'YXZ'); cam.fov = S.fov + 6; return; }
    this.hero.ghost(false); this.mesh.visible = true; const sx = Math.cos(this.cy) * this.off, sz = -Math.sin(this.cy) * this.off; chase(cam, this.world, this.x + sx, this.y + this.h * .55 + 1.22, this.z + sz, this.cy, this.el, 3.1, this, .22); cam.fov = S.fov + 2; if (cam.userData.boom < .9) this.mesh.visible = false;
  }
}
