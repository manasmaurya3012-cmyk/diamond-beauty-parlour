// THE rule of the map: buildings, streets, trees, cars, people and props stand on one of the six islands and nowhere else.
// Over the water there are only bridges, piers and docks, boats, and what flies. Everything that puts something into the world asks here first:
//   the lists of the plan (gate, called last in plan()), finished shapes (dry, dryAt: put() and stamp() of places.js, bayview.js, metro.js), things drawn many times (pools.js),
//   walls and floors (solid, called by physics.js), lamps (gate), and whoever turns up during the game (ashore: cars, bikes, people, animals).
// What is turned away is counted in REFUSED. tools/water.cjs looks at the finished world and has to find nothing.
import { isle, dist, beachAt, WAYS, DOCKS, PIER } from './coast.js';
export const REFUSED = {}, WATER = -2.1;      // everything lower than this is under water: foundations, piles, the sea bed
const no = (who) => { REFUSED[who] = (REFUSED[who] || 0) + 1; return false; };
// land, with s metres of grace for the thickness of the quay wall (the sand runs on until it is under water)
export const onLand = (x, y, s = 1.2) => { const d = dist(x, y); return d > 6 || d > -7 && (isle(x, y) >= 0 || d > -(beachAt(x, y) ? 3 : s)); };
const along = (b, x, y) => [(x - b.x) * b.ux + (y - b.y) * b.uy, Math.abs((x - b.x) * b.uy - (y - b.y) * b.ux)];
// on a bridge (m metres beyond its railing: towers and cables), on the pier, on a dock
export const onBridge = (x, y, m = .5) => WAYS.some((b) => { const [s, t] = along(b, x, y); return s > -9 && s < b.L + 9 && t < b.w + m; });
export const onPier = (x, y, m = .6) => { const s = PIER.x - x, t = Math.abs(y - PIER.y); return s > -8 && s < PIER.L + m && t < (s > PIER.L - PIER.head - m ? PIER.hw : PIER.w) + m || DOCKS.some((d) => { const [a, b] = along(d, x, y); return a > -3 && a < d.L + m && b < d.w + m + .3; }); };
// ships and yachts that lie still, with room for their lamps
export const MOORED = []; export const moor = (x, y, r) => { MOORED.push({ x, y, r }); };
const atBoat = (x, y) => MOORED.some((b) => Math.hypot(b.x - x, b.y - y) < b.r);
// may something of this kind be here? nothing given: solid land. bridge, pier: also their own strip. way: whatever moves or stands on a road or a deck. light: also lamps of moored boats. crane: port cranes, whose arms may reach over a ship that lies below. boat, air: anywhere
export const FREE = { boat: 1, air: 1, glow: 1 };
export const may = (x, y, kind) => FREE[kind] ? true : onLand(x, y) || (kind === 'bridge' ? onBridge(x, y, 26) : kind === 'pier' ? onPier(x, y) : kind === 'way' ? onBridge(x, y) || onPier(x, y) : kind === 'crane' ? atBoat(x, y) : kind === 'light' ? onBridge(x, y, 26) || onPier(x, y, 2) || atBoat(x, y) : false);
// a list, in place. at: gives the points [x, y] of an item that all have to be on land
export function gate(who, L, at = (q) => [q], kind) { let n = 0; for (const q of L) if (at(q).every((p) => may(p[0], p[1], kind)) || no(who)) L[n++] = q; L.length = n; return L; }
// a shape in world coordinates: triangles that hang over the water are cut away
export function dry(g, who, kind) {
  if (FREE[kind]) return g; const p = g.attributes.position.array, ix = g.index.array, n = p.length / 3, ok = new Uint8Array(n); let bad = 0; for (let i = 0; i < n; i++) { ok[i] = p[i * 3 + 1] < WATER || may(p[i * 3], -p[i * 3 + 2], kind) ? 1 : 0; if (!ok[i]) bad++; } if (!bad) return g;
  const o = []; for (let i = 0; i < ix.length; i += 3) if (ok[ix[i]] && ok[ix[i + 1]] && ok[ix[i + 2]]) o.push(ix[i], ix[i + 1], ix[i + 2]); else no(who); g.setIndex(o); return g;
}
// a shape that is put down many times: the matrices of the copies whose footprint is on land
export function dryAt(g, who, L, kind) {
  if (FREE[kind]) return L; const p = g.attributes.position.array; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < p.length; i += 3) if (p[i + 1] > -1) { x0 = Math.min(x0, p[i]); x1 = Math.max(x1, p[i]); z0 = Math.min(z0, p[i + 2]); z1 = Math.max(z1, p[i + 2]); }
  return L.filter((m) => { const e = m.elements; return [[x0, z0], [x1, z0], [x1, z1], [x0, z1]].every(([a, b]) => may(e[0] * a + e[8] * b + e[12], -(e[2] * a + e[10] * b + e[14]), kind)) || no(who); });
}
// a wall or a floor of the physics, by the middle of its box. o.sea: it belongs to a boat. Whatever ends at the water line is a quay wall or a pile
export const solid = (x0, z0, x1, z1, s) => s.sea || s.hi < -2.5 || s.h < -2.5 || s.hi !== undefined && s.hi < 1.5 && s.lo < -20 || onLand((x0 + x1) / 2, -(z0 + z1) / 2, 3.5) || onBridge((x0 + x1) / 2, -(z0 + z1) / 2, 26) || onPier((x0 + x1) / 2, -(z0 + z1) / 2, 2) || no('wall');
// for whoever turns up during the game: the spot itself, or the nearest one on land
export function ashore(who, x, y) { if (may(x, y, 'way')) return [x, y]; no(who); for (let r = 4; r < 3000; r *= 1.12) for (let i = 0; i < 24; i++) { const a = x + Math.sin(i / 24 * 6.2832) * r, b = y + Math.cos(i / 24 * 6.2832) * r; if (dist(a, b) > 5) return [a, b]; } return [0, 0]; }
// ---------------------------------------------------------------- the lists of the plan. Every list has to be named here; tools/water.cjs complains about one that is not
const P1 = (q) => [[q[0], q[1]]], P2 = (q) => [[q[1], q[2]]], XY = (q) => [[q.x, q.y]], R4 = (r) => [[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]], PTS = (q) => q.pts, BOX = (q) => R4([q[0] - q[2], q[1] - q[3], q[0] + q[2], q[1] + q[3]]), first = (q) => R4(q[0]);
const ring = (q) => q.pts.flatMap((p, i) => { const r = q.pts[(i + 1) % q.pts.length], n = Math.max(1, Math.ceil(Math.hypot(r[0] - p[0], r[1] - p[1]) / 12)); return Array.from({ length: n }, (_, k) => [p[0] + (r[0] - p[0]) * k / n, p[1] + (r[1] - p[1]) * k / n]); });
export const LISTS = { slabs: ring, lawns: ring, hex: ring, blds: ring, trees: P1, lamps: P1, signals: XY, props: P2, cars: P1, marks: (q) => q.slice(0, 4), marksB: (q) => q.slice(0, 4), blocks: (b) => b.pts || R4([b.x0, b.y0, b.x1, b.y1]), stands: P1, people: P1, clear: 0, stalls: P1, places: XY, signs: XY, lot: P1, bikes: P2, cycles: P1, parks: ring, masts: P1, lampsB: P1, doors: first, columns: first, pads: P1, pumps: P1, canopy: P1, ads: XY, wells: (w) => R4(w.r), metro: XY, square: 0, island: 0, nodes: 0, edges: 0, market: 0, ways: 0 };
export const BAY = { towers: ring, palms: P1, heaps: BOX, halls: R4, tanks: P1, lit: P1, rtg: P1, boxes: P1, cols: P1, cast: 0, floor: 0 };
const ROAD = { cars: 'way', bikes: 'way', cycles: 'way', lamps: 'way', marks: 'way', marksB: 'way', stands: 'way', people: 'way', props: 'way', places: 'way' };
export const roadKind = (k) => ROAD[k];
export function gatePlan(P) { for (const k in LISTS) if (LISTS[k] && P[k]) gate('plan.' + k, P[k], LISTS[k], ROAD[k]); for (const k in BAY) if (BAY[k] && P.bay?.[k]) gate('bay.' + k, P.bay[k], BAY[k]); }
