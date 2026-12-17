"""
Controllo di mesh per i cancelli (scheda 03, sezione E e Cancello d'uscita).
La regola 20 sui quad e' tolta dal 2026-12-17: la quota di quad si misura e si scrive, senza soglia.
Gira in Blender senza interfaccia su un file .blend o .fbx e scrive l'esito in JSON.

    blender -b --python _tools/controlli/mesh.py -- --file modello.blend --budget 600 --uscita esito.json
    opzioni: --oggetto Nome (ripetibile: solo quegli oggetti)   --origine base|centro|libera (default base)

Cosa misura, su ogni oggetto mesh (con i modificatori applicati, cioe' quello che verrebbe esportato):
  quota di quad, facce oltre quattro lati, spigoli con piu' di due facce, spigoli di bordo aperti, spigoli sciolti,
  vertici sciolti, facce doppie, facce ad area zero, normali incoerenti, triangoli contro il budget, scala, origine.
Non misura: pezzi volanti, compenetrazioni, misure contro la tavola (vedi scheda 03).

Livelli (CANCELLI.md: una soglia nuova nasce come avviso): "blocco" fa uscire rosso, "avviso" resta verde e si legge.
Codice di uscita: 0 verde (anche con avvisi), 1 rosso, 2 errore di esecuzione.
Gli oggetti di collisione (nome che inizia per UCX_, UBX_, USP_, UCP_) non si contano.
"""
import argparse
import datetime
import json
import os
import sys
import traceback

import bmesh
import bpy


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

# Soglie e livelli. Per trasformare un avviso in blocco si cambia qui, e si scrive in CANCELLI.md.
QUOTA_QUAD_MINIMA = 0.0       # nessuna soglia dal 2026-12-17 (regola 20 tolta): il numero resta nell'esito
TOLLERANZA_SCALA = 0.001      # scala dell'oggetto: 1 +- questo valore
TOLLERANZA_ORIGINE_M = 0.005  # 5 mm: lascia passare le imperfezioni della regola 19
DIMENSIONE_MIN_M = 0.01       # sotto 1 cm o sopra 100 m la scala e' quasi certamente sbagliata
DIMENSIONE_MAX_M = 100.0
AREA_ZERO_M2 = 1e-10
PASSO_DOPPIE_M = 1e-5         # due facce sono doppie se hanno gli stessi vertici entro 0,01 mm

LIVELLI = {
    "quota_quad": "avviso",
    "facce_oltre_quattro_lati": "blocco",
    "spigoli_oltre_due_facce": "blocco",
    "spigoli_di_bordo": "avviso",       # i gusci a strato singolo e i piani sono ammessi dal metodo
    "spigoli_sciolti": "blocco",
    "vertici_sciolti": "blocco",
    "facce_doppie": "blocco",
    "facce_area_zero": "blocco",
    "normali_incoerenti": "avviso",
    "budget_triangoli": "avviso",
    "scala_oggetto": "avviso",
    "dimensione_plausibile": "avviso",
    "origine": "avviso",
}
PREFISSI_COLLISIONE = ("UCX_", "UBX_", "USP_", "UCP_")


