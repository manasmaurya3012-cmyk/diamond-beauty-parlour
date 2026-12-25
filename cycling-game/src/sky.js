// Time of day and weather. One place decides how bright and which colour everything is; the shaders only read the numbers.
// The direction of the light never changes (the light of the old street is baked for it). Colour, strength, sky, lamps and windows do.
import * as THREE from 'three';
import { shared } from './materials.js';
import { rich } from './quality.js';
const U = (v) => ({ value: v }), C = (r = 0, g = 0, b = 0) => new THREE.Color(r, g, b), mix = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const skyU = { uZen: U(C()), uHor: U(C()), uGlow: U(C()), uDisc: U(new THREE.Vector3(0, .5, -1)), uDiscC: U(C()), uCloudC: U(C()), uCloudD: U(C()), uCover: U(.45), uStars: U(0), uMoon: U(0), uMoonD: U(new THREE.Vector3(0, .4, 1)), uCloudT: U(null), uDusk: U(0), uD: U([0, 1, 2, 3, 4].map(() => C())) };
Object.assign(shared, skyU, { uFlash: U(0) });
// the sky as a function of direction, shared by the dome and by the water that mirrors it
export const SKYGL = `uniform vec3 uZen, uHor, uGlow, uDisc, uMoonD, uDiscC, uCloudC, uCloudD; uniform float uCover, uStars, uMoon, uFlash, uDusk; uniform vec3 uD[5]; uniform sampler2D uCloudT;
  vec3 skyBase(vec3 d){ float h = max(d.y, 0.), i = 1. - h; vec3 c = mix(uZen, uHor, pow(i, 4.2)); vec2 a = normalize(d.xz + 1e-5), s = normalize(uDisc.xz); float k = max(dot(a, s), 0.), m = max(dot(d, uDisc), 0.);
    // sunset: red at the horizon, then orange, pink and purple up to a deep violet; away from the sun the red sinks below the edge
    if (uDusk > .003) { float s1 = .5 + .5*dot(a, s), q = h + .115*(1. - s1*s1); vec3 b = mix(uD[0], uD[1], smoothstep(.0, .055, q)); b = mix(b, uD[2], smoothstep(.045, .165, q)); b = mix(b, uD[3], smoothstep(.12, .36, q)); b = mix(b, uD[4], smoothstep(.28, .85, q)); b *= .72 + .28*s1 + .30*pow(max(s1, 0.), 10.)*pow(i, 9.); return mix(c + uGlow*(pow(i, 7.)*(.18 + .82*k*k*k) + .55*pow(m, 10.) + 1.2*pow(m, 90.)), b + uGlow*(.10*pow(i, 9.)*k*k*k + .16*pow(m, 24.) + .8*pow(m, 160.)), uDusk); }
    return c + uGlow*(pow(i, 7.)*(.18 + .82*k*k*k) + .55*pow(m, 10.) + 1.2*pow(m, 90.)); }
  vec4 clouds(vec3 d, float t, float bias){ if (d.y < .012) return vec4(0.); vec2 p = d.xz/(d.y + .10)*.115 + vec2(t*.00045, t*.0002), q = p*3.7 + vec2(-t*.0004, t*.0003); vec3 a = texture2D(uCloudT, p, bias).rgb, b = texture2D(uCloudT, q, bias).rgb; float n = a.r*.72 + b.r*.24 + b.g*.16 + (a.b - .5)*.30, e = 1. - uCover, k = smoothstep(e, e + .17, n); if (k <= 0.) return vec4(0.);
    vec2 sd = normalize(uDisc.xz)*.013; float n2 = QL > 0 ? texture2D(uCloudT, p + sd, bias).r*.72 + texture2D(uCloudT, q + sd*3.7, bias).r*.24 : n - .16, l = clamp(.62 + (n - .10 - n2)*5.5, 0., 1.); float th = smoothstep(e, e + .42, n); vec3 c = mix(uCloudD, uCloudC, l*(1. - .45*th)); float m = max(dot(d, uDisc), 0.); c += uCloudC*pow(m, 6.)*(1. - k*.7)*.8; float o = max(dot(d, uMoonD), 0.); c += uMoon*vec3(.11, .14, .20)*(pow(o, 24.)*.35 + pow(o, 260.)*1.6)*(1. - k*.75); return vec4(c, k*smoothstep(.012, .14, d.y)); }`;
