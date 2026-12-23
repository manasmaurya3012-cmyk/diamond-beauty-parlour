// The helicopter as it is seen: model from tools/heli.py, glass, rotors that turn into a blur, wheels that fold away, lamps, screens in the cockpit.
// How it flies and what it touches is in craft.js.
import * as THREE from 'three';
import { bake, shared, COAT } from './materials.js';
import { carMaterial } from './pools.js';
import { ease } from './physics.js';
const TAU = Math.PI * 2, V = new THREE.Vector3(), D = new THREE.Vector3(), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), PARTS = ['body', 'pit', 'glass', 'lo', 'fan', 'rotor', 'blades', 'gearN', 'gearL', 'gearR', 'lamp', 'screen', 'pilot'];
// blades that move during the time a picture is taken: each spot shows how long a blade was over it. n blades, half as wide as h, from r0 to R
const blurred = (n, R, r0, h, tip, k) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { a: { value: 0 }, w: { value: 0 }, on: { value: 1 }, uAmbK: shared.uAmbK, uNight: shared.uNight }, vertexShader: 'varying vec2 p; void main(){ p = position.xy; gl_Position = projectionMatrix*modelViewMatrix*vec4(position, 1.); }',
  fragmentShader: `varying vec2 p; uniform float a, w, on, uNight; uniform vec3 uAmbK; void main(){ float r = length(p), g = ${(TAU / n).toFixed(5)}, h = ${h.toFixed(4)}/max(r, .05), t = mod(atan(p.y, p.x) - a, g), S = max(w, .004), c = 0.; for (int i = -1; i < 3; i++) { float u = t - float(i)*g; c += max(0., min(u + S, h) - max(u, -h)); } c = clamp(c/S, 0., 1.);
    float tip = ${tip ? 'smoothstep(4.42, 4.46, r)*(1. - smoothstep(4.73, 4.77, r))' : '0.'}; vec3 col = mix(vec3(.020), vec3(.80, .46, .02), tip)*(uAmbK*.34 + .010*uNight); gl_FragColor = vec4(col, clamp(c*${k.toFixed(2)}, 0., .93)*on*smoothstep(${r0.toFixed(3)}, ${(r0 + .04).toFixed(3)}, r)*(1. - smoothstep(${(R - .03).toFixed(3)}, ${R.toFixed(3)}, r))); }` });
