"""
Importa un FBX pubblicato dentro un progetto Unreal, senza aprire l'editor a mano.
Gira dentro Unreal (Python dell'editor), lanciato cosi':

    $env:GIOCHI_FBX  = 'percorso\\del\\gioco\\02_modelli\\props\\nome\\SM_Nome.fbx'
    $env:GIOCHI_DEST = '/Game/NomeGioco/Environment/Props'
    UnrealEditor-Cmd.exe progetto.uproject -run=pythonscript -script=_tools\\unreal_importa_fbx.py -unattended -nosplash -nullrhi

Regola 16: prima di importare controlla che l'asset sia segnato "approvato" nella colonna "Ok dell'utente" di
00_design/ASSET_LIST.md del gioco. Se non lo e', o se la lista non si trova, NON importa e stampa
"RISULTATO rifiutato=...". Non c'e' un'opzione per saltare il controllo: l'ok lo scrive l'utente nella lista.
  - il gioco si riconosce risalendo le cartelle dall'FBX (che quindi deve stare nel pubblicato del gioco);
    GIOCHI_ASSET_LIST indica un'altra lista;
  - il nome dell'asset e' il nome del file senza estensione; GIOCHI_ASSET lo cambia, per un FBX che e' un pezzo
    di un asset della lista (es. SM_Baule_Coperchio.fbx dell'asset SM_Baule);
  - eseguito con exec() dall'MCP, dove __file__ non esiste, serve GIOCHI_TOOLS = cartella _tools.

Stampa una riga "RISULTATO ..." con triangoli e dimensioni in cm dell'asset importato. I triangoli si contano con
get_static_mesh_description(0).get_triangle_count(): get_num_triangles(0) da' un numero piu' basso del reale.
"""

import os
import sys

import unreal

try:
    _tools = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _tools = os.environ.get("GIOCHI_TOOLS", "")
sys.path.insert(0, os.path.join(_tools, "controlli"))


def permesso(fbx):
    """(True, motivo) solo se l'asset e' segnato approvato nella lista del gioco. Ogni dubbio vale un no."""
    try:
        import asset_list
    except ImportError:
        return False, f"non trovo _tools/controlli/asset_list.py (cartella _tools: '{_tools}'; impostare GIOCHI_TOOLS)"
    lista = os.environ.get("GIOCHI_ASSET_LIST") or asset_list.lista_del_gioco(fbx)
    if not lista:
        return False, f"nessun 00_design/ASSET_LIST.md sopra {fbx}: l'FBX deve stare nel pubblicato del gioco"
    nome = os.environ.get("GIOCHI_ASSET") or os.path.splitext(os.path.basename(fbx))[0]
    return asset_list.approvato(lista, nome)


def conta_triangoli(mesh):
    return mesh.get_static_mesh_description(0).get_triangle_count()


def importa(fbx, dest):
    ok, motivo = permesso(fbx)
    if not ok:
        unreal.log_error(f"RISULTATO rifiutato={os.path.basename(fbx)} motivo={motivo} (regola 16: niente Unreal senza ok su modello e texture)")
        return False
    unreal.log(f"RISULTATO permesso={motivo}")

    task = unreal.AssetImportTask()
    task.filename = fbx
    task.destination_path = dest
    task.automated = True
    task.replace_existing = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    percorsi = list(task.get_editor_property("imported_object_paths"))
    unreal.log(f"RISULTATO importati={percorsi}")
    for p in percorsi:
        asset = unreal.load_asset(p.split(".")[0])
        if isinstance(asset, unreal.StaticMesh):
            box = asset.get_bounding_box()
            dim = box.max - box.min
            mats = [str(m.material_slot_name) for m in asset.static_materials]
            unreal.log(f"RISULTATO mesh={asset.get_name()} triangoli={conta_triangoli(asset)} "
                       f"dimensioni_cm=({dim.x:.1f}, {dim.y:.1f}, {dim.z:.1f}) "
                       f"base_z={box.min.z:.2f} materiali={mats}")
    return True


if os.environ.get("GIOCHI_FBX"):
    ESITO_IMPORT = importa(os.environ["GIOCHI_FBX"], os.environ["GIOCHI_DEST"])
