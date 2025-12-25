#!/bin/bash

# Script d'installation du service systemd pour Smart Remote Web

set -e

echo "=========================================="
echo "Installation du service Smart Remote Web"
echo "=========================================="
echo ""

# Vérifier qu'on est à la racine du projet
if [ ! -f "server/server.js" ]; then
    echo " Erreur: Exécutez ce script depuis la racine du projet"
    exit 1
fi

PROJECT_DIR=$(pwd)
SERVICE_NAME="smart-remote-web"
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"

echo " Répertoire du projet: $PROJECT_DIR"
echo " Utilisateur: $USER"
echo ""

# Créer le fichier service
echo "Création du fichier service systemd..."

sudo tee "$SERVICE_FILE" > /dev/null <<EOF
[Unit]
Description=Smart Remote Web - Télécommande universelle
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$PROJECT_DIR/server
ExecStart=/usr/bin/node $PROJECT_DIR/server/server.js
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal

# Variables d'environnement
Environment="NODE_ENV=production"
Environment="PATH=/usr/bin:/usr/local/bin"

[Install]
WantedBy=multi-user.target
EOF

echo "Fichier service créé: $SERVICE_FILE"
echo ""

# Recharger systemd
echo "Rechargement de systemd..."
sudo systemctl daemon-reload

# Activer le service au démarrage
echo " Activation du service au démarrage..."
sudo systemctl enable "$SERVICE_NAME"

echo ""
echo "=========================================="
echo "Installation terminée !"
echo "=========================================="
echo ""
echo "Commandes disponibles:"
echo ""
echo "  Démarrer:    sudo systemctl start $SERVICE_NAME"
echo "  Arrêter:     sudo systemctl stop $SERVICE_NAME"
echo "  Redémarrer:  sudo systemctl restart $SERVICE_NAME"
echo "  Statut:      sudo systemctl status $SERVICE_NAME"
echo "  Logs:        sudo journalctl -u $SERVICE_NAME -f"
echo ""
echo "Pour désinstaller:"
echo "  sudo systemctl stop $SERVICE_NAME"
echo "  sudo systemctl disable $SERVICE_NAME"
echo "  sudo rm $SERVICE_FILE"
echo ""

read -p "Voulez-vous démarrer le service maintenant ? (o/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Oo]$ ]]; then
    sudo systemctl start "$SERVICE_NAME"
    echo ""
    echo " Service démarré !"
    sudo systemctl status "$SERVICE_NAME" --no-pager
fi