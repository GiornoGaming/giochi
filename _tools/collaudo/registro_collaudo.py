"""
Registro di collaudo: il componente che fa scrivere al gioco, nel suo log, cio' che serve a giudicare un'azione
(scheda _docs/metodo/07_interazione.md). E' la parte Unreal di _tools/collaudo/collaudo_azione.py.

Parallelo VFX: e' un "witness" in scena. Invece di guardare il playblast e dire "mi pare che scivoli", ogni fotogramma
il gioco scrive posizione, ossa e stato, e un programma fa i conti. Stesso schema delle righe AUDIO del log (analisi_giro.py).

Cosa crea (editor aperto, finestra di gioco chiusa, via MCP):
    /Game/Collaudo/BPC_RegistroCollaudo   componente Blueprint, riusabile in ogni progetto.
Il componente dorme finche' il gioco non parte con -CollaudoAzione sulla riga di comando. Da sveglio, a ogni fotogramma scrive
    COLLAUDO f t=.. p=.. r=.. v=.. terra=.. coll=.. mont=.. pen=.. | osso=X=.. Y=.. Z=.. | ...
e, quando succedono:
    COLLAUDO tasto C t=..        un tasto della lista TASTI appena premuto (lo legge dal controller: non tocca l'input del gioco)
    COLLAUDO punto 3 t=..        tasto F: il personaggio e' stato portato al punto di prova n. 3 (-CollaudoPunti=x:y:yaw/x:y:yaw/...)
    COLLAUDO vista 1 t=..        tasto Invio: vista sulla camera fissa 1 o 2 (-CollaudoCamere=x:y:z:pitch:yaw/...), 0 = camera del gioco
"pen" dice, per ogni segmento di SEGMENTI, se l'asse dell'arto attraversa la mesh dell'oggetto (-CollaudoOggetto=NomeAttore):
un arto il cui asse e' dentro l'oggetto lo compenetra di almeno il suo raggio.

Uso:
    exec(open(r"D:/ai/GIOCHI/_tools/collaudo/registro_collaudo.py", encoding="utf-8").read())
    await costruisci()                        # crea o riscrive il componente
    aggancia("/Game/.../BP_Personaggio")      # lo aggiunge al personaggio (una volta)
    prepara(r"<gioco>/07_progetti/unreal/collaudo/azione_<nome>.json")   # col livello di prova aperto: punti, camere, aggancio
Mai salvare con una finestra di gioco aperta: le tre funzioni si rifiutano se ne trovano una.
"""
import json
import math
import os
import subprocess

import unreal

BPC = "/Game/Collaudo/BPC_RegistroCollaudo"
OSSA = ["pelvis", "spine_03", "head", "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r", "foot_r", "ball_r",
        "upperarm_l", "lowerarm_l", "hand_l", "upperarm_r", "lowerarm_r", "hand_r"]
SEGMENTI = [("pelvis", "spine_03"), ("spine_03", "head"), ("thigh_l", "calf_l"), ("calf_l", "foot_l"), ("thigh_r", "calf_r"),
            ("calf_r", "foot_r"), ("upperarm_l", "lowerarm_l"), ("lowerarm_l", "hand_l"), ("upperarm_r", "lowerarm_r"),
            ("lowerarm_r", "hand_r")]
TASTI = ["C", "E", "SpaceBar", "W", "A", "S", "D"]      # tasti di gioco di cui si scrive la pressione
TASTO_PUNTO, TASTO_VISTA = "F", "Enter"                  # tasti del collaudo: prossimo punto di prova, prossima vista

_eal = unreal.EditorAssetLibrary


def _gioco_aperto():
    """True se c'e' una finestra di gioco (-game) su questo progetto: in quel caso non si salva."""
    prog = os.path.basename(unreal.Paths.get_project_file_path()).lower()
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "Get-CimInstance Win32_Process -Filter \"Name like 'UnrealEditor%'\" | ForEach-Object { $_.CommandLine }"],
                           capture_output=True, text=True, timeout=30, creationflags=0x08000000).stdout
    except Exception:
        return False
    return any(prog in riga.lower() and " -game" in riga.lower() for riga in r.splitlines())


