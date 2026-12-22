import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { shared, bake, extras, COAT, FOG } from './materials.js';
import { Post } from './post.js';
import { Crowd } from './peds.js';
import { Bike } from './bike.js';
import { buildLevel } from './level.js';
import { initInput, keys, look, stick, cfg, release } from './input.js';
import { startAudio, tickAudio, bell, mute, thud, engine, horn, door, steps, siren, rotor, glass, splash } from './audio.js';
import { plan, OLDB } from './plan.js';
import { WORLD, FARLAND } from './far.js';
import { Places } from './places.js';
import { Harbour } from './harbour.js';
import { City, materials } from './city.js';
import { cityLight, lampMap } from './light.js';
import { Sky } from './sky.js';
import { Sea, LANDS } from './sea.js';
import { Glow } from './glow.js';
import { Furniture, kitMaterial, carMaterial, leafMaterial, blobPool } from './pools.js';
import { Cars } from './cars.js';
import { Walker } from './walk.js';
import { Hero } from './hero.js';
import { Motos, Moto } from './moto.js';
import { Craft } from './craft.js';
import { Puffs, Bits } from './fx.js';
import { livery } from './vehicles.js';
import { People } from './people.js';
import { MiniMap } from './map.js';
import { makePanel } from './panel.js';
const $ = (i) => document.getElementById(i), Q = new URLSearchParams(location.search), DEV = Q.has('dev');
const S = { exposure: 1.42, sun: 2.05, fill: 1.0, bloom: .30, wet: .45, haze: .0003, shadows: true, shadowSize: 1024, fov: 56, height: 1.54, back: .43, tilt: -.115, bob: 1, unit: 'mph', assist: true, showFps: false, lite: false, cars: 14, people: 1, swipe: 1, auto: true, scale: 1.25, hour: 17, cycle: true, weather: 'clear', autoWeather: true };
const stats = { fps: 60, tris: 0, calls: 0 };
const A = new URL('../assets/', import.meta.url).href;

// ---------- stage: works held upright too, by turning the page 90 degrees
let W = 1, H = 1; const stage = $('stage');
function layout() { const t = innerHeight > innerWidth; stage.classList.toggle('turned', t); W = t ? innerHeight : innerWidth; H = t ? innerWidth : innerHeight; resize(); }

const canvas = $('c'); let world, renderer, post, scene, cam, sun, bike, crowd, sky, meta, P, city, stuff, cars, me, people, blob, map2, sea, glow, places, harbour, rd, motos, craft, puffs, bits; const T = {};
function resize() { if (!renderer) return; const k = S.scale; renderer.setSize(Math.round(W * k), Math.round(H * k), false); post.size(Math.round(W * k), Math.round(H * k)); cam.aspect = W / H; cam.updateProjectionMatrix(); }

// ---------- loading with real byte progress
const prog = {}; function show() { let a = 0, b = 0; for (const k in prog) { a += prog[k][0]; b += prog[k][1]; } const p = Math.min(99, Math.round(a / Math.max(b, 1) * 100)); $('bar').style.width = p + '%'; $('golab').textContent = `Loading ${p}%`; }
async function bytes(f, size) {
  prog[f] = [0, size || 1e5]; const r = await fetch(A + f); if (!r.ok) throw new Error(f + ' ' + r.status); if (!r.body) { const b = await r.arrayBuffer(); prog[f][0] = prog[f][1]; show(); return b; }
  const rd = r.body.getReader(), L = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; L.push(value); n += value.length; prog[f][0] = Math.min(n, prog[f][1]); show(); } const o = new Uint8Array(n); let i = 0; for (const c of L) { o.set(c, i); i += c.length; } prog[f][0] = prog[f][1]; return o.buffer;
}
async function image(f) { const b = await bytes(f, meta.sizes[f]); const im = new Image(); im.decoding = 'async'; const u = URL.createObjectURL(new Blob([b], { type: f.endsWith('jpg') ? 'image/jpeg' : f.endsWith('png') ? 'image/png' : 'image/webp' })); im.src = u; await im.decode(); URL.revokeObjectURL(u); return im; }
async function tex(f, { srgb = false, repeat = true, aniso = 8, mip = true, flip = true, red = false } = {}) { const t = new THREE.Texture(await image(f)); if (red) { t.format = THREE.RedFormat; t.unpackAlignment = 1; } t.flipY = flip; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.anisotropy = Math.min(aniso, renderer.capabilities.getMaxAnisotropy()); t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.needsUpdate = true; return t; }
const gl = new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder);
// models are plain glTF JSON with one base64 buffer; decode it here and hand the loader a binary glTF
function unbase64(s, from) {
  const n = s.length - from, pad = s.endsWith('==') ? 2 : s.endsWith('=') ? 1 : 0, o = new Uint8Array(n / 4 * 3 - pad), step = 1 << 16; let k = 0;
  for (let i = from; i < s.length; i += step) { const t = atob(s.slice(i, i + step)); for (let q = 0; q < t.length; q++) o[k++] = t.charCodeAt(q); }
  return o;
}
async function model(f) {
  const j = JSON.parse(new TextDecoder().decode(await bytes(f, meta.sizes[f]))), uri = j.buffers[0].uri, bin = unbase64(uri, uri.indexOf(',') + 1); delete j.buffers[0].uri;
  const head = new TextEncoder().encode(JSON.stringify(j)), a = (head.length + 3) & ~3, b = (bin.length + 3) & ~3, o = new Uint8Array(28 + a + b).fill(32, 20, 20 + a), v = new DataView(o.buffer);
  [0x46546c67, 2, o.length, a, 0x4e4f534a].forEach((x, i) => v.setUint32(i * 4, x, true)); o.set(head, 20); v.setUint32(20 + a, b, true); v.setUint32(24 + a, 0x004e4942, true); o.set(bin, 28 + a);
  return (await gl.parseAsync(o.buffer, '')).scene;
}
async function hdr(f, range) { // sqrt-encoded webp -> half-float equirect
  const im = await image(f), c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data, o = new Uint16Array(d.length); const lut = new Uint16Array(256); for (let i = 0; i < 256; i++) lut[i] = THREE.DataUtils.toHalfFloat((i / 255) ** 2 * range); const one = THREE.DataUtils.toHalfFloat(1);
  for (let y = 0; y < c.height; y++) for (let i = 0; i < c.width; i++) { const s = (y * c.width + i) * 4, t = ((c.height - 1 - y) * c.width + i) * 4; o[t] = lut[d[s]]; o[t + 1] = lut[d[s + 1]]; o[t + 2] = lut[d[s + 2]]; o[t + 3] = one; }
  const t = new THREE.DataTexture(o, c.width, c.height, THREE.RGBAFormat, THREE.HalfFloatType); t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}

