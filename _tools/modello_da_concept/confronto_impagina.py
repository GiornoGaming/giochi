"""Foglio di confronto tavola modello / modello, parte fuori da Blender: affianca per ogni vista tavola, modello e
differenza delle sagome (rosso = c'e' nella tavola e manca nel modello, blu = c'e' in piu'), aggiunge i tre quarti
e stampa la sovrapposizione delle sagome (1 = identiche). E' un controllo di MISURE (altezza, larghezze, ingombri contro la tavola), non di somiglianza: quattro modelli
bocciati dall'utente avevano 0,91-0,96. Il numero non si mostra come prova di qualita' (audit 2026-12, proposta 4).

Uso:  python confronto_impagina.py <cartella di lavoro>     (dopo confronto_concept.py in Blender)
"""
import json
import os
import sys

import numpy as np
from PIL import Image

cartella = os.path.abspath(sys.argv[1])
d = json.load(open(os.path.join(cartella, "_confronto", "confronto.json")))
npz = np.load(os.path.join(cartella, "misure.npz"))
FONDO, H = (205, 205, 205), 730                             # grigio: su bianco le parti chiare non si leggono


def alta(p):
    return p.resize((round(p.width * H / p.height), H), Image.LANCZOS)


def su_fondo(file):
    r = Image.open(file).convert("RGBA")
    m = Image.new("RGB", r.size, FONDO)
    m.paste(r, mask=r.split()[3])
    return m, np.asarray(r.split()[3]) > 128


trii, numeri = [], {}
for nome, file in d["viste"]:
    modello, b = su_fondo(file)
    a = npz[f"classi_{nome}"] != 0
    numeri[nome] = round(float((a & b).sum() / (a | b).sum()), 3)
    diff = np.full(a.shape + (3,), 255, np.uint8)
    diff[a & b] = (200, 200, 200)
    diff[a & ~b] = (220, 60, 60)
    diff[~a & b] = (60, 90, 220)
    trii.append([alta(Image.fromarray(npz[f"rgb_{nome}"])), alta(modello), alta(Image.fromarray(diff))])
meta = (len(trii) + 1) // 2
riga1 = [p for t in trii[:meta] for p in t]
riga2 = [p for t in trii[meta:] for p in t] + [alta(su_fondo(f)[0]) for f in d["quarti"]]
foglio = Image.new("RGB", (max(sum(p.width for p in r) for r in (riga1, riga2)), 2 * H), "white")
for k, riga in enumerate((riga1, riga2)):
    x = 0
    for p in riga:
        foglio.paste(p, (x, k * H))
        x += p.width
foglio.save(d["uscita"])
print(d["uscita"], "sovrapposizione delle sagome:", numeri)
