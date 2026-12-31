# Ecran de veille NBILITY (paquet .deb)

Installeur : `../ecran-veille-nbility_1.2.0_all.deb` (le même pour tous les PC sous Linux Mint 21.3 et 22.3, Ubuntu 24.04 et 26.04 : versions essayées).

## Installer sur un PC

Copier le fichier `.deb` sur le PC, puis double-cliquer dessus et choisir « Installer ». Ou dans un terminal ouvert dans son dossier :

    sudo apt install ./ecran-veille-nbility_1.2.0_all.deb

Les dépendances s'installent en même temps : le PC doit être connecté à Internet. Ne pas utiliser `dpkg -i`, qui ne les installe pas.
Ouvrir ensuite « Ecran de veille NBILITY » dans le menu, choisir les réglages et cliquer sur **Appliquer**. Le bandeau devient vert : « Réglages appliqués à Linux Mint 22.3 (14:05) ». La veille est alors active, puis à chaque ouverture de session.

Mettre à jour : bouton « Mettre à jour » de l'application (à partir de la 1.2.0), ou installer le nouveau `.deb` par-dessus. Désinstaller : `sudo apt purge ecran-veille-nbility`.

## Fonctionnement

- Rien n'est enregistré avant un clic sur « Appliquer ». Bandeau orange : modifications en attente. Vert : enregistrées, relues, et surveillance en marche. Rouge : non appliquées, avec la raison.
- « Tester la veille » montre les réglages affichés, même non appliqués.
- « Appliquer » recule aussi le délai de veille du système s'il est plus court que celui de la vidéo.
- Réglages de chaque utilisateur : `~/.config/ecran-veille-nbility/reglages.json`.
- La veille ne se lance pas pendant un jeu, une vidéo ou une visio qui demande à garder l'écran allumé.
- Si la carte graphique refuse la lecture, la vidéo est relue sans elle.
- L'ancien script `veille-nbility.py` est arrêté et son démarrage automatique renommé en `.remplace`.

- « Mettre à jour » (`maj.py`) interroge la dernière version publiée sur GitHub, seulement au clic. Le fichier est comparé à l'empreinte SHA-256 donnée par GitHub, puis `installer-maj` l'installe en administrateur (`pkexec`), après en avoir contrôlé sa propre copie. Il faut environ 2,5 Go libres pendant l'opération.

## Publier une version

Le bouton cherche une version publiée (« Release », ni brouillon ni préversion) nommée `vX.Y.Z`, avec un fichier `ecran-veille-nbility_X.Y.Z_all.deb`. Respecter ces noms, sinon aucun PC ne verra la mise à jour.

## Refaire le paquet

- `app/` : `reglages.py` (écran de paramétrage), `style.css` (aspect), `lecteur.py` (vidéo et extinction), `veille.py` (surveillance), `commun.py` (résolutions, durées proposées).
- `preparer-visuels.py <../sources>` : police, logo et icône.
- `construire-deb.sh <dossier des vidéos> <dossier de sortie>` : paquet. Augmenter `VERSION` dans `app/commun.py` et compléter l'historique à chaque nouvelle version.
- Vidéos : extraire celles du paquet avec `dpkg-deb -x`, ou les refaire. Copier `../sources/` hors de Nextcloud, lancer `npm install`, puis `morceaux.sh` (calcule les morceaux manquants, reprise possible) et `assembler.sh 169`, `219` et `1610`. Le 32:9 est `../veille-nbility-3840x1080.mp4`, à copier sous le nom `3840x1080.mp4`, avec un aperçu `apercu-32-9.mp4` en 720x202.
- Sans carte graphique disponible (par exemple pilote NVIDIA mis à jour sans redémarrage), `rendu-processeur.sh` remplace `node rendu.mjs`, en plus lent.

Le dépôt Git contient le code, pas les vidéos ni le `.deb`, trop lourds pour lui. Le `.deb` se télécharge dans les versions publiées du dépôt (« Releases »).
