// Veille NBILITY : monde 3D en boucle parfaite. Tout dépend de t (0..T) et se répète exactement.
import { THREE, chaine, lancer, ADD, cnv, tex, W, H } from './commun.js'; import { creerLogo } from './logo3d.js';
import { dessineTableau, SCENES, lisse } from './tableaux.js';

const T = 60, N = SCENES.length, D = 40, LONG = N * D; // 5 scènes de 9,2 s puis 14 s pour le logo
const DUREES = SCENES.map((_, i) => i < N - 1 ? 9.2 : 14), DEB = DUREES.map((_, i) => DUREES.slice(0, i).reduce((a, b) => a + b, 0)), CHOC = 3.1;
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(Math.max(36, 2 * Math.atan(15 / (2 * 9.2 * W / H)) * 180 / Math.PI), W / H, .1, 200); cam.position.set(0, 2.35, 0); cam.rotation.x = -.05;
let g = 7; const rnd = () => (g = (g * 16807) % 2147483647) / 2147483647, entre = (a, b) => a + (b - a) * rnd();

// Trajet : ralenti devant chaque tableau, accélération entre deux
const pas = 4000, profil = (duree, base, n) => { const w = u => base + (1 - base) * Math.pow(Math.cos(Math.PI * u), 2 * n), c = [0]; for (let i = 1; i <= pas; i++) c.push(c[i - 1] + w((i - .5) / pas) / pas); const k = 1 / c[pas];
  return { vmax: k * D / duree, f: u => { const x = u * pas, i = Math.min(pas - 1, Math.floor(x)); return (c[i] + (c[i + 1] - c[i]) * (x - i)) * k; }, v: u => w(u) * k * D / duree }; };
// même vitesse de pointe pour toutes les scènes, afin que les enchaînements soient continus
const P1 = profil(9.2, .052, 3); let b2 = 0; { let a = 0, z = .3; for (let i = 0; i < 40; i++) { b2 = (a + z) / 2; profil(14, b2, 7).vmax > P1.vmax ? a = b2 : z = b2; } } const PROFILS = SCENES.map((_, i) => i < N - 1 ? P1 : profil(14, b2, 7));
const DIST = 9.2; // distance caméra-tableau au milieu de la scène
const U = { cam: { value: 0 }, t: { value: 0 }, v: { value: 1 } };

// Fond : lumière bleue zénithale
{ const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { ...U, r: { value: W / H } },
    vertexShader: 'varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,.999,1.);}',
    fragmentShader: `varying vec2 q;uniform float r,t,v;void main(){vec2 p=vec2((q.x-.5)*r,1.-q.y);
      float d=length(p*vec2(.62,1.));vec3 c=vec3(.008,.017,.045)+vec3(.02,.075,.20)*exp(-d*1.9);
      float a=atan(p.x,p.y+.06);float s=.75+.25*sin(a*17.+sin(t*${(2 * Math.PI / 20).toFixed(6)})*1.3)*sin(a*7.);
      c+=vec3(.05,.24,.70)*exp(-length((p+vec2(0.,.05))*vec2(.95,1.))*4.6)*(.80+.012*v)*mix(1.,s,smoothstep(.03,.3,d));
      c+=vec3(.01,.045,.13)*exp(-pow((q.y-.44)*7.,2.))*exp(-p.x*p.x*.12);
      c*=1.-.35*smoothstep(1.0,1.9,abs(p.x));gl_FragColor=vec4(c,1.);}` })); m.frustumCulled = false; m.renderOrder = -10; S.add(m); }

