"""
Controllo fisso di un pezzo modellato da script, nel Blender aperto (via MCP), dopo ogni pezzo e prima di mostrarlo.
Skill: `.claude/skills/blender-script`. Lezioni: `_docs/lezioni/blender_script.md`.

Uso nel Blender aperto:
    p = r"<RADICE>/_tools/blender/controllo_pezzo.py"; ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns)
    esito = ns["controlla"]("stivale_L", contesto=["pantaloni", "cappotto"], uscita=r"<cartella>",
                            tavola={"fronte": r"<vista_fronte.png>", "lato": r"<vista_lato.png>",
                                    "altezza_m": 1.72, "piedi_px": 1844, "centro_px": 1024, "altezza_px": 1640})
    result = esito["sintesi"]

Cosa fa:
1. Numeri sul pezzo (modificatori applicati, coordinate mondo): i conteggi di `_tools/controlli/mesh.py`
   (quad, n-gon, bordi, doppie, normali...) piu' quelli che mesh.py non fa:
   pezzi staccati, compenetrazioni con i pezzi di contesto (quelli in `infilati`, come i pantaloni dentro
   gli stivali, contano solo come avviso) e con se stesso, ventagli (vertici con piu' di
   8 spigoli), facce stirate (lato lungo / lato corto > 8), spigoli oltre 15 cm, bocche aperte (anelli di bordo).
2. Viste: 8 direzioni x 3 altezze (sotto, mezzo, sopra) in grigio unico, solo pezzo + contesto, inquadrate sul
   pezzo (inquadra="pezzo") o su tutto il modello (inquadra="tutto", per il controllo d'insieme); poi fino a
   6 primi piani automatici sui difetti trovati (compenetrazioni, bocche, ventagli), senza il contesto davanti.
3. Con `tavola`: fronte e lato ortografici sovrapposti alla tavola alla stessa scala, per vedere verso e
   posizione (una mano girata, una lente dentro il sopracciglio). Non e' una misura di somiglianza.
4. Scrive in `uscita`: `<pezzo>_controllo.json`, `<pezzo>_8x3.png`, `<pezzo>_primi_piani.png`,
   `<pezzo>_tavola.png`. Il foglio va guardato prima di mostrare il pezzo all'utente.

Esito: "rosso" se c'e' un difetto di livello blocco. Le soglie nuove nascono come avviso (CANCELLI.md).
"""
import json
import math
import os

import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def percorsi_relativi(dato, da):
    """Percorsi assoluti -> relativi al gioco, prima di scrivere un esito (_tools/percorsi.py, cercato risalendo da 'da')."""
    partenze = [os.path.dirname(os.path.abspath(__file__))] if "__file__" in globals() else []
    for c in partenze + [os.path.abspath(da)]:
        while c != os.path.dirname(c):
            strumenti = c if os.path.basename(c) == "_tools" else os.path.join(c, "_tools")
            if os.path.isfile(os.path.join(strumenti, "percorsi.py")):
                import sys as _sys
                if strumenti not in _sys.path:
                    _sys.path.insert(0, strumenti)
                import percorsi
                return percorsi.ripulisci(dato)
            c = os.path.dirname(c)
    return dato

VERSIONE = 1
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if "__file__" in globals() \
    else tempfile.gettempdir()  # senza __file__ (exec senza ns["__file__"]) le uscite di riserva vanno nella cartella temporanea

# Soglie e livelli (blocco: rosso; avviso: si legge). Nuove soglie nascono come avviso.
VALENZA_VENTAGLIO = 8         # spigoli su un vertice oltre i quali e' un ventaglio
RAPPORTO_STIRATA = 8.0        # lato lungo / lato corto di una faccia
SPIGOLO_MAX_M = 0.15          # lezione: nessuno spigolo oltre 15 cm sui vestiti
LIVELLI = {
    "facce_oltre_quattro_lati": "blocco",
    "spigoli_oltre_due_facce": "blocco",
    "vertici_sciolti": "blocco",
    "spigoli_sciolti": "blocco",
    "facce_doppie": "blocco",
    "facce_area_zero": "blocco",
    "compenetrazioni_contesto": "blocco",
    "compenetrazioni_proprie": "avviso",
    "infilati": "avviso",
    "pezzi_staccati": "avviso",
    "quota_quad": "avviso",
    "ventagli": "avviso",
    "facce_stirate": "avviso",
    "spigoli_lunghi": "avviso",
    "bocche_aperte": "avviso",
    "normali_incoerenti": "avviso",
}
QUOTA_QUAD_MINIMA = 0.95
RISOLUZIONE = 384
PRIMI_PIANI = 6


