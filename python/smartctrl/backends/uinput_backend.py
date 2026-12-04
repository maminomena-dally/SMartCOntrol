"""
Backend uinput - Linux (niveau noyau)
Utilise /dev/uinput pour fonctionner sur X11 ET Wayland
"""

import logging
import time

from evdev import UInput, ecodes as e

from .base import InputBackend

logger = logging.getLogger('smartctrl.input')

BUTTONS = {
    'left': e.BTN_LEFT,
    'right': e.BTN_RIGHT,
    'middle': e.BTN_MIDDLE,
}

# Mapping des caractères (disposition QWERTY US : l'OS traduit selon sa disposition)
CHAR_MAP = {
    # Chiffres
    '0': e.KEY_0, '1': e.KEY_1, '2': e.KEY_2, '3': e.KEY_3,
    '4': e.KEY_4, '5': e.KEY_5, '6': e.KEY_6, '7': e.KEY_7,
    '8': e.KEY_8, '9': e.KEY_9,

    # Symboles
    ' ': e.KEY_SPACE,
    '\n': e.KEY_ENTER,
    '\t': e.KEY_TAB,
    '.': e.KEY_DOT,
    ',': e.KEY_COMMA,
    ';': e.KEY_SEMICOLON,
    ':': (e.KEY_LEFTSHIFT, e.KEY_SEMICOLON),
    '/': e.KEY_SLASH,
    '?': (e.KEY_LEFTSHIFT, e.KEY_SLASH),
    '-': e.KEY_MINUS,
    '_': (e.KEY_LEFTSHIFT, e.KEY_MINUS),
    '=': e.KEY_EQUAL,
    '+': (e.KEY_LEFTSHIFT, e.KEY_EQUAL),
    '[': e.KEY_LEFTBRACE,
    ']': e.KEY_RIGHTBRACE,
    '{': (e.KEY_LEFTSHIFT, e.KEY_LEFTBRACE),
    '}': (e.KEY_LEFTSHIFT, e.KEY_RIGHTBRACE),
    '\\': e.KEY_BACKSLASH,
    '|': (e.KEY_LEFTSHIFT, e.KEY_BACKSLASH),
    '\'': e.KEY_APOSTROPHE,
    '"': (e.KEY_LEFTSHIFT, e.KEY_APOSTROPHE),
    '`': e.KEY_GRAVE,
    '~': (e.KEY_LEFTSHIFT, e.KEY_GRAVE),
    '!': (e.KEY_LEFTSHIFT, e.KEY_1),
    '@': (e.KEY_LEFTSHIFT, e.KEY_2),
    '#': (e.KEY_LEFTSHIFT, e.KEY_3),
    '$': (e.KEY_LEFTSHIFT, e.KEY_4),
    '%': (e.KEY_LEFTSHIFT, e.KEY_5),
    '^': (e.KEY_LEFTSHIFT, e.KEY_6),
    '&': (e.KEY_LEFTSHIFT, e.KEY_7),
    '*': (e.KEY_LEFTSHIFT, e.KEY_8),
    '(': (e.KEY_LEFTSHIFT, e.KEY_9),
    ')': (e.KEY_LEFTSHIFT, e.KEY_0),
}

# Lettres minuscules et majuscules (Shift)
for _letter in 'abcdefghijklmnopqrstuvwxyz':
    _code = getattr(e, f'KEY_{_letter.upper()}')
    CHAR_MAP[_letter] = _code
    CHAR_MAP[_letter.upper()] = (e.KEY_LEFTSHIFT, _code)

KEYS = {
    'enter': e.KEY_ENTER,
    'return': e.KEY_ENTER,
    'esc': e.KEY_ESC,
    'escape': e.KEY_ESC,
    'tab': e.KEY_TAB,
    'space': e.KEY_SPACE,
    'backspace': e.KEY_BACKSPACE,
    'delete': e.KEY_DELETE,
    'up': e.KEY_UP,
    'down': e.KEY_DOWN,
    'left': e.KEY_LEFT,
    'right': e.KEY_RIGHT,
    'home': e.KEY_HOME,
    'end': e.KEY_END,
    'pageup': e.KEY_PAGEUP,
    'pagedown': e.KEY_PAGEDOWN,
}


class UInputBackend(InputBackend):
    """Contrôle via des dispositifs virtuels /dev/uinput"""

    name = 'uinput'

    def __init__(self):
        # Dispositif souris virtuel
        self.mouse = UInput({
            e.EV_REL: [e.REL_X, e.REL_Y, e.REL_WHEEL, e.REL_HWHEEL],
            e.EV_KEY: [e.BTN_LEFT, e.BTN_RIGHT, e.BTN_MIDDLE],
        }, name='smart-remote-mouse')

        # Dispositif clavier virtuel (toutes les touches)
        keyboard_keys = list(range(e.KEY_ESC, e.KEY_KPDOT + 1))
        try:
            self.keyboard = UInput({
                e.EV_KEY: keyboard_keys,
            }, name='smart-remote-keyboard')
        except Exception:
            self.mouse.close()
            raise

        logger.info("Backend uinput initialisé (accès direct au noyau, X11 + Wayland)")

    def mouse_move(self, dx, dy):
        self.mouse.write(e.EV_REL, e.REL_X, dx)
        self.mouse.write(e.EV_REL, e.REL_Y, dy)
        self.mouse.syn()
        logger.debug(f"Souris déplacée: ({dx}, {dy})")

    def mouse_click(self, button='left'):
        btn = BUTTONS.get(button, e.BTN_LEFT)

        self.mouse.write(e.EV_KEY, btn, 1)
        self.mouse.syn()
        time.sleep(0.01)
        self.mouse.write(e.EV_KEY, btn, 0)
        self.mouse.syn()

        logger.debug(f"Clic {button}")

    def mouse_double_click(self, button='left'):
        self.mouse_click(button)
        time.sleep(0.05)
        self.mouse_click(button)
        logger.debug(f"Double clic {button}")

    def mouse_scroll(self, dx, dy):
        if dy != 0:
            self.mouse.write(e.EV_REL, e.REL_WHEEL, dy)
        if dx != 0:
            self.mouse.write(e.EV_REL, e.REL_HWHEEL, dx)
        self.mouse.syn()
        logger.debug(f"Scroll: dx={dx}, dy={dy}")

    def _tap(self, keycode):
        self.keyboard.write(e.EV_KEY, keycode, 1)
        self.keyboard.syn()
        time.sleep(0.02)
        self.keyboard.write(e.EV_KEY, keycode, 0)
        self.keyboard.syn()

    def keyboard_type(self, text):
        for char in text:
            keycode = CHAR_MAP.get(char)
            if keycode is None:
                logger.warning(f"Caractère non supporté: {repr(char)}")
                continue

            if isinstance(keycode, tuple):
                modifier, keycode = keycode
                self.keyboard.write(e.EV_KEY, modifier, 1)
                self.keyboard.syn()
                time.sleep(0.01)
                self._tap(keycode)
                time.sleep(0.01)
                self.keyboard.write(e.EV_KEY, modifier, 0)
                self.keyboard.syn()
            else:
                self._tap(keycode)

            time.sleep(0.02)

        logger.debug(f"Texte tapé: {text[:20]}{'...' if len(text) > 20 else ''}")

    def keyboard_press(self, key_name):
        key = KEYS.get(key_name.lower())
        if key is None:
            logger.warning(f"Touche inconnue: {key_name}")
            return
        self._tap(key)
        logger.debug(f"Touche pressée: {key_name}")

    def close(self):
        self.mouse.close()
        self.keyboard.close()
