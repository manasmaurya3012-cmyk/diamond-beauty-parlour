// The city as data: streets, blocks, buildings, trees, lamps, parked cars. No graphics in here, so the map, the physics and the tools all read the same plan.
// Metres. x = east, y = north (three.js z is -y). The hand-built brick street keeps its place on x = 0, y -26..361.
import { stations } from './line.js';
import { FAC } from './facades.js';
import * as FAR from './far.js';
import { lane } from './lane.js';
import * as BAY from './bay.js';
import * as I from './isles.js';
import { gatePlan } from './land.js';
import { isle, dist, sand, SAND, WORLD, inland, beachAt as near0 } from './coast.js';
export const rng = (a) => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const SEA = -2.4, KERB = .15;
const L = Object.fromEntries(FAC.map((f, i) => [f.name, i])), fh = (l) => FAC[l].th / FAC[l].ny, B = { shops0: 0, shops1: 1, shops2: 2, plate: 3, lobby: 4, house: 5, rustic: 6, service: 7 };
export const COLS = [-555, -445, -335, -225, -115, 0, 115, 225, 335, 445], CW = [8, 6.5, 6.5, 6.5, 6.5, 0, 6.5, 6.5, 6.5, 8];
export const ROWS = [-394, -290, -186, -46, 152.5, 306.5, 372, 541, 640, 745, 850, 955], RH = [8, 5, 5, 5, 4.2, 4.2, 8, 6.5, 5, 5, 5, 8];
// road on x = 0 changes width: [left kerb, right kerb] at a given y
export const mid = (y) => y < -186 ? [-6.5, 6.5] : y < 364 ? [-4.8, 4.8] : [-8.5, 14.5];
export const OLDB = [];   // footprints of the hand-built houses: x0, y0, x1, y1, height
{ const l = [[-26, 8, 11.5], [-18, 6.5, 11.3], [-11.5, 9, 14.9], [8.5, 8.5, 11.5], [17, 6.6, 11.3], [23.6, 6.6, 11.3], [30.2, 9.5, 14.9], [51.7, 8.5, 11.5], [60.2, 6.8, 14.7], [67, 10, 11.5], [77, 6.6, 11.3], [83.6, 9, 14.9], [92.6, 8, 11.5], [100.6, 6.5, 11.3], [107.1, 9, 14.9], [127.1, 8.5, 11.5], [135.6, 10.4, 11.3], [159, 9, 14.9], [168, 6.6, 11.3], [185.6, 9, 11.5], [194.6, 6.8, 14.7], [201.4, 8.5, 11.5], [209.9, 9, 14.9], [218.9, 6.6, 11.3], [225.5, 9, 14.9], [234.5, 6.6, 11.3], [252.1, 9, 11.5], [261.1, 6.8, 14.7], [267.9, 8.5, 11.5], [276.4, 9, 14.9], [285.4, 6.6, 11.3], [292, 8, 14.9], [313, 12, 19.8], [325, 12, 14.7], [337, 12, 18], [349, 12, 16]]; for (const [y, w, h] of l) OLDB.push([-22, y, -9, y + w, h]);
  const r = [[-26, 9.5, 18.2], [-16.5, 6.8, 14.7], [-9.7, 9, 18.2], [-.7, 11, 19.8], [10.3, 8.5, 21.6], [18.8, 6.8, 14.7], [25.6, 9.5, 18.2], [35.1, 12, 19.8], [47.1, 9, 18.2], [56.1, 6.8, 14.7], [62.9, 6.8, 14.7], [69.7, 9.5, 21.6], [79.2, 9.5, 18.2], [88.7, 6.8, 14.7], [95.5, 9, 18.2], [104.5, 11, 19.8], [115.5, 8.5, 21.6], [124, 6.8, 14.7], [130.8, 9.5, 18.2], [140.3, 5.7, 19.8], [159, 12, 19.8], [171, 9, 18.2], [180, 6.8, 14.7], [186.8, 9.5, 18.2], [196.3, 9, 14.9], [205.3, 11, 19.8], [216.3, 6.8, 14.7], [223.1, 9, 21.6], [232.1, 12, 19.8], [244.1, 9, 18.2], [253.1, 6.8, 14.7], [259.9, 9.5, 18.2], [269.4, 9, 14.9], [278.4, 11, 19.8], [289.4, 10.6, 14.7], [313, 12, 21.3], [325, 12, 18], [337, 12, 23.6], [349, 12, 18]]; for (const [y, w, h] of r) OLDB.push([9, y, 22, y + w, h]);
  for (const y of [137, 159, 313]) for (const [x, a, b] of [[22, 14.5, 14.5], [33, 17.9, 14.5], [44, 14.5, 14.5]]) OLDB.push([x, y, x + 11, y + 9, a], [-x - 11, y, -x, y + 9, b - (x !== 33 ? 3.3 : 0)]); }

