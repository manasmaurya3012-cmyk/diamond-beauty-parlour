// The player's body: a MakeHuman figure moved by a small solver. Standing, walking, running and jumping come from motion
// capture (moves.js); on the bike, hands and feet reach their targets (grips, pedals, pavement) with two-bone IK.
// Everything in here works in the figure's own space: +z is forward, +x is the figure's left, y is up, metres / K.
import * as THREE from 'three';
import { bake } from './materials.js';
import { makeSkinned } from './peds.js';
import { Moves } from './moves.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), D = Math.PI / 180, X = V(1), Y = V(0, 1), Z = V(0, 0, 1);
export const K = 1.04;                                   // 1.78 m tall
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const T1 = V(), T2 = V(), T3 = V(), T4 = V(), M = new THREE.Matrix4(), QA = Q(), QB = Q(), QC = Q();
function basis(d, h, out) { T1.copy(d).negate().normalize(); T2.copy(h).addScaledVector(T1, -h.dot(T1)).normalize(); T3.crossVectors(T2, T1); return out.setFromRotationMatrix(M.makeBasis(T2, T1, T3)); }
const euler = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
export class Pose { constructor(n) { this.g = Array.from({ length: n }, Q); this.hip = V(); } copy(p) { p.g.forEach((q, i) => this.g[i].copy(q)); this.hip.copy(p.hip); return this; } mix(p, t) { p.g.forEach((q, i) => this.g[i].slerp(q, t)); this.hip.lerp(p.hip, t); return this; } }
export class Hero {
  constructor(scene, node, hairNode, T) {
    // clothes from the shop: hoodie, jeans, T-shirt and shoes lie in their own corners of the picture and can be dyed; the weave and the folds stay
    const wear = this.wear = {}; for (const k of ['hood', 'jean', 'tee', 'shoe']) wear[k] = { value: new THREE.Vector4() }; const cut = this.cut = { value: 0 };      // cut: nothing of the body nearer to the eye than this is drawn (looking out of its own eyes)
    const body = bake(new THREE.MeshStandardMaterial({ map: T.man, normalMap: T.man_n, normalScale: new THREE.Vector2(1, 1), roughnessMap: T.man_r, metalnessMap: T.man_r, roughness: 1, metalness: 1, side: THREE.DoubleSide }), 'dyn', { sky: false, tint: false, key: 'man', uniforms: { hood: wear.hood, jean: wear.jean, tee: wear.tee, shoe: wear.shoe, uCut: cut }, pars: 'uniform vec4 hood, jean, tee, shoe; uniform float uCut;', normal: 'bakedAmb = bakedAmb*2.0 + .02 + uNight*.015;',
      albedo: `if (dot(vViewPosition, vViewPosition) < uCut*uCut) discard; { vec2 q = vMapUv; float l = dot(diffuseColor.rgb, vec3(.3, .55, .15)), skin = smoothstep(.02, .06, diffuseColor.r - diffuseColor.b); float iT = step(.782, q.x)*step(q.x, .832)*step(q.y, .182), iJ = step(.565, q.x)*step(.186, q.y)*step(q.y, .455), iH = max(step(q.x, .565)*step(q.y, .565), step(.565, q.x)*step(q.y, .186))*(1. - iT), iS = step(q.x, .255)*step(.565, q.y)*(1. - iH);
        diffuseColor.rgb = mix(diffuseColor.rgb, hood.rgb*clamp(l/.0165, .45, 1.9), hood.a*iH*(1. - smoothstep(.10, .2, l))*(1. - skin)); diffuseColor.rgb = mix(diffuseColor.rgb, jean.rgb*clamp(l/.062, .35, 1.9), jean.a*iJ*(1. - skin)); diffuseColor.rgb = mix(diffuseColor.rgb, tee.rgb*clamp(l/.12, .5, 1.5), tee.a*iT*(1. - skin)); diffuseColor.rgb = mix(diffuseColor.rgb, shoe.rgb*clamp(.35 + l/.075, .4, 1.5), shoe.a*iS); }` });
    // hair: lies along its strands, so it shines in two bands across them (Kajiya-Kay); short and see-through towards the hairline; edges smoothed by the multisampling
    const hair = bake(new THREE.MeshStandardMaterial({ map: T.manhair, bumpMap: T.manhair, bumpScale: 3, roughness: .70, alphaTest: .42, alphaToCoverage: true, side: THREE.DoubleSide }), 'dyn', { sky: false, tint: false, key: 'manh2', normal: 'normal *= faceDirection; bakedAmb = bakedAmb*2.4 + .02;',
      albedo: 'float hCap = step(vMapUv.y, .5), hBrow = step(.5, vMapUv.y)*step(vMapUv.y, .625), hFade = hCap*smoothstep(.27, .435, vMapUv.y)*smoothstep(.17, .33, abs(vMapUv.x - 1.)); float hN = texture2D(uNoise, vMapUv*vec2(9., 5.)).r; diffuseColor.rgb = mix(diffuseColor.rgb*(1. + .25*(1. - hBrow)), vec3(.150, .088, .060), hFade*(.30 + .35*hN));',
      post: `if (hBrow < .5) { vec3 e1 = dFdx(vViewPosition), e2 = dFdy(vViewPosition); vec2 u1 = dFdx(vMapUv), u2 = dFdy(vMapUv); vec3 hT = (e2*u1.x - e1*u2.x)*sign(u1.x*u2.y - u1.y*u2.x); hT = normalize(hT - normal*dot(hT, normal) + 1e-6); float hS = dot(texture2D(map, vMapUv).rgb, vec3(12.));
        vec3 hL = directionalLights[0].direction, hV = geometryViewDir, hH = normalize(hL + hV), hTa = normalize(hT + normal*(.10 + .25*(hS - .5))), hTb = normalize(hT - normal*(.16 - .3*(hS - .5))); float a = dot(hTa, hH), b = dot(hTb, hH), up = clamp(inverseTransformDirection(normal, viewMatrix).y*.5 + .55, 0., 1.), nl = smoothstep(-.25, .7, dot(normal, hL)), thin = 1. - .8*hFade;
        reflectedLight.directSpecular += directionalLights[0].color*sunMask*sunTint*nl*thin*(vec3(.0055)*pow(max(0., 1. - a*a), 60.) + vec3(.0105, .0062, .0038)*pow(max(0., 1. - b*b), 14.))*(.4 + 1.2*hS); float c = dot(hT, normalize(hV + mat3(viewMatrix)*vec3(0., 1., 0.))); reflectedLight.indirectSpecular += bakedAmb*vec3(.030, .031, .035)*up*thin*pow(max(0., 1. - c*c), 8.)*(.4 + 1.2*hS); }` });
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
    this.p = new Pose(rig.length); this.p2 = new Pose(rig.length); this.old = new Pose(rig.length); this.fade = 0; this.m = new Moves(this, T.moves);
  }
  see(on) { this.mesh.visible = on; } ghost(on) { this.mesh.material = on ? this.shade : this.mats[0]; this.hair.material = on ? this.shade : this.mats[1]; this.hair.castShadow = !on; }
  // ---- body parts
  torso(p, hip, pitch, yaw, roll, neck = 0, look = 0) {   // pitch: total forward lean, yaw: shoulders against hips
    const g = p.g, I = this.I; g[I.hips].copy(hip); g[I.spine].copy(hip).multiply(euler(pitch * .4, yaw * .4, roll * .5)); g[I.chest].copy(g[I.spine]).multiply(euler(pitch * .6, yaw * .6, roll * .5)); g[I.neck].copy(g[I.chest]).multiply(euler(neck * .4, look * .4, 0)); g[I.head].copy(g[I.neck]).multiply(euler(neck * .6, look * .6, 0)); g[I.clavL].copy(g[I.chest]).multiply(euler(0, 0, -.13)); g[I.clavR].copy(g[I.chest]).multiply(euler(0, 0, .13));   // relaxed, sloping shoulders
  }
  at(p, bone, out) {                                     // where a joint is in pose p
    const c = []; for (let i = this.I[bone]; i >= 0; i = this.par[i]) c.push(i); out.copy(p.hip); for (let k = c.length - 1; k > 0; k--) out.add(T4.copy(this.J[this.names[c[k - 1]]]).sub(this.J[this.names[c[k]]]).applyQuaternion(p.g[c[k]])); return out;
  }
  hand(p, s, curl, q, th = curl) { const L = this.L[s], g = p.g, I = this.I, h = g[I['hand' + s]]; if (q) h.copy(q); const ax = L.kn, k = L.sx; g[I['fa' + s]].copy(h).multiply(QA.setFromAxisAngle(ax, k * curl * 1.05)); g[I['fb' + s]].copy(g[I['fa' + s]]).multiply(QA.setFromAxisAngle(ax, k * curl * 1.35)); g[I['fc' + s]].copy(g[I['fb' + s]]).multiply(QA.setFromAxisAngle(ax, k * curl * .9)); g[I['ta' + s]].copy(h).multiply(QA.setFromAxisAngle(ax, k * th * .35)); g[I['tb' + s]].copy(g[I['ta' + s]]).multiply(QA.setFromAxisAngle(ax, k * th * .55)); }
  arm(p, s, flex, abd, elbow, twist, curl, wrist = 0) {  // free arm, angles in the chest's frame
    const L = this.L[s], g = p.g, I = this.I, d = V(L.sx * Math.sin(abd), -Math.cos(abd) * Math.cos(flex), Math.sin(flex) * Math.cos(abd)).applyQuaternion(g[I.chest]), h = V(-1, 0, -L.sx * twist).applyQuaternion(g[I.chest]); h.addScaledVector(d, -h.dot(d)).normalize();
    g[I['uarm' + s]].copy(basis(d, h, QC)).multiply(L.ru); const f = d.clone().applyAxisAngle(h, elbow); g[I['farm' + s]].copy(basis(f, h, QC)).multiply(L.rf); g[I['hand' + s]].copy(g[I['farm' + s]]).multiply(euler(wrist, 0, 0)); this.hand(p, s, curl);
  }
  armTo(p, s, w, q, pole, curl, th) {                        // wrist to w
    const L = this.L[s], g = p.g, I = this.I, a = this.at(p, 'uarm' + s, V()), d = w.clone().sub(a), far = L.u + L.f; let l = d.length(); d.divideScalar(l); l = clamp(l, .12, far * .995);
    const h = pole.clone().cross(d).normalize(), ca = clamp((L.u * L.u + l * l - L.f * L.f) / (2 * L.u * l), -1, 1), u = d.clone().applyAxisAngle(h, -Math.acos(ca)), e = u.clone().multiplyScalar(L.u), f = d.clone().multiplyScalar(l).sub(e).normalize(); g[I['uarm' + s]].copy(basis(u, h, QC)).multiply(L.ru); g[I['farm' + s]].copy(basis(f, h, QC)).multiply(L.rf); this.hand(p, s, curl, q, th);
  }
  gripQ(s, f, k) { return basis(f, k, Q()).multiply(this.L[s].rh); }     // hand turned so the fingers point along f and the knuckles run along k
  foot(p, s, pitch, yaw, toe) { const g = p.g, I = this.I; g[I['foot' + s]].copy(euler(-pitch, yaw, 0)); g[I['toe' + s]].copy(euler(-(toe ?? pitch), yaw, 0)); }
  legTo(p, s, ank, pitch, yaw, pole, toe) {              // ankle to a point
    const L = this.L[s], g = p.g, I = this.I, a = this.at(p, 'thigh' + s, V()), d = ank.clone().sub(a); let l = d.length(); d.divideScalar(l); l = clamp(l, .15, (L.t + L.c) * .998); const h = pole.clone().cross(d).normalize(), ca = clamp((L.t * L.t + l * l - L.c * L.c) / (2 * L.t * l), -1, 1), t = d.clone().applyAxisAngle(h, -Math.acos(ca)), c = d.clone().multiplyScalar(l).addScaledVector(t, -L.t).normalize();
    g[I['thigh' + s]].copy(basis(t, h, QC)).multiply(L.rt); g[I['shin' + s]].copy(basis(c, h, QC)).multiply(L.rc); this.foot(p, s, pitch, yaw, toe);
  }
  ankleOver(s, ball, pitch, yaw) { const L = this.L[s]; return V(0, L.ank, -L.ball).applyQuaternion(euler(-pitch, yaw, 0)).add(ball); }       // ankle position that puts the ball of the foot (sole) on a point
  // ---- on foot, from motion capture
  walk(dt, v, o) { this.m.pose(dt, v, o); }
  get ph() { return this.m.ph; }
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
      const L = this.L[s], sx = L.sx, G0 = bike.grip?.[0] || [.318, .389, .119], G1 = bike.grip?.[1] || [.373, .386, .143], g = P(st, -sx * G0[0], G0[1], G0[2]), g2 = P(st, -sx * G1[0], G1[1], G1[2]), k = g2.sub(g).normalize(), f = V(0, -.42, 1).applyQuaternion(QB.setFromAxisAngle(Y, 0)); f.addScaledVector(k, -f.dot(k)).normalize(); const up = T1.crossVectors(f, k).multiplyScalar(sx).normalize().clone(); if (up.y < 0) up.negate();
      out.hands[s] = { w: g.clone().addScaledVector(up, .040).addScaledVector(f, -L.fl * .94), q: this.gripQ(s, f, k), pole: V(sx * .75, -.75, -.35).normalize(), curl: 1.12 };
      const c = P(bike.pedal[s], 0, .0125, 0), turn = Math.sin(bike.cad + (s === 'R' ? 0 : Math.PI)), pitch = bike.saddle ? 0 : (-9 - 11 * turn * ped) * D; bike.tilt[s] = pitch; out.feet[s] = { a: this.ankleOver(s, c, pitch, sx * .07), pitch, yaw: sx * .07, pole: V(sx * .16, .15, 1), toe: pitch * .6 };
    }
    const sd = bike.saddle, S = V(...(sd ? sd.S : [0, 1.082, .035])).divideScalar(K), A = V((sd ? sd.A[0] : .030) * (bike.footSide || 1), sd ? sd.A[1] : .930, 0).divideScalar(K); A.z = (sd ? -sd.A[2] : .215) / K; out.hip = V(mix(S.x, A.x, a), mix(S.y, A.y, sm(.40, 1, a)), mix(-S.z, A.z, sm(0, .72, a))); const sw = Math.sin(bike.cad) * ped; out.hip.x += sw * .010; out.pitch = mix(sd ? sd.pitch : .24, sd ? sd.pitch * .7 : .18, a); out.hq = [mix(.13, .09, a), 0, sw * .02 + (bike.footSide || 1) * .03 * a]; out.yaw = bike.steer.rotation.y * .25; out.neck = -(sd ? sd.neck : mix(.26, .22, a)); out.look = bike.steer.rotation.y * .8;
    if (a > 0) { const s = (bike.footSide || 1) > 0 ? 'L' : 'R', sx = this.L[s].sx, G = this.groundFoot(s, sx * (sd ? sd.foot[0] : .235), sd ? sd.foot[1] : .135), f = out.feet[s]; const lift = Math.sin(Math.PI * a) * .05; f.a.lerp(G.a, a); f.a.x += sx * Math.sin(Math.PI * a) * .05; f.a.y += lift; f.pitch *= 1 - a; f.toe *= 1 - a; f.yaw = mix(f.yaw, sx * .16, a); }
    return out;
  }
  groundFoot(s, x, z) { return { a: V(x / K, this.L[s].ank, z / K), pitch: 0, yaw: this.L[s].sx * .16, pole: V(this.L[s].sx * .12, .1, 1), toe: 0 }; }
  solve(t) {
    const p = this.p; p.hip.copy(t.hip); this.torso(p, euler(...t.hq), t.pitch, t.yaw, t.roll || 0, t.neck, t.look);
    for (const s of ['L', 'R']) { const f = t.feet[s], h = t.hands[s]; this.legTo(p, s, f.a, f.pitch, f.yaw, f.pole, f.toe); if (h) this.armTo(p, s, h.w, h.q, h.pole, h.curl, h.thumb); }
  }
  // what the current pose looks like as targets
  read(p = this.shown || this.p) {
    const t = { hip: p.hip.clone(), hands: {}, feet: {} }, e = new THREE.Euler(), I = this.I, a = (q) => { e.setFromQuaternion(q, 'YXZ'); return [e.x, e.y, e.z]; }; t.hq = a(p.g[I.hips]); const c = a(QA.copy(p.g[I.hips]).invert().multiply(p.g[I.chest]).clone()), n = a(QA.copy(p.g[I.chest]).invert().multiply(p.g[I.head]).clone()); t.pitch = c[0]; t.yaw = c[1]; t.roll = c[2]; t.neck = n[0]; t.look = n[1];
    for (const s of ['L', 'R']) { const f = a(p.g[I['foot' + s]]); t.feet[s] = { a: this.at(p, 'foot' + s, V()), pitch: -f[0], yaw: f[1], pole: V(this.L[s].sx * .10, .1, 1), toe: -f[0] * .3 }; t.hands[s] = { w: this.at(p, 'hand' + s, V()), q: p.g[I['hand' + s]].clone(), pole: V(this.L[s].sx * .35, -.2, -1).normalize(), curl: .32 }; } return t;
  }
}
// ---- poses without motion capture, as targets for solve()
const flat = (h, s, x, y, z, up = 0) => ({ w: V(x / K, y / K, z / K), q: h.gripQ(s, V(0, up, 1).normalize(), V(h.L[s].sx, 0, 0)), pole: V(h.L[s].sx * .8, -.2, -.6).normalize(), curl: .25 });
// seat: height of the seat. hands: { L: [x, y, z], R } to hold something, else they rest on the thighs
export function sitTargets(h, { seat = .45, knee = .44, lean = .06, hands, curl = .9, wide = .12, look = 0, neck = .02 } = {}) {
  const t = { hip: V(0, (seat + .10) / K, 0), hq: [-.14, 0, 0], pitch: .14 + lean, yaw: 0, roll: 0, neck, look, feet: {}, hands: {} };
  for (const s of ['L', 'R']) { const sx = h.L[s].sx; t.feet[s] = { a: V(sx * wide / K, h.L[s].ank, knee / K), pitch: 0, yaw: sx * .12, pole: V(sx * .14, .4, 1), toe: 0 }; t.hands[s] = hands ? { ...flat(h, s, ...hands[s], -.25), pole: V(sx * .6, -.8, -.2).normalize(), curl } : flat(h, s, sx * .13, seat + .17, .27, -.25); } return t;
}
// face down on the ground
export function proneTargets(h, y = 0) { const t = { hip: V(0, (.135 + y) / K, 0), hq: [1.50, 0, 0], pitch: .02, yaw: 0, roll: 0, neck: -.62, look: .35, feet: {}, hands: {} }; for (const s of ['L', 'R']) { const sx = h.L[s].sx; t.feet[s] = { a: V(sx * .13 / K, (.115 + y) / K, -.87 / K), pitch: -1.15, yaw: sx * .2, pole: V(sx * .3, -1, 0), toe: -1.0 }; t.hands[s] = { ...flat(h, s, sx * .34, .05 + y, s === 'L' ? .55 : .36), pole: V(sx, .25, -.2).normalize() }; } return t; }
// in the air after being thrown
export function flyTargets(h, y = 0) { const t = proneTargets(h, y); t.hq = [1.05, 0, 0]; t.pitch = -.12; t.neck = -.5; t.look = 0; for (const s of ['L', 'R']) { const sx = h.L[s].sx; t.feet[s].a.add(V(sx * .05, .22 + (s === 'L' ? .12 : 0), .14)); t.hands[s].w.add(V(sx * .03, .30, .18)); } return t; }
// on one knee, hands on the ground
export function kneelTargets(h) { const t = { hip: V(0, .50 / K, -.05 / K), hq: [.62, 0, 0], pitch: .42, yaw: 0, roll: 0, neck: -.45, look: 0, feet: {}, hands: {} }; t.feet.L = { a: V(.13 / K, h.L.L.ank, .20 / K), pitch: 0, yaw: .1, pole: V(.2, .5, 1), toe: 0 }; t.feet.R = { a: V(-.12 / K, .14 / K, -.46 / K), pitch: -.95, yaw: -.1, pole: V(-.2, -.4, 1), toe: 0 }; t.hands.L = { w: V(.14 / K, .50 / K, .33 / K), q: h.gripQ('L', V(0, -.5, .8).normalize(), V(1, 0, 0)), pole: V(.7, -.2, -.6).normalize(), curl: .4 }; t.hands.R = flat(h, 'R', -.24, .06, .42); return t; }
// in the water, lying on the surface. ph: where the arms are, u: 1 crawl, 0 treading water upright
export function swimTargets(h, ph, u) {
  const t = { hip: V(0, mix(-.66, -.16, u) / K, mix(0, -.10, u)), hq: [mix(.16, 1.36, u), 0, Math.sin(ph) * .22 * u], pitch: mix(.05, .02, u), yaw: 0, roll: Math.sin(ph) * .14 * u, neck: mix(-.1, -.78, u), look: Math.max(0, Math.sin(ph + .6)) * .75 * u, feet: {}, hands: {} };
  for (const s of ['L', 'R']) { const sx = h.L[s].sx, a = ph + (s === 'L' ? 0 : Math.PI), c = Math.cos(a), n = Math.sin(a), k = Math.sin(ph * 3 + (s === 'L' ? 0 : Math.PI)), e = ph * 1.3 + (s === 'L' ? 0 : 1.7);
    // crawl: hand reaches ahead over the water, pulls back below it. treading: hands scull, legs circle
    const w = V(sx * (.20 + .06 * n), n > 0 ? .10 + .20 * n : -.08 + .42 * n, .62 + .50 * c), q = V(sx * (.42 + .14 * Math.cos(e)), -.20 + .05 * Math.sin(e * 2), .34 + .12 * Math.sin(e)); w.lerp(q, 1 - u).divideScalar(K); t.hands[s] = { w, q: h.gripQ(s, V(0, u * (n > 0 ? -.2 : -.7 * Math.max(0, -n)), 1).normalize(), V(sx, 0, 0)), pole: V(sx * .9, mix(-.4, .5, u), -.3).normalize(), curl: .12 };
    const f = V(sx * .11, -.17 + .10 * k, -.96), g = V(sx * (.16 + .10 * Math.cos(e)), -1.40 + .10 * Math.sin(e), .12 + .16 * Math.sin(e)); f.lerp(g, 1 - u).divideScalar(K); t.feet[s] = { a: f, pitch: mix(-.5, -1.45, u), yaw: sx * .15, pole: V(sx * .25, mix(.1, -1, u), mix(1, .15, u)), toe: mix(-.5, -1.45, u) }; } return t;
}
export function mixTargets(a, b, t) { const o = { hip: a.hip.clone().lerp(b.hip, t), hq: a.hq.map((v, i) => mix(v, b.hq[i], t)), feet: {}, hands: {} }; for (const k of ['pitch', 'yaw', 'roll', 'neck', 'look']) o[k] = mix(a[k] || 0, b[k] || 0, t); for (const s of ['L', 'R']) { o.feet[s] = lerpF(a.feet[s], b.feet[s], t); if (a.hands[s] && b.hands[s]) o.hands[s] = lerpH(a.hands[s], b.hands[s], t); } return o; }
const lerpF = (a, b, t) => ({ a: a.a.clone().lerp(b.a, t), pitch: mix(a.pitch, b.pitch, t), yaw: mix(a.yaw, b.yaw, t), pole: a.pole.clone().lerp(b.pole, t), toe: mix(a.toe, b.toe, t) });
const lerpH = (a, b, t) => ({ w: a.w.clone().lerp(b.w, t), q: a.q.clone().slerp(b.q, t), pole: a.pole.clone().lerp(b.pole, t).normalize(), curl: mix(a.curl, b.curl, t) });
const path = (pts, t) => { let i = 0; while (i < pts.length - 2 && t > pts[i + 1][0]) i++; const [t0, a] = pts[i], [t1, b] = pts[i + 1], p = pts[i - 1] || pts[i], n = pts[i + 2] || pts[i + 1], f = clamp((t - t0) / (t1 - t0)), d = t1 - t0, m0 = b.clone().sub(p[1]).multiplyScalar(d / Math.max(.01, t1 - p[0])), m1 = n[1].clone().sub(a).multiplyScalar(d / Math.max(.01, n[0] - t0)), f2 = f * f, f3 = f2 * f; if (!i) m0.set(0, 0, 0); if (i === pts.length - 2) m1.set(0, 0, 0); return a.clone().multiplyScalar(2 * f3 - 3 * f2 + 1).addScaledVector(m0, f3 - 2 * f2 + f).addScaledVector(b, 3 * f2 - 2 * f3).addScaledVector(m1, f3 - f2); };
// u: 0 standing beside the bike (A), 1 astride it (B). sd: +1 from the bike's left side, -1 from its right
export function mountTargets(h, A, B, sd, u, G = [.07, .16, .64, .45]) {
  const near = sd > 0 ? 'L' : 'R', far = sd > 0 ? 'R' : 'L', k = 1 / K, P = (x, y, z) => V(x * sd * k, y * k, z * k), t = { hands: {}, feet: {} }, up = sm(.04, .22, u), over = sm(.22, .66, u), sit = sm(.60, 1, u);
  // hips: a small lean to the bike, across, then settle
  t.hip = path([[0, A.hip], [.24, P(.50, .905, .06)], [.46, P(.28, .925, G[0])], [.70, P(.07, .925, .205)], [1, B.hip]], u);
  const la = Math.sin(Math.PI * clamp((u - .10) / .62)); t.hq = A.hq.map((v, i) => mix(v, B.hq[i], sm(.1, .8, u))); t.hq[0] += .08 * la; t.hq[2] += sd * (.14 * la) * -1; t.pitch = mix(A.pitch, B.pitch, sit) + .30 * la; t.yaw = mix(A.yaw, B.yaw, sit) - sd * .22 * Math.sin(Math.PI * clamp((u - .02) / .5)); t.roll = mix(A.roll || 0, 0, up) + sd * .12 * la; t.neck = mix(A.neck, B.neck, sit) + .05 * la; t.look = mix(A.look, B.look, up);
  // the far leg steps through over the low tube; the near foot stays down until the weight is over the bike
  const fa = A.feet[far], fb = B.feet[far], fn = lerpF(fa, fb, sm(.2, .9, u)); fn.a = path([[.16, fa.a], [.30, P(.40, .36, .10)], [.44, P(.20, G[2], G[1])], [.55, P(.0, G[2] + .03, G[1] + .02)], [.66, P(-.185, G[2] - .10, G[1] - .02)], [.90, fb.a]], u); fn.pitch += -.35 * Math.sin(Math.PI * clamp((u - .18) / .6)); fn.toe = fn.pitch; fn.pole = V(-sd * (mix(-.10, .16, over) + G[3] * Math.sin(Math.PI * clamp((u - .18) / .66))), .25, 1); t.feet[far] = fn;
  const na = A.feet[near], nb = B.feet[near], q = sm(.70, .95, u), nn = lerpF(na, nb, q); nn.a.y += Math.sin(Math.PI * q) * .05; nn.pitch -= .25 * Math.sin(Math.PI * clamp((u - .56) / .3)) + 0; nn.toe = nn.pitch * .3; t.feet[near] = nn;
  // near hand takes its grip first, the far hand follows across the bars
  const hn = lerpH(A.hands[near], B.hands[near], sm(.03, .24, u)); hn.w.y += .05 * Math.sin(Math.PI * sm(.03, .24, u)); t.hands[near] = hn; const f = sm(.40, .74, u), hf = lerpH(A.hands[far], B.hands[far], f); hf.w.copy(path([[.34, A.hands[far].w], [.50, P(.16, 1.16, .20)], [.62, P(-.12, 1.26, .30)], [.76, B.hands[far].w]], u)); t.hands[far] = hf; return t;
}
