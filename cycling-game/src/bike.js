// Bike physics, cockpit animation, rider shadow, speedometer.
import * as THREE from 'three';
import { bake } from './materials.js';
import { makeSkinned } from './peds.js';
import { keys } from './input.js';
const M = (o, k = {}) => bake(new THREE.MeshStandardMaterial(o), 'dyn', { tint: false, key: 'bk' + (k.key || ''), ...k });
export class Bike {
  constructor(scene, A, colliders) {
    this.colliders = colliders; this.root = new THREE.Group(); this.lean = new THREE.Group(); this.pitch = new THREE.Group(); this.root.add(this.lean); this.lean.add(this.pitch); scene.add(this.root);
    this.axle = .19; this.body = new THREE.Group(); this.pitch.position.set(0, 0, this.axle); this.body.position.z = -this.axle; this.pitch.add(this.body);
    const nm = A.tex.fabric_n, lt = A.tex.leather_n || nm;
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 320; this.ctx = cv.getContext('2d'); this.scr = new THREE.CanvasTexture(cv); this.scr.colorSpace = THREE.SRGBColorSpace; this.scr.flipY = false; this.scr.anisotropy = 4;
    const V = { vertexColors: true };
    const mats = {
      alu: M({ color: 0xc4c6c8, metalness: 1, roughness: .28, ...V }), plastic: M({ color: 0x1b1c1f, roughness: .52, ...V }), rubber: M({ color: 0x151516, roughness: .86, ...V }), basket: M({ color: 0x27304a, roughness: .55, side: THREE.DoubleSide, ...V }), brass: M({ color: 0xd9a441, metalness: 1, roughness: .17, ...V }),
      cable: M({ color: 0x0c0c0d, roughness: .4, ...V }), paint: M({ color: 0x8f969b, roughness: .32, metalness: .35, ...V }), lamp: M({ color: 0xffffff, emissive: 0xfff2d8, emissiveIntensity: 1.2 }), tyre: M({ color: 0x121212, roughness: .9 }), screen: new THREE.MeshBasicMaterial({ map: this.scr, toneMapped: false, color: 0xd8d8d8 }),
    };
    const plain = {}; this.parts = {};
    for (const n of ['steer', 'frame', 'wheelF', 'wheelR', 'crank']) {
      const o = A.bike.getObjectByName(n); this.parts[n] = o; const pos = o.position.clone(); o.userData.pos = pos; this.body.add(o);
      o.traverse((c) => { if (!c.isMesh) return; const nm0 = c.material.name; let m = mats[nm0] || mats.plastic; if (!c.geometry.attributes.color && m.vertexColors) { m = plain[c.material.name] ||= (() => { const q = m.clone(); q.vertexColors = false; return bake(q, 'dyn', { tint: false, key: 'bkp' }); })(); } c.material = m; c.castShadow = !/basket/.test(nm0); c.receiveShadow = c.material !== mats.screen; });
    }
    const H = { glove: M({ color: 0x33231a, roughness: .86, normalMap: lt, normalScale: new THREE.Vector2(1.6, 1.6) }, { key: 'g', albedo: 'diffuseColor.rgb *= .75 + .5*texture2D(uNoise, vNormalMapUv*.7).r;' }), skin: M({ color: 0xc98f6d, roughness: .5 }), sleeve: M({ color: 0x1d1f25, roughness: .92, normalMap: nm, normalScale: new THREE.Vector2(1.2, 1.2) }, { key: 's' }) };
    const hands = A.hands.getObjectByName('hands'); hands.traverse((c) => { if (c.isMesh) { c.material = H[c.material.name]; c.castShadow = true; c.receiveShadow = true; } });
    // the steering group turns about the head tube
    this.steer = new THREE.Group(); this.steer.position.set(0, .7, -.55); this.parts.steer.position.set(0, -.7, .55); hands.position.set(0, -.7, .55); this.parts.wheelF.position.sub(this.steer.position); this.hands = hands;
    this.steer.add(this.parts.steer, hands, this.parts.wheelF); this.body.add(this.steer);
    // unseen rider, only there to throw the long evening shadow
    const ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }); const { mesh, bones } = makeSkinned(A.peds[4], ghost); this.rb = bones; mesh.castShadow = true; mesh.rotation.y = Math.PI; mesh.position.set(0, .06, .16); this.body.add(mesh); this.rider = mesh; mesh.onBeforeShadow = () => {};
    this.reset(); this.t = 0; this.draw(0);
  }
  reset() { Object.assign(this, { x: .7, z: 0, v: 0, st: 0, ln: 0, w: 0, wv: 0, cad: 0, bump: 0, hit: 0, yaw: 0, wheelieTime: 0, bestWheelie: 0, dist: 0 }); }
  draw(v) {
    const c = this.ctx, mph = this.unit === 'km/h' ? v * 3.6 : v * 2.237, n = String(Math.round(mph)); c.fillStyle = '#05070a'; c.fillRect(0, 0, 512, 320); c.fillStyle = '#eef4ff'; c.textAlign = 'right'; c.font = '600 214px "Roboto Condensed","Avenir Next Condensed","Arial Narrow",Arial,sans-serif'; c.fillText(n, 316, 214); c.textAlign = 'left'; c.font = '600 58px Roboto,Arial,sans-serif'; c.fillText(this.unit || 'mph', 340, 212);
    c.strokeStyle = '#eef4ff'; c.lineWidth = 6; c.strokeRect(366, 50, 84, 40); c.fillRect(450, 60, 9, 20); c.fillRect(375, 59, 24, 22); c.fillRect(405, 59, 24, 22); for (let i = 0; i < 16; i++) { c.fillStyle = i < Math.round(v / 9.5 * 16) ? '#eef4ff' : '#2a313b'; c.fillRect(48 + i * 26.4, 258, 19, 20); } this.scr.needsUpdate = true;
  }
  update(dt) {
    const k = keys; this.t += dt; const wh = this.w > .08;
    const drive = k.pedal ? 3.1 * Math.max(0, 1 - this.v / 8.6) : 0; const drag = .10 + .012 * this.v * this.v; const br = k.brake ? 6.5 : 0; this.v = Math.max(0, this.v + (drive - drag - br) * dt); if (this.v < .05 && !k.pedal) this.v = 0;
    const want = (k.right - k.left) * (wh ? .5 : 1); this.st += (want - this.st) * Math.min(1, dt * 5); const lat = this.st * Math.min(3.1, .7 + this.v * .42) * Math.min(1, this.v / 1.5); this.x += lat * dt; this.yaw += (-Math.atan2(lat, Math.max(2.5, this.v)) * .75 - this.yaw) * Math.min(1, dt * 6); this.ln += (-this.st * Math.min(.20, this.v * .03) - this.ln) * Math.min(1, dt * 5);
    const z0 = this.z; this.z -= this.v * dt; if (Math.abs(this.x) > 4.35) { this.x = Math.sign(this.x) * 4.35; this.v *= 1 - Math.min(1, dt * 1.2); this.bump = Math.max(this.bump, .35); }
    for (const c of this.colliders) if (Math.abs(this.x - c[0]) < c[2] + .36 && this.z - .95 < c[1] + c[3] && this.z > c[1] - c[3]) { // parked cars
      const over = c[2] + .36 - Math.abs(this.x - c[0]); if (z0 - .95 >= c[1] + c[3] - .06 && over > .30) { this.z = c[1] + c[3] + .95; if (this.v > .8) this.hit = 1; this.v = -0; } else { this.x += Math.sign(this.x - c[0]) * Math.min(over, dt * 4); this.v *= 1 - dt * .6; } }
    // wheelie: hold to lift, balances around 24 degrees, drops when released
    const canW = this.v > 1.2; const tgt = k.wheelie && canW ? .40 + .05 * Math.sin(this.t * 2.3) + .03 * Math.sin(this.t * 5.1) : 0; this.wv += ((tgt - this.w) * (tgt ? 16 : 30) - this.wv * 5.5) * dt; this.w += this.wv * dt; if (this.w < 0) { if (this.wv < -.6) this.bump = 1; this.w = 0; this.wv = 0; }
    if (this.w > .15) { this.wheelieTime += dt; this.bestWheelie = Math.max(this.bestWheelie, this.wheelieTime); } else this.wheelieTime = 0;
    this.cad += (k.pedal ? 2.2 + this.v * .62 : 0) * dt; this.pedalK = (this.pedalK || 0) + ((k.pedal ? 1 : 0) - (this.pedalK || 0)) * Math.min(1, dt * 4); this.bump *= Math.exp(-dt * 7); this.hit *= Math.exp(-dt * 6); this.dist = -this.z;
    const rough = Math.min(1, this.v / 7); this.vib = (Math.sin(this.t * 41) * .5 + Math.sin(this.t * 67.3 + 1) * .3 + Math.sin(this.t * 23.7) * .4) * .0021 * rough * (this.vibK ?? 1); this.roadY = .07 * (1 - (this.x / 4.8) ** 2);
    this.root.position.set(this.x, Math.max(0, this.roadY), this.z); this.root.rotation.y = this.yaw; this.lean.rotation.z = this.ln + Math.sin(this.cad) * .012 * this.pedalK; this.pitch.rotation.x = this.w - this.bump * .012; this.body.position.y = this.vib * .7;
    this.steer.rotation.y = -this.st * .17 + Math.sin(this.cad) * .014 * this.pedalK; const roll = this.v * dt / .337; this.parts.wheelR.rotation.x -= roll; if (!wh) this.wfv = roll; this.parts.wheelF.rotation.x -= (this.wfv || 0); this.parts.crank.rotation.x = -this.cad;
    const b = this.rb; b.hips.rotation.x = .10; b.spine.rotation.x = .16; b.chest.rotation.x = .08; b.head.rotation.x = -.18; for (const [s, o] of [['L', 0], ['R', Math.PI]]) { const a = this.cad + o; b['thigh' + s].rotation.x = -1.02 - .36 * Math.sin(a); b['shin' + s].rotation.x = 1.12 + .36 * Math.cos(a + .5); b['uarm' + s].rotation.x = -.98; b['farm' + s].rotation.x = -.34; b['uarm' + s].rotation.z = s === 'L' ? .12 : -.12; }
    if ((this.dt = (this.dt || 0) + dt) > .16) { this.dt = 0; this.draw(this.v); }
  }
  camera(cam, cfg) {
    const s2 = Math.sin(this.cad * 2) * this.pedalK, s1 = Math.sin(this.cad) * this.pedalK, bob = cfg.bob; const p = new THREE.Vector3(s1 * .016 * bob, cfg.height + (s2 * .011 + this.vib * 1.6 - this.bump * .03) * bob, cfg.back + this.hit * -.06);
    p.z -= this.axle; const w = this.w * .72; p.applyAxisAngle(new THREE.Vector3(1, 0, 0), w); p.z += this.axle; p.applyAxisAngle(new THREE.Vector3(0, 0, 1), this.ln * .8); p.applyAxisAngle(new THREE.Vector3(0, 1, 0), this.yaw); cam.position.copy(p).add(this.root.position);
    cam.rotation.set(cfg.tilt + this.w * .50 + (s2 * .0022 + this.vib * .6 - this.bump * .015) * bob, this.yaw * .85, this.ln * .55 + s1 * .005 * bob, 'YXZ');
  }
}
