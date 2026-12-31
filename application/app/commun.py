# © 2026 NBILITY. Tous droits réservés. Conditions : LICENSE.md
"""Réglages, choix de la vidéo et informations système partagés par toute l'application."""
import ctypes, fcntl, json, math, os, signal, subprocess, sys, time
from gi.repository import Gio, GLib

NOM = 'Ecran de veille NBILITY'
ID = 'ecran-veille-nbility'
VERSION = '1.2.0'  # lue aussi par construire-deb.sh
ICI = os.path.dirname(os.path.realpath(__file__))
PROGRAMME = os.path.join(ICI, 'veille.py')
VIDEOS = os.path.join(ICI, 'videos')
CONFIG = os.environ.get('ECRAN_VEILLE_REGLAGES') or os.path.join(GLib.get_user_config_dir(), ID, 'reglages.json')  # la variable sert au bouton « Tester »
EXECUTION = GLib.get_user_runtime_dir()
VERROU = os.path.join(EXECUTION, ID + '.pid')
ESSAI = os.path.join(EXECUTION, ID + '.essai.json')
SANS_GL = os.path.join(EXECUTION, ID + '.sans-gl')  # oublié à la fermeture de session

# (clé, largeur, hauteur, format, nom courant)
RESOLUTIONS = [
    ('1920x1080', 1920, 1080, '16:9', 'Full HD'), ('2560x1440', 2560, 1440, '16:9', 'QHD'), ('3840x2160', 3840, 2160, '16:9', '4K'),
    ('1920x1200', 1920, 1200, '16:10', 'WUXGA'), ('2560x1600', 2560, 1600, '16:10', 'WQXGA'), ('2560x1080', 2560, 1080, '21:9', 'Large'),
    ('3440x1440', 3440, 1440, '21:9', 'Large QHD'), ('3840x1080', 3840, 1080, '32:9', 'Ultra-large')]
ATTENTES = [1, 2, 3, 5, 10, 15, 20, 30, 45, 60]
EXTINCTIONS = [1, 2, 5, 10, 15, 30, 45, 60, 90, 120, 0]  # 0 = jamais
DEFAUT = {'actif': True, 'resolution': 'auto', 'attente': 10, 'extinction': 60, 'verrouiller': False, 'tous_ecrans': True}


def nom_systeme():
    """Nom à afficher : « Linux Mint 22.3 », « Ubuntu 26.04 »…"""
    try:
        with open('/etc/os-release', encoding='utf-8') as f: v = dict(l.rstrip().split('=', 1) for l in f if '=' in l)
    except OSError: v = {}
    return ' '.join(v.get(k, '').strip('"') for k in ('NAME', 'VERSION_ID')).strip() or 'ce PC'

GNOME = 'GNOME' in os.environ.get('XDG_CURRENT_DESKTOP', '').upper().split(':')  # bureau d'Ubuntu

def reglage_systeme(schema, cle):
    """Valeur d'un réglage du bureau, ou None s'il n'existe pas sur ce PC."""
    source = Gio.SettingsSchemaSource.get_default(); s = source and source.lookup(schema, True)
    return Gio.Settings.new(schema).get_value(cle).unpack() if s and s.has_key(cle) else None

def lire():
    r = dict(DEFAUT, verrouiller=bool(reglage_systeme('org.gnome.desktop.screensaver' if GNOME else 'org.cinnamon.desktop.screensaver', 'lock-enabled')))
    try:
        with open(CONFIG, encoding='utf-8') as f: lu = json.load(f)
    except (OSError, ValueError): return r
    if not isinstance(lu, dict): return r
    for k in ('actif', 'verrouiller', 'tous_ecrans'):
        if isinstance(lu.get(k), bool): r[k] = lu[k]
    if lu.get('resolution') in [v[0] for v in RESOLUTIONS]: r['resolution'] = lu['resolution']
    if lu.get('attente') in ATTENTES: r['attente'] = lu['attente']
    if lu.get('extinction') in EXTINCTIONS: r['extinction'] = lu['extinction']
    return r

def ecrire(r, vers=CONFIG):
    os.makedirs(os.path.dirname(vers), exist_ok=True); prov = vers + '.tmp'
    with open(prov, 'w', encoding='utf-8') as f: json.dump(r, f, indent=2, ensure_ascii=False)
    os.replace(prov, vers)

