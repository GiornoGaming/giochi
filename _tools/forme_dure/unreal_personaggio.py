# Personaggio a pezzi rigidi in Unreal 5.9: import, materiale, animazioni del manichino convertite, personaggio giocabile, misure. Guidato da asset.json.
# Nato su ProvaRobot (2026-12-20). Prima: passi.py "pubblica" e crea_progetto.ps1. Uso via MCP, editor aperto, FINESTRA DI GIOCO CHIUSA:
#   CARTELLA = r'<gioco>/07_progetti/blender/<asset>'
#   exec(open(r'<RADICE>/_tools/forme_dure/unreal_personaggio.py', encoding='utf-8').read())
#   esito = await personaggio_completo()          tutto, la prima volta
#   esito = await rifai()                         dopo una modifica al retargeter: riconverte, ricollega, misura
# Esito in 08_test/<asset>_unreal.json, con "verde" e l'elenco dei "rossi".
# Si puo' rilanciare. Non si cancellano asset gia' usati: si ritoccano.
import json
import os

import unreal

A = json.load(open(CARTELLA + "/asset.json", encoding="utf-8"))
GIOCO = CARTELLA.replace("\\", "/")
while not os.path.isdir(GIOCO + "/00_design"):
    if os.path.dirname(GIOCO) == GIOCO:
        raise RuntimeError("cartella fuori da un gioco")
    GIOCO = os.path.dirname(GIOCO)
NOME, CART = A["nome"], A.get("cartella") or os.path.basename(CARTELLA.replace("\\", "/").rstrip("/"))
SOTTO, PROGETTO, U = A.get("pubblica_in", "personaggi"), os.path.basename(GIOCO), A.get("unreal", {})
FBX = f"{GIOCO}/02_modelli/{SOTTO}/{CART}/SK_{NOME}.fbx"
TEXTURE = [f"{GIOCO}/03_texture/{SOTTO}/{CART}/T_{NOME}_{k}.png" for k in ("BC", "ORM", "E")]
ESITO = f"{GIOCO}/08_test/{CART}_unreal.json"

BASE = f"/Game/{PROGETTO}/Characters/{NOME}"
MESH = f"{BASE}/SK_{NOME}"
MATERIALE = f"{BASE}/M_{NOME}"
RETARGET = f"{BASE}/Retarget"
ANIMAZIONI = f"{BASE}/Animazioni"
SUFFISSO = f"_{NOME}"
MANNY = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
ANIM_MANNY = "/Game/Characters/Mannequins/Anims/Unarmed/"
ABP_TEMPLATE = ANIM_MANNY + "ABP_Unarmed"
BLENDSPACE = "BS_Idle_Walk_Run"
TERZA_PERSONA = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"
GM_TEMPLATE = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"
MAPPA_ORIGINE = "/Game/ThirdPerson/Lvl_ThirdPerson"
MAPPA = f"/Game/{PROGETTO}/Maps/L_{PROGETTO}"

# --- valori in cm: da asset.json ("unreal"), altrimenti in proporzione all'altezza ---
H = A["altezza_m"] * 100
CAPSULA_MEZZA_ALTEZZA, CAPSULA_RAGGIO = U.get("capsula_mezza_altezza", round(H * .483)), U.get("capsula_raggio", round(H * .225))
BRACCIO_CAMERA, ALTEZZA_CAMERA = U.get("braccio_camera", round(H * 2.2)), U.get("altezza_camera", 10.0)
EMISSIONE = U.get("emissione", 8.0)

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
L = unreal.SubobjectDataBlueprintFunctionLibrary
W = unreal.AnimPoseSpaces.WORLD


def crea(nome, cartella, classe, factory):
    return at.create_asset(nome, cartella, classe, factory)


