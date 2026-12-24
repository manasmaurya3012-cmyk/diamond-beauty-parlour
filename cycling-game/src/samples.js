// Only for looking (index.html?dev&samples): eight real lots get the new buildings, everything else stays as it is.
import { MODELS } from './models.js';
export function samples(P) {
  const at = (x, y) => P.blds.find((b) => b.rect && x > b.pts[0][0] && x < b.pts[2][0] && y > b.pts[0][1] && y < b.pts[2][1]), rc = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], out = [];
  const put = (b, model, o) => { Object.assign(b, { model, front: 's', awning: 0, escape: -1, tank: false, copper: 0, lantern: 0, terrace: 0, crown: 0, skin: 0, crane: 0, hip: 0 }, o); const v = MODELS[model].vol(b); b.vol = v; b.tiers = v.map((q) => ({ z0: q[4], h: q[5] })); out.push(b); return b; };
  put(at(594, -1083), 'glass', { H: 196, front: 's', look: 0, seed: .31, pad: 1 }); put(at(771, -1083), 'deco', { H: 172, front: 's', seed: .52 }); put(at(876, -1083), 'grid', { H: 112, front: 's', seed: .23 });
  put(at(150, 560), 'brown', { front: 's', look: 0, seed: .37 }); put(at(200, 560), 'flats', { front: 's', floors: 6, seed: .61 });
  put(at(-791, 767), 'miami', { front: 's', look: 0, seed: .44, floors: 3, name: 'CORALINE HOTEL' });
  { const a = at(-840, 766), b = at(-814, 766); P.blds.splice(P.blds.indexOf(b), 1); a.pts = rc(-848, 755, -808, 775); put(a, 'resort', { H: 62, front: 's', seed: .7, name: 'THE BREAKWATER BAY', base: 'lobby' }); }
  { const h = P.bay.halls.find((q) => q[0] > 850 && q[0] < 860 && q[1] < -1200 && q[1] > -1210); P.bay.halls.splice(P.bay.halls.indexOf(h), 1); const b = { pts: rc(h[0], h[1], h[2], h[3] - 1), rect: 1, seed: .2, e: [1, 1, 1, 1], style: 'red', L: 0 }; P.blds.push(b); put(b, 'ware', { H: 9.6, front: 's', look: 1, name: 'PIER 12  FREIGHT TERMINAL' }); }
  const inn = (x, y) => out.some((b) => x > b.pts[0][0] - .5 && x < b.pts[2][0] + .5 && y > b.pts[0][1] - .5 && y < b.pts[2][1] + .5); P.trees = P.trees.filter((t) => !inn(t[0], t[1])); P.bay.palms = P.bay.palms.filter((t) => !inn(t[0], t[1]));
  for (const b of out) for (const [t, x, y, z, w, h, f, bg, fg, o] of MODELS[b.model].signs?.(b) || []) P.signs.push({ t, x, y, z, w, h, f, bg, fg, ...o }); P.samples = out;
}
