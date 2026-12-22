// Pedestrians: skinned MakeHuman figures with a gait driven in code (hip, knee, ankle and arm curves).
import * as THREE from 'three';
import { bake } from './materials.js';
export function makeSkinned(node, material) {
  const src = node.isMesh ? node : node.children.find((c) => c.isMesh) || node; const { joints, rig } = node.userData; const bones = {}, list = [];
  for (const [n, p] of rig) { const b = new THREE.Bone(); b.name = n; const j = joints[n], q = p ? joints[p] : [0, 0, 0]; b.position.set(j[0] - q[0], j[1] - q[1], j[2] - q[2]); b.userData.rest = b.position.clone(); bones[n] = b; list.push(b); if (p) bones[p].add(b); }
  const m = new THREE.SkinnedMesh(src.geometry, material); m.add(bones.hips); m.updateMatrixWorld(true); m.bind(new THREE.Skeleton(list)); m.frustumCulled = false; return { mesh: m, bones };
}
const S = Math.sin;
export function gait(b, ph, amp, idle) {      // ph in radians, amp 0..1.2; +x rotation swings a limb backwards (figures face +z)
  for (const [s, o] of [['L', 0], ['R', Math.PI]]) {
    const p = ph + o; b['thigh' + s].rotation.x = -(.40 * S(p) + .10) * amp; b['shin' + s].rotation.x = (.14 + .52 * Math.max(0, S(p + 1.15)) ** 1.6 + .10 * Math.max(0, S(p - 1.2))) * amp * 1.6;
    b['foot' + s].rotation.x = (-.16 * S(p + .3) - .10) * amp; b['uarm' + s].rotation.x = (.34 * S(p) + .02) * amp; b['farm' + s].rotation.x = -(.22 + .16 * Math.max(0, -S(p))) * (amp * .8 + .2);
  }
  b.hips.position.y = b.hips.userData.rest.y - (.016 + .016 * Math.cos(2 * ph)) * amp; b.hips.rotation.y = .07 * S(ph) * amp; b.chest.rotation.y = -.12 * S(ph) * amp; b.hips.rotation.z = .03 * Math.cos(ph) * amp; b.spine.rotation.x = .03 * amp + .012 * S(idle); b.head.rotation.y = .28 * S(idle * .37) * (1 - amp * .6); b.head.rotation.x = .05 + .04 * S(idle * .53);
}
export class Crowd {
  constructor(scene, nodes, lows, texs, stands) {
    this.list = []; let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647; const K = nodes.length; let n = 0;
    const hue = [0xffffff, 0xc9d0dc, 0xe0c9b4]; const mats = texs.map((t) => hue.map((c) => bake(new THREE.MeshStandardMaterial({ map: t, color: c, roughness: .82, alphaTest: .45, side: THREE.DoubleSide }), 'dyn', { tint: false, key: 'ped' })));
    const put = (o) => { const k = (n * 3 + (n / K | 0)) % K, { mesh, bones } = makeSkinned(nodes[k], mats[k][(n / K | 0) % 3]); n++; mesh.scale.setScalar(.95 + rnd() * .08); mesh.receiveShadow = false; scene.add(mesh); const l = lows[k], far = (l.isMesh ? l : l.children.find((c) => c.isMesh)).geometry; this.list.push({ mesh, b: bones, hi: mesh.geometry, lo: far, ph: rnd() * 6.28, t: rnd() * 50, ...o }); };
    // the right pavement walks with the rider, the left one towards; same pace, so nobody walks through anybody
    for (const side of [-1, 1]) { let y = 4 + rnd() * 6; while (y < 292) { const m = rnd() < .35 ? 2 : 1; for (let j = 0; j < m; j++) put({ side, x: side * (6.40 + (m > 1 ? j * .52 : rnd() * .2)), z: -(y + j * .12), v: 1.22 * side, still: false, yaw: 0 }); y += 9 + rnd() * 11; } }
    for (const [side, y] of stands) { put({ side, x: side * 5.42, z: -y, v: 0, still: true, yaw: Math.PI + side * .5 }); if (rnd() < .7) put({ side, x: side * 5.6, z: -(y + .85), v: 0, still: true, yaw: side * -.35 }); }
  }
  update(dt, bike) {
    for (const p of this.list) {
      if (p.v) { p.z -= p.v * dt; if (p.z > 6) p.z -= 300; if (p.z < -294) p.z += 300; }
      const dz = p.z - bike.z, near = dz < 4 && dz > -78; p.mesh.visible = near; if (!near) continue; p.t += dt; p.ph += Math.abs(p.v) * dt * 4.35;
      const zc = -p.z, y = zc > 146.2 && zc < 158.8 ? 0 : .165; p.y = p.y === undefined ? y : p.y + (y - p.y) * Math.min(1, dt * 8);
      p.mesh.position.set(p.x, p.y, p.z); p.mesh.rotation.y = p.still ? p.yaw : (p.v > 0 ? Math.PI : 0); p.mesh.castShadow = dz > -13; const gm = dz > -17 ? p.hi : p.lo; if (p.mesh.geometry !== gm) p.mesh.geometry = gm; if (dz > -40 || (p.f = !p.f)) gait(p.b, p.ph, p.still ? .05 : .92, p.t);
    }
  }
}