const FRAG = `varying vec3 vD; uniform float uTime; uniform sampler2D uNoise; uniform vec3 uFogCol; uniform float uHaze; ${SKYGL}
  float hs(vec3 p){ p = fract(p*.3183099 + .1); p *= 17.; return fract(p.x*p.y*p.z*(p.x + p.y + p.z)); }
  void main(){ vec3 d = normalize(vD); vec3 c = skyBase(d); vec4 k = clouds(d, uTime, 0.);
    if (uStars > .01 && d.y > 0.) { vec3 g = d*190., i = floor(g), f = fract(g) - .5; float r = hs(i), s = smoothstep(.985, 1., r)*smoothstep(.34, .02, length(f + (vec3(hs(i + 3.1), hs(i + 7.7), hs(i + 1.3)) - .5)*.4)); s *= .55 + .45*sin(uTime*(1.5 + 4.*fract(r*91.)) + r*60.); vec3 g2 = d*90., i2 = floor(g2); float r2 = hs(i2 + 9.), s2 = smoothstep(.993, 1., r2)*smoothstep(.30, .0, length(fract(g2) - .5)); float mw = pow(max(0., 1. - abs(dot(d, normalize(vec3(.5, .45, -.74))))*3.2), 2.)*texture2D(uNoise, d.xz*1.3).r; c += uStars*smoothstep(.02, .30, d.y)*(s*vec3(.9, .95, 1.1)*.9 + s2*vec3(1.2, 1.05, .85)*1.6 + mw*vec3(.030, .034, .055)); }
    c += uDiscC*smoothstep(.99955, .99985, dot(d, uDisc)); float m = dot(d, uMoonD);
    if (uMoon > .01) { vec3 x = normalize(cross(vec3(0., 1., 0.), uMoonD)), y = cross(uMoonD, x); vec2 q = vec2(dot(d, x), dot(d, y))/.036; float r = length(q); if (m > 0. && r < 1.) { float z = sqrt(1. - r*r), mar = texture2D(uNoise, q*.16 + .31).r, lit = clamp(dot(vec3(q, z), normalize(vec3(-.35, .30, .9))), 0., 1.); c = mix(c, vec3(1.05, 1.02, .92)*(.55 + .75*smoothstep(.30, .62, mar))*pow(lit, .6)*2.1, uMoon*smoothstep(1., .93, r)); } c += uMoon*vec3(.10, .13, .20)*pow(max(m, 0.), 260.)*1.4 + uMoon*vec3(.02, .028, .05)*pow(max(m, 0.), 18.); }
    c = mix(c, k.rgb, k.a); c = mix(c, uFogCol, max(smoothstep(.10, -.01, d.y)*.72*(1. - .93*uDusk), uHaze*smoothstep(.75, .05, d.y))); c += uMoon*uHaze*(1. - k.a)*vec3(.30, .34, .42)*(smoothstep(.9988, .9996, m)*1.2 + pow(max(m, 0.), 300.)*.35); c += uFlash*vec3(.7, .8, 1.); gl_FragColor = vec4(c, 1.); }`;
