#!/bin/bash

echo "SmartCTRL - Installation"

# Vérifier Node.js
if ! command -v node &> /dev/null; then
    echo "Node.js non installé"
    exit 1
fi

# Vérifier Python
if ! command -v python &> /dev/null; then
    echo "Python non installé"
    exit 1
fi

echo " Node.js: $(node --version)"
echo " Python: $(python --version)"

# Installer dépendances Node.js
echo ""
echo "[1/2] Installation Node.js..."
cd server
npm install
cd ..

# Installer dépendances Python
echo ""
echo "[2/3] Installation Python..."
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
deactivate
echo "[3/3] Configuration /dev/uinput pour Wayland..."
read -p "Configurer /dev/uinput maintenant ? (O/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Nn]$ ]]; then
    ./scripts/setup-uinput.sh
fi

echo ""
echo "Installation terminée !"
echo ""
echo "Pour démarrer: ./scripts/start.sh"