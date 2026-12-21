# 🎮 Smart Remote Web

Transformez votre smartphone en télécommande universelle pour PC et Smart TV via une interface web minimaliste et intuitive.

## ✨ Fonctionnalités

- 🖱️ **Trackpad tactile** - Contrôle fluide de la souris
- 👆 **Gestes intuitifs** - Tap, double-tap, swipe
- ⌨️ **Clavier virtuel** - Saisie de texte à distance
- 📶 **Réseau local** - Fonctionne sans Internet
- 🔒 **Sécurisé** - Appairage par QR code, un jeton par téléphone, révocable depuis le PC
- 🔁 **Appairage persistant** - Le téléphone se reconnecte seul, même après un redémarrage du PC
- 📱 **PWA** - Installable sur smartphone
- 🎨 **Interface moderne** - Design minimaliste et réactif
- 🔋 **Wake Lock** - Empêche la mise en veille du smartphone

## 🏗️ Architecture

```
Client (Smartphone)              Serveur (PC) - un seul processus Python
┌─────────────────┐              ┌────────────────────────────────────┐
│  HTML + CSS     │              │  aiohttp : HTTP + WebSocket + QR   │
│  JavaScript     │◄────────────►│                │                   │
│  (Gestures)     │  WebSocket   │                ▼                   │
└─────────────────┘              │  Backend d'entrée selon l'OS :     │
                                 │   • Linux   : uinput (X11+Wayland) │
                                 │   • Windows : pynput (SendInput)   │
                                 │   • macOS   : pynput (Quartz)      │
                                 └────────────────────────────────────┘
```

> L'ancien serveur Node.js (`server/`) fonctionne toujours : il lance
> `python/input_daemon.py`, qui utilise les mêmes backends.

## 📋 Prérequis