// hour, sun colour*strength, light from the sky, mirror strength, zenith, horizon, glow at the sun, cloud light, cloud shade, fog, lamps, exposure, height of the disc
const K = [
  [0, [.040, .058, .105], [.055, .072, .125], .08, [.0022, .0042, .013], [.010, .015, .034], [0, 0, 0], [.020, .025, .042], [.006, .008, .016], [.012, .017, .034], 1, 1.75, .60],
  [4.8, [.034, .050, .095], [.055, .072, .125], .08, [.003, .006, .018], [.014, .020, .040], [.01, .008, .01], [.020, .025, .042], [.007, .009, .018], [.013, .018, .036], 1, 1.75, -.25],
  [5.9, [.03, .03, .04], [.17, .18, .27], .20, [.03, .055, .15], [.34, .27, .30], [.85, .36, .16], [.55, .34, .30], [.10, .11, .18], [.24, .22, .27], .75, 1.45, .02],
  [7, [.75, .42, .22], [.62, .60, .66], .65, [.055, .13, .38], [.72, .66, .62], [1.3, .72, .34], [1.75, 1.25, .85], [.36, .36, .44], [.44, .43, .47], 0, 1.12, .16],
  [9.5, [1.02, .84, .62], [1.10, 1.08, 1.02], 1.05, [.060, .17, .52], [.68, .86, 1.02], [.55, .48, .36], [2.0, 1.95, 1.85], [.60, .68, .82], [.46, .57, .72], 0, .98, .70],
  [13, [1.06, .93, .76], [1.22, 1.20, 1.14], 1.12, [.050, .155, .50], [.62, .84, 1.06], [.40, .38, .32], [2.1, 2.1, 2.05], [.66, .75, .90], [.46, .59, .77], 0, .94, 1.0],
  [15.6, [1.03, .84, .60], [1.10, 1.08, 1.04], 1.05, [.060, .17, .52], [.68, .86, 1.0], [.65, .52, .34], [2.0, 1.9, 1.7], [.60, .66, .78], [.45, .55, .69], 0, .98, .62],
  [17, [1, .70, .42], [1, 1, 1], 1, [.066, .17, .50], [.74, .84, .92], [1.0, .72, .42], [1.9, 1.62, 1.28], [.52, .55, .64], [.42, .49, .60], 0, 1, .34],
  [18.3, [.80, .42, .18], [.70, .66, .72], .70, [.050, .10, .30], [.74, .56, .50], [1.7, .74, .26], [1.75, .95, .52], [.32, .27, .35], [.46, .38, .40], .44, 1.10, .10],
  [19.2, [.16, .07, .05], [.24, .24, .36], .26, [.022, .045, .15], [.34, .24, .29], [1.0, .32, .13], [.62, .28, .24], [.10, .09, .15], [.17, .15, .21], .95, 1.42, -.04],
  [20.3, [.040, .055, .10], [.070, .088, .145], .10, [.004, .009, .034], [.030, .037, .072], [.06, .03, .03], [.040, .045, .070], [.012, .015, .028], [.022, .028, .052], 1, 1.68, -.30],
  [24, [.040, .058, .105], [.055, .072, .125], .08, [.0022, .0042, .013], [.010, .015, .034], [0, 0, 0], [.020, .025, .042], [.006, .008, .016], [.012, .017, .034], 1, 1.75, .60]];
// three sunsets to choose from: horizon, band above it, pink, purple, zenith; haze away from and towards the sun; light and shade of the clouds; how many clouds; tint of the light
export const DUSKS = [
  { name: 'Violet harbour', c: [[.54, .028, .080], [.70, .175, .100], [.35, .165, .310], [.128, .104, .370], [.036, .056, .310]], fog: [.044, .025, .066], sun: [.34, .090, .085], cl: [.52, .19, .24], cs: [.10, .055, .13], cover: .19 },
  { name: 'Golden rose', c: [[1.05, .34, .060], [1.15, .52, .130], [.66, .22, .165], [.24, .085, .175], [.050, .034, .130]], fog: [.170, .095, .130], sun: [.68, .270, .105], cl: [1.0, .40, .22], cs: [.15, .070, .12], cover: .47 },
  { name: 'Ember blue', c: [[.72, .070, .030], [.80, .190, .055], [.26, .090, .150], [.050, .050, .170], [.010, .020, .090]], fog: [.075, .062, .135], sun: [.40, .105, .070], cl: [.42, .11, .13], cs: [.050, .036, .10], cover: .22 }];
