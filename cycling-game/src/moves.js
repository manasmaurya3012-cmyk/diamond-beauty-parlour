// Motion capture for the player on foot: real recordings of a person standing, walking, running and jumping (assets/moves.json, see tools/mocap.py),
// blended by speed. Afterwards every foot that carries weight is pinned to its spot on the pavement and the leg is bent to reach it, so feet never slide.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, wrap = (a) => a - Math.round(a / 6.283185307) * 6.283185307;
const Y = V(0, 1, 0), Z = V(0, 0, 1), X = V(1, 0, 0), qa = Q(), qb = Q(), qc = Q(), va = V(), vb = V(), vc = V(), vd = V(), GAIT = ['slow', 'walk', 'brisk', 'jog', 'run'];
const heading = (q) => { va.set(0, 0, 1).applyQuaternion(q); return Math.atan2(va.x, va.z); };
export class Moves {
  constructor(hero, data) {
    this.h = hero; this.c = {}; this.idx = data.bones.map((n) => hero.I[n]); const nb = this.nb = data.bones.length;
    for (const k in data.clips) { const c = data.clips[k], b = atob(c.q), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); this.c[k] = { ...c, q: Float32Array.from(new Int16Array(u.buffer), (x) => x / 32767), hip: Float32Array.from(c.hip.flat(), (x) => x / 1e4), hz: data.hz }; }
    this.ph = 0; this.t = 0; this.jump = null; this.side = 1; this.lean = this.pitch = this.drop = 0; this.sh = V(); this.f = {}; for (const s of ['L', 'R']) this.f[s] = { on: false, heel: true, at: V(), yaw: 0, off: V(), yo: 0, y: 0, tw: 1, step: 0, w: V(), up: 0 }; this.still = 0;
  }
  // adds clip k at frame f to the pose with weight w, given the total weight so far
  add(p, k, f, w) {
    if (w <= 1e-4) return; const c = this.c[k], n = c.n, wrapd = c.dur && c.take === undefined, i = Math.floor(f), t = f - i, a = wrapd ? ((i % n) + n) % n : clamp(i, 0, n - 1), b = wrapd ? (a + 1) % n : Math.min(n - 1, a + 1), r = this.sum = (this.sum || 0) + w, m = w / r, H = c.hip, q = c.q, nb = this.nb;
    va.set(mix(H[a * 3], H[b * 3], t), mix(H[a * 3 + 1], H[b * 3 + 1], t), mix(H[a * 3 + 2], H[b * 3 + 2], t)); if (m > .9999) p.hip.copy(va); else p.hip.lerp(va, m);
    for (let j = 0; j < nb; j++) { const o = (a * nb + j) * 4, e = (b * nb + j) * 4; qa.set(q[o], q[o + 1], q[o + 2], q[o + 3]); qb.set(q[e], q[e + 1], q[e + 2], q[e + 3]); const s = qa.dot(qb) < 0 ? -1 : 1; qa.set(mix(qa.x, qb.x * s, t), mix(qa.y, qb.y * s, t), mix(qa.z, qb.z * s, t), mix(qa.w, qb.w * s, t)).normalize(); const g = p.g[this.idx[j]]; if (m > .9999) g.copy(qa); else g.slerp(qa, m); }
  }
  leap(v) { const run = v > 1.5, c = this.c[run ? 'leap' : 'jump']; this.jump = { k: run ? 'leap' : 'jump', f: c.take - (run ? 4 : 9), w: 0, s: 'wind', v }; return run ? .11 : .20; }      // seconds until the feet leave the ground
  // v: speed along the facing, o: { air: null | seconds so far / total, turn: rad/s, acc: m/s2, look: rad }
  pose(dt, v, o = {}) {
    const h = this.h, p = h.p, C = this.c, J = this.jump; this.t += dt; this.sum = 0; v = Math.max(0, v);
    // stride: two neighbouring recordings by speed, the standing one below a slow walk
    const v0 = C.slow.v * .92, id = this.id = 1 - sm(0, 1, v / v0); let i = 0; while (i < GAIT.length - 2 && v > C[GAIT[i + 1]].v) i++; const A = C[GAIT[i]], B = C[GAIT[i + 1]], w = clamp((v - A.v) / (B.v - A.v)), dur = mix(A.dur, B.dur, w), vn = mix(A.v, B.v, w);
    if (id > .97) { if (!this.rest) { this.rest = true; } } else if (this.rest) { this.rest = false; this.ph = this.side > 0 ? .06 : .56; this.side = -this.side; }
    if (!this.rest) this.ph = (this.ph + dt / dur * (v < v0 ? mix(.75, 1, v / v0) : clamp(v / vn, .8, 1.3))) % 1;
    this.add(p, 'idle', this.t * 30, id); this.add(p, GAIT[i], this.ph * A.n, (1 - id) * (1 - w)); this.add(p, GAIT[i + 1], this.ph * B.n, (1 - id) * w);
    const con = (c, s, f) => c.con[s][((Math.round(f) % c.n) + c.n) % c.n]; for (const s of ['L', 'R']) this.f[s].con = id > .55 ? 1 : (con(A, s, this.ph * A.n) * (1 - w) + con(B, s, this.ph * B.n) * w) > .5 ? 1 : 0; this.stand = id > .55;
    if (J) {
      const c = C[J.k], run = J.k === 'leap'; if (J.s === 'wind') { J.f = Math.min(c.take, J.f + dt * 30 * (run ? 1.2 : 1.5)); J.w = Math.min(1, J.w + dt / .10); if (o.air !== null && o.air !== undefined) J.s = 'air'; }
      if (J.s === 'air') { J.w = Math.min(1, J.w + dt / .10); if (o.air === null) { J.s = 'land'; J.f = c.land; if (v > 1) this.ph = run ? .02 : .5; } else J.f = mix(c.take, c.land, clamp(o.air)); }
      if (J.s === 'land') { J.f += dt * 30 * 1.15; const T = v > 1 ? .20 : .62; J.w -= dt / T; if (J.w <= 0 || J.f >= c.n - 1) { if (J.w > .02) J.f = c.n - 1; } }
      if (J.w > 0) { this.sum = 1 - sm(0, 1, J.w); if (this.sum < 1e-3) this.sum = 0; this.add(p, J.k, J.f, sm(0, 1, J.w)); if (J.w > .5) { const n = clamp(Math.round(J.f), 0, c.n - 1); for (const s of ['L', 'R']) this.f[s].con = J.s === 'air' ? 0 : c.con[s][n]; this.stand = false; } } else this.jump = null;
    } this.air = J?.s === 'air';
    // lean into bends and into a change of speed, eyes towards where the player is going
    const k = 1 - Math.exp(-dt * 7); this.lean += (clamp(-(o.turn || 0) * v * .075, -.24, .24) - this.lean) * k; this.pitch += (clamp((o.acc || 0) * .022, -.09, .10) - this.pitch) * k; this.lk = (this.lk || 0) + ((o.look || 0) - (this.lk || 0)) * k;
    qc.setFromAxisAngle(Z, this.lean).multiply(qa.setFromAxisAngle(X, this.pitch)); for (const j of this.idx) p.g[j].premultiply(qc); p.hip.applyQuaternion(qc); const I = h.I; p.g[I.neck].premultiply(qa.setFromAxisAngle(Y, this.lk * .45)); p.g[I.head].premultiply(qa.setFromAxisAngle(Y, this.lk)); p.g[I.chest].premultiply(qa.setFromAxisAngle(Y, this.lk * .15));
    qb.copy(qc).invert(); p.g[I.head].premultiply(qa.identity().slerp(qb, .6)); const run = sm(1.9, 3, v); for (const s of ['L', 'R']) h.hand(p, s, .50 + .40 * run);
  }
  reset() { for (const s of ['L', 'R']) Object.assign(this.f[s], { on: false, yo: 0, y: 0, step: 0, up: 0 }), this.f[s].off.set(0, 0, 0); this.drop = 0; this.sh.set(0, 0, 0); this.jump = null; }
  // pins feet. (x, z, yaw): where the figure stands in the world, k: its scale, vel: world velocity, om: turning speed
  plant(dt, x, z, yaw, k, vx = 0, vz = 0, om = 0) {
    const h = this.h, p = h.p, I = h.I, c = Math.cos(yaw), n = Math.sin(yaw), W = (v) => v.set(x + k * (v.x * c + v.z * n), v.y * k, z + k * (-v.x * n + v.z * c)), U = (v) => { const a = (v.x - x) / k, b = (v.z - z) / k; return v.set(a * c - b * n, v.y / k, a * n + b * c); };
    this.still = this.stand && Math.hypot(vx, vz) < .12 && Math.abs(om) < .3 ? this.still + dt : 0; const both = this.f.L.step || this.f.R.step; let want = null, worst = 0;
    for (const s of ['L', 'R']) {
      const F = this.f[s], L = h.L[s], q = p.g[I['foot' + s]]; F.a = h.at(p, 'foot' + s, F.a || V()); F.hy = heading(q); const heel = vb.set(0, -L.ank, -.045).applyQuaternion(q).y, ball = vc.set(0, -L.ank, L.ball).applyQuaternion(q).y, lo = Math.min(heel, ball) + F.a.y; F.raw = W((F.r ||= V()).copy(F.a)); F.wy = F.hy + yaw; F.lo = lo; { const o = F.pr ||= V(), sp = Math.hypot(vx, vz), d = Math.hypot(F.raw.x - o.x, F.raw.z - o.z) / Math.max(dt, .004); if (!F.con && lo < .028 && !this.air && sp > .3 && d < sp * (F.on ? .85 : .55)) F.con = 1; (F.dr ||= V()).copy(F.raw).sub(o); if (F.dr.length() > .6) F.dr.set(0, 0, 0); o.copy(F.raw); }
      if (F.on && !F.con) F.on = false;
      if (F.con && !F.step && !F.on && (lo < .04 || this.stand && lo < .06)) { F.on = true; F.heel = heel < ball; F.ly = F.wy + F.yo; this.tip(F, L, q, k); F.at.copy(F.raw).add(F.off).add(F.o); }
      if (F.on) {
        const he = heel < ball - (F.heel ? -.012 : .012); if (he !== F.heel) { F.yo = wrap(F.ly - F.wy); this.tip(F, L, q, k); const was = va.copy(F.at).sub(F.o).clone(); F.heel = he; this.tip(F, L, q, k); F.at.copy(was).add(F.o); }
        F.yo = wrap(F.ly - F.wy); this.tip(F, L, q, k); F.off.copy(F.at).sub(F.o).sub(F.raw); F.off.y = 0; const d = F.off.length(), lim = this.stand ? .45 : .34; if (d > lim) F.on = false; const ym = this.stand ? 1.15 : .8; if (Math.abs(F.yo) > ym) { F.yo = Math.sign(F.yo) * ym; F.ly = F.wy + F.yo; }
        if (this.stand) { const e = d / .10 + Math.abs(F.yo) / .55 + (this.still > .25 ? (d > .025 || Math.abs(F.yo) > .12 ? 1 : 0) : 0); if (e > 1 && e > worst) { worst = e; want = s; } }
      } else if (!F.step) { const r = Math.exp(-dt * (this.stand ? 9 : 12) * (this.air ? 1 : clamp((Math.max(0, F.lo) + F.y) / .03, .1, 1))); F.off.multiplyScalar(r); F.yo *= r; if (!this.air) { const low = 1 - clamp((Math.max(0, F.lo) + F.y) / .022); F.off.addScaledVector(F.dr, -low); F.off.y = 0; if (F.off.length() > .4) F.off.setLength(.4); } }
      if (F.step) { const T = .30, t0 = 1 - F.step / T; F.step = Math.max(0, F.step - dt); const t1 = 1 - F.step / T, e = 1 - (1 - sm(0, 1, t1)) / Math.max(1e-4, 1 - sm(0, 1, t0)), lead = .16 * F.step / T; F.off.x += (vx * lead - F.off.x) * e; F.off.z += (vz * lead - F.off.z) * e; F.yo += (clamp(om * .10, -.5, .5) - F.yo) * e; F.up = Math.sin(Math.PI * t1) * .055 * clamp(.35 + F.big, .35, 1.2); if (!F.step || !this.stand) { F.step = 0; F.up = 0; } }
    }
    if (want && !both && this.stand) { const F = this.f[want]; F.step = .30; F.on = false; F.big = F.off.length() * 3 + Math.abs(F.yo); }
    // weight stays between the feet while they catch up
    const ka = 1 - Math.exp(-dt * 10); va.copy(this.f.L.off).add(this.f.R.off).multiplyScalar(this.stand ? .5 : .12); if (va.length() > .16) va.setLength(.16); this.sh.lerp(va, ka); vb.set(x + this.sh.x, 0, z + this.sh.z); U(vb); p.hip.x += vb.x; p.hip.z += vb.z;
    let drop = 0; for (const s of ['L', 'R']) {
      const F = this.f[s], L = h.L[s], q = p.g[I['foot' + s]]; va.copy(F.raw).add(F.off); U(va); const lift = F.on ? -F.lo : this.air ? 0 : Math.max(0, .022 - F.lo); F.y += (lift - F.y) * (1 - Math.exp(-dt * 25)); F.t = (F.tt ||= V()).set(va.x, F.a.y + F.y + F.up / k, va.z); if (F.lo + F.y < 0) F.t.y -= F.lo + F.y;
      if (F.con || F.step) { h.at(p, 'thigh' + s, vb); const dx = F.t.x - vb.x, dz = F.t.z - vb.z, R = (L.t + L.c) * .992, r2 = R * R - dx * dx - dz * dz; drop = Math.max(drop, vb.y - F.t.y - Math.sqrt(Math.max(.2, r2))); }
    }
    this.drop += (drop - this.drop) * (1 - Math.exp(-dt * (drop > this.drop ? 40 : 9))); p.hip.y -= this.drop;
    for (const s of ['L', 'R']) this.reach(p, s, this.f[s], dt);
  }
  tip(F, L, q, k) { (F.o ||= V()).set(0, -L.ank, F.heel ? -.045 : L.ball).applyQuaternion(q).applyAxisAngle(Y, F.wy - F.hy + F.yo).multiplyScalar(k); F.o.y = 0; }        // from ankle to the point that carries the weight, in the world
  reach(p, s, F, dt) {       // two-bone reach that keeps the recording's own knee direction and twist
    const h = this.h, L = h.L[s], I = h.I, g = p.g, gt = g[I['thigh' + s]], gs = g[I['shin' + s]], gf = g[I['foot' + s]], T = L.t, C = L.c; h.at(p, 'thigh' + s, va); const t0 = vb.copy(h.J['shin' + s]).sub(h.J['thigh' + s]).applyQuaternion(gt).normalize(), c0 = vc.copy(h.J['foot' + s]).sub(h.J['shin' + s]).applyQuaternion(gs).normalize();
    const d0 = t0.clone().multiplyScalar(T).addScaledVector(c0, C).normalize(), kn = t0.clone().addScaledVector(d0, -t0.dot(d0)); vd.set(Math.sin(F.hy), 0, Math.cos(F.hy)); kn.addScaledVector(vd, .02); const d = F.t.clone().sub(va); let l = d.length(); d.divideScalar(l); l = clamp(l, .2, (T + C) * .9985); kn.applyAxisAngle(Y, F.yo * .5); kn.addScaledVector(d, -kn.dot(d)).normalize();
    const ca = clamp((T * T + l * l - C * C) / (2 * T * l), -1, 1), t1 = d.clone().multiplyScalar(ca).addScaledVector(kn, Math.sqrt(1 - ca * ca)), c1 = d.clone().multiplyScalar(l).addScaledVector(t1, -T).normalize(); qb.setFromAxisAngle(Y, F.yo * .35); t0.applyQuaternion(qb); c0.applyQuaternion(qb); gt.premultiply(qb).premultiply(qa.setFromUnitVectors(t0, t1)); gs.premultiply(qb).premultiply(qa.setFromUnitVectors(c0, c1));
    gf.premultiply(qa.setFromAxisAngle(Y, F.yo)); if (F.up) gf.multiply(qa.setFromAxisAngle(X, F.up * 3)); const pit = Math.asin(clamp(-va.set(0, 0, 1).applyQuaternion(gf).y, -1, 1)), tw = F.on ? 1 : .25; F.tw += (tw - F.tw) * (1 - Math.exp(-dt * 18)); g[I['toe' + s]].copy(gf).multiply(qa.setFromAxisAngle(X, -clamp(pit, 0, .85) * F.tw));      // toes stay flat while the heel comes up
  }
}