export function plan() {
  const R0 = rng(77); let own = null; const R = () => (own || R0)();      // own: the bay rolls its own dice, so the first city stays as it was
  const pick = (a) => a[R() * a.length | 0], U = (a, b) => a + R() * (b - a);
  const P = { marksB: [], slabs: [], lawns: [], hex: [], blds: [], trees: [], lamps: [], signals: [], props: [], cars: [], marks: [], blocks: [], nodes: [], edges: [], stands: [], people: [], clear: [], stalls: [] };
  const slab = (pts, o = {}) => P.slabs.push({ pts, ...o }), rc = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
  // rounded kerb corners
  const round = (x0, y0, x1, y1, r = 3) => { const o = []; for (const [cx, cy, a] of [[x1 - r, y0 + r, -90], [x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180]]) for (let k = 0; k < 4; k++) { const t = (a + k * 30) * Math.PI / 180; o.push([cx + r * Math.cos(t), cy + r * Math.sin(t)]); } return o; };
  // ---------------- buildings: a stack of prisms. e: per edge 1 = street side, 0 = blind party wall
  const HUE = { red: [[1, 1, 1], [.92, .86, .84], [1.05, .98, .9]], dark: [[1, 1, 1], [1.2, .95, .85], [.85, .88, .92]], pale: [[1, 1, 1], [.92, .88, .82], [1.05, .98, .88]], tawny: [[1, 1, 1], [.9, .86, .84], [1.08, 1.02, .92]], limestone: [[1, 1, 1], [.94, .95, .96], [1.05, 1, .92]], whitehousing: [[1, 1, 1], [.92, .9, .86]], stonegrid: [[1, 1, 1], [.95, .9, .84]] }, WHITE = [1, 1, 1];
  const bld = (o) => { o.seed = R(); o.tint ||= pick(HUE[o.style] || [WHITE]); o.L = L[o.style]; if (o.base) o.B = B[o.base]; P.blds.push(o); return o; };
  const tall = (style, floors, base = 4.5, par = .7) => base + floors * fh(L[style]) + par;
  // simple block of flats / offices with an optional stepped top
  const block = (x0, y0, x1, y1, style, floors, base, o = {}) => bld({ pts: rc(x0, y0, x1, y1), rect: 1, style, base, tiers: [{ z0: 0, h: tall(style, floors) }], floors, cornice: 1, ...o });
  const tower = (x0, y0, x1, y1, style, h, base, o = {}) => { const f = fh(L[style]), T = [], w = x1 - x0, d = y1 - y0, n = o.steps ?? (R() < .5 ? 1 : R() < .6 ? 2 : 3); let z = 0, a = 0; for (let i = 0; i < n; i++) { const top = 4.5 + Math.round((h * [1, .62, .42][n - 1] + (h - h * [1, .62, .42][n - 1]) * (n > 1 ? i / (n - 1) : 0)) / f) * f + .7; T.push({ z0: z, h: top, in: a }); z = top; a += Math.min(w, d) * U(.09, .15); } return bld({ pts: rc(x0, y0, x1, y1), rect: 1, style, base, tiers: T, cornice: n > 1 ? .6 : .4, tank: R() < .35, ...o }); };
  const busy = [], free = (x0, y0, x1, y1) => !busy.some((b) => x0 < b[2] - .1 && x1 > b[0] + .1 && y0 < b[3] - .1 && y1 > b[1] + .1), claim = (...b) => busy.push(b); for (const b of OLDB) claim(...b);

  // ---------------- landmarks and the named buildings round them (positions follow the reference photos)
  P.tower = { x: -280, y: 230, r: 29, base: 52, top: 380, tip: 494 }; claim(-316, 194, -244, 266);
  const wf = (cx, cy, w, h, top, o) => { claim(cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2); const f = fh(L.stonegrid), q = (k) => 4.5 + Math.round(h * k / f) * f; bld({ pts: rc(cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2), rect: 1, style: 'stonegrid', base: 'lobby', tiers: [{ z0: 0, h: q(.42) }, { z0: q(.42), h: q(.72), in: w * .07 }, { z0: q(.72), h: q(1) + .6, in: w * .14 }], cornice: .3, copper: top, tint: WHITE, ...o }); };
  wf(-383, 20, 50, 150, 'dome'); wf(-394, 118, 48, 186, 'pyramid'); wf(-402, -112, 46, 118, 'flat'); wf(-498, 230, 46, 110, 'pyramid');
  const named = (x0, y0, x1, y1, style, h, base, o) => { claim(x0, y0, x1, y1); return tower(x0, y0, x1, y1, style, h, base, o); };
  named(-212, 178, -176, 222, 'banded', 196, 'lobby', { steps: 1, noold: 1 }); named(-160, 236, -126, 272, 'black', 190, 'lobby', { steps: 1, noold: 1 }); named(-150, -110, -122, -76, 'black', 250, 'lobby', { steps: 1, noold: 1, tint: [1.2, 1.45, 1.7] }); named(-158, -24, -130, 6, 'whitepiers', 236, 'rustic', { steps: 3, noold: 1 }); named(-214, -112, -180, -76, 'blueglass', 170, 'lobby', { steps: 1, noold: 1 }); named(-214, 24, -168, 74, 'whitepiers', 74, 'plate', { steps: 1 }); named(-212, 100, -178, 142, 'limestone', 120, 'plate', { steps: 3, noold: 1 }); named(-318, 60, -286, 120, 'limestone', 60, 'rustic', { steps: 2 }); named(-280, 50, -240, 110, 'tawny', 46, 'rustic', { steps: 1 }); claim(-272, 118, -236, 190); named(-318, -30, -240, 20, 'limestone', 96, 'rustic', { steps: 2 });
  named(-84, 14, -34, 32, 'whitehousing', 72, 'rustic', { steps: 1, noold: 1, tint: WHITE }); named(34, 28, 58, 52, 'tawny', 58, 'rustic', { steps: 2, noold: 1 });
  named(-86, 491, -42, 530, 'browngrid', 92, 'lobby', { steps: 1, tint: WHITE, cornice: .15, noshade: 1 });
  { claim(22, 384, 72, 466); block(22, 384, 72, 466, 'limestone', 17, 'plate', { tint: WHITE, awning: [.03, .16, .10], sign: 'UMBER & CO', cornice: 1.4 }); claim(22, 468, 66, 530); block(22, 468, 66, 530, 'limestone', 12, 'plate', { tint: [.96, .93, .9], awning: [.03, .16, .10], cornice: 1.2 }); }
  { claim(26, 552, 58, 590); block(26, 552, 58, 590, 'dark', 14, 'shops1', { tint: [1.35, .95, .85], cornice: 1.4 }); claim(19, 690, 33, 704); bld({ pts: rc(19, 690, 33, 704), rect: 1, style: 'pale', base: 'rustic', tiers: [{ z0: 0, h: 58 }, { z0: 58, h: 68, in: 1.5 }], lantern: 1, cornice: 1, tint: [1.05, 1.02, .95] }); }
  const ty = 560, tx = -15, tan = .466, wy = 628; P.wedge = { pts: [[tx, wy], [tx - (wy - ty) * tan, wy], ...[0, 1, 2, 3, 4, 5].map((k) => { const a = Math.PI + .42 + (Math.PI - .42) * k / 5; return [tx - 1.75 + 1.75 * Math.cos(a), ty + 3.2 + 1.75 * Math.sin(a)]; })], tip: [tx, ty] }; claim(tx - 34, ty, tx, wy);
  P.arch = { x: 0, y: -58 };

  // ---------------- streets as a graph, for traffic, signals and paint. ring: 1 a junction on the shore road, 2 only a bend of it. v: 1 north-south, 0 east-west, 2 slanting; ux, uy: the direction
  const id = {}; I.NODES.forEach(([x, y, a, b, o, ring, sig], k) => { if (o) id[o[0] + ',' + o[1]] = k; const old = o && o[0] === 5; P.nodes.push({ i: o ? o[0] : 40, j: o ? o[1] : 40, x, y, a: old && (o[1] === 2 || o[1] === 3) ? 5 : a, b, ring, sig: sig || o && !ring && o[0] > 0 && o[0] < 9 && o[1] > 0 && o[1] < 11 && !(o[0] === 5 && (o[1] === 3 || o[1] === 6)), out: [] }); });
  for (const [a, b, w, v, r] of I.EDGES) { const A = P.nodes[a], B_ = P.nodes[b], l = Math.hypot(B_.x - A.x, B_.y - A.y), k = P.edges.length; P.edges.push({ a, b, w, v, l, ux: (B_.x - A.x) / l, uy: (B_.y - A.y) / l, ring: r === 1, deck: r > 1 ? r - 1 : 0, quiet: v > 0 && Math.abs(A.x) < 1 && A.y > -50 && A.y < 310 && B_.y > A.y, old: A.i < 40 && B_.i < 40 }); A.out.push(k); B_.out.push(k); }
  const H = { id, claim, free, block, bld, tall, rc, slab, round, pick, U, R, tower, busy }; FAR.lots(P, H);

  // ---------------- blocks
  const inset = 4;
  const rowOf = (x0, y0, x1, y1, face, zone, ends) => {      // terrace of narrow lots; face 'n','s','e','w'
    const v = face === 'e' || face === 'w', a0 = v ? y0 : x0, a1 = v ? y1 : x1; let a = a0, k = 0; const n = []; while (a < a1 - .5) { let w = U(...zone.w); if (a1 - a - w < zone.w[0] * .8) w = a1 - a; n.push([a, a + w]); a += w; }
    n.forEach(([p, q], i) => {
      const r = v ? [x0, p, x1, q] : [p, y0, q, y1]; if (!free(...r)) { r[v ? 1 : 0] += .01; if (!free(...r)) return; } const st = zone.pick(R, k++), fl = Math.round(U(...st.f)), E = [0, 0, 0, 0], F = { s: 0, e: 1, n: 2, w: 3 }[face]; E[F] = 1; if (i === 0 && ends[0]) E[v ? 0 : 3] = 1; if (i === n.length - 1 && ends[1]) E[v ? 2 : 1] = 1; E[(F + 2) % 4] = .5;
      block(...r, st.s, fl, st.b[R() * st.b.length | 0], { e: E, cornice: st.c ?? 1, tank: fl > 4 && R() < .5, escape: st.esc && R() < .55 ? F : -1, awning: /shops/.test(st.b[0]) && R() < .5 ? pick([[.42, .06, .05], [.05, .20, .13], [.09, .22, .35], [.30, .27, .20], [.07, .07, .08]]) : 0, tint: st.t });
    });
  };
  const S = (s, f, b, o = {}) => ({ s, f, b, ...o }), SH = ['shops0', 'shops1', 'shops2'];
  const Z = {
    village: { w: [7.5, 13], pick: (r) => { const q = r(); return q < .3 ? S('red', [3, 5], [...SH, 'house'], { esc: 1 }) : q < .62 ? S('dark', [3, 6], [...SH, 'service'], { esc: 1 }) : q < .8 ? S('pale', [4, 6], SH, { esc: 1 }) : q < .93 ? S('tawny', [5, 8], ['rustic', 'shops1']) : S('limestone', [4, 6], ['plate']); } },
    square: { w: [16, 24], pick: () => S('red', [3, 4], ['house'], { c: .8, t: [.70, .60, .58] }) },
    flat: { w: [14, 26], pick: (r) => { const q = r(); return q < .34 ? S('limestone', [7, 13], ['plate', 'rustic'], { c: 1.3 }) : q < .55 ? S('tawny', [9, 15], ['rustic', 'shops1']) : q < .72 ? S('dark', [6, 11], SH, { c: 1.3 }) : q < .88 ? S('pale', [8, 14], ['shops0', 'shops2']) : S('stonegrid', [9, 14], ['lobby']); } },
    mixed: { w: [11, 22], pick: (r) => { const q = r(); return q < .22 ? S('red', [4, 7], [...SH, 'house'], { esc: 1 }) : q < .42 ? S('dark', [4, 8], SH, { esc: 1 }) : q < .58 ? S('tawny', [8, 15], ['rustic', 'shops0']) : q < .72 ? S('whitehousing', [9, 18], ['rustic', 'lobby']) : q < .86 ? S('pale', [5, 10], SH) : S('browngrid', [8, 16], ['lobby']); } },
  };
  const ring = (x0, y0, x1, y1, z) => { const d = Math.min(18, (y1 - y0) / 2), e = Math.min(18, (x1 - x0) / 3); if (y1 - y0 < 30) { rowOf(x0, y0, x1, y1, 's', z, [1, 1]); return; } rowOf(x0, y0, x1, y0 + d, 's', z, [1, 1]); rowOf(x0, y1 - d, x1, y1, 'n', z, [1, 1]); if (y1 - y0 > 2 * d + 9) { rowOf(x0, y0 + d, x0 + e, y1 - d, 'w', z, [0, 0]); rowOf(x1 - e, y0 + d, x1, y1 - d, 'e', z, [0, 0]); } };
  const TOWERS = ['blueglass', 'black', 'stonegrid', 'whitepiers', 'banded', 'limestone', 'tawny', 'browngrid'];
  const towers = (x0, y0, x1, y1, lo, hi) => { const nx = Math.max(1, Math.round((x1 - x0) / 46)), ny = Math.max(1, Math.round((y1 - y0) / 50)); for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const w = (x1 - x0) / nx, d = (y1 - y0) / ny, a = x0 + i * w, b = y0 + j * d, g = 2.5, r = [a + (i ? g : 0), b + (j ? g : 0), a + w - (i < nx - 1 ? g : 0), b + d - (j < ny - 1 ? g : 0)]; if (!free(...r)) { const q = [r[0] + 6, r[1] + 6, r[2] - 6, r[3] - 6]; if (!free(...q)) continue; r.splice(0, 4, ...q); } const st = pick(TOWERS), h = lo + (hi - lo) * R() ** 1.6; tower(...r, st, h, pick({ blueglass: ['lobby'], black: ['lobby'], banded: ['lobby', 'plate'], limestone: ['plate', 'rustic'], tawny: ['shops0', 'rustic'], stonegrid: ['lobby', 'plate'], whitepiers: ['plate', 'lobby'], browngrid: ['lobby', 'shops2'] }[st])); } };
  const blockAt = (x0, y0, x1, y1, fill, o = {}) => { slab(o.pts || round(x0, y0, x1, y1), o.slab); P.blocks.push({ x0, y0, x1, y1, walk: o.walk !== false, pts: o.pts }); fill?.(x0 + (o.iw ?? inset), y0 + (o.is ?? inset), x1 - (o.ie ?? inset), y1 - (o.in ?? inset)); };
  const jr = ROWS.map((y, j) => [y, RH[j]]).filter((_, j) => j !== 6);
  for (let i = 0; i < COLS.length - 1; i++) for (let j = 0; j < jr.length - 1; j++) {
    const y0 = jr[j][0] + jr[j][1], y1 = jr[j + 1][0] - jr[j + 1][1], cy = (y0 + y1) / 2, x0 = i === 5 ? mid(cy)[1] : COLS[i] + CW[i], x1 = i === 4 ? mid(cy)[0] : COLS[i + 1] - CW[i + 1], cx = (x0 + x1) / 2, inner = i === 4 || i === 5; if (inner && j >= 2 && j <= 6) continue;
    if (i === 0 && y0 < 150) { blockAt(x0, y0, x1, y1, null); park(x0 + 5, y0 + 5, x1 - 5, y1 - 5, .016); } else if (y0 > 640 && inner) blockAt(x0, y0, x1, y1, (...r) => ring(...r, Z.flat)); else if (y0 > 640 && Math.abs(cx) < 300) blockAt(x0, y0, x1, y1, (...r) => towers(...r, 70, 235)); else if (y0 > 540 && Math.abs(cx) < 240) blockAt(x0, y0, x1, y1, (...r) => ring(...r, Z.flat)); else if (cx < -120 && cx > -560 && y0 > -200 && y1 < 540) blockAt(x0, y0, x1, y1, (...r) => towers(...r, y0 > 300 ? 50 : 60, y0 > 300 ? 120 : 165)); else if (y0 > 300 && Math.abs(cx) < 260) blockAt(x0, y0, x1, y1, (...r) => ring(...r, Z.flat));
    else if (y0 < -186 && Math.abs(cx) < 230) blockAt(x0, y0, x1, y1, (...r) => ring(...r, Z.village)); else if (R() < .16) { blockAt(x0, y0, x1, y1, null); park(x0 + 5, y0 + 5, x1 - 5, y1 - 5); } else blockAt(x0, y0, x1, y1, (...r) => (R() < .3 ? towers(...r, 45, 110) : ring(...r, Z.mixed)));
  }
  function park(x0, y0, x1, y1, dens = .012) { const w = 2.2, mx = (x0 + x1) / 2, my = (y0 + y1) / 2; for (const r of [[x0, y0, mx - w, my - w], [mx + w, y0, x1, my - w], [x0, my + w, mx - w, y1], [mx + w, my + w, x1, y1]]) { P.lawns.push({ pts: round(...r, 5) }); const n = (r[2] - r[0]) * (r[3] - r[1]) * dens; for (let k = 0; k < n; k++) P.trees.push([U(r[0] + 3, r[2] - 3), U(r[1] + 3, r[3] - 3), R() * 3 | 0, U(.85, 1.35), R()]); } for (let k = -2; k <= 2; k++) { P.lamps.push([mx + 2.9, my + k * (y1 - y0) / 6 + 1.5]); P.props.push(['bench', mx - 1.9, my + k * (y1 - y0) / 6, Math.PI / 2]); } }

  // --- the blocks the hand-built street stands in: only what it does not have yet
  for (const s of [-1, 1]) {
    const X = (a, b) => s > 0 ? [a, b] : [-b, -a], sl = (a, y0, b, y1) => { const [p, q] = X(a, b); slab(rc(p, y0, q, y1)); }, row = (a, y0, b, y1, f, z, e) => { const [p, q] = X(a, b); rowOf(p, y0, q, y1, s < 0 && f === 'e' ? 'w' : f, z, e); };
    sl(4.96, -41, 108.5, -26); sl(22, -26, 108.5, 148.3); sl(9.3, 146, 22, 148.3); for (const [a, b] of [[145.66, 146], [146, 148.3], [156.7, 159], [159, 159.34], [299.66, 300], [300, 302.3], [310.7, 313], [313, 313.34]]) sl(4.96, a, 9.3, b); row(9, -38, 104.5, -26, 's', Z.square, [1, 1]); row(86.5, -26, 104.5, 128, 'e', Z.village, [0, 0]); row(55, 128, 104.5, 146, 'n', Z.village, [1, 1]);
    sl(9.3, 156.7, 22, 159); sl(22, 156.7, 108.5, 302.3); sl(9.3, 300, 22, 302.3); row(55, 159, 104.5, 177, 's', Z.village, [1, 1]); row(22, 282, 104.5, 298, 'n', Z.village, [1, 1]); row(86.5, 177, 104.5, 282, 'e', Z.village, [0, 0]);
    sl(9.3, 310.7, 22, 313); sl(22, 310.7, 108.5, 364); sl(4.96, 338.7, 9.3, 364); sl(9.3, 361, 22, 364); row(55, 313, 104.5, 330, 's', Z.village, [1, 1]); row(22, 344, 104.5, 361, 'n', Z.flat, [1, 1]);
    P.blocks.push({ x0: s > 0 ? 9 : -108.5, y0: -41, x1: s > 0 ? 108.5 : -9, y1: 148.3, walk: false, part: s }, { x0: s > 0 ? 9 : -108.5, y0: 156.7, x1: s > 0 ? 108.5 : -9, y1: 302.3, walk: false, part: s }, { x0: s > 0 ? 9 : -108.5, y0: 310.7, x1: s > 0 ? 108.5 : -9, y1: 364, walk: false, part: s });
    // streets on both sides of the square and the houses beyond them
    const [p, q] = X(77, 108.5); blockAt(p, -181, q, -51, (a, b, c, d) => { rowOf(a, b, c, d, s > 0 ? 'w' : 'e', Z.village, [1, 1]); });
  }
  // --- square with the arch
  blockAt(-66, -181, 66, -51, null, { slab: { hex: 1 } }); P.square = [-66, -181, 66, -51];
  for (const s of [-1, 1]) { const q = (a, b, c, d) => P.lawns.push({ pts: s > 0 ? round(a, b, c, d, 6) : round(-c, b, -a, d, 6) }); q(23, -99, 60, -58); q(26, -174, 60, -108); for (const [x, y, k] of [[26.5, -62, 1], [32, -71, 0], [27, -79, 2], [34, -89, 1], [38, -64, 0], [47, -70, 1], [55, -62, 2], [40, -80, 1], [52, -84, 0], [44, -95, 2], [57, -94, 1], [30, -113, 0], [42, -117, 1], [54, -113, 2], [33, -132, 2], [48, -134, 0], [57, -146, 1], [36, -152, 1], [46, -166, 0], [30, -169, 2]]) P.trees.push([s * x, y, k, U(1.6, 2.2), s > 0 ? U(.62, 1) : U(.5, 1)]); }
  for (const [x, y] of [[-15.5, -77], [16, -79], [-24, -98], [25, -99], [-16, -122], [16, -122], [-22, -146], [22, -146], [-30, -64], [30, -64], [-12, -170], [12, -170], [-4.6, -95.5], [11.5, -86]]) P.lamps.push([x, y]);
  for (const s of [-1, 1]) for (let k = 0; k < 8; k++) P.props.push(['bench', s * 24.3, -170 + k * 8, s * Math.PI / 2]); P.props.push(['cart', -33, -61, .3], ['cart', 31, -104, -1.4]);
  // --- wide junction in front of the wedge
  blockAt(14.5, 380, 108.5, 534.5, (a, b, c, d) => { rowOf(72, 384, 104.5, 402, 's', Z.flat, [0, 1]); rowOf(86.5, 402, 104.5, 512, 'e', Z.flat, [0, 0]); rowOf(66, 512, 104.5, 530.5, 'n', Z.flat, [0, 1]); }, { iw: 7.5 });
  blockAt(-108.5, 380, -38, 534.5, (a, b) => { rowOf(-104.5, 512, -88, 530, 'n', Z.flat, [1, 0]); rowOf(-104.5, 476, -90, 512, 'w', Z.flat, [0, 0]); }); { const g = round(-103, 385, -44, 470, 8); P.lawns.push({ pts: g }); for (let k = 0; k < 26; k++) P.trees.push([U(-100, -48), U(390, 466), R() * 3 | 0, U(.8, 1.3), R()]); for (let k = 0; k < 6; k++) P.lamps.push([-41.2, 388 + k * 15]); }
  P.island = [[-9.2, 399], [-8.5, 401], [-8.5, 531], [-10, 532.5], [-20, 532.5], [-22, 530], [-26, 470], [-25, 430], [-19, 412], [-11.5, 399.6]]; slab(P.island); P.blocks.push({ x0: -26, y0: 399, x1: -8.5, y1: 532, walk: false });
  const wk = (y) => tx - 4.4 - (y - ty) * tan; slab([[-11, 551], [-11, 635], [wk(635), 635], [wk(552.5), 552.5], [-13.4, 549.4], [-11.8, 549.4]]); P.blocks.push({ x0: -56, y0: 549, x1: -11, y1: 635, walk: false });
  { const pts = [[-108.5, 547.5], [-29.5, 547.5], [-28.4, 549.5], [wk(633) - 13.2, 633], [wk(633) - 15, 635], [-108.5, 635]]; slab(pts); P.blocks.push({ x0: -108.5, y0: 547.5, x1: -28, y1: 635, walk: false }); const q = (y) => wk(y) - 17.6; const pr = (y0, y1, style, fl, base) => bld({ pts: [[-104.5 + 22, y0], [q(y0), y0], [q(y1), y1], [-104.5 + 22, y1]], style, base, tiers: [{ z0: 0, h: tall(style, fl) }], cornice: 1.2, e: [y0 < 552 ? 1 : 0, 1, y1 > 630 ? 1 : 0, 0] }); pr(551.5, 578, 'limestone', 11, 'plate'); pr(578, 604, 'tawny', 13, 'shops0'); pr(604, 631, 'pale', 10, 'shops2'); rowOf(-104.5, 551.5, -82.5, 631, 'w', Z.flat, [1, 1]); }
  blockAt(14.5, 547.5, 108.5, 635, (a, b, c, d) => ring(a, b, c, d, Z.flat), { iw: 7.5 });
  // --- the first city reached further than its island does now: what would stand in the sea or on the new shore road goes
  { const gone = (x, y) => I.CUT.some((c) => x > c[0] - 6.4 && x < c[2] + 6.4 && y > c[1] - 4.9 && y < c[3] + 4.9), mid_ = (p) => gone(p.reduce((a, q) => a + q[0], 0) / p.length, p.reduce((a, q) => a + q[1], 0) / p.length); for (const k of ['blds', 'slabs', 'lawns']) P[k] = P[k].filter((o) => o.keep || !mid_(o.pts)); P.blocks = P.blocks.filter((b) => !gone((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2)); for (const k of ['trees', 'lamps']) P[k] = P[k].filter((o) => !gone(o[0], o[1])); P.props = P.props.filter((o) => !gone(o[1], o[2])); const left = busy.filter((b) => !gone((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) || P.blds.some((o) => o.keep && Math.abs(o.pts[0][0] - b[0]) < .1 && Math.abs(o.pts[0][1] - b[1]) < .1)); busy.splice(0, busy.length, ...left); }
  Object.assign(H, { blockAt, ring, rowOf, towers, park, Z }); own = rng(2024); FAR.more(P, H); BAY.build(P, H); own = null; P.marks.push(...P.marksB);

  // ---------------- paint, signals, kerbside things
  const q = (x0, y0, x1, y1, c) => P.marks.push([[x0, y0], [x1, y0], [x1, y1], [x0, y1], c]), line = (a, b, w, c) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / d * w / 2, ny = (b[0] - a[0]) / d * w / 2; P.marks.push([[a[0] - nx, a[1] - ny], [b[0] - nx, b[1] - ny], [b[0] + nx, b[1] + ny], [a[0] + nx, a[1] + ny], c]); };
  const dash = (a, b, w, c, on = 3, off = 6) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let t = 0; t + on < d; t += on + off) { const f = (s) => [a[0] + (b[0] - a[0]) * s / d, a[1] + (b[1] - a[1]) * s / d]; line(f(t), f(t + on), w, c); } };
  P.nodes.forEach((n, k) => {
    if (n.ring === 2) return; const old = n.i === 5 && n.j >= 4 && n.j <= 5, dirs = n.out.filter((e) => !P.edges[e].ring && !P.edges[e].deck && P.edges[e].v < 2 || n.i === 5 && P.edges[e].v < 2).map((e) => { const E = P.edges[e], s = E.a === k ? 1 : -1; return E.v ? [0, s] : [Math.sign(E.ux) * s, 0]; }); if (old) return;
    const main = n.i === 5 && n.j === 6;
    for (const [dx, dy] of dirs) {
      if (dy) { if (main && dy > 0) continue; const w = main ? 4.8 : n.a, cx = main ? 0 : n.x, y = n.y + dy * (n.b + (main ? -1 : 1.2)), x0 = cx - w + .4; for (let x = x0; x < cx + w - .5; x += 1.1) q(x, Math.min(y, y + dy * 3), x + .55, Math.max(y, y + dy * 3), 0); if (!main) q(dy > 0 ? cx - w + .3 : cx + .1, y + dy * 4.2 - .2, dy > 0 ? cx - .1 : cx + w - .3, y + dy * 4.2 + .2, 0); }
      else { const h = n.b, x = n.x + dx * (n.a + 1.2); for (let y = n.y - h + .4; y < n.y + h - .5; y += 1.1) q(Math.min(x, x + dx * 3), y, Math.max(x, x + dx * 3), y + .55, 0); q(x + dx * 4.2 - .2, dx > 0 ? n.y + .1 : n.y - h + .3, x + dx * 4.2 + .2, dx > 0 ? n.y + h - .3 : n.y - .1, 0); }
    }
    if (n.sig) { n.light = n.i < 40 ? (n.i * 7 + n.j * 3) % 5 / 5 : k * 3 % 5 / 5; for (const [dx, dy] of dirs) P.signals.push({ x: n.x - dx * (n.a + 1.1) + dy * -(n.a + 1.1) * -1 * (dx ? 0 : 1) * -1, y: n.y - dy * (n.b + 1.1), dx, dy, n: k }); }
  });
  // signal poles: far right corner seen from each approach, arm reaching over the road
  P.signals = P.signals.map((s) => { const n = P.nodes[s.n], fx = -s.dx, fy = -s.dy, rx = fy, ry = -fx; return { x: n.x + fx * (n.a + .9) + rx * (n.a + .9), y: n.y + fy * (n.b + .9) + ry * (n.b + .9), yaw: Math.atan2(-fx, fy), axis: s.dy ? 1 : 0, ph: n.light, arm: Math.min(8, (s.dy ? n.a : n.b) + 1) }; });
  { const ph = .15; P.nodes[id['5,6']].light = ph; P.signals.push({ x: -10.4, y: 402.6, yaw: 0, axis: 1, ph, arm: 11 }, { x: 16.4, y: 392, yaw: 0, axis: 1, ph, arm: 9 }, { x: 16, y: 362.6, yaw: Math.PI, axis: 1, ph, arm: 8, flip: 1 }, { x: -39.4, y: 382, yaw: 0, axis: 1, ph, arm: 9, flip: 1 }, { x: -9.6, y: 530.4, yaw: 0, axis: 1, ph: .5, arm: 9 }); }
  // paler stone bands in the square
  { const c = [0, -108], ring = (r, w) => { for (let k = 0; k < 40; k++) { const a = k / 40 * 6.2832, b = (k + 1) / 40 * 6.2832, p = (r, t) => [c[0] + r * Math.cos(t), c[1] + r * Math.sin(t)]; P.marks.push([p(r, a), p(r + w, a), p(r + w, b), p(r, b), 4]); } }; ring(13, .9); ring(20.5, 1.3); for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6 + .26, u = [Math.cos(a), Math.sin(a)]; line([c[0] + u[0] * 14, c[1] + u[1] * 14], [c[0] + u[0] * 20.5, c[1] + u[1] * 20.5], .7, 4); } for (const x of [-8.6, 8.6]) line([x, -64], [x, -97], 1.0, 4); }
  for (const [y, k, s] of [[392, 1, .3], [399, 0, .1], [408, 3, .5], [415, 4, .2], [424, 2, .7], [436, 1, .9]]) P.cars.push([-36.8, y, 0, k, s]); P.cars.push([-20.6, 405, .2, 1, .02], [-28.6, 398, -.16, 1, .02], [-31.5, 411, -.06, 0, .02], [-28.4, 446, -.02, 3, .5], [-6.2, 462, 0, 4, .3], [12.9, 412, 0, 4, .6], [12.9, 428, 0, 0, .1], [12.9, 437, 0, 1, .8]);
  // main avenue: green cycle lane and lane lines like the photo
  for (let y = 384; y < 398; y += 3.2) P.marks.push([[-.9, y], [1.3, y], [1.3, y + 1.6], [-.9, y + 1.6], 2]); q(-.9, 398, 1.3, 532, 2); for (const x of [-1.05, 1.45]) dash([x, 384], [x, 532], .14, 0, 1.4, 1.6); q(-.9, 562, 1.3, 632, 2); for (const x of [-4.8, 5.2, 9.6]) dash([x, 404], [x, 530], .13, 0); for (const x of [-4.8, 5.2, 9.6]) dash([x, 564], [x, 630], .13, 0); line([-2.3, 370.5], [-9.7, 387], .24, 0); line([-4.3, 371.6], [-9.6, 383], .24, 0); line([-9.6, 383], [-17, 391], .24, 0); line([-26.6, 430], [-17, 391], .24, 0); line([-37.4, 388], [-24, 372], .22, 0); line([-31.8, 400], [-29.6, 384], .2, 0); dash([-32, 404], [-32, 530], .13, 0); for (let k = 0; k < 18; k++) q(-8.1 + k * 1.24, 535.5, -7.5 + k * 1.24, 539, 0); for (const [x, y] of [[-20, 379], [-7.9, 383], [.2, 420], [.2, 480]]) P.marks.push([[x - .9, y], [x + .9, y], [x + .9, y + 2.2], [x - .9, y + 2.2], 3]);
  const off = (n, e, d) => n.ring === 2 ? 0 : (e.v === 1 ? n.b : e.v === 0 ? n.a : Math.max(n.a, n.b)) + d;
  for (const e of P.edges) {
    own = e.old ? null : (P.bayR ||= rng(41)); const a = P.nodes[e.a], b = P.nodes[e.b]; if (e.quiet || e.deck || (a.i === 5 && b.i === 5 && a.y === 372)) continue; const old = !e.v && (a.j === 4 || a.j === 5) && Math.min(Math.abs(a.x), Math.abs(b.x)) < 1;
    const f0 = off(a, e, 6), f1 = off(b, e, 6), len = e.l - f0 - f1, p = [a.x + e.ux * f0, a.y + e.uy * f0], r = [b.x - e.ux * f1, b.y - e.uy * f1], at = (t, s, d) => [p[0] + e.ux * t + e.uy * s * d, p[1] + e.uy * t - e.ux * s * d], yaw = Math.atan2(-e.ux, e.uy); if (len < 1) continue;
    for (const o of [-.12, .12]) line(at(0, 1, o), at(len, 1, o), .1, 1); if (e.w > 6) for (const s of [-1, 1]) dash(at(0, s, e.w - 2.3), at(len, s, e.w - 2.3), .1, 0, 1.2, 4.5);
    // parked cars, trees, lamps, bins on both kerbs
    for (const s of [-1, 1]) {
      if (e.w >= 4.9) { let t = U(4, 9); while (t < len - (b.ring === 2 ? 3 : 7)) { if (R() < .72) { const k = R(), [x, y] = at(t, s, e.w - 1.12); P.cars.push([x, y, s > 0 ? yaw : yaw + Math.PI, k < .3 ? 0 : k < .55 ? 1 : k < .72 ? 2 : k < .84 ? 3 : 4, R()]); } t += U(7.0, 9.8); } }
      const ok = (x, y) => !(e.v && a.i === 5 && y > 370 && y < 545); let k = R() * 3 | 0; for (let t = 2; t < len - 1; t += U(8, 11)) { const [x, y] = at(t, s, e.w + .95); if (!ok(x, y) && x < 0) continue; k++; if (old && Math.abs(x) < 24) continue; if (k % 3 === 0) P.lamps.push([x, y, 1, Math.atan2(e.ux * s, -e.uy * s)]); else if (R() < .78) P.trees.push([x, y, R() * 3 | 0, U(.75, 1.05), R(), 1]); else P.props.push([pick(['can', 'hydrant', 'can', 'box']), x, y, 0]); }
    }
  }
  own = null; delete P.bayR;
  // people standing about
  for (const [x, y, n] of [[-12, 404, 14], [-13, 418, 9], [-16, 440, 8], [17.5, 386, 14], [18.5, 398, 14], [18, 410, 10], [18, 420, 9], [18, 432, 7], [18, 445, 8], [-43, 384, 6], [-13, 551.6, 3]]) for (let k = 0; k < n; k++) P.stands.push([x + U(-1, 1) * (x < -11 ? 2.4 : 1.6), y + U(-1, 1) * 6, R() * 6.28]); for (let k = 0; k < 46; k++) { const a = R() * 6.28, r = 10 + 20 * R(); P.stands.push([Math.cos(a) * r, -102 + Math.sin(a) * r * 1.5, R() * 6.28]); }
  for (const [x, y, a] of [[4.6, -99, 2], [5.4, -98.6, 5], [6.6, -103.5, .3], [7.5, -101, 3], [8.6, -104.4, .1], [3.2, -92, 3], [9.4, -98, 1], [6.2, -93, 3.4], [-4.2, -94, 3], [-6, -90, .4], [-7.5, -91, 5], [10.6, -94, 2.2]]) P.stands.push([x, y, a]);
  P.stands = P.stands.filter(([x, y], i) => Math.hypot(x - P.arch.x, y - P.arch.y) > 13 && !P.lamps.some((l) => Math.hypot(l[0] - x, l[1] - y) < .7) && !P.stands.slice(0, i).some((q) => Math.hypot(q[0] - x, q[1] - y) < .8));
  stations(P); { const inn = (r, x, y, e = 0) => x > r[0] - e && x < r[2] + e && y > r[1] - e && y < r[3] + e, no = (x, y) => !P.wells.some((w) => inn(w.r, x, y, .7) || inn(w.pad, x, y, 1.5)); P.marks = P.marks.filter((m) => { const x = (m[0][0] + m[2][0]) / 2, y = (m[0][1] + m[2][1]) / 2; return !P.wells.some((w) => inn(w.r, x, y, .1)); }); P.trees = P.trees.filter(([x, y]) => no(x, y)); P.lamps = P.lamps.filter(([x, y]) => no(x, y)); P.props = P.props.filter(([, x, y]) => no(x, y)); P.stands = P.stands.filter(([x, y]) => no(x, y)); }
  lane(P);
  // nothing may stand in a road mouth, on a drive-in or in front of the arch
  const g = ground(P), up = (x, y) => g(x, y) > .1 && !P.clear.some((c) => Math.hypot(c[0] - x, c[1] - y) < c[2]); P.trees = P.trees.filter(([x, y, , , , st]) => up(x, y) && !(st && Math.abs(x) < 17 && y > -60 && y < -36)); P.lamps = P.lamps.filter(([x, y]) => up(x, y) && !(Math.abs(x) < 9 && y > -60 && y < -36)); P.props = P.props.filter(([, x, y]) => up(x, y)); P.stands = P.stands.filter(([x, y]) => up(x, y));
  P.cars = P.cars.filter(([x, y, yaw]) => { const s = Math.sin(yaw), c = Math.cos(yaw); return ![[-2.5, -.8], [2.5, -.8], [-2.5, .8], [2.5, .8], [0, 0]].some(([f, d]) => g(x - s * f + c * d, y + c * f + s * d) > .02) && !P.nodes.some((n) => n.ring < 2 && Math.abs(n.x - x) < n.a + 6 && Math.abs(n.y - y) < n.b + 6); }); P.cars.push(...P.lot.map(([x, y, yaw, k, s]) => [x, y, yaw, k, s, 1]));
  gatePlan(P); return P;
}
// ground height; the kerb is a short ramp so wheels can climb it. A pavement may be cut into several pieces: only its outer edges (e) are kerbs
export function ground(P) {
  const C = 16, G = new Map(), key = (a, b) => a * 4099 + b; for (const s of P.slabs) { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of s.pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } s.box = [x0, y0, x1, y1]; for (let a = Math.floor(x0 / C); a <= Math.floor(x1 / C); a++) for (let b = Math.floor(y0 / C); b <= Math.floor(y1 / C); b++) { const k = key(a, b); let l = G.get(k); if (!l) G.set(k, l = []); l.push(s); } }
  return (x, y) => {
    const k = isle(x, y); if (k <= 0) { const d = x < WORLD.x0 + 1200 && y > 300 ? dist(x, y) : -99; if (k === 0) { if (d < SAND.w && !inland(x, y)) return Math.min(.10, sand(d)); } else return d > -SAND.out && near0(x, y) ? sand(d) : -9; }
    let m = 0; for (const s of G.get(key(Math.floor(x / C), Math.floor(y / C))) || []) { const b = s.box; if (x < b[0] || x > b[2] || y < b[1] || y > b[3]) continue; let d = 9; const p = s.pts, e = s.e; for (let i = 0; i < p.length && d > 0; i++) { const q = p[(i + 1) % p.length], ex = q[0] - p[i][0], ey = q[1] - p[i][1], l = Math.hypot(ex, ey) || 1, t = ((y - p[i][1]) * ex - (x - p[i][0]) * ey) / l; if (!e || e[i]) d = Math.min(d, t); else if (t < -1e-3) d = -1; } if (d > 0) { d = Math.min(1, d / .3); m = Math.max(m, KERB * d * d * (3 - 2 * d)); } } return m; };
}
