// Fin (16:9) de la vidéo du site : logo 3D posé sur le décor vierge d'origine (M_prerender_2), choc calé sur la musique (56,04 s).
import { THREE, chaine, lancer, W, H } from './commun.js'; import { creerLogo } from './logo3d.js';
const lisse = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, DEBUT = 54.84, CHOC = 56.04, FINV = 62.8;
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(36, W / H, .1, 200);
const u = { m: { value: null }, o: { value: new THREE.Vector3() }, l: { value: new THREE.Vector3() }, v: { value: 0 }, k: { value: 1 } };
const fond = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: u, vertexShader: 'varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,.999,1.);}',
  fragmentShader: 'varying vec2 q;uniform sampler2D m;uniform vec3 o,l;uniform float v,k;void main(){vec2 p=(q-.5)/o.z+.5+o.xy;vec3 c=texture2D(m,p).rgb*1.06+l;float d=length((q-vec2(.5,.60))*vec2(1.15,2.1));c*=mix(1.,.30+.70*smoothstep(.15,.85,d),v);gl_FragColor=vec4(c*k,1.);}' })); fond.renderOrder = -10; fond.frustumCulled = false; S.add(fond);
const logo = creerLogo('Digitalisez simplement, performez durablement'); S.add(logo.racine); const rendre = chaine(S, cam, [.30, .45, .55]);
const cache = new Map(), num = t => Math.max(0, Math.min(199, Math.round((t - DEBUT) * 25)));
async function prepare(t) { const n = num(t); if (!cache.has(n)) { const i = new Image(); i.src = `decor/M_prerender_2_${String(n).padStart(5, '0')}.jpg`; await i.decode(); const x = new THREE.Texture(i); x.colorSpace = THREE.NoColorSpace; x.minFilter = THREE.LinearFilter; x.generateMipmaps = false; x.needsUpdate = true; for (const [k, v] of cache) { v.dispose(); cache.delete(k); } cache.set(n, x); }
  u.m.value = cache.get(n); const k = lisse(14, 60, n), m = lisse(54, 180, n), v = (a, b, c) => (a + (b - a) * k + (c - b) * m) / 255; u.l.value.set(v(3, 5, 6), v(2, 4, 6), v(0, 3, 4)); }
function dessine(t) { const tau = t - CHOC, d = 9.3 + 2.6 * Math.exp(-1.1 * Math.max(0, tau + 1)) - .10 * Math.max(0, tau); logo.racine.position.set(0, .62, -d);
  const p = logo.pose(tau, { ys: -1.72, reflets: [1.78, 3.56], ecart: .30, elan: .62 }) || { choc: 0, secousse: [0, 0, 0] }, [x, y, r] = p.secousse; cam.position.set(x * .16, y * .13, -.35 * p.choc); cam.rotation.z = r * .012;
  u.o.value.set(x * .007, y * .009, 1 + .022 * lisse(-.62, 0, tau) * 1 + .035 * p.choc); u.v.value = lisse(-.62, .6, tau) * .85; u.k.value = 1 + .30 * p.choc - .25 * lisse(-.62, 0, tau) * (tau < 0 ? 1 : 0); rendre(1 - lisse(FINV - .75, FINV - .05, t)); }
lancer({ dessine, prepare, nb: t => t - CHOC < -1 ? 1 : t - CHOC < 1.6 ? 14 : 2 });
