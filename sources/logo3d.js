// Logo NBILITY en volume. tau = secondes par rapport au CHOC (tau = 0).
import { THREE, ADD, cnv, tex } from './commun.js';
const cl = x => Math.min(1, Math.max(0, x)), li = (a, b, x) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const ORANGE = new THREE.Color(.957, .478, .122), BLANC = new THREE.Color(.86, .94, .98), LARG = 6.72;
let g = 11; const rnd = () => (g = (g * 16807) % 2147483647) / 2147483647, entre = (a, b) => a + (b - a) * rnd();

// Tracés officiels : symbole (relevé sur le logo V2) et lettres du mot NBILITY
const S1 = [[508, 204], [676, 45], [676, 376], [508, 376]], S2 = [[710, 209], [886, 209], [886, 371], [710, 529]];
const LET = [
  'M8,8 L85,8 L272,316 L272,8 L343,8 L343,417 L263,417 L80,122 L80,417 L8,417 Z',
  'M408,8 L585,8 C660,8 697,50 697,108 C697,150 675,182 641,196 C690,210 717,248 717,297 C717,375 660,417 585,417 L408,417 Z|M477,64 L560,64 C605,64 625,85 625,120 C625,155 605,177 560,177 L477,177 Z|M477,235 L575,235 C620,235 640,258 640,297 C640,338 618,360 575,360 L477,360 Z',
  'M774,8 L849,8 L849,417 L774,417 Z', 'M918,8 L991,8 L991,360 L1183,360 L1183,417 L918,417 Z', 'M1227,8 L1302,8 L1302,417 L1227,417 Z',
  'M1350,8 L1657,8 L1657,69 L1533,69 L1533,417 L1458,417 L1458,69 L1350,69 Z', 'M1664,8 L1747,8 L1858,190 L1982,8 L2066,8 L1896,250 L1896,417 L1818,417 L1818,250 Z'];
const ks = 2 / 484, kl = .94 / 409, x0 = -LARG / 2, xl = x0 + 378 * ks + .40;
const chemin = (d, C) => { const p = new C(); d.trim().split(/\s+(?=[MLCZ])|\s+/).join(' ').replace(/([MLC])\s*/g, ' $1 ').trim().split(/\s+/).reduce((e, m) => { if (/[MLCZ]/.test(m)) { e.c = m; e.b = []; return e; } const [X, Y] = m.split(',').map(Number); e.b.push(xl + (X - 8) * kl, .35 + .47 - (Y - 8) * kl); if (e.c === 'M') { p.moveTo(...e.b); e.b = []; } else if (e.c === 'L') { p.lineTo(...e.b); e.b = []; } else if (e.c === 'C' && e.b.length === 6) { p.bezierCurveTo(...e.b); e.b = []; } return e; }, {}); return p; };
const formes = [S1, S2].map(P => { const s = new THREE.Shape(); P.forEach(([X, Y], i) => s[i ? 'lineTo' : 'moveTo'](x0 + (X - 508) * ks, 1.35 - (Y - 45) * ks)); return s; })
  .concat(LET.map(d => { const [a, ...t] = d.split('|'); const s = chemin(a, THREE.Shape); s.holes = t.map(h => chemin(h, THREE.Path)); return s; }));

