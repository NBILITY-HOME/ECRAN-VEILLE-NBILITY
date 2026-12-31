<picture><source media="(max-width: 640px)" srcset="vitrine/images/ouverture-fr-mobile.svg"><img src="vitrine/images/ouverture-fr.svg" width="100%" alt="Ecran de veille NBILITY, pour Ubuntu et Linux Mint. Un poste inactif ? Une vitrine pour votre entreprise."></picture>

<div align="center">

**Français** &nbsp;|&nbsp; [English](README.en.md)

<a href="#installer-en-deux-lignes"><img src="vitrine/images/etiquette-version.svg" height="28" alt="Version 1.2.0"></a> <img src="vitrine/images/etiquette-ubuntu.svg" height="28" alt="Ubuntu 24.04, 26.04"> <img src="vitrine/images/etiquette-mint.svg" height="28" alt="Linux Mint 21.3, 22.3">

</div>

**Ecran de veille NBILITY** occupe l’écran quand vous le quittez. Après un temps sans activité, une vidéo soignée s’affiche en plein écran, au format exact de votre moniteur. Puis l’écran s’éteint tout seul. Un geste, et votre travail est là, intact.

<div align="center">

<a href="https://github.com/NBILITY-HOME/ECRAN-VEILLE-NBILITY/releases/download/v1.2.0/ecran-veille-nbility_1.2.0_all.deb"><img src="vitrine/images/bouton-telecharger-fr.svg" height="50" alt="Télécharger le .deb"></a> <a href="#installer-en-deux-lignes"><img src="vitrine/images/bouton-installer-fr.svg" height="50" alt="Installer en deux lignes"></a>

</div>

## La vidéo, en mouvement

<img src="vitrine/images/video-en-mouvement.webp" width="100%" alt="Extrait de la vidéo de veille : le logo NBILITY s’assemble dans un décor bleu nuit.">

Extrait allégé pour cette page. La vidéo installée dure une minute, tourne en boucle et défile à 60 images par seconde.

## Quatre gestes, et c’est réglé

<picture><source media="(max-width: 640px)" srcset="vitrine/images/gestes-fr-mobile.svg"><img src="vitrine/images/gestes-fr.svg" width="100%" alt="Installer, régler, appliquer, laisser faire."></picture>

## Installer en deux lignes

Ouvrez un terminal, collez, laissez faire :

```bash
wget https://github.com/NBILITY-HOME/ECRAN-VEILLE-NBILITY/releases/download/v1.2.0/ecran-veille-nbility_1.2.0_all.deb
sudo apt install ./ecran-veille-nbility_1.2.0_all.deb
```

Le fichier pèse environ 780 Mo, car il contient la vidéo dans les huit résolutions. Les composants nécessaires s’installent en même temps.

Ouvrez ensuite **Ecran de veille NBILITY** dans le menu, puis cliquez sur **Appliquer**. Le bandeau passe au vert : c’est en marche, et ce sera le cas à chaque ouverture de session.

**Mettre à jour :** cliquez sur **Mettre à jour** dans l’application. Elle télécharge la nouvelle version, la contrôle, puis demande votre mot de passe. Vos réglages sont conservés. Avant la version 1.2.0, ce bouton n’existe pas : relancez les deux lignes ci-dessus.

## Ce que l’application fait pour vous

<table>
<tr><td width="84"><img src="vitrine/images/icone-formats.svg" width="60" height="60" alt=""></td><td><b>Elle s’adapte à votre écran</b><br>Le format est reconnu automatiquement, du 16:10 à l’ultra-large 32:9. Rien n’est étiré, rien n’est coupé.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-horloge.svg" width="60" height="60" alt=""></td><td><b>Elle suit votre rythme</b><br>La vidéo démarre après 1 minute à 1 heure sans activité. L’écran s’éteint ensuite après 1 minute à 2 heures, ou jamais.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-appliquer.svg" width="60" height="60" alt=""></td><td><b>Elle confirme vos réglages</b><br>Orange : modifications en attente. Vert : réglages appliqués, avec l’heure. Vous n’avez pas à deviner.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-silence.svg" width="60" height="60" alt=""></td><td><b>Elle sait se taire</b><br>Quand une visioconférence ou un lecteur vidéo demande à garder l’écran allumé, la veille attend.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-bouclier.svg" width="60" height="60" alt=""></td><td><b>Elle garde vos données chez vous</b><br>Une fois installée, elle ne contacte aucun serveur, sauf GitHub quand vous cliquez sur « Mettre à jour ». Le mot de passe au retour est en option.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-reponse.svg" width="60" height="60" alt=""></td><td><b>Elle habille un écran, ou tous</b><br>Avec plusieurs moniteurs, choisissez d’afficher la vidéo sur un seul ou sur l’ensemble.</td></tr>
</table>

