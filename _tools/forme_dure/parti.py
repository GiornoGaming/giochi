"""Parti mobili o sostituibili di un prop, da "parti" in asset.json: [{nome, pezzi, padre?, perno [x, avanti, z] in mm, asse? "X"|"Y"|"Z", prova? [da, a] in gradi}].
I perni si danno nelle coordinate Q di crea.py: x dal centro, avanti dal piano "davanti_mm" di asset.json, z da terra. Cio' che non e' in nessuna parte resta nel corpo.
La lancia passi.py ("parti"), sul modello da gioco o con texture aperto: muove ogni parte lungo la sua prova, conta i triangoli che entrano in cio' che sta fermo (oltre a quelli gia' a contatto da ferma), fotografa aperto e chiuso, poi rimette tutto a posto."""
from mathutils.bvhtree import BVHTree
PARTI = A.get("parti", []); OBS = {o.name: o for o in bpy.data.collections[A["nome"]].objects}
manca = [q for p in PARTI for q in p["pezzi"] if q not in OBS]; tutti_ = [q for p in PARTI for q in p["pezzi"]]
if manca or len(tutti_) != len(set(tutti_)): raise RuntimeError(f"parti: pezzi che mancano {manca} o ripetuti {[q for q in set(tutti_) if tutti_.count(q) > 1]}")
PER = {p["nome"]: p for p in PARTI}; CASA = {o.name: o.matrix_world.copy() for o in OBS.values()}
perno = lambda p: Vector((p["perno"][0], -(A.get("davanti_mm", 0) + p["perno"][1]), p["perno"][2])) / 1000
def discendenti(n): return PER[n]["pezzi"] + [q for p in PARTI if p.get("padre") == n for q in discendenti(p["nome"])]
def giro(p, gradi): c = perno(p); return Matrix.Translation(c) @ Matrix.Rotation(math.radians(gradi), 4, p.get("asse", "Z")) @ Matrix.Translation(-c)
def posa(angoli):
    """angoli {parte: gradi}; ogni parte segue anche il suo padre."""
    for n, o in OBS.items(): o.matrix_world = CASA[n]
    def m(n): p = PER[n]; g = giro(p, angoli.get(n, 0)); return m(p["padre"]) @ g if p.get("padre") else g
    for p in PARTI:
        for q in p["pezzi"]: OBS[q].matrix_world = m(p["nome"]) @ CASA[q]
    bpy.context.view_layer.update()
def albero(nomi, M=None):
    dg = bpy.context.evaluated_depsgraph_get(); V, F, chi = [], [], []
    for n in nomi:
        e = OBS[n].evaluated_get(dg); me = e.to_mesh(); k = len(V); T = (M or Matrix()) @ CASA[n]; V += [T @ v.co for v in me.vertices]
        for f in me.polygons: F.append([k + i for i in f.vertices]); chi.append(n)
        e.to_mesh_clear()
    return BVHTree.FromPolygons(V, F), chi
def tocchi(a, b): return {(a[1][i], b[1][j]) for i, j in a[0].overlap(b[0])}
def prova(passi_=12):
    posa({}); r = {}
    for p in PARTI:
        if "prova" not in p: continue
        mossi = discendenti(p["nome"]); fermi = albero([n for n in OBS if n not in mossi]); prima = tocchi(albero(mossi), fermi); nuovi = {}; da, a = p["prova"]
        for k in range(1, passi_ + 1):
            g = da + (a - da) * k / passi_
            for c in tocchi(albero(mossi, giro(p, g)), fermi) - prima: nuovi.setdefault(" in ".join(c), round(g))
        r[p["nome"]] = {"mosso": f"{da}..{a}", "contatti_nuovi": nuovi, "gia_a_contatto": len(prima)}
    return r