const VS = `uniform vec3 c;varying vec3 n,p,g0,w;varying float fa;void main(){fa=normal.z;g0=position+c;vec4 a=modelViewMatrix*vec4(position,1.);p=a.xyz;n=normalMatrix*normal;w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*a;}`;
const FS = `uniform vec3 base;uniform float ec,re,mir,yF,op,tau;varying vec3 n,p,g0,w;varying float fa;
  float bande(float x,float l){return exp(-x*x/(l*l));}
  void main(){vec3 N=normalize(n)*(mir>.5?-1.:1.);if(!gl_FrontFacing&&mir<.5)N=-N;vec3 v=normalize(-p),r=reflect(-v,N);
    vec3 env=vec3(.05,.22,.62)*pow(max(r.y,0.),2.)*1.5+vec3(.75,.92,1.)*bande(r.y-.55+r.x*.25,.10)*1.3+vec3(.35,.65,1.)*bande(r.x-.78,.12)*.9+vec3(.30,.55,1.)*bande(r.x+.80,.10)*.9;
    float face=smoothstep(.93,.99,abs(fa));vec3 cf=base*(.80+.16*(g0.y-.35)+.10*bande(r.y-.1-r.x*.5,.22));
    vec3 co=base*.30+env*(.45+.55*base);float fr=pow(1.-abs(dot(N,v)),3.);co+=vec3(.12,.35,.8)*fr*.6;
    vec3 col=mix(co,cf,face);
    float s=g0.x*.92+g0.y*.38-re;col+=vec3(1.,.98,.94)*(bande(s,.14)*.62+bande(s+.38,.045)*.35)*mix(.55,1.,face);
    col+=ec>0.?mix(base,vec3(.8,.95,1.),.35)*ec:col*ec;
    if(mir>.5){float h=(yF-w.y);col*=.40*exp(-h*1.05)*step(0.,h);}
    gl_FragColor=vec4(col*op,mir>.5?1.:op);}`;

