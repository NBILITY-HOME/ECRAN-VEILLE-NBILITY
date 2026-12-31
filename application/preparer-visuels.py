"""Fabrique les polices, le logo et l'icône. Usage : python3 preparer-visuels.py <sources de la vidéo>"""
import os, re, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
ICI = os.path.dirname(os.path.realpath(__file__)); SRC = sys.argv[1]
for poids, nom in ((600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold')):
    f = instancer.instantiateVariableFont(TTFont(os.path.join(SRC, 'nunito.woff2')), {'wght': poids}); f.flavor = None; f['OS/2'].usWeightClass = poids
    n = f['name']; gras = poids == 700
    for i, v in {1: 'Nunito NBILITY' if gras else f'Nunito NBILITY {nom}', 2: 'Bold' if gras else 'Regular', 3: f'NunitoNBILITY-{nom}', 4: f'Nunito NBILITY {nom}', 6: f'NunitoNBILITY-{nom}', 16: 'Nunito NBILITY', 17: nom}.items(): n.setName(v, i, 3, 1, 0x409); n.removeNames(nameID=i, platformID=1)
    f['OS/2'].fsSelection = (f['OS/2'].fsSelection & ~0x61) | (0x20 if gras else 0x40); f['head'].macStyle = 1 if gras else 0
    if 'STAT' in f: del f['STAT']
    f.save(os.path.join(ICI, 'polices', f'NunitoNBILITY-{nom}.ttf'))
js = open(os.path.join(SRC, 'logo3d.js'), encoding='utf-8').read()  # tracés officiels, repris de la vidéo
S = [eval(m) for m in re.findall(r'S[12] = (\[\[.*?\]\])', js)]; lettres = [l.replace('|', ' ') for l in re.findall(r"'(M8?\d*,8 [^']+)'", js)]; assert len(S) == 2 and len(lettres) == 7, (len(S), len(lettres))
pts = lambda p, e, x, y: ' '.join(f'{(a - 508) * e + x:.2f},{(b - 45) * e + y:.2f}' for a, b in p)
svg = lambda l, h, c: f'<svg xmlns="http://www.w3.org/2000/svg" width="{l}" height="{h}" viewBox="0 0 {l} {h}">{c}</svg>\n'
open(os.path.join(ICI, 'app', 'logo.svg'), 'w').write(svg(178, 44, f'<polygon points="{pts(S[0], .085, 2, 1.5)}" fill="#f47a1f"/><polygon points="{pts(S[1], .085, 2, 1.5)}" fill="#eaf6ff"/><g fill="#eaf6ff" fill-rule="evenodd" transform="translate(46 11.5) scale(.0615)">' + ''.join(f'<path d="{d}"/>' for d in lettres) + '</g>'))
open(os.path.join(ICI, 'icone.svg'), 'w').write(svg(256, 256, '<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1247c8"/><stop offset=".55" stop-color="#07205c"/><stop offset="1" stop-color="#030a1f"/></linearGradient><linearGradient id="o" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff9a45"/><stop offset="1" stop-color="#f0701a"/></linearGradient></defs>'
    '<rect x="8" y="8" width="240" height="240" rx="52" fill="url(#f)"/><rect x="10" y="10" width="236" height="236" rx="50" fill="none" stroke="#58c4ff" stroke-opacity=".55" stroke-width="4"/>'
    '<ellipse cx="128" cy="200" rx="84" ry="19" fill="none" stroke="#2f8dff" stroke-opacity=".45" stroke-width="12"/><ellipse cx="128" cy="200" rx="84" ry="19" fill="none" stroke="#a9e2ff" stroke-width="4"/>'
    f'<polygon points="{pts(S[0], .335, 65, 26)}" fill="url(#o)"/><polygon points="{pts(S[1], .335, 65, 26)}" fill="#eef8ff"/>'))
