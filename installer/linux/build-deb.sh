#!/bin/bash
# Paquet .deb de SmartCTRL (Debian, Ubuntu, Mint...), appelé par python/build.py --installer
#   build-deb.sh <dossier PyInstaller> <version> <icône 256 px> <fichier .deb>
set -euo pipefail

APP_DIR=$1
VERSION=$2
ICON=$3
OUTPUT=$4
HERE=$(cd "$(dirname "$0")" && pwd)

ROOT=$(mktemp -d)
trap 'rm -rf "$ROOT"' EXIT

install -d "$ROOT/DEBIAN" "$ROOT/opt" "$ROOT/usr/bin"
cp -r "$APP_DIR" "$ROOT/opt/smartctrl"
ln -s /opt/smartctrl/smartctrl "$ROOT/usr/bin/smartctrl"

install -Dm644 "$HERE/smartctrl.desktop"         "$ROOT/usr/share/applications/smartctrl.desktop"
install -Dm644 "$ICON"                           "$ROOT/usr/share/icons/hicolor/256x256/apps/smartctrl.png"
install -Dm644 "$HERE/smartctrl.service"         "$ROOT/usr/lib/systemd/user/smartctrl.service"
install -Dm644 "$HERE/70-smartctrl-uinput.rules" "$ROOT/usr/lib/udev/rules.d/70-smartctrl-uinput.rules"
echo uinput | install -Dm644 /dev/stdin          "$ROOT/usr/lib/modules-load.d/smartctrl.conf"

cat > "$ROOT/DEBIAN/control" <<CONTROL
Package: smartctrl
Version: $VERSION
Architecture: amd64
Maintainer: SmartCTRL <noreply@smartctrl.invalid>
Depends: libc6 (>= 2.35)
Recommends: xdg-utils
Section: utils
Priority: optional
Installed-Size: $(du -sk "$ROOT" | cut -f1)
Description: Télécommande pour PC depuis le téléphone
 Le téléphone devient une souris et un clavier sans fil, sur le Wi-Fi local
 (sans Internet). Scannez le QR code affiché par le PC, ou utilisez
 l'application Android SmartCTRL.
CONTROL

cat > "$ROOT/DEBIAN/postinst" <<'POSTINST'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
    # Accès à /dev/uinput pour la personne connectée, tout de suite et à chaque démarrage
    modprobe uinput 2>/dev/null || true
    if command -v udevadm >/dev/null; then
        udevadm control --reload-rules 2>/dev/null || true
        udevadm trigger --subsystem-match=misc --action=change 2>/dev/null || true
    fi
    # Démarrage automatique à l'ouverture de session, pour tous les utilisateurs
    # (= systemctl --global enable, sans dépendre de systemctl). Seulement à la
    # première installation : une désactivation volontaire survit aux mises à jour.
    if [ -z "$2" ]; then
        mkdir -p /etc/systemd/user/default.target.wants
        ln -sf /usr/lib/systemd/user/smartctrl.service /etc/systemd/user/default.target.wants/smartctrl.service
    fi
    command -v update-desktop-database >/dev/null && update-desktop-database -q || true
    command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -q /usr/share/icons/hicolor || true
fi
exit 0
POSTINST

cat > "$ROOT/DEBIAN/prerm" <<'PRERM'
#!/bin/sh
set -e
if [ "$1" = remove ]; then
    rm -f /etc/systemd/user/default.target.wants/smartctrl.service
fi
exit 0
PRERM

chmod 755 "$ROOT/DEBIAN/postinst" "$ROOT/DEBIAN/prerm"
dpkg-deb --build --root-owner-group "$ROOT" "$OUTPUT"
