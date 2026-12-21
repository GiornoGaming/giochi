"""Fogli di confronto concept e modello, stessa inquadratura. uv run --no-project --with pillow python <RADICE>/_tools/forme_dure/impagina.py <cartella dell'asset> [controlli]"""
import glob, json, os, sys
from PIL import Image
B = sys.argv[1] + "/"; C = B + (sys.argv[2] if len(sys.argv) > 2 else "controlli") + "/"; A = json.load(open(B + "asset.json", encoding="utf-8")); a = lambda f, n=1400: Image.open(f).convert("RGB").resize((n, n), Image.LANCZOS)
t = lambda i: i.crop(tuple(round(x * 1400) for x in A.get("ritaglio", (.2, 0, .8, 1))))
def fila(im, f):
    o = Image.new("RGB", (sum(i.width for i in im), im[0].height)); x = 0
    for i in im: o.paste(i, (x, 0)); x += i.width
    o.save(C + f); print(f)
I = A.get("immagini", {})
if "concept" in I and os.path.exists(C + "v_concept.png"):
    fila([t(a(B + I["concept"])), t(a(C + "v_concept.png"))], "confronto_concept.png"); Image.blend(a(B + I["concept"]), a(C + "v_concept.png"), .5).save(C + "sovrapposto.png")
tav = [x for k in ("fronte", "lato") if "tavola_" + k in I for x in (t(a(B + I["tavola_" + k])), t(a(C + f"v_{k}.png")))]
if tav: fila(tav, "confronto_tavola.png")
pp = sorted(glob.glob(C + "p_*.png"))
if pp: fila([a(p, 900) for p in pp], "primi_piani.png")
