// One HDR pass, small bloom, then grade: filmic tone curve, vignette, light grain, gentle edge softness at speed.
import * as THREE from 'three';
import { rich, quality } from './quality.js';
const V = 'varying vec2 vUv; void main(){ vUv = position.xy*.5+.5; gl_Position = vec4(position.xy,0.,1.); }';
const mk = (fragmentShader, uniforms) => new THREE.ShaderMaterial({ vertexShader: V, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false });
export class Post {
  constructor(r) {
    this.r = r; this.scene = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.q = new THREE.Mesh(g); this.q.frustumCulled = false; this.scene.add(this.q);
    const small = r.extensions.has('EXT_color_buffer_float') ? { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat } : { type: THREE.HalfFloatType }, o = { ...small, depthBuffer: false, generateMipmaps: false };
    this.main = new THREE.WebGLRenderTarget(4, 4, { ...small, samples: 4 });
    this.a = [0, 1, 2].map(() => new THREE.WebGLRenderTarget(4, 4, o)); this.b = [0, 1, 2].map(() => new THREE.WebGLRenderTarget(4, 4, o));
    this.down = mk(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float th; void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 d=vec2(i<2?-1.:1., (i==0||i==2)?-1.:1.); c+=min(texture2D(t,vUv+d*px).rgb, vec3(12.)); } c*=.25; float l=max(c.r,max(c.g,c.b)); c*= th>0. ? smoothstep(th*.6, th*1.8, l) : 1.; gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 0 } });
    this.blur = mk(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=texture2D(t,vUv).rgb*.227; c+=(texture2D(t,vUv+px*1.385).rgb+texture2D(t,vUv-px*1.385).rgb)*.316; c+=(texture2D(t,vUv+px*3.231).rgb+texture2D(t,vUv-px*3.231).rgb)*.0703; gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() } });
    this.fin = mk(`varying vec2 vUv; uniform sampler2D t,b0,b1,b2; uniform vec3 tone; uniform float bloom,expo,time,speed,vig,sat,con,grain; uniform vec2 px;
      vec3 curve(vec3 x){ // Hable-style shoulder with a soft toe, keeps hue in highlights
        mat3 i=mat3(.842479,.0423283,.0423756,.0784336,.878469,.0784336,.0792237,.0791661,.879143); mat3 o=mat3(1.19688,-.0528969,-.0529716,-.0980209,1.1519,-.0980434,-.0990297,-.0989612,1.15107);
        x=i*x; x=clamp((log2(max(x,1e-6))+12.47393)/16.5,0.,1.); vec3 x2=x*x,x4=x2*x2; x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;
        float l=dot(x,vec3(.2126,.7152,.0722)); x=pow(max(x,0.),vec3(con)); x=l+sat*(x-pow(l,con))+(pow(l,con)-l); x=o*x; return pow(max(x,0.),vec3(2.2)); }
      float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
      void main(){ vec2 d=vUv-.5; float r2=dot(d,d); vec3 c;
        
#if QL > 0
        vec2 ca=d*r2*.006; c=vec3(texture2D(t,vUv+ca).r, texture2D(t,vUv).g, texture2D(t,vUv-ca).b);
#else
        c=texture2D(t,vUv).rgb;
#endif

        float m=clamp((r2-.16)*speed*1.1,0.,1.); if(m>.02 && QL > 0){ vec3 s=c; for(int i=1;i<5;i++) s+=texture2D(t,vUv-d*float(i)*.011*m).rgb; c=s*.2; }
        c+=bloom*(texture2D(b0,vUv).rgb*.5+texture2D(b1,vUv).rgb*.32+(QL > 0 ? texture2D(b2,vUv).rgb*.28 : vec3(0.)));
        c*=expo*(1.-vig*smoothstep(.12,.62,r2)); c=curve(c); float gl=dot(c,vec3(.2126,.7152,.0722)); c*=mix(vec3(.95,1.,1.09), vec3(1.05,1.,.93), smoothstep(.02,.45,gl))*tone; c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));
        c+=(h(vUv*vec2(1311.,737.)+fract(time)*7.)-.5)*grain; gl_FragColor=vec4(c,1.); }`,
      { t: { value: null }, b0: { value: null }, b1: { value: null }, b2: { value: null }, bloom: { value: .16 }, expo: { value: 1 }, time: { value: 0 }, speed: { value: 0 }, vig: { value: .38 }, sat: { value: 1.12 }, con: { value: 1.27 }, grain: { value: .028 }, tone: { value: new THREE.Vector3(1, 1, 1) }, px: { value: new THREE.Vector2() } }); rich(this.fin);
  }
  smooth(n) { if (this.main.samples === n) return; this.main.samples = n; this.main.dispose(); }      // edge smoothing, fewer samples for weak phones
  size(w, h) { this.main.setSize(w, h); for (let i = 0; i < 3; i++) { const k = 4 << i; const x = Math.max(2, w / k | 0), y = Math.max(2, h / k | 0); this.a[i].setSize(x, y); this.b[i].setSize(x, y); } }
  pass(m, to) { this.q.material = m; this.r.setRenderTarget(to); this.r.render(this.scene, this.cam); }
  render(scene, cam) {
    const r = this.r; r.setRenderTarget(this.main); r.clear(); r.render(scene, cam);
    const auto = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; let src = this.main;
    if (this.fin.uniforms.bloom.value > .001) for (let i = 0; i < quality.tier.bloom; i++) {
      const d = this.down.uniforms; d.t.value = src.texture; d.px.value.set(.5 / src.width, .5 / src.height).multiplyScalar(2); d.th.value = i ? 0 : 1.5; this.pass(this.down, this.a[i]);
      const b = this.blur.uniforms; b.t.value = this.a[i].texture; b.px.value.set(1 / this.a[i].width, 0); this.pass(this.blur, this.b[i]); b.t.value = this.b[i].texture; b.px.value.set(0, 1 / this.a[i].height); this.pass(this.blur, this.a[i]); src = this.a[i];
    }
    const u = this.fin.uniforms; u.t.value = this.main.texture; [u.b0, u.b1, u.b2].forEach((x, i) => { x.value = this.a[i].texture; }); this.pass(this.fin, null); r.shadowMap.autoUpdate = auto;
  }
}
