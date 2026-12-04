"""
Sélection du backend de contrôle selon l'OS

- Linux   : uinput (noyau, X11 + Wayland, sans dépendance à compiler)
- Windows : pynput (SendInput)
- macOS   : pynput (Quartz)

Sous Linux, pynput n'est pas installé par défaut (il impose evdev, à compiler) :
il reste utilisable avec SMARTCTRL_BACKEND=pynput s'il est installé à la main.
"""

import sys

UINPUT_HELP = (
    "Impossible d'accéder à /dev/uinput ({err}).\n"
    "Lancez ./scripts/setup-uinput.sh, puis déconnectez-vous et reconnectez-vous."
)


def create_backend(name='auto'):
    """Crée le backend demandé, ou le plus adapté à l'OS si name == 'auto'"""
    if name == 'auto':
        name = 'uinput' if sys.platform.startswith('linux') else 'pynput'

    if name == 'uinput':
        from .uinput_backend import UInputBackend
        try:
            return UInputBackend()
        except OSError as err:
            raise RuntimeError(UINPUT_HELP.format(err=err.strerror or err)) from err

    if name == 'pynput':
        from .pynput_backend import PynputBackend
        return PynputBackend()

    raise ValueError(f"Backend inconnu: {name} (valeurs possibles: auto, uinput, pynput)")
