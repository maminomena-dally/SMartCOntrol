"""
SmartCTRL - application de bureau (icône dans la zone de notification, sans console)

    smartctrl.exe                ouvre la page du QR code (démarre SmartCTRL si besoin)
    smartctrl.exe --background   démarre sans ouvrir le navigateur (démarrage de Windows)

Sous Windows, l'installateur crée une tâche planifiée qui lance SmartCTRL en
administrateur sans fenêtre UAC : sans cela, Windows bloque le contrôle des
fenêtres lancées en administrateur (UIPI). Un lancement normal passe donc par
cette tâche quand elle existe.

Sous Linux, le paquet .deb installe un service utilisateur systemd : le menu des
applications le démarre s'il ne tourne pas, puis ouvre la page du QR code.
"""

import json
import logging
import subprocess
import sys
import time
import urllib.request
import webbrowser

from smartctrl import config
from smartctrl.backends import create_backend
from smartctrl.network import get_local_ip
from smartctrl.server import ServerThread, log_startup, setup_logging

if sys.platform == 'win32':
    from smartctrl import winutils

logger = logging.getLogger('smartctrl.desktop')

LOCAL_URL = f'http://127.0.0.1:{config.PORT}/'
TASK_STARTUP_TIMEOUT = 15  # secondes


def is_running():
    """SmartCTRL répond-il déjà sur ce PC ?"""
    try:
        with urllib.request.urlopen(LOCAL_URL + 'api/health', timeout=1) as response:
            return json.load(response).get('app') == 'smartctrl'
    except (OSError, ValueError):
        return False


def wait_until_running(timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if is_running():
            return True
        time.sleep(0.3)
    return False


def open_qr_page():
    if sys.platform == 'win32':
        winutils.open_url(LOCAL_URL)
    else:
        webbrowser.open(LOCAL_URL)


def start_user_service():
    """Linux : démarre le service utilisateur installé par le paquet .deb (False s'il n'existe pas)"""
    try:
        result = subprocess.run(
            ['systemctl', '--user', 'start', 'smartctrl.service'],
            capture_output=True, timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def show_error(message):
    logger.error(message)
    if sys.platform == 'win32':
        winutils.message_box(message)


def main():
    background = '--background' in sys.argv[1:]
    setup_logging(config.LOG_FILE)

    # Déjà lancé : il suffit d'ouvrir la page du QR code
    if is_running():
        if not background:
            open_qr_page()
        return

    # Windows : passer par la tâche planifiée pour tourner en administrateur sans UAC
    if sys.platform == 'win32' and not background and not winutils.is_admin():
        if winutils.run_task():
            logger.info('Démarrage via la tâche planifiée (administrateur)')
            if wait_until_running(TASK_STARTUP_TIMEOUT):
                open_qr_page()
            else:
                show_error(
                    "SmartCTRL n'a pas pu démarrer.\n\n"
                    f"Détails dans le fichier :\n{config.LOG_FILE}"
                )
            return
        logger.info('Tâche planifiée absente : démarrage sans droits administrateur')

    # Linux (paquet .deb) : passer par le service utilisateur, qui tourne en arrière-plan
    if sys.platform.startswith('linux') and not background and start_user_service():
        logger.info('Démarrage via le service utilisateur systemd')
        if wait_until_running(TASK_STARTUP_TIMEOUT):
            open_qr_page()
        else:
            show_error(f"SmartCTRL n'a pas pu démarrer : journalctl --user -u smartctrl\n{config.LOG_FILE}")
        return

    if not (config.CLIENT_DIR / 'index.html').exists():
        show_error(f'Fichiers de SmartCTRL introuvables : {config.CLIENT_DIR}')
        sys.exit(1)

    try:
        backend = create_backend(config.BACKEND)
    except Exception as err:
        show_error(f"Impossible de contrôler la souris et le clavier :\n{err}")
        sys.exit(1)

    server = ServerThread(backend)
    server.start()
    server.ready.wait()
    if server.error:
        backend.close()
        show_error(
            f"Le port {config.PORT} est déjà utilisé par un autre programme.\n\n"
            "Fermez ce programme puis relancez SmartCTRL."
        )
        sys.exit(1)

    log_startup(backend)
    if not background:
        open_qr_page()

    def quit_app():
        logger.info('Arrêt demandé depuis la zone de notification')
        server.stop()
        server.join(timeout=5)

    if sys.platform != 'win32':
        # Pas d'icône de notification hors Windows : le serveur tourne jusqu'à Ctrl+C
        # (ou l'arrêt du service)
        try:
            while server.is_alive():
                server.join(1)
        except KeyboardInterrupt:
            quit_app()
        return

    from smartctrl.tray import run_tray
    run_tray(
        tooltip=f'SmartCTRL - {get_local_ip()}:{config.PORT}',
        on_show=open_qr_page,
        on_quit=quit_app,
    )


if __name__ == '__main__':
    main()
