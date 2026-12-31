#!/usr/bin/python3
# © 2026 NBILITY. Tous droits réservés. Conditions : LICENSE.md
"""Ecran de veille NBILITY.

  ecran-veille-nbility                 ouvre les réglages
  ecran-veille-nbility --afficher      affiche la veille tout de suite
  ecran-veille-nbility --surveillance  reste en fond et déclenche la veille (lancé avec la session)
"""
import argparse, os, signal, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True
import gi
gi.require_version('Gdk', '3.0'); gi.require_version('Gtk', '3.0')
from gi.repository import GLib
import commun


def montrer(essai):
    """Lance la vidéo dans un processus séparé ; si la carte graphique refuse, recommence sans elle."""
    base = [sys.executable, commun.PROGRAMME, '--fenetre'] + (['--essai'] if essai else [])
    if not os.path.exists(commun.SANS_GL):
        debut = time.monotonic(); code = subprocess.run(base).returncode
        if code == 0 or time.monotonic() - debut > 30: return code
        open(commun.SANS_GL, 'w').close()
    return subprocess.run(base + ['--logiciel']).returncode


def remplacer_ancienne_version():
    """L'ancien script installé à la main ferait double emploi : on désactive son démarrage et on l'arrête."""
    vieux = os.path.join(GLib.get_user_config_dir(), 'autostart', 'veille-nbility.desktop')
    if os.path.exists(vieux): os.replace(vieux, vieux + '.remplace')
    for p in filter(str.isdigit, os.listdir('/proc')):
        try:
            if os.stat('/proc/' + p).st_uid == os.getuid():
                with open(f'/proc/{p}/cmdline', 'rb') as f: a = f.read().split(b'\0')
                if len(a) > 1 and b'python' in a[0] and a[1].endswith(b'/veille-nbility.py'): os.kill(int(p), signal.SIGTERM)
        except OSError: pass


def surveiller():
    from gi.repository import Gdk, Gtk
    if not Gtk.init_check()[0]: sys.exit('Aucun affichage.')  # la connexion à l'écran arrête aussi le programme en fin de session
    verrou = commun.prendre_verrou(); remplacer_ancienne_version(); date = os.stat(commun.PROGRAMME).st_mtime; etat = {'enfant': None, 'pause': 0}
    def arret(*_):
        if etat['enfant'] and etat['enfant'].poll() is None: os.killpg(etat['enfant'].pid, signal.SIGTERM)
        Gtk.main_quit(); return False
    for s in (signal.SIGTERM, signal.SIGINT): GLib.unix_signal_add(GLib.PRIORITY_HIGH, s, arret)
    def tour():
        e = etat['enfant']
        if e:
            if e.poll() is None: return True
            etat['pause'] = time.monotonic() + (300 if e.returncode else 0); etat['enfant'] = None  # échec : ne pas insister
        try:
            if os.stat(commun.PROGRAMME).st_mtime != date: os.execv(sys.executable, [sys.executable, commun.PROGRAMME, '--surveillance'])  # mise à jour
        except FileNotFoundError: arret(); return False  # désinstallé
        r = commun.lire()
        try:
            if r['actif'] and time.monotonic() >= etat['pause'] and commun.inactif() >= r['attente'] * 60 and not commun.occupe():
                etat['enfant'] = subprocess.Popen([sys.executable, commun.PROGRAMME, '--afficher', '--auto'], start_new_session=True)
        except (GLib.Error, RuntimeError, OSError) as err: print(err, file=sys.stderr)
        return True
    GLib.timeout_add_seconds(3, tour); Gtk.main(); verrou.close()


if __name__ == '__main__':
    a = argparse.ArgumentParser(prog=commun.ID, description=commun.NOM)
    a.add_argument('--afficher', action='store_true', help='affiche la veille tout de suite'); a.add_argument('--surveillance', action='store_true', help="déclenche la veille après le temps d'inactivité choisi")
    for c in ('--fenetre', '--essai', '--logiciel', '--auto'): a.add_argument(c, action='store_true', help=argparse.SUPPRESS)
    o = a.parse_args(); GLib.set_prgname(commun.ID); GLib.set_application_name(commun.NOM)
    if o.fenetre:
        import lecteur; sys.exit(lecteur.afficher(o.essai, o.logiciel))
    if o.afficher: sys.exit(montrer(not o.auto))
    if o.surveillance: sys.exit(surveiller())
    import reglages; sys.exit(reglages.ouvrir())
