"""Lanciatore dei passi in Blender, per un asset di forme dure. Nel Blender aperto, UNA CHIAMATA PER RIGA (dopo un'apertura di file il contesto si perde):

    import sys; sys.path.insert(0, r"<RADICE>/_tools/forme_dure"); import passi
    C = r"<gioco>/07_progetti/blender/<asset>"
    result = passi.esegui("modello", C)             asset.json + crea.py -> <lavoro>.blend, controlli/, esito di bx_audit
    result = passi.esegui("gioco", C)               stessa cosa con dettaglio_gioco -> <lavoro>_gioco.blend, controlli_gioco/
    result = passi.esegui("uv", C)                  -> <lavoro>_uv.blend e texture/mesh.npz;  poi dipingi.py dal terminale
    passi.apri("uv", C)      poi   result = passi.esegui("materiale", C)      -> controlli_texture/  (con bozza=True, dopo dipingi.py --bozza: controlli_bozza/, non salva)
    result = passi.esegui("parti", C)               prop con "parti" in asset.json, sul file aperto: muove ogni parte e cerca compenetrazioni -> controlli_parti/
    passi.apri("uv", C)      poi   result = passi.esegui("rig", C)            personaggio: ossa.py -> <lavoro>_rig.blend, controlli_rig/
    passi.apri("rig", C)     poi   result = passi.esegui("pubblica", C)       FBX e texture nelle cartelle pubblicate (per un prop: apri "uv")
Dopo "pubblica" la scena e' in centimetri e non va salvata: riaprire il file. Controllo: verifica_fbx.py."""
import bpy, json, math, os, shutil, sys
from mathutils import Matrix, Vector
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(os.path.dirname(QUI))
SK = RADICE + "/_sandbox/_esterni/scenario-skills/skills/dcc/blender/"      # gratuite, MIT: comando per scaricarle in _docs/STRUMENTI.md
PASSI = ("modello", "gioco", "uv", "materiale", "parti", "rig", "pubblica")


def gioco_di(c):
    while not os.path.isdir(c + "/00_design"):
        s = os.path.dirname(c)
        if s == c: raise RuntimeError("cartella fuori da un gioco (manca 00_design sopra)")
        c = s
    return c.replace("\\", "/")


def apri(quale, cartella):
    """quale: "" (modello), "gioco", "uv", "rig"."""
    A = json.load(open(cartella + "/asset.json", encoding="utf-8"))
    bpy.ops.wm.open_mainfile(filepath=f"{cartella}/{A['lavoro']}{'_' + quale if quale else ''}.blend"); return {"aperto": bpy.data.filepath}


def _ns(cartella, **altro):
    if not os.path.isdir(SK): raise RuntimeError("mancano le skill gratuite di Scenario in _sandbox/_esterni: comando in _docs/STRUMENTI.md")
    for d in ("expert", "hard-surface", "uv-baking"):
        if SK + f"scenario-blender-{d}/scripts" not in sys.path: sys.path.append(SK + f"scenario-blender-{d}/scripts")
    B = cartella.replace("\\", "/").rstrip("/")
    return {"__name__": "passo", "A": json.load(open(B + "/asset.json", encoding="utf-8")), "B": B, "bpy": bpy, "math": math, "os": os, "Vector": Vector, "Matrix": Matrix, **altro}


def _es(ns, f):
    f = f if os.path.isabs(f) else QUI + "/" + f; exec(compile(open(f, encoding="utf-8").read(), f, "exec"), ns)


def _inquadra():
    for a in bpy.context.window.screen.areas if bpy.context.window else ():
        if a.type == "VIEW_3D":
            a.spaces[0].shading.type = "MATERIAL"; rg = next(r for r in a.regions if r.type == "WINDOW")
            with bpy.context.temp_override(area=a, region=rg): bpy.ops.view3d.view_all()


