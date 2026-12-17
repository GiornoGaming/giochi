"""
Interfaccia del gioco, costruita a vista nell'editor di Unreal via Python (MCP).

Fonte dello stile: 07_progetti/ui/stile_ui.json (lo stesso file da cui nasce la tavola dei pezzi).
Base (regola 18): struttura di Stack O Bot (un pulsante comune UI_Button, menu, pausa, HUD separati) e,
in piccolo, la divisione a livelli di Lyra (gioco / menu / finestre sopra). UMG puro, senza Common UI.

Pezzi comuni (riusabili):
    Font F_*, texture T_UI_*          font da _libreria/font, texture da 03_texture/ui (icone_ui.py)
    S_StileTesto + DT_StileTesti      il "foglio di stile": una riga per ruolo di testo (font, corpo, colore)
    WBP_Testo                         un testo che prende l'aspetto dal suo ruolo
    WBP_Voce                          il pulsante: stati normale / selezionato / premuto / disabilitato
    WBP_Cursore                       cursore con etichetta e valore (volume, sensibilita')
    WBP_Tasto                         segno del tasto (E / X), tastiera o pad
    WBP_Pannello                      velo scuro morbido dietro un contenuto
Schermate: WBP_Menu, WBP_HUD, WBP_Pausa, WBP_Opzioni, WBP_Fine.
Regia delle schermate: BP_ControllerRegia (chi e' in cima, input, pausa, opzioni salvate in SG_Opzioni).

Regola: un widget gia' usato da altri asset non si cancella e ricrea: si ritocca sul posto (ritocca()).

# DA ADATTARE AL GIOCO: la parte "gameplay" (sezioni 12-16: crediti, HUD collegato al gameplay, contorno,
# aggancio) nasce dal gioco di prova Faro. Prima di usarla collegare:
#   - SC_MASTER: la classe sonora master del gioco (il regolatore del volume scende su tutti i gruppi);
#   - INP: la cartella delle azioni di input (IA_Pausa, IA_Indietro, IMC_Interfaccia) e IMC_Default / IA_Interagisci;
#   - GP e GAMEPLAY_PY: il gameplay con BPC_Interazione e il GameMode che usano WBP_HUD e BP_ControllerRegia;
#   - CREDITI: compilarli da 06_audio/FONTI_LICENZE.md e da 00_design (modelli, suoni, caratteri OFL).

Esecuzione via MCP (editor aperto, finestra di gioco chiusa):
    exec(open(r"...\\ui\\ui_unreal.py", encoding="utf-8").read()); await risorse(); ...   oppure  await tutto()
"""
import json
import os
import unreal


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

GIOCO = "__NOME_GIOCO__"
# cartella del gioco: il progetto Unreal sta in <gioco>/07_progetti/unreal/<Gioco>/ (niente percorsi di macchina nel file)
RADICE = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", "..", ".."))
# font e asset comuni a tutti i giochi: _libreria della cartella madre, cercata risalendo dal gioco
# (un livello per un gioco, due per una prova in _sandbox)
LIBRERIA = next((p for p in (os.path.abspath(os.path.join(RADICE, *[".."] * n, "_libreria")) for n in (1, 2, 3))
                 if os.path.isdir(p)), None)
QUI = os.path.join(RADICE, "07_progetti", "unreal", "ui")
STILE = json.load(open(os.path.join(RADICE, "07_progetti", "ui", "stile_ui.json"), encoding="utf-8"))
UI = f"/Game/{GIOCO}/UI"
FONT = f"{UI}/Font"
TEX = f"{UI}/Texture"
BASE = f"{UI}/Base"           # pezzi comuni
SCH = f"{UI}/Schermate"       # schermate
W = "UMGEditor.WidgetBlueprintEditorSubsystem."
BT = "BlueprintToolsets.BlueprintToolset."

eal = unreal.EditorAssetLibrary
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
wbes = unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem)

FONT_FILE = {  # ruolo del font nel json -> asset Font creato dall'import
    "light": "CormorantGaramond-Light", "medium": "CormorantGaramond-Medium",
    "semibold": "CormorantGaramond-SemiBold", "medium_italic": "CormorantGaramond-MediumItalic",
    "tasti": "AlegreyaSans-Medium",
}


def ref(p):
    if "." not in p.rsplit("/", 1)[1]:
        p = p + "." + p.rsplit("/", 1)[1]
    return {"refPath": p}


def classe_c(p):
    return p + "." + p.rsplit("/", 1)[1] + "_C"