export class HeliKit {
  constructor(T, env, probe) {
    this.geo = {}; this.at = {}; for (const n of PARTS) { const q = T.heli_g.getObjectByName(n), g = q.geometry; g.setAttribute('_k', g.attributes.color); g.deleteAttribute('color'); g.setAttribute('_i', new THREE.BufferAttribute(new Uint8Array(g.attributes.position.count * 4), 4, true)); this.geo[n] = q; this.at[n] = q.userData.at; }
    this.skin = [carMaterial(T.heli, T.heli_m, env, probe), carMaterial(T.heli_p, T.heli_m, env, probe)];
    // inside there is only soft light, and after dark a small lamp
    this.cabin = carMaterial(T.heli, T.heli_m, env, probe); { const m = this.cabin, f = m.onBeforeCompile; m.onBeforeCompile = (s) => { f(s); s.fragmentShader = s.fragmentShader.replaceAll('directLight.color *= sunMask * sunTint;', 'directLight.color *= .10 * sunMask * sunTint;').replace('irradiance += bakedAmb', 'bakedAmb = bakedAmb*1.25 + vec3(.016, .013, .010)*uNight; irradiance += bakedAmb'); }; m.customProgramCacheKey = () => 'helicab'; }
    // tinted panes: the mirror image keeps its full strength however clear the glass is
    this.glass = bake(new THREE.MeshStandardMaterial({ color: 0x080b0d, roughness: .07, envMap: env, envMapIntensity: .55, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }), 'dyn', { key: 'hglass', tint: false, sky: false, uniforms: { uProbe: { value: probe } }, pars: 'uniform sampler2D uProbe;', post: COAT('(.35 + .65*clamp(dot(bakedAmb, vec3(.33))*4., 0., 1.))', '.07') + ' diffuseColor.a = .46 + .5*pow(1. - clamp(dot(normalize(vViewPosition), normal), 0., 1.), 4.);' });
    // screens: one drawing for three displays
    const c = this.cv = document.createElement('canvas'); c.width = 768; c.height = 170; this.cx = c.getContext('2d'); this.tex = new THREE.CanvasTexture(c); this.tex.colorSpace = THREE.SRGBColorSpace; this.scr = new THREE.MeshBasicMaterial({ map: this.tex, toneMapped: false, color: 0xb0b0b0 }); this.off = new THREE.MeshBasicMaterial({ color: 0x050607 }); this.tex.flipY = true;
    // the beam of the lamp under the nose, brighter at its edge-on rim and fading with the way it has gone
    const L = 70, g = new THREE.CylinderGeometry(.10, L * .17, L, 28, 8, true).translate(0, -L / 2, 0).rotateX(Math.PI / 2); this.beamG = g; this.beamM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, toneMapped: false, uniforms: { k: { value: 0 } }, vertexShader: 'varying float t; varying vec3 n, v; void main(){ t = -position.z/70.; vec4 q = modelViewMatrix*vec4(position, 1.); v = -q.xyz; n = normalMatrix*vec3(position.xy, 0.); gl_Position = projectionMatrix*q; }', fragmentShader: 'varying float t; varying vec3 n, v; uniform float k; void main(){ float f = abs(dot(normalize(n), normalize(v))); gl_FragColor = vec4(vec3(1., .95, .84)*k*pow(f, 2.2)*pow(1. - clamp(t, 0., 1.), 2.2)*smoothstep(0., .02, t), 1.); }' });
  }
  // one machine; police: white and blue, with a pilot of its own
  make(police) { return new Heli(this, police); }
  // artificial horizon with speed and height, engine page, map
  draw(o, alt, map) {
    const x = this.cx, W = 256, H = 170; x.fillStyle = '#04070a'; x.fillRect(0, 0, 768, 170); const f = (s, w = 600) => { x.font = `${w} ${s}px "Roboto Condensed","Arial Narrow",Arial,sans-serif`; }, T = (s, a, b, c, al = 'center') => { x.fillStyle = c; x.textAlign = al; x.fillText(s, a, b); }; x.textBaseline = 'middle';
    x.save(); x.beginPath(); x.rect(48, 6, 160, 158); x.clip(); x.translate(128, 85); x.rotate(o.vr || 0); const p = (o.vp || 0) * 220; x.fillStyle = '#1f6fb8'; x.fillRect(-200, -300 + p, 400, 300); x.fillStyle = '#7a4a1e'; x.fillRect(-200, p, 400, 300); x.fillStyle = '#fff'; x.fillRect(-200, p - 1, 400, 2); for (let i = -3; i < 4; i++) if (i) x.fillRect(-(i % 2 ? 14 : 26), p + i * 24, i % 2 ? 28 : 52, 1.5); x.restore(); x.fillStyle = '#ffd23c'; x.fillRect(92, 83.5, 24, 4); x.fillRect(140, 83.5, 24, 4); x.fillRect(126, 83.5, 4, 4);
    const box = (a, v, l) => { x.fillStyle = '#0c1318'; x.fillRect(a, 70, 42, 30); x.strokeStyle = '#8fa2ad'; x.strokeRect(a + .5, 70.5, 41, 29); f(19, 700); T(v, a + 21, 86, '#7dffa0'); f(11); T(l, a + 21, 60, '#9fb3bd'); }; box(3, Math.round(Math.abs(o.v) * 3.6), 'km/h'); box(211, Math.max(0, Math.round(alt)), 'm'); f(13, 700); T(String((Math.round(-o.yaw * 57.2958) % 360 + 360) % 360).padStart(3, '0') + '°', 128, 17, '#fff');
    const dial = (cx, v, l, red) => { x.lineWidth = 7; x.strokeStyle = '#26323a'; x.beginPath(); x.arc(cx, 70, 32, Math.PI * .75, Math.PI * 2.25); x.stroke(); x.strokeStyle = v > red ? '#ff5a3c' : '#53e07f'; x.beginPath(); x.arc(cx, 70, 32, Math.PI * .75, Math.PI * (.75 + 1.5 * clamp(v))); x.stroke(); x.lineWidth = 1; f(17, 700); T(Math.round(v * 100), cx, 70, '#fff'); f(12); T(l, cx, 118, '#9fb3bd'); }; dial(W + 48, o.rpm, 'ROTOR', 1.1); dial(W + 128, o.tq || 0, 'TORQUE', .95); dial(W + 208, .30 * Math.min(1, o.rpm * 2) + .55 * (o.tq || 0), 'TEMP', .95); f(13, 700); T(o.gear > .5 ? 'GEAR DOWN' : 'GEAR UP', W + 66, 148, o.gear > .5 ? '#7dffa0' : '#ffd23c'); T(o.hp > 40 ? 'ENGINE OK' : 'CHECK ENGINE', W + 190, 148, o.hp > 40 ? '#7dffa0' : '#ff5a3c');
    if (map && map.width) { const s = Math.min(map.width, map.height * 1.5); try { x.drawImage(map, (map.width - s) / 2, (map.height - s / 1.5) / 2, s, s / 1.5, W * 2 + 2, 2, W - 4, H - 4); } catch { /* no map yet */ } } this.tex.needsUpdate = true;
  }
}
class Heli {
  constructor(K, police) {
    this.K = K; this.police = police; const G = this.root = new THREE.Group(), up = this.up = new THREE.Group(), skin = K.skin[police ? 1 : 0]; G.add(up); this.p = {};
    for (const n of PARTS) { if (n === 'pilot' && !police) continue; const q = K.geo[n], m = new THREE.Mesh(q.geometry, n === 'glass' ? K.glass : n === 'screen' ? K.off : n === 'pit' ? K.cabin : skin), a = new THREE.Group(); m.position.copy(q.position); m.scale.copy(q.scale); a.position.fromArray(K.at[n]); a.add(m); m.frustumCulled = false; m.castShadow = !['glass', 'screen', 'pit', 'pilot', 'lamp'].includes(n); m.receiveShadow = m.castShadow || n === 'pilot'; if (n === 'glass') m.renderOrder = 5; up.add(a); this.p[n] = a; }
    const cone = new THREE.CircleGeometry(5, 48); for (let i = 1; i < cone.attributes.position.count; i++) cone.attributes.position.setZ(i, .22); this.disc = new THREE.Mesh(cone, blurred(5, 5, .55, .092, 1, 2.7)); this.disc.rotation.x = -Math.PI / 2; this.disc.position.fromArray(K.at.rotor); this.fanD = new THREE.Mesh(new THREE.CircleGeometry(.50, 32), blurred(10, .497, .12, .032, 0, 1.25)); this.fanD.rotation.y = Math.PI / 2; this.fanD.position.fromArray(K.at.fan); for (const m of [this.disc, this.fanD]) { m.frustumCulled = false; m.renderOrder = 6; up.add(m); }
    this.beam = new THREE.Mesh(K.beamG, K.beamM); this.beam.visible = false; this.beam.frustumCulled = false; this.beam.renderOrder = 8; this.p.lamp.add(this.beam); this.p.lamp.rotation.order = 'YXZ'; this.squat = this.sv = 0; this.lamp = 0; this.lod(0, 0); this.p.lamp.rotation.x = -.5;
  }
  // o: place, speeds, rpm, gear (1 down). d: distance to the eye
  pose(o, dt, d, inside) {
    const G = this.root, P = this.p, r = o.rpm; G.position.set(o.x, o.y, o.z); G.rotation.set(o.vp, o.yaw, o.vr, 'YXZ'); this.sv += (-this.squat * 90 - this.sv * 9) * dt; this.squat = clamp(this.squat + this.sv * dt, -.09, .05); this.up.position.y = this.squat; this.lod(d, inside);
    o.spin = (o.spin + r * 34 * dt) % (TAU * 100); const w = r * 34 / 60 * .85, fast = r > .20; P.rotor.rotation.y = o.spin; P.blades.rotation.y = o.spin; P.blades.visible = !fast; this.disc.visible = fast; P.fan.rotation.x = o.spin * 5; P.fan.visible = r < .10 && this.near; this.fanD.visible = r >= .10; this.disc.material.uniforms.a.value = o.spin; this.disc.material.uniforms.w.value = w; this.disc.material.uniforms.on.value = inside ? .55 : 1; this.fanD.material.uniforms.a.value = o.spin * 5; this.fanD.material.uniforms.w.value = Math.min(1.2, w * 5);
    const g = 1 - o.gear, s = g * g * (3 - 2 * g); for (const n of ['gearN', 'gearL', 'gearR']) { P[n].visible = this.near && g < .985; P[n].rotation.x = s * (n === 'gearN' ? -1.62 : -1.50) * -1; P[n].position.y = this.K.at[n][1] - this.squat + s * (n === 'gearN' ? .06 : .02); }
  }
  lod(d, inside) { const n = this.near = d < 75 || !!inside; for (const k of ['body', 'pit', 'glass', 'lamp', 'screen', 'pilot', 'rotor']) if (this.p[k]) this.p[k].visible = n; this.p.lo.visible = !n; }
  // the wheels take the weight
  land(v) { this.sv -= Math.min(.9, .25 + v * .22); }
  at(x, y, z, o = V) { return o.set(x, y, z).applyMatrix4(this.up.matrixWorld); }
  // lamps on the skin after dark. glow: see glow.js
  lights(glow, o, time) {
    if (o.rpm < .06) return; const q = (x, y, z, r, g, b, s) => { this.at(x, y, z); glow.put(V.x, V.y, V.z, r, g, b, s); }, t = (time + (this.police ? .4 : 0)) % 1.1; q(-1.05, .62, -.02, 2.6, .10, .06, .42); q(1.05, .62, -.02, .10, 2.4, .5, .42); q(0, 3.20, 6.19, 1.5, 1.5, 1.4, .34); if (t < .10) { q(0, 2.68, .72, 6, .25, .12, 1.7); q(0, .36, .15, 6, .25, .12, 1.5); } if (t > .55 && t < .59 || t > .67 && t < .71) for (const s of [-1, 1]) q(s * .87, 2.05, 4.45, 5, 5, 5.4, 1.2);
    if (o.gear > .3) for (const s of [-1, 1]) q(s * .26, .72, -2.50, 3.2 * o.gear, 3.0 * o.gear, 2.5 * o.gear, .75); if (this.lamp > .02) { this.p.lamp.getWorldPosition(V); this.beam.getWorldDirection(D).negate(); V.addScaledVector(D, .10); glow.put(V.x, V.y, V.z, 5 * this.lamp, 4.8 * this.lamp, 4.2 * this.lamp, 1.1); }
  }
  // turns the lamp towards a place, or to yaw and pitch seen from the machine. It lights whatever it falls on (uHp, uHd in materials.js)
  aim(yaw, pitch, want, dt) { const L = this.p.lamp; L.rotation.y = ease(L.rotation.y, clamp(yaw, -1.9, 1.9), 3, dt); L.rotation.x = ease(L.rotation.x, clamp(pitch, -1.5, .1), 3, dt); this.lamp = ease(this.lamp, want, 2.5, dt); if (this.lamp < .01 && !want) this.lamp = 0; this.beam.visible = this.lamp > .02; }
  shine(night) { const L = this.p.lamp; L.updateWorldMatrix(true, false); L.getWorldPosition(V); this.beam.getWorldDirection(D).negate(); shared.uHp.value.set(V.x, V.y, V.z, this.lamp * night); shared.uHd.value.copy(D); this.K.beamM.uniforms.k.value = this.lamp * night * .16; }
}
