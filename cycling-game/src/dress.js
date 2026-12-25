// Which kind of building stands on which lot. The plan gives lots, heights and street sides and stays as it is; here every plain house gets one of the ten kinds (types.js),
// matched to its island and turned to its street: brownstones, brick flats and stone or glass towers in the old city, tall offices in Business Bay, small stucco houses and hotels at the beach
// and the marina, sheds in the port. Houses that belong to somebody (police, bank, school...) and three slanting ones keep their old walls; behind the big screens stand plain flush offices.
import { yard } from './yard.js';
import { K } from './arch.js';
import { MODELS } from './types.js';
import { rng, frame } from './models.js';
import { crowns } from './towers.js';
import { isle, dist } from './coast.js';
const RED = [[.36, .125, .080], [.42, .16, .10], [.30, .105, .075], [.40, .19, .13]], BRN = [[.34, .20, .14], [.27, .15, .11], [.40, .25, .18]], TAN = [[.60, .50, .38], [.66, .58, .46], [.52, .42, .30], [.70, .66, .58]], PNT = [[.70, .67, .60], [.52, .55, .55], [.62, .55, .44], [.34, .37, .38], [.66, .46, .36]], STO = [[.60, .54, .44], [.55, .52, .47], [.66, .61, .52]], CORN = [[.05, .09, .075], [.07, .05, .04], [.36, .33, .27], [.16, .06, .04], [.05, .06, .07]];
const STONE = [[.56, .50, .41], [.62, .58, .50], [.50, .43, .33], [.46, .36, .28], [.60, .60, .57]], FRAME = [[.62, .59, .53], [.70, .69, .65], [.52, .46, .38], [.44, .43, .41]], TRIM = [[.60, .55, .45], [.66, .63, .56], [.46, .42, .36]];
const HOTELS = ['THE PALMETTO', 'HOTEL MARLOWE', 'SEABRIGHT INN', 'THE CORMORANT', 'BAYARD HOUSE', 'HOTEL SOLANA', 'THE TIDEWATER', 'WHITECAP HOTEL', 'THE AVALINE', 'HOTEL DORADO', 'THE GULFSTREAM ROOMS', 'MARINER HOUSE'], SHEDS = ['PIER 14  COLD STORAGE', 'EASTBANK FREIGHT CO', 'HARBOR LINE LOGISTICS', 'PIER 9  BONDED STORES', 'TIDEWATER CARGO', 'BLUE ANCHOR SHIPPING'];
export function dress(P) {
  const R = rng(4096), pick = (a) => a[R() * a.length | 0], rc = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], B = P.bay, out = [], S4 = 'senw';
  const put = (b, model, o) => { Object.assign(b, { model, awning: 0, escape: -1, tank: false, copper: 0, lantern: 0 }, o); b.vol = MODELS[model].vol(b); b.tiers = b.vol.map((q) => ({ z0: q[4], h: q[6] })); out.push(b); return b; };
  // the side with the door: a street side (e = 1); where all four are free the one nearest to a road, in a row the longer one
  const seg = (x, y) => { let m = 1e9; for (const e of P.edges) { const a = P.nodes[e.a], u = Math.max(0, Math.min(e.l, (x - a.x) * e.ux + (y - a.y) * e.uy)), d = Math.hypot(x - a.x - e.ux * u, y - a.y - e.uy * u) - e.w; if (d < m) m = d; } return m; };
  const side = (b, long = 1) => { const p = b.pts; let best = 's', m = 1e9; for (let i = 0; i < 4; i++) { if (b.e && b.e[i] !== 1) continue; const q = p[(i + 1) % 4], x = (p[i][0] + q[0]) / 2, y = (p[i][1] + q[1]) / 2, l = Math.hypot(q[0] - p[i][0], q[1] - p[i][1]), v = seg(x, y) - l * (long ? .25 : .05); if (v < m) { m = v; best = S4[i]; } } return best; };
  // a wall that carries a big screen must stay where it is
  const ads = (b) => (P.ads || []).some((a) => { const [x0, y0] = b.pts[0], [x1, y1] = b.pts[2]; return a.x > x0 - .6 && a.x < x1 + .6 && a.y > y0 - .6 && a.y < y1 + .6 || (a.f === 'e' || a.f === 'w') && Math.min(Math.abs(a.x - x0), Math.abs(a.x - x1)) < .6 && a.y + a.w / 2 > y0 && a.y - a.w / 2 < y1 || (a.f === 's' || a.f === 'n') && Math.min(Math.abs(a.y - y0), Math.abs(a.y - y1)) < .6 && a.x + a.w / 2 > x0 && a.x - a.w / 2 < x1; });
  const named = (b) => { const [a, , c] = b.pts; return P.places.some((p) => p.r && a[0] > p.r[0] - 1 && a[1] > p.r[1] - 1 && c[0] < p.r[2] + 1 && c[1] < p.r[3] + 1); };
  // ---- the eight houses that were built first, on the lots they were shown on
  const at = (x, y) => P.blds.find((b) => b.rect && x > b.pts[0][0] && x < b.pts[2][0] && y > b.pts[0][1] && y < b.pts[2][1]);
  put(at(594, -1083), 'glass', { H: 196, front: 's', look: 0, seed: .31, pad: 1, base: 'lobby' }); put(at(771, -1083), 'deco', { H: 172, front: 's', seed: .52, base: 'lobby' }); put(at(876, -1083), 'grid', { H: 112, front: 's', seed: .23, base: 'lobby' });
  put(at(150, 560), 'brown', { front: 's', look: 0, seed: .37, base: '' }); put(at(200, 560), 'flats', { front: 's', floors: 6, seed: .61, base: 'shops0' }); put(at(-791, 767), 'miami', { front: 's', look: 0, seed: .44, floors: 3, name: 'CORALINE HOTEL', base: 'shops0' });
  const SHOWN = new Set(out);
  { const a = at(-840, 766), b = at(-814, 766); P.blds.splice(P.blds.indexOf(b), 1); a.pts = rc(-848, 755, -808, 775); put(a, 'resort', { H: 62, front: 's', seed: .7, name: 'THE BREAKWATER BAY', base: 'lobby' }); }
  // ---- port: every hall becomes a shed, its docks where the yard is
  B.halls.forEach((h, i) => { const b = { pts: rc(h[0], h[1], h[2], h[3] - 1), rect: 1, seed: h[4], e: [1, 1, 1, 1], style: 'red', L: 0 }, first = h[0] > 850 && h[0] < 860 && h[1] < -1200 && h[1] > -1210; P.blds.push(b); put(b, 'ware', { H: first ? 9.6 : 8.6 + Math.round(h[4] * 53 % 1 * 4) * .9, front: first ? 's' : seg((h[0] + h[2]) / 2, h[1]) < seg((h[0] + h[2]) / 2, h[3]) ? 's' : 'n', look: first ? 1 : i % 4, name: first ? 'PIER 12  FREIGHT TERMINAL' : i % 4 === 1 ? SHEDS[(i >> 2) % 6] : '' }); });
  // ---- rows of flats: brick, trim, windows and cornice follow from the kind of wall the plan had
  const flats = (b, h) => { const s = b.style, q = R(), n = Math.max(2, Math.round((h - 5.5) / 3.15)), T = s === 'red' ? [K.RED, RED] : s === 'dark' ? q < .6 ? [K.DARK, BRN] : [K.RED, RED] : s === 'pale' || s === 'tawny' ? q < .62 ? [K.PALE, TAN] : q < .8 ? [K.PLASTER, PNT] : [K.RED, RED] : s === 'limestone' ? q < .7 ? [K.STONE, STO] : [K.PALE, TAN] : q < .5 ? [K.PALE, TAN] : [K.PLASTER, PNT]; const [k, L] = T, stone = k === K.STONE, r = R(), corn = stone ? 'stone' : r < .48 ? 'metal' : r < .82 ? 'brick' : 'stone';
    put(b, 'flats', { front: side(b), floors: n, brick: [k, pick(L)], trim: k === K.PLASTER ? [.70, .68, .62] : pick(TRIM), win: stone ? pick([0, 3, 3]) : n < 7 && R() < .3 ? 2 : pick([0, 1, 3, 0]), corn, cornc: pick(CORN), fr: R() < .45 ? [.06, .065, .07] : [.62, .60, .54], barrel: n > 4 && R() < .42 ? 1 : 0, esc: k === K.STONE || R() < .4 ? 0 : 1, base: 'shops0' }); };
  // ---- something tall. L, W: front and depth; row: neighbours stand against it
  const high = (b, h, biz, i = 99) => { const front = side(b, 0), F = frame({ ...b, front }), { L, W } = F, m = Math.min(L, W), row = b.e && b.e.some((v) => v !== 1), C = []; const can = (w, k, o) => { if (w > 0) C.push([w, k, o]); };
    if (!row && L >= 25 && W >= 20 && h >= 58) can(biz ? 3 : 1.6, 'glass', { look: R() * 4 | 0 }); if (!row && m >= 22 && h >= 62) can(biz ? 1.5 : 2.6, 'deco', { stone: pick(STONE) }); if (!row && m >= 19 && h > 24 && h < 170) can(1.6, 'grid', { stone: pick(FRAME) });
    const step = !row && m > 21 && R() < .45 ? .45 + R() * .3 : 0; can(1.2, 'slab', { v: 0, step }); can(1.0, 'slab', { v: 1, step }); if (h < 130) can(biz ? .5 : 2.0, 'slab', { v: 2 }); if (!row && m > 18 && h > 40) can(biz ? 1.8 : 1.1, 'slab', { v: 3 }); if (!row && h > 20 && h < 150) can(biz ? .6 : .5, 'slab', { v: 4 }); can(1.1, 'slab', { v: 5, step });
    let q; if (i < 13) { const w = ['glass', 'deco', 'glass', 'slab5', 'deco', 'slab3', 'glass', 'slab0', 'deco', 'glass', 'grid', 'slab3', 'slab5'][i]; q = C.find((c) => c[1] + (c[2].v ?? '') === w || c[1] === w); } if (!q) { let s = R() * C.reduce((a, c) => a + c[0], 0); q = C.find((c) => (s -= c[0]) < 0) || C[0]; }
    put(b, q[1], { H: h, front, base: q[1] === 'slab' && (q[2].v === 2 || q[2].v === 1) ? 'shops0' : 'lobby', barrel: R() < .4 ? 1 : 0, ...q[2] }); };
  // ---- the beach and the marina
  let hotel = 0; const small = (b, h) => { const front = side(b, 0), { L, W } = frame({ ...b, front }), n = Math.max(1, Math.min(3, b.floors || 1)), shop = /shops/.test(b.base), nm = () => hotel < HOTELS.length && R() < .3 ? HOTELS[hotel++] : '';
    if (h > 22 && L >= 12 && W >= 11) { if (L >= 13.9 && R() < .75) put(b, 'resort', { H: Math.max(h, 24), front, name: L > 18 ? nm() : '', base: 'lobby' }); else put(b, 'slab', { v: 4, H: h, front, base: 'lobby' }); return; }
    if (n >= 3 && L >= 11 && W >= 10) { put(b, 'miami', { front, look: R() * 9 | 0, floors: Math.min(5, b.floors || 3), name: L > 12.5 ? nm() : '', base: 'shops0' }); return; }
    const q = R(); put(b, 'villa', { front, v: shop ? 2 : n > 1 && q < .34 ? 3 : q < .62 ? 1 : 0, look: R() * 9 | 0, floors: n, base: shop ? 'shops0' : 'house' }); };
  // the lots nearest to the sand carry some tall hotels
  { const L = P.blds.filter((b) => { if (b.model || !b.rect || isle(b.pts[0][0], b.pts[0][1]) !== 0 || named(b)) return false; const w = b.pts[2][0] - b.pts[0][0], d = b.pts[2][1] - b.pts[0][1]; return Math.max(w, d) >= 14 && Math.min(w, d) >= 12 && w < 34; }).map((b) => [dist((b.pts[0][0] + b.pts[2][0]) / 2, (b.pts[0][1] + b.pts[2][1]) / 2), b]).sort((a, b) => a[0] - b[0]).slice(0, 44); L.forEach(([, b], i) => { if (i % 3 === 0) b.tall = 26 + (R() * 7 | 0) * 3.3; }); }
  const towers = new Map(B.towers.map((b, i) => [b, i]));
  for (const b of [...P.blds]) {
    if (b.model || b.arch) continue; const keep = !b.rect || b.terrace || b.sign || b.heli || named(b); if (keep) { if (b.B < 4) b.B = 4; continue; } const flat = ads(b); const h = b.tall || b.tiers.at(-1).h, [x0, y0] = b.pts[0], [x1, y1] = b.pts[2], w = x1 - x0, d = y1 - y0, m = Math.min(w, d), I = isle((x0 + x1) / 2, (y0 + y1) / 2), beach = I === 0, mar = I === 5, ti = towers.get(b);
    if (m < 5) continue; if (flat && h < 58) { flats(b, h); continue; } if (flat) { b.flat = 1; put(b, 'slab', { v: pick([0, 1, 1, 1]), step: 0, H: h, front: side(b, 0), base: 'shops0' }); continue; } if (beach || mar) { small(b, h); continue; }
    if (ti !== undefined) { high(b, h, 1, ti); continue; } const modern = /glass|black|banded|whitepiers|grid|whitehousing/.test(b.style), s = side(b), F = frame({ ...b, front: s });
    if (m >= 11 && (h > 46 || !b.floors || modern && h > 20)) { high(b, h, 0); continue; }
    if (h > 11 && h < 19.5 && F.L >= 5.2 && F.W >= 11 && F.W < 30 && F.e.filter((v) => v === 1).length === 1 && (b.base === 'house' ? R() < .85 : R() < .16)) { put(b, 'brown', { front: s, look: R() * 5 | 0, base: 'house' }); continue; }
    flats(b, h);
  }
  // helicopters land on the approved tower and on one more of the tall glass ones
  { const g = out.filter((b) => b.model === 'glass' && !b.pad && b.H > 120); if (g[2]) g[2].pad = 1;
    // the tall ones become towers of their own kind; the three that were shown first, those with a pad and those behind a big screen stay as they are
    crowns(out.filter((b) => b.H >= 58 && !b.pad && !b.flat && b.rect && /^(slab|grid|deco|glass)$/.test(b.model) && !SHOWN.has(b) && !(b.e && b.e.some((v) => v !== 1))), (b, k) => { b.model = k; b.vol = MODELS[k].vol(b); b.tiers = b.vol.map((q) => ({ z0: q[4], h: q[6] })); });
    for (const b of out) if (b.pad && b.model === 'glass') { const F = frame(b), { L, W } = F, c = L * .58, h = 9 + Math.round((b.H * .8 - 9) / 4) * 4; b.padAt = [...F.P((c + L) / 2, -W * .5 + .7), h + 4.72]; } }
  const G = new Map(); for (const b of out) { const v = b.vol[0]; for (let i = Math.floor((v[0] - 1) / 40); i <= Math.floor((v[2] + 1) / 40); i++) for (let j = Math.floor((v[1] - 1) / 40); j <= Math.floor((v[3] + 1) / 40); j++) { const k = i + ',' + j; if (!G.has(k)) G.set(k, []); G.get(k).push(v); } }
  const inn = (x, y) => (G.get(Math.floor(x / 40) + ',' + Math.floor(y / 40)) || []).some((v) => x > v[0] - .5 && x < v[2] + .5 && y > v[1] - .5 && y < v[3] + .5); P.trees = P.trees.filter((t) => !inn(t[0], t[1])); B.palms = B.palms.filter((t) => !inn(t[0], t[1]));
  for (const b of out) for (const [t, x, y, z, w, h, f, bg, fg, o] of MODELS[b.model].signs?.(b) || []) P.signs.push({ t, x, y, z, w, h, f, bg, fg, ...o }); yard(P); return out;
}
