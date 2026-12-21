"""
Icône et écran de démarrage de l'application Android, à partir du logo SmartCTRL
(python/smartctrl/icon.py). À relancer seulement si le logo change :

    python/venv/Scripts/python mobile/make_icons.py     (Windows)
    python/venv/bin/python mobile/make_icons.py         (Linux / macOS)
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'python'))
from smartctrl.icon import PRIMARY, make_icon  # noqa: E402

RES = ROOT / 'mobile' / 'android' / 'app' / 'src' / 'main' / 'res'
BACKGROUND = (15, 23, 42, 255)  # #0f172a, fond de l'application
DENSITIES = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}


def round_icon(size):
    icon = make_icon(size)
    mask = Image.new('L', (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    out.paste(Image.new('RGBA', (size, size), PRIMARY), mask=mask.resize((size, size), Image.LANCZOS))
    glyph = make_icon(size, background=False)
    return Image.alpha_composite(out, glyph)


def foreground(size):
    """Couche avant de l'icône adaptative (108 dp, logo dans la zone sûre de 66 dp)"""
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    glyph = make_icon(round(size * 0.72), background=False)
    offset = (size - glyph.width) // 2
    out.paste(glyph, (offset, offset), glyph)
    return out


def splash(path):
    with Image.open(path) as old:
        w, h = old.size
    out = Image.new('RGBA', (w, h), BACKGROUND)
    logo = make_icon(round(min(w, h) * 0.22))
    out.paste(logo, ((w - logo.width) // 2, (h - logo.height) // 2), logo)
    out.convert('RGB').save(path)


for name, scale in DENSITIES.items():
    folder = RES / f'mipmap-{name}'
    make_icon(round(48 * scale)).save(folder / 'ic_launcher.png')
    round_icon(round(48 * scale)).save(folder / 'ic_launcher_round.png')
    foreground(round(108 * scale)).save(folder / 'ic_launcher_foreground.png')

(RES / 'values' / 'ic_launcher_background.xml').write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
    '    <color name="ic_launcher_background">#6366F1</color>\n</resources>\n',
    encoding='utf-8',
)

for path in RES.glob('drawable*/splash.png'):
    splash(path)

print('Icônes et écrans de démarrage générés dans', RES)
