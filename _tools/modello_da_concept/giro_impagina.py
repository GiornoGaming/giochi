"""Impagina il giro in grigio: una riga per altezza (dall'alto, di fronte, dal basso), una colonna ogni 45 gradi.
Uso:  python giro_impagina.py <cartella di lavoro> <foglio.png>      (dopo giro_grigio.py in Blender)
Scrive un foglio per gruppo: <foglio>_corpo.png, <foglio>_testa.png."""
import glob
import os
import sys

from PIL import Image

cartella, uscita = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
file = sorted(glob.glob(os.path.join(cartella, "_giro", "*.png")))
for gruppo in sorted({os.path.basename(f).split("_")[0] for f in file}):
    righe = {}
    for f in file:
        g, alt, az = os.path.basename(f)[:-4].split("_")
        if g == gruppo:
            righe.setdefault(int(alt), []).append((int(az), f))
    prima = Image.open(next(iter(righe.values()))[0][1])
    foglio = Image.new("RGB", (prima.width * 8, prima.height * len(righe)), (238, 238, 238))
    for r, alt in enumerate(sorted(righe, reverse=True)):
        for c, (_, f) in enumerate(sorted(righe[alt])):
            im = Image.open(f).convert("RGBA")
            foglio.paste(im, (c * prima.width, r * prima.height), im.split()[3])
    nome = uscita[:-4] + f"_{gruppo}.png"
    foglio.save(nome)
    print(nome)
