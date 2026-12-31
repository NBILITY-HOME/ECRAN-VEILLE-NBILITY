"""Fabrique les images animées de la page GitHub (README.md et README.en.md), dans vitrine/images.
Tout le texte est converti en tracés : GitHub n'autorise ni police externe ni script dans une image SVG.
Lancer : python3 vitrine/fabriquer.py   (demande python3-fonttools)"""
import pathlib, re, sys, xml.etree.ElementTree as ET
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); import gestes, icones
SORTIE = D/'images'; NS = 'http://www.w3.org/2000/svg'
NUIT, PANNEAU, NEON, GLACE, OR = '#040A1C', '#061842', '#58C4FF', '#DCEFFF', '#F47A1F'

# ---- texte en tracés
def police(nom):
    f = TTFont(D.parent/'application/polices'/f'NunitoNBILITY-{nom}.ttf'); return f.getGlyphSet(), f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
P = {600: police('SemiBold'), 700: police('Bold'), 800: police('ExtraBold')}
def large(t, taille, gras): _, c, h, u = P[gras]; return sum(h[c[ord(x)]][0] for x in t)*taille/u
def T(t, x, y, taille, gras=700, c='#fff', a='start', extra=''):
    gl, cm, hm, u = P[gras]; e = taille/u; x -= {'start': 0, 'middle': .5, 'end': 1}[a]*large(t, taille, gras); d = []
    for ch in t:
        n = cm[ord(ch)]; p = SVGPathPen(gl, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); gl[n].draw(TransformPen(p, (e, 0, 0, -e, x, y))); d.append(p.getCommands()); x += hm[n][0]*e
    return f'<path {extra} fill="{c}" d="{"".join(d)}"/>'
def lignes(tt, x, y, taille, pas, *k, **kk): return ''.join(T(t, x, y+i*pas, taille, *k, **kk) for i, t in enumerate(tt))
def traces(svg):
    """remplace les <text> d'un dessin par des tracés, en gardant leur classe d'animation"""
    r = ET.fromstring(f'<g xmlns="{NS}">{svg}</g>'); ET.register_namespace('', NS)
    def va(e, h):
        h = {**h, **{k: e.get(k) for k in ('font-size', 'font-weight', 'text-anchor', 'fill') if e.get(k)}}
        for i, f in enumerate(list(e)):
            if f.tag.endswith('}text'):
                g = {**h, **f.attrib}; cl = f'class="{f.get("class")}"' if f.get('class') else ''
                e[i] = ET.fromstring(T(f.text, float(g['x']), float(g['y']), float(g['font-size']), int(g['font-weight']), g['fill'], g.get('text-anchor', 'start'), f'xmlns="{NS}" '+cl))
            else: va(f, h)
    va(r, {}); return re.sub(r' xmlns(:\w+)?="[^"]*"', '', ET.tostring(r, encoding='unicode'))

# ---- décor de l'application : lueur, sol en perspective, coins lumineux
def sol(w, h, f=.36):
    y0 = h*(1-f); n = 9
    d = ''.join(f'M0 {y0+(h-y0)*(k/n)**2:.1f}H{w}' for k in range(1, n+1))+''.join(f'M{w/2+k*w*.034:.1f} {y0:.1f}L{w/2+k*w*.19:.1f} {h}' for k in range(-15, 16))
    return f'<path d="{d}" fill="none" stroke="#2F6FE0" stroke-opacity=".38" mask="url(#fondu)"/>'