export const WEATHER = { clear: { cover: .40, sun: 1, fog: 1, rain: 0, sea: .55, dark: 0 }, cloudy: { cover: .68, sun: .55, fog: 1.6, rain: 0, sea: .8, dark: .35 }, rain: { cover: .95, sun: .07, fog: 5, rain: 1, sea: 1.25, dark: .85 }, fog: { cover: .72, sun: .16, fog: 34, rain: 0, sea: .3, dark: .55 } };
// the moon comes up in the east at RISE, crosses the southern sky and goes down in the west at SET (hours, past midnight = 24 and up)
const DC = C(), RISE = 18.2, SET = 30.1;
// one full day, light and dark together, lasts 30 real minutes: about 13 1/2 for the day with the sunrise, 16 1/2 for the sunset and the night
const DAWN = 5.2, DUSK = 17.6; // the sunset itself takes its time: from 18:20 to 20:00 the clock runs at two fifths
const LONG = 1800, SLOW = [18.33, 20, .4], DARK = 24 - DUSK + DAWN, HALF = LONG / (2 + (SLOW[1] - SLOW[0]) * (1 / SLOW[2] - 1) / DARK);      // seconds; HALF: the day, and the night without the longer sunset
export const pace = (h) => (h > SLOW[0] && h < SLOW[1] ? SLOW[2] : 1) * (h >= DAWN && h < DUSK ? DUSK - DAWN : DARK) / HALF;
export class Sky {
  constructor(scene, tex) {
    skyU.uCloudT.value = tex.clouds; this.hour = 17; this.kind = 'clear'; this.w = { ...WEATHER.clear }; this.dusk = 0; this.wet = this.night = 0; this.expo = 1; this.sunK = C(1, .7, .42); this.flash = 0; this.next = 5; this.haze = U(0);
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), rich(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, toneMapped: false, uniforms: { ...shared, uHaze: this.haze }, vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position, 1.); gl_Position.z = gl_Position.w*.9999999; }', fragmentShader: FRAG }))); this.dome.renderOrder = 2;      /* after the city: what stands in front of the sky saves its cost */  this.dome.frustumCulled = false; this.dome.userData.sea = 'air', scene.add(this.dome); this.fall(scene); this.set(17);
  }
  // rain: one box of drops that travels with the camera
  fall(scene) {
    const n = 2600, g = new THREE.InstancedBufferGeometry(), r = new Float32Array(n * 4); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); let s = 5; const R = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < n * 4; i++) r[i] = R(); g.setAttribute('a', new THREE.InstancedBufferAttribute(r, 4)); this.fg = g; this.n = n;
    this.fu = { ...shared, uC: U(C()), uVel: U(new THREE.Vector3()) };
    this.drops = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, uniforms: this.fu, vertexShader: `attribute vec4 a; varying float vA; varying vec2 vU; uniform float uTime; uniform vec3 uVel;
      void main(){ vec3 B = vec3(30., 17., 30.); float sp = 15.*(.8 + .4*a.w); vec3 p = a.xyz*B; p.y -= uTime*sp; p.xz += uTime*1.6*vec2(1., .35); vec3 o = cameraPosition - B*vec3(.5, .42, .5); p = o + mod(p - o, B); vec3 v = p - cameraPosition; float d = length(v);
        vec3 dir = normalize(vec3(1.6, -sp, .56) - uVel*.75), side = normalize(cross(dir, v)); vec3 q = p + side*position.x*(.0045 + d*.00045) - dir*position.y*(.40 + .35*a.w); vU = vec2(position.x, position.y*2. - 1.); vA = smoothstep(.6, 1.6, d)*(1. - smoothstep(9., 16., d)); gl_Position = projectionMatrix*viewMatrix*vec4(q, 1.); }`,
      fragmentShader: 'varying float vA; varying vec2 vU; uniform vec3 uC; void main(){ float k = (1. - abs(vU.x))*(1. - vU.y*vU.y); gl_FragColor = vec4(uC, k*vA*.30); }' })); this.drops.frustumCulled = false; this.drops.renderOrder = 8; this.drops.visible = false; this.drops.userData.sea = 'air', scene.add(this.drops);
  }
  // everything that depends on the clock and the weather
  set(h) {
    this.hour = h = ((h % 24) + 24) % 24; let i = 0; while (i < K.length - 2 && h >= K[i + 1][0]) i++; const a = K[i], b = K[i + 1], t = (h - a[0]) / (b[0] - a[0]), w = this.w, D = w.dark, v = (n) => a[n].map((x, j) => mix(x, b[n][j], t)), f = (n) => mix(a[n], b[n], t), gray = (c, k) => { const l = c[0] * .3 + c[1] * .55 + c[2] * .15; return c.map((x) => mix(x, l, k)); };
    const S = v(1), A = gray(v(2), D * .5).map((x) => x * (1 - D * .36)); this.sunK.setRGB(...S.map((x) => x * w.sun)); shared.uAmbK.value.setRGB(...A); shared.uEnvK.value = f(3) * (1 - D * .55); this.night = Math.max(f(10), D * (.5 - .28 * sm(7, 9, h) * (1 - sm(15, 17, h)))); shared.uNight.value = this.night; shared.uLit.value = h < 3 ? mix(.42, .24, sm(0, 3, h)) : h < 9 ? mix(.24, .24, sm(4.4, 6.4, h)) : h < 21.5 ? mix(.24, .56, sm(9, 15, h)) : mix(.56, .42, sm(21.5, 24, h)); this.expo = f(11) * (1 + D * .16);
    const over = v(5).reduce((x, y) => x + y, 0) / 3 * .62, fog = gray(v(9), D * .8).map((x) => x * (1 - D * .22)); skyU.uZen.value.setRGB(...v(4).map((x) => mix(x, over * .62, D))); skyU.uHor.value.setRGB(...v(5).map((x) => mix(x, over, D))); skyU.uGlow.value.setRGB(...v(6).map((x) => x * (1 - D * .92))); skyU.uCloudC.value.setRGB(...gray(v(7), D * .9).map((x) => x * (1 - D * .58))); skyU.uCloudD.value.setRGB(...gray(v(8), D * .7).map((x) => x * (1 - D * .30))); skyU.uCover.value = w.cover;
    // the sunset of the bay: comes up with the low sun and drains into the night
    const Q = DUSKS[this.dusk] || DUSKS[0]; const dk = this.dk = sm(17.5, 18.5, h) * (1 - sm(19.7, 20.9, h)) * (1 - D), late = sm(18.9, 20.6, h), dim = 1 - .72 * late; skyU.uDusk.value = dk; Q.c.forEach((c, j) => skyU.uD.value[j].setRGB(c[0] * dim * (1 - .25 * late), c[1] * dim * (1 - (j < 2 ? .45 : .1) * late), c[2] * dim * (1 + (j > 1 ? .35 : .1) * late)));
    if (dk > 0) { const M_ = (u, c, k) => u.value.lerp(DC.setRGB(...c.map((x) => x * dim)), dk * k); M_(skyU.uCloudC, Q.cl, 1); M_(skyU.uCloudD, Q.cs, 1); skyU.uCover.value = mix(w.cover, Math.min(w.cover, Q.cover), dk); fog.forEach((x, j) => { fog[j] = mix(x, Q.fog[j] * dim, dk); }); }
    { const k = dk * sm(18.35, 19.1, h); this.sunK.multiplyScalar(1 - .86 * k); shared.uAmbK.value.multiplyScalar(1 - .58 * k); shared.uEnvK.value *= 1 - .45 * k; } shared.uFogCol.value.setRGB(...fog); shared.uFogSun.value.setRGB(...fog.map((x, j) => mix(mix(x * 1.5 + v(6)[j] * .55, x * 1.08, D), Q.sun[j] * dim, dk))); const az = Math.atan2(shared.uSunDir.value.x, shared.uSunDir.value.z), el = f(12), night = h < 5.4 || h > 19.6; const hh = h < 12 ? h + 24 : h, mt = (hh - RISE) / (SET - RISE); skyU.uMoon.value = mt > 0 && mt < 1 ? sm(18.4, 19.5, hh) * (1 - sm(29.3, 30, hh)) * (1 - sm(.80, .95, w.cover)) * (1 - .75 * dk) : 0; { const q = Math.max(0, Math.min(1, mt)), A = 1.83 * (1 - 2 * q), E = -.04 + .39 * Math.sin(Math.PI * q) ** .7; skyU.uMoonD.value.set(Math.sin(A) * Math.cos(E), Math.sin(E), Math.cos(A) * Math.cos(E)); } skyU.uStars.value = sm(.8, 1, f(10)) * (night ? 1 : 0) * (1 - sm(.5, .85, w.cover)); const e = el; skyU.uDisc.value.set(Math.sin(az) * Math.cos(e), Math.sin(e), Math.cos(az) * Math.cos(e)); skyU.uDiscC.value.setRGB(26, 20, 12).multiplyScalar(night ? 0 : (1 - sm(.45, .8, w.cover)) * sm(-.03, .06, el)); this.haze.value = Math.min(1, Math.max(0, (w.fog - 5) / 22)); this.fogK = w.fog * (1 - .45 * dk); this.dirty = true;
  }
  weather(k) { if (WEATHER[k]) this.kind = k; }
  // what comes next, and for how many seconds: mostly clear, and always clear or cloudy between two kinds of bad weather
  static next(k, r = Math.random(), s = Math.random()) { const n = k === 'clear' ? (r < .42 ? 'cloudy' : r < .76 ? 'rain' : 'fog') : k === 'cloudy' ? (r < .25 ? 'rain' : 'clear') : r < .85 ? 'clear' : 'cloudy'; return [n, n === 'clear' ? 150 + s * 130 : 55 + s * 45]; }
  update(dt, cam, vel, cycle) {      // cycle: does the clock run
    const t = WEATHER[this.kind], w = this.w; let ch = 0; const wetNow = w.rain;
    // the clouds gather first, then it starts to fall; at the end it stops falling first, then the sky opens
    for (const k in w) { const fall = k === 'rain', to = fall && t[k] && w.cover < .84 ? 0 : t[k], d = to - w[k]; if (Math.abs(d) < .002) { w[k] = to; continue; } const q = 1 - Math.exp(-dt * (fall ? .16 : wetNow > .25 && t.cover < w.cover ? .02 : .10)); if (k === 'fog') w.fog *= (to / w.fog) ** q; else w[k] += d * q; ch = 1; }
    if (cycle) { this.hour += pace(this.hour) * dt; ch = 1; } if (ch) this.set(this.hour);
    this.wet += ((w.rain > .3 ? 1 : 0) - this.wet) * (1 - Math.exp(-dt * (w.rain > .3 ? .22 : .035))); shared.uRain.value = this.wet; shared.uSea.value = w.sea;
    this.dome.position.copy(cam.position); const f = w.rain, on = f > .04 && !shared.uUnder.value; this.drops.visible = on; if (on) { this.fg.instanceCount = Math.round(this.n * Math.min(1, f) * (this.lite ? .45 : 1)); const l = shared.uFogCol.value; this.fu.uC.value.setRGB(l.r * 1.5 + .05, l.g * 1.5 + .05, l.b * 1.5 + .055); this.fu.uVel.value.lerp(vel, Math.min(1, dt * 4)); }
    // lightning, only in rain
    if (w.rain > .8) { this.next -= dt; if (this.next < 0) { this.next = 9 + Math.random() * 22; this.flash = 1; this.thunder = this.thunderAt = .3 + Math.random() * 3; } } this.flash *= Math.exp(-dt * 7); shared.uFlash.value = this.flash > .02 ? this.flash * (.6 + .4 * Math.sin(this.next * 90)) * .5 : 0;
  }
}
