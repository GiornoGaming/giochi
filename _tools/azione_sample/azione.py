# Aggiunge al personaggio un'azione presa da un progetto di esempio di Epic (Game Animation Sample o simili):
# retarget, controlli, pose per il foglio, montage e tasto, partendo da un file di configurazione JSON.
# Si esegue nell'editor Unreal aperto, via MCP (execute_python):
#
#   exec(open(r"D:/ai/GIOCHI/_tools/azione_sample/azione.py", encoding="utf-8").read())
#   await prepara(r"<gioco>/07_progetti/unreal/azioni/<azione>.json")   # retarget + controlli + pose per il foglio
#   ... foglio con _tools/animazione/strobo_appoggio.py, ok dell'utente ...
#   await collega(r"<...>.json")                                         # montage, stato ABP, tasto nel personaggio
#
# Prima, con l'editor del gioco aperto o chiuso: _tools/azione_sample/copia_dal_sample.ps1 (copia le clip e le loro
# dipendenze dal progetto di esempio). Regole: nessuna chiave riscritta da Python; il retargeter si sistema alla fonte;
# salvare solo con la finestra di gioco chiusa (i .uasset sono bloccati) e controllare le date dei file.
#
# Parallelo VFX: il retarget e il passaggio di una cache di animazione su un altro rig; il montage e una clip
# "in sovrapposizione" lanciata da un evento sopra lo slot dell'ABP, come un layer di animazione attivato a mano.
import unreal, json, math

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
BEL = unreal.BlueprintEditorLibrary
W = unreal.AnimPoseSpaces.WORLD
OSSA = ["root", "pelvis", "spine_03", "spine_05", "neck_01", "head", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l",
        "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r", "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r",
        "foot_r", "ball_r"]
ref = lambda o: {"refPath": o.get_path_name()}


def leggi(cfg):
    c = json.load(open(cfg, encoding="utf-8"))
    c["_uscita"] = c.get("uscita", cfg.rsplit(".", 1)[0] + "_esito")
    import os; os.makedirs(c["_uscita"], exist_ok=True)
    return c


def destinazione(c, nome):
    return c["cartella"] + "/" + c["prefisso"] + nome


def posa_t(anim, t):
    o = unreal.AnimPoseEvaluationOptions(); o.set_editor_property("evaluation_type", unreal.AnimDataEvalType.RAW)
    return unreal.AnimPoseExtensions.get_anim_pose_at_time(anim, t, o)


def pt(p, b):
    v = unreal.AnimPoseExtensions.get_bone_pose(p, b, W).translation
    return [v.x, v.y, v.z]


# ---------- 1. retarget ----------
async def retarget(c):
    rtg = unreal.load_asset(c["retargeter"]); corpo = unreal.load_asset(c["corpo"]); src = unreal.load_asset(c["mesh_fonte"])
    temp = c["cartella"] + "/_temp"; esito = {}
    for fonte, nome in c["clip"].items():
        a = unreal.load_asset(fonte)
        if a is None: esito[nome] = "manca la fonte: copiarla con copia_dal_sample.ps1"; continue
        if EAL.does_directory_exist(temp): EAL.delete_directory(temp)
        res = await call_tool("IKRigEditor.IKRetargetEvaluationToolset.RunBatchRetargetWithResults", inputs={
            "assetsToRetarget": [{"objectPath": a.get_path_name(), "packageName": fonte, "packagePath": fonte.rsplit("/", 1)[0],
                                  "assetName": a.get_name(), "assetClassPath": {"packageName": "/Script/Engine", "assetName": "AnimSequence"}}],
            "sourceMesh": ref(src), "targetMesh": ref(corpo), "iKRetargetAsset": ref(rtg),
            "suffix": "", "targetPath": temp, "bIncludeReferencedAssets": False, "bOverwriteExistingFiles": True})
        righe = res if isinstance(res, list) else res.get("returnValue", [])
        if not righe or righe[0].get("status") != "Retargeted": esito[nome] = str(righe)[:300]; continue
        nuovo = [q.split(".")[0] for q in EAL.list_assets(temp) if isinstance(unreal.load_asset(q.split(".")[0]), unreal.AnimSequence)][0]
        dest = destinazione(c, nome)
        if EAL.does_asset_exist(dest): EAL.delete_asset(dest)
        EAL.rename_asset(nuovo, dest); EAL.delete_directory(temp)
        # clip usate da uno stato dell'ABP: root bloccato (il root motion si estrae solo dai montage)
        d = unreal.load_asset(dest)
        d.set_editor_property("force_root_lock", nome in c.get("clip_in_stato", []))
        esito[nome] = "ok"
    EAL.save_directory(c["cartella"], only_if_is_dirty=False, recursive=True)
    return esito