// Sol : circuits imprimés + impulsions
{ const c = cnv(2048, 2048), x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 2048, 2048); x.lineCap = 'square';
  for (let i = 0; i < 430; i++) { let X = Math.round(entre(0, 128)) * 16, Y = Math.round(entre(0, 128)) * 16; const pts = [[X, Y]]; for (let j = 0; j < 4; j++) { const l = Math.round(entre(3, 22)) * 16 * (rnd() < .5 ? -1 : 1); if (rnd() < .72) Y += l; else X += l * .4; pts.push([X, Y]); }
    x.lineWidth = rnd() < .15 ? 5 : 2.2; x.strokeStyle = `rgb(${Math.round(entre(50, 210))},${Math.round(entre(0, 255))},0)`;
    for (const ox of [-2048, 0, 2048]) for (const oy of [-2048, 0, 2048]) { x.beginPath(); pts.forEach((p, k) => x[k ? 'lineTo' : 'moveTo'](p[0] + ox, p[1] + oy)); x.stroke(); x.fillStyle = x.strokeStyle; x.fillRect(pts[0][0] + ox - 5, pts[0][1] + oy - 5, 10, 10); } }
  const tx = tex(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(160, 90).rotateX(-Math.PI / 2).translate(0, 0, -42), new THREE.ShaderMaterial({ ...ADD, uniforms: { ...U, m: { value: tx } },
    vertexShader: 'varying vec3 w;uniform float cam;varying float zc;void main(){vec4 a=modelMatrix*vec4(position,1.);zc=-a.z;w=vec3(a.x,0.,a.z-cam);gl_Position=projectionMatrix*viewMatrix*a;}',
    fragmentShader: `varying vec3 w;varying float zc;uniform sampler2D m;uniform float t,v;void main(){vec4 a=texture2D(m,w.xz/10.);
      float o=fract(a.g*3.+w.z/20.+t*.2);float p=smoothstep(.86,1.,o)*step(.02,a.r);
      float fd=exp(-zc*.055)*smoothstep(1.,4.,zc)*exp(-abs(w.x)*.028);
      vec3 c=vec3(.03,.10,.42)*a.r*.8+vec3(.18,.62,1.)*a.r*p*1.5;
      float ax=exp(-abs(w.x)*9.)*(.35+.65*pow(.5+.5*sin(w.z*.6283185+t*${(2 * Math.PI / 5).toFixed(6)}),2.))*.55;c+=vec3(.35,.75,1.)*ax;
      gl_FragColor=vec4(c*fd,1.);}` })); m.renderOrder = 1; S.add(m); }

// Anneau et bras lumineux au pied de chaque tableau
const anneaux = SCENES.map((_, i) => { const u = { ...U, p: { value: 0 }, a: { value: 1 }, s: { value: i * 1.7 }, zc: { value: 0 } };
  const m = new THREE.Mesh(new THREE.PlaneGeometry(90, 26).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ ...ADD, uniforms: u,
    vertexShader: 'varying vec2 w;varying float d;void main(){w=position.xz;vec4 a=viewMatrix*modelMatrix*vec4(position,1.);d=-a.z;gl_Position=projectionMatrix*a;}',
    fragmentShader: `varying vec2 w;varying float d;uniform float p,a,s,t;
      float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);}
      float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      float sg(vec2 q,vec2 A,vec2 B){vec2 e=B-A,g=q-A;return length(g-e*clamp(dot(g,e)/dot(e,e),0.,1.));}
      void main(){vec2 q=vec2(abs(w.x),w.y);float an=atan(w.x,w.y),r=length(w*vec2(1.,1.25));
        float gr=n(vec2(an*26.,r*9.)+s)*.6+n(vec2(an*90.,r*30.))*.4;
        float e=abs(r-5.4);float tour=smoothstep(0.,.04,p*1.05-abs(an)/3.14159);
        float ring=(exp(-e*26.)*1.5+exp(-e*4.)*.22*gr+exp(-abs(r-4.95)*40.)*.3*step(.45,fract(an*9.5493)))*tour;
        float l=min(sg(q,vec2(5.5,.4),vec2(8.8,-.5)),min(sg(q,vec2(8.8,-.5),vec2(14.,1.6)),sg(q,vec2(14.,1.6),vec2(40.,4.2))));
        float l2=min(sg(q,vec2(6.2,-.9),vec2(10.4,-1.8)),sg(q,vec2(10.4,-1.8),vec2(24.,.2)));
        float av=smoothstep(0.,3.,6.+p*40.-q.x);float pu=pow(.5+.5*sin(q.x*.55-t*${(2 * Math.PI / 2.5).toFixed(6)}+s),6.);
        float st=n(vec2(q.x*3.,q.y*22.)+s);
        float arm=(exp(-l*15.)*(1.+1.3*pu)+exp(-l*2.2)*.20*st+exp(-l2*22.)*.45*st)*av*exp(-q.x*.030);
        vec3 c=vec3(.24,.66,1.)*(ring+arm)+vec3(.5,.35,.1)*0.;c+=vec3(.55,.75,.8)*(pow(max(ring,arm),2.)*.35);
        gl_FragColor=vec4(c*a*smoothstep(.8,3.5,d)*exp(-d*.02),1.);}` })); m.renderOrder = 2; m.frustumCulled = false; m.userData.u = u; S.add(m); return m; });

