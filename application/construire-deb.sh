#!/bin/bash
# Fabrique le paquet .deb.  Usage : ./construire-deb.sh <dossier des vidéos> <dossier de sortie>
set -euo pipefail; umask 022
ID=ecran-veille-nbility; ICI="$(cd "$(dirname "$0")" && pwd)"; VERSION="$(sed -n "s/^VERSION = '\([0-9.]*\)'.*/\1/p" "$ICI/app/commun.py")"; [ -n "$VERSION" ]; VID="$(cd "$1" && pwd)"; SORTIE="$(cd "$2" && pwd)"
R="$(mktemp -d /tmp/$ID.XXXXXX)"; trap 'rm -r -- "$R"' EXIT; chmod 755 "$R"; P="$R/usr/share"
mkdir -p "$R/DEBIAN" "$R/usr/bin" "$R/etc/xdg/autostart" "$P/$ID/videos" "$P/applications" "$P/icons/hicolor/scalable/apps" "$P/fonts/truetype/$ID" "$P/doc/$ID"
install -m 644 "$ICI"/app/{commun,lecteur,maj,reglages}.py "$ICI"/app/{style.css,logo.svg} "$P/$ID/"; install -m 755 "$ICI"/app/{veille.py,installer-maj} "$P/$ID/"; install -Dm 644 "$ICI/app/fr.nbility.ecran-veille.policy" "$P/polkit-1/actions/fr.nbility.ecran-veille.policy"
for v in 1920x1080 2560x1440 3840x2160 1920x1200 2560x1600 2560x1080 3440x1440 3840x1080 apercu-16-9 apercu-16-10 apercu-21-9 apercu-32-9; do install -m 644 "$VID/$v.mp4" "$P/$ID/videos/"; done
install -m 644 "$ICI"/polices/*.ttf "$P/fonts/truetype/$ID/"; install -m 644 "$ICI/icone.svg" "$P/icons/hicolor/scalable/apps/$ID.svg"; ln -s "../share/$ID/veille.py" "$R/usr/bin/$ID"
cat > "$P/applications/$ID.desktop" <<F
[Desktop Entry]
Type=Application
Name=Ecran de veille NBILITY
Comment=Régler la vidéo de veille NBILITY
Exec=$ID
Icon=$ID
Terminal=false
Categories=Settings;DesktopSettings;
Keywords=veille;écran;économiseur;vidéo;NBILITY;
StartupWMClass=$ID
Actions=afficher;

[Desktop Action afficher]
Name=Afficher la veille maintenant
Exec=$ID --afficher
F
cat > "$R/etc/xdg/autostart/$ID.desktop" <<F
[Desktop Entry]
Type=Application
Name=Ecran de veille NBILITY
Comment=Affiche la vidéo NBILITY après le temps d'inactivité choisi
Exec=$ID --surveillance
Icon=$ID
Terminal=false
X-GNOME-Autostart-enabled=true
X-GNOME-Autostart-Delay=10
F
echo "/etc/xdg/autostart/$ID.desktop" > "$R/DEBIAN/conffiles"
install -m 644 "$ICI/../LICENSE.md" "$P/doc/$ID/"
cat > "$P/doc/$ID/copyright" <<F
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: Ecran de veille NBILITY

Files: *
Copyright: 2026 NBILITY
License: Proprietary
 Tous droits réservés. Utilisation gratuite sur tous vos postes. Copie,
 modification, diffusion et vente interdites sans accord écrit de NBILITY.
 .
 Texte complet : /usr/share/doc/$ID/LICENSE.md

Files: usr/share/fonts/truetype/$ID/*
Copyright: 2014 The Nunito Project Authors (https://github.com/googlefonts/nunito)
License: OFL-1.1
 Police sous licence SIL Open Font License 1.1 : https://openfontlicense.org
F
printf '%s\n' "$ID (1.2.0) stable; urgency=medium" "" "  * Bouton Mettre à jour, sans aucune connexion avant le clic." "" " -- NBILITY <contact@nbility.fr>  Thu, 31 Dec 2026 14:00:00 +0100" "" "$ID (1.1.1) stable; urgency=medium" "" "  * Mention des droits et conditions d'utilisation dans la fenêtre de réglages." "" " -- NBILITY <contact@nbility.fr>  Thu, 31 Dec 2026 13:00:00 +0100" "" "$ID (1.1.0) stable; urgency=medium" "" "  * Bouton Appliquer, avec confirmation. Prise en charge d'Ubuntu (GNOME)." "" " -- NBILITY <contact@nbility.fr>  Thu, 31 Dec 2026 04:00:00 +0100" "" "$ID (1.0.0) stable; urgency=medium" "" "  * Écran de paramétrage, vidéos 16:9, 16:10, 21:9 et 32:9." "" " -- NBILITY <contact@nbility.fr>  Thu, 31 Dec 2026 00:00:00 +0100" | gzip -9n > "$P/doc/$ID/changelog.gz"
cat > "$R/DEBIAN/control" <<F
Package: $ID
Version: $VERSION
Section: x11
Priority: optional
Architecture: all
Maintainer: NBILITY <contact@nbility.fr>
Homepage: https://nbility.fr
Installed-Size: $(du -sk "$R" | cut -f1)
Depends: python3 (>= 3.8), python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, gir1.2-pango-1.0, gir1.2-gdkpixbuf-2.0, gir1.2-gstreamer-1.0, librsvg2-common, gstreamer1.0-plugins-base, gstreamer1.0-plugins-good, gstreamer1.0-libav, gstreamer1.0-gtk3, gstreamer1.0-gl, libx11-6, libxss1, x11-xserver-utils, pkexec | policykit-1, ca-certificates
Description: Ecran de veille NBILITY
 Pour Linux Mint et Ubuntu. Affiche la vidéo NBILITY en plein écran après un temps sans activité, puis
 éteint l'écran. Un écran de paramétrage permet de choisir la résolution
 (16:9, 16:10, 21:9 et ultra-large 32:9), le temps de déclenchement et le
 temps avant la mise en veille de l'écran.
F
F="$SORTIE/${ID}_${VERSION}_all.deb"; dpkg-deb --root-owner-group -Zgzip -z1 --build "$R" "$F.tmp" >/dev/null; mv "$F.tmp" "$F"; ls -lh "$F"
