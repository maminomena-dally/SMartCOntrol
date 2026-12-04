"""
Fonctions spécifiques à Windows : droits administrateur, tâche planifiée, messages
"""

import ctypes
import subprocess

# Tâche planifiée créée par l'installateur : SmartCTRL en administrateur, sans fenêtre UAC
TASK_NAME = 'SmartCTRL'

CREATE_NO_WINDOW = 0x08000000
MB_ICONERROR = 0x10
MB_ICONINFORMATION = 0x40


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except (AttributeError, OSError):
        return False


def run_task(name=TASK_NAME):
    """Lance la tâche planifiée. Retourne False si elle n'existe pas (version portable)"""
    try:
        result = subprocess.run(
            ['schtasks', '/run', '/tn', name],
            capture_output=True, creationflags=CREATE_NO_WINDOW, timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def open_url(url):
    """
    Ouvre une URL dans le navigateur de l'utilisateur

    Depuis un processus administrateur, passer par explorer.exe évite
    de lancer le navigateur lui-même en administrateur.
    """
    if is_admin():
        subprocess.Popen(['explorer.exe', url], creationflags=CREATE_NO_WINDOW)
    else:
        import webbrowser
        webbrowser.open(url)


def message_box(text, title='SmartCTRL', error=True):
    """Boîte de message (l'application n'a pas de console)"""
    icon = MB_ICONERROR if error else MB_ICONINFORMATION
    ctypes.windll.user32.MessageBoxW(None, text, title, icon)
