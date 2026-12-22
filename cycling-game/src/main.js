import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { shared, bake, extras, COAT } from './materials.js';
import { Post } from './post.js';
import { Crowd } from './peds.js';
import { Bike } from './bike.js';
import { buildLevel } from './level.js';
import { initInput, keys } from './input.js';
import { startAudio, tickAudio, bell, mute, thud } from './audio.js';
import { makePanel } from './panel.js';
const $ = (i) => document.getElementById(i), Q = new URLSearchParams(location.search), DEV = Q.has('dev');
const S = { exposure: 1.55, sun: 2.05, fill: 1.0, bloom: .30, wet: .45, haze: .0011, shadows: true, shadowSize: 1024, fov: 56, height: 1.57, back: .40, tilt: -.17, bob: 1, unit: 'mph', assist: true, showFps: false, auto: true, scale: 1.25 };
const stats = { fps: 60, tris: 0, calls: 0 };
const A = new URL('../assets/', import.meta.url).href;

// ---------- stage: works held upright too, by turning the page 90 degrees
let W = 1, H = 1; const stage = $('stage');
function layout() { const t = innerHeight > innerWidth; stage.classList.toggle('turned', t); W = t ? innerHeight : innerWidth; H = t ? innerWidth : innerHeight; resize(); }

