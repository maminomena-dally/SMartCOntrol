"""
Backend pynput - Windows, macOS et Linux X11

La saisie de texte passe par Unicode : les accents et la disposition
du clavier (AZERTY, QWERTY...) sont gérés correctement.
"""

import logging
import sys
import time

from pynput.keyboard import Controller as KeyboardController, Key
from pynput.mouse import Button, Controller as MouseController

from .base import InputBackend

logger = logging.getLogger('smartctrl.input')

if sys.platform == 'win32':
    import ctypes
    from ctypes import wintypes

    _user32 = ctypes.WinDLL('user32', use_last_error=True)
    _user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
    _user32.SetCursorPos.restype = wintypes.BOOL
    _user32.GetSystemMetrics.argtypes = [ctypes.c_int]

    # Bornes de l'écran virtuel (tous les moniteurs)
    SM_XVIRTUALSCREEN, SM_YVIRTUALSCREEN, SM_CXVIRTUALSCREEN, SM_CYVIRTUALSCREEN = 76, 77, 78, 79

BLOCKED_MESSAGE = (
    "Windows bloque le contrôle : une fenêtre lancée en administrateur est au premier plan. "
    "Fermez-la sur le PC, ou lancez SmartCTRL en administrateur."
)
# Même en administrateur, Windows protège l'écran UAC et l'écran de verrouillage
BLOCKED_MESSAGE_ADMIN = (
    "Windows bloque le contrôle : une demande d'autorisation (UAC) ou l'écran "
    "de verrouillage est affiché. Répondez directement sur le PC."
)
BLOCKED_WARNING_INTERVAL = 5  # secondes entre deux avertissements

BUTTONS = {
    'left': Button.left,
    'right': Button.right,
    'middle': Button.middle,
}

KEYS = {
    'enter': Key.enter,
    'return': Key.enter,
    'esc': Key.esc,
    'escape': Key.esc,
    'tab': Key.tab,
    'space': Key.space,
    'backspace': Key.backspace,
    'delete': Key.delete,
    'up': Key.up,
    'down': Key.down,
    'left': Key.left,
    'right': Key.right,
    'home': Key.home,
    'end': Key.end,
    'pageup': Key.page_up,
    'pagedown': Key.page_down,
}


class PynputBackend(InputBackend):
    """Contrôle via pynput (API système de l'OS)"""

    name = 'pynput'

    def __init__(self):
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self._last_blocked_warning = 0
        self._is_admin = sys.platform == 'win32' and bool(ctypes.windll.shell32.IsUserAnAdmin())
        logger.info("Backend pynput initialisé" + (" (administrateur)" if self._is_admin else ""))

    def mouse_move(self, dx, dy):
        if sys.platform != 'win32':
            self.mouse.move(dx, dy)
            logger.debug(f"Souris déplacée: ({dx}, {dy})")
            return None

        x, y = self.mouse.position
        target = (x + dx, y + dy)
        moved = _user32.SetCursorPos(*target) and self.mouse.position != (x, y)

        # Le curseur n'a pas bougé alors que la cible est dans l'écran :
        # Windows (UIPI) bloque l'injection vers une fenêtre administrateur
        if not moved and (dx or dy) and self._on_screen(*target):
            return self._blocked()

        logger.debug(f"Souris déplacée: ({dx}, {dy})")
        return None

    @staticmethod
    def _on_screen(x, y):
        left = _user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
        top = _user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
        width = _user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
        height = _user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
        return left <= x < left + width and top <= y < top + height

    def _blocked(self):
        """Retourne l'avertissement à envoyer au client (au plus toutes les 5 s)"""
        now = time.monotonic()
        if now - self._last_blocked_warning < BLOCKED_WARNING_INTERVAL:
            return None
        self._last_blocked_warning = now
        message = BLOCKED_MESSAGE_ADMIN if self._is_admin else BLOCKED_MESSAGE
        logger.warning(message)
        return message

    def mouse_click(self, button='left'):
        self.mouse.click(BUTTONS.get(button, Button.left))
        logger.debug(f"Clic {button}")

    def mouse_double_click(self, button='left'):
        self.mouse.click(BUTTONS.get(button, Button.left), 2)
        logger.debug(f"Double clic {button}")

    def mouse_scroll(self, dx, dy):
        self.mouse.scroll(dx, dy)
        logger.debug(f"Scroll: dx={dx}, dy={dy}")

    def keyboard_type(self, text):
        self.keyboard.type(text)
        logger.debug(f"Texte tapé: {text[:20]}{'...' if len(text) > 20 else ''}")

    def keyboard_press(self, key_name):
        key = KEYS.get(key_name.lower())
        if key is None:
            logger.warning(f"Touche inconnue: {key_name}")
            return
        self.keyboard.tap(key)
        logger.debug(f"Touche pressée: {key_name}")