def _aperto(ns, quale):
    atteso = f"{ns['A']['lavoro']}_{quale}.blend"
    if os.path.basename(bpy.data.filepath) != atteso: raise RuntimeError(f"prima passi.apri({quale!r}, C), in una chiamata a parte: e' aperto {os.path.basename(bpy.data.filepath)!r}")


def _crea(ns):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True); bpy.context.scene.unit_settings.scale_length = 1      # dopo un "pubblica" la scena resta in centimetri
    _es(ns, "costruttori.py"); _es(ns, ns["B"] + "/crea.py"); ns["tutto"]()


def esegui(passo, cartella, bozza=False):
    if passo not in PASSI: raise ValueError(f"passi: {PASSI}")
    ns = _ns(cartella, BOZZA=bozza); A, B = ns["A"], ns["B"]
    if passo in ("modello", "gioco"):
        ns["DETTAGLIO"] = 1.0 if passo == "modello" else A.get("dettaglio_gioco", .6); suf = "" if passo == "modello" else "_gioco"
        _crea(ns); _inquadra(); bpy.ops.wm.save_as_mainfile(filepath=f"{B}/{A['lavoro']}{suf}.blend"); _es(ns, "rendi.py"); ns["tutte"](B + "/controlli" + suf)
        import bx_audit
        HS = ns["HS"]; obs = list(bpy.data.collections[A["nome"]].objects); d = bx_audit.deliverable(obs, profile="game", ground=0.0)
        return {"pezzi": len(obs), "triangoli": sum(HS.tri_count(o) for o in obs), "smussi_schiacciati": {o.name: round(c, 2) for o in obs if (c := ((HS.clamp_probe(o) or {}).get("ratio") or 0)) > .1}, "passa": d["pass"], "errori": d["errors"][:25],
                "avvisi": [w for w in d["warnings"] if "UV" not in w and "n-gon" not in w][:25], "piu_pesanti": sorted(((HS.tri_count(o), o.name) for o in obs), reverse=True)[:10]}
    if passo == "uv":
        ns["DETTAGLIO"] = A.get("dettaglio_gioco", .6); _crea(ns); _es(ns, "uv_atlante.py"); return ns["esito"]
    if passo == "materiale":
        _aperto(ns, "uv"); _es(ns, "rendi.py"); _es(ns, "materiale.py"); _inquadra(); return {"fogli": ns["O"]}
    if passo == "parti":      # non salva: a fine prova tutto torna al suo posto
        _es(ns, "rendi.py"); _es(ns, "parti.py"); esito = ns["prova"](); os.makedirs(B + "/controlli_parti", exist_ok=True)
        for k, f in enumerate(A.get("foto_parti", [])): ns["posa"](f["angoli"]); ns["scatta"](f"{B}/controlli_parti/{f['nome']}.png", f["occhio"], f["mira"], lente=f.get("lente", 50))
        ns["posa"]({}); return esito
    if passo == "rig":
        if any(c["tipo"] == "trasparente" for c in A["classi"]): raise RuntimeError("classi \"trasparente\" solo per i prop: unreal_personaggio.py dà un materiale opaco a tutta la mesh. Per una visiera usare \"vetro\"")
        _aperto(ns, "uv"); _es(ns, "rendi.py"); _es(ns, "rig_rigido.py"); return ns["esito"]
    return _pubblica(ns)


