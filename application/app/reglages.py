# © 2026 NBILITY. Tous droits réservés. Conditions : LICENSE.md
"""Écran de paramétrage de la veille."""
import math, os, random, sys, threading, time
import cairo, gi
gi.require_version('Gdk', '3.0'); gi.require_version('Gtk', '3.0'); gi.require_version('PangoCairo', '1.0')
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, Pango, PangoCairo
import commun, maj
from lecteur import Lecture

BLEU, CLAIR, ORANGE = (.345, .769, 1), (.86, .94, 1), (.957, .478, .122)
SCENE_L, SCENE_H = 560, 316
MENTION = 'Application offerte par Nbility. © 2026 Nbility, tous droits réservés.'
CONDITIONS = [  # résumé de LICENSE.md, à garder identique sur le fond
    ('Offert par Nbility', "Vous pouvez installer et utiliser cette application gratuitement, sur tous vos postes, à titre personnel ou professionnel."),
    ('Interdit sans accord écrit de Nbility', "Copier l'application, ses vidéos ou son code pour un autre usage que son installation et sa sauvegarde, la modifier, la diffuser ou la vendre."),
    ('Sans garantie', "L'application est fournie en l'état, dans les limites permises par la loi. La police Nunito garde sa propre licence (SIL OFL 1.1).")]

def boite(vertical=False, espace=0, classe=None):
    b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL, spacing=espace)
    if classe: b.get_style_context().add_class(classe)
    return b

def texte(t, classe=None, **p):
    l = Gtk.Label(label=t, xalign=p.pop('xalign', 0), **p)
    if classe: l.get_style_context().add_class(classe)
    return l

def ecrit(c, t, x, y, taille, couleur, poids=700, largeur=None, centre=True):
    p = PangoCairo.create_layout(c); d = Pango.FontDescription('Nunito NBILITY'); d.set_weight(poids); d.set_absolute_size(taille * Pango.SCALE); p.set_font_description(d); p.set_text(t, -1)
    l, h = p.get_pixel_size(); c.move_to(x - l / 2 if centre else x, y); c.set_source_rgba(*couleur); PangoCairo.show_layout(c, p); c.new_path(); return l, h


class Decor(Gtk.DrawingArea):
    """Fond : lumière bleue, circuits en perspective et poussière de données, comme dans la vidéo."""
    def __init__(self):
        super().__init__(); self.fond = None; self.t = 0; self.connect('draw', self.peindre); g = random.Random(7)
        self.pistes = []
        for _ in range(110):
            x, z = g.randint(-40, 40) * .5, g.uniform(1.05, 6); p = [(x, z)]
            for _ in range(4):
                if g.random() < .7: z = max(1.02, min(9, z + g.uniform(-2.5, 2.5)))
                else: x += g.choice((-1, 1)) * g.randint(1, 4) * .5
                p.append((x, z))
            self.pistes.append((p, g.uniform(.10, .38), g.random()))
        self.grains = [(g.random(), g.random() ** 1.3 * .8, g.uniform(4, 13), g.uniform(.10, .5), g.uniform(.004, .014), g.random() * 6.28) for _ in range(70)]

    def projeter(self, p, l, h): return l / 2 + p[0] * l * .11 / p[1], h * .56 + h * .47 / p[1]

    def statique(self, l, h):
        s = self.get_window().create_similar_surface(cairo.Content.COLOR, l, h); c = cairo.Context(s)
        f = cairo.LinearGradient(0, 0, 0, h); [f.add_color_stop_rgb(*a) for a in ((0, .012, .035, .10), (.55, .022, .075, .21), (.60, .012, .040, .12), (1, .008, .018, .055))]; c.set_source(f); c.paint()
        c.save(); c.translate(l / 2, -40); c.scale(1.5, 1); r = cairo.RadialGradient(0, 0, 0, 0, 0, h * .62); r.add_color_stop_rgba(0, .10, .34, .95, .62); r.add_color_stop_rgba(.4, .05, .20, .66, .25); r.add_color_stop_rgba(1, .02, .08, .3, 0); c.set_source(r); c.paint(); c.restore()
        c.set_line_width(1)
        for p, a, _ in self.pistes:
            for i, q in enumerate(p): (c.line_to if i else c.move_to)(*self.projeter(q, l, h))
            c.set_source_rgba(.16, .42, 1, a); c.stroke()
        return s

    def peindre(self, _, c):
        l, h = self.get_allocated_width(), self.get_allocated_height()
        if not self.fond or self.fond[1] != (l, h): self.fond = (self.statique(l, h), (l, h))
        c.set_source_surface(self.fond[0], 0, 0); c.paint(); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for p, a, dec in self.pistes[::4]:  # impulsions lumineuses le long des circuits
            u = (self.t * .16 + dec) % 1 * (len(p) - 1); i = int(u); v = u - i; q = tuple(p[i][k] + (p[i + 1][k] - p[i][k]) * v for k in (0, 1)); x, y = self.projeter(q, l, h)
            c.set_source_rgba(.45, .82, 1, .85); c.arc(x, y, 1.6, 0, 6.29); c.fill()
        c.set_line_width(1.6)
        for x, y, long, a, vit, ph in self.grains:
            X = ((x + self.t * vit) % 1.04 - .02) * l; c.set_source_rgba(.30, .72, 1, a * (.6 + .4 * math.sin(self.t * 1.4 + ph))); c.move_to(X, y * h); c.line_to(X + long, y * h); c.stroke()
        return False


