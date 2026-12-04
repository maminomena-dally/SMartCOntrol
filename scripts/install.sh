#!/bin/bash

echo "SmartCTRL - Installation"

# Vérifier Python
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "Python non installé"
    exit 1
fi

echo " Python: $($PYTHON --version)"

# Installer dépendances Python
echo ""
echo "[1/2] Installation Python..."
$PYTHON -m venv python/venv
python/venv/bin/pip install --upgrade pip
python/venv/bin/pip install -r python/requirements.txt || { echo "Echec de l'installation des dépendances"; exit 1; }

echo "[2/2] Configuration /dev/uinput pour Wayland..."
read -p "Configurer /dev/uinput maintenant ? (O/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Nn]$ ]]; then
    ./scripts/setup-uinput.sh
fi

echo ""
echo "Installation terminée !"
echo "Démarrer avec: ./scripts/start.sh"