## Huit résolutions, quatre formats

<picture><source media="(max-width: 640px)" srcset="vitrine/images/formats-mobile.svg"><img src="vitrine/images/formats.svg" width="100%" alt="16:10 : 1920 × 1200, 2560 × 1600. 16:9 : 1920 × 1080, 2560 × 1440, 3840 × 2160. 21:9 : 2560 × 1080, 3440 × 1440. 32:9 : 3840 × 1080."></picture>

La vidéo a été calculée séparément pour chaque format, pas simplement redimensionnée.

## Tous les réglages sur un seul écran

<img src="vitrine/images/application-linux-mint.webp" width="100%" alt="Fenêtre de réglages de l’application sous Linux Mint 22.3, avec le bandeau vert « Réglages appliqués ».">

**Tester la veille** montre le résultat tout de suite, sans rien enregistrer.

## Questions fréquentes

<details>
<summary><b>Sur quels systèmes fonctionne-t-elle ?</b></summary>

Elle a été essayée sur Ubuntu 24.04 et 26.04, et sur Linux Mint 21.3 et 22.3 avec le bureau Cinnamon. Elle n’existe pas pour Windows ni pour macOS.

</details>

<details>
<summary><b>Que se passe-t-il quand je reviens ?</b></summary>

Un mouvement de souris ou une touche ferme la vidéo. Si vous avez activé l’option, votre mot de passe est demandé.

</details>

<details>
<summary><b>Puis-je afficher ma propre vidéo ?</b></summary>

Cette version diffuse la vidéo NBILITY. Pour un écran de veille à votre image, [écrivez-nous](https://nbility.fr/contact/).

</details>

<details>
<summary><b>Où sont mes réglages ?</b></summary>

Dans votre dossier personnel : `~/.config/ecran-veille-nbility/reglages.json`. Chaque utilisateur du PC a les siens.

</details>

<details>
<summary><b>Comment la désinstaller ?</b></summary>

```bash
sudo apt purge ecran-veille-nbility
```

</details>

## Votre entreprise à l’écran

<a href="https://nbility.fr/contact/"><picture><source media="(max-width: 640px)" srcset="vitrine/images/invitation-fr-mobile.svg"><img src="vitrine/images/invitation-fr.svg" width="100%" alt="Un écran de veille pour votre entreprise ? Votre logo, vos couleurs, vos messages : NBILITY le crée à votre image."></picture></a>

Un visiteur patiente à l’accueil, une équipe passe devant l’écran de l’atelier. Ce qu’ils voient peut raconter qui vous êtes. **[Parlez-nous de votre projet](https://nbility.fr/contact/)** ou découvrez [nos services](https://nbility.fr/nos-services/).

## Pour les développeurs

| Dossier | Contenu |
|---|---|
| [`application/`](application/LISEZMOI.md) | L’application et la fabrication du paquet `.deb` |
| [`sources/`](LISEZMOI.md) | La scène 3D et le calcul des vidéos |
| [`vitrine/`](vitrine/fabriquer.py) | Les images animées de cette page |

Un problème, une idée ? [Ouvrez un ticket](https://github.com/NBILITY-HOME/ECRAN-VEILLE-NBILITY/issues).

## Droits

© 2026 [NBILITY](https://nbility.fr). Tous droits réservés. L’application est offerte : vous pouvez l’installer et l’utiliser gratuitement sur tous vos postes. La copier, la modifier, la diffuser ou la vendre est interdit sans accord écrit de NBILITY. Le détail est dans la [licence d’utilisation](LICENSE.md).

La police Nunito est distribuée sous [licence SIL Open Font 1.1](https://openfontlicense.org) (© 2014 The Nunito Project Authors). Ubuntu est une marque de Canonical Ltd. Ubuntu et Linux Mint sont cités pour indiquer la compatibilité, sans lien commercial avec NBILITY.
