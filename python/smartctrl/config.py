"""
Configuration centralisée du serveur
"""

import os
import sys
from pathlib import Path


def _client_dir():
    """Dossier du client web (dans l'exécutable PyInstaller ou à la racine du projet)"""
    bundle_dir = getattr(sys, '_MEIPASS', None)
    if bundle_dir:
        return Path(bundle_dir) / 'client'
    return Path(__file__).resolve().parents[2] / 'client'


# Serveur HTTP
HOST = os.environ.get('HOST', '0.0.0.0')
PORT = int(os.environ.get('PORT', 5000))

# Sécurité : jeton fixe optionnel (développement, scripts), en plus des appareils associés
SESSION_TOKEN = os.environ.get('SMARTCTRL_TOKEN') or None

# Contrôle souris/clavier : auto | uinput | pynput
BACKEND = os.environ.get('SMARTCTRL_BACKEND', 'auto')

# Client web
CLIENT_DIR = _client_dir()

# Logs
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'info').upper()

# Fichier de logs de l'application de bureau (elle n'a pas de console)
if sys.platform == 'win32':
    LOG_FILE = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'SmartCTRL' / 'smartctrl.log'
else:
    LOG_FILE = Path(os.environ.get('XDG_STATE_HOME', Path.home() / '.local' / 'state')) / 'smartctrl' / 'smartctrl.log'

# Appareils associés (empreintes de leurs jetons)
DATA_DIR = Path(os.environ.get('SMARTCTRL_DATA_DIR') or LOG_FILE.parent)
DEVICES_FILE = DATA_DIR / 'devices.json'
