"""ESEMPIO: ritocco suo del robot, eseguito dentro dipingi.py dopo il colore (stesse variabili): righe della visiera, occhi accesi e alone."""
VETRO, OCCHI = classe("Visiera"), classe("Occhi")
# ---------- visiera e occhi
Z = pos[:, 2]; riga = .5 + .5 * np.cos(2 * np.pi * Z / .0031); v = cl == VETRO; C[v] *= (.72 + .55 * riga[v])[:, None]
co = [pos[(cl == OCCHI) & (ob == nomi.index(n))].mean(0) for n in ("occhio_L", "occhio_R")]; do = np.min([np.linalg.norm((pos - c) * [1, .3, 1], axis=1) for c in co], 0)
oc = cl == OCCHI; blu = lin(np.array([88, 190, 255.])); E[oc] = (blu * (.42 + .58 * riga[oc])[:, None]); E[v] += (lin(np.array([40, 110, 255.]))[None] * (.5 * np.exp(-np.clip(do[v] - .0145, 0, 1) / .0045))[:, None])
C[oc] *= .5
