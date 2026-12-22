// The player's body: a MakeHuman figure moved by a small solver. Walk and run use measured joint curves,
// feet are kept on the ground, and hands and feet reach their targets (grips, pedals, pavement) with two-bone IK.
// Everything in here works in the figure's own space: +z is forward, +x is the figure's left, y is up, metres / K.
import * as THREE from 'three';
import { bake } from './materials.js';
import { makeSkinned } from './peds.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), D = Math.PI / 180, X = V(1), Y = V(0, 1), Z = V(0, 0, 1);
export const K = 1.04;                                   // 1.78 m tall
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
// joint angles in degrees every 10 % of a stride, from heel strike: hip and knee bend, ankle (toes up)
const WALK = { h: [27, 23, 14, 5, -4, -10, -3, 14, 26, 30], k: [4, 15, 15, 9, 5, 11, 36, 60, 48, 16], a: [1, -5, 2, 6, 10, 4, -14, -6, 1, 3] };
const RUN = { h: [36, 30, 18, 3, -11, -8, 12, 34, 47, 45], k: [16, 36, 37, 22, 17, 46, 84, 96, 66, 28], a: [5, 16, 20, 5, -20, -18, -6, 2, 6, 7] };
const curve = (c, t) => { t = (t - Math.floor(t)) * 10; const i = t | 0, f = t - i, p = c[(i + 9) % 10], a = c[i % 10], b = c[(i + 1) % 10], n = c[(i + 2) % 10]; return a + .5 * f * (b - p + f * (2 * p - 5 * a + 4 * b - n + f * (3 * (a - b) + n - p))); };
const T1 = V(), T2 = V(), T3 = V(), T4 = V(), M = new THREE.Matrix4(), QA = Q(), QB = Q(), QC = Q();
function basis(d, h, out) { T1.copy(d).negate().normalize(); T2.copy(h).addScaledVector(T1, -h.dot(T1)).normalize(); T3.crossVectors(T2, T1); return out.setFromRotationMatrix(M.makeBasis(T2, T1, T3)); }
const euler = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
export class Pose { constructor(n) { this.g = Array.from({ length: n }, Q); this.hip = V(); } copy(p) { p.g.forEach((q, i) => this.g[i].copy(q)); this.hip.copy(p.hip); return this; } mix(p, t) { p.g.forEach((q, i) => this.g[i].slerp(q, t)); this.hip.lerp(p.hip, t); return this; } }
export class Hero {
  constructor(scene, node, hairNode, T) {
    const body = bake(new THREE.MeshStandardMaterial({ map: T.man, normalMap: T.man_n, normalScale: new THREE.Vector2(1, 1), roughnessMap: T.man_r, metalnessMap: T.man_r, roughness: 1, metalness: 1, side: THREE.DoubleSide }), 'dyn', { tint: false, key: 'man', normal: 'bakedAmb = bakedAmb*2.0 + .02;' });
    const hair = bake(new THREE.MeshStandardMaterial({ map: T.manhair, bumpMap: T.manhair, bumpScale: 3, roughness: .70, alphaTest: .42, side: THREE.DoubleSide }), 'dyn', { tint: false, key: 'manh', normal: 'normal *= faceDirection; bakedAmb = bakedAmb*2.4 + .02;' });
    for (const [m, k] of [[body, '.30 + .70*step(roughnessFactor, .72)'], [hair, '.18']]) { const f = m.onBeforeCompile; m.onBeforeCompile = (s) => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\nmaterial.specularColor *= ${k}; material.specularColorBlended *= ${k}; material.specularF90 *= min(.4, ${k});`); }; }   // cloth and hair shine far less than plastic
    const { mesh, bones } = makeSkinned(node, body); this.mesh = mesh; this.b = bones; const hn = hairNode.isMesh ? hairNode : hairNode.children.find((c) => c.isMesh);
    this.hair = new THREE.SkinnedMesh(hn.geometry, hair); this.hair.frustumCulled = false; this.hair.bind(mesh.skeleton, mesh.bindMatrix); mesh.add(this.hair); mesh.scale.setScalar(K); mesh.castShadow = mesh.receiveShadow = true; this.hair.castShadow = true; scene.add(mesh);
    this.mats = [body, hair]; this.shade = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
    const { joints, ends, rig } = node.userData; this.names = rig.map((r) => r[0]); this.par = rig.map((r) => this.names.indexOf(r[1])); const I = this.I = {}; this.names.forEach((n, i) => { I[n] = i; }); const J = this.J = {}; for (const k in joints) J[k] = V(...joints[k]); const E = this.E = {}; for (const k in ends) E[k] = V(...ends[k]);
    this.L = {}; for (const s of ['L', 'R']) {        // rest frames of the limbs
      const sx = s === 'L' ? 1 : -1, sub = (a, b) => a.clone().sub(b), u = sub(J['farm' + s], J['uarm' + s]), f = sub(J['hand' + s], J['farm' + s]), t = sub(J['shin' + s], J['thigh' + s]), c = sub(J['foot' + s], J['shin' + s]), eh = u.clone().cross(f).normalize();
      const fd = sub(J['fa' + s], J['hand' + s]), kn = sub(E['pin' + s], E['idx' + s]); kn.normalize(); const inv = (d, h) => basis(d, h, Q()).invert();
      this.L[s] = { sx, u: u.length(), f: f.length(), t: t.length(), c: c.length(), ru: inv(u, eh), rf: inv(f, eh), rt: inv(t, X), rc: inv(c, X), rh: inv(fd, kn), kn, fl: fd.length(), ank: J['foot' + s].y, ball: J['toe' + s].z - J['foot' + s].z, tip: E['toeEnd' + s].z - J['foot' + s].z + .035, th: sub(E['tt' + s], J['ta' + s]).normalize() };
    }
    this.p = new Pose(rig.length); this.p2 = new Pose(rig.length); this.old = new Pose(rig.length); this.fade = 0; this.stride = [this.span(WALK), this.span(RUN)]; this.t = 0; this.ph = 0; this.crouch = 0; this.cv = 0; this.a = 0;
    this.stand = J.hips.y;
  }
  span(c) { const L = this.L.L, x = (t) => { const h = curve(c.h, t) * D, k = curve(c.k, t) * D; return L.t * Math.sin(h) + L.c * Math.sin(h - k); }; return (x(.08) - x(.48)) / .40 * K; }     // ground covered in one stride
  see(on) { this.mesh.visible = on; } ghost(on) { this.mesh.material = on ? this.shade : this.mats[0]; this.hair.material = on ? this.shade : this.mats[1]; this.hair.castShadow = !on; }
  // ---- body parts
  torso(p, hip, pitch, yaw, roll, neck = 0, look = 0) {   // pitch: total forward lean, yaw: shoulders against hips
    const g = p.g, I = this.I; g[I.hips].copy(hip); g[I.spine].copy(hip).multiply(euler(pitch * .4, yaw * .4, roll * .5)); g[I.chest].copy(g[I.spine]).multiply(euler(pitch * .6, yaw * .6, roll * .5)); g[I.neck].copy(g[I.chest]).multiply(euler(neck * .4, look * .4, 0)); g[I.head].copy(g[I.neck]).multiply(euler(neck * .6, look * .6, 0)); g[I.clavL].copy(g[I.chest]).multiply(euler(0, 0, -.13)); g[I.clavR].copy(g[I.chest]).multiply(euler(0, 0, .13));   // relaxed, sloping shoulders
  }
  at(p, bone, out) {                                     // where a joint is in pose p
    const c = []; for (let i = this.I[bone]; i >= 0; i = this.par[i]) c.push(i); out.copy(p.hip); for (let k = c.length - 1; k > 0; k--) out.add(T4.copy(this.J[this.names[c[k - 1]]]).sub(this.J[this.names[c[k]]]).applyQuaternion(p.g[c[k]])); return out;
  }
  hand(p, s, curl, q) { const L = this.L[s], g = p.g, I = this.I, h = g[I['hand' + s]]; if (q) h.copy(q); const ax = L.kn, k = L.sx; g[I['fa' + s]].copy(h).multiply(QA.setFromAxisAngle(ax, k * curl * 1.05)); g[I['fb' + s]].copy(g[I['fa' + s]]).multiply(QA.setFromAxisAngle(ax, k * curl * 1.35)); g[I['fc' + s]].copy(g[I['fb' + s]]).multiply(QA.setFromAxisAngle(ax, k * curl * .9)); g[I['ta' + s]].copy(h).multiply(QA.setFromAxisAngle(ax, k * curl * .35)); g[I['tb' + s]].copy(g[I['ta' + s]]).multiply(QA.setFromAxisAngle(ax, k * curl * .55)); }
  arm(p, s, flex, abd, elbow, twist, curl, wrist = 0) {  // free arm, angles in the chest's frame
    const L = this.L[s], g = p.g, I = this.I, d = V(L.sx * Math.sin(abd), -Math.cos(abd) * Math.cos(flex), Math.sin(flex) * Math.cos(abd)).applyQuaternion(g[I.chest]), h = V(-1, 0, -L.sx * twist).applyQuaternion(g[I.chest]); h.addScaledVector(d, -h.dot(d)).normalize();
    g[I['uarm' + s]].copy(basis(d, h, QC)).multiply(L.ru); const f = d.clone().applyAxisAngle(h, elbow); g[I['farm' + s]].copy(basis(f, h, QC)).multiply(L.rf); g[I['hand' + s]].copy(g[I['farm' + s]]).multiply(euler(wrist, 0, 0)); this.hand(p, s, curl);
  }
  armTo(p, s, w, q, pole, curl) {                        // wrist to w
    const L = this.L[s], g = p.g, I = this.I, a = this.at(p, 'uarm' + s, V()), d = w.clone().sub(a), far = L.u + L.f; let l = d.length(); d.divideScalar(l); l = clamp(l, .12, far * .995);
    const h = pole.clone().cross(d).normalize(), ca = clamp((L.u * L.u + l * l - L.f * L.f) / (2 * L.u * l), -1, 1), u = d.clone().applyAxisAngle(h, -Math.acos(ca)), e = u.clone().multiplyScalar(L.u), f = d.clone().multiplyScalar(l).sub(e).normalize(); g[I['uarm' + s]].copy(basis(u, h, QC)).multiply(L.ru); g[I['farm' + s]].copy(basis(f, h, QC)).multiply(L.rf); this.hand(p, s, curl, q);
  }
  gripQ(s, f, k) { return basis(f, k, Q()).multiply(this.L[s].rh); }     // hand turned so the fingers point along f and the knuckles run along k
  foot(p, s, pitch, yaw, toe) { const g = p.g, I = this.I; g[I['foot' + s]].copy(euler(-pitch, yaw, 0)); g[I['toe' + s]].copy(euler(-(toe ?? pitch), yaw, 0)); }
  leg(p, s, hip, knee, ankle, abd, out = .06) {          // free leg; returns how far below the hips the sole reaches
    const L = this.L[s], g = p.g, I = this.I, H = V(1, 0, -L.sx * out), dir = (a) => V(L.sx * Math.sin(abd), -Math.cos(a) * Math.cos(abd), Math.sin(a)), d = dir(hip), c = dir(hip - knee); c.x *= .55; c.normalize(); g[I['thigh' + s]].copy(basis(d, H, QC)).multiply(L.rt); g[I['shin' + s]].copy(basis(c, H, QC)).multiply(L.rc);
    const f = hip - knee + ankle, toe = f < 0 ? f * .25 : f; this.foot(p, s, f, L.sx * .10, toe); T1.copy(this.J['thigh' + s]).sub(this.J.hips).applyQuaternion(g[I.hips]); return T1.y + d.y * L.t + c.y * L.c + this.sole(L, f, toe);
  }
  sole(L, f, toe) { const by = -L.ank * Math.cos(f) + L.ball * Math.sin(f); return Math.min(-L.ank * Math.cos(f) - .055 * Math.sin(f), by, by + (L.tip - L.ball) * Math.sin(toe)); }
  legTo(p, s, ank, pitch, yaw, pole, toe) {              // ankle to a point
    const L = this.L[s], g = p.g, I = this.I, a = this.at(p, 'thigh' + s, V()), d = ank.clone().sub(a); let l = d.length(); d.divideScalar(l); l = clamp(l, .15, (L.t + L.c) * .998); const h = pole.clone().cross(d).normalize(), ca = clamp((L.t * L.t + l * l - L.c * L.c) / (2 * L.t * l), -1, 1), t = d.clone().applyAxisAngle(h, -Math.acos(ca)), c = d.clone().multiplyScalar(l).addScaledVector(t, -L.t).normalize();
    g[I['thigh' + s]].copy(basis(t, h, QC)).multiply(L.rt); g[I['shin' + s]].copy(basis(c, h, QC)).multiply(L.rc); this.foot(p, s, pitch, yaw, toe);
  }
  ankleOver(s, ball, pitch, yaw) { const L = this.L[s]; return V(0, L.ank, -L.ball).applyQuaternion(euler(-pitch, yaw, 0)).add(ball); }       // ankle position that puts the ball of the foot (sole) on a point
  // ---- on foot. v: speed, dt, air: null or vertical speed, turn: lean into bends
  walk(dt, v, air, turn = 0) {
    this.t += dt; const p = this.p, I = this.I, t = this.t, a = clamp(v / 1.15), r = sm(2.0, 3.3, v), kw = mix(.82 + .18 * clamp(v / 1.5), 1, r), span = mix(this.stride[0], this.stride[1] * 1.5, r) * (.35 + .65 * a) * mix(clamp(v / 1.5, .75, 1.12), clamp(v / 4, .85, 1.15), r);
    this.ph = (this.ph + v * dt / Math.max(.45, span)) % 1; const ph = this.ph, amp = a * kw, w2 = Math.cos(4 * Math.PI * (ph - .30)), sw = Math.sin(2 * Math.PI * ph + .3), br = Math.sin(t * 1.55), idle = 1 - a;
    this.cv += ((air !== null ? .10 : this.want || 0) - this.crouch) * 210 * dt - this.cv * 21 * dt; this.crouch = clamp(this.crouch + this.cv * dt, -.05, 1); const cr = Math.max(0, this.crouch), fl = this.fl = (this.fl || 0) + ((air !== null ? 1 : 0) - (this.fl || 0)) * (1 - Math.exp(-dt * 13)), rise = air === null ? 0 : clamp(air / 3, -1, 1);
    const sway = idle * Math.sin(t * .42) * .5 + idle * .5, hip = euler(.03 * a + .10 * r + .30 * cr, -Math.sin(2 * Math.PI * ph + .5) * .085 * amp, (Math.cos(2 * Math.PI * ph - .4) * .035 * a - turn * .5) + idle * .018 * sway); p.g[I.hips].copy(hip);
    this.torso(p, hip, .02 + .06 * a + .12 * r + .55 * cr + .010 * br - .10 * fl * rise, Math.sin(2 * Math.PI * ph + .5) * (.16 + .16 * r) * amp, -idle * .02 * sway - turn * .3, -.02 - .10 * r - .55 * cr + .02 * Math.sin(t * .7), idle * (.16 * Math.sin(t * .31) + .10 * Math.sin(t * .83)) - turn * .6);
    let low = 0; for (const s of ['L', 'R']) {
      const o = ph + (s === 'L' ? 0 : .5), f = (n) => mix(curve(WALK[n], o), curve(RUN[n], o) * clamp(v / 4.2, .7, 1.1), r) * D * amp; let h = f('h') + (s === 'L' ? 3 : -1) * D * idle * (1 + sway), k = f('k') + D * idle * (s === 'L' ? 5 + 3 * sway : 2), n = f('a') + D * idle * (s === 'L' ? 2 + 2 * sway : 3);
      h += cr * 62 * D; k += cr * 108 * D; n += cr * 44 * D; const lead = s === (this.lead || 'L'); h = mix(h, (lead ? 52 : 6) * D + .15 * rise, fl); k = mix(k, (lead ? 74 : 38) * D - .2 * rise, fl); n = mix(n, -(lead ? 8 : 26) * D, fl); const y = this.leg(p, s, h, k, n, (3.0 + .9 * idle + 4 * cr) * D); low = Math.min(low, y);
      const q = Math.sin(2 * Math.PI * o + .5), lift = fl * (1.0 - .15 * rise); this.arm(p, s, (-(.36 + .24 * r) * q * amp + .06 - .06 * r) - .62 * cr + (lead ? -.55 : .95) * lift, (.17 + .02 * br * idle + .10 * r) + .45 * lift, .22 + a * (.18 - .16 * q) + r * 1.12 + .35 * cr + .75 * lift, .30 + .30 * r, .30 + .40 * r + .25 * lift, .0);
    }
    // pelvis height: whichever foot is lowest stands on the ground; running adds the flight between steps
    p.hip.set((Math.sin(2 * Math.PI * ph + .9) * .020 * a * (1 - r) + .012 * idle * sway) / K, -low + r * .045 * (.5 - .5 * w2) * clamp(v / 4) + .002 * br * idle, .0);
    if (fl > .01) p.hip.y = mix(p.hip.y, this.stand - .05, fl);
  }
  // ---- fades from whatever was shown before
  blendFrom(sec = .25) { this.old.copy(this.shown || this.p); this.fade = this.fadeT = sec; }
  apply(dt = 0) {
    let p = this.p; if (this.fade > 0) { this.fade -= dt; const k = sm(0, 1, 1 - Math.max(0, this.fade) / this.fadeT); p = this.p2.copy(this.old).mix(this.p, k); } this.shown = p; const g = p.g; this.names.forEach((n, i) => { const b = this.b[n], q = this.par[i]; if (q < 0) b.quaternion.copy(g[i]); else b.quaternion.copy(g[q]).invert().multiply(g[i]); }); this.b.hips.position.copy(p.hip);
  }
  // ---- everything about the bike is a list of targets, so getting on and off can travel between lists
  place(o, q) { this.mesh.position.copy(o); this.mesh.quaternion.copy(q); this.mesh.updateMatrixWorld(true); this.inv = this.mesh.matrixWorld.clone().invert(); }
  // reads grips and pedals off the moving bike parts
  bikeTargets(bike, ped, astride) {
    const m = this.inv, P = (o, x, y, z) => V(x, y, z).applyMatrix4(o.matrixWorld).applyMatrix4(m), out = { hands: {}, feet: {} }, st = bike.steer, a = astride;
    for (const s of ['L', 'R']) {
      const L = this.L[s], sx = L.sx, g = P(st, -sx * .318, .389, .119), g2 = P(st, -sx * .373, .386, .143), k = g2.sub(g).normalize(), f = V(0, -.42, 1).applyQuaternion(QB.setFromAxisAngle(Y, 0)); f.addScaledVector(k, -f.dot(k)).normalize(); const up = T1.crossVectors(f, k).multiplyScalar(sx).normalize().clone(); if (up.y < 0) up.negate();
      out.hands[s] = { w: g.clone().addScaledVector(up, .040).addScaledVector(f, -L.fl * .94), q: this.gripQ(s, f, k), pole: V(sx * .75, -.75, -.35).normalize(), curl: 1.12 };
      const c = P(bike.pedal[s], 0, .0125, 0), turn = Math.sin(bike.cad + (s === 'R' ? 0 : Math.PI)), pitch = (-9 - 11 * turn * ped) * D; bike.tilt[s] = pitch; out.feet[s] = { a: this.ankleOver(s, c, pitch, sx * .07), pitch, yaw: sx * .07, pole: V(sx * .16, .15, 1), toe: pitch * .6 };
    }
    const S = V(0, 1.082, .035).divideScalar(K), A = V(.030 * (bike.footSide || 1), .930, -.200).divideScalar(K); A.z = .215 / K; out.hip = V(mix(S.x, A.x, a), mix(S.y, A.y, sm(.40, 1, a)), mix(-S.z, A.z, sm(0, .72, a))); const sw = Math.sin(bike.cad) * ped; out.hip.x += sw * .010; out.pitch = mix(.24, .18, a); out.hq = [mix(.13, .09, a), 0, sw * .02 + (bike.footSide || 1) * .03 * a]; out.yaw = bike.steer.rotation.y * .25; out.neck = -mix(.26, .22, a); out.look = bike.steer.rotation.y * .8;
    if (a > 0) { const s = (bike.footSide || 1) > 0 ? 'L' : 'R', sx = this.L[s].sx, G = this.groundFoot(s, sx * .235, .135), f = out.feet[s]; const lift = Math.sin(Math.PI * a) * .05; f.a.lerp(G.a, a); f.a.x += sx * Math.sin(Math.PI * a) * .05; f.a.y += lift; f.pitch *= 1 - a; f.toe *= 1 - a; f.yaw = mix(f.yaw, sx * .16, a); }
    return out;
  }
  groundFoot(s, x, z) { return { a: V(x / K, this.L[s].ank, z / K), pitch: 0, yaw: this.L[s].sx * .16, pole: V(this.L[s].sx * .12, .1, 1), toe: 0 }; }
  solve(t) {
    const p = this.p; p.hip.copy(t.hip); this.torso(p, euler(...t.hq), t.pitch, t.yaw, t.roll || 0, t.neck, t.look);
    for (const s of ['L', 'R']) { const f = t.feet[s], h = t.hands[s]; this.legTo(p, s, f.a, f.pitch, f.yaw, f.pole, f.toe); if (h) this.armTo(p, s, h.w, h.q, h.pole, h.curl); }
  }
  // what the current pose looks like as targets
  read(p = this.shown || this.p) {
    const t = { hip: p.hip.clone(), hands: {}, feet: {} }, e = new THREE.Euler(), I = this.I, a = (q) => { e.setFromQuaternion(q, 'YXZ'); return [e.x, e.y, e.z]; }; t.hq = a(p.g[I.hips]); const c = a(QA.copy(p.g[I.hips]).invert().multiply(p.g[I.chest]).clone()), n = a(QA.copy(p.g[I.chest]).invert().multiply(p.g[I.head]).clone()); t.pitch = c[0]; t.yaw = c[1]; t.roll = c[2]; t.neck = n[0]; t.look = n[1];
    for (const s of ['L', 'R']) { const f = a(p.g[I['foot' + s]]); t.feet[s] = { a: this.at(p, 'foot' + s, V()), pitch: -f[0], yaw: f[1], pole: V(this.L[s].sx * .10, .1, 1), toe: -f[0] * .3 }; t.hands[s] = { w: this.at(p, 'hand' + s, V()), q: p.g[I['hand' + s]].clone(), pole: V(this.L[s].sx * .35, -.2, -1).normalize(), curl: .32 }; } return t;
  }
}
const lerpF = (a, b, t) => ({ a: a.a.clone().lerp(b.a, t), pitch: mix(a.pitch, b.pitch, t), yaw: mix(a.yaw, b.yaw, t), pole: a.pole.clone().lerp(b.pole, t), toe: mix(a.toe, b.toe, t) });
const lerpH = (a, b, t) => ({ w: a.w.clone().lerp(b.w, t), q: a.q.clone().slerp(b.q, t), pole: a.pole.clone().lerp(b.pole, t).normalize(), curl: mix(a.curl, b.curl, t) });
const path = (pts, t) => { let i = 0; while (i < pts.length - 2 && t > pts[i + 1][0]) i++; const [t0, a] = pts[i], [t1, b] = pts[i + 1], p = pts[i - 1] || pts[i], n = pts[i + 2] || pts[i + 1], f = clamp((t - t0) / (t1 - t0)), d = t1 - t0, m0 = b.clone().sub(p[1]).multiplyScalar(d / Math.max(.01, t1 - p[0])), m1 = n[1].clone().sub(a).multiplyScalar(d / Math.max(.01, n[0] - t0)), f2 = f * f, f3 = f2 * f; if (!i) m0.set(0, 0, 0); if (i === pts.length - 2) m1.set(0, 0, 0); return a.clone().multiplyScalar(2 * f3 - 3 * f2 + 1).addScaledVector(m0, f3 - 2 * f2 + f).addScaledVector(b, 3 * f2 - 2 * f3).addScaledVector(m1, f3 - f2); };
// u: 0 standing beside the bike (A), 1 astride it (B). sd: +1 from the bike's left side, -1 from its right
export function mountTargets(h, A, B, sd, u) {
  const near = sd > 0 ? 'L' : 'R', far = sd > 0 ? 'R' : 'L', k = 1 / K, P = (x, y, z) => V(x * sd * k, y * k, z * k), t = { hands: {}, feet: {} }, G = [.07, .16, .64, .45], up = sm(.04, .22, u), over = sm(.22, .66, u), sit = sm(.60, 1, u);
  // hips: a small lean to the bike, across, then settle
  t.hip = path([[0, A.hip], [.24, P(.50, .905, .06)], [.46, P(.28, .925, G[0])], [.70, P(.07, .925, .205)], [1, B.hip]], u);
  const la = Math.sin(Math.PI * clamp((u - .10) / .62)); t.hq = A.hq.map((v, i) => mix(v, B.hq[i], sm(.1, .8, u))); t.hq[0] += .08 * la; t.hq[2] += sd * (.14 * la) * -1; t.pitch = mix(A.pitch, B.pitch, sit) + .30 * la; t.yaw = mix(A.yaw, B.yaw, sit) - sd * .22 * Math.sin(Math.PI * clamp((u - .02) / .5)); t.roll = mix(A.roll || 0, 0, up) + sd * .12 * la; t.neck = mix(A.neck, B.neck, sit) + .05 * la; t.look = mix(A.look, B.look, up);
  // the far leg steps through over the low tube; the near foot stays down until the weight is over the bike
  const fa = A.feet[far], fb = B.feet[far], fn = lerpF(fa, fb, sm(.2, .9, u)); fn.a = path([[.16, fa.a], [.30, P(.40, .36, .10)], [.44, P(.20, G[2], G[1])], [.55, P(.0, G[2] + .03, G[1] + .02)], [.66, P(-.185, G[2] - .10, G[1] - .02)], [.90, fb.a]], u); fn.pitch += -.35 * Math.sin(Math.PI * clamp((u - .18) / .6)); fn.toe = fn.pitch; fn.pole = V(-sd * (mix(-.10, .16, over) + G[3] * Math.sin(Math.PI * clamp((u - .18) / .66))), .25, 1); t.feet[far] = fn;
  const na = A.feet[near], nb = B.feet[near], q = sm(.70, .95, u), nn = lerpF(na, nb, q); nn.a.y += Math.sin(Math.PI * q) * .05; nn.pitch -= .25 * Math.sin(Math.PI * clamp((u - .56) / .3)) + 0; nn.toe = nn.pitch * .3; t.feet[near] = nn;
  // near hand takes its grip first, the far hand follows across the bars
  const hn = lerpH(A.hands[near], B.hands[near], sm(.03, .24, u)); hn.w.y += .05 * Math.sin(Math.PI * sm(.03, .24, u)); t.hands[near] = hn; const f = sm(.40, .74, u), hf = lerpH(A.hands[far], B.hands[far], f); hf.w.copy(path([[.34, A.hands[far].w], [.50, P(.16, 1.16, .20)], [.62, P(-.12, 1.26, .30)], [.76, B.hands[far].w]], u)); t.hands[far] = hf; return t;
}
