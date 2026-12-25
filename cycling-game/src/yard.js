// The rebuilt part of the container port as data: which boxes stand where, and what throws shadows. No graphics in here.
// SEC: the part of the quay (north coordinate) that has the new cranes, ship, boxes and floor. The rest still has the old shapes.
import { rng, KERB } from './plan.js';
export const SEC = { x0: 400, x1: 763, y0: -1522, y1: -1284 }, inSec = (y) => y > SEC.y0 && y < SEC.y1;
export const SHIP = { x: 382.4, y: -1405, L: 104, B: 16, D: 9.5, col: [.012, .085, .100], name: 0, line: 3, house: 150, bays: [41, 54.9, 68.8, 82.7, 96.6, 110.5, 124.4, 138.3, 187] };
export const PLANT = { x: 884, y: -1519, W: 36, D: 13, pts: [[853.5, -1448.5], [853.5, -1565.5], [855.5, -1566.2], [901, -1534.6], [941.5, -1516], [941.5, -1448.5]], stacks: [[866, -1514, 64, 2.6], [873.5, -1532, 50, 2.0]] };
// paint: linear colour, the shipping line it belongs to (8 and more: no name), dark letters
export const PAINT = [[[.250, .038, .026], 0], [[.020, .070, .185], 1], [[.010, .125, .130], 2], [[.420, .130, .022], 3], [[.500, .490, .450], 4, 1], [[.030, .105, .060], 5], [[.430, .270, .030], 6, 1], [[.090, .240, .340], 7], [[.170, .055, .036], 8], [[.130, .036, .040], 9], [[.260, .265, .260], 10], [[.040, .045, .060], 11], [[.300, .080, .030], 12]];
export const TEU = 6.058 / 12.192, STD = 2.591 / 2.896, HC = 2.896;
// a box: [x, y, height, length (1: 40 feet), height (1: high cube), paint, name 0..15, age, seed, turned]
const box = (R, x, y, z, len, hc, p) => { const q = PAINT[p]; return [x, y, z, len, hc ? 1 : STD, p, R() < .72 ? q[1] : 8 + R() * 8 | 0, Math.min(1, R() ** 1.5 * 1.05), R(), R() < .5 ? 1 : 0]; };
const pick = (R) => { const q = R(); return q < .66 ? R() * 8 | 0 : 8 + R() * 5 | 0; };
export function yard(P) {
  const B = P.bay, R = rng(4711); B.boxes = []; B.cast = []; B.cols = [];
  for (const [x, y] of B.heaps) { if (!inSec(y)) continue; const lift = B.rtg.some((q) => q[0] === x && Math.abs(q[1] - y) < 16), h0 = lift ? 4 : 2 + R() * 2.4;
    for (let b = 0; b < 4; b++) { const Y = y - 19.35 + b * 12.9, twin = R() < .28, h1 = Math.max(1, Math.min(5, Math.round(h0 + (R() - .5) * 2))); let own = pick(R); for (let a = 0; a < 9; a++) { if (R() < .06) continue; const X = x - 11.4 + a * 2.85, n = Math.max(1, h1 - (R() < .30 ? 1 : 0) - (R() < .12 ? 1 : 0)); if (R() < .45) own = pick(R); let z = KERB; for (let k = 0; k < n; k++) { const p = R() < .40 ? own : pick(R), hc = R() < .6; if (twin) for (const q of [-1, 1]) B.boxes.push(box(R, X, Y + q * 3.06, z, TEU, 0, q > 0 ? p : pick(R))); else B.boxes.push(box(R, X, Y, z, 1, hc, p)); z += twin || !hc ? 2.605 : 2.91; } B.cols.push([X, Y, z]); B.cast.push([[[X - 1.3, Y - 6.2], [X + 1.3, Y - 6.2], [X + 1.3, Y + 6.2], [X - 1.3, Y + 6.2]], z]); } } }
  const s = SHIP, sq = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; B.cast.push([[[s.x, s.y + s.L], [s.x - s.B, s.y + s.L - 28], [s.x - s.B, s.y - s.L], [s.x + s.B, s.y - s.L], [s.x + s.B, s.y + s.L - 28]], 7.5], [sq(s.x - s.B, s.y + s.L - 145, s.x + s.B, s.y + s.L - 34), 21], [sq(s.x - 13, s.y + s.L - 162, s.x + 13, s.y + s.L - 150), 30]);
  for (const [x, y, r] of B.tanks) if (x > 860 && x < 930 && y < -1450) B.cast.push([Array.from({ length: 12 }, (_, k) => [x + Math.cos(k / 12 * 6.283) * r, y + Math.sin(k / 12 * 6.283) * r]), 15]);
  for (const b of P.blocks) if (b.walk && Math.abs(b.x0 - 452.6) < .5) b.inset = 1.4; for (const b of P.blocks) if (b.x0 === 851 && b.y0 < -1560) { b.walk = false; b.loop = [[852.3, -1447.3], [852.3, -1567], [856, -1567.8], [902, -1535.8], [942.7, -1517.2], [942.7, -1447.3]].reverse(); }      // people keep to the pavement, outside the fence
  const near = (x, y) => x > 398 && x < 459 && inSec(y); P.trees = P.trees.filter((t) => !near(t[0], t[1])); P.props = P.props.filter((t) => !near(t[1], t[2]));      // no street trees between the cranes and the stacks
}
