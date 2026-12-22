// Everything synthesised: wind, tyres on cobbles, freewheel clicks, bell, distant city.
let C, N = {};
const noise = (s, brown) => { const b = C.createBuffer(1, C.sampleRate * s, C.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = brown ? (l + .02 * w) / 1.02 : w; d[i] = brown ? l * 3.2 : w; } const n = C.createBufferSource(); n.buffer = b; n.loop = true; return n; };
const chain = (src, type, f, q, g) => { const F = C.createBiquadFilter(); F.type = type; F.frequency.value = f; F.Q.value = q; const G = C.createGain(); G.gain.value = g; src.connect(F).connect(G).connect(N.out); src.start(); return { F, G }; };
export function startAudio() {
  if (C) { C.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
  C = new A(); N.out = C.createGain(); N.out.gain.value = .7; N.out.connect(C.destination);
  N.city = chain(noise(4, true), 'lowpass', 420, .3, .10); N.wind = chain(noise(3, false), 'bandpass', 500, .5, 0); N.tyre = chain(noise(2, true), 'bandpass', 130, .8, 0);
}
export const mute = (m) => { if (C) N.out.gain.setTargetAtTime(m ? 0 : .7, C.currentTime, .05); };
let acc = 0;
export function tickAudio(v, pedalling, dt) {
  if (!C) return; const t = C.currentTime, k = v / 9; N.wind.G.gain.setTargetAtTime(.05 * k * k, t, .1); N.wind.F.frequency.setTargetAtTime(380 + 700 * k, t, .1); N.tyre.G.gain.setTargetAtTime(Math.min(.55, .5 * k), t, .08);
  if (v > .6 && !pedalling) { acc += v * dt * 7; if (acc > 1) { acc %= 1; blip(2600 + Math.random() * 300, .012, .035, 'square'); } }
}
export function blip(f, d, g, type = 'sine') { if (!C) return; const o = C.createOscillator(), G = C.createGain(), t = C.currentTime; o.type = type; o.frequency.value = f; G.gain.setValueAtTime(g, t); G.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(G).connect(N.out); o.start(t); o.stop(t + d); }
export const bell = () => { blip(2093, 1.1, .16); blip(5274, .7, .06); setTimeout(() => { blip(2093, 1.2, .13); blip(5274, .6, .05); }, 130); };
let bang;
export function thud(k, kind) { // knocks: dull for people, harder with a rattle for metal and stone
  if (!C || k < .05) return; bang ||= (() => { const b = C.createBuffer(1, C.sampleRate * .25, C.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / d.length * 9); return b; })();
  const n = C.createBufferSource(), F = C.createBiquadFilter(), G = C.createGain(); n.buffer = bang; F.type = 'lowpass'; F.frequency.value = kind === 'person' ? 260 : 700 + 900 * k; G.gain.value = Math.min(.9, .25 + k * .8); n.connect(F).connect(G).connect(N.out); n.start(); blip(kind === 'person' ? 70 : 95, .16, .25 * Math.min(1, k + .3)); if (kind !== 'person' && k > .35) blip(1250, .12, .03 * k, 'triangle');
}
