#!/bin/bash

# Script de désinstallation de Smart Remote Web

echo "=========================================="
echo "Désinstallation Smart Remote Web"
echo "=========================================="
echo ""

SERVICE_NAME="smart-remote-web"
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"

# Arrêter le service
if systemctl is-active --quiet "$SERVICE_NAME" 2>/dev/null; then
    echo " Arrêt du service..."
    sudo systemctl stop "$SERVICE_NAME"
fi

# Désactiver le service
if systemctl is-enabled --quiet "$SERVICE_NAME" 2>/dev/null; then
    echo "  Désactivation du service..."
    sudo systemctl disable "$SERVICE_NAME"
fi

# Supprimer le fichier service
if [ -f "$SERVICE_FILE" ]; then
    echo "  Suppression du fichier service..."
    sudo rm "$SERVICE_FILE"
    sudo systemctl daemon-reload
fi

echo ""
echo "=========================================="
echo " Service désinstallé"
echo "=========================================="
echo ""
echo "Le projet est toujours présent dans:"
echo "  $(pwd)"
echo ""
echo "Pour supprimer complètement le projet:"
echo "  cd .."
echo "  rm -rf $(basename $(pwd))"
echo ""