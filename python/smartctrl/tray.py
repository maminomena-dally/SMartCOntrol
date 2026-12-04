"""
Icône SmartCTRL dans la zone de notification
"""

import pystray

from smartctrl.icon import make_icon


def run_tray(tooltip, on_show, on_quit):
    """Affiche l'icône et bloque jusqu'à « Quitter » (doit tourner dans le thread principal)"""

    def show(icon, item):
        on_show()

    def quit_app(icon, item):
        icon.stop()
        on_quit()

    menu = pystray.Menu(
        # default=True : action du double-clic sur l'icône
        pystray.MenuItem('Afficher le QR code', show, default=True),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem('Quitter SmartCTRL', quit_app),
    )
    pystray.Icon('SmartCTRL', make_icon(64), tooltip, menu).run()
