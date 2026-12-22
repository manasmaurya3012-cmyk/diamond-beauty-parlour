// The street as the physics sees it: collision shapes and ground height, joined to the rest of the city.
import { ground, LAND } from './plan.js';
import { World } from './physics.js';
const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const ROAD = 4.8;
export function buildLevel(map, P) {
  const w = new World(); for (let i = 0; i < map.rects.length; i += 4) { const [x0, y0, x1, y1] = map.rects.slice(i, i + 4); w.rect(x0 / 100, -y1 / 100, x1 / 100, -y0 / 100); } for (let i = 0; i < map.circles.length; i += 3) w.circle(map.circles[i] / 100, -map.circles[i + 1] / 100, map.circles[i + 2] / 100);
  // crowned road, kerbs that a wheel climbs over about 30 cm, level crossings
  const crown = (x) => .07 * (1 - (x / ROAD) ** 2), crossing = (y) => Math.max(smooth(145.6, 146.1, y) * (1 - smooth(158.9, 159.4, y)), smooth(299.6, 300.1, y) * (1 - smooth(312.9, 313.4, y)));
  const old = (x, y) => { const a = Math.abs(x); if (a < 4.5) return crown(x); const road = a < ROAD ? crown(x) : 0; return road + (.158 - road) * smooth(4.5, 4.84, a) * (1 - crossing(y)); }, g = P.ground = ground(P);
  w.height = (x, z) => { const y = -z; if (Math.abs(x) >= 9.3 || y < -27 || y > 361.5) return g(x, y); const k = Math.min(1, Math.max(0, Math.min(y + 27, 361.5 - y))); return k >= 1 ? old(x, y) : old(x, y) * k + g(x, y) * (1 - k); };
  // railing along the water
  const L = LAND, t = .5; w.rect(L.x0 - 2, -L.y1 - 2, L.x0 + t, -L.y0 + 2, 'rail'); w.rect(L.x1 - t, -L.y1 - 2, L.x1 + 2, -L.y0 + 2, 'rail'); w.rect(L.x0 - 2, -L.y0 - t, L.x1 + 2, -L.y0 + 2, 'rail'); w.rect(L.x0 - 2, -L.y1 - 2, L.x1 + 2, -L.y1 + t, 'rail');
  return w;
}
