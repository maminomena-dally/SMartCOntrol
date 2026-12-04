import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from smartctrl import config  # noqa: E402

TOKEN = 'token-de-test'


@pytest.fixture(autouse=True)
def session_token(monkeypatch):
    monkeypatch.setattr(config, 'SESSION_TOKEN', TOKEN)
    return TOKEN


class FakeBackend:
    """Backend qui enregistre les commandes au lieu de bouger la souris"""

    name = 'fake'

    def __init__(self, warning=None):
        self.commands = []
        self.warning = warning
        self.closed = False

    def handle_command(self, command):
        self.commands.append(command)
        return self.warning

    def close(self):
        self.closed = True


@pytest.fixture
def backend():
    return FakeBackend()
