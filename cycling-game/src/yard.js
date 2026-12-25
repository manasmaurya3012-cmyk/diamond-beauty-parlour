// The rebuilt part of the container port as data: which boxes stand where, and what throws shadows. No graphics in here.
// SEC: the quay, from its south end to its north end.
import { rng, KERB } from './plan.js';
export const SEC = { x0: 400, x1: 763, y0: -1708, y1: -1264 };
// ships. L half length, B half width, D height of the deck; name, line: lettering; house: where the bridge stands and bays: middles of the rows of boxes, in metres from the bow; tops: how high they are stacked;
// gang: where the gangway starts; ropes: [x, metres from the bow, bollard]. The last one lies at anchor in the west.
const S13 = (n) => Array.from({ length: n }, (_, i) => 41 + i * 13.9);
export const SHIPS = [
  { x: 382.4, y: -1405, L: 104, B: 16, D: 9.5, col: [.012, .085, .100], name: 0, line: 3, house: 150, bays: [...S13(8), 187], tops: [3, 4, 5, 6, 5, 6, 5, 6, 4], gang: 133, ropes: [[5, 5, -1287], [5.4, 7, -1272], [11.5, 14, -1302], [14.6, 27, -1347], [14.8, 200, -1467], [14.8, 205, -1512], [13.5, 207.4, -1527], [12.5, 207.4, -1512]] },
  { x: 385.6, y: -1602, L: 74, B: 13, D: 8.6, col: [.150, .026, .022], name: 1, line: 2, house: 107, bays: S13(5), tops: [3, 4, 5, 5, 4], gang: 93, ropes: [[4, 5, -1512], [4.4, 7, -1527], [9.2, 14, -1527], [11.8, 27, -1602], [11.8, 141, -1617], [11.8, 145, -1692], [10.6, 147.4, -1692], [9.6, 147.4, -1707]] },
  { x: -1130, y: -560, yaw: .9, L: 92, B: 15, D: 9.5, col: [.018, .045, .130], name: 2, line: 1, house: 134, bays: S13(7), tops: [3, 5, 5, 6, 5, 6, 4] }];
