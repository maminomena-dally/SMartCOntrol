# Changelog

Toutes les modifications notables de ce projet seront documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/lang/fr/).

---

## [1.0.0] - 2025-12-25

### 🎉 Version initiale

#### Ajouté
- **Trackpad tactile** : Contrôle fluide de la souris par geste
- **Clics** : Clic gauche, clic droit, double-clic
- **Scroll** : Geste à 2 doigts pour scroll vertical et horizontal
- **Clavier virtuel** : Saisie de texte à distance via clavier natif du smartphone
- **QR Code** : Connexion sécurisée par scan de QR code
- **WebSocket** : Communication temps réel avec latence < 10ms
- **Architecture modulaire** : Code organisé et maintenable
- **PWA Ready** : Manifest et service worker pour installation
- **Logs colorés** : Logger professionnel côté serveur
- **Vibrations haptiques** : Feedback tactile sur les actions

#### Fonctionnalités techniques
- Architecture hybride Node.js + Python
- Daemon Python pour contrôle système (pynput)
- WebSocket sécurisé avec token unique
- Configuration centralisée
- Gestion d'erreurs robuste
- Reconnexion automatique
- Wake lock pour éviter la mise en veille

#### Scripts
- `install.sh` : Installation automatique des dépendances
- `start.sh` : Démarrage du serveur
- `install-service.sh` : Installation en tant que service systemd
- `update.sh` : Mise à jour du projet
- `uninstall.sh` : Désinstallation propre

#### Documentation
- README complet avec guide d'utilisation
- Guide de déploiement détaillé
- Architecture technique documentée
- Troubleshooting inclus

### Plateformes supportées
- ✅ Arch Linux
- ✅ Ubuntu/Debian
- ✅ Fedora/RHEL
- ✅ Tout Linux avec X11 ou Wayland

### Navigateurs supportés (smartphone)
- ✅ Chrome/Chromium (Android)
- ✅ Safari (iOS)
- ✅ Firefox (Android/iOS)
- ✅ Edge (Android)

---

## [À venir]

### Version 1.1.0 (Planifiée)
- Mode Air Mouse (contrôle gyroscopique)
- Gestures avancées (pinch, rotate)
- Paramètres personnalisables (sensibilité, vibrations)
- Thèmes visuels
- Mode sombre/clair
- Statistiques d'utilisation

### Version 1.2.0 (Planifiée)
- Mode présentation (laser pointer, timer)
- Raccourcis personnalisés
- Profils d'utilisation (Gaming, Bureautique, Média)
- Multi-appareils (contrôle de plusieurs PC)
- Support macOS et Windows

### Version 2.0.0 (Planifiée)
- Interface contextuelle (adaptation selon l'app active)
- Macros et automation
- Mode collaboratif (plusieurs smartphones)
- Dashboard de monitoring
- API REST pour intégrations

---

## Notes de version

### Compatibilité
- **Node.js** : >= 20.x
- **Python** : >= 3.10
- **Navigateurs** : Modernes avec support WebSocket et Touch API

### Limitations connues
- Nécessite réseau local (LAN)
- Pas de retour d'écran sur smartphone
- Un seul client à la fois
- Support Wayland limité sur certaines distros

### Problèmes résolus
- ✅ Chemins Python corrigés pour structure modulaire
- ✅ Gestion des déconnexions WebSocket
- ✅ Détection correcte des gestes à 2 doigts
- ✅ Input caché pour clavier natif iOS/Android

---

**Mainteneur** : Votre Nom  
**Licence** : MIT  
**Repository** : [https://github.com/Dally07/SMartCOntrol.git](https://github.com)