"""Foglio delle pose del rig. uv run --no-project --with pillow python <RADICE>/_tools/forme_dure/foglio_pose.py <cartella dell'asset>"""
import glob, os, sys
from PIL import Image, ImageDraw
C = sys.argv[1] + "/controlli_rig/"; f = sorted((x for x in glob.glob(C + "*.png") if os.path.basename(x) != "pose.png"), key=os.path.getmtime); k = 6
o = Image.new("RGB", (400 * k, 500 * ((len(f) + k - 1) // k)))
for i, p in enumerate(f):
    im = Image.open(p).convert("RGB").crop((100, 50, 500, 550)); ImageDraw.Draw(im).text((8, 8), os.path.basename(p)[:-4], fill="white"); o.paste(im, (i % k * 400, i // k * 500))
o.save(C + "pose.png"); print(C + "pose.png")