// where cranes stand and which rows of boxes they serve (numbered through all ships); the truck loops under them
export const HOME = [[-1488, [8]], [-1425.4, [6, 7]], [-1369.8, [2, 1]], [-1310, []], [-1582.9, [10, 9]], [-1624.6, [13, 12]]], LOOPS = [[-1508, -1300, 7], [-1692, -1534, 5]];
// fence round the yard, open where the gates are
export const FENCE = [[[455.7, -1708], [455.7, -1607.5]], [[455.7, -1592.5], [455.7, -1437.5]], [[455.7, -1422.5], [455.7, -1353.5]], [[455.7, -1338.5], [455.7, -1284], [472, -1263.2], [491.6, -1174.2], [526.8, -1119.2], [686, -1119.2]], [[714, -1119.2], [760.3, -1119.2], [760.3, -1343]], [[760.3, -1357], [760.3, -1627.5], [749, -1626.2], [562.5, -1716.3], [509.5, -1727.5], [476, -1723.8], [462.5, -1719.3], [455.7, -1708]]];
// south end of the yard at x
export const yLow = (x) => x < 562 ? -1712 : -1711 + (x - 562) * .483;
export const PARK = [];      // parked trailers: [x, y of the hitch, yaw, paint or -1, height]
for (const y of [-1541, -1571, -1289, -1319]) for (let k = 0; k < 7; k++) if ((k * 5 + (y * -1 | 0)) % 7) PARK.push([692 + k * 3.7, y + 7, 0, (k * 3 + (y * -1 | 0)) % 5 ? (k * 7 + (y * -1 | 0)) % 13 : -1]);
PARK.push([461.2, -1494, 0, 2], [464.8, -1494, 0, -1], [468.4, -1494, 0, 7], [461.2, -1330, 0, 0], [464.8, -1330, 0, -1]);
export const PLANT = { x: 884, y: -1519, W: 36, D: 13, pts: [[853.5, -1448.5], [853.5, -1565.5], [855.5, -1566.2], [901, -1534.6], [941.5, -1516], [941.5, -1448.5]] };
// the blocks of the factory area. floor: concrete; tanks come from the plan; lattice: [x, y, width, depth, floors]; rack: pipes [x0, x1, y]; stacks: chimneys [x, y, height, radius]; balls: gas spheres [x, y, r]; silos; flare; hall: workshop [x, y, w, d, h]; fence; steam
const sq4 = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], F4 = [5.5, 11, 16.5, 22];
export const LOTS = [
  { floor: PLANT.pts, plant: 1, lattice: [[924, -1509, 6.4, 6, [6, 12, 18, 24, 30]], [877, -1506, 5, 5, F4]], rack: [[857, 938, -1501]], stacks: [[866, -1514, 64, 2.6], [873.5, -1532, 50, 2.0]], steam: [[886.9, -1524, 25], [925.8, -1512, 37]], fence: [[[853.5, -1503], [853.5, -1565.5], [855.5, -1566.2], [901, -1534.6], [941.5, -1516], [941.5, -1448.5], [853.5, -1448.5], [853.5, -1491]]], signs: [[853.42, -1488], [853.42, -1508], [853.42, -1460]] },
  { floor: [[781, -1450.5], [834.4, -1450.5], [834.4, -1577.5], [812, -1595.5], [797.2, -1620.5], [781, -1624.8]], silos: [[804.5, -1583, 3.2, 17], [812.5, -1583, 3.2, 17]], park: [[784.5, -1588, 0, 3], [788.4, -1588, 0, -1], [792.3, -1588, 0, 9]] },
  { floor: [[960.6, -1450.6], [1034, -1450.6], [992.5, -1491.6], [960.6, -1506]], balls: [[970.5, -1461.5, 6.6], [987.5, -1461.5, 6.6], [1004.5, -1461.5, 6.6]], lattice: [[979, -1474, 5, 5, F4]], flare: [966, -1494, 46], rack: [[963, 1005, -1471.5]], steam: [[980.6, -1476.5, 29]], fence: [[[960.6, -1470], [960.6, -1450.6], [1034, -1450.6], [992.5, -1491.6], [960.6, -1506], [960.6, -1480]]], signs: [[960.52, -1457], [960.52, -1490]] },
  { floor: [[1075.6, -1230.6], [1149, -1230.6], [1118.5, -1260.5], [1086, -1314.5], [1075.6, -1341]], silos: [[1081, -1238, 3.7, 24], [1089.6, -1238, 3.7, 24], [1098.2, -1238, 3.7, 24], [1106.8, -1238, 3.7, 24]], conveyor: [[1128, -1238], [1079, -1238], 26.5], hall: [1088, -1252, 15, 24, 8], stacks: [[1081, -1296, 56, 2.2], [1081, -1310, 44, 1.8]], fence: [[[1075.6, -1282], [1075.6, -1230.6], [1149, -1230.6], [1118.5, -1260.5], [1086, -1314.5], [1075.6, -1341], [1075.6, -1294]]], signs: [[1075.52, -1240], [1075.52, -1300]] },
  { floor: sq4(960.6, -1429.4, 1054.4, -1230.6), rack: [[963, 1052, -1388]], lattice: [[1005.6, -1398, 3.4, 5, F4]], fence: [[[960.6, -1398], [960.6, -1429.4], [1054.4, -1429.4], [1054.4, -1381.5]], [[960.6, -1386], [960.6, -1381.5]]], steam: [[1006, -1400.5, 29]] },
  { floor: sq4(855.6, -1429.4, 939.4, -1230.6), rack: [[857, 938, -1327.8]], fence: [[[855.6, -1331.5], [855.6, -1310]], [[855.6, -1298], [855.6, -1279]], [[939.4, -1331.5], [939.4, -1279]]] },
  { floor: sq4(781, -1429.4, 834.4, -1230.6) }, { floor: sq4(960.6, -1209.4, 1054.4, -1120.6), fence: [[[960.6, -1184], [960.6, -1209.4], [1006.8, -1209.4]], [[960.6, -1172], [960.6, -1166]]] },
  { floor: sq4(855.6, -1209.4, 939.4, -1120.6), park: [[893, -1124, 0, 5], [896.8, -1124, 0, -1], [900.6, -1124, 0, 1], [904.4, -1124, 0, 12], [912, -1124, 0, -1], [915.8, -1124, 0, 6], [919.6, -1124, 0, 0]] }, { floor: sq4(781, -1209.4, 834.4, -1120.6) }];