def choisir(resolution, largeur, hauteur):
    """Vidéo à lire : celle demandée, sinon la plus proche du format de l'écran, assez définie sans excès."""
    for v in RESOLUTIONS:
        if v[0] == resolution: return v
    ecart = lambda v: abs(math.log((v[1] / v[2]) / (largeur / hauteur)))
    mini = min(map(ecart, RESOLUTIONS)); proches = sorted((v for v in RESOLUTIONS if ecart(v) < mini + .02), key=lambda v: v[1])
    return next((v for v in proches if v[1] >= largeur * .98), proches[-1])

def fichier(v): return os.path.join(VIDEOS, v[0] + '.mp4')
def apercu(v): return os.path.join(VIDEOS, 'apercu-' + v[3].replace(':', '-') + '.mp4')

def duree(m):
    if m < 60: return f'{m} min'
    return f'{m // 60} h' + (f' {m % 60:02d}' if m % 60 else '')


# --- Session et inactivité -------------------------------------------------
def appel(dest, chemin, interface, methode, args=None, systeme=False):
    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM if systeme else Gio.BusType.SESSION)
    return bus.call_sync(dest, chemin, interface, methode, args, None, Gio.DBusCallFlags.NO_AUTO_START, 2000).unpack()

class _Info(ctypes.Structure):
    _fields_ = [('fenetre', ctypes.c_ulong), ('etat', ctypes.c_int), ('genre', ctypes.c_int), ('depuis', ctypes.c_ulong), ('inactif', ctypes.c_ulong), ('masque', ctypes.c_ulong)]
_x = None

def inactif():
    """Secondes écoulées depuis la dernière action au clavier ou à la souris."""
    for nom, chemin in (('org.cinnamon.Muffin.IdleMonitor', '/org/cinnamon/Muffin/IdleMonitor/Core'), ('org.gnome.Mutter.IdleMonitor', '/org/gnome/Mutter/IdleMonitor/Core')):
        try: return appel(nom, chemin, nom, 'GetIdletime')[0] / 1000
        except GLib.Error: pass
    global _x  # autres bureaux (MATE, Xfce)
    if _x is None:
        X, S = ctypes.CDLL('libX11.so.6'), ctypes.CDLL('libXss.so.1')
        X.XOpenDisplay.restype = ctypes.c_void_p; X.XOpenDisplay.argtypes = [ctypes.c_char_p]
        X.XDefaultRootWindow.restype = ctypes.c_ulong; X.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        S.XScreenSaverQueryInfo.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(_Info)]
        d = X.XOpenDisplay(None)
        if not d: raise RuntimeError('affichage X introuvable')
        _x = (S, d, X.XDefaultRootWindow(d))
    i = _Info()
    if not _x[0].XScreenSaverQueryInfo(_x[1], _x[2], ctypes.byref(i)): raise RuntimeError("temps d'inactivité indisponible")
    return i.inactif / 1000

def occupe():
    """Vrai si une vidéo, une visio… demande à garder l'écran allumé, ou si la session n'est pas au premier plan."""
    for args in (('org.gnome.SessionManager', '/org/gnome/SessionManager', 'org.gnome.SessionManager', 'IsInhibited', GLib.Variant('(u)', (8,))),
                 ('org.freedesktop.PowerManagement', '/org/freedesktop/PowerManagement/Inhibit', 'org.freedesktop.PowerManagement.Inhibit', 'HasInhibit')):
        try:
            if appel(*args)[0]: return True
            break
        except GLib.Error: pass
    for nom, chemin in (('org.cinnamon.ScreenSaver', '/org/cinnamon/ScreenSaver'), ('org.gnome.ScreenSaver', '/org/gnome/ScreenSaver'), ('org.mate.ScreenSaver', '/org/mate/ScreenSaver')):
        try:
            if appel(nom, chemin, nom, 'GetActive')[0]: return True
        except GLib.Error: pass
    s = os.environ.get('XDG_SESSION_ID')
    if s:
        try:
            chemin = appel('org.freedesktop.login1', '/org/freedesktop/login1', 'org.freedesktop.login1.Manager', 'GetSession', GLib.Variant('(s)', (s,)), True)[0]
            return not appel('org.freedesktop.login1', chemin, 'org.freedesktop.DBus.Properties', 'Get', GLib.Variant('(ss)', ('org.freedesktop.login1.Session', 'Active')), True)[0]
        except GLib.Error: pass
    return False

