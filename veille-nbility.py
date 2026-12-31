#!/usr/bin/python3
"""Écran de veille vidéo NBILITY pour Linux Mint Cinnamon (X11).

  veille-nbility.py              affiche la veille tout de suite (souris ou clavier pour quitter)
  veille-nbility.py --attente 10 reste en fond et l'affiche après 10 minutes d'inactivité
"""
import argparse, os, subprocess, sys, time
import gi
gi.require_version('Gst', '1.0'); gi.require_version('Gdk', '3.0'); gi.require_version('Gtk', '3.0')
from gi.repository import Gio, GLib, Gdk, Gst, Gtk

ICI = os.path.dirname(os.path.realpath(__file__))
VIDEO = os.path.join(ICI, 'veille-nbility-3840x1080.mp4')


class Veille(Gtk.Window):
    def __init__(self, video, essai=0):
        super().__init__(title='Veille NBILITY')
        self.set_default_size(1280, 360); self.debut = time.monotonic(); self.souris = None
        self.lecteur = Gst.ElementFactory.make('playbin'); sortie = Gst.ElementFactory.make('gtksink')
        self.lecteur.set_property('video-sink', sortie); self.lecteur.set_property('uri', GLib.filename_to_uri(os.path.abspath(video)))
        self.lecteur.set_property('flags', 1)  # image seule, sans son
        css = Gtk.CssProvider(); css.load_from_data(b'* { background: #000; }')
        fond = Gtk.EventBox(); fond.get_style_context().add_provider(css, 800); self.get_style_context().add_provider(css, 800); fond.add(sortie.props.widget); self.add(fond)
        self.add_events(Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.KEY_PRESS_MASK | Gdk.EventMask.SCROLL_MASK)
        if not essai:
            for s in ('key-press-event', 'button-press-event', 'scroll-event', 'delete-event'): self.connect(s, self.fin)
            self.connect('motion-notify-event', self.bouge)
        else: self.connect('delete-event', self.fin)
        self.tours = 0; bus = self.lecteur.get_bus(); bus.add_signal_watch(); bus.connect('message', self.message)
        if not essai: self.fullscreen(); self.set_keep_above(True)
        self.show_all()
        if not essai: self.get_window().set_cursor(Gdk.Cursor.new_for_display(self.get_display(), Gdk.CursorType.BLANK_CURSOR))
        else: GLib.timeout_add(int(essai * 1000), self.fin)
        self.lecteur.set_state(Gst.State.PAUSED); self.pret = False

    def boucle(self, vider):  # lecture par « segments » : reprise au début sans image noire
        d = Gst.SeekFlags.SEGMENT | (Gst.SeekFlags.FLUSH if vider else Gst.SeekFlags.NONE)
        self.lecteur.seek(1.0, Gst.Format.TIME, d, Gst.SeekType.SET, 0, Gst.SeekType.NONE, 0)

    def message(self, _, m):
        if m.type == Gst.MessageType.ASYNC_DONE and not self.pret: self.pret = True; self.boucle(True); self.lecteur.set_state(Gst.State.PLAYING)
        elif m.type in (Gst.MessageType.SEGMENT_DONE, Gst.MessageType.EOS): self.tours += 1; self.boucle(m.type == Gst.MessageType.EOS)
        elif m.type == Gst.MessageType.ERROR: print(m.parse_error(), file=sys.stderr); self.code = 1; self.fin()

    def bouge(self, _, e):
        if self.souris is None or time.monotonic() - self.debut < 1: self.souris = (e.x_root, e.y_root)
        elif abs(e.x_root - self.souris[0]) + abs(e.y_root - self.souris[1]) > 12: self.fin()

    code = 0
    def expire(self): self.code = 3; return self.fin()  # laisse ensuite l'écran s'éteindre normalement
    def fin(self, *_):
        self.lecteur.set_state(Gst.State.NULL); Gtk.main_quit(); return True


def appel(dest, chemin, methode, args=None):
    bus = Gio.bus_get_sync(Gio.BusType.SESSION)
    return bus.call_sync(dest, chemin, methode.rsplit('.', 1)[0], methode.rsplit('.', 1)[1], args, None, 0, 2000).unpack()

def inactif():
    return appel('org.cinnamon.Muffin.IdleMonitor', '/org/cinnamon/Muffin/IdleMonitor/Core', 'org.cinnamon.Muffin.IdleMonitor.GetIdletime')[0] / 1000

def occupe():  # une vidéo, une visio… demande à ne pas mettre l'écran en veille
    return appel('org.gnome.SessionManager', '/org/gnome/SessionManager', 'org.gnome.SessionManager.IsInhibited', GLib.Variant('(u)', (8,)))[0]


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--attente', type=float, help="minutes d'inactivité"); a.add_argument('--duree', type=float, default=60, help="minutes d'affichage avant de laisser l'écran s'éteindre (60)"); a.add_argument('--video', default=VIDEO); a.add_argument('--essai', type=float, default=0, help='test fenêtré, en secondes')
    o = a.parse_args()
    if not os.path.exists(o.video): sys.exit(f'Vidéo introuvable : {o.video}')
    if o.attente:
        while True:
            try: reste = o.attente * 60 - inactif(); libre = not occupe()
            except GLib.Error as e: print(e.message, file=sys.stderr); time.sleep(30); continue
            if reste <= 0 and libre: 
                code = subprocess.run([sys.executable, os.path.realpath(__file__), '--video', o.video, '--duree', str(o.duree)]).returncode
                if code == 1: time.sleep(300)  # erreur de lecture : ne pas insister
                while code == 3 and inactif() > 10: time.sleep(10)  # durée écoulée : attendre le retour de l'utilisateur
                time.sleep(5)
            else: time.sleep(max(5, min(30, reste)))
    Gst.init(None); v = Veille(o.video, o.essai)
    if not o.essai: GLib.timeout_add_seconds(int(o.duree * 60), v.expire)
    jeton = None
    try: jeton = appel('org.gnome.SessionManager', '/org/gnome/SessionManager', 'org.gnome.SessionManager.Inhibit', GLib.Variant('(susu)', ('veille-nbility', 0, 'Veille NBILITY affichée', 8)))[0]
    except GLib.Error: pass
    Gtk.main()
    if o.essai: print('tours de boucle :', v.tours)
    if jeton: appel('org.gnome.SessionManager', '/org/gnome/SessionManager', 'org.gnome.SessionManager.Uninhibit', GLib.Variant('(u)', (jeton,)))
    sys.exit(v.code)
