// Things that appear many times (trees, lamps, parked cars ...) are drawn as instances. Only those near the player are sent to the GPU,
// in up to three levels of detail, so the size of the city does not matter for the frame rate.
import * as THREE from 'three';
import { bake, CITYLIGHT, WALLTEX, FOG, shared, COAT } from './materials.js';
// decimated models can hold a normal of length zero, which would turn into black specks
function mend(g) { const n = g.attributes.normal; if (!g.userData.ok) { g.userData.ok = 1; for (let i = 0; i < n.count; i++) if (Math.abs(n.getX(i)) + Math.abs(n.getY(i)) + Math.abs(n.getZ(i)) < .2) n.setXYZ(i, 0, 1, 0); } return g; }
export class Pool {
  constructor(scene, geo, mat, cap, o = {}) {
    mend(geo); const g = new THREE.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k === 'color' ? '_k' : k, geo.attributes[k]); g.setIndex(geo.index); this.e = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('_i', this.e);
    const m = this.mesh = new THREE.InstancedMesh(g, mat, cap); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.matrixAutoUpdate = false; m.castShadow = !!o.shadow; m.receiveShadow = !!o.receive; if (o.depth) m.customDepthMaterial = o.depth; if (o.order) m.renderOrder = o.order; this.cap = cap; this.n = 0; m.count = 0; m.visible = false; scene.add(m);
  }
  begin() { this.n = 0; }
  put(M, at, a, b, c, d) { if (this.n >= this.cap) return; const A = this.mesh.instanceMatrix.array, k = this.n * 16; for (let i = 0; i < 16; i++) A[k + i] = M[at + i]; const e = this.e.array, q = this.n * 4; e[q] = a; e[q + 1] = b; e[q + 2] = c; e[q + 3] = d; this.n++; }
  end() { const m = this.mesh; m.count = this.n; m.visible = this.n > 0; if (!this.n) return; for (const a of [m.instanceMatrix, this.e]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } }
}
const KV = { vpars: 'attribute vec4 _k, _i; varying vec4 vK, vI;', vmain: 'vK = _k; vI = _i;' }, KP = 'varying vec4 vK, vI; uniform sampler2D uProbe; float kM, kR;';
const KA = 'vec3 kc = vK.rgb*vK.rgb; kM = step(.015, vK.a)*step(vK.a, .5); kR = clamp(kM > .5 ? (vK.a-.02)/.46 : (vK.a-.52)/.46, .04, 1.);';
export function kitMaterial(env, probe, mode = 'city', lens = false, noise = 0) {      // noise: laid with real marble blocks
  return bake(new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, envMap: env }), mode, { key: 'kit' + mode + lens + noise, tint: false, ...KV, pars: KP + (noise ? WALLTEX + ' vec3 stT, stB; vec2 stN;' : ''), normal: noise ? 'normal = normalize(normal + (viewMatrix*vec4(stT*stN.x + stB*stN.y, 0.)).xyz);' : '', uniforms: { uProbe: { value: probe } }, albedo: KA + 'diffuseColor.rgb = kc;' + (noise ? `float mn = texture2D(uNoise, vec2(vWp.x+vWp.z, vWp.y)*.11).r*.55 + texture2D(uNoise, vec2(vWp.x+vWp.z, vWp.y*.22)*.6).r*.45; diffuseColor.rgb *= .66 + .68*mn; vec3 jn = normalize(cross(dFdx(vWp), dFdy(vWp))); if (dot(jn, cameraPosition - vWp) < 0.) jn = -jn;
      bool lie = abs(jn.y) > .72; stT = lie ? vec3(1., 0., 0.) : normalize(vec3(jn.z, 0., -jn.x)); stB = lie ? vec3(0., 0., 1.) : cross(jn, stT); vec2 wm = abs(jn.z) > abs(jn.x) && !lie ? vec2(vWp.x*sign(jn.z), vWp.y) : lie ? vWp.xz : vec2(-vWp.z*sign(jn.x), vWp.y); float sd = length(vWp - cameraPosition), k5 = 1. - smoothstep(7., 24., sd);
      wallTex(0., wm*.36 + vec2(.13, .07)); diffuseColor.rgb *= wlC; stN = wlN*1.1; if (k5 > 0.) { wallTex(5., wm*1.4); diffuseColor.rgb *= mix(vec3(1.), wlC*wlC, k5); stN += wlN*.9*k5; } diffuseColor.rgb *= 1. - .30*(1. - smoothstep(0., .5, vWp.y - .15))*mn; kR = .78;` : '') + (lens ? 'if (kR < .37 && vK.a > .5) diffuseColor.rgb *= .10;' : ''), rough: 'roughnessFactor = kR;', metal: 'metalnessFactor = kM;',
    // signal lamps: who is on follows from the clock, the phase of the junction and the direction of travel
    post: lens ? 'if (kR < .37 && vK.a > .5) { float u = fract(uTime/26. + vI.x + (vI.y > .5 ? 0. : .5)); float on = u < .40 ? 2. : u < .46 ? 1. : 0., me = kc.g > kc.r ? 2. : kc.g > kc.r*.2 ? 1. : 0.; if (me == on) totalEmissiveRadiance += (me == 2. ? vec3(.05, 1., .42) : me == 1. ? vec3(1., .45, .04) : vec3(1., .05, .03))*4.5; }' : '' });
}
export function carMaterial(map, mask, env, probe) {
  const m = bake(new THREE.MeshStandardMaterial({ map, roughness: 1, metalness: 0, envMap: env, envMapIntensity: .8 }), 'dyn', { key: 'carI', tint: false, ...KV, pars: KP + 'uniform sampler2D uMk; vec3 kS;', uniforms: { uProbe: { value: probe }, uMk: { value: mask } },
    albedo: KA + 'bool kAt = vK.a < .015; kS = texture2D(uMk, vMapUv).rgb; diffuseColor.rgb = kAt ? diffuseColor.rgb*kc*mix(vec3(1.), vI.rgb, kS.r) : kc;', rough: 'roughnessFactor = kAt ? kS.g : kR;', metal: 'metalnessFactor = kAt ? kS.b*.35 : kM;',
    post: 'if (kAt) { ' + COAT('(.25 + .75*clamp(dot(bakedAmb, vec3(.33))*4., 0., 1.)) * (1.-smoothstep(.45,.75,roughnessFactor))', '.05') + ' if (vI.a > .5 && diffuseColor.r > .10 && diffuseColor.g < diffuseColor.r*.25 && kS.r < .3) totalEmissiveRadiance += vec3(1.8, .05, .02); }' }); return m;
}
export function leafMaterial(map) {
  return new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...shared, map: { value: map }, uSunC: { value: new THREE.Color() } }, vertexShader: `attribute vec4 _k, _i; varying vec2 vU; varying vec3 vL, vWp; varying vec3 vT; uniform float uTime, uFill; uniform vec3 uSunDir, uSunC; ${CITYLIGHT}
      void main(){ vU = uv; vec4 p = instanceMatrix*vec4(position, 1.); p.xyz += .035*vec3(sin(uTime*1.7+p.z*.9+p.y), .5*sin(uTime*2.3+p.x*2.), cos(uTime*1.3+p.y*1.7)); vWp = p.xyz; vec3 n = normalize(mat3(instanceMatrix)*normal + vec3(0., .001, 0.)); vec3 amb; float sm; cityLight(p.xyz, n, amb, sm); vec3 V = normalize(p.xyz - cameraPosition);
        float wrap = clamp(dot(n, uSunDir)*.6 + .4, 0., 1.), thru = pow(clamp(dot(V, uSunDir), 0., 1.), 3.)*.9; float dep = _k.g*_k.g; vL = ((amb*1.25*uAmbK + lampLight(p.xyz, n)*1.6)*uFill*(.35 + .65*dep) + uSunC*uSunT*sm*(wrap*dep + thru*dep)*.318)*(.55 + _k.r*.9); float t = _i.x; vT = t < .5 ? mix(vec3(.92, 1.0, .70), vec3(1.02, .66, .36), t*2.) : mix(vec3(1.02, .66, .36), vec3(.60, .29, .24), t*2.-1.); gl_Position = projectionMatrix*viewMatrix*p; }`,
    fragmentShader: `varying vec2 vU; varying vec3 vL, vWp, vT; uniform sampler2D map; uniform float uFogK, uSnow; uniform vec3 uFogCol, uFogSun, uSunDir; void main(){ vec4 c = texture2D(map, vU); if (c.a < .40) discard; gl_FragColor = vec4(mix(c.rgb*vT, vec3(.7, .73, .78), uSnow*.55)*vL, 1.); ${FOG} }` });
}
const TM = new THREE.Matrix4(), TQ = new THREE.Quaternion(), TP = new THREE.Vector3(), TS = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
const mat = (x, y, z, yaw, sx = 1, sy = sx, sz = sx) => TM.compose(TP.set(x, z, -y), TQ.setFromAxisAngle(UP, yaw), TS.set(sx, sy, sz)).elements;
// ---- everything that stands still in the city
export class Furniture {
  constructor(scene, P, world, G, M, inst, gz) {
    this.scene = scene; this.sets = []; const S = (name, lods, o = {}) => { const s = { name, items: [], lods: lods.map(([geo, m, cap, far, k = {}]) => ({ pools: (Array.isArray(geo) ? geo : [geo]).map((g, i) => new Pool(scene, g, Array.isArray(m) ? m[i] : m, cap, k)), far })), ...o }; this.sets.push(s); return s; };
    const add = (s, x, y, M4, a = 0, b = 0, c = 0, d = 0) => s.items.push({ x, y, m: new Float32Array(M4), a, b, c, d }), pr = (n, i = 0) => { const o = G.kit.getObjectByName(n); return (o.isMesh ? o : o.children[i]).geometry; }, SH = { shadow: true, receive: true };
    const leafDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: G.leaf, alphaTest: .4, side: THREE.DoubleSide }), bark = M.kit, lf = M.leaf;
    const T = [0, 1, 2].map((k) => S('tree' + k, [[[pr('tree' + k, 0), pr('tree' + k, 1)], [bark, lf], 60, 26, SH], [[pr(`tree${k}_mid`, 0), pr(`tree${k}_mid`, 1)], [bark, lf], 260, 95], [[pr(`tree${k}_lo`, 0), pr(`tree${k}_lo`, 1)], [bark, lf], 1300, 420, {}]], { big: 1 })); for (const t of T) { t.lods[0].pools[1].mesh.customDepthMaterial = leafDepth; t.lods[0].pools[1].mesh.receiveShadow = false; }
    for (const [x, y, k, s, tint, st] of P.trees) { const z = gz(x, y); add(T[k], x, y, mat(x, y, z - .03, (x * 7.3 + y * 3.1) % 6.28, s, s * (st ? 1.12 : 1), s), Math.max(0, Math.min(1, tint))); world.circle(x, -y, .17 * s, 'pole'); }
    const lamp = S('lamp', [[pr('lamp'), M.kit, 40, 40, SH], [pr('lamp_lo'), M.kit, 260, 230]]), pole = S('pole', [[pr('pole'), M.kit, 40, 45, SH], [pr('pole_lo'), M.kit, 300, 300]]);
    for (const [x, y, k, yaw] of P.lamps) { add(k ? pole : lamp, x, y, mat(x, y, gz(x, y), yaw || 0)); world.circle(x, -y, k ? .16 : .24, 'pole'); }
    const post = S('post', [[pr('sigpost'), M.lens, 80, 170, SH]]), arm = S('arm', [[pr('sigarm'), M.kit, 80, 170, SH]]), head = S('head', [[pr('sighead'), M.lens, 220, 240, SH]]);
    for (const s of P.signals) { const z = gz(s.x, s.y); add(post, s.x, s.y, mat(s.x, s.y, z, s.yaw), s.ph, 1 - s.axis); world.circle(s.x, -s.y, .2, 'pole'); const d = s.flip ? 1 : -1, c = Math.cos(s.yaw), n = Math.sin(s.yaw); add(arm, s.x, s.y, mat(s.x, s.y, z, s.yaw + (d < 0 ? Math.PI : 0), s.arm, 1, 1), 0, 0); for (const f of s.arm > 5 ? [.52, .97] : [.95]) { const q = d * f * s.arm; add(head, s.x, s.y, mat(s.x + c * q + n * .16, s.y + n * q - c * .16, z + 5.35, s.yaw), s.ph, s.axis); } add(head, s.x, s.y, mat(s.x + n * .24, s.y - c * .24, z + 3.0, s.yaw, .8), s.ph, s.axis); }
    const pk = { bench: [90, .9, .3], can: [60, .32], hydrant: [55, .17], box: [80, .27, .27], cart: [180, .95, .6] }; for (const n in pk) S(n, [[pr(n), M.kit, 50, pk[n][0], SH]]); const by = Object.fromEntries(this.sets.map((s) => [s.name, s]));
    for (const [k, x, y, yaw] of P.props) { if (!by[k]) continue; add(by[k], x, y, mat(x, y, gz(x, y), yaw || 0)); const [, hx, hz] = pk[k]; if (!hz) world.circle(x, -y, hx, 'pole'); else { const c = Math.cos(yaw), s = Math.sin(yaw); world.poly([[-hx, -hz], [hx, -hz], [hx, hz], [-hx, hz]].map(([a, b]) => [x + a * c - b * s, -(y + a * s + b * c)]), 'pole'); } }
    const tank = S('tank', [[pr('tank'), M.kit, 40, 130], [pr('tank_lo'), M.kit, 200, 800]], { big: 1 }), fire = S('fire', [[pr('fire'), M.kit, 120, 60], [pr('fire_lo'), M.kit, 700, 230]]);
    for (const [x, y, z, yaw, s] of inst.tank) add(tank, x, y, mat(x, y, z, yaw, s)); for (const [x, y, z, yaw] of inst.fire) add(fire, x, y, mat(x, y, z, yaw)); this.k = 0;
  }
  // further kinds of things, added after the city is built
  kind(name, geo, mat, cap, far, k = {}) { const s = { name, items: [], lods: [{ pools: [new Pool(this.scene, geo, mat, cap, k)], far }] }; this.sets.push(s); return s; }
  item(s, x, y, z, yaw, a = 0, b = 0, c = 0, d = 0) { s.items.push({ x, y, m: new Float32Array(mat(x, y, z, yaw)), a, b, c, d }); }
  // refill when the view has moved or turned enough
  update(cam, k, fly, now) {
    const x = cam.position.x, y = -cam.position.z, yaw = Math.atan2(-cam.matrixWorld.elements[8], -cam.matrixWorld.elements[10]); if (!now && this.px !== undefined && Math.hypot(x - this.px, y - this.py) < 7 && Math.abs(Math.atan2(Math.sin(yaw - this.pyaw), Math.cos(yaw - this.pyaw))) < .22 && k === this.lk) { if (!this.todo?.length) return; } else { this.px = x; this.py = y; this.pyaw = yaw; this.lk = k; this.todo = this.sets.slice(); }
    const fx = Math.sin(yaw), fy = -Math.cos(yaw), half = Math.atan(Math.tan(cam.fov * Math.PI / 360) * cam.aspect) + .42, ch = Math.cos(Math.min(3.1, half)), X = this.px, Y = this.py;
    for (let c = now ? 99 : 4; c-- && this.todo.length;) {
      const s = this.todo.pop(), L = s.lods; for (const l of L) for (const p of l.pools) p.begin(); const far = L[L.length - 1].far * (fly ? s.big ? 3.2 : 1.2 : k);
      for (const i of s.items) { const dx = i.x - X, dy = i.y - Y; if (dx > far || dx < -far || dy > far || dy < -far) continue; const d = Math.hypot(dx, dy); if (d > far || (d > 28 && dx * fx + dy * fy < d * ch)) continue; for (const l of L) if (d < l.far * (l === L[L.length - 1] ? 9 : k)) { for (const p of l.pools) p.put(i.m, 0, i.a, i.b, i.c, i.d); break; } }
      for (const l of L) for (const p of l.pools) p.end();
    }
  }
}
// soft dark patch under cars and people that the shadow map is too small for
export function blobPool(scene, cap) { const g = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); return new Pool(scene, g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6, vertexShader: 'attribute vec4 _i; varying vec2 u; varying float k; void main(){ u = position.xz; k = _i.x; gl_Position = projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 u; varying float k; void main(){ vec2 q = max(abs(u) - .55, 0.)/.45; gl_FragColor = vec4(0., 0., 0., k*pow(1. - clamp(length(q), 0., 1.), 1.6)); }' }), cap, { order: 2 }); }
// the patch of road in front of a pair of headlamps
export function beamPool(scene, cap) { const g = new THREE.PlaneGeometry(1, 1, 1, 6).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const t = .5 - p.getZ(i); p.setXYZ(i, p.getX(i) * (2.2 + t * 8), 0, -t * 19); } return new Pool(scene, g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: shared, vertexShader: 'attribute vec4 _i; varying vec2 u; varying vec3 c; void main(){ u = uv; c = _i.rgb; vec4 p = instanceMatrix*vec4(position, 1.); gl_Position = projectionMatrix*viewMatrix*p; }', fragmentShader: 'varying vec2 u; varying vec3 c; uniform float uNight, uRain; void main(){ float x = abs(u.x - .5)*2., k = smoothstep(1., .15, x)*smoothstep(0., .10, u.y)*pow(1. - u.y, 1.7), t = exp(-pow((x - .32)*3.2, 2.)); gl_FragColor = vec4(c*k*(.55 + .6*t)*uNight*.20*(1. + .6*uRain), 1.); }' }), cap, { order: 2 }); }
