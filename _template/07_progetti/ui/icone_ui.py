"""
Texture dell'interfaccia, fatte da script: chiave, fiamma del cursore, velo, bagliore.
Bianche con alfa: il colore si dà in UMG (tinta del pennello), così un'icona sola serve a tutti gli stati.
Uso:  python icone_ui.py   ->  scrive in 03_texture/ui/
Disegno a 4x e riduzione (supercampionamento, come un render con più campioni per pixel).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(QUI, "..", "..", "03_texture", "ui"))
os.makedirs(OUT, exist_ok=True)
SS = 4


def salva(img, nome, dim):
    img.resize(dim, Image.LANCZOS).save(os.path.join(OUT, nome))
    return nome


def chiave():
    """Chiave antica: anello, fusto, mappa a due denti. Stesso disegno del concept (viewBox 120x48)."""
    W, H = 120 * SS * 2, 48 * SS * 2      # 960x384 -> ridotta a 240x96
    k = W / 120
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    cx, cy, r, ri = 24 * k, 24 * k, 18 * k, 9 * k
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=0)
    d.polygon([(40 * k, 20 * k), (112 * k, 20 * k), (112 * k, 28 * k), (104 * k, 28 * k), (104 * k, 40 * k),
               (96 * k, 40 * k), (96 * k, 32 * k), (90 * k, 32 * k), (90 * k, 42 * k), (82 * k, 42 * k),
               (82 * k, 28 * k), (40 * k, 28 * k)], fill=255)
    rgba = Image.merge("RGBA", (Image.new("L", im.size, 255),) * 3 + (im,))
    return salva(rgba, "T_UI_Chiave.png", (240, 96))


def fiamma():
    """Cursore della voce selezionata: goccia di fiamma, nucleo chiaro in basso, sfuma in alto."""
    W, H = 64 * SS, 96 * SS
    a = Image.new("L", (W, H), 0)
    px = a.load()
    for y in range(H):
        for x in range(W):
            u = (x - W / 2) / (W / 2)
            v = y / H                       # 0 in alto, 1 in basso
            larg = math.sin(math.pi * min(1.0, v * 1.15)) ** 0.8 * (0.35 + 0.65 * v)
            if larg <= 0:
                continue
            q = abs(u) / larg
            if q < 1:
                px[x, y] = int(255 * (1 - q ** 2) * min(1.0, v * 1.6))
    a = a.filter(ImageFilter.GaussianBlur(3 * SS))
    rgba = Image.merge("RGBA", (Image.new("L", a.size, 255),) * 3 + (a,))
    return salva(rgba, "T_UI_Fiamma.png", (64, 96))


def radiale(nome, dim, esp):
    """Macchia radiale morbida (alfa 1 al centro, 0 al bordo). esp: durezza della caduta."""
    W, H = dim[0] * 2, dim[1] * 2
    a = Image.new("L", (W, H), 0)
    px = a.load()
    for y in range(H):
        for x in range(W):
            r = math.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2))
            if r < 1:
                t = 1 - r
                px[x, y] = int(255 * (t * t * (3 - 2 * t)) ** esp)
    rgba = Image.merge("RGBA", (Image.new("L", a.size, 255),) * 3 + (a,))
    return salva(rgba, nome, dim)


if __name__ == "__main__":
    print(chiave(), fiamma(), radiale("T_UI_Velo.png", (512, 256), 0.8), radiale("T_UI_Bagliore.png", (256, 128), 1.6))
    print("->", OUT)
