# Ecran de veille NBILITY

Un écran de veille vidéo pour Ubuntu et Linux Mint. Après un temps sans activité, la vidéo NBILITY s'affiche en plein écran, au format exact de l'écran, puis l'écran s'éteint tout seul.

![Aperçu de la vidéo de veille](apercu-veille.jpg)

## Installer

Dans un terminal :

```bash
wget https://github.com/NBILITY-HOME/ECRAN-VEILLE-NBILITY/releases/download/v1.1.0/ecran-veille-nbility_1.1.0_all.deb
sudo apt install ./ecran-veille-nbility_1.1.0_all.deb
```

Le fichier pèse environ 780 Mo. Les composants nécessaires s'installent en même temps. Ouvrez ensuite « Ecran de veille NBILITY » dans le menu, puis cliquez sur **Appliquer**.

Versions essayées : Ubuntu 24.04 et 26.04, Linux Mint 21.3 et 22.3.

## Réglages

- Résolution automatique, ou huit résolutions en 16:9, 16:10, 21:9 et 32:9
- Départ de la vidéo : de 1 minute à 1 heure sans activité
- Extinction de l'écran : après 1 minute à 2 heures de vidéo, ou jamais
- Tous les écrans ou un seul, mot de passe au retour en option

Une fois installée, l'application ne contacte aucun serveur.

## Désinstaller

```bash
sudo apt purge ecran-veille-nbility
```

## Un écran de veille à l'image de votre entreprise

NBILITY peut créer le vôtre, avec votre logo, vos couleurs et vos messages : https://nbility.fr/contact/

## Pour les développeurs

Fabrication du paquet : [application/LISEZMOI.md](application/LISEZMOI.md). Fabrication des vidéos : [LISEZMOI.md](LISEZMOI.md).

## Droits

© 2026 NBILITY. Tous droits réservés. La police Nunito est distribuée sous [licence SIL Open Font 1.1](https://openfontlicense.org) (© 2014 The Nunito Project Authors).