def importa():
    """Texture e FBX (mesh + scheletro + pesi). Misura in Unreal scala e ossa: mai fidarsi di una formula."""
    compiti = []
    for file in TEXTURE + [FBX]:
        t = unreal.AssetImportTask()
        t.filename, t.destination_path = file, BASE
        t.automated, t.replace_existing, t.save = True, True, True
        compiti.append(t)
    at.import_asset_tasks(compiti)
    mesh = unreal.load_asset(MESH)
    b = mesh.get_bounds()
    posa = mesh.skeleton.get_reference_pose()
    ossa = [str(n) for n in posa.get_bone_names()]
    t = lambda n: posa.get_ref_bone_pose(n, unreal.AnimPoseSpaces.WORLD)
    v = lambda p: [round(p.x, 2), round(p.y, 2), round(p.z, 2)]
    return {"importati": [str(p) for c in compiti for p in c.get_editor_property("imported_object_paths")],
            "dimensioni_cm": v(b.box_extent * 2), "centro_cm": v(b.origin), "ossa": len(ossa),
            "scala_root": v(t("root").scale3d), "testa_cm": v(t("head").translation),
            "mano_sinistra_cm": v(t("hand_l").translation),
            "materiali": [str(m.material_slot_name) for m in mesh.materials]}


def materiale():
    """Colore (sRGB), ORM lineare (occlusione, rugosita', metallo), emissione."""
    for k in ("ORM",):
        t = unreal.load_asset(f"{BASE}/T_{NOME}_{k}")
        t.set_editor_property("srgb", False)
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        eal.save_asset(f"{BASE}/T_{NOME}_{k}", only_if_is_dirty=False)
    m = unreal.load_asset(MATERIALE) if eal.does_asset_exist(MATERIALE) else crea(f"M_{NOME}", BASE, unreal.Material, unreal.MaterialFactoryNew())
    mel, MP = unreal.MaterialEditingLibrary, unreal.MaterialProperty
    mel.delete_all_material_expressions(m)

    def campione(k, y, tipo):
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, y)
        e.texture = unreal.load_asset(f"{BASE}/T_{NOME}_{k}")
        e.set_editor_property("sampler_type", tipo)
        return e
    T = unreal.MaterialSamplerType
    mel.connect_material_property(campione("BC", 0, T.SAMPLERTYPE_COLOR), "RGB", MP.MP_BASE_COLOR)
    orm = campione("ORM", 300, T.SAMPLERTYPE_MASKS)
    for canale, uscita in (("R", MP.MP_AMBIENT_OCCLUSION), ("G", MP.MP_ROUGHNESS), ("B", MP.MP_METALLIC)):
        mel.connect_material_property(orm, canale, uscita)
    em = campione("E", 600, T.SAMPLERTYPE_COLOR)
    forza = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 850)
    forza.r = EMISSIONE
    per = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 650)
    mel.connect_material_expressions(em, "RGB", per, "A")
    mel.connect_material_expressions(forza, "", per, "B")
    mel.connect_material_property(per, "", MP.MP_EMISSIVE_COLOR)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    eal.save_asset(MATERIALE, only_if_is_dirty=False)
    mesh = unreal.load_asset(MESH)
    slot = []
    for s in mesh.materials:                 # l'array restituisce copie: si ricostruisce la lista e la si riassegna
        s.set_editor_property("material_interface", m)
        slot.append(s)
    mesh.set_editor_property("materials", slot)
    if any(s.material_interface is None for s in mesh.materials):
        raise RuntimeError("materiale non assegnato allo slot della mesh")
    eal.save_asset(MESH, only_if_is_dirty=False)
    if eal.does_asset_exist(f"{BASE}/Corpo"):      # doppione creato dall'import dal nome dello slot: ora non lo usa nessuno
        eal.delete_asset(f"{BASE}/Corpo")
    return len(slot)