// Poussière de données : tirets étirés par la vitesse
{ const n = 5200, b = new THREE.InstancedBufferGeometry(); b.index = new THREE.PlaneGeometry(1, 1).index; b.attributes.position = new THREE.PlaneGeometry(1, 1).attributes.position;
  const o = new Float32Array(n * 3), k = new Float32Array(n * 3); for (let i = 0; i < n; i++) { let x, y; do { x = entre(-46, 46); y = entre(.15, 17); } while (Math.abs(x) < 5.5 && y < 5.2); o.set([x, y, entre(0, 80)], i * 3); k.set([rnd(), rnd() * rnd(), rnd()], i * 3); }
  b.setAttribute('o', new THREE.InstancedBufferAttribute(o, 3)); b.setAttribute('k', new THREE.InstancedBufferAttribute(k, 3)); b.instanceCount = n;
  const m = new THREE.Mesh(b, new THREE.ShaderMaterial({ ...ADD, uniforms: U,
    vertexShader: `attribute vec3 o,k;uniform float cam,t,v;varying float a;varying vec2 q;varying float h;void main(){q=position.xy;h=k.z;float z=-mod(o.z-cam,80.);
      vec3 p=vec3(o.x,o.y,z);float L=.05+k.x*.22;p.x+=position.x*L;p.y+=position.y*(.012+k.y*.075);p.z+=position.x*v*.05*sign(o.x);
      float d=-z;a=smoothstep(1.5,7.,d)*exp(-d*.030)*smoothstep(80.,66.,d)*(.45+.55*sin(t*${(2 * Math.PI / 6).toFixed(6)}*floor(1.+k.x*3.)+k.z*6.28));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader: 'varying float a;varying vec2 q;varying float h;void main(){float e=smoothstep(.5,.3,abs(q.x))*smoothstep(.5,.25,abs(q.y));gl_FragColor=vec4(mix(vec3(.05,.28,.75),vec3(.30,.80,1.),h)*max(a,0.)*e*.95,1.);}' })); m.frustumCulled = false; m.renderOrder = 3; S.add(m); }

// Fils de réseau
{ const P = []; for (let i = 0; i < 210; i++) { const s = rnd() < .5 ? -1 : 1; P.push([s * entre(6, 34), entre(1, 13), entre(0, 80)]); }
  const v = [], z0 = []; P.forEach((a, i) => P.slice(i + 1).forEach(b => { if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 8) { v.push(...a, ...b); const m = (a[2] + b[2]) / 2; z0.push(m, m); } }));
  const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); b.setAttribute('m', new THREE.Float32BufferAttribute(z0, 1));
  const l = new THREE.LineSegments(b, new THREE.ShaderMaterial({ ...ADD, uniforms: U, vertexShader: 'attribute float m;uniform float cam;varying float a;void main(){float z=-mod(m-cam,80.);a=smoothstep(3.,10.,-z)*smoothstep(75.,50.,-z)*exp(z*.02)*mix(.12,1.,smoothstep(.5,.95,abs(position.x)/-z));gl_Position=projectionMatrix*viewMatrix*vec4(position.xy,z-(position.z-m),1.);}', fragmentShader: 'varying float a;void main(){gl_FragColor=vec4(vec3(.10,.38,.75)*a*.55,1.);}' })); l.frustumCulled = false; l.renderOrder = 3; S.add(l); }

// Panneaux de données (sans chiffres inventés)
const panneaux = []; { const L = 512, HH = 320, noms = ['PARC MOBILE', 'CANAUX VOIX', 'CAPTEURS', 'FLUX MQTT', 'ALERTES', 'APPAREILS', 'ANALYSE', 'RÉSEAU'];
  const texs = noms.map((nom, i) => { const c = cnv(L, HH), x = c.getContext('2d'); x.strokeStyle = x.fillStyle = '#58c4ff'; x.lineWidth = 2;
    x.globalAlpha = .10; x.fillRect(0, 0, L, HH); x.globalAlpha = .55; x.strokeRect(6, 6, L - 12, HH - 12); x.globalAlpha = 1; x.lineWidth = 5; [[6, 6, 1, 1], [L - 6, 6, -1, 1], [6, HH - 6, 1, -1], [L - 6, HH - 6, -1, -1]].forEach(([X, Y, a, b]) => { x.beginPath(); x.moveTo(X + 34 * a, Y); x.lineTo(X, Y); x.lineTo(X, Y + 34 * b); x.stroke(); });
    x.font = '700 30px Nunito'; x.letterSpacing = '6px'; x.fillText(nom, 30, 54); x.fillRect(30, 70, 70, 4); x.lineWidth = 4;
    const k = i % 4; if (k === 0) for (let j = 0; j < 22; j++) { x.globalAlpha = entre(.4, 1); const h = entre(25, 175); x.fillRect(30 + j * 21, 288 - h, 13, h); }
    if (k === 1) { x.beginPath(); for (let j = 0; j <= 110; j++) { const X = 30 + j * 4.1, e = Math.sin(j / 110 * Math.PI); x[j ? 'lineTo' : 'moveTo'](X, 185 + Math.sin(j * .55) * e * 78 * Math.sin(j * .13 + i)); } x.stroke(); x.globalAlpha = .3; for (let j = 0; j < 5; j++) x.fillRect(30, 105 + j * 40, 452, 2); }
    if (k === 2) for (let j = 0; j < 3; j++) { const X = 105 + j * 151, Y = 185, a = entre(1.5, 5.6); const hx = (r, m) => { x.beginPath(); for (let q = 0; q <= 60; q++) { const t = q / 60 * m, s = Math.PI / 3, rr = r * Math.cos(s / 2) / Math.cos((t % s) - s / 2); x[q ? 'lineTo' : 'moveTo'](X + rr * Math.sin(t), Y - rr * Math.cos(t)); } x.stroke(); }; x.globalAlpha = .35; x.lineWidth = 3; hx(62, 6.283); x.globalAlpha = 1; x.lineWidth = 10; hx(52, a); }
    if (k === 3) { let y = 220; x.beginPath(); x.moveTo(30, y); for (let j = 1; j <= 14; j++) { y = Math.max(105, Math.min(280, y + entre(-55, 45))); x.lineTo(30 + j * 32, y); } x.stroke(); x.lineTo(478, 290); x.lineTo(30, 290); x.globalAlpha = .2; x.fill(); }
    return tex(c); });
  for (let i = 0; i < 150; i++) { const s = i % 2 ? 1 : -1, w = entre(1.1, 2.5), u = { ...U, m: { value: texs[Math.floor(rnd() * 8)] }, a: { value: 0 }, b: { value: 0 } };
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * .625), new THREE.ShaderMaterial({ ...ADD, side: THREE.DoubleSide, uniforms: u, vertexShader: 'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: 'varying vec2 q;uniform sampler2D m;uniform float a,b;void main(){vec4 c=vec4(0.);float r=b*.012;for(int i=0;i<9;i++){vec2 o=vec2(float(i/3)-1.,mod(float(i),3.)-1.)*r;c+=texture2D(m,q+o,b);}c/=9.;gl_FragColor=vec4(c.rgb*c.a*a,1.);}' }));
    m.position.set(s * (8.2 + 26 * Math.pow(rnd(), 1.25)), entre(1.0, 10.5), 0); m.rotation.y = -s * entre(.05, .4); m.renderOrder = 4; m.userData = { z: (i + rnd()) * LONG / 150, u, ph: rnd() * 6.283 }; S.add(m); panneaux.push(m); } }

// Tableaux : canvas redessiné à chaque image + reflet au sol
const TW = 4096, TH = 1024, LARG = 13.6, HAUT = LARG / 4, YC = 2.62;
const FS = `varying vec2 q;uniform sampler2D m;uniform float a,r,t;float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  void main(){vec2 u=q;float k=a;vec4 c;if(r>.5){float b=.006+.030*q.y;c=vec4(0.);vec2 w=vec2((n(q*vec2(70.,60.))-.5)*.0028,(n(q*vec2(120.,14.)+9.)-.5)*.030);for(int i=0;i<13;i++)c+=texture2D(m,u+w+vec2((mod(float(i),3.)-1.)*.0012,(float(i)-6.)*b*.5),2.6);c/=13.;k*=.62*(1.-smoothstep(.0,.9,q.y))*(.7+.4*n(q*vec2(110.,10.)));}else c=texture2D(m,u);gl_FragColor=vec4(c.rgb*c.a*k,r>.5?1.:c.a*k*.92);}`;
const VS = 'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
const tableaux = [0, 1].map(() => { const c = cnv(TW, TH), x = c.getContext('2d'), tx = tex(c); const u = r => ({ m: { value: tx }, a: { value: 0 }, r: { value: r }, t: U.t });
  const g1 = new THREE.PlaneGeometry(LARG, HAUT), a = new THREE.Mesh(g1, new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: u(0), vertexShader: VS, fragmentShader: FS })), b = new THREE.Mesh(g1, new THREE.ShaderMaterial({ ...ADD, side: THREE.DoubleSide, uniforms: u(1), vertexShader: VS, fragmentShader: FS }));
  a.renderOrder = 6; b.renderOrder = 1.5; b.scale.y = -1; S.add(a, b); return { c, x, tx, a, b }; });

const logo = creerLogo('Digitalisez simplement, performez durablement'); logo.racine.scale.setScalar(1.22); S.add(logo.racine);
const rendre = chaine(S, cam, [.29, .46, .50]);

const ou = t => { t = ((t % T) + T) % T; let s = N - 1; while (DEB[s] > t) s--; return [t, s, t - DEB[s]]; };
function dessine(t0) {
  const [t, s, loc] = ou(t0), u = loc / DUREES[s], x = (s + PROFILS[s].f(u)) * D; U.cam.value = x; U.t.value = t; U.v.value = PROFILS[s].v(u);
  const rel = i => { let d = (i + .5) * D + DIST - x; return ((d + LONG / 2) % LONG + LONG) % LONG - LONG / 2; }; // distance devant la caméra
  const dl = rel(N - 1), tau = s === N - 1 ? loc - CHOC : s === 0 ? loc + DUREES[N - 1] - CHOC : -9, sortie = lisse(6.4, .9, dl);
  logo.racine.position.set(0, 2.62, -dl); const p = (dl > .3 && logo.pose(tau, { ys: -1.62, sortie, reflets: [1.78, 5.2] })) || (logo.racine.visible = false, { choc: 0, secousse: [0, 0, 0] }), [sx, sy, sr] = p.secousse;
  cam.position.set(Math.sin(t / T * 4 * Math.PI) * .35 + sx * .13, 2.35 + Math.sin(t / T * 6 * Math.PI) * .10 + sy * .11, -.30 * p.choc); cam.rotation.z = Math.sin(t / T * 4 * Math.PI + 1) * .004 + sr * .008;
  anneaux.forEach((m, i) => { const d = rel(i); m.visible = d > -14 && d < 60; m.position.set(0, .01, -d - 3.6); m.userData.u.p.value = lisse(30, 11, d); m.userData.u.a.value = lisse(46, 26, d) * (i === N - 1 ? 1 + .8 * p.choc : 1); });
  tableaux.forEach((o, k) => { const i = (s + (k ? N - 1 : 0)) % N, d = rel(i), vis = i < N - 1 && d > .5 && d < 34 && (k === 0 || d < DIST); o.a.visible = o.b.visible = vis; if (!vis) return;
    const l = k ? loc + DUREES[i] : loc, q = l / DUREES[i]; dessineTableau(o.x, TW, TH, i, Math.min(1, Math.max(0, (q - .10) / .30)), l, null); o.tx.needsUpdate = true;
    const a = lisse(1.2, 5, d); o.a.position.set(0, YC, -d); o.b.position.set(0, -.92, -d); o.a.material.uniforms.a.value = a * .96; o.b.material.uniforms.a.value = a; });
  panneaux.forEach(m => { const q = m.userData; let d = q.z - x; d = ((d % LONG) + LONG) % LONG; const v = d > .8 && d < 62; m.visible = v; if (!v) return; m.position.z = -d;
    q.u.a.value = lisse(1.2, 6, d) * lisse(60, 30, d) * Math.max(lisse(.66, .92, Math.abs(m.position.x) / d), lisse(.24, .34, (m.position.y - 2.35) / d) * lisse(.15, .3, Math.abs(m.position.x) / d) * .7) * (.62 + .18 * Math.sin(t / T * 2 * Math.PI * 10 + q.ph)); q.u.b.value = d < 8 ? (8 - d) * .55 : d > 26 ? (d - 26) * .05 : 0; });
  rendre();
}
// flou de mouvement : dense pendant le choc du logo, léger ailleurs
const nb = t0 => { const [, s, l] = ou(t0), k = l - CHOC; return s === N - 1 && ((k > -1.2 && k < 1.6) || l > 11.6) ? 12 : U.v.value > 4 ? 4 : 1; };
lancer({ dessine, nb });
