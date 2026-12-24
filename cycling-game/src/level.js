// The street as the physics sees it: collision shapes and ground height, joined to the rest of the city.
import { ground, OLDB } from './plan.js';
import { World } from './physics.js';
import { EDGES } from './coast.js';
import { solid } from './land.js';
const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const LOW = 4.5;      // the hand-built street: exact outlines at street level, above that the houses themselves
export const ROAD = 4.8;
export function buildLevel(map, P) {
  const w = new World(); w.guard = solid; for (let i = 0; i < map.rects.length; i += 4) { const [x0, y0, x1, y1] = map.rects.slice(i, i + 4); w.rect(x0 / 100, -y1 / 100, x1 / 100, -y0 / 100, 'wall', { top: LOW }); } for (const b of OLDB) w.deck({ x0: b[0], x1: b[2], z0: -b[3], z1: -b[1], h: b[4], top: 1 }); for (const b of OLDB) w.rect(b[0], -b[3], b[2], -b[1], 'wall', { lo: LOW - .1, hi: b[4] }); for (let i = 0; i < map.circles.length; i += 3) w.circle(map.circles[i] / 100, -map.circles[i + 1] / 100, map.circles[i + 2] / 100, 'pole', { top: 6.5 });
  // crowned road, kerbs that a wheel climbs over about 30 cm, level crossings
  const crown = (x) => .07 * (1 - (x / ROAD) ** 2), crossing = (y) => Math.max(smooth(145.6, 146.1, y) * (1 - smooth(158.9, 159.4, y)), smooth(299.6, 300.1, y) * (1 - smooth(312.9, 313.4, y)));
  const old = (x, y) => { const a = Math.abs(x); if (a < 4.5) return crown(x); const road = a < ROAD ? crown(x) : 0; return road + (.158 - road) * smooth(4.5, 4.84, a) * (1 - crossing(y)); }, g = P.ground = ground(P);
  w.base = (x, z) => { const y = -z; if (Math.abs(x) >= 9.3 || y < -27 || y > 361.5) return g(x, y); const k = Math.min(1, Math.max(0, Math.min(y + 27, 361.5 - y))); return k >= 1 ? old(x, y) : old(x, y) * k + g(x, y) * (1 - k); };
  // sea walls: a railing on top, a wall below it for whoever is in the water; a bridge or a dock leaves through a gap, the sand has neither
  for (const { a, b, open } of EDGES) { if (open === 3) continue; const l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < .05) continue; const nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, put = (t, kind, o) => w.poly([[a[0], -a[1]], [b[0], -b[1]], [b[0] + nx * t, -b[1] - ny * t], [a[0] + nx * t, -a[1] - ny * t]], kind, o); if (!open) put(.56, 'rail', { lo: -.6, hi: 1.3, brk: 1 }); put(6, 'wall', { lo: -30, hi: open ? -.5 : -.2 }); }
  return w;
}
