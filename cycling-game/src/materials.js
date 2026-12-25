// Materials: standard PBR + light that was baked in Blender Cycles.
//  'lm'  : large surfaces, light from the lightmap textures
//  'vc'  : small parts and props, light stored per vertex
//  'dyn' : anything that moves or stands in the city. On the baked street its light comes from a slice of the bake, elsewhere from the city light map
//  City light map (see light.js): how high the shadow of the skyline reaches at a spot, and how open the sky is there
import * as THREE from 'three';
import { rich } from './quality.js';

export const shared = {
  uAmbTex: { value: null }, uSunTex: { value: null }, uGrid: { value: null },
  uAmbR: { value: 1 }, uGridR: { value: 1 }, uGridBox: { value: new THREE.Vector4() },
  uFill: { value: 1 }, uTime: { value: 0 }, uWet: { value: .55 }, uNoise: { value: null }, uFogSun: { value: new THREE.Color() }, uSunDir: { value: new THREE.Vector3() }, uFogK: { value: .0016 }, uFogCol: { value: new THREE.Color() },
  uCity: { value: null }, uCityBox: { value: new THREE.Vector4() }, uWl: { value: null }, uWn: { value: null }, uSunT: { value: new THREE.Color(.88, .90, .90) }, uSkyA: { value: new THREE.Color(.27, .285, .32) }, uGndA: { value: new THREE.Color(.20, .170, .135) },
  // set by sky.js: light from the sky against the golden hour, mirror strength, how far the lamps are on, share of lit windows, wet, snowed over, below ground, how rough the sea is
  uAmbK: { value: new THREE.Color(1, 1, 1) }, uEnvK: { value: 1 }, uNight: { value: 0 }, uLit: { value: .5 }, uRain: { value: 0 }, uSnow: { value: 0 }, uUnder: { value: 0 }, uSea: { value: .55 }, uLamp: { value: null }, uHp: { value: new THREE.Vector4() }, uHd: { value: new THREE.Vector3(0, -1, 0) }, uHc: { value: new THREE.Vector2(.979, .9945) }, uHole: { value: [0, 1, 2, 3].map(() => new THREE.Vector3(1e6, 0, 0)) },
};

// photographed surfaces, one per layer: 0 marble blocks, 1 cast stone, 2 weathered metal, 3 roofing, 4 canvas, 5 fine grain. Laid on in metres along the wall, so they fit together everywhere
export const WALLTEX = `uniform mediump sampler2DArray uWl, uWn; vec3 wlC; vec2 wlN; float wlR;
  void wallTex(float l, vec2 m){ vec2 u = m; wlC = texture(uWl, vec3(u, l)).rgb*2.03; if (QL < 1) { wlN = vec2(0.); wlR = .8; return; } vec4 q = texture(uWn, vec3(u, l)); wlN = q.rg*2. - 1.; wlR = q.b; }`;
