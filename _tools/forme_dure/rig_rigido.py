"""Scheletro con i nomi del manichino di Unreal, pesi rigidi (un pezzo, un osso), pose di prova con i contatti nuovi tra pezzi. La lancia passi.py ("rig"),
su <lavoro>_uv.blend aperto. Ossa, regole e pose stanno in ossa.py dell'asset. Salva <lavoro>_rig.blend e controlli_rig/."""
import numpy as np
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
O = B + "/controlli_rig"; os.makedirs(O, exist_ok=True); sc = bpy.context.scene
S = A["altezza_m"] / (A["px_terra"] - A["px_cima"]); P = lambda x, av, y: Vector((x, -av, A["px_terra"] - y)) * S
exec(compile(open(B + "/ossa.py", encoding="utf-8").read(), B + "/ossa.py", "exec"))
OSSA = {n: (Vector(a), Vector(b), p) for n, a, b, p in CENTRO}; sp = lambda v: Vector((-v[0], v[1], v[2]))
for l in "lr":
    for n, a, b, p in SIN: OSSA[f"{n}_{l}"] = (Vector(a), Vector(b), p) if l == "l" else (sp(a), sp(b), p[:-2] + "_r" if p.endswith("_l") else p)
def osso(n):
    for pre, o in REGOLE:
        if any(n == p or n.startswith(p + "_") for p in pre): return o if o in OSSA else f"{o}_{n[-1].lower()}"
    raise RuntimeError("pezzo senza osso: " + n)
obs = list(bpy.data.collections[A["nome"]].objects); mappa = {o.name: osso(o.name) for o in obs}
arm = bpy.data.armatures.new("Armature"); ao = bpy.data.objects.new("Armature", arm); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode="EDIT")
for n, (a, b, p) in OSSA.items():
    e = arm.edit_bones.new(n); e.head, e.tail, e.roll = a, b, 0
    if p: e.parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT"); arm.display_type = "STICK"; ao.show_in_front = True
for o in obs: o.vertex_groups.clear(); o.vertex_groups.new(name=mappa[o.name]).add(range(len(o.data.vertices)), 1, "REPLACE")
pezzi = {o.name: ([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for o in obs}      # per la prova di compenetrazione
for o in bpy.context.selected_objects: o.select_set(False)
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; ob.name = ob.data.name = "SK_" + A["nome"]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for n in ("isola", "taglio"):
    if n in ob.data.attributes: ob.data.attributes.remove(ob.data.attributes[n])
ob.parent = ao; ob.modifiers.new("Armature", "ARMATURE").object = ao
contesi = sum(len(v.groups) != 1 for v in ob.data.vertices)
# ---------- pose di prova (assi del mondo: X fianco, Y avanti-indietro, Z verticale)
RIP = {b.name: b.matrix_local.to_3x3() for b in arm.bones}
for b in ao.pose.bones: b.rotation_mode = "QUATERNION"
def posa(r):
    for b in ao.pose.bones: b.rotation_quaternion = Quaternion()
    for n, gg in r.items():
        q = Matrix.Identity(3)
        for a, g in gg: q = Matrix.Rotation(math.radians(g), 3, a) @ q
        ao.pose.bones[n].rotation_quaternion = (RIP[n].inverted() @ q @ RIP[n]).to_quaternion()
    bpy.context.view_layer.update()
def contatti():
    al = {}
    for n, (v, f) in pezzi.items():
        m = ao.pose.bones[mappa[n]].matrix @ arm.bones[mappa[n]].matrix_local.inverted(); al[n] = BVHTree.FromPolygons([m @ p for p in v], f)
    ks = list(al); return {(a, b) for i, a in enumerate(ks) for b in ks[i + 1:] if mappa[a] != mappa[b] and al[a].overlap(al[b])}
hh = A["altezza_m"] / 1.2; ao.hide_render = True; base = None; nuovi = {}
for n, r in POSE.items():
    posa(r); c = contatti()
    if base is None: base = c
    nuovi[n] = sorted(f"{a}/{b}" for a, b in c - base); scatta(f"{O}/{n}.png", Vector((2.2, -4.2, 1.1)) * hh, Vector((0, -.05, .6)) * hh, lente=85, res=(600, 600))
posa({}); bpy.ops.wm.save_as_mainfile(filepath=B + "/" + A["lavoro"] + "_rig.blend")
esito = {"ossa": len(OSSA), "vertici_non_rigidi": contesi, "contatti_nuovi": {k: (len(v), v[:9]) for k, v in nuovi.items()}, "pezzi_per_osso": {o: [k for k, v in mappa.items() if v == o] for o in sorted(set(mappa.values()))}}