def _rifiuta_se_gioco():
    if _gioco_aperto():
        raise RuntimeError("finestra di gioco aperta su questo progetto: si chiude prima di salvare nell'editor (regola 14)")
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
        raise RuntimeError("PIE aperto: si ferma prima di scrivere il componente")


def _k(nome):
    return "(struct :`KeyName` \"" + nome + "\")"


def _dsl():
    S = "`KismetStringLibrary.Concat_StrStr`"
    def cat(*pezzi):
        r = pezzi[0]
        for p in pezzi[1:]:
            r = f"({S} {r} {p})"
        return r
    stampa = lambda testo: f"(`KismetSystemLibrary.PrintString` :`InString` {testo} :`bPrintToScreen` false :`bPrintToLog` true)"
    tempo = "(`KismetStringLibrary.Conv_DoubleToString` (`GameplayStatics.GetTimeSeconds`))"
    vs = lambda v: f"(`KismetStringLibrary.Conv_VectorToString` {v})"
    numeri = lambda testo, sep, pref, quanti: (
        f"(for (_{pref}s _{pref}i) (`KismetStringLibrary.ParseIntoArray` {testo} \"{sep}\" true)\n" +
        "".join(f"          (if (== _{pref}i {i}) (set `self.T{i}` (`KismetStringLibrary.Conv_StringToDouble` _{pref}s)))\n" for i in range(quanti)) +
        "        )")
    camera = lambda n: (
        f"      (for (_c{n}s _c{n}i) (`KismetStringLibrary.ParseIntoArray` _cam \"/\" true)\n"
        f"        (if (== _c{n}i {n - 1})\n"
        f"        {numeri(f'_c{n}s', ':', f'k{n}', 5)}\n"
        f"        (bind _sp{n} (`|SpawnActorFromClass` :`Class` \"/Script/Engine.CameraActor\" :`SpawnTransform` "
        "(`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` (`self.T0`) (`self.T1`) (`self.T2`)) "
        "(`KismetMathLibrary.MakeRotator` 0.0 (`self.T3`) (`self.T4`)) (1 1 1))))\n"
        f"        (set `self.Cam{n}` _sp{n})))\n")

    inizio = (
        "(event `self.ReceiveBeginPlay`\n"
        "  ; generato da _tools/collaudo/registro_collaudo.py: dorme senza -CollaudoAzione sulla riga di comando\n"
        "  (bind _cl (`KismetSystemLibrary.GetCommandLine`))\n"
        "  (if (`KismetStringLibrary.Contains` _cl \"-CollaudoAzione\")\n"
        "    (bind _own (`self.GetOwner`))\n"
        "    (for _c (`Actor.K2_GetComponentsByClass` _own \"/Script/Engine.SkeletalMeshComponent\")\n"
        "      (bind (_sk _skok) (cast `SkeletalMeshComponent` _c :!pure true))\n"
        "      (if (and (== (`KismetSystemLibrary.GetObjectName` _c) (`self.NomeCorpo`)) (`SceneComponent.DoesSocketExist` _sk \"foot_l\"))\n"
        "        (set `self.Corpo` _sk)))\n"
        "    (if (not (`KismetSystemLibrary.IsValid` (`self.Corpo`)))\n"
        "      (for _c2 (`Actor.K2_GetComponentsByClass` _own \"/Script/Engine.SkeletalMeshComponent\")\n"
        "        (bind (_sk2 _sk2ok) (cast `SkeletalMeshComponent` _c2 :!pure true))\n"
        "        (if (and (not (`KismetSystemLibrary.IsValid` (`self.Corpo`))) (`SceneComponent.DoesSocketExist` _sk2 \"foot_l\"))\n"
        "          (set `self.Corpo` _sk2))))\n"
        "    (bind (_ogg _oggok) (`KismetSystemLibrary.ParseParamValue` _cl \"CollaudoOggetto=\"))\n"
        "    (if _oggok\n"
        "      (bind _tutti (`GameplayStatics.GetAllActorsOfClass` \"/Script/Engine.Actor\"))\n"
        "      (for _a _tutti\n"
        "        (if (== (`KismetSystemLibrary.GetObjectName` _a) _ogg)\n"
        "          (bind (_pr _prok) (cast `PrimitiveComponent` (`Actor.GetComponentByClass` _a \"/Script/Engine.StaticMeshComponent\") :!pure true))\n"
        "          (set `self.Bersaglio` _pr))))\n"
        "    (bind (_pti _ptiok) (`KismetSystemLibrary.ParseParamValue` _cl \"CollaudoPunti=\"))\n"
        "    (set `self.PuntiTesto` _pti)\n"
        "    (bind (_cam _camok) (`KismetSystemLibrary.ParseParamValue` _cl \"CollaudoCamere=\"))\n"
        "    (if _camok\n" + camera(1) + camera(2) + "    )\n"
        "    (if (`KismetSystemLibrary.IsValid` (`self.Corpo`))\n"
        "      (set `self.Attivo` true)\n"
        "      " + stampa(cat("\"COLLAUDO inizio corpo=\"", "(`KismetSystemLibrary.GetObjectName` (`self.Corpo`))", "\" oggetto=\"",
                              "(`KismetSystemLibrary.GetObjectName` (`self.Bersaglio`))", "\" punti=\"", "(`self.PuntiTesto`)",
                              "\" ossa=" + ",".join(OSSA) + " segmenti=" + ",".join(a + "-" + b for a, b in SEGMENTI) + "\"")) + "\n"
        "      (else " + stampa("\"COLLAUDO errore: nessun corpo con l'osso foot_l\"") + "))))\n")

    osso = lambda n: f"(`SceneComponent.GetSocketLocation` (`self.Corpo`) \"{n}\")"
    tracce = "".join(
        f"      (bind (_hl{i} _hn{i} _bn{i} _oh{i} _r{i}) (`PrimitiveComponent.K2_LineTraceComponent` :`self` (`self.Bersaglio`) "
        f":`TraceStart` {osso(a)} :`TraceEnd` {osso(b)} :`bTraceComplex` true :`bShowTrace` false :`bPersistentShowTrace` false))\n"
        f"      (set `self.Pen` ({S} (`self.Pen`) (select `bool` _r{i} :`true` \"1\" :`false` \"0\")))\n"
        for i, (a, b) in enumerate(SEGMENTI))
    riga = cat("\"COLLAUDO f t=\"", tempo, "\" p=\"", vs("(`Actor.K2_GetActorLocation` _own)"),
               "\" r=\"", "(`KismetStringLibrary.Conv_RotatorToString` (`Actor.K2_GetActorRotation` _own))",
               "\" v=\"", vs("(`Actor.GetVelocity` _own)"),
               "\" terra=\"", "(`KismetStringLibrary.Conv_BoolToString` (`NavMovementComponent.IsMovingOnGround` (`Character.CharacterMovement` _ch)))",
               "\" coll=\"", "(`KismetStringLibrary.Conv_BoolToString` (`Actor.GetActorEnableCollision` _own))",
               "\" mont=\"", "(`KismetSystemLibrary.GetObjectName` (`AnimInstance.GetCurrentActiveMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Corpo`))))",
               "\" pen=\"", "(`self.Pen`)",
               *[x for n in OSSA for x in (f"\" | {n}=\"", vs(osso(n)))])
    tasti = "".join(f"    (if (`PlayerController.WasInputKeyJustPressed` _pc {_k(t)})\n      {stampa(cat(chr(34) + 'COLLAUDO tasto ' + t + ' t=' + chr(34), tempo))})\n"
                    for t in TASTI)
    tick = (
        "(event `self.ReceiveTick`\n  (params (DeltaSeconds))\n"
        "  (if (`self.Attivo`)\n"
        "    (bind _pc (`GameplayStatics.GetPlayerController` 0))\n"
        "    (bind _own (`self.GetOwner`))\n"
        "    (bind (_ch _chok) (cast `Character` _own :!pure true))\n" + tasti +
        f"    (if (`PlayerController.WasInputKeyJustPressed` _pc {_k(TASTO_PUNTO)})\n"
        "      (for (_ps _pi) (`KismetStringLibrary.ParseIntoArray` (`self.PuntiTesto`) \"/\" true)\n"
        "        (if (== _pi (`self.Indice`))\n"
        "        " + numeri("_ps", ":", "p", 3) + "\n"
        "          (`Actor.K2_SetActorLocationAndRotation` :`self` _own :`NewLocation` (`KismetMathLibrary.MakeVector` (`self.T0`) (`self.T1`) (.z (`Actor.K2_GetActorLocation` _own))) "
        ":`NewRotation` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.T2`)) :`bSweep` false :`bTeleport` true)\n"
        "          (`Controller.SetControlRotation` :`self` _pc :`NewRotation` (`KismetMathLibrary.MakeRotator` 0.0 -15.0 (`self.T2`)))\n"
        "          " + stampa(cat("\"COLLAUDO punto \"", "(`KismetStringLibrary.Conv_IntToString` _pi)", "\" t=\"", tempo)) + "))\n"
        "      (set `self.Indice` (+ (`self.Indice`) 1)))\n"
        f"    (if (`PlayerController.WasInputKeyJustPressed` _pc {_k(TASTO_VISTA)})\n"
        "      (set `self.Vista` (mod (+ (`self.Vista`) 1) 3))\n"
        "      (if (== (`self.Vista`) 1) (`PlayerController.SetViewTargetWithBlend` :`self` _pc :`NewViewTarget` (`self.Cam1`) :`BlendTime` 0.0)\n"
        "        (elif (== (`self.Vista`) 2) (`PlayerController.SetViewTargetWithBlend` :`self` _pc :`NewViewTarget` (`self.Cam2`) :`BlendTime` 0.0)\n"
        "          (else (`PlayerController.SetViewTargetWithBlend` :`self` _pc :`NewViewTarget` _own :`BlendTime` 0.0))))\n"
        "      " + stampa(cat("\"COLLAUDO vista \"", "(`KismetStringLibrary.Conv_IntToString` (`self.Vista`))", "\" t=\"", tempo)) + ")\n"
        "    (set `self.Pen` \"\")\n"
        "    (if (`KismetSystemLibrary.IsValid` (`self.Bersaglio`))\n" + tracce + "    )\n"
        "    " + stampa(riga) + "))\n")
    return inizio + tick