// sheds whose loading doors get trailers: a point inside, the side, which doors
export const DOCKING = [[807, -1510, 's', [1, 2, 4]], [807, -1255, 's', [1, 4]], [807, -1355, 'n', [2, 3, 5]], [897, -1190, 'n', [1, 2, 4, 7, 9]]];
// paint: linear colour, the shipping line it belongs to (8 and more: no name), dark letters
export const PAINT = [[[.250, .038, .026], 0], [[.020, .070, .185], 1], [[.010, .125, .130], 2], [[.420, .130, .022], 3], [[.500, .490, .450], 4, 1], [[.030, .105, .060], 5], [[.430, .270, .030], 6, 1], [[.090, .240, .340], 7], [[.170, .055, .036], 8], [[.130, .036, .040], 9], [[.260, .265, .260], 10], [[.040, .045, .060], 11], [[.300, .080, .030], 12]];
export const TEU = 6.058 / 12.192, STD = 2.591 / 2.896, HC = 2.896;
// a box: [x, y, height, length (1: 40 feet), height (1: high cube), paint, name 0..15, age, seed, turned]
const box = (R, x, y, z, len, hc, p) => { const q = PAINT[p]; return [x, y, z, len, hc ? 1 : STD, p, R() < .72 ? q[1] : 8 + R() * 8 | 0, Math.min(1, R() ** 1.5 * 1.05), R(), R() < .5 ? 1 : 0]; };
const pick = (R) => { const q = R(); return q < .66 ? R() * 8 | 0 : 8 + R() * 5 | 0; };
export function yard(P) {
  const B = P.bay, R = rng(4711); B.lit.push([435, -1700, 34], [435, -1655, 34], [435, -1530, 34], [435, -1275, 34], [606, -1132, 34], [668, -1186, 34], [534, -1184, 34]); B.boxes = []; B.cast = []; B.cols = [];
  for (const [x, y] of B.heaps) { const lift = B.rtg.some((q) => q[0] === x && Math.abs(q[1] - y) < 16), h0 = lift ? 4 : 2 + R() * 2.4;
    for (let b = 0; b < 4; b++) { const Y = y - 19.35 + b * 12.9, twin = R() < .28, h1 = Math.max(1, Math.min(5, Math.round(h0 + (R() - .5) * 2))); let own = pick(R); for (let a = 0; a < 9; a++) { if (R() < .06) continue; const X = x - 11.4 + a * 2.85, n = Math.max(1, h1 - (R() < .30 ? 1 : 0) - (R() < .12 ? 1 : 0)); if (R() < .45) own = pick(R); let z = KERB; for (let k = 0; k < n; k++) { const p = R() < .40 ? own : pick(R), hc = R() < .6; if (twin) for (const q of [-1, 1]) B.boxes.push(box(R, X, Y + q * 3.06, z, TEU, 0, q > 0 ? p : pick(R))); else B.boxes.push(box(R, X, Y, z, 1, hc, p)); z += twin || !hc ? 2.605 : 2.91; } B.cols.push([X, Y, z]); B.cast.push([[[X - 1.3, Y - 6.2], [X + 1.3, Y - 6.2], [X + 1.3, Y + 6.2], [X - 1.3, Y + 6.2]], z]); } } }
  // empty boxes in the north, stacked higher and sorted by colour
  for (let a = 0; a < 12; a++) { if (a === 5 || a === 6) continue; const p = [7, 7, 7, 2, 2, 0, 0, 8, 8, 5, 5, 5][a], X = 566 + a * 2.62; for (let b = 0; b < 2; b++) { const Y = -1158 + b * 12.7, n = 4 + (R() * 2.4 | 0); let z = KERB; for (let k = 0; k < n; k++) { B.boxes.push(box(R, X, Y, z, 1, 0, R() < .85 ? p : pick(R))); z += 2.605; } B.cols.push([X, Y, z]); B.cast.push([[[X - 1.3, Y - 6.2], [X + 1.3, Y - 6.2], [X + 1.3, Y + 6.2], [X - 1.3, Y + 6.2]], z]); } }
  const sq = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; for (const s of SHIPS) if (!s.yaw) B.cast.push([[[s.x, s.y + s.L], [s.x - s.B, s.y + s.L - 28], [s.x - s.B, s.y - s.L], [s.x + s.B, s.y - s.L], [s.x + s.B, s.y + s.L - 28]], 7.5], [sq(s.x - s.B, s.y + s.L - s.house + 5, s.x + s.B, s.y + s.L - 34), 21], [sq(s.x - s.B * .8, s.y + s.L - s.house - 12, s.x + s.B * .8, s.y + s.L - s.house), 30]);
  for (const [x, y, r] of B.tanks) B.cast.push([Array.from({ length: 12 }, (_, k) => [x + Math.cos(k / 12 * 6.283) * r, y + Math.sin(k / 12 * 6.283) * r]), 15]);
  // people keep to the pavement, outside the fences. No street trees between the cranes and the stacks
  for (const b of P.blocks) { if (Math.abs(b.x0 - 452.6) < .5 && b.pts?.length > 12) { b.loop = inset(b.pts, 1.5); B.floor = inset(b.pts, .35); } if (b.x0 === 851 && b.y0 < -1560) { b.walk = false; b.loop = [[852.3, -1447.3], [852.3, -1567], [856, -1567.8], [902, -1535.8], [942.7, -1517.2], [942.7, -1447.3]].reverse(); } }
  const near = (x, y) => x > 398 && x < 459 && y > SEC.y0 && y < SEC.y1; P.trees = P.trees.filter((t) => !near(t[0], t[1])); P.props = P.props.filter((t) => !near(t[1], t[2]));
}
// a polygon made smaller by d on every side
export function inset(P, d) { let a = 0; P.forEach((p, i) => { const q = P[(i + 1) % P.length]; a += p[0] * q[1] - q[0] * p[1]; }); const s = Math.sign(a) * d, n = P.length, E = P.map((p, i) => { const q = P[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, u = (q[0] - p[0]) / l, v = (q[1] - p[1]) / l; return [p[0] - v * s, p[1] + u * s, u, v]; }); return E.map((e, i) => { const f = E[(i + n - 1) % n], k = f[2] * e[3] - f[3] * e[2]; if (Math.abs(k) < 1e-3) return [e[0], e[1]]; const t = ((e[0] - f[0]) * e[3] - (e[1] - f[1]) * e[2]) / k; return [f[0] + f[2] * t, f[1] + f[3] * t]; }); }
