// Soft light around lamps, screens and vehicle lights at night: camera-facing dots, all in one draw call.
import * as THREE from 'three';
import { shared } from './materials.js';
import { rich } from './quality.js';
export class Glow {
  constructor(scene, list, extra = 260) {      // list: [x, y, height, r, g, b, size]; extra: room for moving lights, refilled every frame
    const n = list.length, N = n + extra, p = this.p = new Float32Array(N * 3), c = this.c = new Float32Array(N * 4); list.forEach(([x, y, z, r, g, b, s], i) => { p.set([x, z, -y], i * 3); c.set([r, g, b, s], i * 4); }); this.n0 = this.n = n; this.N = N;
    const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('a', new THREE.BufferAttribute(c, 4).setUsage(THREE.DynamicDrawUsage));
    this.u = { ...shared, uPx: { value: 400 } }; const m = this.mesh = new THREE.Points(g, rich(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, uniforms: this.u, vertexShader: 'attribute vec4 a; varying vec3 vC; uniform float uNight, uPx, uFogK, uUnder; void main(){ vec4 q = viewMatrix*vec4(position, 1.); float d = max(-q.z, .1), s = a.w*uPx/d, m = max(s, 1.6); vC = a.rgb*uNight*min(1., s*s/(m*m)*1.5 + .10)*exp(-d*uFogK*.6)*(1. - uUnder*step(-1., position.y)); q.xyz += normalize(-q.xyz)*min(.35, d*.2); gl_Position = projectionMatrix*q; gl_PointSize = min(m, QL > 0 ? 220. : 130.);\n#if QL < 2\nfloat D = QL < 1 ? 420. : 900.; if (d > D) { if (a.w < 5. && (gl_VertexID & (d > D*2.2 ? 3 : 1)) != 0) gl_Position = vec4(0., 0., 2., 1.); else vC *= d > D*2.2 ? 2.2 : 1.5; }      // far lamps: fewer, a little brighter\n#endif\n }', fragmentShader: 'varying vec3 vC; void main(){ float r = length(gl_PointCoord - .5)*2.; if (r > 1.) discard; float k = pow(1. - r, 3.)*.55 + smoothstep(.20, .05, r)*1.6; gl_FragColor = vec4(vC*k, 1.); }' }))); m.frustumCulled = false; m.renderOrder = 7; m.userData.sea = 'glow', scene.add(m);
  }
  begin() { this.n = this.n0; }
  put(x, h, z, r, g, b, s) { if (this.n >= this.N) return; const i = this.n++; this.p[i * 3] = x; this.p[i * 3 + 1] = h; this.p[i * 3 + 2] = z; this.c[i * 4] = r; this.c[i * 4 + 1] = g; this.c[i * 4 + 2] = b; this.c[i * 4 + 3] = s; }
  end(h, fov) { this.u.uPx.value = h / Math.tan(fov * Math.PI / 360) / 2; this.mesh.visible = shared.uNight.value > .02; this.g.setDrawRange(0, this.n); for (const k of ['position', 'a']) { const a = this.g.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(this.n0 * a.itemSize, (this.n - this.n0) * a.itemSize); if (this.n > this.n0) a.needsUpdate = true; } }
}
