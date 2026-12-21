"""Ricostruisce la camera del concept da 10-20 punti riconoscibili ("punti_concept" in asset.json: [x, avanti, y, px, py], i primi tre come in P()).
uv run --no-project --with scipy python <RADICE>/_tools/forme_dure/camera_concept.py <cartella dell'asset>     Scrive camera.json e stampa gli errori in pixel."""
import json, sys
import numpy as np
from scipy.optimize import least_squares
C = sys.argv[1]; A = json.load(open(C + "/asset.json", encoding="utf-8")); H = A["altezza_m"]; K = H / (A["px_terra"] - A["px_cima"]); M = A["px_immagine"] / 2
pt = A["punti_concept"]; X = np.array([[p[0], -p[1], A["px_terra"] - p[2]] for p in pt]) * K; U = np.array([p[3:5] for p in pt], float)
def pro(q):
    yaw, pit, d, tx, tz, f = q; n = np.array([np.sin(yaw) * np.cos(pit), -np.cos(yaw) * np.cos(pit), np.sin(pit)]); T = np.array([tx, 0, tz]); v = X - (T + n * d)
    r = np.array([np.cos(yaw), np.sin(yaw), 0]); u = np.cross(n, r); z = -(v @ n); return np.c_[M + f * (v @ r) / z, M - f * (v @ u) / z]
k = H / 1.2; m = M / 966
s = min((least_squares(lambda q: (pro(q) - U).ravel(), [y, .1, 4 * k, 0, .5 * H, 5600 * m], loss="soft_l1", f_scale=8 * m, x_scale=[.1, .1, k, .1 * k, .1 * k, 1000 * m]) for y in (.35, -.35, 0)), key=lambda s: s.cost)
e = np.abs(pro(s.x) - U).max(1); json.dump({"camera": [round(float(x), 5) for x in s.x]}, open(C + "/camera.json", "w"))
print("camera", [round(float(x), 4) for x in s.x]); print("errore px per punto", e.round().astype(int).tolist(), "mediana", round(float(np.median(e)), 1), "(un punto molto sopra gli altri e' letto male: si corregge o si toglie)")
