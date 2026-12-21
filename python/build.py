#!/usr/bin/env python3
"""
Construit SmartCTRL pour l'OS courant (PyInstaller)

    pip install pyinstaller
    python build.py              exécutable portable : dist/smartctrl(.exe)
    python build.py --installer  Windows : installateur dist/SmartCTRL-Setup-<version>.exe
                                           (nécessite Inno Setup 6)
                                 Linux : paquet dist/smartctrl_<version>_amd64.deb
                                         (nécessite dpkg-deb)

C'est l'application de bureau (smartctrl/desktop.py) : sous Windows avec une
icône dans la zone de notification et sans console, ailleurs en mode console.
L'utilisateur final n'a besoin ni de Python ni de Node.js.

Signature Windows (optionnelle) : si SMARTCTRL_SIGN_PFX (chemin d'un certificat
.pfx de signature de code) et SMARTCTRL_SIGN_PASSWORD sont définies, smartctrl.exe
et l'installateur sont signés (signtool, Windows SDK). Sinon, rien n'est signé.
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
DEB_SCRIPT = ROOT_DIR / 'installer' / 'linux' / 'build-deb.sh'

sys.path.insert(0, str(PYTHON_DIR))
from smartctrl import __version__  # noqa: E402

WINDOWS = sys.platform == 'win32'
LINUX = sys.platform.startswith('linux')
INSTALLER = '--installer' in sys.argv[1:]

if INSTALLER and not (WINDOWS or LINUX):
    sys.exit("L'installateur n'existe que pour Windows (.exe) et Linux (.deb)")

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

entry = PYTHON_DIR / 'smartctrl' / 'desktop.py'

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


def find_signtool():
    found = shutil.which('signtool')
    if found:
        return found
    kits = Path(os.environ.get('ProgramFiles(x86)', '')) / 'Windows Kits' / '10' / 'bin'
    candidates = sorted(kits.glob('*/x64/signtool.exe'))
    return str(candidates[-1]) if candidates else None


def sign(path):
    """Signe un .exe si un certificat est fourni (SMARTCTRL_SIGN_PFX / SMARTCTRL_SIGN_PASSWORD)"""
    pfx = os.environ.get('SMARTCTRL_SIGN_PFX')
    if not (WINDOWS and pfx):
        return
    signtool = find_signtool()
    if not signtool:
        sys.exit('signtool introuvable : installez le Windows SDK')
    subprocess.run([
        signtool, 'sign', '/f', pfx, '/p', os.environ.get('SMARTCTRL_SIGN_PASSWORD', ''),
        '/fd', 'sha256', '/tr', 'http://timestamp.digicert.com', '/td', 'sha256',
        '/d', 'SmartCTRL', str(path),
    ], check=True)
    print(f'Signé : {path}')


sign(DIST_DIR / 'app' / 'smartctrl' / 'smartctrl.exe' if INSTALLER else DIST_DIR / 'smartctrl.exe')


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


if INSTALLER and LINUX:
    from smartctrl.icon import make_icon

    icon_png = BUILD_DIR / 'smartctrl.png'
    make_icon(256).save(icon_png)
    deb = DIST_DIR / f'smartctrl_{__version__}_amd64.deb'
    subprocess.run(['bash', str(DEB_SCRIPT), str(DIST_DIR / 'app' / 'smartctrl'), __version__,
                    str(icon_png), str(deb)], check=True)
    print(f'\nPaquet : {deb}')

if INSTALLER and WINDOWS:
    iscc = find_iscc()
    if not iscc:
        sys.exit("Inno Setup 6 introuvable : https://jrsoftware.org/isdl.php (ou winget install JRSoftware.InnoSetup)")
    subprocess.run([iscc, f'/DAppVersion={__version__}', str(ISS_FILE)], check=True)
    setup = DIST_DIR / f'SmartCTRL-Setup-{__version__}.exe'
    sign(setup)
    print(f'\nInstallateur : {setup}')
