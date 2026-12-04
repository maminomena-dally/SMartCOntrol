#!/usr/bin/env python3
"""
Smart Remote Web - Input Daemon (mode stdin)
Utilisé par l'ancien serveur Node.js : lit des commandes JSON ligne par ligne
et les exécute via le backend adapté à l'OS (uinput sous Linux, pynput ailleurs)
"""

import json
import logging
import os
import sys

from smartctrl.backends import create_backend

# Node.js lit stderr en UTF-8 (sous Windows, un pipe est en cp1252 par défaut)
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Configuration du logging (stderr : stdout reste libre pour Node.js)
logging.basicConfig(
    level=logging.DEBUG,
    format=' [Python] %(levelname)s: %(message)s',
    stream=sys.stderr
)


def main():
    try:
        backend = create_backend(os.environ.get('SMARTCTRL_BACKEND', 'auto'))
    except Exception as err:
        logging.error(f"Erreur fatale au démarrage: {err}")
        sys.exit(1)

    logging.info("Prêt à recevoir des commandes")
    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                command = json.loads(line)
            except json.JSONDecodeError as err:
                logging.error(f"JSON invalide: {err}")
                continue
            if isinstance(command, dict):
                backend.handle_command(command)
    except KeyboardInterrupt:
        logging.info("Arrêt du daemon (SIGINT)")
    finally:
        backend.close()
        logging.info("Daemon arrêté proprement")


if __name__ == '__main__':
    main()
