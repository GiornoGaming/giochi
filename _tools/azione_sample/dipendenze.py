# Eseguito nel progetto di esempio (commandlet pythonscript): elenca le clip dell'azione e tutto quello da cui
# dipendono (scheletro, mesh, curve, materiali), per copiarle nel gioco. Configurazione dalla variabile AZIONE_CFG.
import unreal, json, os
cfg = json.load(open(os.environ["AZIONE_CFG"], encoding="utf-8"))
radici = list(cfg["clip"].keys()) + [cfg["mesh_fonte"]] + cfg.get("altro_da_copiare", [])
reg = unreal.AssetRegistryHelpers.get_asset_registry(); reg.search_all_assets(True)
opt = unreal.AssetRegistryDependencyOptions(include_soft_package_references=False, include_hard_package_references=True)
visti, coda = set(), list(radici)
while coda:
    p = coda.pop()
    if p in visti or not p.startswith("/Game/"): continue
    visti.add(p)
    coda += [str(d) for d in (reg.get_dependencies(p, opt) or [])]
json.dump(sorted(visti), open(os.environ["AZIONE_DIP"], "w"), indent=1)
unreal.log("DIPENDENZE %d" % len(visti))
