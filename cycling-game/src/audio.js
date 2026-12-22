// Everything synthesised: wind, tyres on cobbles, freewheel clicks, bell, distant city.
let C, N = {}, LV = .7;
const noise = (s, brown) => { const b = C.createBuffer(1, C.sampleRate * s, C.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = brown ? (l + .02 * w) / 1.02 : w; d[i] = brown ? l * 3.2 : w; } const n = C.createBufferSource(); n.buffer = b; n.loop = true; return n; };
const chain = (src, type, f, q, g) => { const F = C.createBiquadFilter(); F.type = type; F.frequency.value = f; F.Q.value = q; const G = C.createGain(); G.gain.value = g; src.connect(F).connect(G).connect(N.out); src.start(); return { F, G }; };
export function startAudio() {
  if (C) { C.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
  C = new A(); N.out = C.createGain(); N.out.gain.value = LV; N.out.connect(C.destination);
  N.city = chain(noise(4, true), 'lowpass', 420, .3, .10); N.wind = chain(noise(3, false), 'bandpass', 500, .5, 0); N.tyre = chain(noise(2, true), 'bandpass', 130, .8, 0);
}
// engine: two detuned saws through a low-pass that opens with the throttle
export function engine(on, rpm = 0, load = 0, big = 0) {
  if (!C) return; if (!N.eng) { if (!on) return; const o = [C.createOscillator(), C.createOscillator(), C.createOscillator()], F = C.createBiquadFilter(), G = C.createGain(); o[0].type = o[1].type = 'sawtooth'; o[2].type = 'triangle'; F.type = 'lowpass'; F.Q.value = 1.2; G.gain.value = 0; for (const x of o) { x.connect(F); x.start(); } F.connect(G).connect(N.out); N.eng = { o, F, G }; }
  const e = N.eng, t = C.currentTime, f = (26 + rpm * 92) * (big ? .8 : 1); e.o[0].frequency.setTargetAtTime(f, t, .05); e.o[1].frequency.setTargetAtTime(f * 1.507, t, .05); e.o[2].frequency.setTargetAtTime(f * .5, t, .05); e.F.frequency.setTargetAtTime(130 + rpm * 520 + load * 260, t, .08); e.G.gain.setTargetAtTime(on ? .045 + load * .05 + rpm * .03 : 0, t, .1);
}
export const horn = () => { for (const f of [392, 494]) blip(f, .5, .07, 'square'); };
export const door = () => { blip(110, .12, .3); setTimeout(() => blip(70, .10, .35), 60); };
let foot = 0; export function steps(ph) { const n = Math.floor(ph / Math.PI); if (n !== foot) { foot = n; if (C) blip(150 + Math.random() * 40, .05, .05, 'triangle'); } }
export const mute = (m) => { if (C) N.out.gain.setTargetAtTime(m ? 0 : LV, C.currentTime, .05); };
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
// siren: two tones that wail; rotor: chopped wind; glass, splash and a deep crunch
export function siren(on) { if (!C) return; if (!N.sir) { if (!on) return; const o = C.createOscillator(), l = C.createOscillator(), d = C.createGain(), F = C.createBiquadFilter(), G = C.createGain(); o.type = 'square'; o.frequency.value = 880; l.type = 'triangle'; l.frequency.value = .42; d.gain.value = 330; F.type = 'lowpass'; F.frequency.value = 1500; G.gain.value = 0; l.connect(d).connect(o.frequency); o.connect(F).connect(G).connect(N.out); o.start(); l.start(); N.sir = { G }; } N.sir.G.gain.setTargetAtTime(on, C.currentTime, .08); }
export function rotor(k) { if (!C) return; if (!N.rot) { if (!k) return; const n = noise(3, true), F = C.createBiquadFilter(), A = C.createGain(), l = C.createOscillator(), d = C.createGain(), G = C.createGain(); F.type = 'lowpass'; F.frequency.value = 320; l.type = 'sine'; l.frequency.value = 13; d.gain.value = .5; A.gain.value = .5; G.gain.value = 0; l.connect(d).connect(A.gain); n.connect(F).connect(A).connect(G).connect(N.out); n.start(); l.start(); N.rot = { G, l }; } N.rot.G.gain.setTargetAtTime(k * .9, C.currentTime, .1); N.rot.l.frequency.setTargetAtTime(3 + 11 * k, C.currentTime, .1); }
const burst = (t, type, f, q, g, d) => { const n = C.createBufferSource(), F = C.createBiquadFilter(), G = C.createGain(), s = C.currentTime + t; n.buffer = bang2(); F.type = type; F.frequency.value = f; F.Q.value = q; G.gain.setValueAtTime(g, s); G.gain.exponentialRampToValueAtTime(.0001, s + d); n.connect(F).connect(G).connect(N.out); n.start(s); n.stop(s + d); };
let bn; const bang2 = () => bn ||= (() => { const b = C.createBuffer(1, C.sampleRate, C.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; return b; })();
export function glass() { if (!C) return; burst(0, 'highpass', 3200, .7, .35, .22); for (let i = 0; i < 7; i++) setTimeout(() => blip(2600 + Math.random() * 4200, .10, .05, 'triangle'), 30 + Math.random() * 380); }
export function splash(k = 1) { if (!C) return; burst(0, 'lowpass', 900, .5, .7 * k, 1.0); burst(.12, 'bandpass', 2200, .6, .30 * k, .9); }

// fists, a whoosh, a caught blow, a taser
export function blow(k) { if (!C) return; if (k === 'swing') burst(0, 'bandpass', 900, .8, .10, .14); else if (k === 'blocked') { burst(0, 'lowpass', 700, .7, .35, .10); blip(140, .08, .12); } else if (k === 'zap') { for (let i = 0; i < 9; i++) burst(i * .045, 'highpass', 2600, 1, .22, .03); } else { burst(0, 'lowpass', k === 'kick' ? 420 : 620, .9, .8, .13); blip(k === 'kick' ? 68 : 92, .14, .30); burst(0, 'bandpass', 1900, .8, .14, .04); } }
export const paddle = () => { if (C) burst(0, 'bandpass', 700, .5, .14, .35); };
export const jingle = (up = 1) => { [523, 659, 784, 1047].forEach((f, i, a) => setTimeout(() => blip(up ? f : a[3 - i] * .5, .22, .10, 'triangle'), i * 95)); };

// the metro: rolling noise that follows the speed, the two notes of the doors, the gate, and a voice where the phone has one
export function rumble(k, v = 0) { if (!C) return; if (!N.rail) { if (!k) return; N.rail = chain(noise(4, true), 'lowpass', 160, .5, 0); N.hum = chain(noise(3, false), 'bandpass', 620, 2.2, 0); } const t = C.currentTime, s = Math.min(1, v / 22); N.rail.G.gain.setTargetAtTime(k * (.10 + .55 * s), t, .15); N.rail.F.frequency.setTargetAtTime(90 + 260 * s, t, .2); N.hum.G.gain.setTargetAtTime(k * s * .05, t, .2); N.hum.F.frequency.setTargetAtTime(320 + 640 * s, t, .2); N.city?.G.gain.setTargetAtTime(k ? .012 : .10, t, .5); }
export const chime = (open) => { blip(open ? 784 : 988, .5, .09); setTimeout(() => blip(open ? 988 : 784, .7, .09), 260); };
export const beep = () => { blip(1480, .09, .10); setTimeout(() => blip(1976, .12, .10), 90); };
export function speak(t) { try { const s = window.speechSynthesis; if (!C || !s || N.quiet) return; s.cancel(); const u = new SpeechSynthesisUtterance(t); u.lang = 'en-US'; u.rate = .95; u.volume = .8; s.speak(u); } catch { /* the caption is there anyway */ } }

// the game's own sounds: a count-down beep, a passing rocket, water on fire; and how loud everything is
export const tick = (hi) => blip(hi ? 1318 : 880, hi ? .5 : .16, .14, 'triangle');
export const hiss = () => { if (C) burst(0, 'highpass', 2400, .6, .06, .4); };
export const boom = () => { if (!C) return; burst(0, 'lowpass', 260, .6, .5, 1.1); burst(.10, 'highpass', 3000, .6, .05, .8); };
export function volume(v, voice = true) { LV = .7 * v; N.quiet = !voice; if (C) N.out.gain.setTargetAtTime(LV, C.currentTime, .05); }