// a strip of pictures stacked on top of each other -> texture array. pick(pixels, target, i) copies one pixel
async function layers(f, n, comp, srgb, panels = 1, pick) {
  const im = await image(f), w = im.width / panels, h = im.height / n, o = new Uint8Array(w * h * n * comp), c = document.createElement('canvas'); c.width = im.width; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); let k = 0;
  for (let l = 0; l < n; l++) { x.drawImage(im, 0, -l * h); const d = x.getImageData(0, 0, c.width, h).data; for (let y = h - 1; y >= 0; y--) for (let i = 0; i < w; i++, k += comp) pick(d, (y * c.width + i) * 4, w * 4, o, k); }
  return { o, w, h, n, comp, srgb };
}
function arrayTex({ o, w, h, n, comp, srgb }) { const t = new THREE.DataArrayTexture(o, w, h, n); t.format = comp === 4 ? THREE.RGBAFormat : THREE.RGFormat; t.type = THREE.UnsignedByteType; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); t.unpackAlignment = 1; t.needsUpdate = true; return t; }
async function facadeTex(a, m, n) { const [c, q] = await Promise.all([layers(a, n, 4, true, 1, (d, i, s, o, k) => { o[k] = d[i]; o[k + 1] = d[i + 1]; o[k + 2] = d[i + 2]; }), layers(m, n, 4, false, 3, (d, i, s, o, k) => { o[k] = d[i]; o[k + 1] = d[i + s]; o[k + 3] = d[i + 2 * s]; })]); const nn = new Uint8Array(q.w * q.h * n * 2); for (let i = 0, k = 0; i < q.o.length; i += 4) { nn[k++] = q.o[i]; nn[k++] = q.o[i + 1]; } const rx = q.w / c.w, ry = q.h / c.h; for (let l = 0; l < n; l++) for (let y = 0; y < c.h; y++) for (let x = 0; x < c.w; x++) c.o[((l * c.h + y) * c.w + x) * 4 + 3] = q.o[((l * q.h + (y * ry | 0)) * q.w + (x * rx | 0)) * 4 + 3]; return [arrayTex(c), arrayTex({ ...q, o: nn, comp: 2 })]; }

