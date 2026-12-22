// The player's fists and feet, guard and dodge, health, and what happens when somebody hits back. No weapons and no blood: whoever loses sits out for a while.
import * as THREE from 'three';
import { K } from './hero.js';
import { ease, wrap } from './physics.js';
import { stick } from './input.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, hump = (x) => Math.sin(Math.PI * clamp(x)), mix = (a, b, t) => a + (b - a) * t;
const HIT = { jab: { hit: .15, T: .36, d: 9 }, cross: { hit: .18, T: .44, d: 12 }, hook: { hit: .20, T: .50, d: 16 }, kick: { hit: .26, T: .62, d: 20 } }, CHAIN = ['jab', 'cross', 'hook'];
export class Fight {
  constructor(me, actors, crowds) { this.me = me; this.actors = actors; this.crowds = crowds; this.hp = this.max = 100; this.atk = null; this.next = null; this.n = 0; this.w = this.bw = 0; this.hot = 0; this.dodge = null; this.block = false; this.hit = 0; this.rest = 0; this.last = 9; this.sounds = []; }
  get busy() { return !!(this.atk || this.dodge); }
  get free() { const m = this.me; return !m.seq && m.air === null && !m.swim && !(m.wind > 0); }
  // whoever is nearest in front, or where the stick points
  aim(max = 2.1) {
    const m = this.me, a0 = stick.x || stick.y ? Math.atan2(-stick.x, -stick.y) + m.cy : m.yaw; let best = null, bs = 1e9; const see = (p, own) => { if (p.gone || p.st === 'down' || p.st === 'rise' || p.role === 'npc' && !p.foe) return; const dx = p.x - m.x, dz = p.z - m.z, d = Math.hypot(dx, dz); if (d > max || Math.abs((p.y || m.y) - m.y) > 1.2) return; const a = Math.abs(wrap(Math.atan2(-dx, -dz) - a0)); if (a > 1.5) return; const s = d + a * .7 - (p.st === 'fight' ? .8 : 0); if (s < bs) { bs = s; best = { p, own }; } };
    for (const a of this.actors.list) see(a, null); for (const c of this.crowds()) for (const p of c.list) if (p.on || p.mesh) see(p, c); return best;
  }
  strike(kind) { if (!this.free || this.me.down) return; if (this.atk && this.atk.t < this.atk.T * .72 || this.dodge) { this.next = kind; return; } const k = kind === 'kick' ? 'kick' : CHAIN[this.last < .9 ? this.n++ % 3 : (this.n = 1, 0)]; const A = HIT[k]; this.atk = { k, t: 0, ...A, s: k === 'cross' ? 'R' : k === 'kick' ? 'R' : 'L', aim: this.aim(k === 'kick' ? 2.4 : 2.1) }; this.next = null; this.last = 0; this.hot = 5; this.me.v0 = 0; this.sounds.push('swing'); }
  duck() { if (!this.free || this.dodge || this.me.down) return; const m = this.me, q = Math.hypot(stick.x, stick.y) > .2, a = q ? Math.atan2(-stick.x, -stick.y) + m.cy : m.yaw + Math.PI; this.dodge = { t: 0, x: -Math.sin(a), z: -Math.cos(a), side: Math.sin(wrap(a - m.yaw)) }; this.atk = null; this.hot = Math.max(this.hot, 3); this.sounds.push('swing'); }
  // the crowd's figure becomes a full person
  wake(b) { if (!b.own) return b.p; const o = b.own.take(b.p); return this.actors.add({ ...o, role: 'civ', hp: 40 + (o.hue * 977 % 1) * 35 }); }
  // called by the walker instead of normal walking while busy
  move(dt) {
    const m = this.me, A = this.atk, D = this.dodge; m.wind = 0; m.v0 = 0;
    if (D) { D.t += dt; const k = 5.4 * (1 - sm(.16, .40, D.t)); m.vx = D.x * k; m.vz = D.z * k; if (D.t > .42) { this.dodge = null; if (this.next) this.strike(this.next); } }
    else {
      A.t += dt; let v = 0, face = null; if (A.aim) { const p = A.aim.p; if (!p.gone || A.woke) { const q = A.woke || p, dx = q.x - m.x, dz = q.z - m.z, d = Math.hypot(dx, dz); face = Math.atan2(-dx, -dz); if (A.t < A.hit + .04) v = Math.max(0, Math.min(4.6, (d - (A.k === 'kick' ? .95 : .78)) * 14)); m.vx = dx / (d || 1) * v; m.vz = dz / (d || 1) * v; } } else { const f = A.t < A.hit ? 1.2 : 0; m.vx = -Math.sin(m.yaw) * f; m.vz = -Math.cos(m.yaw) * f; } if (face !== null) m.yaw += wrap(face - m.yaw) * Math.min(1, dt * 20);
      if (!A.done && A.t >= A.hit) { A.done = true; this.land(A); } if (A.t > A.T) { this.atk = null; if (this.next) this.strike(this.next); }
    }
  }
  land(A) {
    const m = this.me, s = Math.sin(m.yaw), c = Math.cos(m.yaw), b = A.aim && !A.aim.p.gone ? A.aim : this.aim(1.6); if (!b) return; const d = Math.hypot(b.p.x - m.x, b.p.z - m.z); if (d > (A.k === 'kick' ? 1.5 : 1.25)) return; const fresh = !!b.own, a = this.wake(b); A.woke = a; if (fresh) { a.brave = (a.hue * 531 + a.id) % 1; a.st = a.brave > .42 ? 'fight' : 'flee'; a.t = 0; }
    const r = this.actors.hurt(a, A.d, -s, -c, A.k); if (r === 'down') return; this.sounds.push(r === 'block' ? 'blocked' : A.k === 'kick' ? 'kick' : 'punch'); if (r !== 'block' && a.st !== 'down' && a.st !== 'npc') { if (a.st !== 'flee' || a.role === 'cop') a.st = a.role === 'cop' || a.brave > .42 ? 'fight' : 'flee'; a.t = 0; } this.onHit?.(a, r, fresh); this.shake = .5;
  }
  // somebody hits the player
  take(d, from, k) {
    const m = this.me; if (m.down || m.seq && m.seq.k !== 'sit') return; if (this.dodge && this.dodge.t < .34) { this.dodged = true; return; } const dx = m.x - from.x, dz = m.z - from.z, l = Math.hypot(dx, dz) || 1, front = Math.abs(wrap(Math.atan2(dx, dz) - m.yaw)) < 1.9; this.hot = 5; this.rest = 0;
    if (this.bw > .5 && front) { this.hp -= d * .10; this.sounds.push('blocked'); m.vx += dx / l; return; } this.hp -= d; this.sounds.push(k === 'kick' ? 'kick' : 'punch'); this.hit = .34; this.hs = Math.random() < .5 ? -1 : 1; this.shake = 1; this.red = 1; if (k !== 'jab') this.atk = null; if (this.hp <= 0) { this.hp = 0; this.knock(dx / l, dz / l); }
  }
  knock(dx, dz, up = 1.6) { const m = this.me; if (m.seq?.k === 'fall') return; this.atk = this.dodge = null; m.seq = null; m.fall(m.x, m.z, m.yaw, dx * 2.4, dz * 2.4, up, m.y, .35); }
  harm(d) { this.hp = Math.max(0, this.hp - d); this.rest = 0; this.red = Math.min(1, d / 15); }
  update(dt) {
    this.last += dt; this.rest += dt; this.hot = Math.max(0, this.hot - dt); this.red = Math.max(0, (this.red || 0) - dt * 1.6); this.hit = Math.max(0, this.hit - dt); if (this.rest > 7 && this.hp > 0 && this.hp < this.max) this.hp = Math.min(this.max, this.hp + dt * (this.hp < 50 ? 4 : 1.5)); const near = this.actors.list.some((a) => a.st === 'fight' && a.d < 4 || a.st === 'chase' && a.d < 3); if (near) this.hot = Math.max(this.hot, 1.5);
    this.w = ease(this.w, this.hot > 0 && this.free && this.me.v < 2.6 ? 1 : 0, 8, dt); this.bw = ease(this.bw, this.block && this.free && !this.busy ? 1 : 0, 16, dt); this.actors.crumb(this.me.x, this.me.z, this.me.y);
  }
  // laid over the walking pose: hands up, blows, ducking
  over(h) {
    const A = this.atk, D = this.dodge; if (this.w < .01 && !A && !D && !this.hit && this.bw < .01) return; const t = h.read(h.p), w = Math.max(this.w, A ? .8 : 0), b = this.bw, F = (s, x, y, z, f, k, curl, u) => { const sx = h.L[s].sx, o = t.hands[s]; if (u <= 0) return; o.w.lerp(V(sx * x / K, y / K, z / K), u); o.q.slerp(h.gripQ(s, V(f[0] * sx, f[1], f[2]).normalize(), V(k[0] * sx, k[1], k[2])), u); o.curl = mix(o.curl, curl, u); o.pole.lerp(V(sx * .45, -1, -.25).normalize(), u).normalize(); }; let sink = .045 * w + .05 * b;
    t.pitch += .10 * w + .12 * b; t.neck -= .06 * w - .10 * b; t.hq[1] -= .18 * w; t.yaw += .05 * w; F('L', .13, 1.42 - sink, .36, [-.25, .85, .5], [.2, -.4, .8], 1.25, w); F('R', .15, 1.38 - sink, .26, [-.25, .85, .5], [.2, -.4, .8], 1.25, w); if (b > .01) { F('L', .09, 1.50 - sink, .29, [-.10, 1, .12], [.9, 0, .4], 1.25, b); F('R', .09, 1.52 - sink, .27, [-.10, 1, .12], [.9, 0, .4], 1.25, b); }
    if (A) { const out = sm(A.hit * .35, A.hit, A.t) * (1 - sm(A.hit + .04, A.T, A.t)), back = hump(A.t / (A.hit * .9)) * (1 - out), m = A.s === 'L' ? -1 : 1; if (A.k === 'kick') { const up = sm(0, A.hit * .6, A.t) * (1 - sm(A.hit + .10, A.T, A.t)), f = t.feet.R; f.a.lerp(V(-.10 / K, .62 / K, .20 / K), up); f.a.lerp(V(-.03 / K, 1.02 / K, .82 / K), out); f.pitch = mix(f.pitch, 1.15, Math.max(up, out)); f.toe = f.pitch; f.pole = V(-.12, .55, 1); t.pitch -= .34 * out; t.hq[0] -= .30 * out; t.hip.z -= .05 * out; t.hq[1] += .3 * out; sink -= .03 * out; } else { t.yaw += m * (.52 * out - .30 * back); t.hq[1] += m * .26 * out; t.pitch += .10 * out; t.hip.z += .07 * out; const hook = A.k === 'hook'; F(A.s, hook ? .02 : -.02, 1.44, hook ? .52 : .70, hook ? [-.95, 0, .35] : [-.05, 0, 1], hook ? [.3, 0, .95] : [1, 0, 0], 1.35, out); if (hook) t.hands[A.s].pole.lerp(V(h.L[A.s].sx, .15, -.2).normalize(), out).normalize(); } }
    if (D) { const u = hump(D.t / .42); sink += .20 * u; t.pitch += .34 * u; t.roll -= D.side * .28 * u; t.neck -= .18 * u; } if (this.hit) { const u = hump(1 - this.hit / .34); t.pitch -= .30 * u; t.yaw += .35 * u * this.hs; t.look += .4 * u * this.hs; t.neck -= .25 * u; } t.hip.y -= sink; h.solve(t);
  }
}
