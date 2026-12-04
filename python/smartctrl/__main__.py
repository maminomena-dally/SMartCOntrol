"""
Point d'entrée : python -m smartctrl
Imports absolus pour que PyInstaller puisse aussi l'utiliser comme script
"""

from smartctrl.server import main

if __name__ == '__main__':
    main()
