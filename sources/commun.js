// Socle commun : rendu, halo, flou de mouvement (sous-images accumulées), conversion YUV et envoi à ffmpeg.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
export { THREE };
const Q = new URLSearchParams(location.search); export const W = +Q.get('w') || 3840, H = +Q.get('h') || 1080;
THREE.ColorManagement.enabled = false;
export const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
R.outputColorSpace = THREE.LinearSRGBColorSpace; R.setPixelRatio(1); R.setSize(W, H, false); R.autoClear = true; document.body.appendChild(R.domElement); R.domElement.style.cssText = 'width:100vw;display:block';
await Promise.all([800, 700, 600].map(g => document.fonts.load(g + ' 40px Nunito')));
export const ADD = { transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending };
export const cnv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
export const tex = c => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 16; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; };

export function chaine(S, cam, halo) {
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }), E = new EffectComposer(R, rt); E.setPixelRatio(1); E.setSize(W, H);
  E.addPass(new RenderPass(S, cam)); E.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), ...halo));
  const f = new ShaderPass({ uniforms: { tDiffuse: { value: null }, g: { value: 0 }, f: { value: 1 } }, vertexShader: 'varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `varying vec2 q;uniform sampler2D tDiffuse;uniform float g,f;float h(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
      void main(){vec3 c=texture2D(tDiffuse,q).rgb;float m=max(c.r,max(c.g,c.b));float k=m<.75?m:.75+.25*(1.-exp(-(m-.75)*3.));c*=k/max(m,1e-4);c=mix(c,vec3(1.),smoothstep(1.4,4.,m)*.85);c*=f;
      vec2 p=gl_FragCoord.xy+g*vec2(37.,17.);c+=(h(p)+h(p+71.)-1.)*1.6/255.;gl_FragColor=vec4(c,1.);}` }); f.renderToScreen = true; E.addPass(f);
  let n = 0; return (gain = 1) => { f.uniforms.g.value = n++ % 61; f.uniforms.f.value = gain; R.setRenderTarget(null); E.render(); };
}

// dessine(t) rend une image instantanée ; nb(t) = nombre de sous-images ; prepare(t) = chargements éventuels
export function lancer({ dessine, nb = () => 1, prepare = async () => {} }) {
  const cop = new THREE.FramebufferTexture(W, H); cop.minFilter = cop.magFilter = THREE.NearestFilter; const O = { depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter };
  const acc = new THREE.WebGLRenderTarget(W, H, { ...O, type: THREE.HalfFloatType }), yrt = new THREE.WebGLRenderTarget(W / 4, H * 1.5, O), yc = new THREE.Camera();
  const passe = (u, fs, o = {}) => { const s = new THREE.Scene(), m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: u, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: fs, ...o })); m.frustumCulled = false; s.add(m); return s; };
  const uk = { m: { value: cop }, k: { value: 1 } }, sAcc = passe(uk, 'uniform sampler2D m;uniform float k;out vec4 o;void main(){o=vec4(texelFetch(m,ivec2(gl_FragCoord.xy),0).rgb*k,1.);}', { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor });
  const sVoir = passe({ m: { value: acc.texture } }, 'uniform sampler2D m;out vec4 o;void main(){o=vec4(texelFetch(m,ivec2(gl_FragCoord.xy),0).rgb,1.);}');
  const sYuv = passe({ m: { value: acc.texture } }, `precision highp int;uniform sampler2D m;out vec4 o;const int W=${W},H=${H};vec3 px(int x,int y){return clamp(texelFetch(m,ivec2(x,H-1-y),0).rgb,0.,1.);}
    float Y(vec3 c){return (16.+219.*dot(c,vec3(.2126,.7152,.0722)))/255.;}
    float C(int i){int n=W*H/4;bool v=i>=n;if(v)i-=n;int x=(i%(W/2))*2,y=(i/(W/2))*2;vec3 c=(px(x,y)+px(x+1,y)+px(x,y+1)+px(x+1,y+1))*.25;float l=dot(c,vec3(.2126,.7152,.0722));return (128.+224.*(v?(c.r-l)/1.5748:(c.b-l)/1.8556))/255.;}
    void main(){ivec2 p=ivec2(gl_FragCoord.xy);if(p.y<H){o=vec4(Y(px(p.x*4,p.y)),Y(px(p.x*4+1,p.y)),Y(px(p.x*4+2,p.y)),Y(px(p.x*4+3,p.y)));}else{int i=(p.y-H)*W+p.x*4;o=vec4(C(i),C(i+1),C(i+2),C(i+3));}}`);
  const ton = new THREE.Color(0, 0, 0);
  const image = async (t, ips = 60) => { await prepare(t); const n = nb(t); R.setRenderTarget(acc); R.setClearColor(ton, 0); R.clear(); R.autoClear = false; uk.k.value = 1 / n;
    for (let k = 0; k < n; k++) { R.autoClear = true; dessine(t + (n > 1 ? ((k + .5) / n - .5) * .55 / ips : 0)); R.setRenderTarget(null); R.copyFramebufferToTexture(cop); R.autoClear = false; R.setRenderTarget(acc); R.render(sAcc, yc); } R.autoClear = true; };
  window.image = async (t, ips) => { await image(t, ips); R.setRenderTarget(null); R.render(sVoir, yc); };
  const buf = new Uint8Array(W * H * 1.5);
  window.envoie = async (a, b, ips) => { const ws = new WebSocket('ws://' + location.host); await new Promise(r => ws.onopen = r); let file = 0, rv = null; ws.onmessage = () => { file--; if (rv) { rv(); rv = null; } };
    for (let i = a; i < b; i++) { await image(i / ips, ips); R.setRenderTarget(yrt); R.render(sYuv, yc); R.readRenderTargetPixels(yrt, 0, 0, W / 4, H * 1.5, buf); ws.send(buf); file++; while (file > 2) await new Promise(r => rv = r); } while (file) await new Promise(r => rv = r); ws.close(); };
  const gl = R.getContext(), d = gl.getExtension('WEBGL_debug_renderer_info'); window.GPU = d ? gl.getParameter(d.UNMASKED_RENDERER_WEBGL) : '?'; window.PRET = true;
}
