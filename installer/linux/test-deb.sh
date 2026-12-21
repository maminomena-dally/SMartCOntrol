#!/bin/bash
# Installe le paquet dans un système vierge (sans Python) et vérifie qu'il démarre.
# À lancer en root dans un conteneur : docker run --privileged -v "$PWD:/work" ubuntu:24.04 \
#     bash /work/installer/linux/test-deb.sh /work/python/dist/smartctrl_X.Y.Z_amd64.deb
set -euo pipefail
DEB=$1
fail() { echo "ÉCHEC : $*"; [ -f /tmp/run.log ] && tail -20 /tmp/run.log; exit 1; }

apt-get update -qq >/dev/null
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends "$DEB" >/dev/null || fail "installation du paquet"

command -v python3 >/dev/null && fail "python3 présent : le test doit tourner sans Python"
for f in /usr/bin/smartctrl /usr/share/applications/smartctrl.desktop \
         /usr/lib/systemd/user/smartctrl.service /usr/lib/udev/rules.d/70-smartctrl-uinput.rules \
         /etc/systemd/user/default.target.wants/smartctrl.service; do
    [ -e "$f" ] || fail "fichier manquant : $f"
done
echo "OK   paquet installé (sans Python), service activé pour tous les utilisateurs"

[ -e /dev/uinput ] || fail "/dev/uinput absent (conteneur lancé sans --privileged ?)"
SMARTCTRL_DATA_DIR=/tmp/smartctrl smartctrl --background > /tmp/run.log 2>&1 &
PID=$!
for _ in $(seq 60); do
    if exec 3<>/dev/tcp/127.0.0.1/5000 2>/dev/null; then
        printf 'GET /api/health HTTP/1.0\r\n\r\n' >&3
        HEALTH=$(tail -1 <&3)
        echo "$HEALTH" | grep -q '"app": "smartctrl"' || fail "réponse inattendue : $HEALTH"
        echo "OK   serveur démarré : $HEALTH"
        break
    fi
    sleep 0.5
done
[ -n "${HEALTH:-}" ] || fail "le serveur ne répond pas"
grep -q "Backend: uinput" /tmp/run.log || fail "contrôle souris/clavier (uinput) non initialisé"
echo "OK   contrôle souris/clavier par uinput"

kill $PID
apt-get remove -y -qq smartctrl >/dev/null || fail "désinstallation"
[ -e /etc/systemd/user/default.target.wants/smartctrl.service ] && fail "service toujours activé après désinstallation"
echo "OK   désinstallation propre"
