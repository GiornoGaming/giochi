"""UV e dati per il pittore: versione da gioco, smussi applicati, isole dalle facce, un atlante, occlusione cotta. La lancia passi.py ("uv").
Salva <lavoro>_uv.blend, texture/mesh.npz, texture/ao.png, texture/layout.png.
Le classi "trasparente" non fanno ombra, non nascondono ciò che sta dietro e prendono un secondo materiale, M_<nome>_Vetro, sulle stesse UV."""
import json
import numpy as np
from mathutils.bvhtree import BVHTree
import bx_uvbake as UB
U = B + "/texture"; os.makedirs(U, exist_ok=True); os.path.exists(U + "/uv_esito.json") and os.remove(U + "/uv_esito.json"); RES = A.get("risoluzione", 2048)
obs = list(bpy.data.collections[A["nome"]].objects)
TUTTI = {"M_" + c["nome"] for c in A["classi"] if c.get("bordi") == "tutti"}
for o in obs:      # classi con "bordi": "tutti": ogni bordo smussato si segna, il pittore decide quanto si consuma
    if o.data.materials[0].name in TUTTI:
        for m in o.modifiers:
            if m.type == "BEVEL": m.material = 1
for o in obs:      # facce oltre quattro lati divise subito: i controlli di bx_uvbake le riempiono a ventaglio e su una lastra con un foro vedono sovrapposizioni che non ci sono
    m = o.modifiers.new("Triangola", "TRIANGULATE"); m.min_vertices = 5; m.keep_custom_normals = True; m.use_pin_to_last = True; o.modifiers.move(o.modifiers.find(m.name), len(o.modifiers) - 1)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
nuove = {o.name: bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg) for o in obs}
for o in obs: o.modifiers.clear(); o.data = nuove[o.name]; o.data.name = o.name
for o in list(bpy.data.objects):
    if o not in obs: bpy.data.objects.remove(o, do_unlink=True)
CLASSI = ["M_" + c["nome"] for c in A["classi"]]
classe = {o.name: CLASSI.index(o.data.materials[0].name) for o in obs}
TRASP = {o.name for o in obs if A["classi"][classe[o.name]]["tipo"] == "trasparente"}; pieni = [o for o in obs if o.name not in TRASP]
for o in obs:
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); li, lt = bm.faces.layers.int.get("isola"), bm.faces.layers.int.get("taglio")
    forte = math.radians(A["cuciture_gradi"][o.name]) if o.name in A.get("cuciture_gradi", {}) else 9      # pezzi tagliati da booleane: cucitura anche sugli spigoli vivi
    for e in bm.edges:
        if len(e.link_faces) != 2: e.seam = True; continue
        a, b = e.link_faces; e.seam = a[li] != b[li] or {a[lt], b[lt]} == {1, 2} or e.calc_face_angle(0) > forte
    bm.to_mesh(me); bm.free()
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="UVMap")
if set(A.get("densita", {})) - {o.name for o in obs}: raise RuntimeError(f"densita: pezzi che mancano {sorted(set(A['densita']) - {o.name for o in obs})}")
info = {}
for o in obs:
    UB.cut_to_disks(o, view_dirs=((0, -1, 0),)); r = UB.unwrap(o, method="BEST"); UB.normalize_texel_density(o, 1000, RES)
    if (k := A.get("densita", {}).get(o.name, 1)) != 1:      # scritte e pezzi da guardare da vicino: k volte i pixel per metro degli altri
        for l in o.data.uv_layers.active.data: l.uv = l.uv * k
    if any(r["unsolved_faces"].values()) or r["folding_islands"]: info[o.name] = (str(r["unsolved_faces"])[:80], str(r["folding_islands"])[:80])
# isole che nessuno vede mai (sepolte): un terzo della densita'
V, F = [], []
for o in pieni:
    k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
bvh = BVHTree.FromPolygons(V, F); rng = np.random.default_rng(1); D = [Vector(x).normalized() for x in rng.normal(size=(48, 3))]
sep = 0
for o in obs:
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; visti = set()
    for f0 in bm.faces:
        if f0.index in visti: continue
        isl, coda = [], [f0]; visti.add(f0.index)
        while coda:
            f = coda.pop(); isl.append(f)
            for e in f.edges:
                if not e.seam:
                    for g in e.link_faces:
                        if g.index not in visti: visti.add(g.index); coda.append(g)
        lib = False
        for f in isl:
            for p in [f.calc_center_median()] + [v.co.lerp(f.calc_center_median(), .1) for v in f.verts]:
                if any(d.dot(f.normal) > .05 and bvh.ray_cast(p + f.normal * 4e-4, d, 3)[0] is None for d in D): lib = True; break
            if lib: break
        if not lib:
            sep += 1
            for f in isl:
                for l in f.loops: l[uv].uv *= .3
    bm.to_mesh(me); bm.free()
