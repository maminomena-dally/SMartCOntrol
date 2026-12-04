#!/usr/bin/env python3
"""
Construit un exécutable autonome SmartCTRL pour l'OS courant (PyInstaller)

    pip install pyinstaller
    python build.py

Résultat : dist/smartctrl (Linux/macOS) ou dist/smartctrl.exe (Windows)
L'utilisateur final n'a besoin ni de Python ni de Node.js.
"""

import os
import sys
from pathlib import Path

import PyInstaller.__main__

PYTHON_DIR = Path(__file__).resolve().parent
CLIENT_DIR = PYTHON_DIR.parent / 'client'

# pynput charge son implémentation selon l'OS de façon dynamique
if sys.platform == 'win32':
    hidden_imports = ['pynput.keyboard._win32', 'pynput.mouse._win32']
elif sys.platform == 'darwin':
    hidden_imports = ['pynput.keyboard._darwin', 'pynput.mouse._darwin']
else:
    hidden_imports = [
        'pynput.keyboard._xorg', 'pynput.mouse._xorg',
        'smartctrl.backends.uinput_backend',
    ]

hidden_imports += ['smartctrl.backends.pynput_backend']

args = [
    str(PYTHON_DIR / 'smartctrl' / '__main__.py'),
    '--name', 'smartctrl',
    '--onefile',
    '--console',
    '--noconfirm',
    '--clean',
    '--paths', str(PYTHON_DIR),
    '--add-data', f'{CLIENT_DIR}{os.pathsep}client',
    '--distpath', str(PYTHON_DIR / 'dist'),
    '--workpath', str(PYTHON_DIR / 'build'),
    '--specpath', str(PYTHON_DIR / 'build'),
]
for module in hidden_imports:
    args += ['--hidden-import', module]

PyInstaller.__main__.run(args)
