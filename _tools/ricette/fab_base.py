"""
I materiali e le texture base di Fab (M_MS_*, T_Default*) che gli asset Megascans e i nostri materiali cercano in
/Game/Fab. Di solito li porta Fab con il primo "Add to Project"; se manca qualcosa si duplica dal suo plugin.
In da_scaricare.json: "script": "comune/fab_base.py", "funzione": "fab_base", dopo i pacchetti Megascans.
"""
import unreal

CARTELLE = ("MaterialParameterCollection", "Textures", "MaterialFunctions", "Materials")


def fab_base():
    eal, n = unreal.EditorAssetLibrary, 0
    for c in CARTELLE:
        for p in eal.list_assets(f"/Fab/{c}", recursive=True, include_folder=False):
            da = p.split(".")[0]
            a = "/Game" + da
            if not eal.does_asset_exist(a):
                if not eal.duplicate_asset(da, a):
                    raise RuntimeError(f"non riesco a copiare {da}")
                eal.save_asset(a, only_if_is_dirty=False)
                n += 1
    return {"copiati": n}