def misura_oggetto(obj, depsgraph, metri_per_unita):
    """Conta facce e difetti di un oggetto mesh, in coordinate mondo."""
    bm = bmesh.new()
    bm.from_object(obj, depsgraph)
    bm.transform(obj.matrix_world)
    bm.verts.ensure_lookup_table()

    quad = sum(1 for f in bm.faces if len(f.verts) == 4)
    tri = sum(1 for f in bm.faces if len(f.verts) == 3)
    ngon = sum(1 for f in bm.faces if len(f.verts) > 4)
    viste = set()
    doppie = 0
    for f in bm.faces:
        chiave = frozenset(tuple(round(c / PASSO_DOPPIE_M) for c in v.co) for v in f.verts)
        if chiave in viste:
            doppie += 1
        viste.add(chiave)
    scala2 = metri_per_unita * metri_per_unita

    if bm.verts:
        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        minimo = [min(xs) * metri_per_unita, min(ys) * metri_per_unita, min(zs) * metri_per_unita]
        massimo = [max(xs) * metri_per_unita, max(ys) * metri_per_unita, max(zs) * metri_per_unita]
    else:
        minimo = massimo = [0.0, 0.0, 0.0]
    origine = [c * metri_per_unita for c in obj.matrix_world.translation]
    scala = list(obj.matrix_world.to_scale())

    dati = {
        "nome": obj.name,
        "facce": len(bm.faces),
        "quad": quad,
        "triangoli_facce": tri,
        "facce_oltre_quattro_lati": ngon,
        "quota_quad": round(quad / len(bm.faces), 4) if bm.faces else 0.0,
        "triangoli": sum(len(f.verts) - 2 for f in bm.faces),
        "spigoli_oltre_due_facce": sum(1 for e in bm.edges if len(e.link_faces) > 2),
        "spigoli_di_bordo": sum(1 for e in bm.edges if len(e.link_faces) == 1),
        "spigoli_sciolti": sum(1 for e in bm.edges if not e.link_faces),
        "vertici_sciolti": sum(1 for v in bm.verts if not v.link_faces),
        "facce_doppie": doppie,
        "facce_area_zero": sum(1 for f in bm.faces if f.calc_area() * scala2 < AREA_ZERO_M2),
        "normali_incoerenti": sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous),
        "scala": [round(s, 5) for s in scala],
        "origine_m": [round(c, 4) for c in origine],
        "minimo_m": [round(c, 4) for c in minimo],
        "massimo_m": [round(c, 4) for c in massimo],
        "dimensioni_m": [round(massimo[i] - minimo[i], 4) for i in range(3)],
    }
    bm.free()
    return dati


def origine_a_posto(o, modo):
    if modo == "libera":
        return True
    t = TOLLERANZA_ORIGINE_M
    lo, hi, p = o["minimo_m"], o["massimo_m"], o["origine_m"]
    if modo == "centro":
        return all(abs(p[i] - (lo[i] + hi[i]) / 2) <= t for i in range(3))
    # base: alla quota piu' bassa e dentro l'ingombro in pianta
    return abs(p[2] - lo[2]) <= t and all(lo[i] - t <= p[i] <= hi[i] + t for i in range(2))


def controlla(oggetti, budget=None, origine="base"):
    """Dai dati di misura_oggetto ricava la lista dei controlli e l'esito."""
    controlli = []

    def aggiungi(nome, valore, soglia, passa, colpevoli=()):
        controlli.append({"nome": nome, "valore": valore, "soglia": soglia, "livello": LIVELLI[nome],
                          "passa": bool(passa), "oggetti": list(colpevoli)})

    facce = sum(o["facce"] for o in oggetti)
    quad = sum(o["quad"] for o in oggetti)
    quota = round(quad / facce, 4) if facce else 0.0
    aggiungi("quota_quad", quota, f">= {QUOTA_QUAD_MINIMA}", facce > 0 and quota >= QUOTA_QUAD_MINIMA,
             [o["nome"] for o in oggetti if o["quota_quad"] < QUOTA_QUAD_MINIMA])
    for chiave in ("facce_oltre_quattro_lati", "spigoli_oltre_due_facce", "spigoli_di_bordo", "spigoli_sciolti",
                   "vertici_sciolti", "facce_doppie", "facce_area_zero", "normali_incoerenti"):
        totale = sum(o[chiave] for o in oggetti)
        aggiungi(chiave, totale, "0", totale == 0, [o["nome"] for o in oggetti if o[chiave]])
    triangoli = sum(o["triangoli"] for o in oggetti)
    if budget is None:
        aggiungi("budget_triangoli", triangoli, "nessun budget dato", True)
    else:
        aggiungi("budget_triangoli", triangoli, f"<= {budget}", triangoli <= budget)
    storte = [o["nome"] for o in oggetti if any(abs(abs(s) - 1) > TOLLERANZA_SCALA for s in o["scala"])
              or any(s < 0 for s in o["scala"])]
    aggiungi("scala_oggetto", len(storte), "scala 1 su tutti gli oggetti", not storte, storte)
    if oggetti:
        lato = max(max(o["massimo_m"][i] for o in oggetti) - min(o["minimo_m"][i] for o in oggetti) for i in range(3))
    else:
        lato = 0.0
    aggiungi("dimensione_plausibile", round(lato, 4), f"lato maggiore tra {DIMENSIONE_MIN_M} e {DIMENSIONE_MAX_M} m",
             DIMENSIONE_MIN_M <= lato <= DIMENSIONE_MAX_M)
    fuori = [o["nome"] for o in oggetti if not origine_a_posto(o, origine)]
    aggiungi("origine", len(fuori), f"origine: {origine}, entro {TOLLERANZA_ORIGINE_M} m", not fuori, fuori)

    rosso = [c["nome"] for c in controlli if not c["passa"] and c["livello"] == "blocco"]
    avvisi = [c["nome"] for c in controlli if not c["passa"] and c["livello"] == "avviso"]
    return controlli, ("rosso" if rosso else "verde"), rosso, avvisi


