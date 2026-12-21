"""
Esegue dentro l'editor di Unreal le ricette di un gioco (vedi prepara.py). Non si lancia a mano:
    UnrealEditor.exe <gioco>.uproject <mappa vuota> -ExecutePythonScript=".../esegui.py"
con la variabile d'ambiente GG_RICETTE = file JSON del lavoro:
    {"gioco": radice del gioco, "esito": file da scrivere, "chiudi": true,
     "ricette": [{"nome": "...", "script": "percorso .py", "funzione": "nome"}]}
"mappa" (facoltativa): alla fine si controlla che non le manchi nessun asset.
Ogni script trova gia' pronti: GIOCO (radice del gioco) e call_tool (gli strumenti dell'editor, plugin AllToolsets).
La funzione puo' essere normale o async. Un errore non ferma le ricette che seguono: finisce nell'esito.
"""
import asyncio
import inspect
import json
import os
import traceback

import unreal
from _editor_asyncio.editor_event_loop_manager import EditorEventLoopManager
from editor_toolset.toolsets.python_scripting import _ToolCaller

LAVORO = json.load(open(os.environ["GG_RICETTE"], encoding="utf-8"))


def scrivi(esito):
    with open(LAVORO["esito"], "w", encoding="utf-8") as f:
        json.dump(esito, f, indent=1, ensure_ascii=False, default=str)


def mancanti(mappa, registro):
    """Gli asset che la mappa usa, anche indirettamente, e che non ci sono: [{asset, usato_da}]."""
    opz = unreal.AssetRegistryDependencyOptions(include_soft_package_references=False, include_hard_package_references=True,
                                                include_searchable_names=False, include_soft_management_references=False,
                                                include_hard_management_references=False)
    visti, coda, vuoti = {mappa}, [mappa], []
    while coda:
        p = coda.pop()
        for q in registro.get_dependencies(p, opz) or []:
            q = str(q)
            if q in visti or not q.startswith("/Game/"):
                continue
            visti.add(q)
            if unreal.EditorAssetLibrary.does_asset_exist(q):
                coda.append(q)
            else:
                vuoti.append({"asset": q, "usato_da": p})
    return vuoti, len(visti)


async def tutte():
    esito = {"finito": False, "ricette": []}
    registro = unreal.AssetRegistryHelpers.get_asset_registry()
    while registro.is_loading_assets():
        await asyncio.sleep(0.5)
    for r in LAVORO["ricette"]:
        voce = {"nome": r["nome"], "ok": False}
        unreal.log(f"RICETTA {r['nome']}: inizio")
        try:
            g = {"__file__": r["script"], "__name__": "ricetta", "GIOCO": LAVORO["gioco"], "call_tool": _ToolCaller()}
            exec(compile(open(r["script"], encoding="utf-8").read(), r["script"], "exec"), g)
            x = g[r["funzione"]]()
            voce["dati"] = await x if inspect.isawaitable(x) else x
            voce["ok"] = True
        except Exception:
            voce["errore"] = traceback.format_exc()
            unreal.log_warning(f"RICETTA {r['nome']}: {voce['errore']}")
        esito["ricette"].append(voce)
        scrivi(esito)
    if LAVORO.get("mappa"):
        esito["mancanti"], esito["asset_visti"] = mancanti(LAVORO["mappa"], registro)
    esito["finito"] = True
    scrivi(esito)
    if LAVORO.get("chiudi", True):
        unreal.SystemLibrary.quit_editor()


# senza questo Unreal si chiude appena lo script e' stato letto, con una ricetta async ancora a meta'
unreal.EditorPythonScripting.set_keep_python_script_alive(True)
_compito = EditorEventLoopManager.get_or_create_loop().create_task(tutte())
