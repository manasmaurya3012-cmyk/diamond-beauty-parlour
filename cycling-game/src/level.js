// The street as the physics sees it: collision shapes, ground height, parked cars and the barriers that close the ends for now.
import * as THREE from 'three';
import { bake } from './materials.js';
import { World } from './physics.js';
const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const ROAD = 4.8;
export function buildLevel(scene, map, cars) {
  const w = new World(); for (let i = 0; i < map.rects.length; i += 4) { const [x0, y0, x1, y1] = map.rects.slice(i, i + 4); w.rect(x0 / 100, -y1 / 100, x1 / 100, -y0 / 100); } for (let i = 0; i < map.circles.length; i += 3) w.circle(map.circles[i] / 100, -map.circles[i + 1] / 100, map.circles[i + 2] / 100);
  w.cars = cars.map(([x, z, hx, hz]) => w.add({ x, z, yaw: 0, hx, hz, round: .32, kind: 'car' }));
  // crowned road, kerbs that a wheel climbs over about 30 cm, level crossings
  const crown = (x) => .07 * (1 - (x / ROAD) ** 2), crossing = (y) => Math.max(smooth(145.6, 146.1, y) * (1 - smooth(158.9, 159.4, y)), smooth(299.6, 300.1, y) * (1 - smooth(312.9, 313.4, y)));
  w.height = (x, z) => { const a = Math.abs(x); if (a < 4.5) return crown(x); const road = a < ROAD ? crown(x) : 0; return road + (.158 - road) * smooth(4.5, 4.84, a) * (1 - crossing(-z)); };
  scene.add(barriers(w)); return w;
}
function barriers(w) {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const c = cv.getContext('2d'); c.fillStyle = '#e9e6df'; c.fillRect(0, 0, 512, 128); c.fillStyle = '#d2561c'; for (let i = -1; i < 5; i++) { c.beginPath(); c.moveTo(i * 128, 128); c.lineTo(i * 128 + 64, 128); c.lineTo(i * 128 + 128, 0); c.lineTo(i * 128 + 64, 0); c.fill(); }
  c.globalAlpha = .10; c.fillStyle = '#20160c'; for (let i = 0; i < 240; i++) c.fillRect((i * 97) % 512, (i * 53) % 128, 2 + (i * 7) % 22, 1 + i % 3); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const board = bake(new THREE.MeshStandardMaterial({ map: t, roughness: .6 }), 'dyn', { tint: false, key: 'brd' }), leg = bake(new THREE.MeshStandardMaterial({ color: 0x8d8f90, roughness: .5, metalness: .4 }), 'dyn', { tint: false, key: 'bk' });
  const spots = []; const row = (x0, z0, x1, z1, yaw) => { const n = Math.max(1, Math.round(Math.hypot(x1 - x0, z1 - z0) / 2.3)); for (let i = 0; i < n; i++) spots.push([x0 + (x1 - x0) * (i + .5) / n, z0 + (z1 - z0) * (i + .5) / n, yaw]); w.rect(Math.min(x0, x1) - .18, Math.min(z0, z1) - .18, Math.max(x0, x1) + .18, Math.max(z0, z1) + .18, 'barrier'); };
  row(-8.9, 21, 8.9, 21, 0); row(-8.9, -326, 8.9, -326, 0); for (const y of [152.5, 306.5]) for (const s of [-1, 1]) row(s * 13.5, -y + 6.5, s * 13.5, -y - 6.5, Math.PI / 2);
  const g = new THREE.Group(), N = spots.length, B = new THREE.InstancedMesh(new THREE.BoxGeometry(2.0, .26, .035), board, N * 2), L = new THREE.InstancedMesh(new THREE.BoxGeometry(.045, 1.12, .045), leg, N * 4), m = new THREE.Matrix4(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), e = new THREE.Euler(), one = new THREE.Vector3(1, 1, 1), v = new THREE.Vector3();
  spots.forEach(([x, z, yaw], i) => { const h = w.height(x, z); q.setFromEuler(e.set(0, yaw, 0)); const at = (dx, dy, dz) => v.set(dx, dy, dz).applyQuaternion(q).add({ x, y: h, z }); for (const k of [0, 1]) B.setMatrixAt(i * 2 + k, m.compose(at(0, .92 - k * .42, 0), q, one)); let j = 0; for (const a of [-.86, .86]) for (const b of [-1, 1]) L.setMatrixAt(i * 4 + j++, m.compose(at(a, .53, b * .16), q2.setFromEuler(e.set(-b * .28, 0, 0)).premultiply(q), one)); });
  B.frustumCulled = L.frustumCulled = false; g.add(B, L); return g;
}