class Frise(Gtk.DrawingArea):
    """Ce qui va se passer, de la dernière action à l'écran éteint."""
    def __init__(self, app): super().__init__(); self.app = app; self.set_size_request(SCENE_L, 84); self.connect('draw', self.peindre)
    def peindre(self, _, c):
        r, l = self.app.r, self.get_allocated_width(); a, e = r['attente'], r['extinction']; xs = [92, l / 2, l - 92]; y = 18; actif = r['actif']; c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in (0, 1):
            vif = actif and (i == 0 or e); c.set_line_width(2); c.set_source_rgba(*BLEU, .85 if vif else .22); c.set_dash([] if vif else [3, 7]); c.move_to(xs[i] + 16, y); c.line_to(xs[i + 1] - 16, y); c.stroke(); c.set_dash([])
            if vif:
                u = (self.app.decor.t * .35 + i * .5) % 1; x = xs[i] + 16 + u * (xs[i + 1] - xs[i] - 32); g = cairo.RadialGradient(x, y, 0, x, y, 12); g.add_color_stop_rgba(0, .8, .96, 1, .95); g.add_color_stop_rgba(1, .3, .7, 1, 0); c.set_source(g); c.arc(x, y, 12, 0, 6.29); c.fill()
        etapes = [('Dernière action', 'clavier ou souris', CLAIR, True), ('Vidéo NBILITY', f'après {commun.duree(a)}' if actif else 'désactivée', ORANGE, actif), ('Écran éteint', f'après {commun.duree(a + e)}' if e and actif else 'jamais' if actif else 'réglage du système', BLEU, actif and e)]
        for x, (t, s, k, vif) in zip(xs, etapes):
            o = 1 if vif else .4; c.set_line_width(2); c.set_source_rgba(*k, o); c.arc(x, y, 9, 0, 6.29); c.stroke(); c.arc(x, y, 4, 0, 6.29); c.fill()
            ecrit(c, t, x, y + 18, 15, (*CLAIR, 1), 700); ecrit(c, s, x, y + 40, 14, (.66, .84, .97, 1), 600)
        return False