def colore(nome):
    r, g, b, a = STILE["colori"][nome]
    # sRGB del json (come in Photoshop/Nuke con la LUT sRGB) -> lineare, che e' lo spazio di LinearColor in Unreal
    lin = [((c / 255) / 12.92) if (c / 255) <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return unreal.LinearColor(lin[0], lin[1], lin[2], a)


def apri(p):
    aes.open_editor_for_assets([unreal.load_asset(p)])


def salva(p):
    eal.save_asset(p, only_if_is_dirty=False)


def scrivi_esito(nome, dati):
    with open(os.path.join(QUI, "esiti", nome + ".json"), "w", encoding="utf-8") as f:
        json.dump(percorsi_relativi(dati, RADICE), f, indent=1, ensure_ascii=False, default=str)


# --------------------------------------------------------------------------------------------------------
# 1. Risorse: font e texture
async def risorse():
    esito = {}
    tasks = []
    for nome in FONT_FILE.values():
        t = unreal.AssetImportTask()
        t.filename = os.path.join(LIBRERIA, "font", nome + ".ttf")
        t.destination_path = FONT
        t.destination_name = "FF_" + nome.replace("-", "_")
        t.automated = True
        t.replace_existing = True
        t.save = True
        f = unreal.FontFileImportFactory()
        f.set_editor_property("batch_create_font_asset", unreal.BatchCreateFontAsset.YES)
        t.factory = f
        tasks.append(t)
    for nome in ("T_UI_Chiave", "T_UI_Fiamma", "T_UI_Velo", "T_UI_Bagliore"):
        t = unreal.AssetImportTask()
        t.filename = os.path.join(RADICE, "03_texture", "ui", nome + ".png")
        t.destination_path = TEX
        t.automated = True
        t.replace_existing = True
        t.save = True
        tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    esito["importati"] = [list(t.imported_object_paths) for t in tasks]
    # texture da interfaccia: niente mip, compressione UI (come un elemento di grafica 2D, non un materiale)
    for nome in ("T_UI_Chiave", "T_UI_Fiamma", "T_UI_Velo", "T_UI_Bagliore"):
        tx = unreal.load_asset(f"{TEX}/{nome}")
        tx.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        tx.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        tx.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        tx.set_editor_property("srgb", True)
        salva(f"{TEX}/{nome}")
    esito["asset_font"] = [str(a.package_name) for a in
                           unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(FONT)]
    scrivi_esito("risorse", esito)
    return esito


# --------------------------------------------------------------------------------------------------------
# 2. Foglio di stile: S_StileTesto (una riga = un ruolo di testo) e DT_StileTesti, riempita da stile_c.json.
#    E' l'equivalente di un foglio di stile: cambiare una riga cambia quel testo in tutte le schermate.
STRUCT = f"{BASE}/S_StileTesto"
DT = f"{BASE}/DT_StileTesti"
US = "EditorToolset.UserDefinedStructToolset."
DTT = "EditorToolset.DataTableToolset."


def font_asset(ruolo_font):
    return f"{FONT}/FF_{FONT_FILE[ruolo_font].replace('-', '_')}_Font"


def righe_stile():
    """Il json in unita' Unreal: corpo UMG = px * 0,75 (UMG misura in punti a 96 DPI); spaziatura in millesimi di em."""
    righe = {}
    for ruolo, t in STILE["testi"].items():
        fp = font_asset(t["font"])
        corpo = round(t["px"] * 0.75, 1)
        spazio = round(t["spaziatura_px"] / t["px"] * 1000)
        c = colore(t["colore"])
        righe[ruolo] = {
            "Font": f'(FontObject="/Script/Engine.Font\'{fp}.{fp.rsplit("/", 1)[1]}\'",TypefaceFontName="Default",'
                    f'Size={corpo},LetterSpacing={spazio})',
            "Colore": f"(R={c.r:.5f},G={c.g:.5f},B={c.b:.5f},A={c.a:.3f})",
            "Maiuscolo": bool(t.get("maiuscolo", False)),
        }
    return righe


async def stile():
    esito = {}
    if not eal.does_asset_exist(STRUCT):
        s = await call_tool(US + "Create", folderPath=BASE, assetName="S_StileTesto")
        s = ref(STRUCT)
        vs = await call_tool(US + "ListVariables", struct=s)
        await call_tool(US + "RenameVariable", struct=s, oldName=vs[0]["name"], newName="Maiuscolo")
        await call_tool(US + "AddStructVariable", struct=s, structType={"refPath": "/Script/SlateCore.SlateFontInfo"},
                        spec={"name": "Font", "tooltip": "Font, corpo (punti UMG) e spaziatura"})
        await call_tool(US + "AddVariable", struct=s, typeName="LinearColor",
                        spec={"name": "Colore", "tooltip": "Colore del testo (lineare)"})
        salva(STRUCT)
    if not eal.does_asset_exist(DT):
        await call_tool(DTT + "Create", folderPath=BASE, assetName="DT_StileTesti", schema=ref(STRUCT))
    esistenti = await call_tool(DTT + "ListRows", dataTable=ref(DT))
    righe = righe_stile()
    nuove = [r for r in righe if r not in esistenti]
    if nuove:
        await call_tool(DTT + "AddRows", dataTable=ref(DT), rowNames=nuove)
    await call_tool(DTT + "SetRows", dataTable=ref(DT), values=json.dumps(righe))
    salva(DT)
    esito["righe"] = json.loads(await call_tool(DTT + "GetRows", dataTable=ref(DT), rowNames=["titolo", "voce"]))
    apri(DT)
    scrivi_esito("stile", esito)
    return esito


# --------------------------------------------------------------------------------------------------------
# Aiuti per i widget (come i livelli di un comp: albero = ordine dei livelli, slot = trasformazione del livello)
async def wbp(cartella, nome, padre="/Script/UMG.UserWidget"):
    p = f"{cartella}/{nome}"
    if eal.does_asset_exist(p):
        # Mai cancellare un widget che altri asset usano: il 2026-12-14 la cancellazione forzata di WBP_HUD,
        # usato da BPC_Interazione e dal controller, ha fatto crollare l'editor. Si ritocca sul posto (ritocca()).
        usato = [r for r in eal.find_package_referencers_for_asset(p, False) if not str(r).startswith(p)]
        if usato:
            raise RuntimeError(f"{p} e' usato da {usato}: ritoccarlo sul posto con ritocca(), non ricrearlo")
        aes.close_all_editors_for_asset(unreal.load_asset(p))
        eal.delete_asset(p)
    await call_tool(W + "CreateWidgetBlueprint", folderPath=cartella, assetName=nome, parentClass={"refPath": padre})
    apri(p)
    return p


def pezzo(wb, nome):
    """Un widget gia' presente nell'albero di un WBP, per ritoccarlo senza ricreare l'asset."""
    n = wb.rsplit("/", 1)[1]
    return unreal.load_object(None, f"{wb}.{n}:WidgetTree.{nome}")


async def ritocca():
    """Ritocchi sul posto dopo le prove (asset gia' usati da altri: niente wbp() di nuovo)."""
    p = f"{SCH}/WBP_HUD"
    apri(p)
    # giro p1: in terza persona il centro schermo e' il busto del guardiano; i messaggi stanno sotto
    ancora(pezzo(p, "BloccoMessaggio").slot, (0.5, 0.84), (0.5, 0.5), (0, 0))
    return await compila_w(p)


async def figlio(wb, classe, nome, genitore=None, var=False):
    """Aggiunge un widget all'albero. classe: '/Script/UMG.TextBlock' o percorso di un WBP. Restituisce (widget, slot)."""
    if classe.startswith("/Game/"):
        classe = classe_c(classe)
    args = dict(widgetBlueprint=ref(wb), widgetClass={"refPath": classe}, widgetDisplayName=nome)
    if genitore is not None:
        args["parentWidget"] = genitore if isinstance(genitore, dict) else {"refPath": genitore.get_path_name()}
    info = await call_tool(W + "CreateAndAddWidget", **args)
    w = unreal.load_object(None, info["widget"]["refPath"])
    s = unreal.load_object(None, info["slot"]["refPath"]) if info.get("slot") and info["slot"].get("refPath") else None
    if var:
        wbes.toggle_widget_as_variable(unreal.load_asset(wb), w, True)
    return w, s


async def var(bp, nome, tipo, default=None, modificabile=False):
    opz = {"category": GIOCO}
    if default is not None:
        opz["defaultValue"] = default
    await call_tool(BT + "AddVariable", blueprint=ref(bp), variableName=nome, typeName=tipo, options=opz)
    if modificabile:
        await call_tool(BT + "SetVariableInstanceEditable", blueprint=ref(bp), variableName=nome, bInstanceEditable=True)


async def funzioni(bp, *nomi):
    for n in nomi:
        await call_tool(BT + "AddFunctionGraph", blueprint=ref(bp), graphName=n)


async def dispatcher(bp, nome, parametri=()):
    await call_tool(BT + "AddEventDispatcher", blueprint=ref(bp), name=nome)
    if parametri:
        g = unreal.load_object(None, f"{bp}.{bp.rsplit('/', 1)[1]}:{nome}")
        for n, t in parametri:
            await call_tool(BT + "AddFunctionParam", graph={"refPath": g.get_path_name()}, paramName=n, paramType=t,
                            bInputParam=True)


async def dsl(bp, testo):
    return await call_tool("BlueprintToolsets.BlueprintDslToolset.Write", assetPath=bp, scope="", dsl=testo)


async def compila_w(bp):
    r = await call_tool(W + "CompileWidgetBlueprint", widgetBlueprint=ref(bp))
    salva(bp)
    return r


def ancora(slot, a, al=None, pos=(0, 0), dim=None, auto=True):
    """Slot di un CanvasPanel: ancora (0..1), allineamento (perno), posizione in px a 1080p."""
    slot.set_anchors(unreal.Anchors(unreal.Vector2D(a[0], a[1]), unreal.Vector2D(a[2] if len(a) > 2 else a[0],
                                                                              a[3] if len(a) > 2 else a[1])))
    slot.set_alignment(unreal.Vector2D(*(al or a[:2])))
    slot.set_position(unreal.Vector2D(*pos))
    if dim:
        slot.set_size(unreal.Vector2D(*dim))
    slot.set_auto_size(auto)


def pennello(tex=None, dim=None, tinta=(1, 1, 1, 1), disegno=None, raggio=None, bordo=None):
    """FSlateBrush: immagine, dimensione, tinta; disegno ROUNDED_BOX per tasti e manopole."""
    b = unreal.SlateBrush()
    if tex:
        b.set_editor_property("resource_object", unreal.load_asset(tex))
    if dim:
        b.set_editor_property("image_size", unreal.Vector2D(*dim))
    sc = unreal.SlateColor()
    sc.set_editor_property("specified_color", tinta if isinstance(tinta, unreal.LinearColor) else unreal.LinearColor(*tinta))
    b.set_editor_property("tint_color", sc)
    if disegno:
        b.set_editor_property("draw_as", disegno)
    if raggio is not None or bordo is not None:
        o = b.get_editor_property("outline_settings")
        if raggio is not None:
            o.set_editor_property("corner_radii", unreal.Vector4(raggio, raggio, raggio, raggio))
            o.set_editor_property("rounding_type", unreal.SlateBrushRoundingType.FIXED_RADIUS)
        if bordo is not None:
            larg, col = bordo
            o.set_editor_property("width", larg)
            oc = unreal.SlateColor()
            oc.set_editor_property("specified_color", col)
            o.set_editor_property("color", oc)
        b.set_editor_property("outline_settings", o)
    return b


def misura(sb, larg=None, alt=None):
    """SizeBox: le funzioni set_* accendono anche la casella "override"; la sola proprieta' no (errore del giro 2)."""
    if larg is not None:
        sb.set_width_override(larg)
    if alt is not None:
        sb.set_height_override(alt)


def ombra_testo(tb):
    tb.set_editor_property("shadow_offset", unreal.Vector2D(*STILE["ombra_testo"]["offset_px"]))
    tb.set_editor_property("shadow_color_and_opacity", colore(STILE["ombra_testo"]["colore"]))


# --------------------------------------------------------------------------------------------------------
# 3. WBP_Testo: un testo con un ruolo. Il ruolo e' il nome di una riga di DT_StileTesti.
TESTO = f"{BASE}/WBP_Testo"
DT_REF = f"{DT}.DT_StileTesti"

DSL_TESTO = f"""
(event `self.PreConstruct`
  (params (IsDesignTime :type Boolean))
  ; anche nel designer: si vede subito l'aspetto del ruolo
  (`self.Applica`))

(fn `Applica`
  (`|GetDataTableRow` "{DT_REF}" (`self.Ruolo`)
    (:`then`
      (bind (maiusc font col) (break `{STRUCT}` _returnvalue))
      (`TextBlock.SetFont` (`self.Scritta`) font)
      (`TextBlock.SetColorAndOpacity` (`self.Scritta`) (make `SlateColor` :`SpecifiedColor` col))
      (set `self.ColoreRuolo` col)
      (set `self.Maiuscolo` maiusc)
      (`self.Imposta` (`self.Contenuto`)))
    (:`RowNotFound`)))

(fn `Imposta`
  (params (Nuovo :type Text))
  (set `self.Contenuto` Nuovo)
  (`TextBlock.SetText` (`self.Scritta`) (select `bool` (`self.Maiuscolo`) :true (`KismetTextLibrary.TextToUpper` Nuovo) :false Nuovo)))

(fn `ImpostaColore`
  (params (Colore :type "LinearColor Structure"))
  (`TextBlock.SetColorAndOpacity` (`self.Scritta`) (make `SlateColor` :`SpecifiedColor` Colore)))
"""


async def testo():
    p = await wbp(BASE, "WBP_Testo")
    tb, _ = await figlio(p, "/Script/UMG.TextBlock", "Scritta", var=True)
    ombra_testo(tb)
    await var(p, "Ruolo", "Name", "corpo", modificabile=True)
    await var(p, "Contenuto", "Text", "Testo", modificabile=True)
    await var(p, "ColoreRuolo", "LinearColor")
    await var(p, "Maiuscolo", "Boolean")
    await funzioni(p, "Applica", "Imposta", "ImpostaColore")
    await dsl(p, DSL_TESTO)
    return await compila_w(p)


def lc(nome):
    """Colore del json come letterale DSL (make LinearColor r g b a)."""
    c = colore(nome)
    return f"(make `LinearColor` {c.r:.5f} {c.g:.5f} {c.b:.5f} {c.a:.3f})"


def senza_disegno():
    b = unreal.SlateBrush()
    b.set_editor_property("draw_as", unreal.SlateBrushDrawType.NO_DRAW_TYPE)
    return b


def imposta(obj, **kv):
    for k, v in kv.items():
        obj.set_editor_property(k, v)


async def testo_in(wb, nome, ruolo, contenuto, genitore=None, var=False):
    w, s = await figlio(wb, TESTO, nome, genitore, var=var)
    w.set_editor_property("Ruolo", ruolo)
    w.set_editor_property("Contenuto", contenuto)
    return w, s


# --------------------------------------------------------------------------------------------------------
# 4. WBP_Voce: il pulsante. Stato letto ogni fotogramma (focus o mouse sopra = selezionato), come un
#    interruttore a tre posizioni: niente stato salvato a mano, quindi mouse e pad non vanno mai in conflitto.
VOCE = f"{BASE}/WBP_Voce"
P = STILE["pulsante"]

DSL_VOCE = f"""
(event `self.PreConstruct`
  (params (IsDesignTime :type Boolean))
  (`{UI}/Base/WBP_Testo.Imposta` (`self.Etichetta`) (`self.Testo`)))

(event `self.Pulsante.OnClicked`
  (if (not (`self.Disabilitato`)) (`self.Cliccata`)))

(event `self.Pulsante.OnHovered`
  ; il mouse sopra sposta il focus: un solo "selezionato" alla volta, che si usi mouse, tastiera o pad
  (if (not (`self.Disabilitato`)) (`Widget.SetKeyboardFocus` (`self.Pulsante`))))

(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (`self.AggiornaStato` InDeltaTime))

(fn `Focalizza`
  (`Widget.SetKeyboardFocus` (`self.Pulsante`)))

(fn `ImpostaTesto`
  (params (Nuovo :type Text))
  (set `self.Testo` Nuovo)
  (`{UI}/Base/WBP_Testo.Imposta` (`self.Etichetta`) Nuovo))

(fn `AggiornaStato`
  (params (Dt :type Float))
  (if (`self.Disabilitato`)
      (`{UI}/Base/WBP_Testo.ImpostaColore` (`self.Etichetta`) {lc(P["stati"]["disabilitato"]["colore"])})
      (set `self.FiammaMeta` 0.0)
      (set `self.ScalaMeta` 1.0)
   (elif (`Button.IsPressed` (`self.Pulsante`))
      (`{UI}/Base/WBP_Testo.ImpostaColore` (`self.Etichetta`) {lc(P["stati"]["premuto"]["colore"])})
      (set `self.FiammaMeta` 1.0)
      (set `self.ScalaMeta` {P["stati"]["premuto"]["scala"]})
    (elif (or (`Widget.HasKeyboardFocus` (`self.Pulsante`)) (`Widget.IsHovered` (`self.Pulsante`)))
      (`{UI}/Base/WBP_Testo.ImpostaColore` (`self.Etichetta`) {lc(P["stati"]["selezionato"]["colore"])})
      (set `self.FiammaMeta` 1.0)
      (set `self.ScalaMeta` 1.0)
     (else
      (`{UI}/Base/WBP_Testo.ImpostaColore` (`self.Etichetta`) {lc(P["stati"]["normale"]["colore"])})
      (set `self.FiammaMeta` 0.0)
      (set `self.ScalaMeta` 1.0)))))
  ; la fiamma si accende in ~0,25 s (interpolazione, come un fade in comp)
  (set `self.FiammaOra` (`KismetMathLibrary.FInterpTo` (`self.FiammaOra`) (`self.FiammaMeta`) Dt 12.0))
  (`Widget.SetRenderOpacity` (`self.Fiamma`) (`self.FiammaOra`))
  (`Widget.SetRenderOpacity` (`self.Bagliore`) (* (`self.FiammaOra`) {P["stati"]["selezionato"]["bagliore"]}))
  (`Widget.SetRenderScale` (`self.Riga`) (`KismetMathLibrary.MakeVector2D` (`self.ScalaMeta`) (`self.ScalaMeta`))))
"""


async def voce():
    p = await wbp(BASE, "WBP_Voce")
    bt, _ = await figlio(p, "/Script/UMG.Button", "Pulsante", var=True)
    st = bt.get_editor_property("widget_style")
    for k in ("normal", "hovered", "pressed", "disabled"):
        st.set_editor_property(k, senza_disegno())
    zero = unreal.Margin(0, 0, 0, 0)
    imposta(st, normal_padding=zero, pressed_padding=zero)
    imposta(bt, widget_style=st, background_color=unreal.LinearColor(1, 1, 1, 1))
    ov, sl = await figlio(p, "/Script/UMG.Overlay", "Strato", bt)
    imposta(sl, padding=zero, horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_FILL,
            vertical_alignment=unreal.VerticalAlignment.V_ALIGN_FILL)
    bg, sl = await figlio(p, "/Script/UMG.Image", "Bagliore", ov, var=True)
    bg.set_editor_property("brush", pennello(f"{TEX}/T_UI_Bagliore", (256, P["altezza_px"]), colore("brace")))
    bg.set_editor_property("render_opacity", 0.0)
    bg.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    imposta(sl, horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_FILL,
            vertical_alignment=unreal.VerticalAlignment.V_ALIGN_FILL)
    riga, sl = await figlio(p, "/Script/UMG.HorizontalBox", "Riga", ov, var=True)
    imposta(sl, horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_CENTER,
            vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER,
            padding=unreal.Margin(24, (P["altezza_px"] - 36) / 2, 24 + P["fiamma_px"][0] + P["fiamma_distanza_px"],
                                  (P["altezza_px"] - 36) / 2))
    riga.set_editor_property("render_transform_pivot", unreal.Vector2D(0.5, 0.5))
    fi, sl = await figlio(p, "/Script/UMG.Image", "Fiamma", riga, var=True)
    fi.set_editor_property("brush", pennello(f"{TEX}/T_UI_Fiamma", P["fiamma_px"], colore("brace")))
    fi.set_editor_property("render_opacity", 0.0)
    imposta(sl, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER,
            padding=unreal.Margin(0, 0, P["fiamma_distanza_px"], 4))
    et, sl = await testo_in(p, "Etichetta", "voce", "Voce", riga, var=True)
    imposta(sl, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
    await var(p, "Testo", "Text", "Voce", modificabile=True)
    await var(p, "Disabilitato", "Boolean", "false", modificabile=True)
    for v in ("FiammaMeta", "FiammaOra", "ScalaMeta"):
        await var(p, v, "Float", "1.0" if v == "ScalaMeta" else "0.0")
    await dispatcher(p, "Cliccata")
    await funzioni(p, "Focalizza", "ImpostaTesto", "AggiornaStato")
    await dsl(p, DSL_VOCE)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 5. WBP_Tasto: il segno del tasto. Due facce (tastiera quadrata, pad tonda), se ne mostra una sola.
TASTO = f"{BASE}/WBP_Tasto"
K = STILE["tasto_a_schermo"]

DSL_TASTO = f"""
(event `self.PreConstruct`
  (params (IsDesignTime :type Boolean))
  (`{UI}/Base/WBP_Testo.Imposta` (`self.LetteraTastiera`) (`self.TestoTastiera`))
  (`{UI}/Base/WBP_Testo.Imposta` (`self.LetteraPad`) (`self.TestoPad`))
  (`self.ImpostaPad` (`self.Pad`)))

(fn `ImpostaPad`
  (params (UsaPad :type Boolean))
  (set `self.Pad` UsaPad)
  (`Widget.SetVisibility` (`self.FacciaTastiera`) (select `bool` UsaPad :true (enumliteral `ESlateVisibility` "Collapsed") :false (enumliteral `ESlateVisibility` "HitTestInvisible")))
  (`Widget.SetVisibility` (`self.FacciaPad`) (select `bool` UsaPad :true (enumliteral `ESlateVisibility` "HitTestInvisible") :false (enumliteral `ESlateVisibility` "Collapsed"))))
"""


async def tasto():
    p = await wbp(BASE, "WBP_Tasto")
    sb, _ = await figlio(p, "/Script/UMG.SizeBox", "Misura")
    misura(sb, K["lato_px"], K["lato_px"])
    ov, _ = await figlio(p, "/Script/UMG.Overlay", "Facce", sb)
    fondo = unreal.LinearColor(*K["fondo"])
    for faccia, raggio, lettera, testo_def in (("FacciaTastiera", K["raggio_tastiera_px"], "LetteraTastiera", "E"),
                                                ("FacciaPad", K["raggio_pad_px"], "LetteraPad", "X")):
        bo, sl = await figlio(p, "/Script/UMG.Border", faccia, ov, var=True)
        bo.set_editor_property("background", pennello(None, None, fondo, unreal.SlateBrushDrawType.ROUNDED_BOX,
                                                      raggio, (K["bordo_px"], colore("avorio"))))
        imposta(bo, horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_CENTER,
                vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER, padding=unreal.Margin(0, 0, 0, 1))
        imposta(sl, horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_FILL,
                vertical_alignment=unreal.VerticalAlignment.V_ALIGN_FILL)
        await testo_in(p, lettera, "tasto", testo_def, bo, var=True)
    await var(p, "TestoTastiera", "Text", "E", modificabile=True)
    await var(p, "TestoPad", "Text", "X", modificabile=True)
    await var(p, "Pad", "Boolean", "false", modificabile=True)
    await funzioni(p, "ImpostaPad")
    await dsl(p, DSL_TASTO)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 6. WBP_Cursore: etichetta, barra, valore in percentuale. Destra/sinistra cambiano il valore anche col pad
#    (RequiresControllerLock spento), su/giu' passano alla voce vicina.
CURSORE = f"{BASE}/WBP_Cursore"
C = STILE["cursore_volume"]

DSL_CURSORE = f"""
(event `self.PreConstruct`
  (params (IsDesignTime :type Boolean))
  (`{UI}/Base/WBP_Testo.Imposta` (`self.Etichetta`) (`self.Testo`))
  (`Slider.SetMinValue` (`self.Barra`) (`self.Minimo`))
  (`Slider.SetMaxValue` (`self.Barra`) (`self.Massimo`))
  (`self.ImpostaValore` (`self.Valore`)))

(event `self.Barra.OnValueChanged`
  (params (Value))
  (set `self.Valore` Value)
  (`self.ScriviValore`)
  (`self.Cambiato` Value))

(event `self.Barra.OnMouseCaptureBegin`
  (`Widget.SetKeyboardFocus` (`self.Barra`)))

(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (bind sel (or (`Widget.HasKeyboardFocus` (`self.Barra`)) (`Widget.IsHovered` (`self.Barra`))))
  (`{UI}/Base/WBP_Testo.ImpostaColore` (`self.Etichetta`) (select `bool` sel :true {lc("bianco_caldo")} :false {lc("avorio_spento")})))

(fn `Focalizza`
  (`Widget.SetKeyboardFocus` (`self.Barra`)))

(fn `ImpostaValore`
  (params (Nuovo :type Float))
  (set `self.Valore` Nuovo)
  (`Slider.SetValue` (`self.Barra`) Nuovo)
  (`self.ScriviValore`))

(fn `ScriviValore`
  (`{UI}/Base/WBP_Testo.Imposta` (`self.Numero`) (`KismetTextLibrary.Conv_StringToText`
      (`KismetStringLibrary.Concat_StrStr`
          (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Round` (* (`self.Valore`) 100.0))) "%"))))
"""


async def cursore():
    p = await wbp(BASE, "WBP_Cursore")
    riga, _ = await figlio(p, "/Script/UMG.HorizontalBox", "Riga")
    sb, sl = await figlio(p, "/Script/UMG.SizeBox", "Colonna", riga)
    misura(sb, 300.0)
    imposta(sl, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
    await testo_in(p, "Etichetta", "voce", "Volume", sb, var=True)
    sb2, sl = await figlio(p, "/Script/UMG.SizeBox", "Lunghezza", riga)
    misura(sb2, C["lunghezza_px"], P["altezza_px"])
    imposta(sl, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
    sl_, _ = await figlio(p, "/Script/UMG.Slider", "Barra", sb2, var=True)
    st = sl_.get_editor_property("widget_style")
    barra = pennello(None, None, colore("traccia"))
    man = pennello(None, (C["manopola_px"], C["manopola_px"]), colore("ottone"), unreal.SlateBrushDrawType.ROUNDED_BOX,
                   C["manopola_px"] / 2)
    man_sel = pennello(None, (C["manopola_px"], C["manopola_px"]), colore("bianco_caldo"),
                       unreal.SlateBrushDrawType.ROUNDED_BOX, C["manopola_px"] / 2, (2.0, colore("brace")))
    imposta(st, normal_bar_image=barra, hovered_bar_image=barra, disabled_bar_image=barra,
            normal_thumb_image=man, hovered_thumb_image=man_sel, disabled_thumb_image=man, bar_thickness=C["spessore_px"])
    imposta(sl_, widget_style=st, step_size=C["passo"], mouse_uses_step=False, requires_controller_lock=False,
            is_focusable=True, slider_bar_color=colore("traccia"),
           )
    nb, sl = await figlio(p, "/Script/UMG.SizeBox", "ColonnaValore", riga)
    misura(nb, 110.0)
    imposta(sl, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER, padding=unreal.Margin(28, 0, 0, 0))
    await testo_in(p, "Numero", "corpo", "80%", nb, var=True)
    await var(p, "Testo", "Text", "Volume", modificabile=True)
    await var(p, "Valore", "Float", "0.8", modificabile=True)
    await var(p, "Minimo", "Float", "0.0", modificabile=True)
    await var(p, "Massimo", "Float", "1.0", modificabile=True)
    await dispatcher(p, "Cambiato", [("Valore", "Float")])
    await funzioni(p, "Focalizza", "ImpostaValore", "ScriviValore")
    await dsl(p, DSL_CURSORE)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 7. WBP_Pannello: velo scuro morbido (radiale) dietro un contenuto qualsiasi, messo nello slot "Contenuto".
#    E' l'equivalente di un fondo sfumato sotto un titolo in comp: il testo resta leggibile anche sulla zona calda.
PANNELLO = f"{BASE}/WBP_Pannello"


async def pannello():
    p = await wbp(BASE, "WBP_Pannello")
    ov, _ = await figlio(p, "/Script/UMG.Overlay", "Strati")
    im, sl = await figlio(p, "/Script/UMG.Image", "Velo", ov, var=True)
    im.set_editor_property("brush", pennello(f"{TEX}/T_UI_Velo", None, unreal.LinearColor(0, 0, 0, STILE["velo"]["opacita"])))
    im.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    imposta(sl, horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_FILL,
            vertical_alignment=unreal.VerticalAlignment.V_ALIGN_FILL)
    ns, sl = await figlio(p, "/Script/UMG.NamedSlot", "Contenuto", ov)
    px, py = STILE["velo"]["imbottitura_px"]
    imposta(sl, padding=unreal.Margin(px, py, px, py), horizontal_alignment=unreal.HorizontalAlignment.H_ALIGN_CENTER,
            vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 8. BPI_Regia: le schermate non fanno nulla da sole, chiedono alla regia (il controller) con un messaggio.
#    Come una richiesta alla produzione: la schermata sa solo "il giocatore ha premuto Gioca".
REGIA = f"{UI}/BPI_Regia"
RICHIESTE = [("Gioca", []), ("ApriOpzioni", []), ("ChiudiOpzioni", []), ("Riprendi", []), ("TornaAlMenu", []),
             ("Esci", []), ("ImpostaVolume", [("Valore", "Float")]), ("ImpostaSensibilita", [("Valore", "Float")])]


async def regia():
    if eal.does_asset_exist(REGIA):
        eal.delete_asset(REGIA)
    await call_tool(BT + "Create", folderPath=UI, assetName="BPI_Regia",
                    assetType={"refPath": "/Script/CoreUObject.Interface"})
    for nome, par in RICHIESTE:
        await call_tool(BT + "AddFunctionGraph", blueprint=ref(REGIA), graphName=nome)
        for n, t in par:
            await call_tool(BT + "AddFunctionParam", graph={"refPath": f"{REGIA}.BPI_Regia:{nome}"}, paramName=n,
                            paramType=t, bInputParam=True)
    await call_tool(BT + "CompileBlueprint", blueprint=ref(REGIA))
    salva(REGIA)
    return REGIA


def chiedi(richiesta, *arg):
    a = " ".join(arg)
    return f"(message `{REGIA}.{richiesta}` (`self.GetOwningPlayer`) {a})"


# Aiuti per comporre le schermate --------------------------------------------------------------------------
async def tela(wb):
    c, _ = await figlio(wb, "/Script/UMG.CanvasPanel", "Tela")
    return c


async def in_pannello(wb, nome, genitore, contenuto="/Script/UMG.VerticalBox"):
    """Un WBP_Pannello con dentro un contenitore; restituisce (pannello, slot del pannello, contenitore)."""
    pn, sl = await figlio(wb, PANNELLO, nome, genitore)
    info = await call_tool(W + "SetNamedSlotContent", widgetBlueprint=ref(wb), slotName="Contenuto",
                           widgetClass={"refPath": contenuto}, widgetName=nome + "Dentro",
                           hostWidget={"refPath": pn.get_path_name()})
    return pn, sl, unreal.load_object(None, info["widget"]["refPath"])


CONTA = [0]


async def spazio(wb, genitore, h, w=0):
    CONTA[0] += 1
    s, _ = await figlio(wb, "/Script/UMG.Spacer", f"Spazio{CONTA[0]}", genitore)
    s.set_editor_property("size", unreal.Vector2D(w, h))
    return s


async def voce_in(wb, nome, testo, genitore, pad=(0, 0, 0, 0), centro=True):
    v, sl = await figlio(wb, VOCE, nome, genitore, var=True)
    v.set_editor_property("Testo", testo)
    imposta(sl, padding=unreal.Margin(*pad))
    if hasattr(sl, "set_horizontal_alignment"):
        sl.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_CENTER if centro else unreal.HorizontalAlignment.H_ALIGN_LEFT)
    return v


def al_centro(sl):
    if hasattr(sl, "set_horizontal_alignment"):
        sl.set_horizontal_alignment(unreal.HorizontalAlignment.H_ALIGN_CENTER)


SV = P["spazio_verticale_px"] / 2
SO = P["spazio_orizzontale_px"] / 2


# --------------------------------------------------------------------------------------------------------
# 9. WBP_Menu: titolo e tre voci in basso al centro, sul pavimento scuro (concept C).
MENU = f"{SCH}/WBP_Menu"
DSL_MENU = f"""
(event `self.Gioca.Cliccata` {chiedi("Gioca")})
(event `self.Opzioni.Cliccata` {chiedi("ApriOpzioni")})
(event `self.Esci.Cliccata` {chiedi("Esci")})
(fn `Focalizza` (`{VOCE}.Focalizza` (`self.Gioca`)))
"""


async def menu():
    p = await wbp(SCH, "WBP_Menu")
    t = await tela(p)
    pn, sl, col = await in_pannello(p, "Blocco", t)
    ancora(sl, (0.5, 1), (0.5, 1), (0, -50))
    _, s = await testo_in(p, "Titolo", "titolo", GIOCO.upper(), col); al_centro(s)
    _, s = await testo_in(p, "Sottotitolo", "sottotitolo", "una notte di tempesta", col); al_centro(s)
    await spazio(p, col, 70)
    riga, s = await figlio(p, "/Script/UMG.HorizontalBox", "Voci", col); al_centro(s)
    for n in ("Gioca", "Opzioni", "Esci"):
        await voce_in(p, n, n, riga, (6, 0, 6, 0))
    await funzioni(p, "Focalizza")
    await dsl(p, DSL_MENU)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 10. WBP_Pausa: la stanza sfocata e scurita dietro, voci a sinistra.
PAUSA = f"{SCH}/WBP_Pausa"
DSL_PAUSA = f"""
(event `self.Riprendi.Cliccata` {chiedi("Riprendi")})
(event `self.Opzioni.Cliccata` {chiedi("ApriOpzioni")})
(event `self.TornaMenu.Cliccata` {chiedi("TornaAlMenu")})
(fn `Focalizza` (`{VOCE}.Focalizza` (`self.Riprendi`)))
"""


async def fondo_scuro(p, t, sfoca=True, alfa=0.45):
    if sfoca:
        bl, sl = await figlio(p, "/Script/UMG.BackgroundBlur", "Sfocatura", t)
        bl.set_editor_property("blur_strength", 6.0)
        ancora(sl, (0, 0, 1, 1), (0, 0), auto=False)
        sl.set_offsets(unreal.Margin(0, 0, 0, 0))
    im, sl = await figlio(p, "/Script/UMG.Image", "Scuro", t)
    im.set_editor_property("brush", pennello(None, None, unreal.LinearColor(0, 0, 0, alfa)))
    ancora(sl, (0, 0, 1, 1), (0, 0), auto=False)
    sl.set_offsets(unreal.Margin(0, 0, 0, 0))


async def pausa():
    p = await wbp(SCH, "WBP_Pausa")
    t = await tela(p)
    await fondo_scuro(p, t)
    pn, sl, col = await in_pannello(p, "Blocco", t)
    ancora(sl, (0.1, 0.42), (0, 0.5), (0, 0))
    await testo_in(p, "Titolo", "titolo_pausa", "PAUSA", col)
    await spazio(p, col, 40)
    await voce_in(p, "Riprendi", "Riprendi", col, (0, SV, 0, SV), centro=False)
    await voce_in(p, "Opzioni", "Opzioni", col, (0, SV, 0, SV), centro=False)
    await voce_in(p, "TornaMenu", "Torna al menu", col, (0, SV, 0, SV), centro=False)
    await funzioni(p, "Focalizza")
    await dsl(p, DSL_PAUSA)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 11. WBP_Opzioni: due cursori e Indietro. Vale per menu e pausa (si apre sopra la schermata di provenienza).
OPZIONI = f"{SCH}/WBP_Opzioni"
DSL_OPZIONI = f"""
(event `self.Volume.Cambiato` (params (Valore)) {chiedi("ImpostaVolume", "Valore")})
(event `self.Sensibilita.Cambiato` (params (Valore)) {chiedi("ImpostaSensibilita", "Valore")})
(event `self.Indietro.Cliccata` {chiedi("ChiudiOpzioni")})
(fn `Focalizza` (`{CURSORE}.Focalizza` (`self.Volume`)))
(fn `Carica`
  (params (Vol :type Float) (Sens :type Float))
  (`{CURSORE}.ImpostaValore` (`self.Volume`) Vol)
  (`{CURSORE}.ImpostaValore` (`self.Sensibilita`) Sens))
"""


async def opzioni():
    p = await wbp(SCH, "WBP_Opzioni")
    t = await tela(p)
    pn, sl, col = await in_pannello(p, "Blocco", t)
    ancora(sl, (0.46, 0.42), (0, 0.5), (0, 0))
    await testo_in(p, "Etichetta", "etichetta", "Opzioni", col)
    await spazio(p, col, 16)
    v, s = await figlio(p, CURSORE, "Volume", col, var=True)
    imposta(v, Testo="Volume generale", Valore=0.8, Minimo=0.0, Massimo=1.0)
    await spazio(p, col, 14)
    v, s = await figlio(p, CURSORE, "Sensibilita", col, var=True)
    imposta(v, Testo="Sensibilità del mouse", Valore=1.0, Minimo=0.25, Massimo=2.5)
    await spazio(p, col, 24)
    await voce_in(p, "Indietro", "Indietro", col, centro=False)
    await funzioni(p, "Focalizza", "Carica")
    await dsl(p, DSL_OPZIONI)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 12. WBP_Fine: fine della prova e crediti CC-BY (06_audio/FONTI_LICENZE.md, 00_design/CREDITI_RESA.md).
FINE = f"{SCH}/WBP_Fine"
CREDITI = [
    ("Suoni", ["Thunder sounds — Gregor Quendel (CC BY 4.0)", "Footsteps — Mechanics Mechanics (CC BY 4.0)"]),
    ("Modelli", ["Old hospital bed — tris (CC BY)", "Archive Bottle Collection — Krag Studio (CC BY)",
                 "Antique Brass & Leather Celtic Spyglass — Glowbox3D (CC BY)", "Barometer / Gauge — Pixol3d (CC BY)",
                 "Old World Map — Hephaestus Studio (CC BY)", "Bedside Wooden Clock — Glowbox3D (CC BY)"]),
    ("Caratteri", ["Cormorant Garamond © 2015 The Cormorant Project Authors (SIL OFL 1.1)",
                   "Alegreya Sans © 2013 The Alegreya Sans Project Authors (SIL OFL 1.1)"]),
]
DSL_FINE = f"""
(event `self.TornaMenu.Cliccata` {chiedi("TornaAlMenu")})
(event `self.Esci.Cliccata` {chiedi("Esci")})
(fn `Focalizza` (`{VOCE}.Focalizza` (`self.TornaMenu`)))
"""


async def fine():
    p = await wbp(SCH, "WBP_Fine")
    t = await tela(p)
    await fondo_scuro(p, t, sfoca=False, alfa=0.62)
    pn, sl, col = await in_pannello(p, "Blocco", t)
    ancora(sl, (0.5, 0.5), (0.5, 0.5), (0, 0))
    _, s = await testo_in(p, "Titolo", "titolo_pausa", "Fine della prova", col); al_centro(s)
    _, s = await testo_in(p, "Grazie", "sottotitolo", "grazie per aver tenuto accesa la lanterna", col); al_centro(s)
    await spazio(p, col, 36)
    for i, (gruppo, righe) in enumerate(CREDITI):
        _, s = await testo_in(p, f"Gruppo{i}", "etichetta", gruppo, col); al_centro(s)
        await spazio(p, col, 6 + i)
        for j, r in enumerate(righe):
            _, s = await testo_in(p, f"Credito{i}_{j}", "crediti", r, col); al_centro(s)
        await spazio(p, col, 22 + i)
    riga, s = await figlio(p, "/Script/UMG.HorizontalBox", "Voci", col); al_centro(s)
    await voce_in(p, "TornaMenu", "Torna al menu", riga, (SO, 0, SO, 0))
    await voce_in(p, "Esci", "Esci", riga, (SO, 0, SO, 0))
    await funzioni(p, "Focalizza")
    await dsl(p, DSL_FINE)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 13. WBP_HUD: stessa API del segnaposto WBP_HUDProva (ImpostaObiettivo/Invito/Inventario, MostraMessaggio),
#     cosi' il gameplay non cambia: cambia solo la classe che il componente crea. Il testo arriva dal gioco
#     ("Obiettivo: trova la chiave", "E - Apri il baule"); qui si toglie il prefisso e si mette in forma.
HUD = f"{SCH}/WBP_HUD"
GP = f"/Game/{GIOCO}/Gameplay"
COMP = f"{GP}/BPC_Interazione"
TS = "KismetStringLibrary"
MS, MV = STILE["margine_sicurezza_px"]
VX, VY = STILE["velo"]["imbottitura_px"]


def maiuscola_iniziale(s):
    return (f"(`{TS}.Concat_StrStr` (`{TS}.ToUpper` (`{TS}.Left` {s} 1)) (`{TS}.RightChop` {s} 1))")


DSL_HUD = f"""
(fn `ImpostaObiettivo`
  (params (Testo :type Text))
  (bind s (`{TS}.Replace` (`KismetTextLibrary.Conv_TextToString` Testo) "Obiettivo: " ""))
  (if (== (`{TS}.Len` s) 0)
      (`Widget.SetVisibility` (`self.BloccoObiettivo`) (enumliteral `ESlateVisibility` "Collapsed"))
    (else
      (`{TESTO}.Imposta` (`self.Obiettivo`) (`KismetTextLibrary.Conv_StringToText` {maiuscola_iniziale("s")}))
      (`Widget.SetVisibility` (`self.BloccoObiettivo`) (enumliteral `ESlateVisibility` "HitTestInvisible")))))

(fn `ImpostaInvito`
  (params (Testo :type Text))
  (bind s (`{TS}.Replace` (`KismetTextLibrary.Conv_TextToString` Testo) "E - " ""))
  (set `self.InvitoAttivo` (> (`{TS}.Len` s) 0))
  (if (`self.InvitoAttivo`)
      (`{TESTO}.Imposta` (`self.Invito`) (`KismetTextLibrary.Conv_StringToText` s))
      (`self.PosizionaInvito`)
      (`Widget.SetVisibility` (`self.BloccoInvito`) (enumliteral `ESlateVisibility` "HitTestInvisible"))
    (else
      (`Widget.SetVisibility` (`self.BloccoInvito`) (enumliteral `ESlateVisibility` "Collapsed")))))

(fn `ImpostaInventario`
  (params (Testo :type Text))
  ; il gioco scrive "Inventario: Chiave": qui diventa l'icona della chiave
  (bind chiave (`{TS}.Contains` (`KismetTextLibrary.Conv_TextToString` Testo) "Chiave"))
  (`Widget.SetVisibility` (`self.BloccoInventario`)
     (select `bool` chiave :true (enumliteral `ESlateVisibility` "HitTestInvisible") :false (enumliteral `ESlateVisibility` "Collapsed"))))

(event `MostraMessaggio`
  (params (Testo :type Text) (Durata :type Float))
  ; Durata 0 = resta a schermo
  (`{TESTO}.Imposta` (`self.Messaggio`) Testo)
  (set `self.MessaggioMeta` 1.0)
  (set `self.TempoMessaggio` (select `bool` (> Durata 0.0) :true Durata :false 100000.0)))

(fn `ImpostaPad`
  (params (UsaPad :type Boolean))
  (`{TASTO}.ImpostaPad` (`self.Tasto`) UsaPad))

(event `self.Construct`
  (`Widget.SetVisibility` (`self.BloccoInvito`) (enumliteral `ESlateVisibility` "Collapsed"))
  (`Widget.SetVisibility` (`self.BloccoInventario`) (enumliteral `ESlateVisibility` "Collapsed"))
  (`Widget.SetVisibility` (`self.BloccoObiettivo`) (enumliteral `ESlateVisibility` "Collapsed"))
  (`Widget.SetRenderOpacity` (`self.BloccoMessaggio`) 0.0))

(event `self.Tick`
  (params (MyGeometry) (InDeltaTime))
  (set `self.TempoMessaggio` (- (`self.TempoMessaggio`) InDeltaTime))
  (if (<= (`self.TempoMessaggio`) 0.0) (set `self.MessaggioMeta` 0.0))
  ; comparsa rapida, dissolvenza piu' lenta (0,25 s e 0,4 s nello stile)
  (set `self.MessaggioOra` (`KismetMathLibrary.FInterpTo` (`self.MessaggioOra`) (`self.MessaggioMeta`) InDeltaTime
      (select `bool` (> (`self.MessaggioMeta`) 0.5) :true 14.0 :false 8.0)))
  (`Widget.SetRenderOpacity` (`self.BloccoMessaggio`) (`self.MessaggioOra`))
  (if (`self.InvitoAttivo`) (`self.PosizionaInvito`)))

(fn `PosizionaInvito`
  ; l'invito sta sopra l'oggetto: punto del mondo proiettato sullo schermo, tenuto dentro il margine di sicurezza
  (bind c (cast `{COMP}` (`Actor.GetComponentByClass` :`self` (`self.GetOwningPlayerPawn`) :`ComponentClass` "{COMP}.BPC_Interazione_C")))
  (bind b (`{COMP}.Bersaglio` c))
  (if (`KismetSystemLibrary.IsValid` b)
    (bind (centro est) (`Actor.GetActorBounds` :`self` b :`bOnlyCollidingComponents` false))
    (bind punto (`KismetMathLibrary.Add_VectorVector` centro (`KismetMathLibrary.MakeVector` 0.0 0.0 (+ (.z est) 12.0))))
    (bind (pos visto) (`WidgetLayoutLibrary.ProjectWorldLocationToWidgetPosition` (`self.GetOwningPlayer`) punto true))
    (bind vp (`KismetMathLibrary.Divide_Vector2DFloat` (`WidgetLayoutLibrary.GetViewportSize`) (`WidgetLayoutLibrary.GetViewportScale`)))
    ; oggetto fuori campo (dietro la camera): l'invito va in basso al centro, sopra il margine
    (bind x (select `bool` visto :true (`KismetMathLibrary.FClamp` (.x pos) {MS + 200} (- (.x vp) {MS + 200})) :false (* (.x vp) 0.5)))
    (bind y (select `bool` visto :true (`KismetMathLibrary.FClamp` (.y pos) {MV + 120} (- (.y vp) {MV - VY})) :false (- (.y vp) {MV + 90})))
    (`CanvasPanelSlot.SetPosition` (`WidgetLayoutLibrary.SlotAsCanvasSlot` (`self.BloccoInvito`)) (`KismetMathLibrary.MakeVector2D` x y))))
"""


async def hud():
    p = await wbp(SCH, "WBP_HUD")
    t = await tela(p)
    # obiettivo in alto a sinistra: il velo fuori margine, il testo esattamente sul margine di sicurezza
    pn, sl, col = await in_pannello(p, "BloccoObiettivo", t)
    wbes.toggle_widget_as_variable(unreal.load_asset(p), pn, True)
    ancora(sl, (0, 0), (0, 0), (MS - VX, MV - VY))
    await testo_in(p, "Ora", "etichetta", "Ora", col)
    await testo_in(p, "Obiettivo", "corpo", "Trova la chiave della porta", col, var=True)
    # invito: posizione scritta dal Tick (sopra l'oggetto)
    pn, sl, riga = await in_pannello(p, "BloccoInvito", t, "/Script/UMG.HorizontalBox")
    wbes.toggle_widget_as_variable(unreal.load_asset(p), pn, True)
    ancora(sl, (0, 0), (0.5, 1), (960, 700))
    tk, s = await figlio(p, TASTO, "Tasto", riga, var=True)
    imposta(s, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER, padding=unreal.Margin(0, 0, 14, 0))
    _, s = await testo_in(p, "Invito", "invito", "Apri il baule", riga, var=True)
    imposta(s, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
    # messaggi brevi: in basso al centro della zona calda, sul velo
    pn, sl, col = await in_pannello(p, "BloccoMessaggio", t)
    wbes.toggle_widget_as_variable(unreal.load_asset(p), pn, True)
    # in terza persona il centro schermo e' il busto del guardiano: i messaggi stanno sotto, sopra il margine (giro p1)
    ancora(sl, (0.5, 0.84), (0.5, 0.5), (0, 0))
    _, s = await testo_in(p, "Messaggio", "corpo", "Chiusa a chiave.", col, var=True); al_centro(s)
    # inventario in basso a destra
    pn, sl, riga = await in_pannello(p, "BloccoInventario", t, "/Script/UMG.HorizontalBox")
    wbes.toggle_widget_as_variable(unreal.load_asset(p), pn, True)
    ancora(sl, (1, 1), (1, 1), (-(MS - VX), -(MV - VY)))
    _, s = await testo_in(p, "ConTe", "etichetta", "Con te", riga)
    imposta(s, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER, padding=unreal.Margin(0, 0, 18, 0))
    ic, s = await figlio(p, "/Script/UMG.Image", "IconaChiave", riga, var=True)
    ic.set_editor_property("brush", pennello(f"{TEX}/T_UI_Chiave", STILE["icona_chiave_px"], colore("ottone")))
    imposta(s, vertical_alignment=unreal.VerticalAlignment.V_ALIGN_CENTER)
    await var(p, "InvitoAttivo", "Boolean", "false")
    await var(p, "TempoMessaggio", "Float", "0.0")
    await var(p, "MessaggioMeta", "Float", "0.0")
    await var(p, "MessaggioOra", "Float", "0.0")
    await funzioni(p, "ImpostaObiettivo", "ImpostaInvito", "ImpostaInventario", "ImpostaPad", "PosizionaInvito")
    await dsl(p, DSL_HUD)
    return await compila_w(p)


# --------------------------------------------------------------------------------------------------------
# 14. Asset di contorno: salvataggio opzioni, mix del volume, azioni dell'interfaccia (Esc / Start / B).
SG = f"{UI}/SG_Opzioni"
MIX = f"{UI}/MIX_Opzioni"
SC_MASTER = f"/Game/{GIOCO}/Audio/Mix/SC_Master"
INP = f"/Game/{GIOCO}/Input"
IA_PAUSA = f"{INP}/IA_Pausa"
IA_INDIETRO = f"{INP}/IA_Indietro"
IMC_UI = f"{INP}/IMC_Interfaccia"
IMC_DEFAULT = "/Game/Input/IMC_Default"
IA_INTERAGISCI = f"{INP}/IA_Interagisci"
at = unreal.AssetToolsHelpers.get_asset_tools()


def tasto_k(nome):
    k = unreal.Key()
    k.import_text(nome)
    return k


def mappa(imc, ia, nome_tasto):
    imc_a = unreal.load_asset(imc)
    ia_a = unreal.load_asset(ia)
    for m in imc_a.get_editor_property("default_key_mappings").get_editor_property("mappings"):
        if m.action == ia_a and nome_tasto in m.key.export_text():
            return False
    imc_a.map_key(ia_a, tasto_k(nome_tasto))
    salva(imc)
    return True


async def contorno():
    esito = {}
    # SaveGame con le due opzioni (come un file di preferenze accanto alla scena)
    if not eal.does_asset_exist(SG):
        await call_tool(BT + "Create", folderPath=UI, assetName="SG_Opzioni",
                        assetType={"refPath": "/Script/Engine.SaveGame"})
        await var(SG, "Volume", "Float", "0.8")
        await var(SG, "Sensibilita", "Float", "1.0")
        await call_tool(BT + "CompileBlueprint", blueprint=ref(SG))
        salva(SG)
    # mix delle opzioni: un solo regolatore su SC_Master, che scende su tutti i gruppi (ambiente, effetti, passi, musica)
    if not eal.does_asset_exist(MIX):
        at.create_asset("MIX_Opzioni", UI, unreal.SoundMix, unreal.SoundMixFactory())
        salva(MIX)
    # azioni dell'interfaccia: valgono anche a gioco in pausa
    for ia in (IA_PAUSA, IA_INDIETRO):
        if not eal.does_asset_exist(ia):
            at.create_asset(ia.rsplit("/", 1)[1], INP, unreal.InputAction, unreal.InputAction_Factory())
        # in Enhanced Input "vale anche in pausa" e' una proprieta' dell'azione, non del nodo
        unreal.load_asset(ia).set_editor_property("trigger_when_paused", True)
        salva(ia)
    if not eal.does_asset_exist(IMC_UI):
        at.create_asset("IMC_Interfaccia", INP, unreal.InputMappingContext, unreal.InputMappingContext_Factory())
        salva(IMC_UI)
    esito["mappe"] = [mappa(IMC_UI, IA_PAUSA, "Escape"), mappa(IMC_UI, IA_PAUSA, "Gamepad_Special_Right"),
                      mappa(IMC_UI, IA_INDIETRO, "Gamepad_FaceButton_Right"),
                      # interazione anche col pad: X (faccia sinistra), accanto alla E
                      mappa(IMC_DEFAULT, IA_INTERAGISCI, "Gamepad_FaceButton_Left")]
    # niente rettangolo tratteggiato di focus di Slate: il focus lo mostra la fiamma della voce
    # (impostazione di progetto, scritta nel file di configurazione: la finestra di gioco la legge all'avvio)
    ini = os.path.join(RADICE, "07_progetti", "unreal", GIOCO, "Config", "DefaultEngine.ini")
    testo_ini = open(ini, encoding="utf-8").read()
    if "RenderFocusRule" not in testo_ini:
        with open(ini, "a", encoding="utf-8") as f:
            f.write("\n[/Script/Engine.UserInterfaceSettings]\nRenderFocusRule=Never\n")
    esito["focus"] = "RenderFocusRule=Never"
    scrivi_esito("contorno", esito)
    return esito


# --------------------------------------------------------------------------------------------------------
# 15. BP_ControllerRegia: la regia delle schermate. Stato: 0 menu, 1 gioco, 2 pausa, 3 fine.
#     Le schermate chiedono (BPI_Regia), il controller decide: input, cursore, pausa, telecamera del menu.
CTRL = f"{UI}/BP_ControllerRegia"
CTRL_BASE = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController.BP_ThirdPersonPlayerController_C"
GM = f"{GP}/BP_GameModeProva"
VIS = "(enumliteral `ESlateVisibility` \"{}\")"


def evento(nome, corpo, params=""):
    return f"(event `{REGIA}.{nome}`{params}\n  {corpo})"


DSL_CTRL = f"""
(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
  (`self.CaricaOpzioni`)
  (`self.ApplicaVolume`)
  (`GameplayStatics.PushSoundMixModifier` "{MIX}.MIX_Opzioni")
  (`EnhancedInputSubsystemInterface.AddMappingContext` :`self` (pcsubsystem `EnhancedInputLocalPlayerSubsystem` self) :`MappingContext` "{IMC_UI}.IMC_Interfaccia" :`Priority` 10)
  (set `self.Menu` (`|CreateWidget` :`Class` "{MENU}.WBP_Menu_C" :`OwningPlayer` self))
  (set `self.Pausa` (`|CreateWidget` :`Class` "{PAUSA}.WBP_Pausa_C" :`OwningPlayer` self))
  (set `self.Opzioni` (`|CreateWidget` :`Class` "{OPZIONI}.WBP_Opzioni_C" :`OwningPlayer` self))
  (set `self.Fine` (`|CreateWidget` :`Class` "{FINE}.WBP_Fine_C" :`OwningPlayer` self))
  (`KismetSystemLibrary.K2_SetTimer` self "Controlla" 0.25 true)
  ; un attimo: il personaggio viene posseduto dopo il BeginPlay del controller
  (`KismetSystemLibrary.Delay` 0.2)
  (`self.MostraMenu`))

(event `EnhancedInput|{IA_PAUSA}`
  (:`Started` (`self.Indietro` true)))

(event `EnhancedInput|{IA_INDIETRO}`
  (:`Started` (`self.Indietro` false)))

(event `Key|AnyKey` :consume false :paused true
  (params (Key))
  (:`Pressed` (`self.SegnaDispositivo` (`KismetInputLibrary.Key_IsGamepadKey` Key))))

{evento("Gioca", '''(`Widget.RemoveFromParent` (`self.Menu`))
  (set `self.Stato` 1)
  (`self.SetViewTargetWithBlend` (`self.K2_GetPawn`) 1.5 (enumliteral `EViewTargetBlendFunction` "VTBlend_EaseInOut") 2.0 false)
  (`Actor.EnableInput` (`self.K2_GetPawn`) self)
  (`Actor.SetActorHiddenInGame` (`self.K2_GetPawn`) false)
  (`self.ModoGioco`)''')}

{evento("Riprendi", '''(`Widget.RemoveFromParent` (`self.Pausa`))
  (`GameplayStatics.SetGamePaused` false)
  (set `self.Stato` 1)
  (`self.ModoGioco`)''')}

{evento("ApriOpzioni", f'''(set `self.OpzioniAperte` true)
  ; la schermata sotto (menu o pausa) si nasconde: sovrapposte si leggevano male (giro g3)
  (`Widget.SetVisibility` (`self.Menu`) (enumliteral `ESlateVisibility` "Collapsed"))
  (`Widget.SetVisibility` (`self.Pausa`) (enumliteral `ESlateVisibility` "Collapsed"))
  (`UserWidget.AddToViewport` (`self.Opzioni`) 20)
  (`{OPZIONI}.Carica` (`self.Opzioni`) (`self.Volume`) (`self.Sensibilita`))
  (`self.ModoInterfaccia` (`self.Opzioni`))
  (`{OPZIONI}.Focalizza` (`self.Opzioni`))''')}

{evento("ChiudiOpzioni", f'''(`Widget.RemoveFromParent` (`self.Opzioni`))
  (set `self.OpzioniAperte` false)
  (`Widget.SetVisibility` (`self.Menu`) (enumliteral `ESlateVisibility` "SelfHitTestInvisible"))
  (`Widget.SetVisibility` (`self.Pausa`) (enumliteral `ESlateVisibility` "SelfHitTestInvisible"))
  (`self.SalvaOpzioni`)
  (if (== (`self.Stato`) 0)
      (`self.ModoInterfaccia` (`self.Menu`))
      (`{MENU}.Focalizza` (`self.Menu`))
    (elif (== (`self.Stato`) 2)
      (`self.ModoInterfaccia` (`self.Pausa`))
      (`{PAUSA}.Focalizza` (`self.Pausa`))))''')}

{evento("ImpostaVolume", '''(set `self.Volume` Valore)
  (`self.ApplicaVolume`)''', " (params (Valore))")}

{evento("ImpostaSensibilita", '''(set `self.Sensibilita` Valore)''', " (params (Valore))")}

{evento("TornaAlMenu", '''(`GameplayStatics.SetGamePaused` false)
  (`GameplayStatics.OpenLevel` (`KismetStringLibrary.Conv_StringToName` (`GameplayStatics.GetCurrentLevelName` true)) true "")''')}

{evento("Esci", '''(`KismetSystemLibrary.QuitGame` self (enumliteral `EQuitPreference` "Quit") false)''')}

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (`self.FocalizzaCima`))

(fn `FocalizzaCima`
  ; guardia del focus: se la schermata in cima non ha il focus (finestra appena attivata, clic nel vuoto),
  ; lo rimette sulla sua prima voce. Senza focus tastiera e pad non navigano.
  (if (`self.OpzioniAperte`)
      (if (not (`Widget.HasFocusedDescendants` (`self.Opzioni`))) (`{OPZIONI}.Focalizza` (`self.Opzioni`)))
    (elif (== (`self.Stato`) 0)
      (if (not (`Widget.HasFocusedDescendants` (`self.Menu`))) (`{MENU}.Focalizza` (`self.Menu`)))
      (elif (== (`self.Stato`) 2)
        (if (not (`Widget.HasFocusedDescendants` (`self.Pausa`))) (`{PAUSA}.Focalizza` (`self.Pausa`)))
        (elif (== (`self.Stato`) 3)
          (if (not (`Widget.HasFocusedDescendants` (`self.Fine`))) (`{FINE}.Focalizza` (`self.Fine`))))))))

(fn `Indietro`
  (params (DaPausa :type Boolean))
  ; Esc / Start: apre o chiude la pausa; B / Esc dentro le opzioni: torna indietro di una schermata
  (if (`self.OpzioniAperte`)
      (message `{REGIA}.ChiudiOpzioni` self)
    (elif (== (`self.Stato`) 2)
      (message `{REGIA}.Riprendi` self)
      (elif (and DaPausa (== (`self.Stato`) 1))
        (`self.ApriPausa`)))))

(fn `ApriPausa`
  (set `self.Stato` 2)
  (`GameplayStatics.SetGamePaused` true)
  (`UserWidget.AddToViewport` (`self.Pausa`) 10)
  (`self.ModoInterfaccia` (`self.Pausa`))
  (`{PAUSA}.Focalizza` (`self.Pausa`)))

(fn `MostraMenu`
  (set `self.Stato` 0)
  ; la vista del menu e' la camera larga della regia (tag VistaMenu), non quella del personaggio
  (bind viste (`GameplayStatics.GetAllActorsWithTag` "VistaMenu"))
  (for v viste (`self.SetViewTargetWithBlend` v 0.0 (enumliteral `EViewTargetBlendFunction` "VTBlend_Linear") 0.0 false))
  (`Actor.DisableInput` (`self.K2_GetPawn`) self)
  ; il guardiano starebbe davanti alla camera del menu: nascosto finche' non si gioca
  (`Actor.SetActorHiddenInGame` (`self.K2_GetPawn`) true)
  (`UserWidget.AddToViewport` (`self.Menu`) 10)
  (`self.ModoInterfaccia` (`self.Menu`))
  (`{MENU}.Focalizza` (`self.Menu`)))

(fn `MostraFine`
  (set `self.Stato` 3)
  (`Actor.DisableInput` (`self.K2_GetPawn`) self)
  (`UserWidget.AddToViewport` (`self.Fine`) 10)
  (`self.ModoInterfaccia` (`self.Fine`))
  (`{FINE}.Focalizza` (`self.Fine`)))

(fn `ModoInterfaccia`
  (params (Schermata :type "Widget Object Reference"))
  (`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` self Schermata (enumliteral `EMouseLockMode` "DoNotLock") false true)
  (set `self.bShowMouseCursor` true))

(fn `ModoGioco`
  (`WidgetBlueprintLibrary.SetInputMode_GameOnly` self true)
  (set `self.bShowMouseCursor` false))

(fn `Controlla`
  ; ogni quarto di secondo: HUD visibile solo in gioco e in pausa; fine della prova quando il GameMode e' al passo 3
  (bind huds (`WidgetBlueprintLibrary.GetAllWidgetsOfClass` :`WidgetClass` "{HUD}.WBP_HUD_C" :`TopLevelOnly` true))
  (bind visto (or (== (`self.Stato`) 1) (== (`self.Stato`) 2)))
  (for h huds (`Widget.SetVisibility` h (select `bool` visto :true {VIS.format("HitTestInvisible")} :false {VIS.format("Collapsed")})))
  (if (and (== (`self.Stato`) 1) (not (`self.FineInArrivo`)))
    (bind gm (cast `{GM}` (`GameplayStatics.GetGameMode`)))
    (if (>= (`{GM}.Passo` gm) 3)
      (set `self.FineInArrivo` true)
      (`KismetSystemLibrary.K2_SetTimer` self "MostraFine" 2.5 false))))

(fn `SegnaDispositivo`
  (params (Pad :type Boolean))
  ; l'ultimo dispositivo usato decide il segno del tasto (E o X) in tutti i WBP_Tasto a schermo
  (if (!= Pad (`self.UsaPad`))
    (set `self.UsaPad` Pad)
    (bind segni (`WidgetBlueprintLibrary.GetAllWidgetsOfClass` :`WidgetClass` "{TASTO}.WBP_Tasto_C" :`TopLevelOnly` false))
    (for s segni (`{TASTO}.ImpostaPad` (cast `{TASTO}` s) Pad))))

(fn `ApplicaVolume`
  (`GameplayStatics.SetSoundMixClassOverride` "{MIX}.MIX_Opzioni" "{SC_MASTER}.SC_Master" (`self.Volume`) 1.0 0.1 true))

(fn `CaricaOpzioni`
  (if (`GameplayStatics.DoesSaveGameExist` "Opzioni" 0)
    (bind sg (cast `{SG}` (`GameplayStatics.LoadGameFromSlot` "Opzioni" 0)))
    (set `self.Volume` (`{SG}.Volume` sg))
    (set `self.Sensibilita` (`{SG}.Sensibilita` sg))))

(fn `SalvaOpzioni`
  (bind sg (cast `{SG}` (`GameplayStatics.CreateSaveGameObject` "{SG}.SG_Opzioni_C")))
  (set `{SG}.Volume` sg (`self.Volume`))
  (set `{SG}.Sensibilita` sg (`self.Sensibilita`))
  (`GameplayStatics.SaveGameToSlot` sg "Opzioni" 0))
"""


async def controller():
    p = CTRL
    if eal.does_asset_exist(p):
        # gia' usato dalla GameMode: non si cancella (vedi wbp), si riscrivono solo i grafi sul posto
        apri(p)
        await dsl(p, DSL_CTRL)
        await call_tool(BT + "CompileBlueprint", blueprint=ref(p))
        salva(p)
        return p
    await call_tool(BT + "Create", folderPath=UI, assetName="BP_ControllerRegia", assetType={"refPath": CTRL_BASE})
    apri(p)
    await call_tool(BT + "AddInterface", blueprint=ref(p), interfaceClass={"refPath": REGIA + ".BPI_Regia_C"})
    await var(p, "Stato", "Integer", "0")
    await var(p, "OpzioniAperte", "Boolean", "false")
    await var(p, "FineInArrivo", "Boolean", "false")
    await var(p, "UsaPad", "Boolean", "false")
    await var(p, "Volume", "Float", "0.8")
    await var(p, "Sensibilita", "Float", "1.0")
    for n, c in (("Menu", MENU), ("Pausa", PAUSA), ("Opzioni", OPZIONI), ("Fine", FINE)):
        await var(p, n, f"{c} Object Reference")
    await funzioni(p, "FocalizzaCima", "Indietro", "ApriPausa", "MostraMenu", "MostraFine", "ModoInterfaccia", "ModoGioco",
                   "Controlla", "SegnaDispositivo", "ApplicaVolume", "CaricaOpzioni", "SalvaOpzioni")
    await dsl(p, DSL_CTRL)
    await call_tool(BT + "CompileBlueprint", blueprint=ref(p))
    # la telecamera la decide la regia: senza questo, il possesso del personaggio riporta la vista su di lui
    cdo = unreal.get_default_object(unreal.load_object(None, classe_c(p)))
    cdo.set_editor_property("auto_manage_active_camera_target", False)
    salva(p)
    return p


# --------------------------------------------------------------------------------------------------------
# 16. Aggancio al gioco esistente, senza riscrivere il gameplay:
#     - BPC_Interazione e BP_GameModeProva: stessi grafi di gameplay_blueprint.py, con WBP_HUD al posto del segnaposto
#     - BP_GameModeProva usa BP_ControllerRegia; la camera larga REG_Larga prende il tag VistaMenu (solo il tag)
#     - BP_GuardianoProva: la vista col mouse moltiplicata per la sensibilita' delle opzioni
GAMEPLAY_PY = os.path.join(RADICE, "07_progetti", "unreal", "gameplay", "gameplay_blueprint.py")
PG = f"{GP}/BP_GuardianoProva"
DSL_SENS = f"""
(event `EnhancedInput|/Game/Input/Actions/IA_MouseLook`
  (params (ActionValue :type "Vector2D Structure") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_MouseLook.IA_MouseLook"))
  (:`Triggered`
    ; sensibilita' del mouse: la legge dal controller (opzioni salvate), 1 = come prima
    (bind (pc ok) (cast `{CTRL}` (`self.GetController`) :!pure true))
    (if ok
        (`self.Aim` (* (.x ActionValue) (`{CTRL}.Sensibilita` pc)) (* (.y ActionValue) (`{CTRL}.Sensibilita` pc)))
      (else (`self.Aim` (.x ActionValue) (.y ActionValue))))))
"""


async def leggi_dsl(bp):
    r = await call_tool("BlueprintToolsets.BlueprintDslToolset.Read", assetPath=bp, scope="")
    return r["dsl"] if isinstance(r, dict) else str(r)


async def aggancia():
    esito = {}
    g = dict(globals())
    exec(open(GAMEPLAY_PY, encoding="utf-8").read(), g)
    vecchio = g["HUD"]

    def nuovo(t):
        return t.replace(vecchio + ".WBP_HUDProva_C", HUD + ".WBP_HUD_C").replace(vecchio, HUD)

    await call_tool(BT + "ChangeVariableType", blueprint=ref(COMP), variableName="HUD", typeText=f"{HUD} Object Reference")
    await dsl(COMP, nuovo(g["DSL_COMP"]))
    await call_tool(BT + "CompileBlueprint", blueprint=ref(COMP))
    salva(COMP)
    await dsl(GM, nuovo(g["DSL_GM"]))
    await call_tool(BT + "CompileBlueprint", blueprint=ref(GM))
    cdo = unreal.get_default_object(unreal.load_object(None, classe_c(GM)))
    cdo.set_editor_property("player_controller_class", unreal.load_object(None, classe_c(CTRL)))
    salva(GM)
    # sensibilita': si aggiunge solo l'evento; se la scrittura togliesse gli altri, si riscrive tutto il grafo.
    # Prima si rinfrescano i nodi: se il controller e' stato ricreato, il cast puntava alla classe cancellata.
    try:
        prima = await leggi_dsl(PG)
    except Exception:
        prima = ""   # grafo non leggibile (nodi orfani): la scrittura dell'evento li sostituisce
    await dsl(PG, DSL_SENS)
    dopo = await leggi_dsl(PG)
    if "ReceiveTick" in prima and "ReceiveTick" not in dopo:
        await dsl(PG, prima + "\n" + DSL_SENS)
        dopo = await leggi_dsl(PG)
    esito["pawn_ok"] = all(k in dopo for k in ("ReceiveTick", "IA_Interagisci", "IA_MouseLook"))
    await call_tool(BT + "CompileBlueprint", blueprint=ref(PG))
    salva(PG)
    # tag sulla camera larga (nessuna proprieta' della camera cambia)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    esito["livello"] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == "REG_Larga":
            tag = list(a.tags)
            if "VistaMenu" not in [str(t) for t in tag]:
                a.tags = tag + [unreal.Name("VistaMenu")]
            esito["vista"] = [str(t) for t in a.tags]
    les.save_current_level()
    scrivi_esito("aggancia", esito)
    return esito


async def tutto():
    """Rifa' tutta l'interfaccia (editor aperto, finestra di gioco chiusa). Dopo gameplay_blueprint.tutto()
    va sempre rieseguita: il gameplay ricrea il segnaposto e lo riaggancia al componente."""
    out = {}
    for f in (risorse, stile, testo, voce, tasto, cursore, pannello, regia, menu, pausa, opzioni, fine, hud,
              contorno, controller, aggancia):
        out[f.__name__] = str(await f())[:200]
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    scrivi_esito("tutto", out)
    return out
