"""Reimporta gli FBX di un prop a pezzi, li rimonta con parti.json e li confronta con il modello di lavoro.
blender -b <lavoro>_uv.blend -P verifica_pezzi.py -- <cartella dell'asset> <cartella dei FBX>"""
import bpy, json, sys
from mathutils import Vector
B, D = sys.argv[sys.argv.index("--") + 1:][:2]; A = json.load(open(B + "/asset.json", encoding="utf-8")); P = json.load(open(D + "/parti.json", encoding="utf-8"))["pezzi"]
fuori = {q for p in A["parti"] if "usa" in p for q in p["pezzi"]}
def ingombro(ps): return [[round(f(p[i] for p in ps), 4) for i in range(3)] for f in (min, max)]
prima = ingombro([o.matrix_world @ v.co for o in bpy.data.collections[A["nome"]].objects if o.name not in fuori for v in o.data.vertices])
def posto(n):      # posizione assoluta in cm, assi di Blender
    e = P.get(n, {}); p = Vector(e.get("posizione_cm", (0, 0, 0))); p.y = -p.y
    return p + (posto(e["padre"]) if e.get("padre") else Vector((0, 0, 0)))
tutti, tri, err = [], 0, []
for n, e in P.items():
    if "usa" in e: print("RIMANDO", n, "->", e["usa"]); continue
    era = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f"{D}/{n}.fbx"); nu = [o for o in bpy.data.objects if o not in era]; o = nu[0]
    o.data.calc_loop_triangles(); t = len(o.data.loop_triangles); tri += t; m = [x.name.split(".")[0] for x in o.data.materials]
    if len(nu) != 1 or t != e["triangoli"] or m != e["materiali"] or len(o.data.uv_layers) != 1: err.append((n, len(nu), t, m, len(o.data.uv_layers)))
    tutti += [o.matrix_world @ v.co + posto(n) / 100 for v in o.data.vertices]
dopo = ingombro(tutti); print("ESITO", {"pezzi": len(P), "triangoli": tri, "scarto_max_mm": round(max(abs(a - b) for x, y in zip(prima, dopo) for a, b in zip(x, y)) * 1000, 2), "ingombro_m": dopo, "errori": err})