class Fenetre(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=commun.NOM, resizable=False); self.get_style_context().add_class('nb'); self.set_icon_name(commun.ID); self.set_position(Gtk.WindowPosition.CENTER)
        self.r = commun.lire(); self.applique = dict(self.r) if os.path.exists(commun.CONFIG) else None  # None : jamais appliqué
        self.systeme = commun.nom_systeme(); self.pret = False; self.video = None; self.test = None; self.message = None
        css = Gtk.CssProvider(); css.load_from_path(os.path.join(commun.ICI, 'style.css')); Gtk.StyleContext.add_provider_for_screen(self.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
        self.entete(); self.decor = Decor(); sup = Gtk.Overlay(); sup.add(self.decor); self.add(sup)
        page = boite(True, 12); page.set_border_width(16); sup.add_overlay(page); sup.set_overlay_pass_through(page, False); cols = boite(False, 14); page.pack_start(cols, True, True, 0)
        gauche = boite(True, 12); cols.pack_start(gauche, False, False, 0); gauche.pack_start(self.scene(), True, True, 0); self.frise = Frise(self); p = boite(True, 0, 'panneau'); p.add(self.frise); gauche.pack_start(p, False, False, 0)
        droite = boite(True, 12); cols.pack_start(droite, True, True, 0)
        droite.pack_start(self.bloc_resolution(), False, False, 0); droite.pack_start(self.bloc_delais(), False, False, 0); droite.pack_start(self.bloc_options(), True, True, 0)
        pied = boite(False, 10); page.pack_start(pied, False, False, 0); self.bandeau = boite(False, 12, 'bandeau'); pied.pack_start(self.bandeau, True, True, 0)
        self.voyant = Gtk.DrawingArea(); self.voyant.set_size_request(26, 26); self.voyant.set_valign(Gtk.Align.CENTER); self.voyant.connect('draw', self.dessiner_voyant); self.bandeau.pack_start(self.voyant, False, False, 0)
        t = boite(True, 0); t.set_valign(Gtk.Align.CENTER); self.bandeau_titre = texte('', 'titre'); self.bandeau_aide = texte('', 'aide', wrap=True, max_width_chars=60); t.add(self.bandeau_titre); t.add(self.bandeau_aide); self.bandeau.pack_start(t, True, True, 0)
        self.appliquer_b = self.bouton('Appliquer', self.appliquer, True); self.appliquer_b.set_size_request(136, -1)
        for b in (self.appliquer_b, self.bouton('Tester la veille', self.tester), self.bouton('Fermer', lambda *_: self.close())): pied.pack_end(b, False, False, 0)
        droits = boite(False, 6); droits.set_halign(Gtk.Align.CENTER); page.pack_start(droits, False, False, 0); droits.add(texte(MENTION, 'mention'))
        c = Gtk.Button(label="Conditions d'utilisation"); c.get_style_context().add_class('lien'); c.connect('clicked', self.conditions); droits.add(c)
        page.show_all(); self.pret = True; self.actualiser(); l, h = page.get_preferred_size()[1].width, page.get_preferred_size()[1].height; self.decor.set_size_request(max(1090, l), h)
        self.connect('delete-event', self.fermeture); self.connect('destroy', lambda *_: self.video and self.video.arreter()); GLib.timeout_add(45, self.animer); self.show_all(); self.actualiser()

    def bouton(self, t, action, principal=False):
        b = Gtk.Button(label=t); c = b.get_style_context(); c.add_class('action'); principal and c.add_class('principal'); b.connect('clicked', action); return b

    def entete(self):
        h = Gtk.HeaderBar(show_close_button=True, has_subtitle=False); h.get_style_context().add_class('nb'); self.set_titlebar(h)
        e = self.get_scale_factor(); pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(os.path.join(commun.ICI, 'logo.svg'), 178 * e, 44 * e, True)
        g = boite(False, 14); g.pack_start(Gtk.Image.new_from_surface(Gdk.cairo_surface_create_from_pixbuf(pix, e, None)), False, False, 0); g.pack_start(texte('Ecran de veille', 'nom'), False, False, 0); h.pack_start(g); h.set_custom_title(Gtk.Label())
        self.actif = Gtk.Switch(active=self.r['actif'], valign=Gtk.Align.CENTER); self.actif.get_accessible().set_name('Activer la veille'); self.etat = texte('', 'etat', margin_end=12); self.actif.connect('notify::active', lambda s, _: self.changer('actif', s.get_active())); h.pack_end(self.actif); h.pack_end(self.etat); m = self.bouton('Mettre à jour', lambda *_: MiseAJour(self)); m.get_style_context().add_class('maj'); m.set_valign(Gtk.Align.CENTER); m.set_tooltip_text(f'Version {commun.VERSION} installée'); h.pack_end(m); h.show_all()

    def scene(self):
        p = boite(True, 2, 'panneau'); self.plateau = Gtk.Overlay(); fond = Gtk.DrawingArea(); fond.set_size_request(SCENE_L, SCENE_H); fond.connect('draw', self.socle); self.plateau.add(fond)
        self.cadre = boite(False, 0, 'cadre'); self.place = (0, 0, 1, 1); self.plateau.add_overlay(self.cadre); self.plateau.connect('get-child-position', self.placer); p.pack_start(self.plateau, True, True, 0)
        self.legende = texte('', xalign=.5); self.sous = texte('', 'aide', xalign=.5); p.pack_start(self.legende, False, False, 0); p.pack_start(self.sous, False, False, 0); return p

    def placer(self, plateau, enfant, rect):  # l'aperçu garde la taille voulue, quelle que soit celle de la vidéo
        rect.x, rect.y, rect.width, rect.height = self.place; rect.x += (plateau.get_allocated_width() - SCENE_L) // 2; return True

    def socle(self, _, c):  # anneau lumineux sous l'écran, repris de la vidéo
        for larg, a in ((14, .10), (7, .20), (2.2, .95)):
            c.save(); c.translate(SCENE_L / 2, SCENE_H - 26); c.scale(1, .13); c.arc(0, 0, 190, 0, 6.2832); c.restore(); c.set_source_rgba(*BLEU, a); c.set_line_width(larg); c.stroke()
        for s in (-1, 1):
            for larg, a in ((6, .16), (1.8, .8)): c.move_to(SCENE_L / 2 + s * 190, SCENE_H - 26); c.line_to(SCENE_L / 2 + s * 236, SCENE_H - 30); c.line_to(SCENE_L / 2 + s * 280, SCENE_H - 24); c.set_source_rgba(*BLEU, a); c.set_line_width(larg); c.stroke()
        return False

    def bloc_resolution(self):
        p = boite(True, 8, 'panneau'); p.pack_start(texte('Résolution de la vidéo', 'titre'), False, False, 0); g = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True); p.pack_start(g, False, False, 0); self.choix = {}; groupe = None
        L, H = self.taille(); v = commun.choisir('auto', L, H)
        for i, (cle, haut, bas) in enumerate([('auto', 'Automatique', f'Écran de ce PC : {L} × {H}')] + [(x[0], f'{x[1]} × {x[2]}', f'{x[3]}  {x[4]}') for x in commun.RESOLUTIONS]):
            b = Gtk.RadioButton.new_from_widget(groupe); groupe = groupe or b; b.set_mode(False); b.get_style_context().add_class('choix'); k = boite(True, 0); k.add(texte(haut, xalign=.5)); k.add(texte(bas, 'aide', xalign=.5)); b.add(k)
            if cle == self.r['resolution']: b.set_active(True)
            b.connect('toggled', lambda w, cle=cle: w.get_active() and self.changer('resolution', cle)); self.choix[cle] = b
            g.attach(b, 0, 0, 4, 1) if i == 0 else g.attach(b, (i - 1) % 4, 1 + (i - 1) // 4, 1, 1)
        return p

    def bloc_delais(self):
        p = boite(True, 2, 'panneau'); self.valeurs = {}
        for cle, titre, aide, liste in (('attente', 'Déclenchement', 'Temps sans activité avant la vidéo', commun.ATTENTES), ('extinction', "Mise en veille de l'écran", "Durée de la vidéo avant d'éteindre l'écran", commun.EXTINCTIONS)):
            h = boite(False, 10); t = boite(True, 0); t.add(texte(titre, 'titre')); t.add(texte(aide, 'aide')); h.pack_start(t, True, True, 0); v = texte('', 'valeur', xalign=1); h.pack_end(v, False, False, 0); self.valeurs[cle] = v; p.pack_start(h, False, False, 0)
            s = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL, adjustment=Gtk.Adjustment(value=liste.index(self.r[cle]), lower=0, upper=len(liste) - 1, step_increment=1, page_increment=1), draw_value=False, digits=0, round_digits=0); s.get_accessible().set_name(titre)
            s.connect('value-changed', lambda w, cle=cle, liste=liste: self.changer(cle, liste[int(round(w.get_value()))])); p.pack_start(s, False, False, 0)
        return p

    def bloc_options(self):
        p = boite(True, 10, 'panneau')
        for cle, titre in (('tous_ecrans', 'Afficher la vidéo sur tous les écrans'), ('verrouiller', 'Demander le mot de passe au retour')):
            h = boite(False, 10); h.pack_start(texte(titre), True, True, 0); s = Gtk.Switch(active=self.r[cle], valign=Gtk.Align.CENTER); s.get_accessible().set_name(titre); s.connect('notify::active', lambda w, _, cle=cle: self.changer(cle, w.get_active())); h.pack_end(s, False, False, 0); p.pack_start(h, False, False, 0)
        return p

    def taille(self):
        d = self.get_display(); m = d.get_primary_monitor() or d.get_monitor(0); g, e = m.get_geometry(), m.get_scale_factor(); return g.width * e, g.height * e

    def changer(self, cle, v):
        if not self.pret or self.r[cle] == v: return
        self.r[cle] = v; self.message = None; self.actualiser()

    def actualiser(self):
        r = self.r; L, H = self.taille(); v = commun.choisir(r['resolution'], L, H); ecart = abs(v[1] / v[2] / (L / H) - 1) > .02
        self.etat.set_text('Veille activée' if r['actif'] else 'Veille désactivée'); self.valeurs['attente'].set_text(commun.duree(r['attente'])); self.valeurs['extinction'].set_text(commun.duree(r['extinction']) if r['extinction'] else 'Jamais')
        self.legende.set_text(f'Vidéo {v[1]} × {v[2]}, format {v[3]}'); self.sous.set_text("Format différent de cet écran : des bandes noires resteront visibles." if ecart else 'Remplit tout votre écran.'); self.frise.queue_draw(); self.montrer(v)
        self.annoncer()

    def a_appliquer(self): return self.r != self.applique or bool(self.r['actif'] and commun.conflits(self.r['attente']))

    def resume(self):
        r = self.r
        if not r['actif']: return "La vidéo ne se lancera pas."
        return f"Vidéo après {commun.duree(r['attente'])} sans activité, " + (f"écran éteint {commun.duree(r['extinction'])} plus tard." if r['extinction'] else 'écran jamais éteint.')

    def annoncer(self):
        """Dit toujours où en sont les réglages : à appliquer, appliqués au système, ou en erreur."""
        c = commun.conflits(self.r['attente']) if self.r['actif'] else []
        if self.message: etat, titre, aide = self.message
        elif not self.a_appliquer(): etat, titre, aide = 'ok', f'Réglages appliqués à {self.systeme}', self.resume()
        elif c: etat, titre, aide = 'attente', 'Réglages pas encore appliqués', f"« Appliquer » reculera aussi la mise en veille de {self.systeme}, réglée sur {commun.duree(max(1, min(x[2] for x in c) // 60))}."
        else: etat, titre, aide = 'attente', 'Réglages pas encore appliqués', f'Cliquez sur « Appliquer » pour les activer sur {self.systeme}.'
        self.bandeau_titre.set_text(titre); self.bandeau_aide.set_text(aide); self.voyant_etat = etat; self.voyant.queue_draw(); b = self.bandeau.get_style_context()
        for k in ('ok', 'attente', 'erreur'): (b.add_class if k == etat else b.remove_class)(k)
        s = self.appliquer_b.get_style_context(); (s.add_class if etat != 'ok' else s.remove_class)('principal')

    def dessiner_voyant(self, _, c):
        etat = getattr(self, 'voyant_etat', 'ok'); k = {'ok': (.36, .92, .66), 'attente': ORANGE, 'erreur': (1, .42, .42)}[etat]; c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.arc(13, 13, 11, 0, 6.2832); c.set_source_rgba(*k, .18); c.fill_preserve(); c.set_source_rgba(*k, 1); c.set_line_width(2); c.stroke(); c.set_line_width(2.6)
        if etat == 'ok': c.move_to(8, 13.5); c.line_to(11.6, 17); c.line_to(18, 9.5); c.stroke()
        else: c.move_to(13, 7.5); c.line_to(13, 14); c.stroke(); c.arc(13, 18.2, 1.5, 0, 6.2832); c.fill()
        return False

    def appliquer(self, *_):
        """Enregistre, lève les délais du système qui passeraient avant, relance la surveillance, puis vérifie."""
        try:
            commun.ecrire(self.r)
            if self.r['actif']: commun.corriger(self.r['attente'])
            commun.lancer_surveillance()
        except (OSError, GLib.Error) as e:
            self.message = ('erreur', 'Réglages non appliqués', f'{getattr(e, "strerror", None) or e}.'); self.annoncer(); return False
        self.appliquer_b.set_label('Application…'); self.appliquer_b.set_sensitive(False); GLib.timeout_add(900, self.verifier); return True

    def verifier(self):
        lus = commun.lire(); self.appliquer_b.set_sensitive(True)
        if lus == self.r and commun.pid_surveillance() and not (self.r['actif'] and commun.conflits(self.r['attente'])):
            self.applique = dict(self.r); self.message = ('ok', f"Réglages appliqués à {self.systeme} ({time.strftime('%H:%M')})", self.resume()); self.appliquer_b.set_label('Appliqué'); GLib.timeout_add(3000, lambda: self.appliquer_b.set_label('Appliquer'))
        else:
            if lus != self.r: aide = "Le fichier de réglages n'a pas pu être écrit."
            elif not commun.pid_surveillance(): aide = 'La veille ne démarre pas. Fermez puis rouvrez votre session, et réessayez.'
            else: aide = f"{self.systeme} garde sa propre mise en veille. Modifiez-la dans les paramètres d'énergie du système."
            self.message = ('erreur', 'Réglages non appliqués', aide); self.appliquer_b.set_label('Appliquer')
        self.annoncer(); return False

    def conditions(self, *_):
        d = Gtk.Dialog(title="Conditions d'utilisation", transient_for=self, modal=True, resizable=False, use_header_bar=False); d.get_style_context().add_class('nb'); d.set_decorated(False)
        z = d.get_content_area(); z.set_border_width(0); p = boite(True, 4, 'panneau'); z.add(p); p.add(texte("Conditions d'utilisation", 'nom'))
        for t, a in CONDITIONS: l = texte(t, 'titre'); l.set_margin_top(10); p.add(l); p.add(texte(a, 'aide', wrap=True, max_width_chars=64))
        l = texte('© 2026 Nbility, tous droits réservés. Demander un accord : nbility.fr/contact', 'aide', selectable=True, can_focus=False); l.set_margin_top(12); p.add(l)
        b = self.bouton('Fermer', lambda _: d.response(1)); b.set_halign(Gtk.Align.END); b.set_margin_top(12); p.add(b); d.show_all(); b.grab_focus(); d.run(); d.destroy()

    def fermeture(self, *_):
        if self.r == self.applique or (self.applique is None and self.r == commun.lire()): return False  # rien n'a été changé
        d = Gtk.Dialog(title='Appliquer les réglages ?', transient_for=self, modal=True, resizable=False, use_header_bar=False); d.get_style_context().add_class('nb'); d.set_decorated(False)
        z = d.get_content_area(); z.set_border_width(0); p = boite(True, 6, 'panneau'); z.add(p); p.add(texte('Appliquer vos modifications ?', 'titre')); p.add(texte(f"Sans cela, {self.systeme} gardera les réglages précédents.", 'aide')); h = boite(False, 10); h.set_margin_top(12); p.add(h)
        for t, rep, k in (('Appliquer et fermer', 1, True), ('Fermer sans appliquer', 2, False), ('Annuler', 3, False)): h.pack_end(self.bouton(t, lambda _, rep=rep: d.response(rep), k), False, False, 0)
        d.show_all(); rep = d.run(); d.destroy()
        if rep == 1: return not self.appliquer_et_fermer()
        return rep != 2

    def appliquer_et_fermer(self):
        if not self.appliquer(): return False
        self.verifier(); return self.message[0] == 'ok'

    def montrer(self, v):
        if getattr(self, 'format', None) == v[3]: return
        self.format = v[3]; a = v[1] / v[2]; l = min(520, int(250 * a)); h = int(l / a); self.place = ((SCENE_L - l) // 2, 4 + (250 - h) // 2, l, h); self.plateau.queue_resize()
        try:
            if self.video: self.video.ouvrir(commun.apercu(v))
            else: self.video = Lecture(commun.apercu(v), logiciel=True, remplir=True); self.cadre.pack_start(self.video.image, True, True, 0); self.video.image.show()
            self.video.demarrer()
        except RuntimeError as e: self.sous.set_text(f'Aperçu indisponible : {e}.')

    def animer(self):
        if self.test is None and self.is_active(): self.decor.t += .045; self.decor.queue_draw()
        return True

    def tester(self, *_):
        if self.test: return
        commun.ecrire(self.r, commun.ESSAI); l = Gio.SubprocessLauncher.new(Gio.SubprocessFlags.NONE); l.setenv('ECRAN_VEILLE_REGLAGES', commun.ESSAI, True)  # essaie ce qui est affiché, sans l'appliquer
        self.video and self.video.arreter(); self.test = l.spawnv([sys.executable, commun.PROGRAMME, '--afficher']); self.test.wait_async(None, self.teste)
    def teste(self, p, res):
        p.wait_finish(res); self.test = None; self.video and self.video.demarrer_ou_reprendre()
        if p.get_exit_status(): self.message = ('erreur', 'Essai impossible', "La vidéo n'a pas pu être lue sur ce PC."); self.annoncer()


class MiseAJour(Gtk.Dialog):
    """Suit la mise à jour pas à pas : recherche, accord, téléchargement, mot de passe, redémarrage."""
    def __init__(self, parent):
        super().__init__(title='Mise à jour', transient_for=parent, modal=True, resizable=False, use_header_bar=False); self.get_style_context().add_class('nb'); self.set_decorated(False)
        self.principale = parent; self.annule = threading.Event(); self.occupe = self.fini = False; z = self.get_content_area(); z.set_border_width(0); p = boite(True, 6, 'panneau'); z.add(p)
        self.t = texte('', 'titre'); self.a = texte('', 'aide', wrap=True, max_width_chars=60, width_chars=60); self.b = Gtk.ProgressBar(margin_top=8); self.h = boite(False, 10); self.h.set_margin_top(12)
        for w in (self.t, self.a, self.b, self.h): p.add(w)
        self.connect('delete-event', lambda *_: self.quitter()); self.show_all()
        self.etape('Recherche d’une nouvelle version…', f'Version installée : {commun.VERSION}.', [('Annuler', self.quitter, False)]); self.travail(maj.chercher, self.trouve)

    def etape(self, titre, aide, boutons=(), barre=False):
        self.t.set_text(titre); self.a.set_text(aide); self.b.set_visible(barre)
        for w in self.h.get_children(): self.h.remove(w)
        for i, (t, action, k) in enumerate(boutons):
            b = self.principale.bouton(t, lambda _, action=action: action(), k); self.h.pack_end(b, False, False, 0); b.show()
            if i == 0: b.grab_focus()
        self.h.set_visible(bool(boutons)); self.resize(1, 1)

    def travail(self, f, suite, *args):
        """Exécute f sans figer la fenêtre, puis passe le résultat à suite."""
        def fil():
            try: r, e = f(*args), None
            except Exception as x: r, e = None, x
            GLib.idle_add(self.suivre, r, e, suite)
        threading.Thread(target=fil, daemon=True).start()

    def suivre(self, r, e, suite):
        if self.fini: return False
        self.occupe = False
        if isinstance(e, maj.Annule): self.quitter()
        elif e: self.etape('Mise à jour impossible', str(e) if isinstance(e, maj.Echec) else 'Une erreur inattendue est survenue. Réessayez plus tard.', [('Fermer', self.quitter, False)])
        else: suite(r)
        return False

    def trouve(self, m):
        if not m: return self.etape('Votre application est à jour', f'La version {commun.VERSION} est la plus récente.', [('Fermer', self.quitter, False)])
        self.m = m; self.etape(f"La version {m['version']} est disponible", f"Vous utilisez la version {commun.VERSION}. Téléchargement : {m['taille'] / 1e6:.0f} Mo. Votre mot de passe sera demandé avant l'installation. Les réglages déjà appliqués sont conservés.", [('Installer', self.charger, True), ('Plus tard', self.quitter, False)])

    def charger(self):
        self.b.set_fraction(0); self.vu = 0; self.etape(f"Téléchargement de la version {self.m['version']}", f"0 sur {self.m['taille'] / 1e6:.0f} Mo", [('Annuler', self.quitter, False)], True)
        self.travail(maj.telecharger, self.poser, self.m, self.avance, self.annule)

    def avance(self, lu):  # appelé par le téléchargement ; l'affichage suit au plus une fois par Mo
        mo = int(lu / 1e6)
        if mo != self.vu: self.vu = mo; GLib.idle_add(self.montrer_avance, mo, lu / self.m['taille'])
    def montrer_avance(self, mo, part):
        if not self.fini and self.b.get_visible(): self.a.set_text(f"{mo} sur {self.m['taille'] / 1e6:.0f} Mo"); self.b.set_fraction(part)
        return False

    def poser(self, chemin):
        self.occupe = True; self.etape('Installation…', 'Le fichier est vérifié. Entrez votre mot de passe quand le système le demande, puis patientez un instant.'); self.travail(maj.installer, self.pose, chemin, self.m['sha'])

    def pose(self, _):
        perdu = ' Vos dernières modifications, non appliquées, seront à refaire.' if self.principale.r != self.principale.applique else ''
        self.etape('Mise à jour installée', f"Redémarrez l'application pour utiliser la version {self.m['version']}.{perdu}", [("Redémarrer l'application", self.relancer, True), ('Plus tard', self.quitter, False)])

    def relancer(self): app = self.principale.get_application(); app.relancer = True; self.quitter(); app.quit()

    def quitter(self):
        if not (self.occupe or self.fini): self.fini = True; self.annule.set(); self.destroy()  # une installation commencée va à son terme
        return True


def ouvrir():
    app = Gtk.Application(application_id='fr.nbility.EcranVeille')
    def activer(a):
        f = a.get_active_window() or Fenetre(a); f.present()
    app.connect('activate', activer); commun.lancer_surveillance(); code = app.run(sys.argv[:1])
    if getattr(app, 'relancer', False): os.execv(sys.executable, [sys.executable, commun.PROGRAMME])  # après une mise à jour
    return code
