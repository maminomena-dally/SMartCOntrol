"""
Backend pynput - Windows, macOS et Linux X11

La saisie de texte passe par Unicode : les accents et la disposition
du clavier (AZERTY, QWERTY...) sont gérés correctement.
"""

import logging

from pynput.keyboard import Controller as KeyboardController, Key
from pynput.mouse import Button, Controller as MouseController

from .base import InputBackend

logger = logging.getLogger('smartctrl.input')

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
        logger.info("Backend pynput initialisé")

    def mouse_move(self, dx, dy):
        self.mouse.move(dx, dy)
        logger.debug(f"Souris déplacée: ({dx}, {dy})")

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