// loose autumn leaves, thickest along the gutters
function fallenLeaves(n = 1500) {
  const g = new THREE.PlaneGeometry(.085, .06).rotateX(-Math.PI / 2), m = bake(new THREE.MeshStandardMaterial({ roughness: .8, side: THREE.DoubleSide }), 'dyn', { tint: false, key: 'lf', albedo: 'vec2 lq = vUv*2.-1.; lq.y /= .80 - .62*lq.x*lq.x; if (lq.x*lq.x + lq.y*lq.y > .92) discard; diffuseColor.rgb *= .72 + .5*smoothstep(0., .10, abs(vUv.y-.5));' }); m.defines = { ...m.defines, USE_UV: '' };
  const o = new THREE.InstancedMesh(g, m, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color(), P = [0xc98a1c, 0xd9a52c, 0xa8641a, 0x8f4a16, 0xb9a03a]; let r = 11; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { const s = rnd() < .5 ? -1 : 1, k = rnd(), x = s * (k < .5 ? 4.72 - rnd() ** 2.2 * 2.2 : k < .72 ? rnd() * 4 : 5 + rnd() * 3.4), z = -(rnd() * 312 - 8), road = Math.abs(x) < 4.8, cr = -z > 146 && -z < 159; e.set((rnd() - .5) * .5, rnd() * 6.28, (rnd() - .5) * .5); const w = .7 + rnd() * .7; M.compose(new THREE.Vector3(x, (road ? .07 * (1 - (x / 4.8) ** 2) : cr ? 0 : .17) + .014, z), q.setFromEuler(e), new THREE.Vector3(w, w, w)); o.setMatrixAt(i, M); o.setColorAt(i, c.set(P[rnd() * 5 | 0])); }
  o.frustumCulled = false; o.receiveShadow = true; return o;
}

async function init() {
  meta = await (await fetch(A + 'world.json')).json(); const map = await (await fetch(A + 'collide.json')).json();
  renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'high-performance', stencil: false }); renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.info.autoReset = false;
  post = new Post(renderer); scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(S.fov, 2, .07, 3600);
  S.scale = Math.min(Q.has('scale') ? +Q.get('scale') : 1.4, devicePixelRatio || 1); layout();
  const mt = meta.mats; const jobs = []; const want = (k, p) => jobs.push(p.then((v) => { T[k] = v; }));
  for (const k in meta.textures) { const o = meta.textures[k]; want(k, tex(o.f, o)); }
  want('amb', tex(meta.lm.amb, { repeat: false, aniso: 4, mip: false })); want('sunm', tex(meta.lm.sun, { repeat: false, aniso: 4, mip: false, red: true })); want('grid', tex(meta.grid.f, { repeat: false, mip: false, aniso: 1 }));
  want('noise', tex('noise.webp', { mip: true })); want('clouds', tex('clouds.webp', { aniso: 2 }));
  meta.probes.forEach((p, i) => want('probe' + i, hdr(p.f, meta.probeRange))); for (let i = 0; i < 8; i++) want('ped' + i, tex(`ped${i}.webp`, { srgb: true, flip: false, repeat: false, aniso: 4 }));
  want('cprobe', hdr('city/probe.webp', 6)); want('fac', facadeTex('city/fa.webp', 'city/fam.webp', 16)); want('wl', layers('city/wall.webp', 6, 4, true, 1, (d, i, s, o, k) => { o[k] = d[i]; o[k + 1] = d[i + 1]; o[k + 2] = d[i + 2]; o[k + 3] = 255; }).then(arrayTex)); want('wn', layers('city/walln.webp', 6, 4, false, 1, (d, i, s, o, k) => { o[k] = d[i]; o[k + 1] = d[i + 1]; o[k + 2] = d[i + 2]; o[k + 3] = 255; }).then(arrayTex)); want('bas', facadeTex('city/fb.webp', 'city/fbm.webp', 8)); for (const [k, srgb] of [['road'], ['hex', true], ['hex_n'], ['grass', true]]) want('c_' + k, tex(`city/${k}.webp`, { srgb: !!srgb })); let spec; want('carfar', fetch(A + 'carfar.json').then((q) => q.json())); jobs.push(fetch(A + 'cars.json').then((q) => q.json()).then((q) => { spec = q; }));
  want('moves', fetch(A + 'moves.json').then((q) => q.json())); for (const k of ['world', 'peds', 'bike', 'hands', 'cars', 'kit', 'arch']) want(k, model(k + '.gltf.json')); want('man_m', model('man.gltf.json')); want('man', tex('man.webp', { srgb: true, flip: false, repeat: false, aniso: 4 })); want('manhair', tex('manhair.webp', { srgb: true, flip: false, repeat: false, aniso: 4 })); for (const k of ['man_n', 'man_r']) want(k, tex(k + '.webp', { flip: false, repeat: false, aniso: 4 })); await Promise.all(jobs);
  const soon = () => new Promise((r) => setTimeout(r, 30)); $('golab').textContent = 'Building the city…'; await soon();

  shared.uAmbTex.value = T.amb; shared.uSunTex.value = T.sunm; shared.uGrid.value = T.grid; shared.uNoise.value = T.noise; shared.uAmbR.value = meta.lm.range; shared.uGridR.value = meta.grid.range; shared.uGridBox.value.fromArray(meta.grid.box);
  const sd = new THREE.Vector3(meta.sun.dir[0], meta.sun.dir[2], -meta.sun.dir[1]); shared.uSunDir.value.copy(sd); shared.uFogCol.value.setRGB(.40, .49, .62); shared.uFogSun.value.setRGB(1.25, 1.12, .95);
  const pm = new THREE.PMREMGenerator(renderer); const env = meta.probes.map((_, i) => pm.fromEquirectangular(T['probe' + i]).texture), cenv = pm.fromEquirectangular(T.cprobe).texture; pm.dispose();
  scene.environment = env[0];
  sky = new Sky(scene, { clouds: T.clouds });
  sun = new THREE.DirectionalLight(new THREE.Color(...meta.sun.col), meta.sun.E); sun.castShadow = true; sun.shadow.mapSize.setScalar(S.shadowSize); const sc = sun.shadow.camera; sc.left = -7; sc.right = 7; sc.top = 7; sc.bottom = -7; sc.near = 1; sc.far = 110; sun.shadow.bias = -.0006; sun.shadow.normalBias = .035; sun.shadow.radius = 2; scene.add(sun, sun.target); sun.userData.d = sd;

  // ---------- world materials
  const mats = {}; const std = (n) => { const c = mt[n] || {}; const o = { roughness: c.rough ?? 1, metalness: c.metal ?? 0, envMapIntensity: c.env ?? 1 }; if (T[n]) o.map = T[n]; if (T[n + '_n']) { o.normalMap = T[n + '_n']; o.normalScale = new THREE.Vector2(c.ns ?? 1, c.ns ?? 1); } if (T[n + '_r']) o.roughnessMap = T[n + '_r']; if (c.color) o.color = new THREE.Color(...c.color); return o; };
  const get = (name, mode, pi) => {
    const key = name + mode + pi; if (mats[key]) return mats[key]; const n = name; let m;
    if (n === 'glass') m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { e: { value: T['probe' + pi] }, k: { value: 1 } }, vertexShader: 'varying vec3 w,n; void main(){ vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; n=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*p; }', fragmentShader: `varying vec3 w,n; uniform sampler2D e; uniform float k; void main(){ vec3 v=normalize(w-cameraPosition); vec3 N=normalize(n); if(dot(v,N)>0.) N=-N; N=normalize(N+vec3(0.,sin(w.y*2.3+w.z*1.1)*.004,sin(w.z*3.+w.x)*.004)); float f=.055+.945*pow(1.-clamp(dot(-v,N),0.,1.),5.); vec3 r=reflect(v,N); vec2 u=vec2(atan(r.x,-r.z)/6.2831853+.5, asin(clamp(r.y,-1.,1.))/3.14159265+.5); vec3 c=textureLod(e,u,0.).rgb*k; gl_FragColor=vec4(c*f*1.15, min(1.,f+.10)); }` });
    else if (n === 'glow') m = new THREE.ShaderMaterial({ toneMapped: false, vertexShader: 'attribute vec4 _tint; varying vec3 c; void main(){ c=_tint.rgb*3.2; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 c; void main(){ gl_FragColor=vec4(c,1.); }' });
    else if (n === 'leaf') m = new THREE.MeshBasicMaterial({ map: T.leaf, alphaTest: .42, side: THREE.DoubleSide, toneMapped: false });
    else if (n === 'shop' || n === 'bulb') { const c = mt[n]; m = bake(new THREE.MeshStandardMaterial({ ...std(n), emissive: 0xffffff, emissiveIntensity: c.emit, emissiveMap: T[n] || null }), mode, { key: n, occ: '0.' }); if (n === 'bulb') m.emissive.set(1, .74, .42); }
    else if (n === 'win') m = bake(new THREE.MeshStandardMaterial({ ...std(n), roughness: .06, emissive: 0xffffff, emissiveIntensity: .35, emissiveMap: T.win, envMapIntensity: .3 }), mode, { key: 'win', occ: '1.', uniforms: { uProbe: { value: T['probe' + pi] } }, pars: 'uniform sampler2D uProbe;', post: COAT('1.15', '.10'), normal: 'normal = normalize(normal + .010*vec3(sin(vWp.y*3.1+vWp.z*2.7), sin(vWp.y*2.3-vWp.z*1.9), 0.));' });
    else if (n.startsWith('car_')) m = bake(new THREE.MeshStandardMaterial({ map: T[n], roughnessMap: T[n + '_m'], metalnessMap: T[n + '_m'], roughness: 1, metalness: .35, envMapIntensity: .55 }), mode, { key: 'car', uniforms: { uProbe: { value: T['probe' + pi] } }, pars: 'uniform sampler2D uProbe;', post: COAT('(.25 + .75*clamp(dot(bakedAmb, vec3(.33))*4., 0., 1.)) * (1.-smoothstep(.45,.75,roughnessFactor))', '.05'), tint: false, occ: 'clamp(dot(bakedAmb, vec3(.33))*3.2 + .25, 0., 1.)', rough: 'diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vTint, texelRoughness.r);' });
    else if (n === 'zebra') m = bake(new THREE.MeshStandardMaterial({ ...std(n), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), mode, { key: 'z' });
    else if (n === 'carmetal' || n === 'cardark') m = bake(new THREE.MeshStandardMaterial({ ...std(n), envMapIntensity: 1.2, side: mt[n]?.two ? THREE.DoubleSide : THREE.FrontSide }), mode, { key: 'cp', occ: 'clamp(dot(bakedAmb, vec3(.33))*3. + .15, 0., 1.)' });
    else { const x = /cobble/.test(n) ? extras.cobble : /sidewalk|asphalt/.test(n) ? extras.ground : /brick|stone|plaster/.test(n) ? extras.wall : /paint|metal|fabric/.test(n) ? extras.paint : {}; m = bake(new THREE.MeshStandardMaterial({ ...std(n), alphaTest: mt[n]?.cut || 0, side: mt[n]?.two ? THREE.DoubleSide : THREE.FrontSide }), mode, x); }
    if (n === 'glass') glassy.push(m); if (n === 'leaf') leafy.push(m); if (m.isMeshStandardMaterial) m.envMap = env[pi]; return (mats[key] = m);
  };
  for (const k of ['', '_n', '_r']) T['propleaf' + k] = T['prop' + k];
  T.world.updateMatrixWorld(true); const ms = []; lods.length = 0; T.world.traverse((o) => o.isMesh && ms.push(o));
  for (const o of ms) {
    const [mode, mat] = o.material.name.split('|'); const bx = new THREE.Box3().setFromObject(o), cz = -(bx.min.z + bx.max.z) / 2; const nm = (/~/.test(o.name) ? o.name : o.parent.name).split('~')[1]?.match(/^(hi|lo|\d+)/)?.[0]; if (nm || mode === 'vc') lods.push({ o, k: nm || '100', lf: /leaf/.test(o.name + o.parent.name), z0: -bx.max.z, z1: -bx.min.z }); let pi = 0; meta.probes.forEach((p, i) => { if (Math.abs(p.y - cz) < Math.abs(meta.probes[pi].y - cz)) pi = i; });
    if (mode === 'vc') mendLight(o.geometry); o.material = get(mat, mode, pi); o.receiveShadow = mode === 'lm' && /cobble|sidewalk|asphalt/.test(mat); o.castShadow = false; o.matrixAutoUpdate = false; if (mat === 'glass') o.renderOrder = 5;
    if (mat === 'leaf') { const g = o.geometry; if (g.attributes._light) { const m = o.material; m.onBeforeCompile ||= null; if (!m.userData.ok) { m.userData.ok = 1; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, shared); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 _light; varying vec3 vL, vWp; uniform float uTime,uAmbR;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvL=_light.rgb*_light.rgb*uAmbR*2.*1.25+.05; transformed += .035*_light.a*vec3(sin(uTime*1.7+position.z*.9+position.y), .5*sin(uTime*2.3+position.x*2.), cos(uTime*1.3+position.y*1.7)); vWp = (modelMatrix*vec4(transformed, 1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vL, vWp; uniform float uFogK, uSnow; uniform vec3 uFogCol, uFogSun, uSunDir;').replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, vec3(.7, .73, .78), uSnow*.55)*vL;').replace('#include <fog_fragment>', FOG); }; m.needsUpdate = true; } } }
  }
  scene.add(T.world); scene.add(fallenLeaves());
  await soon(); buildCity(env, cenv, map, spec);
  apply(); initInput({ act, view, jump }); makePanel($('panel'), S, apply, stats, PLACES); $('panel').hidden = true; map2 = new MiniMap($('map'), P);
  setMode('walk'); step(.016); await renderer.compileAsync?.(scene, cam); draw();
  $('go').disabled = false; $('golab').textContent = 'Start'; if (DEV) begin();
}
// single corners whose baked sky light came out black-blue (noise under leaves) take the light of the corners next to them
function mendLight(g) {
  const k = g.attributes._bake, x = g.index; if (!k || k.ok) return; k.ok = true; const bad = (i) => k.getZ(i) > .06 && k.getX(i) < k.getZ(i) * .6;
  for (let t = 0; t < x.count; t += 3) { const v = [x.getX(t), x.getX(t + 1), x.getX(t + 2)], b = v.map(bad); if (!(b[0] || b[1] || b[2]) || (b[0] && b[1] && b[2])) continue; const good = v.filter((_, i) => !b[i]); for (let i = 0; i < 3; i++) if (b[i]) { const m = (f) => good.reduce((a, q) => a + k[f](q), 0) / good.length; k.setXYZ(v[i], m('getX'), m('getY'), m('getZ')); } }
}
// ---------- the city around the hand-built street
function buildCity(env, cenv, map, spec) {
  P = plan(); world = buildLevel(map, P); const sd = meta.sun.dir, cl = cityLight(P, OLDB, [sd[0], sd[1], sd[2]], WORLD, 1.6); shared.uCity.value = cl.tex; sunAt = cl.at; shared.uCityBox.value.fromArray(cl.box); T.cprobe.minFilter = T.cprobe.magFilter = THREE.LinearFilter;
  // lamps: street poles, park lamps, the bulbs of the old street, and what the shop windows spill on the pavement
  const LL = [], GL = []; for (const [x, y, k, yaw] of P.lamps) { const c = Math.cos(yaw || 0), n = Math.sin(yaw || 0), a = k ? 2.75 : 0; LL.push([x + c * a, y + n * a, 1.7, .95, .40, k ? 21 : 14]); GL.push([x + c * a, y + n * a, k ? 8.72 : 4.12, 1.5, .86, .38, k ? 1.7 : 1.3]); }
  for (const e of P.edges) { if (e.quiet) continue; const a = P.nodes[e.a], b = P.nodes[e.b], l = Math.hypot(b.x - a.x, b.y - a.y), n = Math.round(l / 24); for (let k = 0; k < n; k++) { const u = (k + .5) / n, s = k & 1 ? 1 : -1; LL.push([a.x + (b.x - a.x) * u + (e.v ? s * e.w * .7 : 0), a.y + (b.y - a.y) * u + (e.v ? 0 : s * e.w * .7), 1.15, .66, .28, 19]); } }
  for (let y = -20; y < 360; y += 19) for (const q of [-1, 1]) LL.push([q * 5.2, y + q * 5, 1.25, .72, .31, 17]);
  for (let y = 396; y < 545; y += 21) for (const x of [-32, -4, 12]) LL.push([x, y + x * .3, 1.35, .85, .42, 21]);
  const seen = new Set(); T.world.updateMatrixWorld(true); T.world.traverse((o) => { if (!o.isMesh || !/bulb/.test(o.name + o.parent.name)) return; const p = o.geometry.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); const q = Math.round(v.x / 1.5) + ',' + Math.round(v.z / 2.5); if (seen.has(q)) continue; seen.add(q); LL.push([v.x, -v.z, 1.0, .58, .25, 10]); GL.push([v.x, -v.z, v.y, .8, .48, .22, .7]); } });
  for (const b of P.blds) if (b.base && /shops|lobby/.test(b.base)) b.pts.forEach((p, i) => { if (b.e && b.e[i] !== 1) return; const q = b.pts[(i + 1) % b.pts.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(l / 9)); for (let k = 0; k < n; k++) { const u = (k + .5) / n, h = (b.seed * 97 + k * 3.7) % 1; LL.push([p[0] + (q[0] - p[0]) * u + (q[1] - p[1]) / l * 1.6, p[1] + (q[1] - p[1]) * u - (q[0] - p[0]) / l * 1.6, .42, h < .6 ? .33 : .40, h < .6 ? .20 : .42, 6.5]); } });
  shared.uWl.value = T.wl; shared.uWn.value = T.wn;
  const X = { fa: T.fac[0], fan: T.fac[1], fb: T.bas[0], fbn: T.bas[1], road: T.c_road, hex: T.c_hex, hex_n: T.c_hex_n, grass: T.c_grass, asphalt: T.asphalt, asphalt_n: T.asphalt_n, sidewalk: T.sidewalk, sidewalk_n: T.sidewalk_n}, M = materials(X, T.cprobe, cenv);
  city = new City(scene, P, M, X); city.build(world); city.groundMeshes(scene, [[-9.3, -26, 9.3, 361]]);
  M.kit = kitMaterial(cenv, T.cprobe); M.lens = kitMaterial(cenv, T.cprobe, 'city', true); M.leaf = leafMaterial(T.leaf); M.stone = kitMaterial(cenv, T.cprobe, 'city', false, 1); const kd = kitMaterial(cenv, T.cprobe, 'dyn');
  places = new Places(scene, P, M, world, LL, GL); shared.uLamp.value = lampMap(LL, cl.box, 1.9); glow = new Glow(scene, GL); LANDS.push(...FARLAND); sea = new Sea(scene); harbour = new Harbour(scene, P, M, world, sea);
  const g = (n) => { const o = T.arch.getObjectByName(n), q = (o.isMesh ? o : o.children[0]).geometry; q.setAttribute('_k', q.attributes.color); q.deleteAttribute('color'); q.setAttribute('_i', new THREE.BufferAttribute(new Uint8Array(q.attributes.position.count * 4), 4, true)); const m = new THREE.Mesh(q, M.stone); m.position.set(P.arch.x, .15, -P.arch.y); m.castShadow = m.receiveShadow = true; m.updateMatrix(); m.matrixAutoUpdate = false; scene.add(m); return m; }; city.arch = [g('arch'), g('arch_lo')]; for (const q of [-1, 1]) world.rect(P.arch.x + q * 7 - 3.04, -P.arch.y - 3.94, P.arch.x + q * 7 + 3.04, -P.arch.y + 3.94, 'wall');
  stuff = new Furniture(scene, P, world, { kit: T.kit, leaf: T.leaf }, M, city.inst, P.ground); places.stalls(stuff); city.leaf = M.leaf; blob = blobPool(scene, 260);
  const ped = [0, 1, 2, 3, 4, 5, 6, 7], hi = ped.map((i) => T.peds.getObjectByName('ped' + i)), lo = ped.map((i) => T.peds.getObjectByName(`ped${i}_lo`)), tx = ped.map((i) => T['ped' + i]);
  const dot = (r, g, b) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, 255]), 1, 1); t.needsUpdate = true; return t; }, white = dot(255, 255, 255), lacquer = dot(255, 72, 90), base = { police: 'sedan', ambulance: 'van', bus: '', truck: '', firetruck: '', moto: '' }, SZ = { police: [4.75, 1.5], ambulance: [5.3, 2.3], bus: [10.4, 3.1], truck: [8.4, 3.45], firetruck: [8.4, 2.9] }, mc = {}, lv = {};
  const cm = (k, hurt) => mc[k + (hurt || '')] ||= (() => { const b = base[k] ?? k, l = SZ[k] ? lv[k] ||= livery(k, ...SZ[k]) : null; return carMaterial(b ? T['car_' + b] : white, b ? T[`car_${b}_m`] : lacquer, cenv, T.cprobe, l, hurt); })();
  bike = new Bike(scene, { tex: T, bike: T.bike, hands: T.hands }, world); bike.x = 1.2; bike.z = -1.1; cars = new Cars(scene, { cars: T.cars, far: T.carfar, solo: kd, hands: bike.hands }, P, spec.spec, spec.street, world, cm, kd, blob);

  // two-wheelers at the kerb, boats at the marina, helicopters on their pads, smoke and flying pieces
  { const big = (k, x, y, yaw) => { for (let r = 0; r < 60; r += 1.5) for (let i = 0; i < (r ? 14 : 1); i++) { const X = x + Math.sin(i / 14 * 6.283) * r, Y = y + Math.cos(i / 14 * 6.283) * r, s = Math.sin(yaw), c = Math.cos(yaw), f = [5.4, 3.6, 1.8, 0, -1.8, -3.6, -5.4]; if (Math.abs(P.ground(X, Y)) > .06 || P.nodes.some((n) => Math.abs(n.x - X) < n.a + 9 && Math.abs(n.y - Y) < n.b + 9) || P.edges.some((e) => { if (e.quiet) return false; const a = P.nodes[e.a], b = P.nodes[e.b]; return e.v ? Math.abs(X - a.x) < 4.6 && Y > Math.min(a.y, b.y) && Y < Math.max(a.y, b.y) : Math.abs(Y - a.y) < 4.6 && X > Math.min(a.x, b.x) && X < Math.max(a.x, b.x); }) || f.some((q) => world.hit(X - s * q, -Y - c * q, 1.45, null) || Math.abs(P.ground(X - s * q, Y + c * q)) > .06 || cars.list.some((o) => Math.abs(o.x - X) < 12 && Math.abs(o.z + Y) < 12 && world.gap(o, X - s * q, -Y - c * q, 1.45, {}) < 0))) continue; cars.add(k, X, Y, yaw, k === 'bus' ? [.70, .73, .75] : [[.55, .11, .03], [.03, .10, .26], [.05, .20, .12]][(x * x + y * y | 0) % 3]); return; } };
    for (const [k, x, y, a] of [['bus', -1060, 520, 0], ['bus', -1050, 620, 0], ['bus', 1240, 385, 1.57], ['bus', 1160, 300, 0], ['bus', -128, 690, 0], ['bus', -36, 440, 0], ['bus', 130, 420, 0], ['truck', 1050, -300, 1.57], ['truck', 1060, -345, 1.57], ['truck', 1010, -270, 0], ['truck', 1230, -280, 0], ['truck', 200, 170, 1.57], ['truck', -240, 240, 0], ['truck', 1190, 130, 1.57]]) big(k, x, y, a); }
  { const L = [['moto', 3.55, 3.2, .35, 0], ['scooter', -3.55, 3.6, 2.8, 4]], R = (() => { let s = 77; return () => (s = (s * 16807) % 2147483647) / 2147483647; })(); const free = (x, y) => [[0, 0], [.7, 0], [-.7, 0], [0, .7], [0, -.7]].every(([a, b]) => !world.hit(x + a, -y - b, .5, null)) && !cars.list.some((c) => Math.abs(c.x - x) < 4.6 && Math.abs(-c.z - y) < 4.6 && world.gap(c, x, -y, 1.25, {}) < 0);
    for (const e of P.edges) { if (e.quiet || e.w < 4.9 || R() < .42) continue; const a = P.nodes[e.a], b = P.nodes[e.b], len = Math.hypot(b.x - a.x, b.y - a.y); for (let t = 0; t < 8; t++) { const u = .16 + R() * .68, s = R() < .5 ? -1 : 1, x = a.x + (b.x - a.x) * u + (e.v ? s * (e.w - 1.15) : 0), y = a.y + (b.y - a.y) * u + (e.v ? 0 : s * (e.w - 1.15)); if (len < 40 || !free(x, y)) continue; const n = 1 + (R() * 2.4 | 0); for (let q = 0; q < n; q++) { const x2 = x + (e.v ? 0 : q * 1.25), y2 = y + (e.v ? q * 1.25 : 0); if (!q || free(x2, y2) ) L.push([R() < .55 ? 'moto' : 'scooter', x2, y2, (e.v ? (s > 0 ? -1.15 : 1.15) : (s > 0 ? -.4 : 2.75)) + (R() - .5) * .16, R() * 6 | 0]); } break; } }
    motos = new Motos(scene, cm('moto'), bike.hands, world, L); }
  puffs = new Puffs(scene); bits = new Bits(scene, world, cm('moto'), kd); cars.fx = puffs; cars.bits = bits; rd = bike;
  world.add(bike); bike.ride_(false); cars.glow = glow; me = new Walker(new Hero(scene, T.man_m.getObjectByName('man'), T.man_m.getObjectByName('manhair'), T), world); bike.hero = me.hero; for (const m of motos.list) m.hero = me.hero; craft = new Craft(scene, P, world, kd, M.kit, cars.wheelG.clone(), me.hero); craft.fx = puffs; me.put(0, 0, 0); world.add(me);
  for (const c of cars.list) if (Math.abs(c.x) < 9 && -c.z > -30 && -c.z < 365) world.add(c), c.on = true; crowd = new Crowd(scene, hi, lo, tx, meta.stands, world, map); people = new People(scene, hi, lo, tx, P, world, blob); scene.userData.env = env; scene.userData.cenv = cenv;
}
// ---------- on foot, on the bike, in a car
let sunAt = null, eye = 1; let mode = 'walk', vw = { walk: false, ride: false, drive: false, boat: false, heli: false }, target = null, fly = null; const lk = { x: 0, y: 0 };
const body = () => mode === 'ride' ? rd : mode === 'drive' ? cars.me : mode === 'boat' || mode === 'heli' ? craft.me : me, bikes = () => [bike, ...motos.list.filter((m) => m.in)];
function setMode(m) {
  mode = m; release(); cfg.walk = m === 'walk'; cfg.heli = m === 'heli'; const h = $('hud'); for (const k of ['walk', 'ride', 'drive', 'fly', 'mount', 'boat', 'heli']) h.classList.toggle(k, k === m); lk.x = lk.y = 0; $('bP').textContent = m === 'heli' ? 'Up' : m === 'ride' && rd === bike ? 'Pedal' : 'Gas'; $('bW').textContent = m === 'drive' ? (cars.me?.s.siren ? 'Siren' : 'Horn') : m === 'boat' || m === 'ride' && rd.K?.sc ? 'Horn' : 'Wheelie'; $('bB').textContent = m === 'heli' ? 'Down' : 'Brake'; rvOn = false; button();
}
function button() { const b = $('act'), t = mode === 'walk' ? (target ? (target === bike || target.K ? 'Ride' : target.k === 'boat' ? 'Board' : target.k === 'heli' ? 'Fly' : 'Drive') : '') : mode === 'fly' ? 'Back' : mode === 'mount' ? '' : 'Exit'; if (b.dataset.t !== t) { b.dataset.t = t; b.textContent = t; b.hidden = !t; b.classList.toggle('out', mode !== 'walk'); } }
function act() {
  if (mode === 'mount' || me.seq) return;
  if (mode === 'walk') { if (!target) return; if (target === bike || target.K) { rd = target; if (me.mount(rd)) { target = null; setMode('mount'); } else say('No room beside the bike'); return; } if (target.k) { world.remove(me); craft.enter(target); setMode(target.k); if (target.k === 'heli') { me.mesh.visible = false; say('Hold Up to take off', 3200); } else say('Hold Gas to sail'); target = null; return; } world.remove(me); me.mesh.visible = false; { cars.enter(target); cars.cy = me.cy; setMode('drive'); door(); say('Hold Gas to drive'); } target = null; return; }
  if (mode === 'fly') { fly = null; setMode('walk'); return; }
  const b = body(); if (mode === 'boat' || mode === 'heli') { if (mode === 'heli' && !b.ground) { say('Land first'); return; } if (Math.abs(b.v) > 2.5) { say('Stop first'); return; } const s = craft.door(); if (!s) { say(mode === 'boat' ? 'Get closer to a jetty or the beach' : 'No room to get out here'); return; } const yaw = b.yaw; craft.leave(); quiet(); me.put(s[0], s[1], yaw, s[2]); world.add(me); setMode('walk'); return; }
  if (Math.abs(b.v) > 1.5) { say('Stop first'); return; } if (mode === 'ride') { engine(false); if (!me.dismount(rd)) { say('No room to get off here'); return; } vw.ride0 = vw.ride; setMode('mount'); return; } const s = cars.door();
  if (!s) { say('No room to get out here'); return; } const yaw = b.yaw; cars.leave(); door(); quiet(); me.put(s[0], s[1], yaw, b.y); world.add(me); setMode('walk');
}
const quiet = () => { engine(false); siren(0); rotor(0); };
// a hard crash throws the rider over the bars; the machine falls over, the wheel bends
function thrown() { const b = rd, c = b.crash; b.crash = null; const s = Math.sin(b.yaw), k = Math.cos(b.yaw); let vx = -s * c.v, vz = -k * c.v; const into = vx * c.nx + vz * c.nz; vx -= into * c.nx * 1.22; vz -= into * c.nz * 1.22; vx *= .55; vz *= .55; if (c.s.type === 'car') cars.smash(c.s, b.x - c.nx, b.z - c.nz, -c.nx, -c.nz, Math.min(9, c.into * (b.K ? .5 : .3))); puffs.sparks(b.x - c.nx * .6, b.y + .5, b.z - c.nz * .6, 9, 4); engine(false); b.v = 0; b.ride_(false); b.down = 1; b.idle(); if (b === bike) b.bend((b.bent || 0) + .25 + (c.into - 6) * .16); else if (b.hp < 60) b.off = true; world.add(me); me.fall(b.x + c.nx * .5, b.z + c.nz * .5, b.yaw, vx, vz, 1.6 + Math.min(2, Math.abs(c.v) * .10), b.y, .5); me.cy = b.cy ?? b.yaw; cam.userData.boom = undefined; setMode('mount'); say(b === bike ? 'Ouch! The front wheel is bent' : 'Ouch!'); }
// back on the nearest firm ground
function ashore(x, z) { for (let r = 2; r < 240; r += 2) for (let i = 0; i < 28; i++) { const a = i / 28 * 6.283, X = x + Math.sin(a) * r, Z = z + Math.cos(a) * r, h = world.height(X, Z, 1); if (h > -1.6 && h < 3 && !world.hit(X, Z, .5, { y: h })) return [X, Z, h]; } return [0, 0, 0]; }
let fixT = 0, fixed = null;
function garage(dt, b) {
  const car = mode === 'drive', bad = car ? b.D || b.hp < 100 : mode === 'ride' ? rd.bent || rd.hp < 100 : false, p = bad && Math.abs(b.v) < .7 && P.places.find((q) => q.k === 'garage' && Math.hypot(q.x - b.x, q.y + b.z) < 5.5); if (!p) { fixT = 0; return; } if (!fixT) say('Repairing…', 1600); fixT += dt; if (Math.random() < dt * 14) puffs.sparks(b.x + (Math.random() - .5) * 2, (b.y || 0) + .5, b.z + (Math.random() - .5) * 2, 4, 3); if (fixT < 1.8) return; fixT = 0; if (car) cars.repair(b); else if (rd === bike) bike.bend(0); else motos.repair(rd); fixed = p; say('Good as new!');
}
function jump() { if (mode === 'walk') me.jump(); }
function view() { if (mode !== 'fly' && mode !== 'mount') { vw[mode] = !vw[mode]; cam.userData.boom = undefined; } }
function go(x, y, yaw) { if (mode === 'fly') { fly = null; setMode('walk'); } if (mode === 'mount') { me.seq = null; me.done = 0; rd.ride_(false); if (!world.bodies.includes(me)) world.add(me); setMode('walk'); } if (mode === 'ride' || mode === 'drive' || mode === 'boat' || mode === 'heli') { const b = body(); b.v = 0; if (mode === 'ride') rd.ride_(false); else if (mode === 'drive') cars.leave(); else craft.leave(); quiet(); world.add(me); setMode('walk'); } me.put(x, -y, yaw); for (let i = 0; i < 40 && world.hit(me.x, me.z, .3, me); i++) me.x += .3; bike.x = me.x + Math.cos(yaw) * 1.2 - Math.sin(yaw) * 1.2; bike.z = me.z - Math.sin(yaw) * 1.2 - Math.cos(yaw) * 1.2; bike.yaw = yaw; bike.y = me.y; bike.down = 0; bike.idle(); if (!world.free(bike, bike.shape)) world.solve(bike, bike.shape); bike.idle(); cam.userData.boom = undefined; $('panel').hidden = true; }
const up = (x, y, h, tx, ty, th) => () => { if (mode !== 'walk') { if (mode !== 'fly') go(0, 0, 0); } fly = { p: [x, h, -y], yaw: Math.atan2(x - tx, ty - y), el: Math.atan2(h - th, Math.hypot(tx - x, ty - y)) }; setMode('fly'); $('panel').hidden = true; };
const PLACES = [['Start street', () => go(0, 0, 0)], ['Arch square', () => go(1.8, -112, 0)], ['Wedge building', () => go(-11.5, 418, .02)], ['Glass tower', () => go(-222, 150, .62)], ['Riverside', () => go(-584, 230, 1.2)], ['Lantern Square', () => go(-119.4, 706, -.05)], ['Blue bridge', () => go(520, 535.2, -1.57)], ['Lantern Pier', () => go(67, -560, 3.14)], ['South Beach', () => go(-60, -440, 2.7)], ['Marina', () => go(-430, -440, 3.14)], ['Market', () => go(1190, 172, -.8)], ['Stadium', () => go(1240, 350, 0)], ['Docks', () => go(1040, -290, 2.6)], ['Airport', () => go(-1090, 520, 1.57)], ['Heliport', () => go(-566, 420, 1.2)], ['Boats', () => go(-430, -468, 3.14)], ['City from above', up(-285, -330, 235, -285, 230, 205)], ['Wedge from above', up(30, 440, 60, -18, 590, 40)]];
// hands the light of the hour to the sun lamp, the leaves and the water
function light() { sun.intensity = meta.sun.E * S.sun; sun.color.copy(sky.sunK); city.leaf.uniforms.uSunC.value.copy(sun.color).multiplyScalar(sun.intensity); sea.u.uSunC.value.copy(city.leaf.uniforms.uSunC.value); shared.uFogK.value = S.haze * sky.fogK; for (const m of glassy) m.uniforms.k.value = shared.uEnvK.value; for (const m of leafy) m.color.copy(shared.uAmbK.value).lerp(LC.setRGB(1, .62, .30), .30 * shared.uNight.value); }
const glassy = [], leafy = [], LC = new THREE.Color();
function apply() { post.fin.uniforms.bloom.value = S.bloom; shared.uFill.value = S.fill; shared.uWet.value = S.wet; light();  sun.castShadow = S.shadows; if (sun.shadow.mapSize.x !== S.shadowSize) { sun.shadow.mapSize.setScalar(S.shadowSize); sun.shadow.map?.dispose(); sun.shadow.map = null; } bike.unit = cars.unit = S.unit; bike.assist = cars.assist = S.assist; for (const m of motos.list) m.assist = S.assist; cfg.sens = S.swipe;  $('fps').hidden = !S.showFps; if (renderer.domElement.width !== Math.round(W * S.scale)) resize(); }

