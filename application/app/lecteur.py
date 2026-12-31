"""Lecture de la vidéo : fenêtre plein écran sur chaque moniteur, puis extinction de l'écran."""
import os, subprocess, sys, time
import gi
gi.require_version('Gst', '1.0'); gi.require_version('Gdk', '3.0'); gi.require_version('Gtk', '3.0')
from gi.repository import Gdk, GLib, Gst, Gtk
import commun

ERREUR = 10

class Lecture:
    """Vidéo sans son, en boucle sans image noire, dans un composant GTK."""
    def __init__(self, video, logiciel=False, en_erreur=None, remplir=False):
        Gst.init(None); self.en_erreur = en_erreur; self.pret = False; self.tours = 0
        self.playbin = Gst.ElementFactory.make('playbin'); sortie = puits = None
        if not logiciel:
            sortie, puits = Gst.ElementFactory.make('glsinkbin'), Gst.ElementFactory.make('gtkglsink')
            if sortie and puits: sortie.set_property('sink', puits)
            else: sortie = None
        if not sortie: sortie = puits = Gst.ElementFactory.make('gtksink')
        if not (self.playbin and sortie): raise RuntimeError('composants vidéo GStreamer manquants')
        puits.set_property('force-aspect-ratio', not remplir); self.image = puits.props.widget
        self.playbin.set_property('video-sink', sortie)
        self.playbin.set_property('flags', 0x01 if sortie is puits else 0x41)  # image seule ; 0x40 : images laissées dans la carte graphique, sinon le décodeur NVIDIA échoue
        bus = self.playbin.get_bus(); bus.add_signal_watch(); bus.connect('message', self._message); self.ouvrir(video)

    def ouvrir(self, video):
        self.playbin.set_state(Gst.State.NULL); self.pret = False; self.playbin.set_property('uri', GLib.filename_to_uri(os.path.abspath(video)))
    def demarrer(self): self.playbin.set_state(Gst.State.PAUSED)
    def demarrer_ou_reprendre(self): self.pret = False; self.demarrer()
    def arreter(self): self.playbin.set_state(Gst.State.NULL)
    def _boucle(self, vider):
        self.playbin.seek(1.0, Gst.Format.TIME, Gst.SeekFlags.SEGMENT | (Gst.SeekFlags.FLUSH if vider else Gst.SeekFlags.NONE), Gst.SeekType.SET, 0, Gst.SeekType.NONE, 0)
    def _message(self, _, m):
        if m.type == Gst.MessageType.ASYNC_DONE and not self.pret: self.pret = True; self._boucle(True); self.playbin.set_state(Gst.State.PLAYING)
        elif m.type in (Gst.MessageType.SEGMENT_DONE, Gst.MessageType.EOS): self.tours += 1; self._boucle(m.type == Gst.MessageType.EOS)
        elif m.type == Gst.MessageType.ERROR:
            print(m.parse_error(), file=sys.stderr); self.arreter()
            if self.en_erreur: self.en_erreur()