# ---------- 2. controlli e pose per il foglio ----------
def scivolata(an):
    """Massimo spostamento orizzontale (cm per fotogramma) di un piede mentre e a terra (sotto 4 cm dal suo minimo)."""
    piede = {"l": [], "r": []}
    for i in range(int(an.get_play_length() * 30)):
        p = posa_t(an, i / 30)
        for s in "lr": piede[s].append(pt(p, "ball_" + s))
    m = 0.0
    for s in "lr":
        zmin = min(q[2] for q in piede[s])
        for q0, q1 in zip(piede[s], piede[s][1:]):
            if q0[2] < zmin + 4 and q1[2] < zmin + 4: m = max(m, math.hypot(q1[0] - q0[0], q1[1] - q0[1]))
    return round(m, 2)


def controlli(c):
    """Per ogni clip: durata uguale, differenza di altezza del bacino, scivolata del piede appoggiato, inclinazione del root."""
    R = {}
    for fonte, nome in c["clip"].items():
        a, d = unreal.load_asset(fonte), unreal.load_asset(destinazione(c, nome))
        if not d: R[nome] = "manca"; continue
        R[nome] = {"scivolata_piede_cm_fonte_guardiano": [scivolata(a), scivolata(d)]}   # deve essere quasi uguale: la differenza la fa il retarget
        R[nome] |= {"durata": [round(a.get_play_length(), 2), round(d.get_play_length(), 2)],
                   "bacino_z_fine": [round(pt(posa_t(a, a.get_play_length()), "pelvis")[2], 1), round(pt(posa_t(d, d.get_play_length()), "pelvis")[2], 1)],
                   "root_z_max": round(max(abs(pt(posa_t(d, i / 30), "root")[2]) for i in range(0, int(d.get_play_length() * 30), 5)), 2)}
    json.dump(R, open(c["_uscita"] + "/controlli.json", "w"), indent=1)
    return R


def pose(c):
    R = {}
    for fonte, nome in c["clip"].items():
        for chi, an in (("fonte", unreal.load_asset(fonte)), ("guardiano", unreal.load_asset(destinazione(c, nome)))):
            if not an: continue
            R.setdefault(nome, {})[chi] = [{o: [round(x, 2) for x in pt(posa_t(an, i / 30), o)] for o in OSSA}
                                           for i in range(int(an.get_play_length() * 30))]
    json.dump(R, open(c["_uscita"] + "/pose.json", "w"))
    return c["_uscita"] + "/pose.json"


async def prepara(cfg):
    c = leggi(cfg)
    R = {"retarget": await retarget(c), "controlli": controlli(c), "pose": pose(c)}
    json.dump(R, open(c["_uscita"] + "/prepara.json", "w"), indent=1)
    return R


# ---------- 3. collegamento: montage, stato dell'ABP, tasto ----------
def montage(c, chiave):
    m = c["montage"][chiave]; dest = c["cartella"] + "/" + m["nome"]
    if EAL.does_asset_exist(dest): EAL.delete_asset(dest)
    f = unreal.AnimMontageFactory()
    f.set_editor_property("source_animation", unreal.load_asset(destinazione(c, m["clip"])))
    f.set_editor_property("target_skeleton", unreal.load_asset(c["corpo"]).skeleton)
    mo = AT.create_asset(m["nome"], c["cartella"], unreal.AnimMontage, f)
    for k, v in (("blend_in", m.get("blend_in", 0.25)), ("blend_out", m.get("blend_out", 0.35))):
        b = mo.get_editor_property(k); b.set_editor_property("blend_time", v); mo.set_editor_property(k, b)
    EAL.save_asset(dest, only_if_is_dirty=False)
    return dest, mo.get_play_length()


