// Bike physics, cockpit animation, rider shadow, speedometer.
import * as THREE from 'three';
import { bake } from './materials.js';
import { keys } from './input.js';
import { Spring, ease, wrap } from './physics.js';
import { chase } from './cars.js';
const M = (o, k = {}) => bake(new THREE.MeshStandardMaterial(o), 'dyn', { tint: false, key: 'bk' + (k.key || ''), ...k });
export class Bike {
  constructor(scene, A, world) {
    this.world = world; this.kind = 'player'; this.shape = SHAPE; this.root = new THREE.Group(); this.lean = new THREE.Group(); this.pitch = new THREE.Group(); this.root.add(this.lean); this.lean.add(this.pitch); scene.add(this.root);
    this.axle = .19; this.body = new THREE.Group(); this.pitch.position.set(0, 0, this.axle); this.body.position.z = -this.axle; this.pitch.add(this.body);
    const nm = A.tex.fabric_n, lt = A.tex.leather_n || nm;
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 320; this.ctx = cv.getContext('2d'); this.scr = new THREE.CanvasTexture(cv); this.scr.colorSpace = THREE.SRGBColorSpace; this.scr.flipY = false; this.scr.anisotropy = 4;
    const V = { vertexColors: true };
    const mats = {
      alu: M({ color: 0xc4c6c8, metalness: 1, roughness: .28, ...V }), plastic: M({ color: 0x1b1c1f, roughness: .52, ...V }), rubber: M({ color: 0x151516, roughness: .86, ...V }), basket: M({ color: 0x27304a, roughness: .55, side: THREE.DoubleSide, ...V }), brass: M({ color: 0xd9a441, metalness: 1, roughness: .17, ...V }),
      cable: M({ color: 0x0c0c0d, roughness: .4, ...V }), paint: M({ color: 0x8f969b, roughness: .32, metalness: .35, ...V }), lamp: M({ color: 0xffffff, emissive: 0xfff2d8, emissiveIntensity: 1.2 }), tyre: M({ color: 0x121212, roughness: .9 }), screen: new THREE.MeshBasicMaterial({ map: this.scr, toneMapped: false, color: 0xd8d8d8 }),
    };
    mats.paint.userData.paint = 1;  const plain = {}; this.parts = {};
    for (const n of ['steer', 'frame', 'wheelF', 'wheelR', 'crank']) {
      const o = A.bike.getObjectByName(n); this.parts[n] = o; const pos = o.position.clone(); o.userData.pos = pos; this.body.add(o);
      o.traverse((c) => { if (!c.isMesh) return; const nm0 = c.material.name; let m = mats[nm0] || mats.plastic; if (!c.geometry.attributes.color && m.vertexColors) { m = plain[c.material.name] ||= (() => { const q = m.clone(); q.vertexColors = false; return bake(q, 'dyn', { tint: false, key: 'bkp' }); })(); } c.material = m; c.castShadow = !/basket/.test(nm0); c.receiveShadow = c.material !== mats.screen; });
    }
    const H = { glove: M({ color: 0x151516, roughness: .62, normalMap: lt, normalScale: new THREE.Vector2(1.6, 1.6) }, { key: 'g', albedo: 'diffuseColor.rgb *= .75 + .5*texture2D(uNoise, vNormalMapUv*.7).r;' }), skin: M({ color: 0xc98f6d, roughness: .5 }), sleeve: M({ color: 0x141416, roughness: .92, normalMap: nm, normalScale: new THREE.Vector2(1.2, 1.2) }, { key: 's' }) };
    this.sleeve = H.sleeve; const hands = A.hands.getObjectByName('hands'); hands.traverse((c) => { if (c.isMesh) { c.userData.glove = c.material.name === 'glove'; c.userData.sleeve = c.material.name === 'sleeve'; c.material = H[c.material.name]; c.castShadow = true; c.receiveShadow = true; } });
    // the steering group turns about the head tube
    this.steer = new THREE.Group(); this.steer.position.set(0, .7, -.55); this.parts.steer.position.set(0, -.7, .55); hands.position.set(0, -.7, .55); this.parts.wheelF.position.sub(this.steer.position); this.hands = hands;
    this.steer.add(this.parts.steer, hands, this.parts.wheelF); this.body.add(this.steer);
    // pedals turn on their own axles, so a foot can stay level on them
    this.pedal = {}; this.tilt = { L: 0, R: 0 }; this.fd = 1; this.footSide = this.side = 1; const cr = this.parts.crank, old = cr.isMesh ? null : cr.children.find((c) => c.isMesh && Math.abs((c.geometry.computeBoundingBox(), c.geometry.boundingBox.max.x)) > .15);
    if (old) { const g = old.geometry.index ? old.geometry.toNonIndexed() : old.geometry; for (const [s, q] of [['L', -1], ['R', 1]]) { const h = new THREE.BufferGeometry(), at = g.attributes, keep = []; for (let i = 0; i < at.position.count; i += 3) if (at.position.getX(i) * q > 0) keep.push(i, i + 1, i + 2); for (const k in at) { const a = at[k], b = new Float32Array(keep.length * a.itemSize); keep.forEach((i, j) => { for (let c = 0; c < a.itemSize; c++) b[j * a.itemSize + c] = a.getComponent(i, c); }); h.setAttribute(k, new THREE.BufferAttribute(b, a.itemSize)); } h.translate(-q * .13, q * .165, 0); const m = new THREE.Mesh(h, old.material); m.castShadow = m.receiveShadow = true; const G = new THREE.Group(); G.add(m); this.body.add(G); this.pedal[s] = G; } old.visible = false; }
    this.paints = [mats.paint, plain.paint].filter(Boolean); this.reset(); this.t = 0; this.draw(0);
  }
  // on: somebody rides it. Otherwise it leans on its stand
  ride_(on) { this.on = on; this.hands.visible = false; this.fd = 1; if (!on) { this.v = this.st = this.k = this.w = this.wv = this.ped = this.brk = this.cad = 0; this.turn.set(0); this.lean2.set(0); this.fork.set(0); this.idle(); this.draw(0); } }
  get loose() { return !this.on; }      // nobody on it: a car knocks it over
  shove(c, v, q) { this.sv = { x: -q.nx * v * .8, z: -q.nz * v * .8 }; this.slide = 1; if (v > 2) this.down ||= .01; }
  idle() { const [hf, hr] = this.ride(); this.y = hr; this.slope = Math.atan2(hf - hr, 1.12); this.root.position.set(this.x, this.y, this.z); this.root.rotation.y = this.yaw; this.prop(0); this.pitch.rotation.x = this.slope; this.body.position.y = 0; this.feet(); this.root.updateMatrixWorld(true); }
  // 0: on its stand, bars turned. 1: held upright
  prop(e) { this.lean.rotation.z = this.down ? -1.36 * this.down - .13 * (1 - this.down) : .13 * (1 - e); this.lean.position.y = .10 * (this.down || 0); this.steer.rotation.y = .30 * (1 - e); this.shape = e < 1 ? PARKED : SHAPE; }
  // the front wheel after a crash: 0 straight .. 1 badly bent. It wobbles, rubs on the fork and slows the rider down
  bend(k) { this.bent = Math.min(1, k); this.parts.wheelF.traverse((o) => { if (!o.isMesh) return; const p = o.geometry.attributes.position; if (!o.userData.p0) { o.geometry = o.geometry.clone(); o.userData.p0 = o.geometry.attributes.position.clone(); } const q = o.geometry.attributes.position, s = o.userData.p0; void p; for (let i = 0; i < q.count; i++) { const y = s.getY(i), z = s.getZ(i), r = Math.hypot(y, z), a = Math.atan2(y, z), f = (r / .337) ** 2 * this.bent; q.setXYZ(i, s.getX(i) + f * (.050 * Math.sin(a * 2) + .018 * Math.sin(a * 3 + 1)), y * (1 - f * .05 * (1 + Math.cos(a * 2 + 1))), z * (1 - f * .04 * (1 + Math.sin(a * 2)))); } q.needsUpdate = true; o.geometry.computeBoundingSphere(); }); }
  feet() { const c = this.parts.crank.position, a = this.cad; for (const [s, q] of [['L', -1], ['R', 1]]) { const g = this.pedal[s]; g.position.set(c.x + q * .13, c.y - q * .165 * Math.cos(a), c.z + q * .165 * Math.sin(a)); g.rotation.x = this.tilt[s]; } }
  // where the rider belongs on the moving bike
  seat(h, dt) { this.root.updateMatrixWorld(true); this.body.matrixWorld.decompose(TMP, TQ, TS); h.place(TMP, TQ.multiply(HALF)); if (dt !== undefined) { h.solve(h.bikeTargets(this, this.pedalK || 0, this.fd)); h.apply(dt); } }
  // seen from behind: the rider becomes visible
  behind(cam, look, dt, S) { this.hero?.ghost(false); this.hands.visible = false; this.cy = (this.cy ?? this.yaw) + wrap(this.yaw - (this.cy ?? this.yaw)) * (1 - Math.exp(-dt * (2.5 + Math.abs(this.v) * .5))); const sp = Math.min(1, Math.abs(this.v) / 9); chase(cam, this.world, this.x, this.y + 1.18, this.z, this.cy + look.x, Math.max(-.1, .13 - look.y), 3.3 + sp * .7, this, .24); cam.fov = S.fov + 2 + sp * 5; }
  reset() { Object.assign(this, { x: .7, z: 0, v: 0, yaw: 0, st: 0, k: 0, ped: 0, brk: 0, held: 0, rev: false, w: 0, wv: 0, cad: 0, bump: 0, hit: 0, thud: 0, wheelieTime: 0, bestWheelie: 0, dive: 0, y: 0, slope: 0 }); this.lean2 = new Spring(8.5, .8); this.turn = new Spring(10, 1); this.fork = new Spring(15, .42); }
  draw(v) {
    const back = v < -.05; v = Math.abs(v); const c = this.ctx, mph = this.unit === 'km/h' ? v * 3.6 : v * 2.237, n = String(Math.round(mph)); c.fillStyle = '#05070a'; c.fillRect(0, 0, 512, 320); c.fillStyle = '#eef4ff'; c.textAlign = 'right'; c.font = '600 214px "Roboto Condensed","Avenir Next Condensed","Arial Narrow",Arial,sans-serif'; c.fillText(n, 316, 214); c.textAlign = 'left'; c.font = '600 58px Roboto,Arial,sans-serif'; c.fillText(this.unit || 'mph', 340, 212);
    c.strokeStyle = '#eef4ff'; c.lineWidth = 6; c.strokeRect(366, 50, 84, 40); c.fillRect(450, 60, 9, 20); c.fillRect(375, 59, 24, 22); c.fillRect(405, 59, 24, 22); for (let i = 0; i < 16; i++) { c.fillStyle = i < Math.round(v / 9.5 * 16) ? '#eef4ff' : '#2a313b'; c.fillRect(48 + i * 26.4, 258, 19, 20); } if (back) { c.fillStyle = '#ffb257'; c.textAlign = 'left'; c.font = '700 96px Roboto,Arial,sans-serif'; c.fillText('R', 48, 120); } this.scr.needsUpdate = true;
  }
  // height the axles ride at: a wheel starts to climb a kerb before its centre reaches it
  ride() { const s = Math.sin(this.yaw), c = Math.cos(this.yaw), W = this.world, y = this.y ?? undefined, f = .93, r = -.19; return [W.height(this.x - s * f, this.z - c * f, y), W.height(this.x - s * r, this.z - c * r, y)]; }
  update(dt) {
    const k = keys; this.t += dt; const g = 9.81, up = this.w > .06, sp = Math.abs(this.v);
    // ---- legs and brakes build up and let go, they are not switches
    this.ped = ease(this.ped, k.pedal ? 1 : 0, k.pedal ? 4.5 : 9, dt); if (k.pedal || !k.brake) this.held = 0; else if (sp < .05) this.held += dt; else if (this.v > 0) this.held = 0;
    if (k.brake && !k.pedal && sp < .06 && (this.held > .30 || this.fresh)) this.rev = true; if (!k.brake || k.pedal) this.rev = false; if (!k.brake) this.fresh = sp < .25; else if (this.v > .3) this.fresh = false;
    const stop = (k.brake && !this.rev) || (k.pedal && this.v < -.05) ? 1 : 0; this.brk = ease(this.brk, stop, stop ? 7 : 14, dt);
    let a = 0; const drag = (.10 + .012 * sp * sp) * Math.sign(this.v);
    if (this.rev) a = this.v > -1.55 ? -1.5 : 0; else { if (k.pedal && this.v > -.05) a = 3.0 * this.ped * Math.max(0, 1 - this.v / (9.3 - 4.8 * (this.bent || 0))) * (1 + .10 * Math.sin(this.cad * 2) * Math.min(1, 2 / (sp + .5))); a *= 1 - Math.min(1, Math.max(0, (this.v - 3) / 1.6)) * this.st * this.st * .92; a -= drag * (this.v || k.pedal ? 1 : 0);   // nobody sprints through a tight bend
      if (!k.pedal && this.v < 0) a += 2.2; }
    if (this.bent && sp > .1) a -= Math.sign(this.v) * .25 * this.bent * (1 + Math.sin(this.parts.wheelF.rotation.x)); const b = this.brk * (up ? 3.2 : 5.6) * (this.slick || 1) * dt, v0 = this.v; let v = this.v + a * dt; if (b) v = Math.abs(v) <= b ? 0 : v - Math.sign(v) * b; if (!k.pedal && !this.rev && Math.abs(v) < .04) v = 0; if (v0 < 0 && v > 0 && !k.pedal) v = 0; this.v = v; const acc = (v - v0) / dt;
    // ---- steering: the thumb asks, the bars ease over, the rider leans in first and the bike follows. Grip sets how tight it can turn at speed
    const ask = k.left - k.right, rate = ask === 0 ? 4.6 : Math.sign(ask) !== Math.sign(this.st) && Math.abs(this.st) > .02 ? 7 : 2.9; this.st += Math.max(-rate * dt, Math.min(rate * dt, ask - this.st));
    const s = this.st * (.5 + .5 * Math.abs(this.st)), most = Math.min(.56, 3.7 * (this.slick || 1) / Math.max(sp, 1) ** 2) * (up ? .4 : 1); let want = s * most;
    if (this.assist !== false && !ask && this.v > 2 && Math.abs(this.st) < .3) { const e = wrap(this.yaw - Math.round(this.yaw / (Math.PI / 2)) * Math.PI / 2); if (Math.abs(e) < .24) want -= e * Math.min(.55, this.v * .09) / Math.max(this.v, 2); }   // settles along the street once it is nearly straight
    if (this.bent && sp > .4) want += .05 * this.bent * Math.sin(this.parts.wheelF.rotation.x * 1) / (1 + sp * .4);
    this.k = this.turn.to(want, dt); const lean = Math.atan(want * sp * sp / g); this.lean2.to(lean + (sp < 2 ? Math.sin(this.t * 2.1) * .010 * (1 - sp / 2) * (sp > .1 ? 1 : 0) : 0), dt); this.ln = this.lean2.x;
    // ---- move in small steps so nothing thin can be jumped over
    const n = Math.max(1, Math.ceil(sp * dt / .06)); let shove = 0;
    for (let i = 0; i < n; i++) {
      const h = dt / n, back = .19; let rx = this.x + Math.sin(this.yaw) * back, rz = this.z + Math.cos(this.yaw) * back; this.yaw += this.v * this.k * h; rx -= Math.sin(this.yaw) * this.v * h; rz -= Math.cos(this.yaw) * this.v * h; this.x = rx - Math.sin(this.yaw) * back; this.z = rz - Math.cos(this.yaw) * back;
      const ok = this.world.solve(this, SHAPE, (c, at, p) => {
        const fx = -Math.sin(this.yaw), fz = -Math.cos(this.yaw), into = this.v * (fx * c.nx + fz * c.nz); if (into >= 0) return; const cos = Math.abs(fx * c.nx + fz * c.nz), side = c.nx * Math.cos(this.yaw) - c.nz * Math.sin(this.yaw);
        if (-into > .5) { const j = Math.min(1, -into / 6); if (j > this.hit) this.hit = j; if (-into > 1) this.thud = Math.max(this.thud, j); this.last = c.s; c.s.shove?.(this, -into, c); if (-into > 6.2 && cos > .5 && c.s.kind !== 'person') this.crash = { v: this.v, nx: c.nx, nz: c.nz, s: c.s, into: -into }; }
        this.v *= Math.max(0, 1 - cos * cos * (c.s.kind === 'person' ? .7 : 1)); if (cos > .8 && -into > 1.2) this.v = into * Math.sign(v0 || 1) * .10; if (Math.abs(at[0]) > .3) shove += Math.sign(at[0]) * -side * Math.min(p, .06) * 1.1;   // a glancing touch turns the bike along the wall
      });
      this.yaw += Math.max(-.05, Math.min(.05, shove)); shove = 0;
      if (this.world.free(this, SHAPE)) { this.ox = this.x; this.oz = this.z; this.oyaw = this.yaw; } else if (!ok || this.world.solve(this, SHAPE) === false) { if (this.ox !== undefined) { this.x = this.ox; this.z = this.oz; this.yaw = this.oyaw; } this.v = 0; break; }
    }
    // ---- kerbs
    const [hf, hr] = this.ride(), y0 = this.y; this.y = ease(this.y, hr, 34, dt); this.slope = ease(this.slope, Math.atan2(hf - hr, 1.12), 34, dt); const jolt = Math.abs(hf - (this.hf ?? hf)) / dt; if (jolt > .5 && !up) { this.bump = Math.max(this.bump, Math.min(.8, jolt * .28)); this.v *= 1 - Math.min(.02, jolt * .004); } this.hf = hf;
    // ---- wheelie: pulling lifts the bars, the rider hunts for the balance point, letting go or braking lets gravity bring it down
    const can = this.v > 1.3 && !this.brk0; this.brk0 = this.brk > .25; const bal = .44; this.pull = ease(this.pull || 0, k.wheelie && can ? 1 : 0, k.wheelie ? 7 : 10, dt);
    if (this.w > 0 || this.pull > .1) {
      const hunt = .045 * Math.sin(this.t * 1.9) + .028 * Math.sin(this.t * 4.3 + 1), grav = -g / 1.25 * Math.max(0, Math.cos(this.w) * .62 - Math.sin(this.w) * 1.05); const lift = this.pull * (-grav + (bal + hunt - this.w) * 15 - this.wv * 5.4);
      this.wv += (grav + lift - this.brk * 9 - this.wv * .5) * dt; this.w += this.wv * dt; if (this.w > .62) { this.w = .62; this.wv = Math.min(0, this.wv); } if (this.w <= 0) { if (this.wv < -.5) { const d = Math.min(1, -this.wv / 2.2); this.bump = Math.max(this.bump, d); this.fork.v += d * 1.5; this.land = d; } this.w = 0; this.wv = 0; }
    }
    if (this.w > .15) { this.wheelieTime += dt; this.bestWheelie = Math.max(this.bestWheelie, this.wheelieTime); } else this.wheelieTime = 0;
    this.fork.to(Math.max(-1, Math.min(1, -acc / 6)) * (up ? 0 : .9) + this.hit * .8, dt); this.dive = this.fork.x;
    // ---- pose
    this.cad += (k.pedal ? 2.2 + sp * .62 : 0) * this.ped * dt; this.pedalK = this.ped; this.bump *= Math.exp(-dt * 7); this.hit *= Math.exp(-dt * 5); if (this.hit < .01) this.hit = 0;
    const rough = Math.min(1, sp / 7) * (this.surface?.(this.x, this.z) ?? 1); this.vib = (Math.sin(this.t * 41) * .5 + Math.sin(this.t * 67.3 + 1) * .3 + Math.sin(this.t * 23.7) * .4) * .0021 * rough * (this.vibK ?? 1);
    this.root.position.set(this.x, this.y, this.z); this.root.rotation.y = this.yaw; this.lean.rotation.z = this.ln + Math.sin(this.cad) * .012 * this.pedalK; this.pitch.rotation.x = this.w + this.slope - this.bump * .012 - this.dive * .012; this.body.position.y = this.vib * .7;
    this.bars = Math.max(-.33, Math.min(.33, Math.atan(this.k * 1.12) * (sp > 3 ? 1.25 : 1) + (sp < .6 ? this.st * .30 * (1 - sp / .6) : 0))); this.steer.rotation.y = ease(this.steer.rotation.y, this.bars + Math.sin(this.cad) * .012 * this.pedalK, 16, dt); const roll = this.v * dt / .337; this.parts.wheelR.rotation.x -= roll; if (!up) this.wfv = roll; else this.wfv *= Math.exp(-dt * .4); this.parts.wheelF.rotation.x -= (this.wfv || 0); this.parts.crank.rotation.x = -this.cad; this.feet();
    // a foot goes down when the bike stands still
    const still = sp < .45 && !k.pedal && !this.rev, flip = this.side !== this.footSide; this.fd = ease(this.fd, still && !flip ? 1 : 0, still ? 7 : 9, dt); if (flip && this.fd < .03) this.footSide = this.side; if (this.hero) this.seat(this.hero, dt);
    if ((this.dt = (this.dt || 0) + dt) > .12) { this.dt = 0; this.draw(this.v); }
  }
  camera(cam, cfg, look) {
    this.hero?.ghost(true); this.hands.visible = true; this.cy = this.yaw; cam.fov = cfg.fov;
    const s2 = Math.sin(this.cad * 2) * this.pedalK, s1 = Math.sin(this.cad) * this.pedalK, bob = cfg.bob; const p = TMP.set(s1 * .016 * bob, cfg.height + (s2 * .011 + this.vib * 1.6 - this.bump * .03 - this.dive * .012) * bob, cfg.back - this.hit * .10 - this.dive * .035 + this.pull * .03);
    p.z -= this.axle; const w = this.w * .72 + this.slope * .8; p.applyAxisAngle(AX, w); p.z += this.axle; p.applyAxisAngle(AZ, this.ln * .8); p.applyAxisAngle(AY, this.yaw); cam.position.copy(p).add(this.root.position);
    this.look = ease(this.look || 0, Math.max(-.20, Math.min(.20, (this.v < 0 ? 0 : this.k * 1.6) + this.st * .05)), 5, this.camdt || .016);   // eyes go into the bend a little before the bike does
    cam.rotation.set(cfg.tilt + (look?.y || 0) + this.w * .50 + this.slope * .5 + (s2 * .0022 + this.vib * .6 - this.bump * .015 - this.hit * .035 - this.dive * .010) * bob, this.yaw + this.look + (look?.x || 0), this.ln * .5 + s1 * .005 * bob, 'YXZ');
  }
}
const AX = new THREE.Vector3(1, 0, 0), AY = new THREE.Vector3(0, 1, 0), AZ = new THREE.Vector3(0, 0, 1), TMP = new THREE.Vector3(), TS = new THREE.Vector3(), TQ = new THREE.Quaternion(), HALF = new THREE.Quaternion(0, 1, 0, 0);
// circles that stand for the bike: [forward, side, radius] in metres; front wheel, bars and basket, rider, rear wheel
export const SHAPE = [[.95, 0, .32], [.55, 0, .36], [.10, 0, .34], [-.20, 0, .33]];
// on its stand the bike leans over and the bars are turned: it needs more room
export const PARKED = [[.95, 0, .34], [.44, -.06, .56], [.10, -.05, .36], [-.20, 0, .34]];