async def retargeter():
    """IK Rig del manichino e del personaggio e retargeter tra i due, generati in automatico dai nomi delle ossa."""
    p = f"{RETARGET}/RTG_Manny{SUFFISSO}"
    if eal.does_asset_exist(p):
        return "gia presente"
    ik_src = crea("IK_Manny", RETARGET, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ik_dst = crea(f"IK{SUFFISSO}", RETARGET, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    rtg = crea(f"RTG_Manny{SUFFISSO}", RETARGET, unreal.IKRetargeter, unreal.IKRetargetFactory())
    ref = lambda o: {"refPath": o.get_path_name()}
    r = await call_tool("IKRigEditor.IKRetargetEvaluationToolset.AutoGenerateRetargetAssets",
                        sourceMesh=ref(unreal.load_asset(MANNY)), targetMesh=ref(unreal.load_asset(MESH)),
                        sourceIKRig=ref(ik_src), targetIKRig=ref(ik_dst), retargeter=ref(rtg))
    corpo_rigido(rtg)
    eal.save_directory(RETARGET, only_if_is_dirty=False, recursive=True)
    return r


def corpo_rigido(rtg):
    """Due correzioni al retarget automatico, per un corpo di pezzi rigidi:
    - clavicole ferme: nell'uomo la spalla scorre sul torace, qui si staccherebbe dalla flangia (fino a 9,8 cm nel salto);
    - piedi in piano nella posa di retarget: l'allineamento automatico raddrizza coscia e polpaccio e il piede ne eredita l'angolo (3 gradi)."""
    c = unreal.IKRetargeterController.get_controller(rtg)
    oc = c.get_op_controller(c.get_index_of_op_by_name("FK Chains"))
    s = oc.get_settings()
    t = s.export_text()
    for lato in ("LeftClavicle", "RightClavicle"):
        t = t.replace(f'(TargetChainName="{lato}"),', f'(TargetChainName="{lato}",EnableFK=False),')
    s.import_text(t)
    oc.set_settings(s)
    T = unreal.RetargetSourceOrTarget.TARGET
    rif = unreal.load_asset(MESH).skeleton.get_reference_pose()
    loc = lambda b: rif.get_ref_bone_pose(b, unreal.AnimPoseSpaces.LOCAL).rotation
    for l in "lr":
        piede = f"foot_{l}"
        g = loc("root")
        for b in ("pelvis", f"thigh_{l}", f"calf_{l}"):
            g = g * loc(b) * c.get_rotation_offset_for_retarget_pose_bone(b, T)
        c.set_rotation_offset_for_retarget_pose_bone(piede, (g * loc(piede)).inversed() * rif.get_ref_bone_pose(piede, W).rotation, T)
    eal.save_loaded_asset(rtg, False)
    return [x for x in oc.get_settings().export_text().split("(") if "Clavicle" in x][:2]


async def converti_animazioni():
    """ABP_Unarmed e le animazioni che usa, copiati e convertiti sullo scheletro del robot."""
    nome = ABP_TEMPLATE.rsplit("/", 1)[1]
    res = await call_tool("IKRigEditor.IKRetargetEvaluationToolset.RunBatchRetargetWithResults", inputs={
        "assetsToRetarget": [{"objectPath": f"{ABP_TEMPLATE}.{nome}", "packageName": ABP_TEMPLATE,
                              "packagePath": ABP_TEMPLATE.rsplit("/", 1)[0], "assetName": nome,
                              "assetClassPath": {"packageName": "/Script/Engine", "assetName": "AnimBlueprint"}}],
        "sourceMesh": {"refPath": unreal.load_asset(MANNY).get_path_name()},
        "targetMesh": {"refPath": unreal.load_asset(MESH).get_path_name()},
        "iKRetargetAsset": {"refPath": f"{RETARGET}/RTG_Manny{SUFFISSO}.RTG_Manny{SUFFISSO}"},
        "suffix": SUFFISSO, "targetPath": ANIMAZIONI,
        "bIncludeReferencedAssets": True, "bOverwriteExistingFiles": True})
    eal.save_directory(ANIMAZIONI, only_if_is_dirty=False, recursive=True)
    righe = res if isinstance(res, list) else res.get("returnValue", [])
    falliti = [r for r in righe if r.get("status") != "Retargeted"]
    if falliti:
        raise RuntimeError(f"conversione non riuscita: {falliti}")
    return unreal.load_asset(f"{ANIMAZIONI}/{nome}{SUFFISSO}"), len(righe)


def misura_clip(anim, fps=30):
    """Velocita' del piede in appoggio rispetto alla radice: e' la velocita' a cui il robot deve avanzare per non pattinare."""
    o = unreal.AnimPoseEvaluationOptions()
    o.set_editor_property("evaluation_type", unreal.AnimDataEvalType.RAW)
    n = max(2, int(anim.get_play_length() * fps))
    P = {b: [] for b in ("root", "pelvis", "head", "foot_l", "foot_r", "ball_l", "ball_r", "hand_l", "hand_r", "thigh_l", "calf_l")}
    for i in range(n):
        p = unreal.AnimPoseExtensions.get_anim_pose_at_time(anim, i / fps, o)
        for b in P:
            P[b].append(unreal.AnimPoseExtensions.get_bone_pose(p, b, W).translation)
    v = []
    for l in "lr":
        b = P["ball_" + l]
        zmin = min(q.z for q in b)
        for i in range(1, n):
            if b[i].z < zmin + 1.5 and b[i - 1].z < zmin + 1.5:
                d = (b[i] - P["root"][i]) - (b[i - 1] - P["root"][i - 1])
                v.append((d.x ** 2 + d.y ** 2) ** .5 * fps)
    v.sort()
    return {"secondi": round(anim.get_play_length(), 2), "piede_cms": round(v[len(v) // 2], 1) if v else None,
            "radice_cms": round((P["root"][-1] - P["root"][0]).length() / anim.get_play_length(), 1),
            "punta_z": [round(min(q.z for l in "lr" for q in P["ball_" + l]), 1), round(max(q.z for l in "lr" for q in P["ball_" + l]), 1)],
            "bacino_z": round(sum(q.z for q in P["pelvis"]) / n, 1), "coscia_cm": round((P["thigh_l"][0] - P["calf_l"][0]).length(), 2),
            "testa_bacino_cm": round((P["head"][0] - P["pelvis"][0]).length(), 2), "mani_larghezza_cm": round(min((P["hand_l"][i] - P["hand_r"][i]).length() for i in range(n)), 1)}


def regola_blendspace():
    """Ogni campione del blend space va alla velocita' misurata sul suo piede; l'asse li contiene tutti. Torna la corsa in avanti."""
    bs = unreal.load_asset(f"{ANIMAZIONI}/{BLENDSPACE}{SUFFISSO}")
    letti = list(bs.get_editor_property("sample_data"))
    prima = [(c.get_editor_property("animation").get_name(), c.get_editor_property("sample_value").x, c.get_editor_property("sample_value").y) for c in letti]
    livelli = sorted({round(y) for _, _, y in prima if y > 1})
    nuovi, misure = {}, {}
    for liv in livelli:                                    # velocita' della clip in avanti (direzione 0) di ogni livello
        a = next(c.get_editor_property("animation") for c in letti if round(c.get_editor_property("sample_value").y) == liv and abs(c.get_editor_property("sample_value").x) < 1)
        misure[a.get_name()] = misura_clip(a)
        nuovi[liv] = misure[a.get_name()]["radice_cms"]     # la radice della clip: e' il suo avanzare vero (piede del manichino: stesso rapporto)
    campioni = []
    for c in letti:
        v = c.get_editor_property("sample_value")
        c.get_editor_property("animation").set_editor_property("force_root_lock", True)
        if v.y > 1:
            c.set_editor_property("sample_value", unreal.Vector(v.x, nuovi[round(v.y)], 0))
        campioni.append(c)
    assi = list(bs.get_editor_property("blend_parameters"))
    assi[1].set_editor_property("max", float(int(max(nuovi.values())) + 1))      # arrotondato in su: un campione oltre il massimo anche di 0,00001 viene scartato e la corsa suona la camminata
    assi[1].set_editor_property("snap_to_grid", False)       # con la griglia il campione si sposta e il piede pattina
    bs.set_editor_property("blend_parameters", assi)
    bs.set_editor_property("sample_data", campioni)
    eal.save_directory(ANIMAZIONI, only_if_is_dirty=False, recursive=True)
    dopo = [(c.get_editor_property("animation").get_name(), c.get_editor_property("sample_value").x, round(c.get_editor_property("sample_value").y, 1)) for c in bs.get_editor_property("sample_data")]
    return (min(nuovi.values()), max(nuovi.values())), {"prima": prima, "dopo": dopo, "misure": misure}


async def togli_ik_piedi(abp):
    """L'Animation Blueprint del manichino passa la posa a un Control Rig (CR_Mannequin_FootIK) che riposiziona i piedi
    con le proporzioni di un umano: sul robot divarica le gambe e gira le suole. Si scollega: la posa va dritta all'uscita.
    """
    percorso = abp.get_path_name()
    letto = await call_tool("AnimBlueprintToolset.AnimBlueprintDslToolset.Read", assetPath=percorso, scope="AnimGraph")
    righe = letto["dsl"].split("\n")
    rig = [r for r in righe if "`ControlRig`" in r]
    if not rig:
        return "gia tolto"
    await call_tool("AnimBlueprintToolset.AnimBlueprintDslToolset.Edit", assetPath=percorso, scope="AnimGraph",
                    revision=letto["revision"], edits=[
                        {"oldString": rig[0] + "\n", "newString": ""},
                        {"oldString": ":`Result` ControlRig_0", "newString": ":`Result` Slot_0"}])
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_asset(percorso.split(".")[0], only_if_is_dirty=False)
    return "tolto"


def personaggio(abp, passo):
    """Pawn suo: figlio del personaggio in terza persona del template, con la nostra mesh e le nostre animazioni."""
    p = f"{BASE}/BP_{NOME}"
    if eal.does_asset_exist(p):                              # gia' usato dal GameMode: si ritocca, non si cancella
        bp = unreal.load_asset(p)
    else:
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(TERZA_PERSONA).generated_class())
        bp = crea(f"BP_{NOME}", BASE, unreal.Blueprint, f)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    h = {str(L.get_variable_name(L.get_data(x))): x for x in sds.k2_gather_subobject_data_for_blueprint(bp)}
    obj = lambda n: L.get_object_for_blueprint(L.get_data(h[n]), bp)
    mesh = obj("Mesh")
    mesh.set_editor_property("skeletal_mesh_asset", unreal.load_asset(MESH))
    mesh.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_BLUEPRINT)
    mesh.set_editor_property("anim_class", abp.generated_class())
    mesh.set_editor_property("relative_location", unreal.Vector(0, 0, -CAPSULA_MEZZA_ALTEZZA))
    capsula = obj("CapsuleComponent")
    capsula.set_editor_property("capsule_half_height", CAPSULA_MEZZA_ALTEZZA)
    capsula.set_editor_property("capsule_radius", CAPSULA_RAGGIO)
    obj("CharacterMovement").set_editor_property("max_walk_speed", passo[0])
    braccio = obj("CameraBoom")
    braccio.set_editor_property("target_arm_length", BRACCIO_CAMERA)
    braccio.set_editor_property("socket_offset", unreal.Vector(0, 0, ALTEZZA_CAMERA))
    braccio.set_editor_property("target_offset", unreal.Vector(0, 0, 0))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_asset(p, only_if_is_dirty=False)
    return bp


def game_mode_e_livello(bp):
    """GameMode suo e livello di prova copiato da quello del template (rampe, gradini, pareti)."""
    p = f"{BASE}/BP_GameMode{NOME}"
    if not eal.does_asset_exist(p):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset(GM_TEMPLATE).generated_class())
        crea(f"BP_GameMode{NOME}", BASE, unreal.Blueprint, f)
    gm = unreal.load_asset(p)
    unreal.get_default_object(gm.generated_class()).set_editor_property("default_pawn_class", bp.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(gm)
    eal.save_asset(p, only_if_is_dirty=False)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not eal.does_asset_exist(MAPPA):
        eal.duplicate_asset(MAPPA_ORIGINE, MAPPA)
        eal.save_asset(MAPPA, only_if_is_dirty=False)
    les.load_level(MAPPA)
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings() \
        .set_editor_property("default_game_mode", gm.generated_class())
    les.save_current_level()


async def corsa(passo):
    """Shift tenuto = corsa; le due velocita' sono quelle delle clip."""
    cart, ia = f"/Game/{PROGETTO}/Input", f"/Game/{PROGETTO}/Input/IA_Corri"
    if not eal.does_asset_exist(ia):
        crea("IA_Corri", cart, unreal.InputAction, unreal.InputAction_Factory())
        eal.save_asset(ia, only_if_is_dirty=False)
        imc = unreal.load_asset("/Game/Input/IMC_Default")
        tasto = unreal.Key()
        tasto.import_text("LeftShift")
        imc.map_key(unreal.load_asset(ia), tasto)
        eal.save_asset("/Game/Input/IMC_Default", only_if_is_dirty=False)
    vel = "(set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) {})"
    await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=f"{BASE}/BP_{NOME}", scope="",
                    dsl=f"(event `EnhancedInput|{ia}`\n  (:`Started` {vel.format(passo[1])})\n  (:`Completed` {vel.format(passo[0])}))")
    await call_tool("BlueprintToolsets.BlueprintToolset.CompileBlueprint", blueprint={"refPath": unreal.load_asset(f"{BASE}/BP_{NOME}").get_path_name()})
    eal.save_asset(f"{BASE}/BP_{NOME}", only_if_is_dirty=False)


def suola(anim, mesh, ossa=("foot_l", "foot_r"), passi=12):
    o = unreal.AnimPoseEvaluationOptions()
    o.set_editor_property("evaluation_type", unreal.AnimDataEvalType.RAW)
    rif = unreal.load_asset(mesh).skeleton.get_reference_pose()
    X = unreal.AnimPoseExtensions
    r = {}
    for osso in ossa:
        q0 = rif.get_ref_bone_pose(osso, W).rotation
        v = []
        for i in range(passi):
            q = X.get_bone_pose(X.get_anim_pose_at_time(anim, anim.get_play_length() * i / passi, o), osso, W).rotation
            su = (q * q0.inversed()).rotate_vector(unreal.Vector(0, 0, 1))
            v.append(round(unreal.MathLibrary.deg_acos(max(-1, min(1, su.z))), 1))
        r[osso] = [min(v), max(v)]
    return r


def spalla(anim, mesh, passi=16):
    """Quanto la spalla si sposta rispetto al busto (spine_03) contro la posa di riposo, in cm: in un robot rigido deve restare 0."""
    o = unreal.AnimPoseEvaluationOptions()
    o.set_editor_property("evaluation_type", unreal.AnimDataEvalType.RAW)
    X = unreal.AnimPoseExtensions
    rif = unreal.load_asset(mesh).skeleton.get_reference_pose()
    loc = lambda b, s: b.rotation.inversed().rotate_vector(s.translation - b.translation)
    r = {}
    for osso in ("upperarm_l", "upperarm_r"):
        p0 = loc(rif.get_ref_bone_pose("spine_03", W), rif.get_ref_bone_pose(osso, W))
        v = 0
        for i in range(passi):
            p = X.get_anim_pose_at_time(anim, anim.get_play_length() * i / passi, o)
            v = max(v, (loc(X.get_bone_pose(p, "spine_03", W), X.get_bone_pose(p, osso, W)) - p0).length())
        r[osso] = round(v, 2)
    return r


def altezza_piedi(anim, mesh, passi=24):
    """Quota della caviglia e della punta sopra quella di riposo, minimo e massimo nella clip (cm)."""
    o = unreal.AnimPoseEvaluationOptions()
    o.set_editor_property("evaluation_type", unreal.AnimDataEvalType.RAW)
    X = unreal.AnimPoseExtensions
    rif = unreal.load_asset(mesh).skeleton.get_reference_pose()
    r = {}
    for osso in ("foot_l", "foot_r", "ball_l", "ball_r"):
        z = [X.get_bone_pose(X.get_anim_pose_at_time(anim, anim.get_play_length() * i / passi, o), osso, W).translation.z - rif.get_ref_bone_pose(osso, W).translation.z for i in range(passi)]
        r[osso] = [round(min(z), 2), round(max(z), 2)]
    return r


def controllo_retarget():
    """Misure e verdetto. Soglie dal robot approvato, da tarare sui prossimi: spalla 0,1 cm; suola entro 0,5 gradi dal manichino; piede a terra entro 1,5 cm;
    piede in appoggio contro avanzamento: stesso rapporto del manichino, scarto 5%."""
    e, rossi = {}, []
    for n, orig, terra in (("MM_Idle", "MM_Idle", True), ("MF_Unarmed_Walk_Fwd", "Walk/MF_Unarmed_Walk_Fwd", True), ("MF_Unarmed_Jog_Fwd", "Jog/MF_Unarmed_Jog_Fwd", True),
                           ("MM_Jump", "Jump/MM_Jump", False), ("MM_Fall_Loop", "Jump/MM_Fall_Loop", False)):
        a, o = unreal.load_asset(f"{ANIMAZIONI}/{n}{SUFFISSO}"), unreal.load_asset(ANIM_MANNY + orig)
        if not a or not o:
            rossi.append(f"{n}: clip mancante")
            continue
        r = e[n] = {"suola": suola(a, MESH), "suola_manichino": suola(o, MANNY), "spalla_cm": spalla(a, MESH), "piedi_cm": altezza_piedi(a, MESH)}
        if max(r["spalla_cm"].values()) > .1:
            rossi.append(f"{n}: la spalla scorre di {max(r['spalla_cm'].values())} cm")
        d = max(abs(x - y) for p in r["suola"] for x, y in zip(r["suola"][p], r["suola_manichino"][p]))
        if d > .5:
            rossi.append(f"{n}: suola diversa dal manichino di {d:.1f} gradi")
        if terra and max(abs(v[0]) for v in r["piedi_cm"].values()) > 1.5:
            rossi.append(f"{n}: piede a {r['piedi_cm']} cm da terra")
        if "Walk" in n or "Jog" in n:
            q, w = misura_clip(a), misura_clip(o)
            r["piede_su_avanzamento"] = [round(x["piede_cms"] / x["radice_cms"], 3) for x in (q, w)]
            if abs(r["piede_su_avanzamento"][0] - r["piede_su_avanzamento"][1]) > .05:
                rossi.append(f"{n}: il piede pattina, {r['piede_su_avanzamento']}")
    return e, rossi


def controllo_miscela():
    """Alle due velocita' del personaggio deve suonare la sua clip, al 100%: si chiede al blend space, non ci si fida dei campioni."""
    bs = unreal.load_asset(f"{ANIMAZIONI}/{BLENDSPACE}{SUFFISSO}")
    campioni, e, rossi = list(bs.get_editor_property("sample_data")), {}, []
    vel = sorted({round(c.get_editor_property("sample_value").y, 1) for c in campioni if c.get_editor_property("sample_value").y > 1})
    for v, atteso in zip((vel[0], vel[-1]), ("Walk", "Jog")):
        pesi = {campioni[w.get_editor_property("sample_index")].get_editor_property("animation").get_name(): round(w.get_editor_property("sample_weight"), 2)
                for w in bs.get_sample_weights_at_position(unreal.Vector(0, v, 0))}
        e[v] = pesi
        if sum(p for n, p in pesi.items() if atteso in n) < .95:
            rossi.append(f"a {v} cm/s non suona la clip {atteso}: {pesi}")
    return e, rossi


def chiudi(e):
    e["misure"], e["rossi"] = controllo_retarget()
    e["miscela"], r = controllo_miscela()
    e["rossi"] += r
    e["verde"] = not e["rossi"]
    os.makedirs(os.path.dirname(ESITO), exist_ok=True)
    with open(ESITO, "w", encoding="utf-8") as f:
        json.dump(e, f, indent=1, default=str)
    return e


async def anima(e):
    abp, e["animazioni_convertite"] = await converti_animazioni()
    passo, _ = regola_blendspace()
    e["camminata_corsa_cms"] = passo
    e["ik_piedi"] = await togli_ik_piedi(abp)
    bp = personaggio(abp, passo)
    await corsa(passo)
    return bp


async def rifai():
    """Dopo una modifica al retargeter."""
    e = {"clavicole": corpo_rigido(unreal.load_asset(f"{RETARGET}/RTG_Manny{SUFFISSO}"))}
    await anima(e)
    return chiudi(e)


async def personaggio_completo():
    e = importa()
    e["slot_materiale"] = materiale()
    await retargeter()
    bp = await anima(e)
    game_mode_e_livello(bp)
    return chiudi(e)
