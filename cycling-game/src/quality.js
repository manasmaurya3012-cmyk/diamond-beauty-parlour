// Low, Medium, High: how much the phone has to draw. One place decides it; the shaders read QL (0, 1, 2), everything else reads `tier`.
// ql: how rich the shaders are. min/max: picture size against the screen's own points. msaa: edge smoothing. bloom: rings of glow.
// lod: how near a thing must be for its full shape. shadow: size of the live shadow map (0 off), every: drawn every n-th frame
export const TIERS = {
  low: { k: 'low', n: 'Low', ql: 0, min: .62, max: 1, msaa: 0, bloom: 2, shadow: 0, every: 1, lod: .5, near: .42, cars: 7, people: .4, relief: 0, lite: true },
  med: { k: 'med', n: 'Medium', ql: 1, min: .75, max: 1.25, msaa: 2, bloom: 3, shadow: 512, every: 2, lod: .72, near: .62, cars: 10, people: .7, relief: 24, lite: false },
  high: { k: 'high', n: 'High', ql: 2, min: .9, max: 1.75, msaa: 4, bloom: 3, shadow: 1024, every: 1, lod: 1, near: 1, cars: 14, people: 1, relief: 50, lite: false },
};
export const quality = { tier: TIERS.high, squeeze: false };      // squeeze: textures packed for the graphics chip of a phone
const mats = new Set();
// every material whose shader asks for QL signs up here
export function rich(m) { m.defines = { ...m.defines, QL: quality.tier.ql }; mats.add(m); m.addEventListener('dispose', () => mats.delete(m)); return m; }
export function setTier(k) { const old = quality.tier.ql; quality.tier = TIERS[k] || TIERS.high; if (old !== quality.tier.ql) for (const m of mats) { m.defines.QL = quality.tier.ql; m.needsUpdate = true; } return quality.tier; }
// what the graphics chip is called tells roughly what it can do. Unknown phones start in the middle; the first seconds of play correct it
export function guess(gl) {
  let n = ''; try { const e = gl.getExtension('WEBGL_debug_renderer_info'); n = String(gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); } catch { /* the browser keeps it to itself */ }
  const ua = navigator.userAgent, phone = /Android|iPhone|iPad|Mobile/i.test(ua) || navigator.maxTouchPoints > 1 && matchMedia?.('(pointer: coarse)').matches, ram = navigator.deviceMemory || 4, cores = navigator.hardwareConcurrency || 4, num = (r) => +(n.match(r)?.[1] || 0);
  let k = phone ? 'med' : 'high'; const a = num(/Adreno\D*(\d{3})/i), g = num(/Mali-G(\d+)/i);
  if (/SwiftShader|llvmpipe|Software/i.test(n)) k = 'low';
  else if (a) k = a >= 740 ? 'high' : a >= 640 && a !== 702 && a !== 710 ? 'med' : a === 710 || a === 720 ? 'med' : 'low';
  else if (g) k = /Immortalis/i.test(n) || g >= 715 && g < 1000 ? 'high' : g >= 610 || g === 76 || g === 77 || g === 78 ? 'med' : 'low';
  else if (/Mali-[T4]/i.test(n) || /PowerVR/i.test(n)) k = 'low'; else if (/Xclipse/i.test(n)) k = num(/Xclipse\s*(\d+)/i) >= 920 ? 'high' : 'med';
  else if (/Apple/i.test(n) && phone) k = cores >= 6 ? 'high' : 'med'; else if (!phone && /Intel/i.test(n) && !/Arc/i.test(n)) k = 'med';
  if (phone && (ram <= 3 || cores <= 4) && k !== 'low') k = k === 'high' ? 'med' : 'low';
  if (phone && k === 'high') k = 'med';      // High on a phone is for the one who asks for it: 45 frames come first
  return { k, name: n, phone };
}
// watches the frame rate and keeps it above the goal: first a smaller picture, then the next lower level. g: { S, apply(tier), resize(), say() }
export class Keeper {
  constructor(g) { this.g = g; this.t = this.n = this.bad = this.good = 0; this.rest = 3; this.cap = 1; }
  frame(raw) {
    if (raw > .5) { this.t = this.n = 0; return 0; } this.t += raw; this.n++; if (this.t < 1.2) return 0; const f = this.n / this.t; this.t = this.n = 0; if (this.rest > 0) { this.rest--; return f; } if (!this.g.S.auto) return f;
    const S = this.g.S, T = quality.tier, top = Math.min(T.max, Math.max(1, devicePixelRatio || 1)) * this.cap; if (f < 47) { this.bad++; this.good = 0; } else { this.bad = 0; this.good = f > 56 ? this.good + 1 : 0; }
    if (this.bad >= 2) { this.bad = 0; if (S.scale > T.min + .02) { this.size(Math.max(T.min, S.scale * (f < 36 ? .8 : .9))); this.cap = Math.min(this.cap, .97); } else if (T.k !== 'low' && S.gfx === 'auto') { this.g.apply(T.k === 'high' ? 'med' : 'low'); this.g.say(`Graphics: ${quality.tier.n}, for a smoother game`); this.cap = 1; } else if (S.lod > .6) S.lod = Math.max(.6, S.lod - .2); this.rest = 1; }
    else if (this.good >= 6 && S.scale < top - .03) { this.good = 0; this.size(Math.min(top, S.scale * 1.08)); this.rest = 1; }
    return f;
  }
  size(s) { this.g.S.scale = Math.round(s * 100) / 100; this.g.resize(); }
}
