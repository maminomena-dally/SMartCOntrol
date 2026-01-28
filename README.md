# 🎮 Smart Remote Web

Transformez votre smartphone en télécommande universelle pour PC et Smart TV via une interface web minimaliste et intuitive.

## ✨ Fonctionnalités

- 🖱️ **Trackpad tactile** - Contrôle fluide de la souris
- 👆 **Gestes intuitifs** - Tap, double-tap, swipe
- ⌨️ **Clavier virtuel** - Saisie de texte à distance
- 📶 **Réseau local** - Fonctionne sans Internet
- 🔒 **Sécurisé** - Connexion par QR code avec token unique
- 📱 **PWA** - Installable sur smartphone
- 🎨 **Interface moderne** - Design minimaliste et réactif
- 🔋 **Wake Lock** - Empêche la mise en veille du smartphone

## 🏗️ Architecture

```
Client (Smartphone)          Serveur (PC/TV)
┌─────────────────┐          ┌──────────────────┐
│  HTML + CSS     │          │   Node.js        │
│  JavaScript     │◄────────►│   Express        │
│  (Gestures)     │ WebSocket│   WebSocket      │
└─────────────────┘          └──────────────────┘
                                      │
                                      ▼
                              ┌──────────────────┐
                              │   Python         │
                              │   (pynput)       │
                              │   Contrôle OS    │
                              └──────────────────┘
```

## 📋 Prérequis

- **Node.js** 20.x ou supérieur
- **Python** 3.10 ou supérieur
- **Arch Linux** (ou autre distro Linux compatible)
- Smartphone avec navigateur moderne

## 🚀 Installation

### 1. Cloner le projet

```bash
git clone https://github.com/votre-username/smart-remote-web.git
cd smart-remote-web
```

### 2. Installer les dépendances

```bash
./scripts/install.sh
```

Le script installe automatiquement :
- Les packages Node.js (Express, WebSocket, QRCode)
- L'environnement virtuel Python
- Les dépendances Python (pynput, pyautogui)

### 3. Démarrer le serveur

```bash
./scripts/start.sh
```

### 4. Scanner le QR code

1. Un QR code s'affiche sur votre PC
2. Scannez-le avec votre smartphone
3. L'interface de contrôle s'ouvre
4. Glissez votre doigt pour contrôler la souris !

## 📁 Structure du projet

```
smart-remote-web/
│
├── server/                 # Serveur Node.js
│   ├── server.js          # Point d'entrée
│   ├── config/            # Configuration
│   ├── controllers/       # Logique métier
│   ├── routes/            # Routes HTTP
│   ├── middlewares/       # Auth, logs
│   ├── websocket/         # Gestionnaire WebSocket
│   └── utils/             # Utilitaires
│
├── client/                # Client web (smartphone)
│   ├── index.html
│   ├── css/               # Styles modulaires
│   ├── js/                # JavaScript modulaire
│   ├── manifest.json      # PWA
│   └── service-worker.js  # Cache offline
│
├── python/                # Daemon Python
│   ├── venv/              # Environnement virtuel
│   ├── input_daemon.py    # Contrôle système
│   └── requirements.txt
│
└── scripts/               # Scripts utilitaires
    ├── install.sh
    ├── start.sh
    └── stop.sh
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
| **Serveur** | Node.js + Express | 22.x / 4.18.x |
| **WebSocket** | ws | 8.16.x |
| **QR Code** | qrcode | 1.5.x |
| **Client** | Vanilla JavaScript (ES6+) | - |
| **Contrôle système** | Python + pynput | 3.10+ / 1.7.x |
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

- ✅ Token unique généré à chaque démarrage
- ✅ Vérification du token sur chaque connexion WebSocket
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