export const CITYLIGHT = `
  uniform sampler2D uCity; uniform vec4 uCityBox; uniform vec3 uSkyA, uGndA, uSunT;
  vec4 cityAt(vec2 p){ return texture2D(uCity, (vec2(p.x, -p.y) - uCityBox.xy) / (uCityBox.zw - uCityBox.xy)); }
  uniform sampler2D uLamp; uniform vec3 uAmbK; uniform float uNight, uUnder;
  vec3 lampAt(vec2 p){ vec3 l = texture2D(uLamp, (vec2(p.x, -p.y) - uCityBox.xy) / (uCityBox.zw - uCityBox.xy)).rgb; return l*l*3.; }
  // light of the street lamps, shops and screens at a spot
  // one lamp that lights what it falls on, the searchlight of a helicopter or the headlamp of a motorbike: where it is and how bright, where it points, how wide
  uniform vec4 uHp; uniform vec3 uHd; uniform vec2 uHc; vec3 heliLamp(vec3 p, vec3 n){ vec3 d = p - uHp.xyz; float l = length(d); d /= max(l, .1); float c = smoothstep(uHc.x, uHc.y, dot(d, uHd)); return c > 0. ? vec3(1., .95, .84)*uHp.w*c*(.15 + .85*max(-dot(d, n), 0.))*min(1.8, 4600./(l*l + 300.)) : vec3(0.); }
  vec3 lampLight(vec3 p, vec3 n){ return (uHp.w > .01 ? heliLamp(p, n) : vec3(0.)) + lampAt(p.xz + n.xz*1.2)*uNight*(.64 + .36*max(n.y, 0.))*exp(-max(p.y - 4.5, 0.)*.17)*step(-1., p.y); }
  float castBy(float h, float y){ return smoothstep(h - .5, h + 1.1, y); }
  void cityLight(vec3 p, vec3 n, out vec3 amb, out float sm){ vec4 c = cityAt(p.xz + n.xz * 1.6); float up = n.y*.5 + .5, k = clamp(p.y / (c.g * 1.1 + 3.), 0., 1.), op = mix(c.b, .86, k); op = .50 + .50*op; amb = uSkyA * op * (.30 + .70*up) + uGndA * (1. - up*.8) * op; sm = castBy(c.r, p.y + .35); if (uUnder > .5 && p.y < -.6) { float q = smoothstep(-.6, -3.2, p.y); amb = mix(amb, vec3(.46, .46, .44)*(.58 + .42*n.y)/max(uAmbK, vec3(.02)), q); sm *= 1. - q; } }`;
export const FOG = `{ float fd = length(vWp - cameraPosition); vec3 fdir = (vWp - cameraPosition)/max(fd,.001); float fk = 1. - exp(-fd*uFogK); vec3 fc = mix(uFogCol, uFogSun, pow(clamp(dot(fdir, uSunDir)*.5+.5,0.,1.), 6.)*.7); gl_FragColor.rgb = mix(gl_FragColor.rgb, fc, fk); if (!(gl_FragColor.r + gl_FragColor.g + gl_FragColor.b >= 0.)) gl_FragColor.rgb = vec3(.06, .05, .04); }`;
const VERT = {
  lm: 'attribute vec2 uv1; attribute vec4 _tint; varying vec2 vLm;',
  vc: 'attribute vec4 _bake; attribute vec4 _tint; varying vec4 vBake;',
  dyn: '', city: '',
};
const VMAIN = { lm: 'vLm = uv1; vTint = _tint.rgb;', vc: 'vBake = _bake; vTint = _tint.rgb;', dyn: 'vTint = vec3(1.);', city: 'vTint = vec3(1.);' };
const LIGHT = {
  lm: `vec3 a0 = texture2D(uAmbTex, vLm).rgb; bakedAmb = a0*a0*uAmbR; sunMask = texture2D(uSunTex, vLm).r * castBy(cityAt(vWp.xz).a, vWp.y + .35);`,
  vc: `bakedAmb = vBake.rgb*vBake.rgb*uAmbR; sunMask = vBake.a * castBy(cityAt(vWp.xz).a, vWp.y + .35);`,
  city: `sunTint = uSunT; cityLight(vWp, inverseTransformDirection(normal, viewMatrix), bakedAmb, sunMask);`,
  dyn: `vec3 wn = inverseTransformDirection(normal, viewMatrix); vec2 ge = min(vec2(vWp.x-uGridBox.x, -vWp.z-uGridBox.y), vec2(uGridBox.z-vWp.x, uGridBox.w+vWp.z)); float gk = clamp(min(ge.x, ge.y)*.5, 0., 1.);
        sunTint = mix(uSunT, vec3(1.), gk); cityLight(vWp, wn, bakedAmb, sunMask); if (gk > 0.) { vec4 g0 = texture2D(uGrid, vec2((vWp.x-uGridBox.x)/(uGridBox.z-uGridBox.x), (-vWp.z-uGridBox.y)/(uGridBox.w-uGridBox.y)));
        bakedAmb = mix(bakedAmb, g0.rgb*g0.rgb*uGridR*(.52+.48*wn.y), gk); sunMask = mix(sunMask, g0.a * castBy(cityAt(vWp.xz).a, vWp.y + .35), gk); }`,
};