async def stato_abp(c):
    """Variabile bool e stato in loop nella macchina a stati dell'ABP, con le due transizioni da/verso lo stato base."""
    s = c.get("stato_abp")
    if not s: return "nessuno"
    abp = unreal.load_asset(c["abp"]); var = s["variabile"]
    if var not in [str(v) for v in BEL.list_member_variable_names(abp)]:
        BEL.add_member_variable(abp, var, BEL.get_basic_type_by_name("bool"))
    BEL.set_blueprint_variable_instance_editable(abp, var, True)
    BEL.compile_blueprint(abp)
    r = await call_tool("AnimBlueprintToolset.AnimBlueprintDslToolset.Read", assetPath=c["abp"], scope=s["macchina"])
    dsl = r["dsl"]; loop = destinazione(c, s["clip"])
    if "(state `" + s["nome"] + "`" not in dsl:
        agg = ("\n  (state `" + s["nome"] + "`\n"
               "    (bind SP_" + s["nome"] + " (`SequencePlayer` :`Sequence` " + loop + "." + loop.rsplit("/", 1)[1] + "))\n"
               "    (bind SR_" + s["nome"] + " (`StateResult` :`Result` SP_" + s["nome"] + ")))\n"
               "  (transition `" + s["da"] + "` `" + s["nome"] + "` :`CrossfadeDuration` 0.2 :`BlendMode` Cubic (rule (`self." + var + "`)))\n"
               "  (transition `" + s["nome"] + "` `" + s["da"] + "` :`CrossfadeDuration` 0.3 :`BlendMode` Cubic (rule (not (`self." + var + "`)))))\n")
        dsl = dsl.rstrip(); assert dsl.endswith(")"); dsl = dsl[:-1] + agg
        await call_tool("AnimBlueprintToolset.AnimBlueprintDslToolset.Write", assetPath=c["abp"], scope=s["macchina"], dsl=dsl)
    BEL.compile_blueprint(abp); EAL.save_asset(c["abp"], only_if_is_dirty=False)
    return "ok"


def punto_oggetto(c):
    """Dove mettere la capsula: punto locale dell'oggetto, spostato in avanti della distanza bacino-capsula della clip."""
    o = c["oggetto"]
    at = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == o["etichetta"]][0]
    t = at.get_actor_transform()
    p = t.transform_location(unreal.Vector(*o["punto_locale"]))
    av = t.transform_direction(unreal.Vector(*o["avanti_locale"])); av.z = 0; av = av.normal()
    cap = p + av * o.get("capsula_avanti", 0.0)
    return cap, math.degrees(math.atan2(av.y, av.x))