def apri(percorso):
    """Apre il .blend, oppure importa l'.fbx in una scena vuota."""
    est = os.path.splitext(percorso)[1].lower()
    if est == ".blend":
        bpy.ops.wm.open_mainfile(filepath=percorso)
    elif est == ".fbx":
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if hasattr(bpy.ops.import_scene, "fbx"):
            bpy.ops.import_scene.fbx(filepath=percorso)
        else:
            bpy.ops.wm.fbx_import(filepath=percorso)
    else:
        raise ValueError(f"Formato non gestito: {est} (solo .blend e .fbx)")


def esegui(argomenti):
    p = argparse.ArgumentParser(prog="mesh.py")
    p.add_argument("--file", required=True)
    p.add_argument("--budget", type=int, default=None, help="tetto di triangoli dell'asset")
    p.add_argument("--uscita", default=None, help="file JSON dell'esito")
    p.add_argument("--oggetto", action="append", default=[], help="solo questo oggetto (ripetibile)")
    p.add_argument("--origine", choices=("base", "centro", "libera"), default="base")
    a = p.parse_args(argomenti)

    percorso = os.path.abspath(a.file)
    esito = {"strumento": "mesh.py", "versione": VERSIONE, "file": percorso,
             "data": datetime.datetime.now().isoformat(timespec="seconds"), "blender": bpy.app.version_string}
    try:
        if not os.path.isfile(percorso):
            raise FileNotFoundError(percorso)
        apri(percorso)
        metri = bpy.context.scene.unit_settings.scale_length or 1.0
        depsgraph = bpy.context.evaluated_depsgraph_get()
        tutti = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        collisioni = [o.name for o in tutti if o.name.upper().startswith(PREFISSI_COLLISIONE)]
        scelti = [o for o in tutti if o.name not in collisioni and (not a.oggetto or o.name in a.oggetto)]
        mancanti = [n for n in a.oggetto if n not in [o.name for o in scelti]]
        if mancanti:
            raise ValueError(f"Oggetti non trovati nel file: {mancanti}")
        if not scelti:
            raise ValueError("Nessun oggetto mesh nel file")
        oggetti = [misura_oggetto(o.evaluated_get(depsgraph), depsgraph, metri) for o in scelti]
        controlli, colore, rosso, avvisi = controlla(oggetti, a.budget, a.origine)
        esito.update({"esito": colore, "bloccanti": rosso, "avvisi": avvisi, "controlli": controlli,
                      "oggetti": oggetti, "collisioni_escluse": collisioni,
                      "armatura": any(o.type == "ARMATURE" for o in bpy.context.scene.objects),
                      "non_misurato": ["pezzi volanti", "compenetrazioni"]})
        codice = 1 if rosso else 0
    except Exception as errore:  # l'esito si scrive anche quando il controllo non riesce a girare
        esito.update({"esito": "errore", "errore": f"{type(errore).__name__}: {errore}",
                      "traccia": traceback.format_exc()})
        codice = 2
    testo = json.dumps(percorsi_relativi(esito, os.path.dirname(os.path.abspath(a.uscita or a.file))), ensure_ascii=False, indent=2)
    if a.uscita:
        os.makedirs(os.path.dirname(os.path.abspath(a.uscita)), exist_ok=True)
        with open(a.uscita, "w", encoding="utf-8") as f:
            f.write(testo)
    print("ESITO_MESH " + json.dumps({k: esito.get(k) for k in ("esito", "bloccanti", "avvisi", "errore")},
                                     ensure_ascii=False))
    return codice


if __name__ == "__main__":
    resto = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sys.exit(esegui(resto))
