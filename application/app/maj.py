# © 2026 NBILITY. Tous droits réservés. Conditions : LICENSE.md
"""Mise à jour à la demande : cherche la dernière version publiée, la télécharge, la contrôle, puis l'installe.
Rien ne part sur Internet sans un clic sur « Mettre à jour »."""
import hashlib, json, os, re, shutil, subprocess, urllib.error, urllib.request
import commun

DEPOT = 'NBILITY-HOME/ECRAN-VEILLE-NBILITY'
API = f'https://api.github.com/repos/{DEPOT}/releases/latest'
FICHIERS = f'https://github.com/{DEPOT}/releases/download/'
INSTALLER = os.path.join(commun.ICI, 'installer-maj')
CACHE = os.path.join(commun.GLib.get_user_cache_dir(), commun.ID)

class Echec(Exception): """Message prêt à afficher."""
class Annule(Exception): pass

def numero(v):
    m = re.fullmatch(r'v?(\d+)\.(\d+)\.(\d+)', v or ''); return tuple(map(int, m.groups())) if m else None

def ouvrir(url):
    try: return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'update-check'}), timeout=20)  # nom générique : rien sur le PC ni sur l'entreprise
    except urllib.error.HTTPError as e: raise Echec('GitHub reçoit trop de demandes depuis votre réseau. Réessayez dans une heure.' if e.code in (403, 429) else f'GitHub a répondu par une erreur ({e.code}). Réessayez plus tard.')
    except OSError: raise Echec('GitHub ne répond pas. Vérifiez la connexion Internet de ce PC, puis réessayez.')

def chercher():
    """Dernière version publiée si elle est plus récente que celle-ci, sinon None."""
    try:
        with ouvrir(API) as r: d = json.load(r)
        v = numero(d['tag_name']); n = '.'.join(map(str, v)); f = next(a for a in d['assets'] if a['name'] == f'{commun.ID}_{n}_all.deb')
        sha = re.fullmatch(r'sha256:([0-9a-f]{64})', f['digest']).group(1); url = f['browser_download_url']; taille = int(f['size'])
    except (OSError, ValueError, KeyError, TypeError, AttributeError, StopIteration): raise Echec("La réponse de GitHub n'est pas lisible. Réessayez plus tard.")
    if not url.startswith(FICHIERS): raise Echec("L'adresse du fichier n'est pas celle de Nbility. Rien n'a été téléchargé.")
    return {'version': n, 'url': url, 'sha': sha, 'taille': taille} if v > numero(commun.VERSION) else None

def place(taille):
    """Il faut le fichier, sa copie contrôlée et les nouvelles vidéos."""
    os.makedirs(CACHE, exist_ok=True); meme = os.stat(CACHE).st_dev == os.stat('/var/tmp').st_dev
    if shutil.disk_usage(CACHE).free < taille * (3.1 if meme else 1.05) or shutil.disk_usage('/var/tmp').free < taille * 2.1:
        raise Echec('Il faut environ ' + f'{taille * 3.1 / 1e9:.1f}'.replace('.', ',') + ' Go libres sur ce PC, le temps de la mise à jour.')

def telecharger(m, avance, annule):
    """Télécharge et contrôle le fichier. Rend son chemin."""
    place(m['taille']); chemin = os.path.join(CACHE, f"{commun.ID}_{m['version']}_all.deb"); h = hashlib.sha256(); lu = 0
    try:
        with ouvrir(m['url']) as r, open(chemin, 'wb') as f:
            while True:
                if annule.is_set(): raise Annule
                b = r.read(1 << 18)
                if not b: break
                lu += len(b)
                if lu > m['taille']: break
                h.update(b); f.write(b); avance(lu)
        if lu != m['taille'] or h.hexdigest() != m['sha']: raise Echec("Le fichier reçu est incomplet ou modifié. Rien n'a été installé.")
        return chemin
    except OSError as e:
        effacer(chemin); raise Echec('Le disque de ce PC est plein.' if e.errno == 28 else 'La connexion a été coupée. Réessayez.')
    except (Echec, Annule): effacer(chemin); raise

def effacer(chemin):
    try: os.remove(chemin)
    except OSError: pass

def installer(chemin, sha):
    """Demande le mot de passe administrateur, puis installe."""
    try: p = subprocess.run(['pkexec', INSTALLER, chemin, sha], capture_output=True, text=True)
    except OSError: raise Echec('Ce PC ne peut pas demander le mot de passe administrateur (pkexec est absent).')
    finally: effacer(chemin)
    if p.returncode == 126: raise Annule
    if p.returncode == 127: raise Echec("L'autorisation d'installer a été refusée sur ce PC.")
    if p.returncode: raise Echec((re.findall(r'^NBILITY: (.+)$', p.stderr, re.M) or ["Le système n'a pas pu installer la mise à jour."])[-1])