const canvas = $('c'); let world, renderer, post, scene, cam, sun, bike, crowd, sky, meta; const T = {};
function resize() { if (!renderer) return; const k = S.scale; renderer.setSize(Math.round(W * k), Math.round(H * k), false); post.size(Math.round(W * k), Math.round(H * k)); cam.aspect = W / H; cam.fov = S.fov; cam.updateProjectionMatrix(); }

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
  post = new Post(renderer); scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(S.fov, 2, .05, 1500);
  S.scale = Math.min(Q.has('scale') ? +Q.get('scale') : 1.4, devicePixelRatio || 1); layout();
  const mt = meta.mats; const jobs = []; const want = (k, p) => jobs.push(p.then((v) => { T[k] = v; }));
  for (const k in meta.textures) { const o = meta.textures[k]; want(k, tex(o.f, o)); }
  want('amb', tex(meta.lm.amb, { repeat: false, aniso: 4, mip: false })); want('sunm', tex(meta.lm.sun, { repeat: false, aniso: 4, mip: false, red: true })); want('grid', tex(meta.grid.f, { repeat: false, mip: false, aniso: 1 }));
  want('noise', tex('noise.webp', { mip: true })); want('sky', tex('sky.webp', { repeat: true, aniso: 4 }));
  meta.probes.forEach((p, i) => want('probe' + i, hdr(p.f, meta.probeRange))); for (let i = 0; i < 8; i++) want('ped' + i, tex(`ped${i}.webp`, { srgb: true, flip: false, repeat: false, aniso: 4 }));
  for (const k of ['world', 'peds', 'bike', 'hands']) want(k, model(k + '.gltf.json')); await Promise.all(jobs);
  $('golab').textContent = 'Getting ready…'; await new Promise((r) => setTimeout(r, 30));

  shared.uAmbTex.value = T.amb; shared.uSunTex.value = T.sunm; shared.uGrid.value = T.grid; shared.uNoise.value = T.noise; shared.uAmbR.value = meta.lm.range; shared.uGridR.value = meta.grid.range; shared.uGridBox.value.fromArray(meta.grid.box);
  const sd = new THREE.Vector3(meta.sun.dir[0], meta.sun.dir[2], -meta.sun.dir[1]); shared.uSunDir.value.copy(sd); shared.uFogCol.value.fromArray(meta.fog); shared.uFogSun.value.fromArray(meta.fogSun);
  const pm = new THREE.PMREMGenerator(renderer); const env = meta.probes.map((_, i) => pm.fromEquirectangular(T['probe' + i]).texture); pm.dispose();
  scene.environment = env[0];
  // sky dome
  sky = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, toneMapped: false, uniforms: { t: { value: T.sky }, r: { value: meta.sky.range }, v: { value: new THREE.Vector2(...meta.sky.v) }, h: shared.uFogCol, k: { value: 1 } }, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 d; uniform sampler2D t; uniform float r,k; uniform vec2 v; uniform vec3 h; void main(){ vec3 n=normalize(d); float u=atan(n.x,-n.z)/6.2831853+.5; float e=asin(clamp(n.y,-1.,1.))/3.14159265+.5; vec2 q=vec2(u,(e-v.x)/(v.y-v.x)); vec3 c=textureGrad(t,q,dFdx(vec2(n.x,q.y))*.16,dFdy(vec2(n.x,q.y))*.16).rgb; c=c*c*r; float sl=dot(c,vec3(.2126,.7152,.0722)); c=max(mix(vec3(sl),c,1.38),0.)*.86; c=mix(c,h,smoothstep(.09,-.01,n.y)*.6); gl_FragColor=vec4(c*k,1.); }` })); sky.renderOrder = -1; sky.frustumCulled = false; scene.add(sky);
  sun = new THREE.DirectionalLight(new THREE.Color(...meta.sun.col), meta.sun.E); sun.castShadow = true; sun.shadow.mapSize.setScalar(S.shadowSize); const sc = sun.shadow.camera; sc.left = -7; sc.right = 7; sc.top = 7; sc.bottom = -7; sc.near = 1; sc.far = 60; sun.shadow.bias = -.0006; sun.shadow.normalBias = .035; sun.shadow.radius = 2; scene.add(sun, sun.target); sun.userData.d = sd;

  // ---------- world materials
  const mats = {}; const std = (n) => { const c = mt[n] || {}; const o = { roughness: c.rough ?? 1, metalness: c.metal ?? 0, envMapIntensity: c.env ?? 1 }; if (T[n]) o.map = T[n]; if (T[n + '_n']) { o.normalMap = T[n + '_n']; o.normalScale = new THREE.Vector2(c.ns ?? 1, c.ns ?? 1); } if (T[n + '_r']) o.roughnessMap = T[n + '_r']; if (c.color) o.color = new THREE.Color(...c.color); return o; };
  const get = (name, mode, pi) => {
    const key = name + mode + pi; if (mats[key]) return mats[key]; const n = name; let m;
    if (n === 'glass') m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { e: { value: T['probe' + pi] }, k: { value: 1 } }, vertexShader: 'varying vec3 w,n; void main(){ vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; n=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*p; }', fragmentShader: `varying vec3 w,n; uniform sampler2D e; void main(){ vec3 v=normalize(w-cameraPosition); vec3 N=normalize(n); if(dot(v,N)>0.) N=-N; N=normalize(N+vec3(0.,sin(w.y*2.3+w.z*1.1)*.004,sin(w.z*3.+w.x)*.004)); float f=.055+.945*pow(1.-clamp(dot(-v,N),0.,1.),5.); vec3 r=reflect(v,N); vec2 u=vec2(atan(r.x,-r.z)/6.2831853+.5, asin(clamp(r.y,-1.,1.))/3.14159265+.5); vec3 c=textureLod(e,u,0.).rgb; gl_FragColor=vec4(c*f*1.15, min(1.,f+.10)); }` });
    else if (n === 'glow') m = new THREE.ShaderMaterial({ toneMapped: false, vertexShader: 'attribute vec4 _tint; varying vec3 c; void main(){ c=_tint.rgb*3.2; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 c; void main(){ gl_FragColor=vec4(c,1.); }' });
    else if (n === 'leaf') m = new THREE.MeshBasicMaterial({ map: T.leaf, alphaTest: .42, side: THREE.DoubleSide, toneMapped: false });
    else if (n === 'shop' || n === 'bulb') { const c = mt[n]; m = bake(new THREE.MeshStandardMaterial({ ...std(n), emissive: 0xffffff, emissiveIntensity: c.emit, emissiveMap: T[n] || null }), mode, { key: n, occ: '0.' }); if (n === 'bulb') m.emissive.set(1, .74, .42); }
    else if (n === 'win') m = bake(new THREE.MeshStandardMaterial({ ...std(n), roughness: .06, emissive: 0xffffff, emissiveIntensity: .35, emissiveMap: T.win, envMapIntensity: .3 }), mode, { key: 'win', occ: '1.', uniforms: { uProbe: { value: T['probe' + pi] } }, pars: 'uniform sampler2D uProbe;', post: COAT('1.15', '.10'), normal: 'normal = normalize(normal + .010*vec3(sin(vWp.y*3.1+vWp.z*2.7), sin(vWp.y*2.3-vWp.z*1.9), 0.));' });
    else if (n.startsWith('car_')) m = bake(new THREE.MeshStandardMaterial({ map: T[n], roughnessMap: T[n + '_m'], metalnessMap: T[n + '_m'], roughness: 1, metalness: .35, envMapIntensity: .55 }), mode, { key: 'car', uniforms: { uProbe: { value: T['probe' + pi] } }, pars: 'uniform sampler2D uProbe;', post: COAT('(.25 + .75*clamp(dot(bakedAmb, vec3(.33))*4., 0., 1.)) * (1.-smoothstep(.45,.75,roughnessFactor))', '.05'), tint: false, occ: 'clamp(dot(bakedAmb, vec3(.33))*3.2 + .25, 0., 1.)', rough: 'diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vTint, texelRoughness.r);' });
    else if (n === 'zebra') m = bake(new THREE.MeshStandardMaterial({ ...std(n), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), mode, { key: 'z' });
    else if (n === 'carmetal' || n === 'cardark') m = bake(new THREE.MeshStandardMaterial({ ...std(n), envMapIntensity: 1.2, side: mt[n]?.two ? THREE.DoubleSide : THREE.FrontSide }), mode, { key: 'cp', occ: 'clamp(dot(bakedAmb, vec3(.33))*3. + .15, 0., 1.)' });
    else { const x = /cobble/.test(n) ? extras.cobble : /sidewalk|asphalt/.test(n) ? extras.ground : /brick|stone|plaster/.test(n) ? extras.wall : /paint|metal|fabric/.test(n) ? extras.paint : {}; m = bake(new THREE.MeshStandardMaterial({ ...std(n), alphaTest: mt[n]?.cut || 0, side: mt[n]?.two ? THREE.DoubleSide : THREE.FrontSide }), mode, x); }
    if (m.isMeshStandardMaterial) m.envMap = env[pi]; return (mats[key] = m);
  };
  for (const k of ['', '_n', '_r']) T['propleaf' + k] = T['prop' + k];
  T.world.updateMatrixWorld(true); const ms = []; lods.length = 0; T.world.traverse((o) => o.isMesh && ms.push(o));
  for (const o of ms) {
    const [mode, mat] = o.material.name.split('|'); const bx = new THREE.Box3().setFromObject(o), cz = -(bx.min.z + bx.max.z) / 2; const nm = (/~/.test(o.name) ? o.name : o.parent.name).split('~')[1]?.match(/^(hi|lo|\d+)/)?.[0]; if (nm) lods.push({ o, k: nm, z0: -bx.max.z, z1: -bx.min.z }); let pi = 0; meta.probes.forEach((p, i) => { if (Math.abs(p.y - cz) < Math.abs(meta.probes[pi].y - cz)) pi = i; });
    o.material = get(mat, mode, pi); o.receiveShadow = mode === 'lm' && /cobble|sidewalk|asphalt/.test(mat); o.castShadow = false; o.matrixAutoUpdate = false; if (mat === 'glass') o.renderOrder = 5;
    if (mat === 'leaf') { const g = o.geometry; if (g.attributes._light) { const m = o.material; m.onBeforeCompile ||= null; if (!m.userData.ok) { m.userData.ok = 1; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, shared); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 _light; varying vec3 vL; uniform float uTime,uAmbR;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvL=_light.rgb*_light.rgb*uAmbR*2.*1.25+.05; transformed += .035*_light.a*vec3(sin(uTime*1.7+position.z*.9+position.y), .5*sin(uTime*2.3+position.x*2.), cos(uTime*1.3+position.y*1.7));'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vL;').replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb*=vL;'); }; m.needsUpdate = true; } } }
  }
  scene.add(T.world); scene.add(fallenLeaves());
  // the block that closes the far view also closes the view behind the start
  for (const o of ms) { const b = new THREE.Box3().setFromObject(o); if (b.max.z > -335 || b.min.z < -391) continue; const c = o.clone(); c.matrix.copy(o.matrixWorld); c.matrix.elements[14] += 410; c.matrixAutoUpdate = false; c.matrixWorldNeedsUpdate = true; scene.add(c); const l = lods.find((q) => q.o === o); if (l) lods.push({ o: c, k: l.k, z0: l.z0 - 410, z1: l.z1 - 410 }); }
  const A2 = { tex: T, bike: T.bike, hands: T.hands, peds: [0, 1, 2, 3, 4, 5, 6, 7].map((i) => T.peds.getObjectByName('ped' + i)), pedLo: [0, 1, 2, 3, 4, 5, 6, 7].map((i) => T.peds.getObjectByName(`ped${i}_lo`)) };
  world = buildLevel(scene, map, meta.colliders); bike = new Bike(scene, A2, world); world.add(bike); crowd = new Crowd(scene, A2.peds, A2.pedLo, A2.peds.map((_, i) => T['ped' + i]), meta.stands, world, map); scene.userData.env = env;
  apply(); initInput(); makePanel($('panel'), S, apply, stats); $('panel').hidden = true;
  if (Q.has('z')) bike.z = -Q.get('z'); if (Q.has('x')) bike.x = +Q.get('x'); if (Q.has('v')) bike.v = +Q.get('v'); if (Q.has('yaw')) bike.yaw = +Q.get('yaw'); if (Q.has('w')) { bike.w = +Q.get('w'); }
  step(.016); renderer.compile(scene, cam); draw();
  $('go').disabled = false; $('golab').textContent = 'Start riding'; if (DEV) begin();
}
function apply() { post.fin.uniforms.bloom.value = S.bloom; shared.uFill.value = S.fill; shared.uWet.value = S.wet; shared.uFogK.value = S.haze; sun.intensity = meta.sun.E * S.sun; post.fin.uniforms.expo.value = S.exposure * meta.exposure; sun.castShadow = S.shadows; if (sun.shadow.mapSize.x !== S.shadowSize) { sun.shadow.mapSize.setScalar(S.shadowSize); sun.shadow.map?.dispose(); sun.shadow.map = null; } bike.unit = S.unit; bike.assist = S.assist; $('fps').hidden = !S.showFps; if (cam.fov !== S.fov || renderer.domElement.width !== Math.round(W * S.scale)) resize(); }

const lods = []; let lodK = 1;
function lod() { const y = -cam.position.z; for (const l of lods) { const d = Math.max(l.z0 - y, y - l.z1, 0), far = d > 30 * lodK; l.o.visible = l.k === 'hi' ? !far : l.k === 'lo' ? far : d < +l.k * lodK; } }
let time = 0, running = false, msgT;
function say(t, ms = 2200) { $('msg').textContent = t; $('msg').classList.add('on'); clearTimeout(msgT); msgT = setTimeout(() => $('msg').classList.remove('on'), ms); }
function step(dt) {
  time += dt; shared.uTime.value = time; bike.camdt = dt; crowd.update(dt, bike, cam); bike.update(dt); bike.camera(cam, S); sky.position.copy(cam.position); cam.updateMatrixWorld(); lod();
  const c = new THREE.Vector3(bike.x - Math.sin(bike.yaw) * 3 + .8, 0, bike.z - Math.cos(bike.yaw) * 3), tx = 14 / S.shadowSize; c.x = Math.round(c.x / tx) * tx; c.z = Math.round(c.z / tx) * tx; sun.target.position.copy(c); sun.position.copy(c).addScaledVector(sun.userData.d, 30);
  let pi = 0; meta.probes.forEach((p, i) => { if (Math.abs(p.y + bike.z) < Math.abs(meta.probes[pi].y + bike.z)) pi = i; }); if (scene.environment !== scene.userData.env[pi]) scene.environment = scene.userData.env[pi];
  post.fin.uniforms.time.value = time; post.fin.uniforms.speed.value = Math.max(0, (bike.v - 3) / 6);
}
function draw() { renderer.info.reset(); post.render(scene, cam); stats.tris = renderer.info.render.triangles; stats.calls = renderer.info.render.calls; }
let rvOn = false, last = 0, acc = 0, cnt = 0, wl = 0;
function frame(t) {
  if (!running) return; requestAnimationFrame(frame); const raw = (t - last) / 1000; last = t; const dt = Math.min(.05, Math.max(.001, raw)); step(dt); draw(); tickAudio(Math.abs(bike.v), keys.pedal, dt); if (bike.thud) { thud(bike.thud, bike.last?.kind); if (bike.last?.kind === 'person') say('Careful!', 1200); else if (bike.last?.kind === 'barrier') say('Road closed here. Turn around', 1800); bike.thud = 0; } if (bike.land) { thud(bike.land * .5); bike.land = 0; } const rv = bike.rev || bike.v < -.05; if (rv !== rvOn) { rvOn = rv; $('bB').textContent = rv ? 'Reverse' : 'Brake'; }
  if (bike.wheelieTime > 1 && wl < 1) { wl = 1; say('Wheelie!'); } if (bike.wheelieTime > 4 && wl < 2) { wl = 2; say('Great balance!'); } if (!bike.wheelieTime) { if (wl && bike.bestWheelie > 1) say(`Wheelie ${bike.bestWheelie.toFixed(1)} s`); wl = 0; bike.bestWheelie = 0; }
  if (raw < .5) { acc += raw; cnt++; } if (cnt >= 45) { stats.fps = cnt / acc; if (S.showFps) $('fps').textContent = `${Math.round(stats.fps)} fps`; if (S.auto) { const mx = Math.min(devicePixelRatio || 1, 1.75); let s = S.scale; if (stats.fps < 36) s *= .88; else if (stats.fps > 54 && s < mx) s *= 1.05; s = Math.min(mx, Math.max(.6, s)); if (Math.abs(s - S.scale) > .02) { S.scale = s; resize(); } if (stats.fps < 31 && s < .8) lodK = Math.max(.5, lodK - .15); } acc = cnt = 0; }
}
function begin() { $('start').hidden = true; $('hud').hidden = false; running = true; last = performance.now(); if (!DEV) { requestAnimationFrame(frame); say('Hold Pedal to ride', 2600); } }
const goFull = async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else { await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape'); } } catch { /* the page still works without it */ } };
$('go').addEventListener('click', () => { startAudio(); goFull(); begin(); bell(); });
$('full').addEventListener('click', goFull); $('cog').addEventListener('click', () => { $('panel').hidden = !$('panel').hidden; });
document.addEventListener('visibilitychange', () => { mute(document.hidden); last = performance.now(); });
addEventListener('resize', layout); layout();
window.game = { S, stats, apply, keys, get bike() { return bike; }, get crowd() { return crowd; }, get world() { return world; }, cam: () => cam, scene: () => scene, step, advance(sec, fps = 30) { for (let i = 0; i < sec * fps; i++) step(1 / fps); draw(); }, draw, resize, setSize(w, h, k) { S.scale = k; layout(); } };
init().catch((e) => { console.error(e); $('err').textContent = 'Could not load: ' + e.message + '. Check your internet and open the page again.'; });
