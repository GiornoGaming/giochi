# Impagina un foglio di fotogrammi: immagini <nome>_<vista>_<NN>.png in righe (una per vista), numero di fotogramma
# sotto ogni immagine, titolo in alto.
#
# Uso:  python foglio_fotogrammi.py <cartella_immagini> <nome> <uscita.png> [--titolo "..."] [--fotogrammi 1,22,43]
import argparse
import glob
import os
import re

from PIL import Image, ImageDraw, ImageFont


def font(dim):
    for f in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, dim)
    return ImageFont.load_default()


def impagina(cartella, nome, uscita, titolo=None, fotogrammi=None):
    file = sorted(glob.glob(os.path.join(cartella, f"{nome}_*_[0-9][0-9].png")))
    viste = []
    for f in file:
        v = re.match(rf"{re.escape(nome)}_(.+)_\d\d\.png$", os.path.basename(f)).group(1)
        if v not in viste:
            viste.append(v)
    righe = [[Image.open(f).convert("RGB") for f in file if re.match(rf"{re.escape(nome)}_{v}_\d\d\.png$",
                                                                         os.path.basename(f))] for v in viste]
    w, h = righe[0][0].size
    n = max(len(r) for r in righe)
    alto, basso, sx = 44, 22, 70
    foglio = Image.new("RGB", (sx + n * w, alto + len(righe) * (h + basso)), (24, 24, 26))
    d = ImageDraw.Draw(foglio)
    d.text((10, 8), titolo or nome, fill=(235, 235, 235), font=font(24))
    for r, (vista, imm) in enumerate(zip(viste, righe)):
        y = alto + r * (h + basso)
        d.text((8, y + h // 2 - 10), vista, fill=(200, 200, 200), font=font(16))
        for i, im in enumerate(imm):
            foglio.paste(im, (sx + i * w, y))
            etichetta = f"f {fotogrammi[i]}" if fotogrammi and i < len(fotogrammi) else f"{i}"
            d.text((sx + i * w + 6, y + h + 2), etichetta, fill=(170, 170, 170), font=font(14))
    os.makedirs(os.path.dirname(os.path.abspath(uscita)), exist_ok=True)
    foglio.save(uscita)
    return uscita


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cartella")
    p.add_argument("nome")
    p.add_argument("uscita")
    p.add_argument("--titolo")
    p.add_argument("--fotogrammi")
    a = p.parse_args()
    fot = [int(x) for x in a.fotogrammi.split(",")] if a.fotogrammi else None
    print(impagina(a.cartella, a.nome, a.uscita, a.titolo, fot))