def _pubblica_a_pezzi(ns):
    """Prop con "parti" in asset.json: SM_<nome>.fbx (cio' che sta fermo) e un SM_<nome>_<Parte>.fbx per parte, con l'origine nel suo perno. Posizioni, padri e assi in <cartella>/parti.json."""
    A, B = ns["A"], ns["B"]; sc = bpy.context.scene; G = gioco_di(B); _aperto(ns, "uv"); Vector = ns["Vector"]
    sotto = A.get("pubblica_in", "props"); cart = A.get("cartella") or os.path.basename(B); base = "SM_" + A["nome"]; T = f"{G}/03_texture/" + ("asset" if os.path.isdir(f"{G}/03_texture/asset") else sotto)
    f, t = f"{G}/02_modelli/{sotto}/{cart}", f"{T}/{cart}"; os.makedirs(f, exist_ok=True); os.makedirs(t, exist_ok=True)
    OBS = {o.name: o for o in bpy.data.collections[A["nome"]].objects}; presi = [q for p in A["parti"] for q in p["pezzi"]]
    if set(presi) - set(OBS) or len(presi) != len(set(presi)): raise RuntimeError(f"parti: pezzi che mancano {sorted(set(presi) - set(OBS))} o ripetuti")
    perni = {p["nome"]: Vector((p["perno"][0], -(A.get("davanti_mm", 0) + p["perno"][1]), p["perno"][2])) / 1000 for p in A["parti"]}
    gruppi = [(None, [n for n in OBS if n not in presi])] + [(p, p["pezzi"]) for p in A["parti"]]; esito, fatti = {}, []
    for p, nomi in gruppi:
        if p and "usa" in p:      # al posto dei suoi pezzi va un altro modello gia' pubblicato: si scrive solo dove sta
            M = ns["Matrix"](p["matrice"]); c, q, sc_ = M.decompose(); r = c - (perni[p["padre"]] if p.get("padre") else Vector((0, 0, 0)))
            esito[base + "_" + p["nome"]] = {"usa": p["usa"], "padre": base + ("_" + p["padre"] if p.get("padre") else ""), "posizione_cm": [round(x * 100, 3) for x in (r.x, -r.y, r.z)], "quaternione_xyzw": [round(x, 6) for x in (-q.x, q.y, -q.z, q.w)], "scala": round(sc_.x, 4)}
            v = f"{f}/{base}_{p['nome']}.fbx"; os.path.exists(v) and os.remove(v); continue
        obs = sorted((OBS[n] for n in nomi), key=lambda o: o.data.materials[0].name != "M_" + A["nome"]); nome = base + ("_" + p["nome"] if p else "")
        for k in sc.objects: k.select_set(k in obs)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active; ob.name = ob.data.name = nome; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        for n in ("isola", "taglio"):
            if n in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes[n])
        m = ob.modifiers.new("Triangola", "TRIANGULATE"); m.min_vertices = 5; bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0); bpy.ops.object.modifier_apply(modifier=m.name)
        c = perni[p["nome"]] if p else Vector((0, 0, 0)); ob.data.transform(ns["Matrix"].Scale(100, 4) @ ns["Matrix"].Translation(-c)); ob.data.update(); fatti.append(ob)
        ob.data.calc_loop_triangles(); esito[nome] = {"triangoli": len(ob.data.loop_triangles), "materiali": [("Vetro" if x.name.lower().endswith("vetro") else "Corpo") for x in ob.data.materials]}
        if p:
            r = c - (perni[p["padre"]] if p.get("padre") else Vector((0, 0, 0)))
            esito[nome].update(padre=base + ("_" + p["padre"] if p.get("padre") else ""), posizione_cm=[round(x * 100, 3) for x in (r.x, -r.y, r.z)], asse=p.get("asse"), corsa_blender=p.get("prova"))
    for x in {m for o in fatti for m in o.data.materials}: x.name = "Vetro" if x.name.lower().endswith("vetro") else "Corpo"
    sc.unit_settings.scale_length = .01
    for ob in fatti:
        for k in sc.objects: k.select_set(k is ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=f"{f}/{ob.name}.fbx", use_selection=True, object_types={"MESH"}, axis_forward="-Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", mesh_smooth_type="FACE", use_tspace=False, bake_anim=False)
    json.dump({"nota": "posizione_cm: in Unreal, dal padre (Y gia' cambiata di segno). corsa_blender: gradi in Blender; il verso in Unreal si prova al primo import. usa: al posto di quel pezzo va il modello indicato, con posizione, quaternione (assi di Unreal) e scala.", "pezzi": esito}, open(f + "/parti.json", "w", encoding="utf-8"), indent=1)
    for k in ("BC", "ORM", "E", "V"):
        if k == "V" and not any(c["tipo"] == "trasparente" for c in A["classi"]): continue
        shutil.copyfile(f"{B}/texture/T_{A['nome']}_{k}.png", f"{t}/T_{A['nome']}_{k}.png")
    return {"pubblicati": len(fatti), "triangoli": sum(e.get("triangoli", 0) for e in esito.values()), "pezzi": esito, "nota": "scena in centimetri: non salvare, riaprire il file"}