// rain darkens and polishes whatever faces up; snow settles on it
const WEATHER = `if (uRain > .01 && vWp.y > -1. && gWn.y > .35) { float rk = uRain*smoothstep(.35, .9, gWn.y), rp = smoothstep(.36, .62, texture2D(uNoise, vWp.xz*.06 + .11).r); diffuseColor.rgb *= 1. - .38*rk; roughnessFactor = mix(roughnessFactor, mix(.34, .10, rp), rk*.85); normal = normalize(mix(normal, normalize(vNormal), rk*(.35 + .55*rp))); }
  if (uSnow > .01 && vWp.y > -1. && gWn.y > .1) { float sq = texture2D(uNoise, vWp.xz*.11).r*.6 + texture2D(uNoise, vWp.xz*.53).r*.4, sk = smoothstep(.95 - uSnow*.80, 1.05 - uSnow*.45, gWn.y*.62 + sq*.5)*uSnow; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.74, .77, .82), sk*.94); roughnessFactor = mix(roughnessFactor, .93, sk); metalnessFactor *= 1. - sk; normal = normalize(mix(normal, normalize(vNormal), sk*.6)); }`;
const WETMIRROR = `if (uRain*uNight > .03 && gWn.y > .7 && vWp.y > -1.) { vec3 wv = vWp - cameraPosition; float wd = length(wv); wv /= wd; float wf = pow(1. - clamp(-wv.y, 0., 1.), 3.); reflectedLight.indirectSpecular += (lampAt(vWp.xz + wv.xz*5.) + lampAt(vWp.xz + wv.xz*11.)*.7)*uNight*uRain*(.05 + .55*wf)*smoothstep(.30, .60, texture2D(uNoise, vWp.xz*.06 + .11).r + .12); }`;
export function bake(mat, mode, o = {}) {
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, o.uniforms || {});
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${VERT[mode]}\nvarying vec3 vTint; varying vec3 vWp;\n${o.vpars || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${VMAIN[mode]}\n${o.vmain || ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>
        vec4 wp0 = vec4(transformed, 1.);
        #ifdef USE_INSTANCING
          wp0 = instanceMatrix * wp0;
        #endif
        vWp = (modelMatrix * wp0).xyz;`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D uAmbTex, uSunTex, uGrid, uNoise; uniform float uAmbR, uGridR, uFill, uWet, uTime, uFogK, uEnvK, uRain, uSnow, uLit; uniform vec4 uGridBox; uniform vec3 uFogSun, uSunDir, uFogCol;
      varying vec3 vTint; varying vec3 vWp; ${mode === 'lm' ? 'varying vec2 vLm;' : mode === 'vc' ? 'varying vec4 vBake;' : ''}
      ${CITYLIGHT}
      vec3 bakedAmb; vec3 sunTint = vec3(1.); float sunMask; float gWet = 0.; ${o.pars || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${o.tint === false ? '' : 'diffuseColor.rgb *= vTint;'}\n${o.albedo || ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${o.rough || ''}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${o.metal || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${LIGHT[mode]}\nvec3 gWn = inverseTransformDirection(normalize(vNormal), viewMatrix); bakedAmb *= uAmbK; if (uNight > .01) bakedAmb += lampLight(vWp, inverseTransformDirection(normal, viewMatrix));\n${o.normal || ''}\n${o.sky === false ? '' : WEATHER}`);
    let lb = THREE.ShaderChunk.lights_fragment_begin.replaceAll('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= sunMask * sunTint;');
    let lm = THREE.ShaderChunk.lights_fragment_maps
      .replace('irradiance += getIBLIrradiance( geometryNormal );', '')
      .replace('radiance += iblRadiance;', `radiance += iblRadiance * uEnvK * ${o.occ || 'clamp(dot(bakedAmb, vec3(.33))*2.2 + .12, 0., 1.)'};`);
    // the lowest level takes the light of the surroundings from two colours instead of from a picture
    lm = lm.replace('vec3 iblRadiance = getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );', `
      #if QL > 0
        vec3 iblRadiance = getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
      #else
        vec3 iblRadiance = mix(vec3(.085, .072, .060), mix(vec3(.30, .34, .40), vec3(.17, .185, .21), roughnessFactor), smoothstep(-.25, .75, inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix).y)) * envMapIntensity;
      #endif`);
    f = f.replace('#include <lights_fragment_begin>', lb).replace('#include <lights_fragment_maps>', `irradiance += bakedAmb * vec3(.93,1.,1.11) * PI * uFill;\n${lm}\n${o.post || ''}\n${o.sky === false ? '' : WETMIRROR}`)
      .replace('#include <fog_fragment>', FOG);
    s.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => mode + (o.key || '');
  return rich(mat);
}