class Veille:
    def __init__(self, reglages, essai=False, logiciel=False):
        self.r, self.essai, self.code, self.souris, self.eteint, self.finie = reglages, essai, 0, None, False, False
        self.debut = time.monotonic(); self.lever = commun.garder_allume(); self.fenetres, self.lectures = [], []
        css = Gtk.CssProvider(); css.load_from_data(b'window, box { background: #000; }')
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, 800)
        d = Gdk.Display.get_default(); principal = d.get_primary_monitor() or d.get_monitor(0)
        for i in range(d.get_n_monitors()):
            m = d.get_monitor(i); g, e = m.get_geometry(), m.get_scale_factor(); f = Gtk.Window(title=commun.NOM); boite = Gtk.Box(); f.add(boite)
            if reglages['tous_ecrans'] or m == principal:
                L, H = g.width * e, g.height * e; v = commun.choisir(reglages['resolution'], L, H)
                l = Lecture(commun.fichier(v), logiciel, self.erreur, abs(v[1] / v[2] / (L / H) - 1) < .02)
                boite.pack_start(l.image, True, True, 0); self.lectures.append(l)
            f.add_events(Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.KEY_PRESS_MASK | Gdk.EventMask.SCROLL_MASK | Gdk.EventMask.TOUCH_MASK)
            for s in ('key-press-event', 'button-press-event', 'scroll-event', 'touch-event', 'delete-event'): f.connect(s, self.fin)
            f.connect('motion-notify-event', self.bouge); f.set_skip_taskbar_hint(True); f.set_keep_above(True); f.move(g.x, g.y); f.set_default_size(g.width, g.height)
            f.fullscreen_on_monitor(Gdk.Screen.get_default(), i); f.show_all()
            f.get_window().set_cursor(Gdk.Cursor.new_for_display(d, Gdk.CursorType.BLANK_CURSOR)); self.fenetres.append(f)
        for l in self.lectures: l.demarrer()
        self.siege = d.get_default_seat(); self.captures = 0; GLib.timeout_add(300, self.capturer)
        if reglages['extinction']: GLib.timeout_add_seconds(reglages['extinction'] * 60, self.eteindre)

    def capturer(self):  # le clavier doit réveiller l'écran même si une autre fenêtre avait la main
        if self.eteint or self.finie: return False
        self.captures += 1
        return self.siege.grab(self.fenetres[0].get_window(), Gdk.SeatCapabilities.ALL, True, None, None, None) != Gdk.GrabStatus.SUCCESS and self.captures < 20

    def bouge(self, _, e):
        if self.souris is None or time.monotonic() - self.debut < 1: self.souris = (e.x_root, e.y_root)
        elif abs(e.x_root - self.souris[0]) + abs(e.y_root - self.souris[1]) > 12: self.fin()

    def eteindre(self):
        """Arrête la vidéo, rend la main au bureau, puis coupe l'écran jusqu'à la prochaine action."""
        if self.finie: return False
        self.eteint = True; self.siege.ungrab(); self.essais = 0
        for l in self.lectures: l.arreter(); l.image.hide()
        self.lever(); self.lever = lambda: None
        GLib.timeout_add(1500, self.couper); self.repere = None; GLib.timeout_add(1200, self.reveil); return False

    def couper(self):
        if self.finie: return False
        self.essais += 1
        try:
            if 'Monitor is Off' in subprocess.run(['xset', 'q'], capture_output=True, text=True, timeout=5).stdout: return self.essais < 4
            subprocess.run(['xset', '+dpms'], timeout=5); subprocess.run(['xset', 'dpms', 'force', 'off'], timeout=5)
        except (OSError, subprocess.TimeoutExpired) as e: print(e, file=sys.stderr); return False
        return self.essais < 4  # nouvelle vérification 1,5 s plus tard

    def reveil(self):
        if self.finie: return False
        # rendre la main au bureau remet parfois son compteur à zéro : seule une baisse ultérieure est une vraie action
        i, avant = commun.inactif(), self.repere; self.repere = i
        if avant is not None and i < avant: self.fin()
        return not self.finie

    def erreur(self): self.code = ERREUR; self.fin()

    def fin(self, *_):
        if self.finie: return True
        self.finie = True; self.siege.ungrab(); self.lever()
        if self.eteint:
            try: subprocess.run(['xset', 'dpms', 'force', 'on'], timeout=5)
            except (OSError, subprocess.TimeoutExpired) as e: print(e, file=sys.stderr)
        if self.r['verrouiller'] and not self.essai and self.code == 0 and commun.verrouiller_session(): GLib.timeout_add(900, self.quitter)
        else: self.quitter()
        return True

    def quitter(self):
        for l in self.lectures: l.arreter()
        Gtk.main_quit(); return False


def afficher(essai=False, logiciel=False):
    v = Veille(commun.lire(), essai, logiciel); Gtk.main(); return v.code
