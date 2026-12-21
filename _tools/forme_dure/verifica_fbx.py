"""Reimporta un FBX in una scena vuota e stampa triangoli, altezza, materiali; se ha ossa: quante, radici, vertici non rigidi.
blender -b --factory-startup -P verifica_fbx.py -- <file.fbx>"""
import bpy, sys
F = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.fbx(filepath=F)
m = next(o for o in bpy.data.objects if o.type == "MESH"); a = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
m.data.calc_loop_triangles(); z = [(m.matrix_world @ v.co).z for v in m.data.vertices]
e = {"tri": len(m.data.loop_triangles), "z_m": [round(min(z), 4), round(max(z), 4)], "materiali": [x.name for x in m.data.materials], "uv": [u.name for u in m.data.uv_layers]}
if a: e.update(ossa=len(a.data.bones), radici=[b.name for b in a.data.bones if not b.parent], non_rigidi=sum(len([g for g in v.groups if g.weight > 0]) != 1 for v in m.data.vertices))
print("ESITO", e)