- **Python** 3.10 ou supérieur (inutile si vous utilisez l'exécutable)
- **Linux**, **Windows** ou **macOS**
- Smartphone avec navigateur moderne, sur le même réseau que le PC (Internet non requis)

## 📥 Télécharger (Windows)

1. Téléchargez `SmartCTRL-Setup-x.y.z.exe` depuis la
   [dernière release](https://github.com/maminomena-dally/SMartCOntrol/releases/latest)
2. Lancez-le et suivez l'installation (rien d'autre à installer : Python est inclus)
3. La page du QR code s'ouvre : scannez-la avec votre téléphone, connecté au même Wi-Fi

> Windows 10 ou 11 (64 bits). Si Windows affiche « Windows a protégé votre ordinateur »,
> cliquez sur **Informations complémentaires** puis **Exécuter quand même**
> (l'installateur n'est pas encore signé, voir [Signature](#signature-de-linstallateur-windows)).

SmartCTRL tourne ensuite dans la zone de notification (icône violette) : clic droit
pour afficher le QR code ou quitter. L'installateur configure le pare-feu (réseau local
uniquement) et lance SmartCTRL en administrateur sans fenêtre UAC, pour pouvoir
contrôler aussi les applications lancées en administrateur.

## 🐧 Télécharger (Linux)

**Ubuntu 22.04+, Debian 12+, Linux Mint 21+, Pop!_OS, Zorin…** : téléchargez
`smartctrl_x.y.z_amd64.deb` depuis la même
[release](https://github.com/maminomena-dally/SMartCOntrol/releases/latest),
double-cliquez dessus (ou `sudo apt install ./smartctrl_x.y.z_amd64.deb`).

Python est inclus, rien d'autre à installer. Le paquet donne l'accès à la souris
et au clavier (`/dev/uinput`) à la personne connectée, sans groupe à ajouter ni
déconnexion, et démarre SmartCTRL à chaque ouverture de session. Ouvrez
**SmartCTRL** dans le menu des applications pour afficher le QR code.

> Autres distributions (Fedora, Arch, openSUSE…) : utilisez `./scripts/install.sh`
> (voir [Installation](#-installation-développement)).

## 📱 Application Android

Téléchargez `SmartCTRL-x.y.z.apk` depuis la même
[release](https://github.com/maminomena-dally/SMartCOntrol/releases/latest),
ouvrez-le sur le téléphone et autorisez l'installation.

1. Touchez **Scanner le QR code d'un PC** et visez le QR code affiché sur le PC
2. C'est tout : ensuite, l'application se connecte toute seule au lancement

L'application retrouve le PC sur le Wi-Fi **même si son adresse IP a changé**.
On peut associer plusieurs PC. Détails et construction : [mobile/README.md](mobile/README.md).

> Sans l'application, un simple navigateur suffit aussi : scannez le QR code avec
> l'appareil photo du téléphone.

## 🚀 Installation (développement)

### 1. Cloner le projet

```bash
git clone https://github.com/votre-username/smart-remote-web.git
cd smart-remote-web
```

### 2. Installer les dépendances

**Linux / macOS**

```bash
./scripts/install.sh
```

**Windows (PowerShell)**

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
```

Le script crée l'environnement virtuel `python/venv` et installe aiohttp, segno
et pynput (Windows/macOS). Sous Linux, aucune dépendance à compiler : le contrôle
passe directement par `/dev/uinput` (X11 et Wayland), que le script propose de
configurer.

> **Debian / Ubuntu** : installez d'abord `sudo apt install python3-venv`.

### 3. Démarrer le serveur

```bash
./scripts/start.sh                                            # Linux / macOS
powershell -ExecutionPolicy Bypass -File scripts\start.ps1    # Windows
```

Variables d'environnement utiles : `PORT` (défaut 5000), `HOST`,
`LOG_LEVEL` (`debug`, `info`...), `SMARTCTRL_BACKEND` (`auto`, `uinput`, `pynput`),
`SMARTCTRL_DATA_DIR` (dossier de `devices.json`), `SMARTCTRL_TOKEN` (jeton fixe
accepté en plus des téléphones associés : `/remote?token=...`, pour le développement).

> **Windows** : autorisez Python dans le pare-feu au premier lancement
> (réseau privé). Pour contrôler une application lancée en administrateur,
> SmartCTRL doit aussi être lancé en administrateur.

### Créer un exécutable autonome

```bash
cd python
venv/bin/pip install pyinstaller        # Windows : venv\Scripts\pip install pyinstaller
venv/bin/python build.py                # Windows : venv\Scripts\python build.py
```

Résultat : `python/dist/smartctrl` (ou `smartctrl.exe`), à distribuer tel quel.
L'exécutable doit être construit sur chaque OS cible. Sous Windows, c'est
l'application de bureau (zone de notification, logs dans `%LOCALAPPDATA%\SmartCTRL`).

**Installateur Windows** (nécessite [Inno Setup 6](https://jrsoftware.org/isdl.php)) :

```powershell
venv\Scripts\python build.py --installer   # → python/dist/SmartCTRL-Setup-<version>.exe
```

### Publier une version

1. Mettez à jour `__version__` dans `python/smartctrl/__init__.py`
2. Créez et poussez le tag correspondant :

```bash
git tag v1.2.0
git push origin v1.2.0
```

GitHub Actions construit l'installateur Windows, le paquet Linux `.deb` et
l'APK Android, puis publie la release ([.github/workflows/release.yml](.github/workflows/release.yml)).

### Signature de l'installateur Windows

Sans signature, Windows SmartScreen affiche un avertissement au premier lancement.
La construction signe automatiquement `smartctrl.exe` et l'installateur dès qu'un
certificat de signature de code est fourni :

1. Obtenez un certificat de signature de code (`.pfx`) : autorité de certification
   (Sectigo, Certum…), ou gratuitement via [SignPath Foundation](https://signpath.org)
   pour un projet open source public
2. Ajoutez deux secrets au dépôt (Settings → Secrets and variables → Actions) :
   `WINDOWS_CERT_BASE64` (le `.pfx` en base64 : `base64 -w0 cert.pfx`) et
   `WINDOWS_CERT_PASSWORD`

En local : définissez `SMARTCTRL_SIGN_PFX` (chemin du `.pfx`) et
`SMARTCTRL_SIGN_PASSWORD` avant `python build.py --installer`.

> L'avertissement SmartScreen disparaît une fois que le certificat a acquis une
> réputation (nombre de téléchargements), ou immédiatement avec un certificat EV.

### 4. Scanner le QR code

1. Ouvrez `http://127.0.0.1:5000` **sur le PC** : le QR code s'affiche
2. Scannez-le avec votre smartphone (une seule fois)
3. L'interface de contrôle s'ouvre
4. Glissez votre doigt pour contrôler la souris !

Le téléphone est ensuite **associé** : il se reconnecte seul, même après un
redémarrage du PC (ajoutez la page à l'écran d'accueil pour la retrouver).
La page du QR code liste les téléphones associés, avec un bouton **Retirer**.

> Dans le navigateur, si l'adresse IP du PC change (autre box, nouvelle adresse
> attribuée par le Wi-Fi), rescannez le QR code : le téléphone garde sa place dans
> la liste. L'application Android, elle, retrouve le PC toute seule.

## 📁 Structure du projet

```
smart-remote-web/
│
├── python/                # Serveur Python (principal)
│   ├── smartctrl/
│   │   ├── __main__.py    # Point d'entrée (python -m smartctrl)
│   │   ├── server.py      # HTTP + WebSocket + QR code
│   │   ├── config.py      # Configuration
│   │   ├── pages.py       # Pages HTML (QR, erreurs)
│   │   ├── pairing.py     # Appairage des téléphones (devices.json)
│   │   ├── network.py     # Détection IP locale
│   │   └── backends/      # Contrôle souris/clavier par OS
│   │       ├── uinput_backend.py   # Linux (X11 + Wayland)
│   │       └── pynput_backend.py   # Windows, macOS, Linux X11
│   ├── input_daemon.py    # Mode stdin (utilisé par l'ancien serveur Node)
│   ├── build.py           # Construction de l'exécutable (PyInstaller)
│   ├── requirements.txt
│   └── venv/              # Environnement virtuel
│
├── client/                # Client web (smartphone)
│   ├── index.html
│   ├── css/               # Styles modulaires
│   ├── js/                # JavaScript modulaire
│   ├── manifest.json      # PWA
│   └── service-worker.js  # Cache offline
│
├── mobile/                # Application Android (Capacitor)
│
├── server/                # Ancien serveur Node.js (optionnel)
│
└── scripts/               # Scripts utilitaires
    ├── install.sh / install.ps1
    ├── start.sh / start.ps1
    ├── setup-uinput.sh    # Linux : accès /dev/uinput
    └── install-service.sh # Linux : service systemd
```

## 🎯 Utilisation

### Contrôles de base

- **Glisser** sur le trackpad → Déplace la souris
- **Tap rapide** → Clic gauche
- **Double-tap** → Double-clic
- **Bouton "Clic Gauche"** → Clic gauche manuel
- **Bouton "Clic Droit"** → Clic droit manuel

### Configuration

Modifiez `client/js/config.js` pour ajuster :

```javascript
trackpad: {
  sensitivity: 1.5,        // Sensibilité du trackpad
  tapThreshold: 200,       // Durée max d'un tap (ms)
}
```

## 🔧 Développement

### Mode développement

```bash
cd server
npm run dev
```

Le serveur redémarre automatiquement à chaque modification.

### Debug

Activez les logs détaillés dans `client/js/config.js` :

```javascript
debug: true
```

### Tests

```bash
# Tester le daemon Python
cd python
source venv/bin/activate
python input_daemon.py

# Envoyer une commande test
echo '{"type":"mouse_move","dx":10,"dy":10}' | python input_daemon.py
```

## 🛠️ Technologies utilisées

| Composant | Technologie | Version |
|-----------|-------------|---------|
| **Serveur** | Python + aiohttp (HTTP + WebSocket) | 3.10+ / 3.9+ |
| **QR Code** | segno | 1.6+ |
| **Client** | Vanilla JavaScript (ES6+) | - |
| **Contrôle système** | /dev/uinput en Python pur (Linux), pynput (Windows/macOS) | - / 1.7+ |
| **Exécutable** | PyInstaller | 6.x |
| **Styles** | CSS3 (Variables CSS) | - |

## 🐛 Dépannage

### Le serveur ne démarre pas

```bash
# Vérifier Node.js
node --version

# Vérifier Python
python --version

# Réinstaller les dépendances
./scripts/install.sh
```

### La souris ne bouge pas

```bash
# Vérifier que le daemon Python est actif
ps aux | grep input_daemon

# Vérifier les permissions X11
xhost +local:

# Tester manuellement
cd python
source venv/bin/activate
python input_daemon.py
```

### Le smartphone ne se connecte pas

- Vérifiez que le PC et le smartphone sont sur le **même réseau WiFi**
- Désactivez temporairement le pare-feu
- Vérifiez l'URL du QR code (doit contenir l'IP locale)

## 🔒 Sécurité

- ✅ Le QR code n'est affiché que sur le PC lui-même (pas aux autres appareils du réseau)
- ✅ Code d'appairage temporaire (10 min), échangé contre un jeton propre à chaque téléphone
- ✅ Le PC ne garde qu'une empreinte SHA-256 des jetons (`devices.json`, dans
  `%LOCALAPPDATA%\SmartCTRL` sous Windows, `~/.local/state/smartctrl` sous Linux)
- ✅ Téléphone retiré depuis le PC = déconnecté immédiatement
- ✅ Vérification du jeton sur chaque connexion WebSocket
- ✅ Aucune donnée transitant par Internet
- ✅ Fonctionnement 100% local (LAN)

## 📈 Roadmap

### Phase 1 (Actuelle)
- [x] Trackpad basique
- [x] Clics gauche/droit
- [x] Clavier virtuel
- [x] Support X11 + Wayland
- [x] Contrôle direct kernel
- [x] WebSocket sécurisé
- [x] Architecture modulaire

### Phase 2 (Prochaine)
- [ ] Scroll vertical/horizontal
- [ ] Gestures avancées (pinch, rotate)
- [ ] Paramètres personnalisables

### Phase 3
- [ ] Mode Air Mouse (gyroscope)
- [ ] Profils personnalisés
- [ ] Multi-appareils
- [ ] Mode présentation
- [ ] Support macOS, Windows et Android TV

## 🤝 Contribution

Les contributions sont les bienvenues !

1. Fork le projet
2. Créez une branche (`git checkout -b feature/AmazingFeature`)
3. Commit vos changements (`git commit -m 'Add AmazingFeature'`)
4. Push sur la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 👥 Auteurs

- **MAMINOMENJANAHARY Dalida** - *Développement initial*

## 🙏 Remerciements

- Communauté Node.js
- Communauté Python
- Bibliothèque pynput
- Tous les contributeurs

---
