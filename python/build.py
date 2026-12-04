#!/usr/bin/env python3
"""
Construit SmartCTRL pour l'OS courant (PyInstaller)

    pip install pyinstaller
    python build.py              exécutable portable : dist/smartctrl(.exe)
    python build.py --installer  Windows : installateur dist/SmartCTRL-Setup-<version>.exe
                                 (nécessite Inno Setup 6)

Sous Windows, l'exécutable est l'application de bureau (icône dans la zone de
notification, sans console). Ailleurs, c'est le serveur en mode console.
L'utilisateur final n'a besoin ni de Python ni de Node.js.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import PyInstaller.__main__

PYTHON_DIR = Path(__file__).resolve().parent
ROOT_DIR = PYTHON_DIR.parent
CLIENT_DIR = ROOT_DIR / 'client'
BUILD_DIR = PYTHON_DIR / 'build'
DIST_DIR = PYTHON_DIR / 'dist'
ISS_FILE = ROOT_DIR / 'installer' / 'windows' / 'smartctrl.iss'

sys.path.insert(0, str(PYTHON_DIR))
from smartctrl import __version__  # noqa: E402

WINDOWS = sys.platform == 'win32'
INSTALLER = '--installer' in sys.argv[1:]

if INSTALLER and not WINDOWS:
    sys.exit("L'installateur n'existe que pour Windows")

# pynput charge son implémentation selon l'OS de façon dynamique
if WINDOWS:
    hidden_imports = ['pynput.keyboard._win32', 'pynput.mouse._win32', 'pystray._win32']
elif sys.platform == 'darwin':
    hidden_imports = ['pynput.keyboard._darwin', 'pynput.mouse._darwin']
else:
    hidden_imports = [
        'pynput.keyboard._xorg', 'pynput.mouse._xorg',
        'smartctrl.backends.uinput_backend',
    ]

hidden_imports += ['smartctrl.backends.pynput_backend']

entry = PYTHON_DIR / 'smartctrl' / ('desktop.py' if WINDOWS else '__main__.py')

args = [
    str(entry),
    '--name', 'smartctrl',
    '--noconfirm',
    '--clean',
    '--paths', str(PYTHON_DIR),
    '--add-data', f'{CLIENT_DIR}{os.pathsep}client',
    '--workpath', str(BUILD_DIR),
    '--specpath', str(BUILD_DIR),
]

if WINDOWS:
    from smartctrl.icon import save_ico

    BUILD_DIR.mkdir(exist_ok=True)
    icon_path = BUILD_DIR / 'smartctrl.ico'
    save_ico(icon_path)
    args += ['--windowed', '--icon', str(icon_path)]
else:
    args += ['--console']

if INSTALLER:
    # Dossier (et non fichier unique) : démarrage plus rapide, moins de faux positifs antivirus
    args += ['--onedir', '--distpath', str(DIST_DIR / 'app')]
else:
    args += ['--onefile', '--distpath', str(DIST_DIR)]

for module in hidden_imports:
    args += ['--hidden-import', module]

PyInstaller.__main__.run(args)


def find_iscc():
    candidates = [
        shutil.which('iscc'),
        Path(os.environ.get('ProgramFiles(x86)', '')) / 'Inno Setup 6' / 'ISCC.exe',
        Path(os.environ.get('ProgramFiles', '')) / 'Inno Setup 6' / 'ISCC.exe',
        Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs' / 'Inno Setup 6' / 'ISCC.exe',
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return str(candidate)
    return None


if INSTALLER:
    iscc = find_iscc()
    if not iscc:
        sys.exit("Inno Setup 6 introuvable : https://jrsoftware.org/isdl.php (ou winget install JRSoftware.InnoSetup)")
    subprocess.run([iscc, f'/DAppVersion={__version__}', str(ISS_FILE)], check=True)
    print(f'\nInstallateur : {DIST_DIR / f"SmartCTRL-Setup-{__version__}.exe"}')