const lods = []; let lodK = 1;
function lod() { const y = -cam.position.z; for (const l of lods) { const d = Math.max(l.z0 - y, y - l.z1, 0), far = d > 30 * lodK; l.o.visible = l.k === 'hi' ? !far : l.k === 'lo' ? far : d < (l.lf ? 220 : Math.min(+l.k, 100) * .7) * lodK * (fly ? 5 : 1); } }
let LP = [1e6, 0], time = 0, running = false, msgT;
function say(t, ms = 2200) { $('msg').textContent = t; $('msg').classList.add('on'); clearTimeout(msgT); msgT = setTimeout(() => $('msg').classList.remove('on'), ms); }
const LV = new THREE.Vector3(), CV = new THREE.Vector3(), CP = new THREE.Vector3(); let wxT = 120;
// clock, weather, sky, water
function ambience(dt) {
  if (Math.abs(S.hour - sky.hour) > .06 && S.hour !== sky.shown) sky.set(S.hour); if (S.weather !== sky.kind) sky.weather(S.weather); if (S.cycle && S.autoWeather && (wxT -= dt) < 0) { const r = Math.random(); wxT = 150 + Math.random() * 200; S.weather = r < .5 ? 'clear' : r < .72 ? 'cloudy' : r < .86 ? 'rain' : r < .94 ? 'fog' : 'snow'; sky.weather(S.weather); }
  CV.copy(cam.position).sub(CP).divideScalar(Math.max(dt, .001)); if (CV.length() > 90) CV.set(0, 0, 0); CP.copy(cam.position); sky.lite = S.lite; sky.update(dt, cam, CV, S.cycle ? 1 / 60 : 0); S.hour = sky.shown = Math.round(sky.hour * 100) / 100; if (sky.dirty) { sky.dirty = false; light(); } sea.update(cam);
}
function step(dt) {
  time += dt; shared.uTime.value = time; const L = S.lite, k = (L ? .6 : 1) * lodK, b = body(); blob.begin(); rd.camdt = dt; { const s = 1 - .22 * shared.uRain.value - .5 * shared.uSnow.value; cars.slick = bike.slick = s; for (const m of motos.list) m.slick = s; }
  if (mode === 'fly') { fly.yaw -= look.x * .8; fly.el = Math.max(-.3, Math.min(1.4, fly.el + look.y * .8)); look.x = look.y = 0; cam.position.fromArray(fly.p); cam.rotation.set(-fly.el, fly.yaw, 0, 'YXZ'); cam.fov = S.fov - 6; }
  else if (mode === 'walk' || mode === 'mount') {
    me.update(dt, look); if (me.done === 'on') { me.done = 0; world.remove(me); rd.down = 0; rd.ride_(true); rd.prop(1); rd.ox = undefined; rd.cy = me.cy; setMode('ride'); say(rd === bike ? 'Hold Pedal to ride' : 'Hold Gas to ride'); } else if (me.done === 'off') { me.done = 0; rd.ride_(false); } else if (mode === 'mount' && !me.seq) { if (me.failed) say('Something is in the way'); me.failed = 0; if (!world.bodies.includes(me)) world.add(me); setMode('walk'); }
    me.camera(cam, vw.walk && mode === 'walk', S);
  }
  else { if (look.on) { lk.x = Math.max(-2.6, Math.min(2.6, lk.x - look.x)); lk.y = Math.max(-.7, Math.min(.6, lk.y - look.y)); } else { const q = Math.exp(-dt * 3.5); lk.x *= q; lk.y *= q; } look.x = look.y = 0; if (mode === 'ride') { rd.update(dt); if (rd.crash) { thrown(); me.camera(cam, false, S); } else if (vw.ride) rd.camera(cam, S, lk); else rd.behind(cam, lk, dt, S); } else if (mode === 'drive') { cars.drive(dt); cars.camera(cam, vw.drive, lk, dt, S.fov); if (cars.me.y < -5.2 && cars.me.wet) { const c = cars.me, s = ashore(c.x, c.z); cars.leave(); quiet(); cars.dumped = cars.dumped.filter((o) => o !== c); cars.drop(c); me.put(s[0], s[1], c.yaw, s[2]); world.add(me); setMode('walk'); me.camera(cam, false, S); say('The car is gone. You swam to the shore', 3600); } } }
  craft.update(dt, cam, harbour); if (mode === 'boat' || mode === 'heli') craft.camera(cam, vw[mode], lk, dt, S.fov);
  if (cam.fov !== cam.userData.f) { cam.userData.f = cam.fov; cam.updateProjectionMatrix(); } cam.updateMatrixWorld(); ambience(dt); glow.begin(); 
  crowd.update(dt, b, cam); { const q = body(); motos.tick(q.x, q.z, dt, puffs, cam); cars.bikes = bikes(); garage(dt, q); } cars.tick(dt, mode === 'fly' || mode === 'boat' || mode === 'heli' && b.y > 3 ? null : body(), cam, L ? Math.min(6, S.cars) : S.cars, time); cars.draw(cam, vw.drive && mode === 'drive', k, fly ? 2.5 : k); motos.draw(cam, glow); bits.update(dt, cam); people.update(dt, mode === 'fly' ? { x: 1e6, z: 0, yaw: 0, v: 0 } : b, cam, L ? 50 : 95, L ? S.people * .5 : S.people); harbour.update(dt, cam, b, sky, glow, time); if (sky.night > .15) for (const o of craft.list) if (o.k === 'heli' && o.rpm > .1) { const s = Math.sin(o.yaw), c = Math.cos(o.yaw), on = time % 1 < .12; glow.put(o.x + c * .9, o.y + 1.4, o.z - s * .9, .1, 2, .3, .5); glow.put(o.x - c * .9, o.y + 1.4, o.z + s * .9, 2, .1, .06, .5); if (on) glow.put(o.x + s * 5.7, o.y + 3.1, o.z + c * 5.7, 4, .3, .2, 1.4); } puffs.update(dt, H * S.scale, cam.fov); blob.end(); glow.end(H * S.scale, cam.fov); stuff.update(cam, k, !!fly); lod();
  if (mode === 'walk') { const near = (o) => Math.abs((o.y || 0) - me.y) < 2, d = Math.hypot(bike.x - me.x, bike.z - me.z), m = motos.reach(me.x, me.z), dm = m && near(m) ? Math.hypot(m.x - me.x, m.z - me.z) : 9; target = d < 1.9 && near(bike) && d <= dm ? bike : dm < 9 ? m : craft.reach(me.x, me.z, me.y) || cars.reach(me.x, me.z); button(); }
  const y = -cam.position.z, jump_ = Math.hypot(cam.position.x - LP[0], y - LP[1]) > 60; LP = [cam.position.x, y]; city.lod(cam.position.x, y, jump_); places.update(dt, cam, sky.night); const near = Math.hypot(cam.position.x - P.arch.x, y - P.arch.y) < 110 * k; city.arch[0].visible = near; city.arch[1].visible = !near; T.world.visible = Math.abs(cam.position.x) < 60 ? y > -330 && y < 640 : !!fly || Math.abs(cam.position.x) < 420;
  // live shadows in a box in front of the player; finer when close up on the bike
  const h = mode === 'ride' && vw.ride ? 9 : mode === 'drive' || mode === 'boat' || mode === 'heli' ? (cars.me?.m > 6 ? 22 : 17) : 13, sc = sun.shadow.camera; if (sc.right !== h) { sc.left = sc.bottom = -h; sc.right = sc.top = h; sc.updateProjectionMatrix(); } const f = h - 4, yw = cam.rotation.y, c = LV.set((fly ? cam.position.x : b.x) - Math.sin(yw) * f, fly ? 0 : Math.round((b.y || 0) * 2) / 2, (fly ? cam.position.z : b.z) - Math.cos(yw) * f), tx = h * 2 / S.shadowSize; c.x = Math.round(c.x / tx) * tx; c.z = Math.round(c.z / tx) * tx; sun.target.position.copy(c); sun.position.copy(c).addScaledVector(sun.userData.d, 45); sun.target.updateMatrixWorld();
  let pi = 0; meta.probes.forEach((p, i) => { if (Math.abs(p.y - y) < Math.abs(meta.probes[pi].y - y)) pi = i; }); const e = Math.abs(b.x) < 12 && -b.z > -30 && -b.z < 365 ? scene.userData.env[pi] : scene.userData.cenv; if (scene.environment !== e) scene.environment = e;
  // the eye gets used to shade and to open sunny places
  { const fx = cam.position.x - Math.sin(yw) * 9, fy = y + Math.cos(yw) * 9, [h1, op] = sunAt(fx, fy), old = Math.abs(cam.position.x) < 12 && y > -26 && y < 364, want = fly ? .80 : old ? 1 : (h1 > cam.position.y ? 1.42 : .90) * (1.30 - .42 * op), wn = want + (1 - want) * sky.night; eye += (wn - eye) * (time < 1 ? 1 : 1 - Math.exp(-dt * 1.2)); post.fin.uniforms.expo.value = S.exposure * meta.exposure * eye * sky.expo; }
  post.fin.uniforms.time.value = time; post.fin.uniforms.speed.value = mode === 'fly' ? 0 : Math.max(0, mode === 'drive' ? (cars.me.v - 14) / 30 : (b.v - 3) / (rd === bike ? 6 : 36) * (mode === 'ride' ? 1 : 0));
  if (map2 && $('map').offsetParent !== null) { const dots = []; if (mode !== 'ride' || rd !== bike) dots.push([bike.x, bike.z, '#ffb04f', 3.2]); for (const o of craft.list) if (o !== craft.me) dots.push([o.x, o.z, '#7fe0ff', 3]); for (const c of cars.traffic) if (c) dots.push([c.x, c.z, '#ffffffb0', 1.7]); map2.draw(fly ? cam.position.x : b.x, fly ? cam.position.z : b.z, yw, dots, mode === 'heli' ? 420 : mode === 'drive' || mode === 'boat' || mode === 'ride' && rd !== bike ? 190 : fly ? 700 : 120); }
}
function draw() { renderer.info.reset(); post.render(scene, cam); stats.tris = renderer.info.render.triangles; stats.calls = renderer.info.render.calls; }
let rvOn = false, hn = 0, last = 0, acc = 0, cnt = 0, wl = 0, slow = 0;
function sounds(dt) {
  const b = body(); tickAudio(mode === 'walk' || mode === 'fly' || mode === 'mount' ? 0 : Math.abs(b.v) * (mode === 'ride' && rd === bike ? 1 : .35), mode !== 'ride' || rd !== bike || keys.pedal, dt); if (mode === 'walk' || mode === 'mount') { if (me.air === null) steps(me.ph); if (me.landed) { me.landed = false; thud(.16); } } if (mode === 'drive') { const c = cars.me; engine(c.hp > 0 && !c.wet, c.rpm, keys.pedal, c.m > 2.2); if (keys.wheelie && !hn) { if (c.s.siren) c.siren = !c.siren; else horn(); } hn = keys.wheelie; siren(c.siren ? .035 : 0); if (c.hp <= 0 && !c.told) { c.told = 1; say('The engine is dead. Take another car, or walk', 3600); } }
  else if (mode === 'ride' && rd !== bike) { engine(true, rd.rpm * (rd.K.sc ? 1.1 : 1.35), keys.pedal, 0); if (keys.wheelie && !hn && rd.K.sc) horn(); hn = keys.wheelie; } else if (mode === 'boat') { engine(true, craft.me.rpm, keys.pedal, 1); if (keys.wheelie && !hn) horn(); hn = keys.wheelie; } else if (mode === 'heli') rotor(craft.me.rpm);
  if (cars.bang) { thud(cars.bang); cars.bang = 0; } if (craft.bang) { thud(craft.bang); craft.bang = 0; } if (cars.crash) { glass(); cars.crash = 0; } if (cars.splash) { splash(); cars.splash = null; } if (craft.limit) { say('Open sea ahead. Turn back to the city'); craft.limit = false; }
  if (cars.beep) { horn(); cars.beep = null; }
  if (rd.thud) { thud(rd.thud, rd.last?.kind); if (rd.last?.kind === 'person') say('Careful!', 1200); rd.thud = 0; } if (rd.land) { thud(rd.land * .5); rd.land = 0; } const rv = mode !== 'walk' && mode !== 'mount' && mode !== 'heli' && (b?.rev || b?.v < -.05); if (rv !== rvOn) { rvOn = rv; $('bB').textContent = rv ? 'Reverse' : 'Brake'; }
}
function frame(t) {
  if (!running) return; requestAnimationFrame(frame); const raw = (t - last) / 1000; last = t; const dt = Math.min(.05, Math.max(.001, raw)); step(dt); draw(); sounds(dt);
  if (rd.wheelieTime > 1 && wl < 1) { wl = 1; say('Wheelie!'); } if (rd.wheelieTime > 4 && wl < 2) { wl = 2; say('Great balance!'); } if (!rd.wheelieTime) { if (wl && rd.bestWheelie > 1) say(`Wheelie ${rd.bestWheelie.toFixed(1)} s`); wl = 0; rd.bestWheelie = 0; }
  if (raw < .5) { acc += raw; cnt++; } if (cnt >= 45) { stats.fps = cnt / acc; if (S.showFps) $('fps').textContent = `${Math.round(stats.fps)} fps`; if (S.auto) { const mx = Math.min(devicePixelRatio || 1, 1.75); let s = S.scale; if (stats.fps < 36) s *= .88; else if (stats.fps > 54 && s < mx) s *= 1.05; s = Math.min(mx, Math.max(.6, s)); if (Math.abs(s - S.scale) > .02) { S.scale = s; resize(); } if (stats.fps < 31 && s < .8) { if (lodK > .5) lodK = Math.max(.5, lodK - .15); else if (post.main.samples > 2) post.smooth(2); else if (!S.lite && ++slow > 2) { S.lite = true; S.people = Math.min(S.people, .6); say('Lighter city is on, for a smoother game'); } } else { slow = 0; if (stats.fps > 57 && s >= mx - .02 && lodK < 1) lodK = Math.min(1, lodK + .05); } } acc = cnt = 0; }
}
function begin() { $('start').hidden = true; $('hud').hidden = false; running = true; last = performance.now(); if (!DEV) { requestAnimationFrame(frame); say('Walk with the left stick, swipe right to look', 4200); } }
const goFull = async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else { await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape'); } } catch { /* the page still works without it */ } };
$('go').addEventListener('click', () => { startAudio(); goFull(); begin(); bell(); });
$('act').addEventListener('click', act); $('jump').addEventListener('pointerdown', (e) => { e.preventDefault(); jump(); }); $('view').addEventListener('click', view); $('full').addEventListener('click', goFull); $('cog').addEventListener('click', () => { $('panel').hidden = !$('panel').hidden; });
document.addEventListener('visibilitychange', () => { mute(document.hidden); last = performance.now(); });
addEventListener('resize', layout); layout();
window.game = { places: PLACES, go, act, view, jump, vw, setMode, stick, look, T, get mode() { return mode; }, get fly() { return fly; }, set fly(v) { fly = v; }, get me() { return me; }, get cars() { return cars; }, get people() { return people; }, get city() { return city; }, get stuff() { return stuff; }, get target() { return target; }, get P() { return P; }, S, stats, apply, keys, get bike() { return bike; }, get rd() { return rd; }, get motos() { return motos; }, get craft() { return craft; }, get puffs() { return puffs; }, get bits() { return bits; }, get sky() { return sky; }, get sea() { return sea; }, get harbour() { return harbour; }, get placesObj() { return places; }, shared, get crowd() { return crowd; }, get world() { return world; }, cam: () => cam, scene: () => scene, get renderer() { return renderer; }, step, advance(sec, fps = 30) { for (let i = 0; i < sec * fps; i++) step(1 / fps); draw(); }, draw, resize, setSize(w, h, k) { S.scale = k; layout(); } };
init().catch((e) => { console.error(e); $('err').textContent = 'Could not load: ' + e.message + '. Check your internet and open the page again.'; });
