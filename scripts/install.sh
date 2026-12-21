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

if ! $PYTHON -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
    echo "SmartCTRL nécessite Python 3.10 ou plus récent."
    echo "Mettez à jour votre distribution ou installez une version récente de Python."
    exit 1
fi

# Installer dépendances Python
echo ""
echo "[1/2] Installation Python..."
if ! $PYTHON -m venv python/venv; then
    rm -rf python/venv
    echo ""
    echo "Impossible de créer l'environnement Python (module venv manquant)."
    echo "  Debian / Ubuntu : sudo apt install python3-venv"
    echo "  Fedora          : sudo dnf install python3"
    echo "Puis relancez ./scripts/install.sh"
    exit 1
fi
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