def panneau(w, h, corps, css='', titre='', desc=''):
    c, m = 34, 9
    coins = ''.join(f'<path class="coin" style="--dx:{dx*16}px;--dy:{dy*16}px" d="M{x} {y+sy*c}V{y}H{x+sx*c}"/>' for x, y, sx, sy, dx, dy in ((m, m, 1, 1, 1, 1), (w-m, m, -1, 1, -1, 1), (m, h-m, 1, -1, 1, -1), (w-m, h-m, -1, -1, -1, -1)))
    ecrit(titre, f'<svg xmlns="{NS}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{desc}</title><defs><radialGradient id="lueur" cx=".62" cy="0" r=".95"><stop offset="0" stop-color="#15409E"/><stop offset=".5" stop-color="#08205A"/><stop offset="1" stop-color="{NUIT}"/></radialGradient>'
     f'<linearGradient id="deg" x1="0" x2="0" y1="0" y2="1"><stop offset=".62" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="fondu"><rect width="{w}" height="{h}" fill="url(#deg)"/></mask><linearGradient id="ciel" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#0E3FA6"/><stop offset="1" stop-color="#4FB9F5"/></linearGradient>'
     f'<radialGradient id="scene" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#1A52C8"/><stop offset=".6" stop-color="#071B4E"/><stop offset="1" stop-color="{NUIT}"/></radialGradient></defs>'
     f'<style>@keyframes coin{{0%{{transform:translate(var(--dx),var(--dy));opacity:0}}100%{{transform:none;opacity:1}}}}.coin{{fill:none;stroke:{NEON};stroke-width:3;animation:coin .9s cubic-bezier(.16,1,.3,1) both}}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
     f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="6" fill="url(#lueur)" stroke="#2B66C9" stroke-opacity=".55"/>{sol(w, h)}{coins}{corps}</svg>')
def ecrit(nom, t): ET.fromstring(t); (SORTIE/f'{nom}.svg').write_text(t); print(f'{nom:28} {len(t)//1024+1} Ko')
LOGO = re.sub(r'^<svg[^>]*>|</svg>\s*$', '', (D.parent/'application/app/logo.svg').read_text().strip())
def logo(x, y, e): return f'<g transform="translate({x} {y}) scale({e})">{LOGO}</g>'
neon = icones.neon

# ---- 1. l'ouverture : un écran 32:9 vit sa journée en 14 s
CSS_ECRAN = '''.bur,.nui{opacity:0}.bur{animation:bur 14s linear infinite}.vid{animation:vid 14s linear infinite}.nui{animation:nui 14s linear infinite}
@keyframes bur{0%,26%{opacity:1}30%,94%{opacity:0}98%,100%{opacity:1}}@keyframes vid{0%,26%{opacity:0}30%,72%{opacity:1}76%,100%{opacity:0}}@keyframes nui{0%,72%{opacity:0}76%,94%{opacity:1}98%,100%{opacity:0}}
.cur{animation:cur 14s ease-in-out infinite}@keyframes cur{0%{transform:translate(-120px,20px)}10%,90%{transform:none}96%{transform:translate(-40px,-14px)}100%{transform:translate(-120px,20px)}}
.log{transform-box:fill-box;transform-origin:center;animation:log 14s cubic-bezier(.16,1,.3,1) infinite}@keyframes log{0%,28%{transform:scale(.8)}42%,100%{transform:none}}
.ann{transform-box:fill-box;transform-origin:center;animation:ann 3.5s ease-in-out infinite}@keyframes ann{0%,100%{transform:scale(.93)}50%{transform:scale(1.05)}}
.lum{animation:lum 14s ease-in-out infinite}@keyframes lum{0%,26%{opacity:.25}34%,70%{opacity:1}78%,94%{opacity:.12}100%{opacity:.25}}
.poi{animation:poi 7s linear infinite}@keyframes poi{0%{transform:translateX(0);opacity:0}15%,85%{opacity:.9}100%{transform:translateX(-90px);opacity:0}}
.et1,.et3{opacity:.62}.et1{animation:et1 14s linear infinite}.et2{animation:et2 14s linear infinite}.et3{animation:et3 14s linear infinite}
@keyframes et1{0%,26%{opacity:1}30%,94%{opacity:.62}98%,100%{opacity:1}}@keyframes et2{0%,26%{opacity:.62}30%,72%{opacity:1}76%,100%{opacity:.62}}@keyframes et3{0%,72%{opacity:.62}76%,94%{opacity:1}98%,100%{opacity:.62}}
.rail{transform-box:fill-box;transform-origin:0 50%;animation:rail 14s linear infinite}@keyframes rail{0%{transform:scaleX(0)}100%{transform:none}}'''
def ecran(x, y, w):
    h = w*9/32; e = w/560
    bur = ('<rect width="560" height="157.500" fill="url(#ciel)"/><rect x="44" y="20" width="220" height="104" rx="5" fill="#fff"/><path d="M44 25a5 5 0 0 1 5-5h210a5 5 0 0 1 5 5v9H44Z" fill="#DCEBFB"/><circle cx="54" cy="27" r="2.500" fill="#F47A1F"/><circle cx="62" cy="27" r="2.500" fill="#9DB9DC"/>'
      '<path d="M60 52h84" stroke="#1557D6" stroke-width="7" stroke-linecap="round"/><path d="M60 70h186M60 82h170M60 94h180M60 106h120" stroke="#C5D6EC" stroke-width="4" stroke-linecap="round"/><rect x="288" y="30" width="228" height="96" rx="5" fill="#fff"/><path d="M314 112V84M334 112V66M354 112V76M374 112V52" stroke="#2F8DFF" stroke-width="12"/>'
      '<circle cx="458" cy="80" r="24" fill="none" stroke="#DCEBFB" stroke-width="11"/><circle cx="458" cy="80" r="24" fill="none" stroke="#F47A1F" stroke-width="11" stroke-dasharray="98 160"/><path d="M0 143h560v14.500H0Z" fill="#06163E"/><path d="M12 147h7v7h-7ZM25 147h7v7h-7ZM38 147h7v7h-7Z" fill="#7FB9F5"/><path class="cur" d="M392 86v20l5-4 4 8 4-2-4-8 7-1Z" fill="#fff" stroke="#040A1C" stroke-width="1.500"/>')
    pts = ''.join(f'<path class="poi" style="animation-delay:-{i*.9:.1f}s" d="M{70+i*67} {16+(i*37)%70}h{7+i%3*4}" stroke="{OR if i % 4 == 1 else NEON}" stroke-width="1.600" stroke-linecap="round"/>' for i in range(8))
    vid = (f'<rect width="560" height="157.500" fill="url(#scene)"/>{pts}<g class="log"><g transform="translate(155 31) scale(1.400)">{LOGO}</g></g>'
      f'<g class="ann">{neon("<ellipse cx=%s280%s cy=%s126%s rx=%s150%s ry=%s16%s/>" % (("""\"""",)*8), NEON, 2.400)}</g><path d="M130 126l-46-6-84 4M430 126l46-6 84 4" fill="none" stroke="{NEON}" stroke-width="1.800"/>')
    return (f'<g class="lum">{neon(f"<ellipse cx=%s{x+w/2:.0f}%s cy=%s{y+h+46*e:.0f}%s rx=%s{w*.43:.0f}%s ry=%s{w*.043:.0f}%s/>" % ((chr(34),)*8), NEON, 3*e)}</g>'
      f'<clipPath id="dalle"><rect width="560" height="157.500" rx="3"/></clipPath><g transform="translate({x} {y}) scale({e:.4f})"><g clip-path="url(#dalle)"><rect width="560" height="157.500" fill="#02040C"/><g class="bur">{bur}</g><g class="vid">{vid}</g><g class="nui"><rect width="560" height="157.500" fill="#01030A"/><circle cx="546" cy="146" r="2.500" fill="{OR}"/></g></g>'
      +neon('<rect x="-3" y="-3" width="566" height="163.500" rx="5"/><path d="M262 161l-7 22h50l-7-22M232 184h96"/>', '#7FDCFF', 3)+'</g>')
def etapes(x, y, w, tt, t=20):
    p = [x+w*k for k in (.13, .5, .85)]
    return (f'<path d="M{x} {y}h{w}" stroke="#143A80" stroke-width="4" stroke-linecap="round"/><path class="rail" d="M{x} {y}h{w}" stroke="{NEON}" stroke-width="4" stroke-linecap="round"/>'
      + ''.join(f'<g class="et{i+1}"><circle cx="{p[i]:.0f}" cy="{y}" r="8" fill="{NUIT}" stroke="{OR if i == 1 else "#7FDCFF"}" stroke-width="4"/>{T(tt[i], p[i], y+t+16, t, 700, "#fff", "middle")}</g>' for i in range(3)))
def ouverture(l, promesse, etp, court, plat, desc):
    a, b = promesse
    panneau(1200, 440, logo(56, 46, 1.35)+T('Ecran de veille', 52, 206, 62, 800)+T(a, 54, 262, 27, 700, GLACE)+T(b, 54, 299, 27, 800, '#FF9A4A')+T(plat, 54, 376, 21, 700, '#A6CBEA')+ecran(588, 76, 556)+etapes(610, 356, 512, etp), CSS_ECRAN, f'ouverture-{l}', desc)
    panneau(640, 690, logo(40, 40, 1.35)+T('Ecran de veille', 36, 178, 68, 800)+T(a, 40, 234, 31, 700, GLACE)+T(b, 40, 277, 31, 800, '#FF9A4A')+ecran(40, 326, 560)+etapes(46, 584, 548, court, 26)+T(plat, 320, 660, 25, 700, '#A6CBEA', 'middle'), CSS_ECRAN, f'ouverture-{l}-mobile', desc)

# ---- 2. les quatre gestes
CSS_GESTES = re.sub(r'#nb-veille ', '', gestes.CSS)+'.flux{stroke-dasharray:40 400;animation:flux 8s linear infinite}@keyframes flux{0%{stroke-dashoffset:440}100%{stroke-dashoffset:0}}'
def quatre(l, cc, desc):
    def case(i, x, y, e, t1, t2, pas):
        n, d = cc[i]; return f'<g transform="translate({x-100*e} {y}) scale({e})">{traces(re.sub(r"^<svg[^>]*>|</svg>$", "", gestes.CARTES[i][2]))}</g>'+f'<circle cx="{x}" cy="{y+124*e+26}" r="8" fill="{NUIT}" stroke="{OR if i == 2 else "#7FDCFF"}" stroke-width="4"/>'+T(n, x, y+124*e+72, t1, 800, '#fff', 'middle')+lignes(d, x, y+124*e+72+pas+4, t2, pas, 600, GLACE, 'middle')
    y = 40+124*1.2+26; rail = ''.join(f'<path d="M{162+292*i} {y}h268" stroke="#1B4DA6" stroke-width="3"/><path class="flux" d="M{162+292*i} {y}h268" stroke="{NEON}" stroke-width="3" style="animation-delay:{i*2}s"/>' for i in range(3))
    panneau(1200, 350, rail+''.join(case(i, 150+300*i-(i*8-12), 40, 1.2, 27, 19, 26) for i in range(4)), CSS_GESTES, f'gestes-{l}', desc)
    panneau(640, 740, ''.join(case(i, 168+304*(i % 2), 44+356*(i//2), 1.2, 32, 24, 31) for i in range(4)), CSS_GESTES, f'gestes-{l}-mobile', desc)

# ---- 3. les quatre formats, à la même échelle
FORM = [('16:10', 1.6, ['1920 × 1200', '2560 × 1600']), ('16:9', 16/9, ['1920 × 1080', '2560 × 1440', '3840 × 2160']), ('21:9', 64/27, ['2560 × 1080', '3440 × 1440']), ('32:9', 32/9, ['3840 × 1080'])]
def formats(desc):
    def un(i, x, y, h, t1, t2, pas):
        n, r, res = FORM[i]; w = h*r; e = h/110
        d = (f'<clipPath id="f{i}"><rect x="{x}" y="{y}" width="{w:.1f}" height="{h}"/></clipPath><g clip-path="url(#f{i})"><rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" fill="url(#scene)"/><g transform="translate({x+w/2-62*e:.1f} {y+26*e:.1f}) scale({.7*e:.3f})">{LOGO}</g><ellipse cx="{x+w/2:.1f}" cy="{y+82*e:.1f}" rx="{w*.33:.1f}" ry="{9*e:.1f}" fill="none" stroke="{NEON}" stroke-width="{2.4*e:.1f}"/>'
          f'<path class="bal" style="--w:{w+80:.0f}px;animation-delay:{i*.7}s" d="M{x-70} {y}h44l-24 {h}h-44Z" fill="#fff" opacity=".17"/></g>')
        return d+neon(f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="3"/>', '#7FDCFF', 2.4)+T(n, x, y+h+t1+14, t1, 800)+lignes(res, x, y+h+t1+14+pas+2, t2, pas, 600, GLACE)
    css = '.bal{animation:bal 5.6s cubic-bezier(.4,0,.2,1) infinite both}@keyframes bal{0%{transform:none}38%,100%{transform:translateX(calc(var(--w) + 40px))}}'
    h = 108; x = [48]; [x.append(x[-1]+FORM[i][1]*h+33) for i in range(3)]
    panneau(1200, 300, ''.join(un(i, round(x[i], 1), 44, h, 28, 19, 25) for i in range(4)), css, 'formats', desc)
    panneau(640, 1000, un(0, 40, 44, 150, 34, 25, 32)+un(1, 40+240+42, 44, 150, 34, 25, 32)+un(2, 40, 376, 180, 34, 25, 32)+un(3, 40, 700, 157, 34, 25, 32), css, 'formats-mobile', desc)

# ---- 4. icônes des fonctions, en tuiles comme dans l'application
def icone(nom, desc):
    css = '\n'.join(l for l in icones.CSS.replace('#nb-veille ', '').split('\n') if f'.ic-{nom} ' in l); c = ''.join(f'<path d="{p}"/>' for p in ('M3 17V3h14', 'M79 3h14v14', 'M3 79v14h14', 'M79 93h14V79'))
    ecrit(f'icone-{nom}', f'<svg xmlns="{NS}" viewBox="0 0 96 96" width="96" height="96" role="img"><title>{desc}</title><defs><radialGradient id="g" cx=".5" cy=".15" r=".95"><stop offset="0" stop-color="#1746A8"/><stop offset="1" stop-color="{NUIT}"/></radialGradient></defs><style>.ic *{{transform-box:fill-box;transform-origin:center}}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
      f'<rect x="1" y="1" width="94" height="94" rx="5" fill="url(#g)"/><g fill="none" stroke="{NEON}" stroke-width="3">{c}</g><g transform="translate(16.800 16.800) scale(1.300)"><g class="ic ic-{nom}" fill="none" stroke="#7FDCFF" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round">{re.sub(r"^<svg[^>]*>|</svg>$", "", icones.I[nom])}</g></g></svg>')

# ---- 5. l'invitation : un écran, trois entreprises
SCENE = re.sub(r'^<svg[^>]*>|</svg>$', '', icones.SC['marque'])
CSS_MARQUE = '\n'.join(l for l in icones.CSS.replace('#nb-veille .nv-scene ', '.sce ').split('\n') if '.sce ' in l and re.search(r'\.sce (\*|\.(m[123]|p[12]|attend)\b)', l))
def invitation(l, titre, sous, court, bouton, desc):
    def bt(x, y, w, t, h=60): return f'<rect class="bt" x="{x-6}" y="{y-6}" width="{w+12}" height="{h+12}" rx="9" fill="{OR}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{OR}"/>'+T(bouton, x+w/2, y+h/2+t*.35, t, 800, '#1A0A00', 'middle')
    css = CSS_MARQUE+'.bt{opacity:.25;animation:bt 2.800s ease-in-out infinite}@keyframes bt{0%,100%{opacity:.12}50%{opacity:.42}}'
    w = large(bouton, 23, 800)+56
    panneau(1200, 360, lignes(titre, 54, 98, 45, 54, 800)+lignes(sous, 54, 196, 22, 31, 600, GLACE)+bt(54, 258, round(w), 23)+f'<g class="sce" transform="translate(560 66) scale(.94)">{SCENE}</g>', css, f'invitation-{l}', desc)
    panneau(640, 720, f'<g class="sce" transform="translate(26 40) scale(.92)">{SCENE}</g>'+lignes(titre, 40, 338, 52, 62, 800)+lignes(court, 40, 458, 28, 39, 600, GLACE)+bt(40, 598, 560, 30, 80), css, f'invitation-{l}-mobile', desc)

# ---- 6. boutons et étiquettes
def bouton(nom, t, plein, ic):
    w = round(large(t, 23, 800)+98); f = '#1A0A00' if plein else '#7FDCFF'
    ecrit(nom, f'<svg xmlns="{NS}" viewBox="0 0 {w} 60" width="{w}" height="60" role="img"><title>{t}</title><style>.f{{animation:f 2.400s ease-in-out infinite}}@keyframes f{{0%,100%{{transform:translateY(-2px)}}50%{{transform:translateY(3px)}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><rect x="1" y="1" width="{w-2}" height="58" rx="5" fill="{OR if plein else PANNEAU}" stroke="{"#FFB070" if plein else NEON}" stroke-width="2"/>'
      f'<g fill="none" stroke="{f}" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round">{ic}</g>{T(t, 66, 38, 23, 800, "#1A0A00" if plein else "#fff")}</svg>')
def etiquette(nom, a, b, c=NEON):
    x = 34+large(a, 16, 700)+12; w = round(x+large(b, 16, 800)+26)
    ecrit(nom, f'<svg xmlns="{NS}" viewBox="0 0 {w} 34" width="{w}" height="34" role="img"><title>{a} {b}</title><rect x="1" y="1" width="{w-2}" height="32" rx="4" fill="{PANNEAU}" stroke="#2B66C9"/><path d="M{x:.1f} 1H{w-5}a4 4 0 0 1 4 4v24a4 4 0 0 1-4 4H{x:.1f}Z" fill="#1757C8"/><circle cx="19" cy="17" r="4.500" fill="{c}"/>{T(a, 33, 22.5, 16, 700, GLACE)}{T(b, x+12, 22.5, 16, 800)}</svg>')

SORTIE.mkdir(exist_ok=True)
ouverture('fr', ('Vos postes font une pause.', 'Votre image, non.'), ('Vous travaillez', 'La vidéo se lance', 'L’écran s’éteint'), ('Travail', 'Vidéo', 'Extinction'), 'Pour Ubuntu et Linux Mint', 'Ecran de veille NBILITY : un écran ultra-large passe du bureau à la vidéo NBILITY, puis s’éteint.')
ouverture('en', ('Your computers take a break.', 'Your image never does.'), ('You work', 'The video starts', 'The screen turns off'), ('Work', 'Video', 'Screen off'), 'For Ubuntu and Linux Mint', 'Ecran de veille NBILITY: an ultra-wide monitor goes from the desktop to the NBILITY video, then turns off.')
quatre('fr', [('Installer', ['Un seul fichier.', 'Tout s’installe avec.']), ('Régler', ['Huit résolutions,', 'du 16:10 au 32:9.']), ('Appliquer', ['Un clic, et la', 'confirmation s’affiche.']), ('Laisser faire', ['La vidéo se lance,', 'puis l’écran s’éteint.'])], 'Installer, régler, appliquer, laisser faire.')
quatre('en', [('Install', ['One single file,', 'everything included.']), ('Choose', ['Eight resolutions,', 'from 16:10 to 32:9.']), ('Apply', ['One click, and the', 'app confirms it.']), ('Relax', ['The video starts, then', 'the screen turns off.'])], 'Install, choose, apply, relax.')
formats('16:10, 16:9, 21:9, 32:9')
for n, d in {'formats': 'Formats', 'horloge': 'Horloge', 'appliquer': 'Coche', 'silence': 'Caméra', 'bouclier': 'Bouclier', 'reponse': 'Écran'}.items(): icone(n, d)
invitation('fr', ['Et si cet écran', 'portait votre nom ?'], ['Votre logo, vos couleurs, vos messages :', 'NBILITY crée l’écran de veille de votre entreprise.'], ['Votre logo, vos couleurs, vos messages :', 'NBILITY crée l’écran de veille', 'de votre entreprise.'], 'Parler de mon projet', 'NBILITY crée des écrans de veille à l’image de votre entreprise.')
invitation('en', ['What if this screen', 'carried your name?'], ['Your logo, your colours, your messages:', 'NBILITY creates your company’s screensaver.'], ['Your logo, your colours, your messages:', 'NBILITY creates your company’s', 'screensaver.'], 'Tell us about your project', 'NBILITY creates custom screensavers for companies.')
FL = '<path class="f" d="M34 14v20M26 27l8 8 8-8"/><path d="M20 38v7h28v-7"/>'; TE = '<path d="M20 20l10 10-10 10M36 41h14"/>'
bouton('bouton-telecharger-fr', 'Télécharger le .deb', True, FL); bouton('bouton-telecharger-en', 'Download the .deb', True, FL); bouton('bouton-installer-fr', 'Installer en deux lignes', False, TE); bouton('bouton-installer-en', 'Install in two lines', False, TE)
etiquette('etiquette-version', 'Version', '1.1.0', OR); etiquette('etiquette-ubuntu', 'Ubuntu', '24.04 · 26.04'); etiquette('etiquette-mint', 'Linux Mint', '21.3 · 22.3', '#5CEBA8')