export function creerLogo(slogan) {
  const G = new THREE.Group(), M = new THREE.Group(), U = { re: { value: -9 }, tau: { value: 0 }, op: { value: 1 }, el: { value: 1.15 }, yF: { value: 0 } };
  const pieces = formes.map((s, i) => { const geo = new THREE.ExtrudeGeometry(s, { depth: i < 2 ? .34 : .20, bevelEnabled: true, bevelThickness: .035, bevelSize: .016, bevelOffset: -.016, bevelSegments: 3, curveSegments: 24 }); geo.computeBoundingBox(); const c = geo.boundingBox.getCenter(new THREE.Vector3()); geo.translate(-c.x, -c.y, -c.z);
    const u = { ...U, c: { value: c }, base: { value: i ? BLANC : ORANGE }, ec: { value: 0 } };
    const a = new THREE.Mesh(geo, new THREE.ShaderMaterial({ uniforms: { ...u, mir: { value: 0 } }, vertexShader: VS, fragmentShader: FS, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }));
    const b = new THREE.Mesh(geo, new THREE.ShaderMaterial({ uniforms: { ...u, mir: { value: 1 } }, vertexShader: VS, fragmentShader: FS, transparent: true, depthTest: true, blending: THREE.AdditiveBlending }));
    a.renderOrder = 20; b.renderOrder = 8; a.frustumCulled = b.frustumCulled = false; G.add(a); M.add(b); return { a, b, c, u, axe: i < 2 ? 0 : i - 2, r: [entre(-1, 1), entre(-1, 1), entre(-1, 1)] }; });
  // Slogan
  const c = cnv(4096, 320), x = c.getContext('2d'); { let f = 200, e; do { f -= 2; x.font = `700 ${f}px Nunito`; x.letterSpacing = (e = f * .075) + 'px'; } while (x.measureText(slogan).width - e > 4040); x.fillStyle = '#fff'; x.textBaseline = 'middle'; x.fillText(slogan, (4096 - x.measureText(slogan).width + e) / 2, 165); }
  const ts = tex(c), us = { ...U, m: { value: ts }, p: { value: 0 } }, gs = new THREE.PlaneGeometry(LARG * 4096 / 4040, LARG * 320 / 4040);
  const ms = mir => new THREE.Mesh(gs, new THREE.ShaderMaterial({ ...ADD, side: THREE.DoubleSide, uniforms: { ...us, mir: { value: mir } }, vertexShader: 'varying vec2 q;varying vec3 w;void main(){q=uv;w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 q;varying vec3 w;uniform sampler2D m;uniform float p,mir,yF,re,op;void main(){float a=texture2D(m,q,mir*1.5).a;float f=p*1.25-q.x;float k=smoothstep(0.,.12,f);float tete=exp(-pow((f-.03)*22.,2.))*step(.001,p)*step(p,.999);float s=(q.x-.5)*${LARG.toFixed(2)}*.92-.42-re;
      vec3 c=vec3(.50,.88,1.)*a*k*(.92+.9*exp(-s*s*9.))+vec3(.55,.85,1.)*tete*(a*1.6+.10*exp(-pow((q.y-.5)*5.,2.)));if(mir>.5){float h=yF-w.y;c*=.34*exp(-h*1.1)*step(0.,h);}gl_FragColor=vec4(c*op,1.);}` }));
  const s1 = ms(0), s2 = ms(1); s1.position.set(0, -1.06, .1); s2.position.copy(s1.position); s1.renderOrder = 21; s2.renderOrder = 8; G.add(s1); M.add(s2);

  // Effets : rayons, onde de choc, éclat, éclairs horizontaux
  const FX = new THREE.Group(), quad = (w, h, fs, o, u = {}) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ ...ADD, uniforms: { ...U, k: { value: 0 }, ...u }, vertexShader: 'varying vec2 q;void main(){q=(uv-.5)*2.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 q;uniform float k,tau,op;
    float h1(float x){return fract(sin(x*91.7)*4375.5);}float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f);}
    void main(){vec3 c=vec3(0.);${fs}gl_FragColor=vec4(c*op,1.);}` })); m.renderOrder = o; m.frustumCulled = false; FX.add(m); return m; };
  const rayons = quad(26, 26, `float r=length(q),a=atan(q.y,q.x);float s=pow(n1(a*11.+tau*.35+40.),3.)*.8+pow(n1(a*27.-tau*.5+90.),4.)*.7;c=vec3(.16,.48,1.)*s*exp(-r*3.4)*smoothstep(1.,.6,r)*k+vec3(.05,.20,.55)*exp(-r*r*14.)*k*.8;`, 5);
  const onde = quad(30, 30, `float r=length(q),a=atan(q.y,q.x);float R=.95*(1.-exp(-2.6*tau));float d=(r-R);float s=.55+.45*n1(a*14.+3.)*n1(a*41.);c=vec3(.35,.75,1.)*(exp(-d*d*9000.)*.95+exp(-abs(d)*30.)*step(d,0.)*.20)*s*exp(-tau*2.9)*step(0.,tau);`, 6);
  const sol = quad(34, 34, `float r=length(q);float R=.95*(1.-exp(-1.9*tau));float d=r-R;float R2=.95*(1.-exp(-1.2*max(0.,tau-.12)));float e=r-R2;c=vec3(.25,.65,1.)*(exp(-d*d*2600.)*.95+exp(-e*e*5200.)*.5+exp(-abs(d)*16.)*step(d,0.)*.14)*exp(-tau*1.7)*step(0.,tau);`, 5); sol.rotation.x = -Math.PI / 2;
  const eclat = quad(34, 5, `float y=abs(q.y),x=abs(q.x);c=(vec3(.75,.92,1.)*exp(-y*y*3500.)*exp(-x*3.)*1.6+vec3(.15,.45,1.)*exp(-y*26.)*exp(-x*2.4)*.7)*k;float r=length(q*vec2(6.8,1.));c+=vec3(.9,.97,1.)*exp(-r*r*26.)*k*1.2;`, 24);
  const flash = quad(60, 60, `float r=length(q);c=mix(vec3(.35,.70,1.),vec3(1.),exp(-r*12.))*exp(-r*7.)*k;`, 25);
  const [xc, yc] = [x0 + 189 * ks, .35]; for (const m of [rayons, onde, eclat, flash]) m.position.set(xc, yc, .3); rayons.position.set(-.6, yc, -.8);

  // Particules : aspirées avant le choc, projetées après
  const N = 2600, b = new THREE.InstancedBufferGeometry(), pl = new THREE.PlaneGeometry(1, 1); b.index = pl.index; b.attributes.position = pl.attributes.position; const V = new Float32Array(N * 3), A = new Float32Array(N * 4);
  for (let i = 0; i < N; i++) { const th = rnd() * 6.283, cz = entre(-.75, .95), s = Math.sqrt(1 - cz * cz), v = 3 + 25 * Math.pow(rnd(), 2.2); V.set([Math.cos(th) * s * v, Math.sin(th) * s * v * .8 + 1.2, cz * v * .75], i * 3); A.set([entre(.45, 2.6), rnd(), entre(.008, .026), rnd()], i * 4); }
  b.setAttribute('v0', new THREE.InstancedBufferAttribute(V, 3)); b.setAttribute('a0', new THREE.InstancedBufferAttribute(A, 4)); b.instanceCount = N;
  const part = new THREE.Mesh(b, new THREE.ShaderMaterial({ ...ADD, uniforms: { ...U, y0: { value: -1.7 } }, vertexShader: `attribute vec3 v0;attribute vec4 a0;uniform float tau,y0,el;varying float a;varying vec3 col;varying vec2 q;
    vec3 P(float t){if(t<0.){float k=clamp(-t/(.55+a0.x*.45),0.,1.);return normalize(v0)*(.15+11.*k*k*(.4+a0.y));}vec3 p=v0*(1.-exp(-2.9*t))/2.9+vec3(0.,-1.9*t*t,0.);if(p.y<y0)p.y=y0+(y0-p.y)*.28;return p;}
    void main(){q=position.xy;vec3 p=P(tau),p2=P(tau-(tau<0.?-.035:.030));if(tau>=0.&&tau<.03)p2=vec3(0.);vec4 A=modelViewMatrix*vec4(p,1.),B=modelViewMatrix*vec4(p2,1.);vec2 d=A.xy-B.xy;float L=length(d);vec2 u=L>1e-5?d/L:vec2(1.,0.);
      vec4 m=mix(B,A,position.x+.5);m.xy+=u*position.x*a0.z*2.+vec2(-u.y,u.x)*position.y*a0.z*(tau<0.?.8:1.3);gl_Position=projectionMatrix*m;
      bool av=tau<0.;a=av?smoothstep(-el,-el*.35,tau)*step(a0.y,.45)*smoothstep(0.,.2,-tau/(.55+a0.x*.45))*step(-tau,.55+a0.x*.45)*.8:pow(max(0.,1.-tau/a0.x),1.6)*(.7+.3*sin(tau*40.+a0.w*50.))*1.5;a*=smoothstep(.6,2.2,-m.z);
      col=av?vec3(.30,.72,1.):mix(a0.w<.42?vec3(1.,.50,.13):vec3(.45,.82,1.),vec3(1.),exp(-tau*5.)*.8);}`,
    fragmentShader: 'varying float a;varying vec3 col;varying vec2 q;uniform float op;void main(){float e=smoothstep(.5,.0,abs(q.y))*smoothstep(-.5,.4,q.x)*smoothstep(.5,.42,q.x);gl_FragColor=vec4(col*a*e*op*1.25,1.);}' })); part.frustumCulled = false; part.renderOrder = 23; part.position.set(xc + .07, yc, .25); FX.add(part);

  const racine = new THREE.Group(); racine.add(M, G, FX); M.scale.y = -1;
  // ys : hauteur (repère du logo) du miroir au sol ; sortie 0..1 : le logo s'ouvre et la caméra passe au travers
  function pose(tau, { ys = -1.55, sortie = 0, reflets = [1.78, 3.56, 7.12], ecart = 1, elan = 1.15 } = {}) {
    racine.visible = tau > -1.3; if (!racine.visible) return; U.tau.value = tau; U.el.value = elan; U.op.value = 1 - li(.72, 1, sortie);
    racine.updateMatrixWorld(true); U.yF.value = new THREE.Vector3(0, ys, 0).applyMatrix4(racine.matrixWorld).y; M.position.y = 2 * ys;
    const apres = Math.max(0, tau), am = Math.exp(-5.2 * apres);
    for (const o of [G, M]) { o.rotation.y = -.30 * Math.exp(-1.5 * apres) * li(-.2, 0, tau) + .10 * Math.sin(apres * .55) * li(.5, 2, tau); o.rotation.x = (o === M ? -1 : 1) * .05 * Math.sin(apres * .42 + .6) * li(.5, 2, tau); }
    pieces.forEach((q, i) => { let X = q.c.x, Y = q.c.y, Z = q.c.z - .17, rx = 0, ry = 0, rz = 0, e = 0, vis = true;
      if (i < 2) { const s = i ? 1 : -1, k = cl((tau + elan) / elan), d = 1 - Math.pow(k, 2.3); vis = tau > -elan; // trajectoires croisées, accélération jusqu'au choc
        X += (elan > 1 ? s * 6 * Math.pow(d, 8) : 0) + s * 5.6 * d * (s < 0 ? ecart : 1) + s * (s < 0 ? ecart : 1) * Math.sin(d * 3.1) * 1.3; Y += (s < 0 ? -.35 : -1.5) * d; Z += 5.8 * d; rx = s * d * 5.2; ry = -s * d * 7.5; rz = s * d * 2.6;
        if (tau > 0) { const rb = Math.exp(-7.5 * tau) * Math.sin(tau * 24); X += s * .16 * rb; Y += -s * .10 * rb; ry += s * .28 * rb; } e = tau > 0 ? 1.0 * Math.exp(-9 * tau) : .22; }
      else { const t0 = .16 + (i - 2) * .085, D = .26, k = cl((tau - t0) / D), d = 1 - k * k * k; vis = tau > t0; // lettres plaquées une à une
        Z += 5.6 * d; X += (q.c.x - xc) * .22 * d; Y += q.r[1] * .9 * d; rx = q.r[0] * 1.6 * d; ry = q.r[2] * 2.2 * d; const u = tau - t0 - D; if (u > 0) { const rb = Math.exp(-9 * u) * Math.sin(u * 30); Z -= .30 * rb; rx += .16 * rb; e = .85 * Math.exp(-8 * u); } else e = -.25 * d; }
      if (sortie > 0) { const s2 = sortie * sortie; X += (X + (i < 2 ? -2.4 + i * .8 : .6)) * s2 * 1.5; Y += (i % 2 ? -1 : 1) * s2 * 2.0 + (Y - .35) * s2 * 1.5; rz += (i % 2 ? 1 : -1) * s2 * .8; ry += q.r[0] * s2 * 1.4; }
      for (const m of [q.a, q.b]) { m.visible = vis; m.position.set(X, Y, Z); m.rotation.set(rx, ry, rz); } q.u.ec.value = e; });
    let re = -9; for (const r of reflets) if (tau > r - .15 && tau < r + 1.1) re = -4.6 + (tau - r + .15) / 1.0 * 9.2; U.re.value = re;
    us.p.value = li(.95, 1.72, tau) * .999 + (tau > 1.72 ? .01 : 0); s1.visible = s2.visible = tau > .9;
    s1.scale.setScalar(1 + sortie * .8); 
    rayons.material.uniforms.k.value = (tau < 0 ? li(-elan, 0, tau) * .16 : .42 * Math.exp(-2.6 * tau) + .055); rayons.material.uniforms.k.value *= 1 - sortie;
    onde.visible = sol.visible = tau >= 0 && tau < 3.2; sol.position.set(xc * .4, ys, 0);
    let ek = tau > 0 ? 1.05 * Math.exp(-4.2 * tau) : .35 * Math.pow(li(-elan, 0, tau), 3); for (const r of reflets) ek += .16 * Math.exp(-Math.pow((tau - r - .45) / .22, 2)); eclat.material.uniforms.k.value = ek * (1 - sortie);
    flash.material.uniforms.k.value = tau > -.02 ? .40 * Math.exp(-15 * apres) : 0; part.visible = tau < 2.6; part.material.uniforms.y0.value = ys - yc;
    return { choc: am * li(0, .05, tau), secousse: secousse(tau) };
  }
  return { racine, pose };
}
// Secousse de caméra : forte au choc, petits coups à chaque lettre
export function secousse(tau) { let x = 0, y = 0, r = 0; const add = (t, k) => { if (t > 0 && t < 1.4) { const e = k * Math.exp(-5.5 * t) * Math.min(1, t / .03); x += e * Math.sin(t * 71 + k); y += e * Math.sin(t * 83 + 1.3); r += e * Math.sin(t * 59 + .7); } }; add(tau, 1); for (let i = 0; i < 7; i++) add(tau - .42 - i * .085, .13); return [x, y, r]; }
