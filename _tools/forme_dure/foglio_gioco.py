"""Foglio delle immagini del collaudo, ritaglio centrale. uv run --no-project --with pillow python foglio_gioco.py <cartella> <uscita.png> <nome...>"""
import sys
from PIL import Image, ImageDraw
c, u, n = sys.argv[1], sys.argv[2], sys.argv[3:]; k = 4; w, h = 480, 450
o = Image.new("RGB", (w * k, h * ((len(n) + k - 1) // k)))
for i, x in enumerate(n):
    im = Image.open(f"{c}/{x}.png").convert("RGB"); W, H = im.size; im = im.crop((int(W * .31), int(H * .30), int(W * .69), int(H * .93))).resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((8, 8), x, fill="white"); o.paste(im, (i % k * w, i // k * h))
o.save(f"{c}/{u}"); print(f"{c}/{u}")