async def costruisci():
    """Crea (o riscrive) BPC_RegistroCollaudo, lo compila e lo salva. Restituisce avvisi ed errori del compilatore."""
    _rifiuta_se_gioco()
    rif = {"refPath": BPC + "." + BPC.rsplit("/", 1)[1]}
    if not _eal.does_asset_exist(BPC):
        await call_tool("BlueprintToolsets.BlueprintToolset.Create", folderPath=BPC.rsplit("/", 1)[0],
                        assetName=BPC.rsplit("/", 1)[1], assetType={"refPath": "/Script/Engine.ActorComponent"})
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([unreal.load_asset(BPC)])   # lavoro visibile
    bp = unreal.load_asset(BPC)
    presenti = [str(v) for v in unreal.BlueprintEditorLibrary.list_member_variable_names(bp)] if hasattr(unreal.BlueprintEditorLibrary, "list_member_variable_names") else []
    variabili = [("Attivo", "Boolean", None), ("NomeCorpo", "String", "Body"), ("Corpo", "SkeletalMeshComponent Object Reference", None),
                 ("Bersaglio", "PrimitiveComponent Object Reference", None), ("PuntiTesto", "String", None), ("Pen", "String", None),
                 ("Indice", "Integer", None), ("Vista", "Integer", None), ("Cam1", "Actor Object Reference", None),
                 ("Cam2", "Actor Object Reference", None)] + [(f"T{i}", "Float", None) for i in range(5)]
    for nome, tipo, default in variabili:
        if nome in presenti:
            continue
        opz = {"category": "Collaudo"}
        if default is not None:
            opz["defaultValue"] = default
        await call_tool("BlueprintToolsets.BlueprintToolset.AddVariable", blueprint=rif, variableName=nome, typeName=tipo, options=opz)
    await call_tool("BlueprintToolsets.BlueprintToolset.SetVariableInstanceEditable", blueprint=rif, variableName="NomeCorpo", bInstanceEditable=True)
    r = await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=BPC, scope="", dsl=_dsl())
    c = await call_tool("BlueprintToolsets.BlueprintToolset.CompileBlueprint", blueprint=rif)
    _eal.save_asset(BPC, only_if_is_dirty=False)
    avvisi = [a for a in (r.get("warnings") or [])] if isinstance(r, dict) else [str(r)[:400]]
    return {"asset": BPC, "avvisi_scrittura": avvisi[:12], "compilazione": str(c)[:600]}


