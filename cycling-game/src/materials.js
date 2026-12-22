// Materials: standard PBR + light that was baked in Blender Cycles.
//  'lm'  : large surfaces, light from the lightmap textures
//  'vc'  : small parts and props, light stored per vertex
//  'dyn' : anything that moves, light sampled from a slice of the street 1.1 m above ground
import * as THREE from 'three';

export const shared = {
  uAmbTex: { value: null }, uSunTex: { value: null }, uGrid: { value: null },
  uAmbR: { value: 1 }, uGridR: { value: 1 }, uGridBox: { value: new THREE.Vector4() },
  uFill: { value: 1 }, uTime: { value: 0 }, uWet: { value: .55 }, uNoise: { value: null }, uFogSun: { value: new THREE.Color() }, uSunDir: { value: new THREE.Vector3() }, uFogK: { value: .0016 }, uFogCol: { value: new THREE.Color() },
};

const VERT = {
  lm: 'attribute vec2 uv1; attribute vec4 _tint; varying vec2 vLm;',
  vc: 'attribute vec4 _bake; attribute vec4 _tint; varying vec4 vBake;',
  dyn: '',
};
const VMAIN = { lm: 'vLm = uv1; vTint = _tint.rgb;', vc: 'vBake = _bake; vTint = _tint.rgb;', dyn: 'vTint = vec3(1.);' };
const LIGHT = {
  lm: `vec3 a0 = texture2D(uAmbTex, vLm).rgb; bakedAmb = a0*a0*uAmbR; sunMask = texture2D(uSunTex, vLm).r;`,
  vc: `bakedAmb = vBake.rgb*vBake.rgb*uAmbR; sunMask = vBake.a;`,
  dyn: `vec4 g0 = texture2D(uGrid, vec2((vWp.x-uGridBox.x)/(uGridBox.z-uGridBox.x), (-vWp.z-uGridBox.y)/(uGridBox.w-uGridBox.y)));
        vec3 wn = inverseTransformDirection(normal, viewMatrix);
        bakedAmb = g0.rgb*g0.rgb*uGridR*(.52+.48*wn.y); sunMask = g0.a;`,
};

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
      uniform sampler2D uAmbTex, uSunTex, uGrid, uNoise; uniform float uAmbR, uGridR, uFill, uWet, uTime, uFogK; uniform vec4 uGridBox; uniform vec3 uFogSun, uSunDir, uFogCol;
      varying vec3 vTint; varying vec3 vWp; ${mode === 'lm' ? 'varying vec2 vLm;' : mode === 'vc' ? 'varying vec4 vBake;' : ''}
      vec3 bakedAmb; float sunMask; float gWet = 0.; ${o.pars || ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n${o.tint === false ? '' : 'diffuseColor.rgb *= vTint;'}\n${o.albedo || ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${o.rough || ''}`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${o.metal || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${LIGHT[mode]}\n${o.normal || ''}`);
    let lb = THREE.ShaderChunk.lights_fragment_begin.replaceAll('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= sunMask;');
    let lm = THREE.ShaderChunk.lights_fragment_maps
      .replace('irradiance += getIBLIrradiance( geometryNormal );', '')
      .replace('radiance += iblRadiance;', `radiance += iblRadiance * ${o.occ || 'clamp(dot(bakedAmb, vec3(.33))*2.2 + .12, 0., 1.)'};`);
    f = f.replace('#include <lights_fragment_begin>', lb).replace('#include <lights_fragment_maps>', `irradiance += bakedAmb * vec3(.93,1.,1.11) * PI * uFill;\n${lm}\n${o.post || ''}`)
      .replace('#include <fog_fragment>', `
        float fd = length(vWp - cameraPosition); vec3 fdir = (vWp - cameraPosition)/max(fd,.001);
        float fk = 1. - exp(-fd*uFogK); vec3 fc = mix(uFogCol, uFogSun, pow(clamp(dot(fdir, uSunDir)*.5+.5,0.,1.), 3.));
        gl_FragColor.rgb = mix(gl_FragColor.rgb, fc, fk);`);
    s.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => mode + (o.key || '');
  return mat;
}

// breaks up texture tiling and adds damp gutters on the cobbles
const MACRO = `float mn = texture2D(uNoise, vWp.xz*.045).r*.6 + texture2D(uNoise, vWp.xz*.21+.3).r*.4; diffuseColor.rgb *= .74 + .52*mn;`;
const WALLM = `float mn = texture2D(uNoise, vec2(vWp.x+vWp.z, vWp.y)*.09).r*.6 + texture2D(uNoise, vec2(vWp.x+vWp.z, vWp.y*.35)*.37).r*.4; diffuseColor.rgb *= .72 + .56*mn;
  diffuseColor.rgb *= mix(.72, 1., smoothstep(0., 1.3, vWp.y));`;
// clear lacquer / window glass: one sharp mirror sample of the street panorama
export const COAT = (k, f0) => `{ vec3 cv = normalize(vWp - cameraPosition), cn = inverseTransformDirection(normal, viewMatrix); float cf = ${f0} + (1.-${f0})*pow(1.-clamp(dot(-cv,cn),0.,1.),5.); vec3 cr = reflect(cv, cn); vec2 cu = vec2(atan(cr.x,-cr.z)/6.2831853+.5, asin(clamp(cr.y,-1.,1.))/3.14159265+.5); reflectedLight.indirectSpecular += textureLod(uProbe, cu, 0.).rgb * cf * ${k}; }`;
export const extras = {
  cobble: { key: 'cob', albedo: MACRO, rough: `float e = smoothstep(2.6, 4.7, abs(vWp.x)); float pn = texture2D(uNoise, vWp.xz*.075+.17).r;
      gWet = clamp(smoothstep(.50, .66, pn + e*.16) * uWet * 1.5, 0., 1.); roughnessFactor = mix(roughnessFactor, .16, gWet*.85); diffuseColor.rgb *= 1. - .48*gWet;`,
    normal: `normal = normalize(mix(normal, normalize(vNormal), gWet*.62));` },
  ground: { key: 'gnd', albedo: MACRO, rough: `float pn = texture2D(uNoise, vWp.xz*.11+.4).r; gWet = smoothstep(.60, .74, pn)*uWet; roughnessFactor = mix(roughnessFactor, .28, gWet*.7); diffuseColor.rgb *= 1. - .35*gWet;` },
  wall: { key: 'wall', albedo: WALLM },
  paint: { key: 'pnt', albedo: `float mn = texture2D(uNoise, vec2(vWp.x+vWp.z, vWp.y)*.33).r; diffuseColor.rgb *= .80 + .40*mn;` },
};
