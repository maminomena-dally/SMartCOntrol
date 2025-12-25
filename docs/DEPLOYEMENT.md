# 📦 Guide de Déploiement - Smart Remote Web v1.0.0

## 🎯 Prérequis système

### Arch Linux (recommandé)
```bash
sudo pacman -S nodejs npm python python-pip git base-devel xdotool
```

### Ubuntu/Debian
```bash
sudo apt update
sudo apt install nodejs npm python3 python3-pip python3-venv git build-essential xdotool
```

### Fedora
```bash
sudo dnf install nodejs npm python3 python3-pip git gcc xdotool
```

---

## 🚀 Installation rapide

### 1. Cloner le projet

```bash
git clone https://github.com/Dally07/SMartCOntrol.git
cd SMartCOntrol
```

### 2. Installation des dépendances

```bash
./scripts/install.sh
```

Cette commande installe :
- ✅ Dépendances Node.js (Express, WebSocket, QRCode)
- ✅ Environnement virtuel Python
- ✅ Dépendances Python (pynput, pyautogui)

### 3. Lancement manuel

```bash
./scripts/start.sh
```

Le serveur démarre sur `http://0.0.0.0:5000`

---

## ⚙️ Installation en tant que service (démarrage automatique)

### 1. Installer le service systemd

```bash
chmod +x scripts/install-service.sh
./scripts/install-service.sh
```

### 2. Gérer le service

```bash
# Démarrer
sudo systemctl start smart-remote-web

# Arrêter
sudo systemctl stop smart-remote-web

# Redémarrer
sudo systemctl restart smart-remote-web

# Voir les logs
sudo journalctl -u smart-remote-web -f

# Statut
sudo systemctl status smart-remote-web
```

### 3. Le service démarre automatiquement au boot

---

## 🔒 Configuration du pare-feu

### Arch Linux (ufw)

```bash
sudo pacman -S ufw
sudo ufw enable
sudo ufw allow 5000/tcp
sudo ufw status
```

### Firewalld (Fedora/CentOS)

```bash
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --reload
```

### iptables

```bash
sudo iptables -A INPUT -p tcp --dport 5000 -j ACCEPT
sudo iptables-save > /etc/iptables/iptables.rules
```

---

## 📱 Configuration réseau

### Obtenir l'IP locale

```bash
ip addr show | grep "inet "
```

### Configuration WiFi recommandée

- Utilisez un réseau WiFi **privé** (pas public)
- Désactivez l'isolation AP/Client sur votre routeur
- Assurez-vous que PC et smartphone sont sur le **même réseau**

### Test de connectivité

```bash
# Sur le smartphone, ouvrir le navigateur
http://IP_DU_PC:5000

# Exemple
http://192.168.1.100:5000
```

---

## 🔄 Mise à jour

```bash
# Depuis le dossier du projet
git pull origin main
./scripts/update.sh
```

---

## 🗑️ Désinstallation

### Désinstaller le service

```bash
./scripts/uninstall.sh
```

### Supprimer complètement

```bash
cd ..
rm -rf smart-remote-web
```

---

## 🐛 Dépannage

### Le serveur ne démarre pas

```bash
# Vérifier Node.js
node --version  # Doit être >= 20.x

# Vérifier Python
python --version  # Doit être >= 3.10

# Vérifier les dépendances
cd server && npm list
cd ../python && source venv/bin/activate && pip list
```

### La souris ne bouge pas

```bash
# Vérifier xdotool (nécessaire sur X11)
xdotool version

# Tester les permissions
xhost +local:

# Vérifier le daemon Python
ps aux | grep input_daemon
```

### Erreur de connexion WebSocket

```bash
# Vérifier le pare-feu
sudo ufw status
sudo firewall-cmd --list-ports

# Vérifier que le port est libre
sudo netstat -tulpn | grep 5000

# Vérifier les logs
sudo journalctl -u smart-remote-web -n 50
```

### Problème de permissions (Wayland)

Sur Wayland, certaines distributions limitent le contrôle de la souris/clavier :

```bash
# Revenir à X11 temporairement
# Déconnectez-vous, puis sélectionnez "X11" au login

# Ou configurer Wayland pour autoriser pynput
# (Dépend de votre environnement de bureau)
```

---

## 📊 Monitoring

### Voir les logs en temps réel

```bash
sudo journalctl -u smart-remote-web -f
```

### Vérifier la consommation

```bash
# CPU et RAM
top -p $(pgrep -f "node.*server.js")

# Connexions réseau
sudo netstat -tulpn | grep 5000
```

---

## 🔐 Sécurité

### Recommandations

- Utilisez uniquement sur un réseau local de confiance
- Ne pas exposer le port 5000 sur Internet
- Token unique régénéré à chaque démarrage
- Pas de stockage de données sensibles

### Configuration avancée (optionnel)

Modifier `server/.env` :

```env
PORT=5000
HOST=0.0.0.0
LOG_LEVEL=info
DEBUG=false
```

---

## 📈 Performances

### Configuration recommandée

- **RAM** : 512 MB minimum
- **CPU** : 1 cœur minimum
- **Réseau** : WiFi 2.4GHz ou 5GHz
- **Latence réseau** : < 50ms

### Optimisations

```bash
# Augmenter la priorité du processus
sudo nice -n -10 node server/server.js

# Limiter l'usage CPU si nécessaire
cpulimit -l 50 -p $(pgrep -f "node.*server.js")
```

---

## 📞 Support

- **Issues GitHub** : [github.com/Dally07/SMartCOntrol/issues](https://github.com)

---

**Version actuelle : 1.0.0**  
**Dernière mise à jour : Décembre 2025**