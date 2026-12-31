"""Toglie le sfaccettature larghe di Pixal3D (facce piatte larghe circa 1/30 dell'oggetto) senza toccare rivetti, bordi e giunture.
uv run --no-project --with numpy --with scipy python liscia_facce.py densa.glb liscia.npz [raggio=0.016] [soglia=11] [limite=0.004] [segui=0.65]
raggio: ampiezza della lisciatura, in frazioni del lato piu' lungo. soglia: gradi oltre i quali un punto e' un dettaglio e resta fermo. limite: quanto si puo' muovere un punto, in frazioni del lato.
segui: un bordo riconosciuto si segue finche' supera questa parte della soglia.
Dettaglio = la normale si scosta da quella media dei dintorni: succede su un rivetto, non sullo spigolo ottuso fra due facce piatte."""
import sys, json, struct, time, numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
f, u = sys.argv[1:3]; K = dict(x.split("=") for x in sys.argv[3:]); RAG = float(K.get("raggio", .016)); SOG = float(K.get("soglia", 11)); SEG = float(K.get("segui", .65)); LIM = float(K.get("limite", .004)); t0 = time.time()
def leggi(f):
    b = open(f, "rb").read(); l = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + l]); q = 28 + l; V, T, n = [], [], 0
    def acc(i):
        a = j["accessors"][i]; w = j["bufferViews"][a["bufferView"]]; ty = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a["componentType"]]; c = {"VEC3": 3, "SCALAR": 1}[a["type"]]; assert w.get("byteStride", 0) in (0, c * ty().nbytes); return np.frombuffer(b, ty, a["count"] * c, q + w.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    for m in j["meshes"]:
        for p in m["primitives"]: v = acc(p["attributes"]["POSITION"]); V.append(v); T.append(acc(p["indices"]).reshape(-1, 3).astype(np.int64) + n); n += len(v)
    return np.concatenate(V).astype(np.float64), np.concatenate(T)
V, T = leggi(f); _, i, inv = np.unique(np.round(V * 1e6).astype(np.int64), axis=0, return_index=True, return_inverse=True); V = V[i]; T = inv.reshape(-1)[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
L = np.ptp(V, 0).max(); N = len(V); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); A = sp.csr_matrix((np.ones(len(e) * 2, np.float32), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (N, N)); A.data[:] = 1; W = sp.diags((1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)).astype(np.float32)) @ A
lato = np.sqrt((((V[e[:, 0]] - V[e[:, 1]]) ** 2).sum(1)).mean()); giri = lambda r: max(1, int(round((r * L) ** 2 / (lato ** 2 / 2))))
fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); nv = np.zeros((N, 3)); [np.add.at(nv, T[:, k], fn) for k in range(3)]; norma = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)
def diffondi(x, n):
    x = x.astype(np.float32)
    for _ in range(n): x = W @ x
    return x
fine = norma(diffondi(norma(nv), giri(.0012))); largo = norma(diffondi(fine, giri(.006))); ang = np.degrees(np.arccos(np.clip((fine * largo).sum(1), -1, 1)))
anelli = lambda r: max(1, int(round(r * L / lato)))
def allarga(m, k):
    for _ in range(k): m = (A @ m.astype(np.float32) > 0) | m
    return m
def isole(m):      # per ogni punto di m, quanti punti ha la sua macchia
    i = np.flatnonzero(m); k, q = connected_components(A[i][:, i], directed=False); r = np.zeros(N, np.int64); r[i] = np.bincount(q, minlength=k)[q]; return r
area = lambda r: int(np.pi * (r * L / lato) ** 2)
def maschera(m):      # via i puntini isolati (angoli fra tre facce piatte), dentro il centro dei dettagli chiusi (la punta di un rivetto ha la normale dei dintorni)
    m = m & (isole(m) > area(.005)); m = allarga(m, anelli(.002)); g = isole(~m); m = m | ((g > 0) & (g < area(.02))); return np.clip(1 - np.maximum(m, diffondi(m.astype(np.float32), giri(.002))), 0, 1)[:, None]
def segui(forte, debole):      # un bordo riconosciuto in un punto si tiene per tutta la sua lunghezza
    i = np.flatnonzero(debole); k, q = connected_components(A[i][:, i], directed=False); b = np.bincount(q, forte[i], minlength=k) > area(.004); r = np.zeros(N, bool); r[i] = b[q]; return r
det = segui(ang > SOG, ang > SOG * SEG); libero = maschera(det)
n = giri(RAG); print("LISCIA vertici", N, "triangoli", len(T), "lato", round(lato / L * 1000, 2), "per mille; giri", n, flush=True)
def passa(x):      # diffusione con i dettagli fermi
    x = x.astype(np.float32)
    for _ in range(n): x = x + libero * (W @ x - x)
    return x
c = V.mean(0); X = V - c; S = passa(X); mossi = np.linalg.norm(S - X, axis=1) > LIM * L      # si e' mosso troppo: era un pezzo sottile, non una faccia piatta
if mossi.any(): libero = maschera(det | mossi); S = passa(X)
S = S + passa(X - S) * libero; d = np.linalg.norm(S - X, axis=1) / L * 1000
np.savez(u, V=(S + c).astype(np.float32), T=T.astype(np.int32), D=(1 - libero[:, 0]).astype(np.float32)); print("LISCIA fatto", round(time.time() - t0), "s; spostamento per mille del lato: medio", round(float(d.mean()), 2), "95%", round(float(np.quantile(d, .95)), 2), "massimo", round(float(d.max()), 2), "; fermi", round(float((libero < .5).mean()) * 100), "%")
