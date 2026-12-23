// The sea and the rivers: a disc of water that travels with the camera, finer close by, with real rolling waves out to the horizon.
// The same wave sum runs here on the CPU, so boats and swimmers ride exactly what is drawn.
import * as THREE from 'three';
import { shared, FOG } from './materials.js';
import { SKYGL } from './sky.js';
import { SEA } from './plan.js';
// direction, wavelength, height, sharpness
const W = [[.10, 1, 46, .34], [-.35, .94, 29, .20], [.62, .78, 17, .115], [-.80, .60, 9.5, .062], [.95, -.30, 5.6, .032]].map(([x, y, l, a]) => { const n = Math.hypot(x, y), k = 6.2831853 / l; return [x / n, y / n, k, a, Math.sqrt(9.81 * k)]; });
const smooth = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
// how rough it is at a spot: the open sea south of the city rolls, the rivers only ripple. bed: depth of the water where the bottom is known
// between the first island and the towers of the south lies a sheltered bay
const bay = (x, z) => smooth(-1350, -1000, x) * (1 - smooth(1250, 1500, x)) * (1 - smooth(3600, 4400, z));
export const swell = (x, z) => .30 + .70 * smooth(420, 760, z) * (1 - .93 * bay(x, z));
export function wave(x, z, t = shared.uTime.value) { let h = 0; const s = swell(x, z) * shared.uSea.value * shore(x, z); for (const [a, b, k, m, w] of W) h += m * Math.sin(k * (a * x + b * z) - w * t); return SEA + h * s; }
export const LANDS = [];       // [x0, y0, x1, y1] of every piece of land with a sea wall
export const BEACH = { x0: 0, x1: 0, y0: 0, y1: 0, d: 0 };      // sand falls from y1 (dry) to y0 (deep)
const shore = (x, z) => { const B = BEACH; if (!B.d || x < B.x0 - 30 || x > B.x1 + 30) return 1; const f = (B.y1 + z) / (B.y1 - B.y0); return .25 + .75 * smooth(.25, 1.0, f); };
const WG = W.map(([a, b, k, m, w]) => `vec4(${a.toFixed(5)}, ${b.toFixed(5)}, ${k.toFixed(6)}, ${m.toFixed(4)})`), WS = W.map((w) => w[4].toFixed(5));
export class Sea {
  constructor(scene) {
    const R = 92, S = 128, p = [], ix = []; p.push(0, 0, 0); for (let i = 0; i < R; i++) { const r = 1.2 * Math.pow(1.101, i); for (let j = 0; j < S; j++) { const a = (j + (i & 1) * .5) / S * 6.2831853; p.push(Math.cos(a) * r, 0, Math.sin(a) * r); } } for (let j = 0; j < S; j++) ix.push(0, 1 + (j + 1) % S, 1 + j); for (let i = 0; i < R - 1; i++) for (let j = 0; j < S; j++) { const a = 1 + i * S + j, b = 1 + i * S + (j + 1) % S, c = a + S, d = b + S; if (i & 1) ix.push(a, b, d, a, d, c); else ix.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix);
    this.u = { ...shared, uL: { value: LANDS.map((l) => new THREE.Vector4(...l)) }, uB: { value: new THREE.Vector4(BEACH.x0, BEACH.y0, BEACH.x1, BEACH.y1) }, uBd: { value: BEACH.d }, uSunC: { value: new THREE.Color() }, uWake: { value: Array.from({ length: 4 }, () => new THREE.Vector4(1e6, 0, 0, 0)) } }; const n = LANDS.length;
    const SW = `const vec4 WV[5] = vec4[5](${WG.join(', ')}); const float WW[5] = float[5](${WS.join(', ')}); uniform float uTime, uSea, uBd; uniform vec4 uB; float swell(vec2 p){ return .30 + .70*smoothstep(420., 760., p.y)*(1. - .93*smoothstep(-1350., -1000., p.x)*(1. - smoothstep(1250., 1500., p.x))*(1. - smoothstep(3600., 4400., p.y))); } float shoreK(vec2 p){ if (uBd <= 0. || p.x < uB.x - 30. || p.x > uB.z + 30.) return 1.; return .25 + .75*smoothstep(.25, 1., (uB.w + p.y)/(uB.w - uB.y)); }`;
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: this.u, toneMapped: false, vertexShader: `${SW} varying vec3 vWp; varying float vH; void main(){ vec3 p = (modelMatrix*vec4(position, 1.)).xyz; float d = length(position.xz), s = swell(p.xz)*uSea*shoreK(p.xz), h = 0.; for (int i = 0; i < 5; i++) { float l = 6.2832/WV[i].z; h += WV[i].w*sin(WV[i].z*dot(WV[i].xy, p.xz) - WW[i]*uTime)*(1. - smoothstep(l*8., l*22., d)); } p.y += h*s; vWp = p; vH = h; gl_Position = projectionMatrix*viewMatrix*vec4(p, 1.); }`,
      fragmentShader: `varying vec3 vWp; varying float vH; ${SW} uniform sampler2D uNoise, uCity; uniform vec4 uCityBox, uL[${n}], uWake[4]; uniform float uFogK, uNight, uEnvK, uUnder; uniform vec3 uFogCol, uFogSun, uSunDir, uSunC, uAmbK; ${SKYGL}
        float box(vec2 p, vec4 b){ vec2 c = (b.xy + b.zw)*.5, h = (b.zw - b.xy)*.5, q = abs(p - c) - h; return length(max(q, 0.)) + min(max(q.x, q.y), 0.); }
        float h21(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y)*q.z); }
        void main(){ vec2 p = vWp.xz, m = vec2(p.x, -p.y); float land = 1e5; for (int i = 0; i < ${n}; i++) land = min(land, box(m, uL[i])); if (land < -1.5) discard;
          vec3 V = vWp - cameraPosition; float d = length(V); V /= d; float t = uTime, sw = swell(p)*uSea*shoreK(p); vec2 g = vec2(0.); for (int i = 0; i < 5; i++) { float l = 6.2832/WV[i].z; g += WV[i].xy*WV[i].z*WV[i].w*cos(WV[i].z*dot(WV[i].xy, p) - WW[i]*t)*(1. - smoothstep(l*22., l*55., d)); } g *= sw; 
          vec2 e = vec2(.6, 0.); 
          #define N1(q) (texture2D(uNoise, (q)*.043 + vec2(t*.011, -t*.008)).r + texture2D(uNoise, (q).yx*.017 - vec2(t*.006, t*.004)).r*1.4)
          #define N2(q) (texture2D(uNoise, (q)*.19 + vec2(-t*.03, t*.023)).r)
          float a0 = N1(p), b0 = N2(p); vec2 g1 = vec2(N1(p + e.xy) - a0, N1(p + e.yx) - a0)/.6, g2 = vec2(N2(p + e.xy*.4) - b0, N2(p + e.yx*.4) - b0)/.24; float far = 1./(1. + d*.0025); g += (g1*1.15*(1. - smoothstep(300., 1600., d)*.6) + g2*.30*(1. - smoothstep(30., 160., d)))*(.45 + .75*uSea)*(.5 + .5*far)*(1. - .42*uDusk);
          float wk = 0.; for (int i = 0; i < 4; i++) { vec2 q = p - uWake[i].xy; float c = cos(uWake[i].z), s = sin(uWake[i].z), al = q.x*s + q.y*c, ac = abs(q.x*c - q.y*s), L = 14. + uWake[i].w*7.; if (al > -2. && al < L && uWake[i].w > .3) { float w = 1.1 + al*.24, f = 1. - al/L; wk += f*smoothstep(w + 1.2, w - .4, ac)*(.35 + .65*smoothstep(w - 1.6, w, ac) + .5*smoothstep(1.2, .2, ac)*f)*min(1., uWake[i].w*.12); g += vec2(sin(ac*3.5 - al)*f*.06*step(ac, w + 2.)); } }
          vec3 N = normalize(vec3(-g.x, 1., -g.y)); if (dot(N, V) > -.02) N = normalize(N - V*(dot(N, V) + .02)); float fr = .02 + .98*pow(1. - clamp(dot(-V, N), 0., 1.), 5.); fr = mix(fr, fr*.72, smoothstep(200., 2500., d)); vec3 r = reflect(V, N); r.y = abs(r.y) + .01; r = normalize(r);
          vec3 s = skyBase(r); vec4 ck = clouds(r, t, 2.5); s = mix(s, ck.rgb, ck.a*.85); s = mix(s, uFogCol, smoothstep(.10, 0., r.y)*.6*(1. - .9*uDusk));
          // the skyline in the water: a few steps along the mirrored view through the height map of the city
          if (d < 1500.) { float hit = 0., q = 14.; vec2 hp = p; for (int i = 0; i < 7; i++) { vec2 c = (vec2(p.x + r.x*q, -(p.y + r.z*q)) - uCityBox.xy)/(uCityBox.zw - uCityBox.xy); if (c.x > 0. && c.y > 0. && c.x < 1. && c.y < 1.) { float hh = texture2D(uCity, c).g*1.25; if (r.y*q < hh) { hit = 1.; hp = p + r.xz*q; break; } } q *= 1.72; } if (hit > 0.) { float y = r.y*q; vec2 id = floor(vec2((hp.x + hp.y)*.28, y*.30)); float w = h21(id), hv = h21(floor(hp/26.)); vec3 wall = mix(vec3(.30, .23, .17), vec3(.20, .22, .26), hv)*(uAmbK*.42 + uSunC*.020); wall += uNight*step(.62, w)*vec3(1.2, .72, .30)*.42; s = mix(s, wall, .80*(1. - smoothstep(900., 1500., d))); } }
          float light = dot(uAmbK, vec3(.33)), up = clamp(vH*sw*1.6 + .35, 0., 1.); float depth = 9.; if (uBd > 0. && p.x > uB.x - 6. && p.x < uB.z + 6. && m.y > uB.y - 60. && m.y < uB.w + 30.) depth = max(0., (uB.w - m.y)*uBd - 2.4 + (vWp.y + 2.4)); 
          vec3 deep = vec3(.008, .042, .062), body = (deep + vec3(.010, .070, .066)*up*up*(.4 + sw))*(uAmbK*1.25 + uSunC*.035); body = mix(vec3(.17, .20, .13)*(uAmbK*.9 + uSunC*.05), mix(vec3(.03, .15, .14)*(uAmbK*1.1 + uSunC*.045), body, smoothstep(1.2, 5., depth)), smoothstep(0., 1.4, depth));
          vec3 c = mix(body, s, fr); vec3 H = normalize(uSunDir - V); float nh = max(dot(N, H), 0.); c += uSunC*(pow(nh, 420.)*.9 + pow(nh, 60.)*.05)*(1. - .55*uDusk)*smoothstep(-.02, .1, dot(N, uSunDir)); if (uMoon > .01) { float mh = max(dot(N, normalize(uMoonD - V)), 0.); c += uMoon*vec3(.62, .74, .95)*(pow(mh, 700.)*.9 + pow(mh, 90.)*.07)*smoothstep(-.02, .10, uMoonD.y); }
          if (uMoon > .01) { float mr = max(dot(r, uDisc), 0.); c += uMoon*vec3(.55, .65, .85)*pow(mr, 300.)*1.1*(1. - uDusk); }
          // foam on breaking tops, along the walls and where the waves run up the sand
          float fn = texture2D(uNoise, p*.23 + t*.012).r*.6 + texture2D(uNoise, p*.77 - t*.02).r*.4, cr = smoothstep(.62, 1.15, vH*sw*1.5 + fn*.55)*smoothstep(.55, .9, uSea*swell(p)); float edge = smoothstep(2.6 + sin(t*.8 + p.x*.11 + p.y*.13)*.8, .2, land)*smoothstep(.30, .62, fn + .12);
          float surf = 0.; if (depth < 3.2) { float ph = depth*2.1 + t*.75 + sin(p.x*.035)*1.6; surf = max(smoothstep(.72, 1., sin(ph))*smoothstep(2.6, .8, depth)*smoothstep(.28, .6, fn + .15), smoothstep(.42, .06, depth)*smoothstep(.25, .5, fn + .2)); }
          float fo = clamp(max(max(cr*.8, edge*.7), max(surf, wk*smoothstep(.2, .65, fn + .2))), 0., 1.); c = mix(c, vec3(.62, .66, .68)*(uAmbK*.85 + uSunC*.055), fo*(1. - smoothstep(500., 1500., d)*.7)); c += uNight*edge*0.;
          float al = 1.; if (depth < .10) { al = smoothstep(.0, .10, depth); } gl_FragColor = vec4(c, 1.); if (al < .5 && fn < .5) discard; ${FOG} }` }));
    this.mesh.frustumCulled = false; this.mesh.position.y = SEA; this.mesh.renderOrder = 0; scene.add(this.mesh);
  }
  update(cam) { const m = this.mesh; m.position.x = cam.position.x; m.position.z = cam.position.z;  }
}
