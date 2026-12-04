"""
Configuration centralisée du serveur
"""

import os
import secrets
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

# Sécurité
SESSION_TOKEN = os.environ.get('SMARTCTRL_TOKEN') or secrets.token_hex(32)

# Contrôle souris/clavier : auto | uinput | pynput
BACKEND = os.environ.get('SMARTCTRL_BACKEND', 'auto')

# Client web
CLIENT_DIR = _client_dir()

# Logs
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'info').upper()