// breaks up texture tiling and adds damp gutters on the cobbles
const MACRO = `float mn = texture2D(uNoise, vWp.xz*.045).r*.6 + texture2D(uNoise, vWp.xz*.21+.3).r*.4; diffuseColor.rgb *= .74 + .52*mn;`;
const WALLM = `float mn = texture2D(uNoise, vec2(vWp.x+vWp.z, vWp.y)*.09).r*.6 + texture2D(uNoise, vec2(vWp.x+vWp.z, vWp.y*.35)*.37).r*.4; diffuseColor.rgb *= .72 + .56*mn;
  diffuseColor.rgb *= mix(.72, 1., smoothstep(0., 1.3, vWp.y));`;
// clear lacquer / window glass: one sharp mirror sample of the street panorama
export const COAT = (k, f0) => `{ vec3 cv = normalize(vWp - cameraPosition), cn = inverseTransformDirection(normal, viewMatrix); float cf = ${f0} + (1.-${f0})*pow(1.-clamp(dot(-cv,cn),0.,1.),5.); vec3 cr = reflect(cv, cn); vec2 cu = vec2(atan(cr.x,-cr.z)/6.2831853+.5, asin(clamp(cr.y,-1.,1.))/3.14159265+.5); vec3 cc = textureLod(uProbe, cu, 0.).rgb; reflectedLight.indirectSpecular += mix(vec3(dot(cc, vec3(.3, .6, .1))), cc, .55) * cf * uEnvK * ${k}; }`;
export const extras = {
  cobble: { key: 'cob', albedo: MACRO, rough: `float e = smoothstep(2.6, 4.7, abs(vWp.x)); float pn = texture2D(uNoise, vWp.xz*.075+.17).r;
      gWet = clamp(smoothstep(.50, .66, pn + e*.16) * uWet * 1.5, 0., 1.); roughnessFactor = mix(roughnessFactor, .16, gWet*.85); diffuseColor.rgb *= 1. - .48*gWet;`,
    normal: `normal = normalize(mix(normal, normalize(vNormal), gWet*.62));` },
  ground: { key: 'gnd', albedo: MACRO, rough: `float pn = texture2D(uNoise, vWp.xz*.11+.4).r; gWet = smoothstep(.60, .74, pn)*uWet; roughnessFactor = mix(roughnessFactor, .28, gWet*.7); diffuseColor.rgb *= 1. - .35*gWet;` },
  wall: { key: 'wall', albedo: WALLM },
  paint: { key: 'pnt', albedo: `float mn = texture2D(uNoise, vec2(vWp.x+vWp.z, vWp.y)*.33).r; diffuseColor.rgb *= .80 + .40*mn;` },
};
