"""Misura una tavola modello sui pixel: e' il righello di chi modella (script o persona).

Divide ogni vista in classi di colore (una per materiale o pezzo: cappotto, pelle, stivali...) e scrive nella
cartella di lavoro dell'asset:
    misure.json         scala, asse, quota di testa e suole di ogni vista; estensione di ogni classe riga per riga
    misure.npz          mappa delle classi e colori di ogni vista (per proiettare la texture e confrontare le sagome)
    misure_classi.png   le viste colorate per classe: si guarda per controllare che la divisione sia giusta

Uso:  python misura_concept.py <cartella_di_lavoro>      (la cartella contiene tavola.json)

tavola.json:
{
  "altezza_m": 1.485,                                  altezza reale decisa per l'asset
  "viste": {                                           "fronte" e "lato" obbligatorie
    "fronte": {"file": "percorso relativo alla cartella", "riquadro": [x0, y0, x1, y1],   riquadro facoltativo
               "camera": "fronte", "confronta": true, "asse": {"classe": "berretto"}},
    "lato":   {..., "camera": "lato", "asse": {"classe": "scuro", "z": [0.235, 0.26]}}
  },
  "classi": [ {"nome": "bianco", "s": [0, 0.16], "v": [0.5, 1]},        intervalli di tinta (gradi), saturazione, valore
              {"nome": "stivale", "h": [345, 14], "s": [0.45, 1], "v": [0.3, 1]} ]   applicate in ordine: l'ultima vince
}
"asse": l'asse verticale dell'asset in quella vista = centro della classe indicata (entro le quote z, se date).
Il fondo e' il quasi bianco raggiungibile dal bordo; cio' che non entra in nessuna classe e' "altro".
"""
import json
import os
import sys
from collections import deque

import numpy as np
from PIL import Image

TINTE = [(40, 110, 100), (220, 170, 40), (180, 50, 40), (230, 170, 140), (150, 150, 255), (40, 40, 60), (120, 200, 90),
         (90, 60, 160), (240, 120, 30)]


def classi(img, regole):
    """Mappa delle classi: 0 = fondo, 1..n = regole nell'ordine dato, n+1 = altro."""
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255
    h, w, _ = a.shape
    chiaro = a.min(axis=2) > 0.955
    fondo = np.zeros((h, w), bool)
    coda = deque([(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)])
    while coda:
        y, x = coda.popleft()
        if 0 <= y < h and 0 <= x < w and chiaro[y, x] and not fondo[y, x]:
            fondo[y, x] = True
            coda.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    mx, mn = a.max(axis=2), a.min(axis=2)
    val, sat = mx, np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    tinta = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    c = np.full((h, w), len(regole) + 1, np.int8)
    for i, reg in enumerate(regole, 1):
        m = np.ones((h, w), bool)
        if "h" in reg:
            h0, h1 = reg["h"]
            m &= ((tinta >= h0) & (tinta <= h1)) if h0 <= h1 else ((tinta >= h0) | (tinta <= h1))
        if "s" in reg:
            m &= (sat >= reg["s"][0]) & (sat <= reg["s"][1])
        if "v" in reg:
            m &= (val >= reg["v"][0]) & (val <= reg["v"][1])
        c[m] = i
    c[fondo] = 0
    return c


def estensione(maschera):
    out = []
    for riga in maschera:
        xs = np.flatnonzero(riga)
        out.append((int(xs[0]), int(xs[-1]) + 1) if len(xs) else None)
    return out


def misura(cartella):
    with open(os.path.join(cartella, "tavola.json"), encoding="utf-8") as f:
        tav = json.load(f)
    nomi = ["fondo"] + [r["nome"] for r in tav["classi"]] + ["altro"]
    dati, anteprime, salva = {}, [], {}
    for nome, v in tav["viste"].items():
        img = Image.open(os.path.join(cartella, v["file"])).convert("RGB")
        if v.get("riquadro"):
            img = img.crop(tuple(v["riquadro"]))
        c = classi(img, tav["classi"])
        pieno = c != 0
        righe = np.flatnonzero(pieno.any(axis=1))
        cima, suole = int(righe[0]), int(righe[-1]) + 1
        m_px = tav["altezza_m"] / (suole - cima)
        cols = np.flatnonzero(pieno.any(axis=0))
        asse = (cols[0] + cols[-1] + 1) / 2
        if v.get("asse"):
            m = c == nomi.index(v["asse"]["classe"])
            if "z" in v["asse"]:
                z0, z1 = v["asse"]["z"]
                m = m[int(suole - z1 / m_px):int(suole - z0 / m_px)]
            xs = np.flatnonzero(m.any(axis=0))
            asse = (xs[0] + xs[-1] + 1) / 2
        salva[f"classi_{nome}"] = c
        salva[f"rgb_{nome}"] = np.asarray(img)
        dati[nome] = {"m_px": m_px, "cima": cima, "suole": suole, "asse": float(asse), "larghezza": img.width,
                      "altezza": img.height, "x0": int(cols[0]), "x1": int(cols[-1]) + 1,
                      "camera": v.get("camera", nome), "confronta": v.get("confronta", True),
                      "classi": {n: estensione(c == i) for i, n in enumerate(nomi) if i}, "pieno": estensione(pieno)}
        tavolozza = np.array([(255, 255, 255)] + [TINTE[i % len(TINTE)] for i in range(len(tav["classi"]))] + [(255, 0, 255)],
                             np.uint8)
        anteprime.append(Image.fromarray(tavolozza[c]))
    prima = next(iter(tav["viste"]))
    medie = {n: [float(x) for x in salva[f"rgb_{prima}"][salva[f"classi_{prima}"] == i].mean(axis=0) / 255]
             for i, n in enumerate(nomi) if (salva[f"classi_{prima}"] == i).any()}
    with open(os.path.join(cartella, "misure.json"), "w") as f:
        json.dump({"classi": nomi, "medie": medie, "viste": dati}, f)
    np.savez_compressed(os.path.join(cartella, "misure.npz"), **salva)
    foglio = Image.new("RGB", (sum(a.width for a in anteprime), max(a.height for a in anteprime)), "white")
    x = 0
    for a in anteprime:
        foglio.paste(a, (x, 0))
        x += a.width
    foglio.save(os.path.join(cartella, "misure_classi.png"))
    for n, v in dati.items():
        print(n, {k: round(v[k], 5) if isinstance(v[k], float) else v[k] for k in ("m_px", "cima", "suole", "asse", "x0", "x1")})


if __name__ == "__main__":
    misura(os.path.abspath(sys.argv[1]))