pk = UB.pack(obs, tex_res=RES, gap_px=8)
mat, mat_v = [bpy.data.materials.get(n) or bpy.data.materials.new(n) if n else None for n in ("M_" + A["nome"], "M_" + A["nome"] + "_Vetro" if TRASP else None)]
# dati per il pittore
T = {k: [] for k in ("pos", "uv", "nor", "ob", "cl", "us")}
for k, o in enumerate(obs):
    me = o.data; me.calc_loop_triangles(); cn = me.corner_normals; uv = me.uv_layers.active.data
    for t in me.loop_triangles:
        T["pos"].append([o.matrix_world @ me.vertices[i].co for i in t.vertices]); T["uv"].append([uv[i].uv[:] for i in t.loops]); T["nor"].append([cn[i].vector[:] for i in t.loops])
        T["ob"].append(k); T["cl"].append(classe[o.name]); T["us"].append(t.material_index == 1)
np.savez(U + "/mesh.npz", nomi=np.array([o.name for o in obs]), **{k: np.array(v, dtype=np.float32 if k in ("pos", "uv", "nor") else np.int32) for k, v in T.items()})
for o in obs:
    me = o.data; me.materials.clear(); me.materials.append(mat_v if o.name in TRASP else mat); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.update()
uvt = np.array(T["uv"]); a = np.abs(np.cross(uvt[:, 1] - uvt[:, 0], uvt[:, 2] - uvt[:, 0])).sum() / 2
# controllo d'insieme sull'atlante: copia unita
bpy.ops.object.select_all(action="DESELECT"); cop = []
for o in obs: c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.select_set(True); cop.append(c)
bpy.context.view_layer.objects.active = cop[0]; bpy.ops.object.join(); ins = bpy.context.view_layer.objects.active; ins.name = "insieme"
q = UB.uv_qa(ins, RES, gap_px=8, max_islands_listed=4); ver = UB.uv_verdict(q, "game"); UB.uv_layout_image(ins, U + "/layout.png", res=1400); bpy.data.objects.remove(ins, do_unlink=True)
# occlusione da contatto (8 cm): serve al pittore per lo sporco e va nel canale R di ORM
# Una copia unita e una cottura sola, sulla scheda video se c'e' (altrimenti processore); le preferenze di Blender tornano com'erano
def scheda_video():
    ad = bpy.context.preferences.addons.get("cycles"); p = ad and ad.preferences
    if not p: return None, lambda: None
    era = p.compute_device_type; usi = {}
    def torna():
        for d in p.devices:
            if (d.type, d.id) in usi: d.use = usi[d.type, d.id]
        p.compute_device_type = era
    for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try: p.compute_device_type = t; p.get_devices()
        except TypeError: continue
        g = [d for d in p.devices if d.type == t]
        if g:
            for d in p.devices: usi[d.type, d.id] = d.use; d.use = d.type == t
            return t, torna
    torna(); return None, lambda: None
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 256; scheda, torna = scheda_video(); sc.cycles.device = "GPU" if scheda else "CPU"
w = bpy.data.worlds.get("Servizio") or bpy.data.worlds.new("Servizio"); sc.world = w; w.light_settings.distance = .08
im = bpy.data.images.get("AO_cotta"); im and bpy.data.images.remove(im)
im = bpy.data.images.new("AO_cotta", RES, RES, float_buffer=False); im.colorspace_settings.name = "Non-Color"
mat.use_nodes = True; nt = mat.node_tree; nd = nt.nodes.new("ShaderNodeTexImage"); nd.image = im
for x in nt.nodes: x.select = False
nd.select = True; nt.nodes.active = nd
bpy.ops.object.select_all(action="DESELECT"); cop = []; nasc = {o.name: o.hide_render for o in obs}
for o in obs: o.hide_render = True
for o in pieni: c = o.copy(); c.data = o.data.copy(); c.hide_render = False; sc.collection.objects.link(c); c.select_set(True); cop.append(c)
bpy.context.view_layer.objects.active = cop[0]; bpy.ops.object.join(); uni = bpy.context.view_layer.objects.active
try: cotto = bpy.ops.object.bake(type="AO", margin=2, use_clear=True)
finally:
    torna(); bpy.data.objects.remove(uni, do_unlink=True)
    for o in obs: o.hide_render = nasc[o.name]
im.filepath_raw = U + "/ao.png"; im.file_format = "PNG"; im.save(); nt.nodes.remove(nd); sc.render.engine = "BLENDER_EEVEE"
bpy.ops.wm.save_as_mainfile(filepath=B + "/" + A["lavoro"] + "_uv.blend")
esito = {"ao": str(cotto), "ao_su": scheda or "processore", "sovrapposti_pct": q["overlap_px_pct"], "problemi": info, "sepolte": sep, "area": round(float(a), 3), "verdetto": str(ver)[:1500], "qa": {k: v for k, v in q.items() if isinstance(v, (int, float, bool))}, "tri": len(T["ob"])}
json.dump(esito, open(U + "/uv_esito.json", "w", encoding="utf-8"), indent=1, default=str)      # la cottura dura piu' di una chiamata MCP: l'esito si legge da qui
