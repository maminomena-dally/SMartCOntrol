"""
Accès direct à /dev/uinput, sans dépendance à compiler (remplace python-evdev)

python-evdev n'existe que sous forme de sources à compiler (gcc, en-têtes Python
et noyau), absents de la plupart des installations Linux de bureau. Le protocole
uinput est simple : quelques ioctl, puis des structures input_event écrites dans
le fichier. Valeurs : linux/input-event-codes.h et linux/uinput.h.
"""

import fcntl
import os
import struct

# Types d'événements
EV_SYN = 0x00
EV_KEY = 0x01
EV_REL = 0x02
SYN_REPORT = 0

# Axes relatifs
REL_X = 0x00
REL_Y = 0x01
REL_HWHEEL = 0x06
REL_WHEEL = 0x08

# Boutons de la souris
BTN_LEFT = 0x110
BTN_RIGHT = 0x111
BTN_MIDDLE = 0x112

# Touches du clavier (positions physiques d'un clavier QWERTY US)
KEY_ESC = 1
KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0 = range(2, 12)
KEY_MINUS = 12
KEY_EQUAL = 13
KEY_BACKSPACE = 14
KEY_TAB = 15
KEY_Q, KEY_W, KEY_E, KEY_R, KEY_T, KEY_Y, KEY_U, KEY_I, KEY_O, KEY_P = range(16, 26)
KEY_LEFTBRACE = 26
KEY_RIGHTBRACE = 27
KEY_ENTER = 28
KEY_LEFTCTRL = 29
KEY_A, KEY_S, KEY_D, KEY_F, KEY_G, KEY_H, KEY_J, KEY_K, KEY_L = range(30, 39)
KEY_SEMICOLON = 39
KEY_APOSTROPHE = 40
KEY_GRAVE = 41
KEY_LEFTSHIFT = 42
KEY_BACKSLASH = 43
KEY_Z, KEY_X, KEY_C, KEY_V, KEY_B, KEY_N, KEY_M = range(44, 51)
KEY_COMMA = 51
KEY_DOT = 52
KEY_SLASH = 53
KEY_SPACE = 57
KEY_HOME = 102
KEY_UP = 103
KEY_PAGEUP = 104
KEY_LEFT = 105
KEY_RIGHT = 106
KEY_END = 107
KEY_DOWN = 108
KEY_PAGEDOWN = 109
KEY_DELETE = 111

# Touches déclarées par le clavier virtuel : bloc principal (Échap → pavé
# numérique) et bloc de navigation (Début → Suppr)
KEYBOARD_KEYS = list(range(KEY_ESC, 83 + 1)) + list(range(KEY_HOME, KEY_DELETE + 1))


def _ioc(direction, nr, size):
    return (direction << 30) | (size << 16) | (ord('U') << 8) | nr


UI_DEV_CREATE = _ioc(0, 1, 0)
UI_DEV_DESTROY = _ioc(0, 2, 0)
UI_SET_EVBIT = _ioc(1, 100, 4)
UI_SET_KEYBIT = _ioc(1, 101, 4)
UI_SET_RELBIT = _ioc(1, 102, 4)

BUS_VIRTUAL = 0x06

# struct input_event { struct timeval time; __u16 type; __u16 code; __s32 value; }
EVENT_FORMAT = 'llHHi'
EVENT_SIZE = struct.calcsize(EVENT_FORMAT)

# struct uinput_user_dev { char name[80]; struct input_id id; __u32 ff_effects_max;
#                          __s32 absmax[64], absmin[64], absfuzz[64], absflat[64]; }
# (méthode historique, acceptée par tous les noyaux)
USER_DEV_FORMAT = '=80s4HI256i'


class VirtualDevice:
    """Périphérique d'entrée virtuel (souris ou clavier) créé via /dev/uinput"""

    def __init__(self, name, keys=(), rels=()):
        self.fd = os.open('/dev/uinput', os.O_WRONLY | os.O_NONBLOCK)
        try:
            if keys:
                fcntl.ioctl(self.fd, UI_SET_EVBIT, EV_KEY)
                for key in keys:
                    fcntl.ioctl(self.fd, UI_SET_KEYBIT, key)
            if rels:
                fcntl.ioctl(self.fd, UI_SET_EVBIT, EV_REL)
                for rel in rels:
                    fcntl.ioctl(self.fd, UI_SET_RELBIT, rel)

            user_dev = struct.pack(
                USER_DEV_FORMAT, name.encode()[:79], BUS_VIRTUAL, 0, 0, 1, 0, *([0] * 256)
            )
            os.write(self.fd, user_dev)
            fcntl.ioctl(self.fd, UI_DEV_CREATE)
        except Exception:
            os.close(self.fd)
            raise

    def write(self, ev_type, code, value):
        os.write(self.fd, struct.pack(EVENT_FORMAT, 0, 0, ev_type, code, value))

    def syn(self):
        self.write(EV_SYN, SYN_REPORT, 0)

    def close(self):
        try:
            fcntl.ioctl(self.fd, UI_DEV_DESTROY)
        finally:
            os.close(self.fd)
