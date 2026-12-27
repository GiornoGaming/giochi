"""Pittore della texture sulle UV, dai dati di asset.json. Nessuna proiezione e nessuna luce dipinta: ogni texel conosce il suo punto sul modello.
uv run --no-project --with numpy --with scipy --with pillow python <RADICE>/_tools/forme_dure/dipingi.py <cartella dell'asset> [--bozza]
--bozza: 1024 pixel in texture/bozza/, per provare i colori in pochi secondi (graffi sottili e scritte piccole si giudicano solo sulla piena).
Esce in texture/: T_<nome>_BC, _ORM (occlusione, roughness, metallo), _E (emissione) e, se ci sono classi "trasparente", _V (colore con opacita' nel canale alfa). Ritocchi propri dell'asset in texture_extra.py, facoltativo."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
QUI = sys.argv[1].rstrip("/\\") + "/"; A = json.load(open(QUI + "asset.json", encoding="utf-8")); U = QUI + "texture/"; BOZZA = "--bozza" in sys.argv[2:]; RES = min(1024, A.get("risoluzione", 2048)) if BOZZA else A.get("risoluzione", 2048); USC = U + "bozza/" if BOZZA else U; os.makedirs(USC, exist_ok=True); M = np.load(U + "mesh.npz"); rng = np.random.default_rng(A.get("seme", 20))
nomi = [str(x) for x in M["nomi"]]; P3, UV, NO, OB, CL, US = (M[k] for k in ("pos", "uv", "nor", "ob", "cl", "us"))
CLASSI = A["classi"]; classe = lambda n: [c["nome"] for c in CLASSI].index(n); voce = lambda k, altro=None: np.array([c.get(k, altro) for c in CLASSI]); TIPO = [c["tipo"] for c in CLASSI]
# ---------- da triangoli a texel
doppi = {}; idt = np.full((RES, RES), -1, np.int32); bar = np.zeros((RES, RES, 3), np.float32); px = UV * [RES, -RES] + [0, RES]
for t, q in enumerate(px):
    x0, y0 = np.maximum(np.floor(q.min(0) - 1).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0) + 1).astype(int), RES)
    d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
    if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
    X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
    b = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d; c = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
    w = np.stack([1 - b - c, b, c], -1); ok = (w >= -1e-4).all(-1); g = idt[y0:y1, x0:x1]; dd = (w > .03).all(-1) & (g >= 0) & (bar[y0:y1, x0:x1] > .03).all(-1)
    if dd.any(): doppi.setdefault(nomi[OB[t]], []).append((int(dd.sum()), P3[t].mean(0).round(3).tolist()))
    idt[y0:y1, x0:x1][ok] = t; bar[y0:y1, x0:x1][ok] = w[ok]
val = idt >= 0; T = idt[val]; W = bar[val][..., None]; pos = (P3[T] * W).sum(1); nor = (NO[T] * W).sum(1); nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-9
ob, cl = OB[T], CL[T]; vernice, metallo, vetro, luce, traspa = (np.array([t == k for t in TIPO])[cl] for k in ("vernice", "metallo", "vetro", "luce", "trasparente"))
ao = Image.open(U + "ao.png").convert("L"); ao = np.asarray(ao if ao.width == RES else ao.resize((RES, RES), Image.BOX), np.float32)[val] / 255; ao[traspa] = 1; N = len(T)
# ---------- rumore nello spazio: continuo anche attraverso i tagli UV
def rum(p, f, seme):
    q = p * f + seme * 17.3; i = np.floor(q).astype(np.int64); u = q - i; u = u * u * (3 - 2 * u); out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[:, 0] + dx) * 374761393 + (i[:, 1] + dy) * 668265263 + (i[:, 2] + dz) * 2147483647 + seme * 144665) & 0xffffffff
                h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 16)) & 0xffff) / 65535
                out = out + h * (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
    return out.astype(np.float32)
def fbm(p, f, seme, n=4): return sum(rum(p, f * 2 ** k, seme + k) * .5 ** k for k in range(n)) / sum(.5 ** k for k in range(n))
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# scostamento per pezzo: due pezzi speculari non hanno la stessa usura
off = rng.uniform(-9, 9, (len(nomi), 3)); pr = pos + off[ob]
largo, medio, fine = fbm(pr, 9, 1), fbm(pr, 45, 11), fbm(pr, 260, 21, 3)
# ---------- distanza dallo spigolo consumato piu' vicino, pezzo per pezzo
dist = np.full(N, 1., np.float32); tri = P3[US == 1]; tob = OB[US == 1]
for k in range(len(nomi)):
    m = ob == k; t = tri[tob == k]
    if not len(t) or not m.any(): continue
    ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; n = np.clip((ar / 4e-7).astype(int), 6, 4000)
    if A.get("bordi_fitti"): n = np.maximum(n, np.clip(np.linalg.norm(t - np.roll(t, 1, 1), axis=2).max(1) / 1.2e-4, 6, 4000).astype(int))      # attrezzi da tenere in mano: senza, un bordo lungo e sottile esce a trattini
    i = np.repeat(np.arange(len(t)), n)
    a, b = rng.random((2, len(i), 1)); s = a + b > 1; a[s], b[s] = 1 - a[s], 1 - b[s]; c = t[i, 0] + (t[i, 1] - t[i, 0]) * a + (t[i, 2] - t[i, 0]) * b
    dist[m] = cKDTree(c).query(pos[m], workers=-1)[0]
QU = voce("usura", 0)[cl]      # quanto si consuma ogni colore
lar = voce("usura_base", -.0002)[cl] + .0017 * sm(.28, .55, medio) + .0062 * sm(.60, .76, medio) * sm(.50, .66, largo) + .0013 * (fine - .5)
usura = sm(-.0003, .0003, lar - dist) * (QU > 0)
# ---------- graffi e scalfitture: tratti veri posati sulla superficie
tree = cKDTree(pos); graffio = np.zeros(N, np.float32); chiaro = np.zeros(N, np.float32); vern = np.flatnonzero(vernice & (ao > .75))
def tratto(c, d, L, w, dst, forza=1., k=None):
    i = np.array(tree.query_ball_point(c, L / 2 + w * 2)); n0 = nor[k]
    if not len(i): return
    i = i[(ob[i] == ob[k]) & (nor[i] @ n0 > .6)]; r = pos[i] - c; t = r @ d; e = r - t[:, None] * d; e = e - (e @ n0)[:, None] * n0 * .9
    pr_ = w * (1 - .8 * np.abs(2 * t / L) ** 2) * (.45 + 1.1 * fine[i]); v = sm(-.00022, .00022, pr_ - np.linalg.norm(e, axis=1)) * (np.abs(t) < L / 2) * forza; dst[i] = np.maximum(dst[i], v)
def tang(k, a0=None):
    n = nor[k]; u = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u); a = rng.uniform(0, 2 * np.pi) if a0 is None else a0; return u * np.cos(a) + v * np.sin(a), a
for _ in range(A.get("graffi", 64)):      # gruppi di tratti quasi paralleli, scuri
    k = rng.choice(vern); _, a = tang(k); L = rng.uniform(.007, .024)
    for j in range(rng.integers(1, 5)):
        d, _ = tang(k, a + rng.normal(0, .12)); c = pos[k] + np.cross(nor[k], d) * rng.normal(0, .0032) + d * rng.normal(0, L * .3); tratto(c, d, L * rng.uniform(.4, 1), rng.uniform(.00035, .0007), graffio if rng.random() < .62 else chiaro, 1, k)
for _ in range(A.get("scheggiature", 34)):      # schizzi di scheggiature
    k = rng.choice(vern); r = rng.uniform(.004, .012)
    for j in range(rng.integers(5, 20)):
        d, _ = tang(k); c = pos[k] + d * abs(rng.normal(0, r)); tratto(c, tang(k)[0], rng.uniform(.0014, .004), rng.uniform(.0005, .0011), graffio if rng.random() < .55 else chiaro, 1, k)
# ---------- sporco: si ferma nelle fessure, scende a gocce, sale dai piedi
col_ = fbm(pr * [1, 1, .12], 70, 31, 3); fess = sm(.30, .95, 1 - ao) * (.45 + .75 * medio); buio = sm(.62, .93, 1 - ao)
basso = sm(.16 * A["altezza_m"] / 1.2, 0, pos[:, 2]) * (.15 + .5 * sm(.4, .7, medio)); cola = sm(.56, .74, col_) * sm(.48, .62, largo) * .22 * (np.abs(nor[:, 2]) < .6)
bordo = sm(.011, .001, dist) * .16 * sm(.35, .6, largo); sporco = np.clip(fess * .62 + basso * .4 + cola + bordo, 0, .8)
# ---------- colore
BASE = voce("colore").astype(np.float32)
lin = lambda c: np.where(c / 255 <= .04045, c / 255 / 12.92, ((c / 255 + .055) / 1.055) ** 2.4); srgb = lambda c: 255 * np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
mix = lambda a, b, t: a * (1 - t[:, None]) + b * t[:, None]
C = lin(BASE)[cl]; C = C * (1 + (.17 * (largo - .5) + .10 * (medio - .5) + .05 * (fine - .5)) * np.where(vetro | luce | traspa, 0, 1))[:, None]
sole = sm(.5, .72, largo) * vernice * .10; C = C * (1 + sole * 1.3)[:, None]      # vernice scolorita
tono = fbm(pr, 120, 41, 3); met = lin(np.array([164, 156, 148.]))[None] * (.78 + .44 * tono)[:, None]
C = mix(C, met, usura); orlo = sm(.0012, 0, np.abs(dist - lar)) * (lar > .0004) * (QU > 0) * (1 - usura) * .22; C = C * (1 - orlo)[:, None]
C = mix(C, lin(np.array([70, 66, 62.])), graffio * .88 * vernice); C = mix(C, lin(np.array([168, 161, 152.])), chiaro * .85 * vernice)
acc = metallo; spaz = fbm(pr * [1, 1, 7], 60, 51, 3); C[acc] *= (.80 + .42 * spaz[acc])[:, None]; C = mix(C, lin(np.array([92, 78, 66.])), acc * sm(.58, .74, medio) * .4)
C = mix(C, lin(np.array([84, 68, 50.])), sporco * voce("sporco", .7)[cl]); C = mix(C, lin(np.array([40, 34, 30.])), buio * .8 * (vernice | metallo))
OP = np.maximum(voce("opacita", .25)[cl], sporco * voce("sporco", .7)[cl]).astype(np.float32)      # opacita' delle classi "trasparente": lo sporco copre; texture_extra.py puo' cambiarla
# ---------- luci: di base tutta la classe si accende; texture_extra.py puo' rifare da se'
E = np.zeros((N, 3), np.float32); Z = pos[:, 2]
if os.path.exists(QUI + "texture_extra.py"): exec(compile(open(QUI + "texture_extra.py", encoding="utf-8").read(), "texture_extra.py", "exec"))
else: E[luce] = lin(BASE)[cl][luce]; C[luce] *= .5
# ---------- roughness e metallo
R = voce("roughness", .34)[cl] + .14 * (medio - .5) + .08 * (fine - .5); nudo = np.maximum(usura, chiaro * vernice); R = R * (1 - nudo) + (.46 + .2 * (tono - .5)) * nudo; R = np.clip(R + sporco * .5 + graffio * .2, .08, .95)
Me = np.maximum(acc * 1., nudo * .35) * (1 - sporco * .8)
# ---------- immagini, con bordo allargato oltre le isole
ix = distance_transform_edt(~val, return_indices=True)[1]
def salva(v, nome): a = np.zeros((RES, RES, 3), np.float32); a[val] = v; Image.fromarray(np.clip(a[ix[0], ix[1]] + .5, 0, 255).astype(np.uint8)).save(USC + nome)
bc = srgb(C); fuori = float(((bc < 30) | (bc > 243)).any(1).mean()); salva(np.clip(bc, 30, 243), f"T_{A['nome']}_BC.png"); salva(np.stack([ao, R, Me], 1) * 255, f"T_{A['nome']}_ORM.png"); salva(srgb(E), f"T_{A['nome']}_E.png")
if traspa.any(): a = np.zeros((RES, RES, 4), np.float32); a[val] = np.c_[np.clip(bc, 30, 243), np.clip(OP, 0, 1) * 255]; Image.fromarray(np.clip(a[ix[0], ix[1]] + .5, 0, 255).astype(np.uint8), "RGBA").save(USC + f"T_{A['nome']}_V.png")
print('texel sovrapposti:', {k: (sum(n for n, _ in v), v[len(v) // 2][1]) for k, v in doppi.items()})
pa = vernice; print(f"texel {N/RES**2:.1%}  usura sulla vernice {usura[pa].mean():.1%}  graffi {np.maximum(graffio, chiaro)[pa].mean():.2%}  sporco medio {sporco[pa].mean():.2f}  fuori 30-243 prima del taglio {fuori:.1%}")
