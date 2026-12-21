"""Lanciatore dei passi in Blender, per un asset di forme dure. Nel Blender aperto, UNA CHIAMATA PER RIGA (dopo un'apertura di file il contesto si perde):

    import sys; sys.path.insert(0, r"<RADICE>/_tools/forme_dure"); import passi
    C = r"<gioco>/07_progetti/blender/<asset>"
    result = passi.esegui("modello", C)             asset.json + crea.py -> <lavoro>.blend, controlli/, esito di bx_audit
    result = passi.esegui("gioco", C)               stessa cosa con dettaglio_gioco -> <lavoro>_gioco.blend, controlli_gioco/
    result = passi.esegui("uv", C)                  -> <lavoro>_uv.blend e texture/mesh.npz;  poi dipingi.py dal terminale
    passi.apri("uv", C)      poi   result = passi.esegui("materiale", C)      -> controlli_texture/
    passi.apri("uv", C)      poi   result = passi.esegui("rig", C)            personaggio: ossa.py -> <lavoro>_rig.blend, controlli_rig/
    passi.apri("rig", C)     poi   result = passi.esegui("pubblica", C)       FBX e texture nelle cartelle pubblicate (per un prop: apri "uv")
Dopo "pubblica" la scena e' in centimetri e non va salvata: riaprire il file. Controllo: verifica_fbx.py."""
import bpy, json, math, os, shutil, sys
from mathutils import Matrix, Vector
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(os.path.dirname(QUI))
SK = RADICE + "/_sandbox/_esterni/scenario-skills/skills/dcc/blender/"      # gratuite, MIT: comando per scaricarle in _docs/STRUMENTI.md
PASSI = ("modello", "gioco", "uv", "materiale", "rig", "pubblica")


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
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    _es(ns, "costruttori.py"); _es(ns, ns["B"] + "/crea.py"); ns["tutto"]()


def esegui(passo, cartella):
    if passo not in PASSI: raise ValueError(f"passi: {PASSI}")
    ns = _ns(cartella); A, B = ns["A"], ns["B"]
    if passo in ("modello", "gioco"):
        ns["DETTAGLIO"] = 1.0 if passo == "modello" else A.get("dettaglio_gioco", .6); suf = "" if passo == "modello" else "_gioco"
        _crea(ns); _inquadra(); bpy.ops.wm.save_as_mainfile(filepath=f"{B}/{A['lavoro']}{suf}.blend"); _es(ns, "rendi.py"); ns["tutte"](B + "/controlli" + suf)
        import bx_audit
        HS = ns["HS"]; obs = list(bpy.data.collections[A["nome"]].objects); d = bx_audit.deliverable(obs, profile="game", ground=0.0)
        return {"pezzi": len(obs), "triangoli": sum(HS.tri_count(o) for o in obs), "smussi_schiacciati": {o.name: round(c, 2) for o in obs if (c := (HS.clamp_probe(o)["ratio"] or 0)) > .1}, "passa": d["pass"], "errori": d["errors"][:25],
                "avvisi": [w for w in d["warnings"] if "UV" not in w and "n-gon" not in w][:25], "piu_pesanti": sorted(((HS.tri_count(o), o.name) for o in obs), reverse=True)[:10]}
    if passo == "uv":
        ns["DETTAGLIO"] = A.get("dettaglio_gioco", .6); _crea(ns); _es(ns, "uv_atlante.py"); return ns["esito"]
    if passo == "materiale":
        _aperto(ns, "uv"); _es(ns, "rendi.py"); _es(ns, "materiale.py"); _inquadra(); return {"fogli": B + "/controlli_texture"}
    if passo == "rig":
        _aperto(ns, "uv"); _es(ns, "rendi.py"); _es(ns, "rig_rigido.py"); return ns["esito"]
    return _pubblica(ns)


def _pubblica(ns):
    """Centimetri veri (unita' di scena 0,01 e tutto x100): e' la ricetta che in Unreal arriva a scala 1."""
    A, B = ns["A"], ns["B"]; sc = bpy.context.scene; G = gioco_di(B); pers = A.get("tipo", "prop") == "personaggio"; _aperto(ns, "rig" if pers else "uv")
    sotto = A.get("pubblica_in", "personaggi" if pers else "props"); cart = os.path.basename(B) if not A.get("cartella") else A["cartella"]; nome = ("SK_" if pers else "SM_") + A["nome"]
    if pers: ob = bpy.data.objects[nome]; ao = ob.parent; ob.parent = None; tutti = [ao, ob]
    else:
        obs = list(bpy.data.collections[A["nome"]].objects)
        for k in sc.objects: k.select_set(k in obs)
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; ob.name = ob.data.name = nome
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); tutti = [ob]
        for n in ("isola", "taglio"):
            if n in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes[n])
    m = ob.modifiers.new("Triangola", "TRIANGULATE"); m.min_vertices = 5      # solo le facce oltre quattro lati (cancello della mesh)
    for k in sc.objects: k.select_set(k is ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0); bpy.ops.object.modifier_apply(modifier=m.name)
    ob.data.materials[0].name = "Corpo"      # l'import di Unreal crea un materiale col nome dello slot: non deve chiamarsi come il nostro M_<nome>
    sc.unit_settings.scale_length = .01
    for o in tutti:
        for k in sc.objects: k.select_set(k is o)
        bpy.context.view_layer.objects.active = o; o.scale = (100,) * 3; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if pers: ob.parent = ao
    f, t = f"{G}/02_modelli/{sotto}/{cart}", f"{G}/03_texture/{sotto}/{cart}"; os.makedirs(f, exist_ok=True); os.makedirs(t, exist_ok=True)
    for k in sc.objects: k.select_set(k in tutti)
    bpy.context.view_layer.objects.active = tutti[0]
    bpy.ops.export_scene.fbx(filepath=f"{f}/{nome}.fbx", use_selection=True, object_types={"ARMATURE", "MESH"}, axis_forward="-Y", axis_up="Z", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", add_leaf_bones=False,
                             use_armature_deform_only=False, mesh_smooth_type="FACE", use_tspace=False, primary_bone_axis="Y", secondary_bone_axis="X", bake_anim=False)
    for k in ("BC", "ORM", "E"): shutil.copyfile(f"{B}/texture/T_{A['nome']}_{k}.png", f"{t}/T_{A['nome']}_{k}.png")
    if pers:
        r = f"{G}/04_rig/{cart}"; os.makedirs(r, exist_ok=True); json.dump({b.name: [[round(x / 100, 4) for x in b.head_local], [round(x / 100, 4) for x in b.tail_local], b.parent.name if b.parent else None] for b in ao.data.bones}, open(r + "/scheletro.json", "w"), indent=1)
    return {"pubblicato": f"02_modelli/{sotto}/{cart}/{nome}.fbx", "nota": "scena in centimetri: non salvare, riaprire il file"}
