// The player on foot.
import * as THREE from 'three';
import { makeSkinned, gait } from './peds.js';
import { bake } from './materials.js';
import { stick } from './input.js';
import { ease, wrap } from './physics.js';
import { chase } from './cars.js';
export const BODY = [[0, 0, .28]];
export class Walker {
  constructor(scene, node, tex, world) {
    this.world = world; this.kind = 'player'; this.r = .28; this.shape = BODY; Object.assign(this, { x: 0, z: 0, yaw: 0, cy: 0, el: .10, v: 0, ph: 0, t: 0, y: 0, vx: 0, vz: 0 });
    const { mesh, bones } = makeSkinned(node, bake(new THREE.MeshStandardMaterial({ map: tex, roughness: .8, alphaTest: .45, side: THREE.DoubleSide }), 'dyn', { tint: false, key: 'ped' })); this.mesh = mesh; this.b = bones; mesh.castShadow = mesh.receiveShadow = true; mesh.scale.setScalar(1.0); scene.add(mesh);
  }
  put(x, z, yaw) { this.x = x; this.z = z; this.yaw = this.cy = yaw; this.vx = this.vz = this.v = 0; this.el = .10; this.y = this.world.height(x, z); this.mesh.visible = true; }
  update(dt, look) {
    this.cy -= look.x; this.el = Math.max(-.55, Math.min(1.1, this.el + look.y)); look.x = look.y = 0; const m = Math.min(1, Math.hypot(stick.x, stick.y)), sp = m < .08 ? 0 : m < .85 ? m * 1.9 : 1.9 + (m - .85) / .15 * 2.9, a = Math.atan2(-stick.x, -stick.y) + this.cy, tx = -Math.sin(a) * sp, tz = -Math.cos(a) * sp; this.vx = ease(this.vx, tx, sp ? 8 : 12, dt); this.vz = ease(this.vz, tz, sp ? 8 : 12, dt);
    const n = Math.max(1, Math.ceil(Math.hypot(this.vx, this.vz) * dt / .08)), x0 = this.x, z0 = this.z; for (let i = 0; i < n; i++) { this.x += this.vx * dt / n; this.z += this.vz * dt / n; if (!this.world.solve(this, BODY, (c) => { const q = this.vx * c.nx + this.vz * c.nz; if (q < 0) { this.vx -= q * c.nx; this.vz -= q * c.nz; if (c.s.kind === 'person') { c.s.shove?.(this, .4, c); this.met = true; } } })) { this.x = this.gx ?? x0; this.z = this.gz ?? z0; this.vx = this.vz = 0; break; } this.gx = this.x; this.gz = this.z; }
    const v = Math.min(6, Math.hypot(this.x - x0, this.z - z0) / dt); this.v = ease(this.v, v, 10, dt); if (sp > .1) this.yaw += wrap(a - this.yaw) * (1 - Math.exp(-dt * 10)); this.y = ease(this.y, this.world.height(this.x, this.z), 14, dt); this.t += dt; this.ph += this.v * dt * (this.v > 2.4 ? 3.1 : 4.2); gait(this.b, this.ph, Math.min(1.35, .05 + this.v * (this.v > 2.4 ? .36 : .62)), this.t); if (this.v > 2.4) { for (const s of ['L', 'R']) { this.b['farm' + s].rotation.x -= .9; this.b['shin' + s].rotation.x *= 1.5; } this.b.spine.rotation.x += .14; }
    this.mesh.position.set(this.x, this.y, this.z); this.mesh.rotation.y = this.yaw + Math.PI;
  }
  camera(cam, inside, S) {
    if (inside) { this.mesh.visible = false; const k = Math.min(1, this.v / 1.4) * S.bob; cam.position.set(this.x + Math.cos(this.cy) * Math.sin(this.ph) * .014 * k, this.y + 1.64 + Math.cos(this.ph * 2) * .014 * k, this.z); cam.rotation.set(-this.el, this.cy, 0, 'YXZ'); cam.fov = S.fov + 6; return; }
    this.mesh.visible = true; const sx = Math.cos(this.cy) * .38, sz = -Math.sin(this.cy) * .38; chase(cam, this.world, this.x + sx, this.y + 1.22, this.z + sz, this.cy, this.el, 3.1, this, .22); cam.fov = S.fov + 2; if (cam.userData.boom < .9) this.mesh.visible = false;
  }
}