async def tasto(c, durata_uscita, passo_uscita):
    """Tasto: vicino all'oggetto si mette in posizione e parte il montage di entrata; di nuovo il tasto, montage di uscita.
    Durante l'azione: niente collisioni e niente movimento (la capsula resterebbe spinta fuori dall'oggetto).
    Il root motion del Body non arriva alla capsula: l'uscita sposta la capsula con un MoveComponentTo lungo il passo."""
    k = c["tasto"]; cap, yaw = punto_oggetto(c); var = k["variabile"]
    bp = unreal.load_asset(c["personaggio"])
    if var not in [str(v) for v in BEL.list_member_variable_names(bp)]:
        BEL.add_member_variable(bp, var, BEL.get_basic_type_by_name("bool")); BEL.compile_blueprint(bp)
    abpc = c["abp"]; anim = "(`SkeletalMeshComponent.GetAnimInstance` (`self." + c.get("componente_corpo", "Body") + "`))"
    me = "(`self.CharacterMovement`)"; braccio = c.get("braccio_camera", "CameraBoom")
    entra = c["cartella"] + "/" + c["montage"]["entrata"]["nome"]; esce = c["cartella"] + "/" + c["montage"]["uscita"]["nome"]
    sabp = lambda v: ("      (set `" + abpc + "." + c["stato_abp"]["variabile"] + "` _abp " + v + ")\n") if c.get("stato_abp") else ""
    pu = c["montage"]["uscita"]
    dsl = (
        "(event `Key|" + k["tasto"] + "`\n  (params (Key))\n  (:`Pressed`\n"
        "    ; generato da _tools/azione_sample/azione.py\n"
        "    (bind _abp (cast `" + abpc + "` " + anim + "))\n"
        "    (if (`self." + var + "`)\n"
        "      (set `self." + var + "` false)\n" + sabp("false") +
        "      (`AnimInstance.Montage_Play` :`self` " + anim + " :`MontageToPlay` \"" + esce + "." + esce.rsplit("/", 1)[1] + "\" :`InPlayRate` 1.0)\n"
        f"      (`KismetSystemLibrary.Delay` {pu.get('passo_da', 0.6)})\n"
        f"      (`KismetSystemLibrary.MoveComponentTo` :`Component` (`self.CapsuleComponent`) :`TargetRelativeLocation` (`KismetMathLibrary.Add_VectorVector` (`Actor.K2_GetActorLocation` self) (`KismetMathLibrary.Multiply_VectorFloat` (`Actor.GetActorForwardVector` self) {passo_uscita:.1f})) :`TargetRelativeRotation` (`Actor.K2_GetActorRotation` self) :`bEaseOut` true :`bEaseIn` true :`OverTime` {pu.get('passo_durata', 1.9)})\n"
        f"      (`KismetSystemLibrary.Delay` {durata_uscita - pu.get('passo_da', 0.6) - 0.35:.2f})\n"
        "      (if (not (`self." + var + "`))\n"
        "        (`Actor.SetActorEnableCollision` self true)\n"
        "        (set `SpringArmComponent.bDoCollisionTest` (`self." + braccio + "`) true)\n"
        f"        (set `SpringArmComponent.TargetArmLength` (`self.{braccio}`) {k.get('braccio_normale', 380.0)})\n"
        "        (`CharacterMovementComponent.SetMovementMode` :`self` " + me + " :`NewMovementMode` \"MOVE_Walking\")))\n"
        "      (else\n"
        f"        (if (< (`KismetMathLibrary.Vector_Distance2D` (`Actor.K2_GetActorLocation` self) (`KismetMathLibrary.MakeVector` {cap.x:.1f} {cap.y:.1f} 0.0)) {k.get('distanza', 150.0)})\n"
        "          (`CharacterMovementComponent.DisableMovement` " + me + ")\n"
        "          (`Actor.SetActorEnableCollision` self false)\n"
        "          (bind (_x _y _z) (`KismetMathLibrary.BreakVector` (`Actor.K2_GetActorLocation` self)))\n"
        f"          (`Actor.K2_SetActorLocationAndRotation` :`self` self :`NewLocation` (`KismetMathLibrary.MakeVector` {cap.x:.1f} {cap.y:.1f} _z) :`NewRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 {yaw:.1f}) :`bSweep` false :`bTeleport` true)\n"
        "          ; telecamera: il perno del braccio cade dentro l'oggetto e la sonda lo schiaccerebbe nel corpo; si gira davanti di tre quarti\n"
        "          (set `SpringArmComponent.bDoCollisionTest` (`self." + braccio + "`) false)\n"
        f"          (set `SpringArmComponent.TargetArmLength` (`self.{braccio}`) {k.get('braccio_durante', 260.0)})\n"
        f"          (`Controller.SetControlRotation` :`self` (`Pawn.GetController` self) :`NewRotation` (`KismetMathLibrary.MakeRotator` 0.0 -15.0 {yaw + 155:.1f}))\n"
        "          (set `self." + var + "` true)\n" + sabp("true").replace("      (set", "          (set") +
        "          (`AnimInstance.Montage_Play` :`self` " + anim + " :`MontageToPlay` \"" + entra + "." + entra.rsplit("/", 1)[1] + "\" :`InPlayRate` 1.0 :`InTimeToStartMontageAt` " + str(c["montage"]["entrata"].get("inizio", 0.0)) + "))))))\n")
    r = await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=c["personaggio"], scope="", dsl=dsl)
    BEL.compile_blueprint(bp); EAL.save_asset(c["personaggio"], only_if_is_dirty=False)
    avvisi = [a for a in (r.get("warnings") or []) if "not in the written text" not in a] if isinstance(r, dict) else [str(r)[:300]]
    return {"capsula": [round(cap.x, 1), round(cap.y, 1)], "yaw": round(yaw, 1), "avvisi": avvisi}


async def collega(cfg):
    c = leggi(cfg); R = {}
    entra, _ = montage(c, "entrata")
    esce, durata = montage(c, "uscita")
    # uscita: root motion acceso ma usato solo per misurare il passo che fa la capsula
    u = unreal.load_asset(destinazione(c, c["montage"]["uscita"]["clip"]))
    passo = pt(posa_t(u, u.get_play_length() - 0.1), "root")[1] - pt(posa_t(u, 0.0), "root")[1]
    R["montage"] = {entra: "ok", esce: round(durata, 2), "passo_uscita_cm": round(passo, 1)}
    R["stato_abp"] = await stato_abp(c)
    R["tasto"] = await tasto(c, durata, passo)
    json.dump(R, open(c["_uscita"] + "/collega.json", "w"), indent=1)
    return R
