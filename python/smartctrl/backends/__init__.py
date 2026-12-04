"""
Sélection du backend de contrôle selon l'OS

- Linux   : uinput (noyau, X11 + Wayland), repli sur pynput (X11 uniquement)
- Windows : pynput (SendInput)
- macOS   : pynput (Quartz)
"""

import logging
import sys

logger = logging.getLogger('smartctrl.input')


def create_backend(name='auto'):
    """Crée le backend demandé, ou le plus adapté à l'OS si name == 'auto'"""
    auto = name == 'auto'
    if auto:
        name = 'uinput' if sys.platform.startswith('linux') else 'pynput'

    if name == 'uinput':
        try:
            from .uinput_backend import UInputBackend
            return UInputBackend()
        except (ImportError, OSError) as err:
            if not auto:
                raise
            logger.warning(f"uinput indisponible ({err})")
            if isinstance(err, PermissionError):
                logger.warning("Lancez ./scripts/setup-uinput.sh pour l'activer (requis sous Wayland)")
            logger.warning("Repli sur pynput (fonctionne uniquement sous X11)")
            name = 'pynput'

    if name == 'pynput':
        from .pynput_backend import PynputBackend
        return PynputBackend()

    raise ValueError(f"Backend inconnu: {name} (valeurs possibles: auto, uinput, pynput)")