def garder_allume():
    """Empêche le bureau d'éteindre l'écran pendant la vidéo. Rend la fonction qui lève ce blocage."""
    sm = ('org.gnome.SessionManager', '/org/gnome/SessionManager', 'org.gnome.SessionManager')
    pm = ('org.freedesktop.PowerManagement', '/org/freedesktop/PowerManagement/Inhibit', 'org.freedesktop.PowerManagement.Inhibit')
    for o, args, fin in ((sm, GLib.Variant('(susu)', (ID, 0, NOM, 8)), 'Uninhibit'), (pm, GLib.Variant('(ss)', (ID, NOM)), 'UnInhibit')):
        try: jeton = appel(*o, 'Inhibit', args)[0]
        except GLib.Error: continue
        def lever(o=o, jeton=jeton, fin=fin):
            try: appel(*o, fin, GLib.Variant('(u)', (jeton,)))
            except GLib.Error: pass
        return lever
    return lambda: None

def alimentation_ecran(allumer=None):
    """Allume (True) ou coupe (False) l'écran ; sans argument, dit s'il est allumé."""
    m = ('org.gnome.Mutter.DisplayConfig', '/org/gnome/Mutter/DisplayConfig', 'org.freedesktop.DBus.Properties')  # GNOME, y compris sous Wayland
    try:
        etat = appel(*m, 'Get', GLib.Variant('(ss)', (m[0], 'PowerSaveMode')))[0]
        if allumer is not None: appel(*m, 'Set', GLib.Variant('(ssv)', (m[0], 'PowerSaveMode', GLib.Variant('i', 0 if allumer else 3))))
        return etat == 0
    except GLib.Error: pass
    try:
        if allumer is None: return 'Monitor is Off' not in subprocess.run(['xset', 'q'], capture_output=True, text=True, timeout=5).stdout
        if not allumer: subprocess.run(['xset', '+dpms'], timeout=5)
        subprocess.run(['xset', 'dpms', 'force', 'on' if allumer else 'off'], timeout=5)
    except (OSError, subprocess.TimeoutExpired) as e: print(e, file=sys.stderr)
    return True

def verrouiller_session():
    for c in (['cinnamon-screensaver-command', '--lock'], ['mate-screensaver-command', '--lock'], ['xflock4'], ['loginctl', 'lock-session']):
        try:
            if subprocess.run(c, timeout=5, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0: return True
        except (OSError, subprocess.TimeoutExpired): pass
    return False


# --- Réglages du système qui passeraient avant la vidéo ----------------------
DELAIS = [('org.gnome.desktop.session', 'idle-delay')] if GNOME else [('org.cinnamon.desktop.session', 'idle-delay'), ('org.cinnamon.settings-daemon.plugins.power', 'sleep-display-ac'), ('org.cinnamon.settings-daemon.plugins.power', 'sleep-display-battery')]

def conflits(attente):
    vus = [(s, c, reglage_systeme(s, c)) for s, c in DELAIS]
    return [(s, c, v) for s, c, v in vus if v and v <= attente * 60]

def corriger(attente):
    for s, c, _ in conflits(attente):
        g = Gio.Settings.new(s); v = next((p for p in (300, 600, 900, 1800, 2700, 3600, 7200) if p > attente * 60), 0)
        g.set_value(c, GLib.Variant(g.get_value(c).get_type_string(), v))
    Gio.Settings.sync()


# --- Surveillance unique par utilisateur ------------------------------------
def pid_surveillance():
    """Numéro du programme de surveillance en cours, ou None."""
    try:
        with open(VERROU) as f: pid = int(f.read() or 0)
        with open(f'/proc/{pid}/cmdline', 'rb') as f: ligne = f.read()
        return pid if b'--surveillance' in ligne and (b'veille.py' in ligne or ID.encode() in ligne) else None
    except (OSError, ValueError): return None

def prendre_verrou():
    """Devient la seule surveillance ; remplace celle d'une ancienne session si besoin."""
    f = open(VERROU, 'a+')
    for essai in range(30):
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); break
        except OSError:
            pid = pid_surveillance()
            if pid and essai in (0, 15): os.kill(pid, signal.SIGTERM if essai == 0 else signal.SIGKILL)
            time.sleep(.2)
    else: sys.exit('Une autre surveillance est déjà active.')
    f.seek(0); f.truncate(); f.write(str(os.getpid())); f.flush(); return f

def lancer_surveillance():
    if not pid_surveillance():
        subprocess.Popen([sys.executable, PROGRAMME, '--surveillance'], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