# ---------------------------------------------------------------- misure

def _bm_mondo(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    bm.from_object(ob, dg)
    bm.transform(ob.matrix_world)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    bm.normal_update()
    return bm


def _componenti(bm):
    visto, gruppi = set(), []
    for v0 in bm.verts:
        if v0.index in visto:
            continue
        pila, g = [v0], []
        visto.add(v0.index)
        while pila:
            v = pila.pop(); g.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in visto:
                    visto.add(w.index); pila.append(w)
        gruppi.append(g)
    return gruppi


def _anelli_di_bordo(bm):
    bordo = {e for e in bm.edges if len(e.link_faces) == 1}
    anelli = []
    while bordo:
        e0 = bordo.pop(); anello = [e0]; v = e0.verts[1]
        while True:
            seg = next((e for e in v.link_edges if e in bordo), None)
            if seg is None:
                break
            bordo.discard(seg); anello.append(seg); v = seg.other_vert(v)
        punti = [e.verts[0].co.copy() for e in anello]
        c = sum(punti, Vector()) / len(punti)
        r = max((p - c).length for p in punti)
        anelli.append({"centro": c, "raggio": r, "spigoli": len(anello)})
    return anelli


def _incroci(bm_a, bm_b=None):
    """Coppie di facce che si attraversano. Con bm_b None: il pezzo con se stesso, scartando facce vicine."""
    ta = BVHTree.FromBMesh(bm_a)
    if bm_b is None:
        coppie = ta.overlap(ta)
        vicine = lambda i, j: bool(set(bm_a.faces[i].verts) & set(bm_a.faces[j].verts))
        coppie = [(i, j) for i, j in coppie if i < j and not vicine(i, j)]
    else:
        coppie = ta.overlap(BVHTree.FromBMesh(bm_b))
    return [bm_a.faces[i].calc_center_median() for i, _ in coppie]


def _raggruppa(punti, passo=0.03):
    """Raggruppa punti vicini: un difetto = un gruppo (centro, quanti)."""
    gruppi = []
    for p in punti:
        for g in gruppi:
            if (g["somma"] / g["n"] - p).length < passo:
                g["somma"] += p; g["n"] += 1
                break
        else:
            gruppi.append({"somma": p.copy(), "n": 1})
    return sorted(([g["somma"] / g["n"], g["n"]] for g in gruppi), key=lambda q: -q[1])


def misura(nome, contesto=(), infilati=()):
    ob = bpy.data.objects[nome]
    bm = _bm_mondo(ob)
    n = len(bm.faces)
    quad = sum(len(f.verts) == 4 for f in bm.faces)
    viste, doppie = set(), 0
    for f in bm.faces:
        k = frozenset(tuple(round(c * 1e5) for c in v.co) for v in f.verts)
        doppie += k in viste; viste.add(k)
    ventagli = [v.co.copy() for v in bm.verts if len(v.link_edges) > VALENZA_VENTAGLIO]
    stirate = []
    for f in bm.faces:
        lati = [e.calc_length() for e in f.edges]
        if min(lati) > 0 and max(lati) / min(lati) > RAPPORTO_STIRATA:
            stirate.append(f.calc_center_median())
    lunghi = [((e.verts[0].co + e.verts[1].co) / 2) for e in bm.edges if e.calc_length() > SPIGOLO_MAX_M]
    comp = _componenti(bm)
    grande = max(len(g) for g in comp) if comp else 0
    staccati = [sum((v.co for v in g), Vector()) / len(g) for g in comp if len(g) < grande]
    anelli = _anelli_di_bordo(bm)
    proprie = _incroci(bm)
    contro = {}
    for c in contesto:
        if c in bpy.data.objects and bpy.data.objects[c].type == "MESH":
            bc = _bm_mondo(bpy.data.objects[c])
            contro[c] = _incroci(bm, bc)
            bc.free()
    xs = [v.co for v in bm.verts]
    lo = Vector((min(p.x for p in xs), min(p.y for p in xs), min(p.z for p in xs)))
    hi = Vector((max(p.x for p in xs), max(p.y for p in xs), max(p.z for p in xs)))
    dati = {
        "pezzo": nome, "facce": n, "triangoli": sum(len(f.verts) - 2 for f in bm.faces),
        "quota_quad": round(quad / n, 4) if n else 0.0,
        "facce_oltre_quattro_lati": sum(len(f.verts) > 4 for f in bm.faces),
        "spigoli_oltre_due_facce": sum(len(e.link_faces) > 2 for e in bm.edges),
        "spigoli_sciolti": sum(not e.link_faces for e in bm.edges),
        "vertici_sciolti": sum(not v.link_faces for v in bm.verts),
        "facce_doppie": doppie,
        "facce_area_zero": sum(f.calc_area() < 1e-10 for f in bm.faces),
        "normali_incoerenti": sum(len(e.link_faces) == 2 and not e.is_contiguous for e in bm.edges),
        "pezzi_staccati": len(staccati),
        "ventagli": len(ventagli), "facce_stirate": len(stirate), "spigoli_lunghi": len(lunghi),
        "bocche_aperte": len(anelli),
        "compenetrazioni_proprie": len(proprie),
        "compenetrazioni_contesto": sum(len(v) for k, v in contro.items() if k not in infilati),
        "infilati": sum(len(v) for k, v in contro.items() if k in infilati),
        "compenetrazioni_per_pezzo": {k: len(v) for k, v in contro.items()},
        "ingombro_min_m": [round(c, 4) for c in lo], "ingombro_max_m": [round(c, 4) for c in hi],
    }
    # punti da guardare da vicino, dal piu' grave
    difetti = []
    for k, v in contro.items():
        cosa = ("infilato in " if k in infilati else "compenetra ") + k
        difetti += [(cosa, p, q) for p, q in _raggruppa(v)]
    difetti += [("si attraversa", p, q) for p, q in _raggruppa(proprie)]
    difetti += [("bocca aperta r=%.0f mm" % (a["raggio"] * 1000), a["centro"], a["spigoli"])
                for a in sorted(anelli, key=lambda a: -a["raggio"])]
    difetti += [("ventaglio", p, q) for p, q in _raggruppa(ventagli)]
    difetti += [("pezzo staccato", p, 1) for p in staccati]
    difetti.sort(key=lambda d: d[0].startswith("infilato"))   # gli infilati voluti vanno in fondo
    bm.free()
    return dati, difetti, (lo, hi)


def giudica(d):
    controlli = []
    for k, liv in LIVELLI.items():
        v = d[k]
        passa = v >= QUOTA_QUAD_MINIMA if k == "quota_quad" else v == 0
        controlli.append({"nome": k, "valore": v, "livello": liv, "passa": bool(passa)})
    rosso = [c["nome"] for c in controlli if not c["passa"] and c["livello"] == "blocco"]
    avvisi = [c["nome"] for c in controlli if not c["passa"] and c["livello"] == "avviso"]
    return controlli, ("rosso" if rosso else "verde"), rosso, avvisi


# ---------------------------------------------------------------- viste

class _Scena:
    """Grigio unico, solo i pezzi richiesti, camera di servizio; ripristina tutto all'uscita."""

    def __init__(self, visibili):
        self.visibili = set(visibili)

    def __enter__(self):
        sc = bpy.context.scene; self.sc = sc
        sh = sc.display.shading
        self.prima = dict(engine=sc.render.engine, rx=sc.render.resolution_x, ry=sc.render.resolution_y,
                          cam=sc.camera, path=sc.render.filepath, light=sh.light, color=sh.color_type,
                          single=tuple(sh.single_color), cavity=sh.show_cavity, cull=sh.show_backface_culling,
                          film=sc.render.film_transparent, world=sc.world)
        mondo = bpy.data.worlds.get("_mondo_controllo") or bpy.data.worlds.new("_mondo_controllo")
        mondo.color = (0.75, 0.75, 0.75); sc.world = mondo          # sfondo grigio fisso, anche nei file nuovi
        self.nascosti = {o.name: o.hide_render for o in sc.objects}
        for o in sc.objects:
            o.hide_render = o.name not in self.visibili
        sc.render.engine = "BLENDER_WORKBENCH"
        sh.light = "STUDIO"; sh.color_type = "SINGLE"; sh.single_color = (0.8, 0.8, 0.8)
        sh.show_cavity = False; sh.show_backface_culling = False
        sc.render.resolution_x = sc.render.resolution_y = RISOLUZIONE
        sc.render.film_transparent = False
        cd = bpy.data.cameras.new("_cam_controllo"); self.cam = bpy.data.objects.new("_cam_controllo", cd)
        sc.collection.objects.link(self.cam); sc.camera = self.cam
        return self

    def mostra(self, nomi):
        for o in self.sc.objects:
            if o is not self.cam:
                o.hide_render = o.name not in nomi

    def scatta(self, percorso, loc, mira, lente=50.0, orto=None):
        c = self.cam
        if orto:
            c.data.type = "ORTHO"; c.data.ortho_scale = orto
        else:
            c.data.type = "PERSP"; c.data.lens = lente
        c.data.clip_start = 0.005; c.data.clip_end = 100
        c.location = loc
        c.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        self.sc.render.filepath = percorso
        bpy.ops.render.render(write_still=True)

    def __exit__(self, *a):
        sc, p = self.sc, self.prima
        bpy.data.objects.remove(self.cam); bpy.data.cameras.remove(bpy.data.cameras["_cam_controllo"])
        for n, h in self.nascosti.items():
            if n in bpy.data.objects:
                bpy.data.objects[n].hide_render = h
        sh = sc.display.shading
        sc.render.engine = p["engine"]; sc.render.resolution_x = p["rx"]; sc.render.resolution_y = p["ry"]
        sc.camera = p["cam"]; sc.render.filepath = p["path"]; sh.light = p["light"]; sh.color_type = p["color"]
        sh.single_color = p["single"]; sh.show_cavity = p["cavity"]; sh.show_backface_culling = p["cull"]
        sc.render.film_transparent = p["film"]; sc.world = p["world"]


def _leggi(percorso):
    im = bpy.data.images.load(percorso, check_existing=False)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(im)
    return a


def _scrivi(a, percorso):
    h, w = a.shape[:2]
    im = bpy.data.images.new("_foglio", w, h, alpha=True)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = percorso; im.file_format = "PNG"; im.save()
    bpy.data.images.remove(im)


def _griglia(file, colonne):
    tasselli = [_leggi(f) for f in file]
    h, w = tasselli[0].shape[:2]
    righe = math.ceil(len(tasselli) / colonne)
    out = np.ones((righe * h, colonne * w, 4), np.float32)
    for i, t in enumerate(tasselli):
        r, c = divmod(i, colonne)
        out[(righe - 1 - r) * h:(righe - r) * h, c * w:(c + 1) * w] = t   # pixel di Blender dal basso
    return out


def _distanza(lo, hi, lente=50.0, margine=1.25):
    lato = max((hi - lo).length, 0.05)
    return lato * margine / (2 * math.tan(math.atan(18 / lente)))


def _ingombro(nomi):
    pts = [o.matrix_world @ Vector(c) for n in nomi if n in bpy.data.objects
           for o in [bpy.data.objects[n]] for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def viste(nome, contesto, difetti, ingombro, uscita, tavola=None, inquadra="pezzo"):
    lo, hi = ingombro if inquadra == "pezzo" else _ingombro([nome] + list(contesto))
    c = (lo + hi) / 2
    d = _distanza(lo, hi)
    tmp = os.path.join(uscita, "_viste_" + nome); os.makedirs(tmp, exist_ok=True)
    fogli = {}
    with _Scena([nome] + list(contesto)) as s:
        file = []
        for h, alt in enumerate((-0.6, 0.15, 0.8)):           # da sotto, a meta', da sopra
            for k in range(8):
                a = math.radians(-90 + 45 * k)                  # k=0: di fronte (il personaggio guarda -Y)
                dirz = Vector((math.cos(a), math.sin(a), alt)).normalized()
                f = os.path.join(tmp, f"h{h}_d{k}.png"); s.scatta(f, c + dirz * d, c); file.append(f)
        fogli["8x3"] = os.path.join(uscita, f"{nome}_8x3.png"); _scrivi(_griglia(file, 8), fogli["8x3"])
        # primi piani: il pezzo e il pezzo di contesto coinvolto, camera dal lato esterno del difetto
        file = []
        for i, (cosa, p, _) in enumerate(difetti[:PRIMI_PIANI]):
            altri = [k for k in contesto if k in cosa]
            s.mostra([nome] + altri)
            fuori = (p - c); fuori.z *= 0.3
            fuori = fuori.normalized() if fuori.length > 1e-4 else Vector((0, -1, 0))
            dist = min(0.6, max(0.2, 0.35 * (hi - lo).length))   # un primo piano mostra anche il dintorno
            f = os.path.join(tmp, f"pp{i}.png"); s.scatta(f, p + fuori * dist, p, lente=40); file.append(f)
        if file:
            fogli["primi_piani"] = os.path.join(uscita, f"{nome}_primi_piani.png")
            _scrivi(_griglia(file, 3), fogli["primi_piani"])
        if tavola:
            s.mostra([nome] + list(contesto))
            fogli["tavola"] = os.path.join(uscita, f"{nome}_tavola.png")
            _scrivi(_sovrapponi(s, tavola, tmp), fogli["tavola"])
    return fogli


def _sovrapponi(s, t, tmp):
    """Fronte e lato ortografici della figura intera, alla scala della tavola, confrontati con la tavola:
    rosso = c'e' solo il modello, blu = c'e' solo la tavola, nero = contorno del modello."""
    S = t["altezza_m"] / t["altezza_px"]
    out = []
    # fronte: camera a -Y (destra dello schermo = +X); lato: camera a +X (destra = +Y), personaggio rivolto
    # verso la sinistra dell'immagine come nelle nostre tavole. Se la tavola lo guarda a destra: "lato_da": "-X".
    lx = 10 if t.get("lato_da", "+X") == "+X" else -10
    for vista, loc in (("fronte", (0, -10, 0)), ("lato", (lx, 0, 0))):
        if vista not in t:
            continue
        tav = _leggi(t[vista]); H, W = tav.shape[:2]
        lato_m = W * S
        cz = (t["piedi_px"] - H / 2) * S        # quota del centro dell'immagine
        cx = (W / 2 - t["centro_px"]) * S
        sc = s.sc; sc.render.resolution_x = sc.render.resolution_y = 768; sc.render.film_transparent = True
        mira = Vector((cx, 0, cz)) if vista == "fronte" else Vector((0, cx if lx > 0 else -cx, cz))
        f = os.path.join(tmp, f"tav_{vista}.png")
        s.scatta(f, mira + Vector(loc), mira, orto=lato_m)
        sc.render.resolution_x = sc.render.resolution_y = RISOLUZIONE; sc.render.film_transparent = False
        mod = _leggi(f)
        idx = (np.arange(768) * H / 768).astype(int)
        tav = tav[idx][:, (np.arange(768) * W / 768).astype(int)]
        # differenza, non velatura: una velatura piena copre gli scarti e fa sembrare tutto combaciante
        m = mod[..., 3] > 0.5
        tv = (tav[..., :3].min(2) < 0.84) | ((tav[..., :3].max(2) - tav[..., :3].min(2)) > 0.1)
        img = tav.copy(); img[..., :3] = img[..., :3] * 0.35 + 0.65          # tavola sbiadita
        img[m & ~tv] = (0.95, 0.1, 0.1, 1)                                   # solo modello: rosso
        img[tv & ~m] = (0.1, 0.35, 0.95, 1)                                  # solo tavola: blu
        bordo = m ^ np.roll(m, 1, 0) | m ^ np.roll(m, 1, 1)
        img[bordo] = (0, 0, 0, 1)                                            # contorno del modello
        out.append(img)
    return np.concatenate(out, axis=1) if out else np.ones((64, 64, 4), np.float32)


# ---------------------------------------------------------------- ingresso

def controlla(nome, contesto=(), uscita=None, tavola=None, senza_viste=False, infilati=(), inquadra="pezzo"):
    if uscita is None:
        uscita = os.path.join(os.path.dirname(bpy.data.filepath) or RADICE, "_controllo")
    os.makedirs(uscita, exist_ok=True)
    dati, difetti, ingombro = misura(nome, contesto, infilati)
    controlli, esito, rosso, avvisi = giudica(dati)
    fogli = {} if senza_viste else viste(nome, contesto, difetti, ingombro, uscita, tavola, inquadra)
    rapporto = {"versione": VERSIONE, "pezzo": nome, "contesto": list(contesto), "esito": esito,
                "rosso": rosso, "avvisi": avvisi, "misure": dati, "controlli": controlli,
                "da_guardare": [{"cosa": c, "dove_m": [round(x, 3) for x in p], "quanti": q}
                                for c, p, q in difetti[:20]],
                "fogli": fogli}
    with open(os.path.join(uscita, f"{nome}_controllo.json"), "w", encoding="utf-8") as f:
        json.dump(percorsi_relativi(rapporto, uscita), f, indent=1, ensure_ascii=False)
    rapporto["sintesi"] = {"esito": esito, "rosso": rosso, "avvisi": avvisi, "facce": dati["facce"],
                           "quota_quad": dati["quota_quad"], "da_guardare": rapporto["da_guardare"][:6],
                           "fogli": fogli}
    return rapporto