def aggancia(personaggio, corpo="Body"):
    """Aggiunge il componente al Blueprint del personaggio (se non c'e' gia') e salva."""
    _rifiuta_se_gioco()
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    SDL = unreal.SubobjectDataBlueprintFunctionLibrary
    bp = unreal.load_asset(personaggio)
    classe = unreal.load_asset(BPC).generated_class()
    handles = sds.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        o = SDL.get_object(SDL.get_data(h))
        if o is not None and o.get_class() == classe:
            return {"personaggio": personaggio, "esito": "c'era gia'"}
    h, err = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=classe, blueprint_context=bp))
    sds.rename_subobject(h, unreal.Text("RegistroCollaudo"))
    SDL.get_object(SDL.get_data(h)).set_editor_property("NomeCorpo", corpo)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    _eal.save_asset(personaggio, only_if_is_dirty=False)
    return {"personaggio": personaggio, "esito": "aggiunto", "errore": str(err)}


# ---------------------------------------------------------------- preparazione di una prova (livello aperto nell'editor)
def _libero(mondo, x, y, z0, raggio, mezza):
    c = unreal.Vector(x, y, z0 + mezza + 3.0)
    h = unreal.SystemLibrary.capsule_trace_single_by_profile(mondo, c, unreal.Vector(c.x, c.y, c.z + 0.1), raggio, mezza - 2.0, "Pawn",
                                                             False, [], unreal.DrawDebugTrace.NONE, True)
    return h is None


