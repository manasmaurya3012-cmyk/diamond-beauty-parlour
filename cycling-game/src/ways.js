// The streets as cars see them: from junction to junction in one go. The bends of the shore road are points of a way, not junctions.
// way: { a, b, pts, w, quiet, deck, ring }; node.ways: the ways that start there. lanes(way, dir): the middle of the right-hand lane as a line of points
export function ways(P) {
  const N = P.nodes, E = P.edges, W = P.ways = [], done = new Set(), bend = N.map((n) => n.ring === 2 && n.out.length === 2); N.forEach((n) => { n.ways = []; });
  const go = (i, e) => { const pts = [[N[i].x, N[i].y]], o = { a: i, w: E[e].w, quiet: E[e].quiet, deck: E[e].deck, ring: E[e].ring, one: E[e] }; let j = i, k = e; for (;;) { done.add(k); const q = E[k]; j = q.a === j ? q.b : q.a; o.w = Math.min(o.w, q.w); o.deck ||= q.deck; pts.push([N[j].x, N[j].y]); if (!bend[j] || j === i) break; k = N[j].out.find((v) => v !== k); if (done.has(k)) break; } o.b = j; o.pts = pts; const X = pts.map((p) => p[0]), Y = pts.map((p) => p[1]); o.box = [Math.min(...X), Math.min(...Y), Math.max(...X), Math.max(...Y)]; const m = W.push(o) - 1; N[i].ways.push(m); N[j].ways.push(m); };
  N.forEach((n, i) => { if (!bend[i]) for (const e of n.out) if (!done.has(e)) go(i, e); }); N.forEach((n, i) => { if (bend[i] && !done.has(n.out[0])) go(i, n.out[0]); });
  // the third avenue of the first city has a middle line of its own north of the square
  W.forEach((w) => { const a = N[w.a], b = N[w.b]; w.wide = a.i === 5 && b.i === 5 && Math.max(a.y, b.y) > 380 && Math.min(a.y, b.y) > 370; });
}
const cut = (L, a, b) => { let s = 0; const o = [], len = L.reduce((v, p, i) => i ? v + Math.hypot(p[0] - L[i - 1][0], p[1] - L[i - 1][1]) : 0, 0), e = len - b; for (let i = 1; i < L.length; i++) { const p = L[i - 1], q = L[i], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l < 1e-6) continue; const at = (t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t], t0 = (a - s) / l, t1 = (e - s) / l; if (t1 > 0 && t0 < 1) { if (!o.length) o.push(at(Math.max(0, t0))); o.push(at(Math.min(1, t1))); } s += l; } return o; };
export function lanes(P, w, dir) {
  const k = dir > 0 ? 'r' : 'l'; if (w[k]) return w[k]; const N = P.nodes, A = N[dir > 0 ? w.a : w.b], B = N[dir > 0 ? w.b : w.a], src = dir > 0 ? w.pts : w.pts.slice().reverse(), off = w.wide ? (dir > 0 ? 4.4 : 5.9) : w.w >= 7.5 ? 2.6 : w.w > 6 ? 2.1 : 1.5, pts = w.wide ? src.map((p) => [3, p[1]]) : src, n = pts.length;
  const D = []; for (let i = 0; i + 1 < n; i++) { const x = pts[i + 1][0] - pts[i][0], y = pts[i + 1][1] - pts[i][1], l = Math.hypot(x, y) || 1; D.push([x / l, y / l]); }
  const L = pts.map((p, i) => { const a = D[Math.max(0, i - 1)], b = D[Math.min(n - 2, i)], x = a[0] + b[0], y = a[1] + b[1], l = Math.hypot(x, y) || 1, q = off / Math.max(.5, (x * a[0] + y * a[1]) / l); return [p[0] + y / l * q, p[1] - x / l * q]; });
  const gap = (q, d, e) => Math.abs(d[0]) * q.a + Math.abs(d[1]) * q.b + e, tot = L.reduce((v, p, i) => i ? v + Math.hypot(p[0] - L[i - 1][0], p[1] - L[i - 1][1]) : 0, 0); let g0 = gap(A, D[0], 5.5), g1 = gap(B, D[n - 2], 5.8); if (g0 + g1 > tot - 4) { const f = Math.max(0, tot - 4) / (g0 + g1); g0 *= f; g1 *= f; }
  const C = cut(L, g0, g1), S = [0]; for (let i = 1; i < C.length; i++) S.push(S[i - 1] + Math.hypot(C[i][0] - C[i - 1][0], C[i][1] - C[i - 1][1])); const z = C.length - 1, U = (i) => { const l = S[i + 1] - S[i] || 1; return [(C[i + 1][0] - C[i][0]) / l, (C[i + 1][1] - C[i][1]) / l]; }, u0 = U(0), u1 = U(z - 1);
  return (w[k] = { C, S, len: S[z], x0: C[0][0], y0: C[0][1], x1: C[z][0], y1: C[z][1], ux0: u0[0], uy0: u0[1], ux: u1[0], uy: u1[1], B: dir > 0 ? w.b : w.a, U: C.slice(1).map((_, i) => U(i)) });
}
// place and direction s metres along a lane
export function along(p, s) { const { C, S, U } = p; let i = 0; while (i < U.length - 1 && S[i + 1] < s) i++; const d = Math.min(s, p.len) - S[i], u = U[i]; return [C[i][0] + u[0] * d, C[i][1] + u[1] * d, u[0], u[1]]; }
