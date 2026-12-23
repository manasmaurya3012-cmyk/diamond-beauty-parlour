// Everything synthesised: wind, tyres on cobbles, freewheel clicks, bell, distant city.
let C, N = {}, LV = .7;
const noise = (s, brown) => { const b = C.createBuffer(1, C.sampleRate * s, C.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = brown ? (l + .02 * w) / 1.02 : w; d[i] = brown ? l * 3.2 : w; } const n = C.createBufferSource(); n.buffer = b; n.loop = true; return n; };
const chain = (src, type, f, q, g) => { const F = C.createBiquadFilter(); F.type = type; F.frequency.value = f; F.Q.value = q; const G = C.createGain(); G.gain.value = g; src.connect(F).connect(G).connect(N.out); src.start(); return { F, G }; };
export function startAudio() {
  if (C) { C.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
  C = new A(); N.out = C.createGain(); N.out.gain.value = LV; N.out.connect(C.destination); N.mus = C.createGain(); N.mus.gain.value = LV; N.mus.connect(C.destination);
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
export const mute = (m, all) => { if (!C) return; N.out.gain.setTargetAtTime(m ? 0 : LV, C.currentTime, .05); N.mus.gain.setTargetAtTime(m && all ? 0 : LV, C.currentTime, .05); };
// where music goes: it has its own way out, so the phone can play while the street is silent
export const music = () => C ? { C, bus: N.mus } : null, street = () => C ? { C, bus: N.out } : null;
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
// siren: two tones that wail; glass, splash and a deep crunch
export function siren(on) { if (!C) return; if (!N.sir) { if (!on) return; const o = C.createOscillator(), l = C.createOscillator(), d = C.createGain(), F = C.createBiquadFilter(), G = C.createGain(); o.type = 'square'; o.frequency.value = 880; l.type = 'triangle'; l.frequency.value = .42; d.gain.value = 330; F.type = 'lowpass'; F.frequency.value = 1500; G.gain.value = 0; l.connect(d).connect(o.frequency); o.connect(F).connect(G).connect(N.out); o.start(); l.start(); N.sir = { G }; } N.sir.G.gain.setTargetAtTime(on, C.currentTime, .08); }
// helicopter: broad wash and a low beat, both chopped by five blades, a turbine that whistles higher as it runs up, the fan in the tail. k speed, g loudness, q how hard it works, in: heard in the cabin
export function rotor({ k = 0, g = 0, q = .5, in: cab = 0 } = {}) {
  if (!C) return; if (!N.rot) {
    if (!(k * g > 0)) return; const A = C.createGain(), B = C.createGain(), G = C.createGain(), F = C.createBiquadFilter(), n1 = noise(3, true), n2 = noise(2, false), f2 = C.createBiquadFilter(), w = C.createGain(), sh = C.createWaveShaper(), l = C.createOscillator(), d1 = C.createGain(), d2 = C.createGain(), sub = C.createOscillator(), sg = C.createGain(), t1 = C.createOscillator(), t2 = C.createOscillator(), tg = C.createGain(), tf = C.createBiquadFilter(), fan = C.createOscillator(), fg = C.createGain();
    sh.curve = Float32Array.from({ length: 257 }, (_, i) => Math.pow((i / 128 - 1) * .5 + .5, 5)); l.connect(sh); sh.connect(d1).connect(A.gain); sh.connect(d2).connect(B.gain); A.gain.value = .18; B.gain.value = .05; d1.gain.value = 1.5; d2.gain.value = .55; f2.type = 'bandpass'; f2.frequency.value = 900; f2.Q.value = .5; w.gain.value = .11; n1.connect(A); n2.connect(f2).connect(w).connect(B); sub.connect(sg).connect(A); sg.gain.value = .32; t1.type = 'sawtooth'; t2.type = 'triangle'; tf.type = 'bandpass'; tf.Q.value = 2.2; tg.gain.value = .02; t1.connect(tf); t2.connect(tf); tf.connect(tg); fan.type = 'triangle'; fan.connect(fg); fg.gain.value = .012;
    F.type = 'lowpass'; F.frequency.value = 6000; G.gain.value = 0; for (const x of [A, B, tg, fg]) x.connect(F); F.connect(G).connect(N.out); for (const x of [n1, n2, l, sub, t1, t2, fan]) x.start(); N.rot = { G, F, l, sub, t1, t2, tf, tg, fan, w };
  }
  const r = N.rot, t = C.currentTime, s = (p, v, e = .12) => p.setTargetAtTime(v, t, e), f = 1.5 + 17 * k; s(r.G.gain, k > .01 ? g * (.25 + .75 * k) * .85 : 0, .15); s(r.l.frequency, f); s(r.sub.frequency, 30 + 26 * k + 8 * q); s(r.w.gain, .06 + .16 * q * k); const h = 500 + 2100 * Math.sqrt(k) + 260 * q; s(r.t1.frequency, h, .2); s(r.t2.frequency, h * 1.503, .2); s(r.tf.frequency, h * 1.2, .2); s(r.tg.gain, .030 * Math.min(1, k * 4) * (.6 + .6 * q)); s(r.fan.frequency, 120 + 470 * k); s(r.F.frequency, cab ? 950 : 1500 + 5200 * g);
}
const burst = (t, type, f, q, g, d) => { const n = C.createBufferSource(), F = C.createBiquadFilter(), G = C.createGain(), s = C.currentTime + t; n.buffer = bang2(); n.loop = true; F.type = type; F.frequency.value = f; F.Q.value = q; G.gain.setValueAtTime(g, s); G.gain.exponentialRampToValueAtTime(.0001, s + d); n.connect(F).connect(G).connect(N.out); n.start(s); n.stop(s + d); };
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
export function volume(v, voice = true) { LV = .7 * v; N.quiet = !voice; if (C) for (const g of [N.out, N.mus]) g.gain.setTargetAtTime(LV, C.currentTime, .05); }

// weather and nature: rain on the street (duller under a roof), wind, waves near the shore, birds by day and crickets by night
export function nature(rain, wind, sea, bird, night, roof, dt) {
  if (!C) return; const t = C.currentTime; if (!N.rain) { N.rain = chain(noise(4, false), 'lowpass', 5200, .2, 0); N.drip = chain(noise(3, true), 'lowpass', 500, .3, 0); N.sea = chain(noise(5, true), 'lowpass', 700, .3, 0); N.air = chain(noise(4, true), 'bandpass', 320, .6, 0); }
  N.rain.G.gain.setTargetAtTime(rain * (roof ? .035 : .10), t, .4); N.rain.F.frequency.setTargetAtTime(roof ? 900 : 5200, t, .4); N.drip.G.gain.setTargetAtTime(rain * .22, t, .4); N.air.G.gain.setTargetAtTime(wind * (.10 + .05 * Math.sin(t * .7) + .04 * Math.sin(t * 1.9)), t, .3); N.air.F.frequency.setTargetAtTime(300 + 90 * Math.sin(t * .5), t, .3);
  const w = Math.sin(t * .62) * .5 + .5; N.sea.G.gain.setTargetAtTime(sea * (.05 + .30 * w * w), t, .35); N.sea.F.frequency.setTargetAtTime(420 + 900 * w * w, t, .35);
  if (Math.random() < dt * bird * .5) { const f = 2600 + Math.random() * 2200, n = 2 + Math.random() * 4 | 0; for (let i = 0; i < n; i++) setTimeout(() => slide(f * (1 + Math.random() * .1), f * (.75 + Math.random() * .5), .07 + Math.random() * .06, .012 + Math.random() * .014), i * (90 + Math.random() * 60)); }
  if (Math.random() < dt * night * .8) for (let i = 0; i < 6; i++) setTimeout(() => blip(4300, .03, .006, 'triangle'), i * 46);
}
const slide = (a, b, d, g, type = 'sine') => { if (!C) return; const o = C.createOscillator(), G = C.createGain(), t = C.currentTime; o.type = type; o.frequency.setValueAtTime(a, t); o.frequency.exponentialRampToValueAtTime(b, t + d); G.gain.setValueAtTime(.0001, t); G.gain.linearRampToValueAtTime(g, t + d * .2); G.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(G).connect(N.out); o.start(t); o.stop(t + d + .02); };
// near: 0 far away .. 1 overhead
export const thunder = (near) => { if (!C) return; if (near > .6) burst(0, 'highpass', 900, .4 * near, .5, .25); burst(.04, 'lowpass', 180 + near * 260, .5, .5 + near * .5, 2.6); burst(.7, 'lowpass', 110, .5, .6, 3.2); burst(1.5, 'lowpass', 85, .5, .45, 3.6); };
// animals, a bite, applause, a camera
export const bark = (k = 1, g = .3) => { if (!C) return; for (let i = 0; i < 2; i++) setTimeout(() => { slide(520 * k, 230 * k, .13, g, 'sawtooth'); burst(0, 'bandpass', 900 * k, 1.2, g * .8, .10); }, i * 230); };
export const meow = (g = .10) => { slide(620, 880, .18, g, 'sawtooth'); setTimeout(() => slide(880, 480, .34, g, 'sawtooth'), 150); };
export const pant = () => { if (C) for (let i = 0; i < 6; i++) burst(i * .19, 'bandpass', i & 1 ? 1300 : 1700, .9, .05, .11); };
export const munch = () => { if (C) for (let i = 0; i < 3; i++) burst(i * .16, 'bandpass', 1500 + Math.random() * 900, 1.1, .16, .06); };
export const sip = () => { if (C) burst(0, 'bandpass', 3400, 3, .10, .35); };
export const clap = (sec = 2.4, g = .10) => { if (C) for (let i = 0; i < sec * 16; i++) burst(Math.random() * sec, 'bandpass', 1100 + Math.random() * 900, 1.4, g * (.4 + Math.random()), .05); };
export const shutter = () => { if (!C) return; burst(0, 'highpass', 2500, .8, .25, .03); burst(.09, 'highpass', 1800, .8, .20, .04); };
export const coin = () => { blip(2349, .35, .07, 'triangle'); setTimeout(() => blip(3136, .5, .06, 'triangle'), 70); };
