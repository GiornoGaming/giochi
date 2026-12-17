# Controlla i materiali di un progetto Unreal: salva i flag di utilizzo mancanti e spegne Nanite sulle mesh con vetri.
#
# Problema che risolve: un materiale creato da script non ha i flag "Used with ..." (Nanite, mesh scheletriche...).
# Quando finisce su una mesh di quel tipo l'editor lo ricompila in memoria e scrive in Controllo della mappa
# "mancava il contrassegno di utilizzo"; il gioco fuori dall'editor puo mostrarlo grigio. Si corregge salvando il flag.
#
# Uso, editor aperto, via MCP execute_python:
#   CARTELLA = "/Game/Faro"; exec(open(r"D:/ai/GIOCHI/_tools/unreal_ripara_materiali.py", encoding="utf-8").read()); esito
# Senza CARTELLA controlla tutto /Game. Ripete senza danni: tocca solo i materiali a cui manca qualcosa.
import unreal

cartella = globals().get("CARTELLA", "/Game")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# 1) quali materiali finiscono su mesh Nanite: si leggono i materiali delle static mesh con Nanite attivo
su_nanite = set()
for d in ar.get_assets_by_path(cartella, recursive=True):
    if str(d.asset_class_path.asset_name) != "StaticMesh":
        continue
    sm = d.get_asset()
    if not sm.get_editor_property("nanite_settings").enabled:
        continue
    for sm_mat in sm.get_editor_property("static_materials"):
        mi = sm_mat.material_interface
        if mi:
            base = mi.get_base_material()
            if base:
                su_nanite.add(base.get_path_name())

# 2) anche i materiali assegnati sugli attori del livello aperto (override sui componenti)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.static_mesh
        if not sm or not sm.get_editor_property("nanite_settings").enabled:
            continue
        for i in range(c.get_num_materials()):
            mi = c.get_material(i)
            if mi and mi.get_base_material():
                su_nanite.add(mi.get_base_material().get_path_name())

riparati, gia_ok, fuori = [], 0, []
for percorso in sorted(su_nanite):
    m = unreal.load_asset(percorso)
    if not percorso.startswith(cartella) or m is None:
        fuori.append(percorso)          # materiali del motore o di plugin: non si toccano
        continue
    if not m.get_editor_property("used_with_nanite"):
        m.set_editor_property("used_with_nanite", True)
        mel.recompile_material(m)
        riparati.append(m.get_name())
    else:
        gia_ok += 1
    # Si salva SEMPRE: aprendo un livello l'editor mette il flag in memoria senza segnare il file come modificato,
    # quindi "flag a posto in memoria" non vuol dire "flag a posto su disco".
    eal.save_loaded_asset(m, only_if_is_dirty=False)

# 3) Nanite non disegna i materiali trasparenti: una static mesh Nanite con un vetro (BLEND_TRANSLUCENT) fa avvisare
#    "Invalid material ... used on Nanite static mesh" a ogni apertura. Si spegne Nanite su quella mesh.
nanite_spento = []
for d in ar.get_assets_by_path(cartella, recursive=True):
    if str(d.asset_class_path.asset_name) != "StaticMesh":
        continue
    sm = d.get_asset()
    ns = sm.get_editor_property("nanite_settings")
    if not ns.enabled:
        continue
    if any(s.material_interface and s.material_interface.get_blend_mode() == unreal.BlendMode.BLEND_TRANSLUCENT
           for s in sm.get_editor_property("static_materials")):
        ns.enabled = False
        sm.set_editor_property("nanite_settings", ns)
        eal.save_loaded_asset(sm, only_if_is_dirty=False)
        nanite_spento.append(sm.get_name())

esito = {"cartella": cartella, "riparati": riparati, "gia_ok": gia_ok, "fuori_cartella": fuori,
         "nanite_spento_per_vetri": nanite_spento}
