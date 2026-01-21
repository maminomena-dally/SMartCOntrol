#!/bin/bash


echo "  Configuration /dev/uinput (Wayland)   "


# Charger le module uinput
if [ ! -e /dev/uinput ]; then
    echo " Chargement du module uinput..."
    sudo modprobe uinput
fi

# Vérifier si l'utilisateur est déjà dans le groupe input
if groups $USER | grep -q "\binput\b"; then
    echo " Utilisateur déjà dans le groupe 'input'"
else
    echo " Ajout de $USER au groupe 'input'..."
    sudo usermod -a -G input $USER
    NEED_RELOGIN=true
fi

# Créer la règle udev
echo " Création de la règle udev..."
sudo tee /etc/udev/rules.d/99-uinput.rules > /dev/null <<'EOF'
KERNEL=="uinput", MODE="0660", GROUP="input", OPTIONS+="static_node=uinput"
EOF

# Module au démarrage
echo " Configuration du chargement automatique..."
echo "uinput" | sudo tee /etc/modules-load.d/uinput.conf > /dev/null

# Recharger udev
echo "Rechargement des règles udev..."
sudo udevadm control --reload-rules
sudo udevadm trigger

# Vérifier les permissions
echo ""
echo "Vérification des permissions..."
ls -la /dev/uinput


echo " Configuration terminée !     "


if [ "$NEED_RELOGIN" = true ]; then
    echo "   IMPORTANT : DÉCONNEXION REQUISE"
    echo ""
    echo "   Pour appliquer les changements de groupe,"
    echo "   vous devez vous déconnecter et reconnecter."
    echo ""
    echo "   Après reconnexion, vérifiez avec:"
    echo "   $ groups | grep input"
    echo ""
else
    echo " Tout est prêt ! Vous pouvez démarrer le serveur."
    echo ""
fi