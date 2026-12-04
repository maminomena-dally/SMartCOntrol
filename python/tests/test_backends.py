import pytest

from smartctrl.backends import create_backend
from smartctrl.backends.base import InputBackend


class RecordingBackend(InputBackend):
    name = 'recording'

    def __init__(self):
        self.calls = []

    def mouse_move(self, dx, dy):
        self.calls.append(('move', dx, dy))

    def mouse_click(self, button='left'):
        self.calls.append(('click', button))

    def mouse_double_click(self, button='left'):
        self.calls.append(('double_click', button))

    def mouse_scroll(self, dx, dy):
        self.calls.append(('scroll', dx, dy))
        return 'avertissement'

    def keyboard_type(self, text):
        self.calls.append(('type', text))

    def keyboard_press(self, key_name):
        self.calls.append(('press', key_name))


def test_dispatch_commandes():
    b = RecordingBackend()
    b.handle_command({'type': 'mouse_move', 'dx': 10.6, 'dy': -3.4})
    b.handle_command({'type': 'click', 'button': 'right'})
    b.handle_command({'type': 'double_click'})
    b.handle_command({'type': 'keyboard_type', 'text': 'été à Noël'})
    b.handle_command({'type': 'keyboard_press', 'key': 'Enter'})
    assert b.calls == [
        ('move', 11, -3),  # arrondi comme Math.round côté Node
        ('click', 'right'),
        ('double_click', 'left'),
        ('type', 'été à Noël'),
        ('press', 'Enter'),
    ]


def test_avertissement_retourne():
    assert RecordingBackend().handle_command({'type': 'scroll', 'dx': 0, 'dy': 2}) == 'avertissement'


@pytest.mark.parametrize('command', [
    {'type': 'mouse_move'},             # paramètres manquants
    {'type': 'inconnue'},
    {'type': 'mouse_move', 'dx': 'a', 'dy': 1},
])
def test_commandes_invalides_sans_exception(command):
    b = RecordingBackend()
    assert b.handle_command(command) is None
    assert b.calls == []


def test_backend_inconnu():
    with pytest.raises(ValueError):
        create_backend('inexistant')
