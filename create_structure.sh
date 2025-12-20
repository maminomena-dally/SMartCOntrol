#!/bin/bash
#
# Script de création de la structure de projet "smart-remote-web"
#
# Usage : chmod +x create_project_structure.sh && ./create_project_structure.sh

echo "Création de la structure de projet 'smart-remote-web'..."

# --- Dossiers principaux ---
BASE_DIR="smart-remote-web"
mkdir -p $BASE_DIR

# --- Dossiers Server (Node.js/Express) ---
echo "Création des dossiers Server..."
mkdir -p $BASE_DIR/server/{config,controllers,routes,middlewares,utils,websocket}


# --- Dossiers Client (Front-end) ---
echo "Création des dossiers Client..."
mkdir -p $BASE_DIR/client/{css,js,icons}

# --- Autres dossiers ---
echo "Création des dossiers Scripts et Docs..."
mkdir -p $BASE_DIR/scripts
mkdir -p $BASE_DIR/docs

# --- Création des fichiers ---

echo "Création des fichiers Server..."
touch $BASE_DIR/server/server.js
touch $BASE_DIR/server/config/config.js
touch $BASE_DIR/server/controllers/input-controller.js
touch $BASE_DIR/server/routes/index.js
touch $BASE_DIR/server/routes/qr.js
touch $BASE_DIR/server/middlewares/auth.js
touch $BASE_DIR/server/utils/network.js
touch $BASE_DIR/server/utils/logger.js
touch $BASE_DIR/server/websocket/handler.js
touch $BASE_DIR/server/.env



echo "Création des fichiers Client..."
touch $BASE_DIR/client/css/reset.css
touch $BASE_DIR/client/css/variables.css
touch $BASE_DIR/client/css/style.css
touch $BASE_DIR/client/js/app.js
touch $BASE_DIR/client/js/config.js
touch $BASE_DIR/client/js/websocket.js
touch $BASE_DIR/client/js/gestures.js
touch $BASE_DIR/client/js/ui.js
touch $BASE_DIR/client/js/utils.js
touch $BASE_DIR/client/icons/icon-192.png
touch $BASE_DIR/client/icons/icon-512.png
touch $BASE_DIR/client/service-worker.js


echo "Création des scripts shell..."
touch $BASE_DIR/scripts/install.sh
touch $BASE_DIR/scripts/start.sh
touch $BASE_DIR/scripts/stop.sh
touch $BASE_DIR/scripts/dev.sh

# Rendre les scripts exécutables
chmod +x $BASE_DIR/scripts/*.sh





echo "Structure de 'smart-remote-web' créée avec succès."
echo "Pour exécuter le script, utilisez : chmod +x create_project_structure.sh && ./create_project_structure.sh"