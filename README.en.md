<picture><source media="(max-width: 640px)" srcset="vitrine/images/ouverture-en-mobile.svg"><img src="vitrine/images/ouverture-en.svg" width="100%" alt="Ecran de veille NBILITY, for Ubuntu and Linux Mint. An idle computer? A showcase for your company."></picture>

<div align="center">

[Français](README.md) &nbsp;|&nbsp; **English**

<a href="#install-in-two-lines"><img src="vitrine/images/etiquette-version.svg" height="28" alt="Version 1.2.0"></a> <img src="vitrine/images/etiquette-ubuntu.svg" height="28" alt="Ubuntu 24.04, 26.04"> <img src="vitrine/images/etiquette-mint.svg" height="28" alt="Linux Mint 21.3, 22.3">

</div>

**Ecran de veille NBILITY** (“NBILITY screensaver”) takes over the screen when you step away. After a while without activity, a polished video plays full screen, in the exact format of your monitor. Then the screen turns itself off. One move, and your work is right where you left it.

<div align="center">

<a href="https://github.com/NBILITY-HOME/ECRAN-VEILLE-NBILITY/releases/download/v1.2.0/ecran-veille-nbility_1.2.0_all.deb"><img src="vitrine/images/bouton-telecharger-en.svg" height="50" alt="Download the .deb"></a> <a href="#install-in-two-lines"><img src="vitrine/images/bouton-installer-en.svg" height="50" alt="Install in two lines"></a>

</div>

## The video, in motion

<img src="vitrine/images/video-en-mouvement.webp" width="100%" alt="Excerpt from the screensaver video: the NBILITY logo assembles in a midnight blue scene.">

Lighter excerpt made for this page. The installed video lasts one minute, loops and plays at 60 frames per second.

## Four steps and you are set

<picture><source media="(max-width: 640px)" srcset="vitrine/images/gestes-en-mobile.svg"><img src="vitrine/images/gestes-en.svg" width="100%" alt="Install, choose, apply, relax."></picture>

## Install in two lines

Open a terminal, paste, and let it run:

```bash
wget https://github.com/NBILITY-HOME/ECRAN-VEILLE-NBILITY/releases/download/v1.2.0/ecran-veille-nbility_1.2.0_all.deb
sudo apt install ./ecran-veille-nbility_1.2.0_all.deb
```

The file is about 780 MB because it holds the video in all eight resolutions. Required components are installed at the same time.

Then open **Ecran de veille NBILITY** from the menu and click **Appliquer** (Apply). The banner turns green: it is running, and it will be every time you log in.

> [!NOTE]
> The application interface is in French. To update, click **Mettre à jour** in the application: it downloads the new version, checks it, then asks for your password. Your settings are kept. Versions before 1.2.0 do not have this button: run the two lines above again.

## What the application does for you

<table>
<tr><td width="84"><img src="vitrine/images/icone-formats.svg" width="60" height="60" alt=""></td><td><b>It fits your screen</b><br>The format is detected automatically, from 16:10 to ultra-wide 32:9. Nothing is stretched, nothing is cropped.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-horloge.svg" width="60" height="60" alt=""></td><td><b>It follows your pace</b><br>The video starts after 1 minute to 1 hour without activity. The screen then turns off after 1 minute to 2 hours, or never.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-appliquer.svg" width="60" height="60" alt=""></td><td><b>It confirms your settings</b><br>Orange: changes pending. Green: settings applied, with the time. No guessing.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-silence.svg" width="60" height="60" alt=""></td><td><b>It knows when to stay quiet</b><br>When a video call or a media player asks to keep the screen on, the screensaver waits.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-bouclier.svg" width="60" height="60" alt=""></td><td><b>It keeps your data at home</b><br>Once installed, it contacts no server, except GitHub when you click the update button. Asking for the password on return is optional.</td></tr>
<tr><td width="84"><img src="vitrine/images/icone-reponse.svg" width="60" height="60" alt=""></td><td><b>It dresses one screen, or all of them</b><br>With several monitors, play the video on a single one or on every one.</td></tr>
</table>

## Eight resolutions, four formats

<picture><source media="(max-width: 640px)" srcset="vitrine/images/formats-mobile.svg"><img src="vitrine/images/formats.svg" width="100%" alt="16:10: 1920 × 1200, 2560 × 1600. 16:9: 1920 × 1080, 2560 × 1440, 3840 × 2160. 21:9: 2560 × 1080, 3440 × 1440. 32:9: 3840 × 1080."></picture>

The video was rendered separately for each format, not simply resized.

## Every setting on a single screen

<img src="vitrine/images/application-linux-mint.webp" width="100%" alt="The application’s settings window on Linux Mint 22.3, with the green “settings applied” banner.">

**Tester la veille** (Test the screensaver) shows the result right away, without saving anything.

## Frequently asked questions

<details>
<summary><b>Which systems does it run on?</b></summary>

It has been tested on Ubuntu 24.04 and 26.04, and on Linux Mint 21.3 and 22.3 with the Cinnamon desktop. There is no Windows or macOS version.

</details>

<details>
<summary><b>What happens when I come back?</b></summary>

Moving the mouse or pressing a key closes the video. If you enabled the option, your password is requested.

</details>

<details>
<summary><b>Can I play my own video?</b></summary>

This version plays the NBILITY video. For a screensaver in your own image, [write to us](https://nbility.fr/contact/).

</details>

<details>
<summary><b>Where are my settings?</b></summary>

In your home folder: `~/.config/ecran-veille-nbility/reglages.json`. Each user of the computer has their own.

</details>

<details>
<summary><b>How do I uninstall it?</b></summary>

```bash
sudo apt purge ecran-veille-nbility
```

</details>

## Your company on screen

<a href="https://nbility.fr/contact/"><picture><source media="(max-width: 640px)" srcset="vitrine/images/invitation-en-mobile.svg"><img src="vitrine/images/invitation-en.svg" width="100%" alt="A screensaver for your company? Your logo, your colours, your messages: NBILITY creates it in your own image."></picture></a>

A visitor waits in the lobby, a team walks past the workshop screen. What they see can tell them who you are. **[Tell us about your project](https://nbility.fr/contact/)** or discover [our services](https://nbility.fr/nos-services/) (website in French).

## For developers

| Folder | Contents |
|---|---|
| [`application/`](application/LISEZMOI.md) | The application and the `.deb` build |
| [`sources/`](LISEZMOI.md) | The 3D scene and the video rendering |
| [`vitrine/`](vitrine/fabriquer.py) | The animated images of this page |

The technical notes are in French. A problem, an idea? [Open an issue](https://github.com/NBILITY-HOME/ECRAN-VEILLE-NBILITY/issues).

## Rights

© 2026 [NBILITY](https://nbility.fr). All rights reserved. The application is offered free of charge: you may install and use it on all your computers. Copying, modifying, distributing or selling it is forbidden without NBILITY’s written consent. See the [terms of use](LICENSE.md#terms-of-use-ecran-de-veille-nbility).

The Nunito font is distributed under the [SIL Open Font License 1.1](https://openfontlicense.org) (© 2014 The Nunito Project Authors). Ubuntu is a trademark of Canonical Ltd. Ubuntu and Linux Mint are named to indicate compatibility only, with no commercial relationship with NBILITY.
