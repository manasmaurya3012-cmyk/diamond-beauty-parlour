import { quality } from './quality.js';
// Streaming of the houses. The city is cut into cells: every cell always has a light version (walls, windows, roofs), and the cells near the player
// get the full version with cornices, mouldings, awnings and shopfronts, made when needed and thrown away when left behind.
const C = 170;
export class DetailCells {
  constructor(city, Geo) {
    this.city = city; this.Geo = Geo; this.map = new Map(); for (const b of city.P.blds) { if (b.arch || b.model) continue; const x = b.pts.reduce((a, p) => a + p[0], 0) / b.pts.length, y = b.pts.reduce((a, p) => a + p[1], 0) / b.pts.length, k = Math.floor(x / C) + ',' + Math.floor(y / C); let c = this.map.get(k); if (!c) this.map.set(k, c = { L: [], x: (Math.floor(x / C) + .5) * C, y: (Math.floor(y / C) + .5) * C, hi: null }); c.L.push(b); }
    this.list = [...this.map.values()]; for (const c of this.list) { c.lo = this.make(c, false); city.root.add(c.lo); }
  }
  make(c, D) { const g = new this.Geo(); for (const b of c.L) this.city.house(g, b, D); return g.mesh(this.city.M.fac); }
  // quick: build everything that is needed now, not one cell per frame
  update(x, y, quick) {
    const k = quality.tier.near; let best = null, bd = 1e9; for (const c of this.list) { const d = Math.max(0, Math.max(Math.abs(c.x - x), Math.abs(c.y - y)) - C / 2); if (!c.hi && d < 130 * k) { if (quick) this.show(c); else if (d < bd) { bd = d; best = c; } } else if (c.hi && d > 130 * k + 80) { this.city.root.remove(c.hi); c.hi.geometry.dispose(); c.hi = null; c.lo.visible = true; } } if (best) this.show(best);
  }
  show(c) { c.hi = this.make(c, true); this.city.root.add(c.hi); c.lo.visible = false; }
}
