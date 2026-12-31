# Vidéos NBILITY

- `ecran-veille-nbility_1.1.0_all.deb` : application « Ecran de veille NBILITY » à installer sur chaque PC sous Linux Mint ou Ubuntu (mode d'emploi : `application/LISEZMOI.md`). Elle remplace la veille manuelle décrite ci-dessous.
- `veille-nbility-3840x1080.mp4` : écran de veille en boucle (60 s, 60 images/s, sans son), à la taille exacte de l'écran.
- `veille-nbility.py` : lance la vidéo en plein écran. `--attente 10` = se déclenche après 10 min d'inactivité ; `--duree 60` = s'arrête après 60 min pour laisser l'écran s'éteindre.
- `nbility-video-site-nouvelle-fin.mp4` : vidéo de la page « À propos » avec la nouvelle fin (1920x1080, 62,8 s, son d'origine).

La veille démarre avec la session, après 10 min sans activité (fichier `~/.config/autostart/veille-nbility.desktop`). Pour changer le délai, modifier `--attente 10` dans ce fichier ; pour l'arrêter, le supprimer ou la décocher dans « Applications au démarrage ».

## Refaire ou modifier

Logo animé en 3D (choc, lettres, reflets, slogan) : `sources/logo3d.js`. Textes et icônes des offres : `sources/tableaux.js`. Slogan : `scene.js` et `fin.js`. Rendu commun : `sources/commun.js`. Décor de la veille : `sources/scene.js`. Fin de la vidéo du site : `sources/fin.js` (utilise `DATA SITE/VIDEO/Footage/M_prerender_2`, via un lien nommé `decor`).

Copier `sources/` hors de Nextcloud, puis :

    npm install
    node rendu.mjs photo "4.6,49.5,54" essai                       # images de contrôle
    node rendu.mjs film 0 60 60 veille.mp4 --crf 18           # veille
    ln -s ".../Footage/M_prerender_2" decor
    node rendu.mjs film 55.4 62.8 25 fin.mp4 --m fin --w 1920 --h 1080 --crf 8

Dans la veille, le choc du logo est à 49,1 s. Dans la vidéo du site, il est à 56,04 s, sur un temps fort de la musique (les suivants : 57,82 et 59,60 s).

La fin se raccorde à l'image 1385 (55,4 s) de la vidéo d'origine `Nbility_Technologie.mp4`.