def _pubblica(ns):
    """Centimetri veri (unita' di scena 0,01 e tutto x100): e' la ricetta che in Unreal arriva a scala 1."""
    if ns["A"].get("parti"): return _pubblica_a_pezzi(ns)
    A, B = ns["A"], ns["B"]; sc = bpy.context.scene; G = gioco_di(B); pers = A.get("tipo", "prop") == "personaggio"; _aperto(ns, "rig" if pers else "uv")
    sotto = A.get("pubblica_in", "personaggi" if pers else "props"); cart = os.path.basename(B) if not A.get("cartella") else A["cartella"]; nome = ("SK_" if pers else "SM_") + A["nome"]
    if pers: ob = bpy.data.objects[nome]; ao = ob.parent; ob.parent = None; tutti = [ao, ob]
    else:
        obs = sorted(bpy.data.collections[A["nome"]].objects, key=lambda o: o.data.materials[0].name != "M_" + A["nome"])      # il materiale pieno resta il primo
        for k in sc.objects: k.select_set(k in obs)
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; ob.name = ob.data.name = nome
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); tutti = [ob]
        for n in ("isola", "taglio"):
            if n in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes[n])
    m = ob.modifiers.new("Triangola", "TRIANGULATE"); m.min_vertices = 5      # solo le facce oltre quattro lati (cancello della mesh)
    for k in sc.objects: k.select_set(k is ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0); bpy.ops.object.modifier_apply(modifier=m.name)
    for m, n in zip(ob.data.materials, ("Corpo", "Vetro")): m.name = n      # l'import di Unreal crea un materiale col nome dello slot: non deve chiamarsi come il nostro M_<nome>
    sc.unit_settings.scale_length = .01
    for o in tutti:
        for k in sc.objects: k.select_set(k is o)
        bpy.context.view_layer.objects.active = o; o.scale = (100,) * 3; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if pers: ob.parent = ao
    f, t = f"{G}/02_modelli/{sotto}/{cart}", f"{G}/03_texture/" + ("asset" if os.path.isdir(f"{G}/03_texture/asset") else sotto) + f"/{cart}"; os.makedirs(f, exist_ok=True); os.makedirs(t, exist_ok=True)
    for k in sc.objects: k.select_set(k in tutti)
    bpy.context.view_layer.objects.active = tutti[0]
    bpy.ops.export_scene.fbx(filepath=f"{f}/{nome}.fbx", use_selection=True, object_types={"ARMATURE", "MESH"}, axis_forward="-Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", add_leaf_bones=False,
                             use_armature_deform_only=False, mesh_smooth_type="FACE", use_tspace=False, primary_bone_axis="Y", secondary_bone_axis="X", bake_anim=False)
    for k in ("BC", "ORM", "E", "V"):
        if k == "V" and not any(c["tipo"] == "trasparente" for c in A["classi"]): continue
        shutil.copyfile(f"{B}/texture/T_{A['nome']}_{k}.png", f"{t}/T_{A['nome']}_{k}.png")
    if pers:
        r = f"{G}/04_rig/{cart}"; os.makedirs(r, exist_ok=True); json.dump({b.name: [[round(x / 100, 4) for x in b.head_local], [round(x / 100, 4) for x in b.tail_local], b.parent.name if b.parent else None] for b in ao.data.bones}, open(r + "/scheletro.json", "w"), indent=1)
    return {"pubblicato": f"02_modelli/{sotto}/{cart}/{nome}.fbx", "nota": "scena in centimetri: non salvare, riaprire il file"}