def prepara(config):
    """Dalla scheda dell'azione e dal livello aperto: punto di aggancio in coordinate mondo, punti di prova liberi
    (quattro direzioni, e le distanze del raggio di attivazione), due camere fisse (di lato e bassa).
    Scrive <config senza .json>_piano.json, che collaudo_azione.py legge. Non modifica il livello."""
    cfg = json.load(open(config, encoding="utf-8"))
    scheda = json.load(open(cfg["scheda"], encoding="utf-8"))
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    mondo = ues.get_editor_world()
    if cfg["mappa"].rsplit("/", 1)[1] != mondo.get_name():
        raise RuntimeError(f"nell'editor e' aperto {mondo.get_name()}, la prova e' su {cfg['mappa']}")
    o = scheda["oggetto"] if isinstance(scheda["oggetto"], dict) else {"etichetta": scheda["oggetto"]}
    attore = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
              if a.get_actor_label() == o["etichetta"]][0]
    t = attore.get_actor_transform()
    agg = scheda.get("punto_di_aggancio", {})
    locale = o.get("punto_locale") or agg.get("offset_cm") or [0, 0, 0]
    punto = t.transform_location(unreal.Vector(*locale))
    avanti = t.transform_direction(unreal.Vector(*o.get("avanti_locale", [1, 0, 0]))); avanti.z = 0; avanti = avanti.normal()
    cap = punto + avanti * o.get("capsula_avanti", 0.0)
    yaw = math.degrees(math.atan2(avanti.y, avanti.x))
    raggio = float(scheda.get("raggio_cm") or scheda.get("tasto", {}).get("distanza", 100))
    # capsula del personaggio
    pedina = unreal.get_default_object(unreal.load_asset(cfg.get("personaggio") or scheda["personaggio"]).generated_class())
    cc = pedina.get_editor_property("capsule_component")
    r, h = cc.get_unscaled_capsule_radius(), cc.get_unscaled_capsule_half_height()
    terra = unreal.SystemLibrary.line_trace_single(mondo, unreal.Vector(cap.x + avanti.x * 60, cap.y + avanti.y * 60, punto.z + 100),
                                                   unreal.Vector(cap.x + avanti.x * 60, cap.y + avanti.y * 60, punto.z - 300),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [attore], unreal.DrawDebugTrace.NONE, True)
    z0 = terra.to_tuple()[4].z if terra else 0.0

    def cerca(dist, gradi0):
        """Punto libero a `dist` dalla capsula di aggancio, partendo dalla direzione gradi0 (0 = davanti) e girando."""
        for d in [0, 15, -15, 30, -30, 45, -45, 60, -60, 90, -90, 120, -120, 150, -150, 180]:
            a = math.radians(yaw + gradi0 + d)
            x, y = cap.x + math.cos(a) * dist, cap.y + math.sin(a) * dist
            if _libero(mondo, x, y, z0, r, h):
                verso = math.degrees(math.atan2(cap.y - y, cap.x - x))
                return {"x": round(x, 1), "y": round(y, 1), "yaw": round(verso, 1), "distanza": round(dist, 1), "direzione": gradi0 + d}
        return None

    punti = []
    for nome, dist, g, parte in (("dentro_davanti", 0.5 * raggio, 0, True), ("dentro_sinistra", 0.5 * raggio, 90, True),
                                 ("dentro_destra", 0.5 * raggio, -90, True), ("dentro_dietro", 0.5 * raggio, 180, True),
                                 ("bordo_dentro", 0.95 * raggio, 0, True), ("bordo_fuori", 1.10 * raggio, 0, False),
                                 ("doppio", 2.0 * raggio, 0, False)):
        p = cerca(dist, g)
        if p:
            p.update({"nome": nome, "deve_partire": parte}); punti.append(p)
    # camere fisse: di lato (altezza del bacino) e bassa davanti; accorciate se un muro e' in mezzo
    def camera(nome, gradi, dist, alt):
        a = math.radians(yaw + gradi)
        mira = unreal.Vector(cap.x, cap.y, z0 + 60.0)
        pos = unreal.Vector(cap.x + math.cos(a) * dist, cap.y + math.sin(a) * dist, z0 + alt)
        hit = unreal.SystemLibrary.line_trace_single(mondo, mira, pos, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [attore],
                                                     unreal.DrawDebugTrace.NONE, True)
        if hit:
            k = max(0.3, hit.to_tuple()[2] - 0.08)
            pos = mira + (pos - mira) * k
        d = mira - pos
        return {"nome": nome, "x": round(pos.x, 1), "y": round(pos.y, 1), "z": round(pos.z, 1),
                "pitch": round(math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), 1), "yaw": round(math.degrees(math.atan2(d.y, d.x)), 1)}
    piano = {
        "config": config.replace("\\", "/"), "livello": mondo.get_path_name().split(".")[0],
        "oggetto": {"etichetta": o["etichetta"], "nome": attore.get_name(),
                    "collisione": any(c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION
                                      for c in attore.get_components_by_class(unreal.StaticMeshComponent))},
        "aggancio": {"capsula": [round(cap.x, 1), round(cap.y, 1)], "yaw": round(yaw, 1),
                     "punto": [round(punto.x, 1), round(punto.y, 1), round(punto.z, 1)], "pavimento_z": round(z0, 1)},
        "raggio_cm": raggio, "tasto": (scheda["tasto"]["tasto"] if isinstance(scheda.get("tasto"), dict) else scheda.get("tasto", "E")),
        "capsula": {"raggio": r, "mezza_altezza": h}, "punti": punti,
        "camere": [camera("lato", 90, 230, 95), camera("bassa", 25, 210, 30)],
        "criteri": scheda.get("criteri", {}),
    }
    uscita = os.path.splitext(config)[0] + "_piano.json"
    json.dump(piano, open(uscita, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return {"piano": uscita, "punti": [(p["nome"], p["distanza"], p["direzione"]) for p in punti], "aggancio": piano["aggancio"],
            "oggetto": piano["oggetto"], "camere": piano["camere"]}
