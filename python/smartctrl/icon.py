"""
Icône SmartCTRL, dessinée avec Pillow (même logo que la page du QR code)

Utilisée pour la zone de notification et, au build, pour l'exe et l'installateur.
"""

from PIL import Image, ImageDraw

PRIMARY = (99, 102, 241, 255)  # #6366f1
WHITE = (255, 255, 255, 255)
SUPERSAMPLING = 4  # dessin en grand puis réduction : bords lisses

ICO_SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def make_icon(size=256, background=True):
    """Carré violet arrondi avec un téléphone blanc (background=False : téléphone seul)"""
    s = size * SUPERSAMPLING
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if background:
        draw.rounded_rectangle([0, 0, s - 1, s - 1], radius=round(s * 0.22), fill=PRIMARY)

    # Téléphone (contour épais pour rester lisible en 16 px)
    stroke = round(s * 0.07)
    w, h = s * 0.42, s * 0.64
    x0, y0 = (s - w) / 2, (s - h) / 2
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=round(s * 0.09), outline=WHITE, width=stroke)

    def bar(x1, y1, x2, y2):
        """Trait aux extrémités arrondies"""
        half = stroke / 2
        draw.rounded_rectangle([x1 - half, y1 - half, x2 + half, y2 + half], radius=half, fill=WHITE)

    cx = s / 2
    bar(cx, y0 + h * 0.24, cx, y0 + h * 0.46)          # curseur
    bar(cx - w * 0.16, y0 + h * 0.80, cx + w * 0.16, y0 + h * 0.80)  # bouton

    return img.resize((size, size), Image.LANCZOS)


def save_ico(path):
    """Enregistre l'icône multi-tailles (.ico) pour l'exe et l'installateur"""
    make_icon(256).save(path, format='ICO', sizes=ICO_SIZES)
