#!/bin/bash

# Script de mise à jour de Smart Remote Web

set -e

echo "=========================================="
echo "Mise à jour Smart Remote Web"
echo "=========================================="
echo ""

# Vérifier qu'on est à la racine
if [ ! -f "server/server.js" ]; then
    echo " Erreur: Exécutez depuis la racine du projet"
    exit 1
fi

# Arrêter le service si actif
if systemctl is-active --quiet smart-remote-web 2>/dev/null; then
    echo " Arrêt du service..."
    sudo systemctl stop smart-remote-web
    SERVICE_WAS_RUNNING=true
else
    SERVICE_WAS_RUNNING=false
fi

# Mise à jour des dépendances Node.js
echo ""
echo "[1/3] Mise à jour Node.js..."
cd server
npm install
cd ..

# Mise à jour des dépendances Python
echo ""
echo "[2/3] Mise à jour Python..."
cd python
source venv/bin/activate
pip install --upgrade -r requirements.txt
deactivate
cd ..

# Redémarrer le service si nécessaire
if [ "$SERVICE_WAS_RUNNING" = true ]; then
    echo ""
    echo "[3/3] Redémarrage du service..."
    sudo systemctl start smart-remote-web
    echo " Service redémarré"
else
    echo ""
    echo "[3/3] Service non actif, redémarrage non nécessaire"
fi

echo ""
echo "=========================================="
echo " Mise à jour terminée !"
echo "=========================================="
echo ""

if [ "$SERVICE_WAS_RUNNING" = true ]; then
    echo "Vérification du statut:"
    sudo systemctl status smart-remote-web --no-pager
fi