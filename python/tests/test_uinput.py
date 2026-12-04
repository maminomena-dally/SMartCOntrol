"""
Test réel du backend uinput : les événements produits sont relus depuis le noyau

Nécessite Linux avec /dev/uinput accessible en écriture et /dev/input/event*
en lecture (root, ou groupe input après ./scripts/setup-uinput.sh).
"""

import glob
import os
import select
import struct
import sys
import time

import pytest

if not sys.platform.startswith('linux'):
    pytest.skip('uinput existe uniquement sous Linux', allow_module_level=True)
if not os.access('/dev/uinput', os.W_OK):
    pytest.skip('/dev/uinput non accessible (voir scripts/setup-uinput.sh)', allow_module_level=True)

from smartctrl.backends import linux_input as e  # noqa: E402
from smartctrl.backends.uinput_backend import UInputBackend  # noqa: E402


def open_device(name, timeout=3):
    """Ouvre /dev/input/eventN du dispositif (créé par le noyau peu après UInputBackend())"""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        for name_file in glob.glob('/sys/class/input/event*/device/name'):
            with open(name_file) as f:
                if f.read().strip() == name:
                    event = name_file.split('/')[4]
                    return os.open(f'/dev/input/{event}', os.O_RDONLY | os.O_NONBLOCK)
        time.sleep(0.1)
    pytest.fail(f'Dispositif {name} introuvable')


def read_events(fd, timeout=1):
    """Événements utiles (sans les SYN) reçus jusqu'à un silence de 0,2 s"""
    events = []
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        ready, _, _ = select.select([fd], [], [], 0.2)
        if not ready:
            break
        data = os.read(fd, e.EVENT_SIZE * 64)
        for offset in range(0, len(data), e.EVENT_SIZE):
            _, _, ev_type, code, value = struct.unpack_from(e.EVENT_FORMAT, data, offset)
            if ev_type != e.EV_SYN:
                events.append((ev_type, code, value))
    return events


@pytest.fixture(scope='module')
def devices():
    backend = UInputBackend()
    mouse = open_device('smart-remote-mouse')
    keyboard = open_device('smart-remote-keyboard')
    time.sleep(0.3)  # laisser le noyau finir d'enregistrer les dispositifs
    yield backend, mouse, keyboard
    os.close(mouse)
    os.close(keyboard)
    backend.close()


def test_deplacement(devices):
    backend, mouse, _ = devices
    backend.handle_command({'type': 'mouse_move', 'dx': 10, 'dy': -5})
    assert read_events(mouse) == [(e.EV_REL, e.REL_X, 10), (e.EV_REL, e.REL_Y, -5)]


def test_clic_droit(devices):
    backend, mouse, _ = devices
    backend.handle_command({'type': 'click', 'button': 'right'})
    assert read_events(mouse) == [(e.EV_KEY, e.BTN_RIGHT, 1), (e.EV_KEY, e.BTN_RIGHT, 0)]


def test_scroll(devices):
    backend, mouse, _ = devices
    backend.handle_command({'type': 'scroll', 'dx': 0, 'dy': -2})
    assert read_events(mouse) == [(e.EV_REL, e.REL_WHEEL, -2)]


def test_frappe_majuscule(devices):
    backend, _, keyboard = devices
    backend.handle_command({'type': 'keyboard_type', 'text': 'aZ'})
    assert read_events(keyboard) == [
        (e.EV_KEY, e.KEY_A, 1), (e.EV_KEY, e.KEY_A, 0),
        (e.EV_KEY, e.KEY_LEFTSHIFT, 1),
        (e.EV_KEY, e.KEY_Z, 1), (e.EV_KEY, e.KEY_Z, 0),
        (e.EV_KEY, e.KEY_LEFTSHIFT, 0),
    ]


@pytest.mark.parametrize('key, code', [('Enter', e.KEY_ENTER), ('up', e.KEY_UP), ('delete', e.KEY_DELETE)])
def test_touches_speciales(devices, key, code):
    """Les flèches et Suppr étaient ignorées avant (touches non déclarées)"""
    backend, _, keyboard = devices
    backend.handle_command({'type': 'keyboard_press', 'key': key})
    assert read_events(keyboard) == [(e.EV_KEY, code, 1), (e.EV_KEY, code, 0)]
