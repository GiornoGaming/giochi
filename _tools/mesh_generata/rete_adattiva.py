"""Alleggerisce una mesh densa mettendo triangoli larghi dove e' liscio e fitti sui dettagli (Decimate di Blender, per errore di superficie).
blender -b --factory-startup -P rete_adattiva.py -- <liscia.npz|densa.glb> uscita=triangoli [uscita2=triangoli2] ...   (in .glb)"""
import bpy, sys, time, numpy as np
f, *us = sys.argv[sys.argv.index("--") + 1:]; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
if f.endswith(".npz"):
    z = np.load(f); V = z["V"]; T = z["T"]; V = np.c_[V[:, 0], -V[:, 2], V[:, 1]]; m = bpy.data.meshes.new("rete"); m.vertices.add(len(V)); m.vertices.foreach_set("co", V.astype(np.float32).ravel()); m.loops.add(T.size); m.loops.foreach_set("vertex_index", T.ravel()); m.polygons.add(len(T)); m.polygons.foreach_set("loop_start", np.arange(0, T.size, 3)); m.update(calc_edges=True); o = bpy.data.objects.new("rete", m); sc.collection.objects.link(o)
else:
    import bmesh
    bpy.ops.import_scene.gltf(filepath=f); o = next(x for x in sc.objects if x.type == "MESH"); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-7); b.to_mesh(o.data); b.free()
bpy.context.view_layer.objects.active = o; o.select_set(True)
for q in sorted(us, key=lambda x: -int(x.rsplit("=", 1)[1])):      # dal piu' fitto al piu' leggero, ognuno riparte dal precedente
    u, n = q.rsplit("=", 1); g = o.modifiers.new("d", "DECIMATE"); g.ratio = int(n) / len(o.data.polygons); g.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d"); o.data.shade_smooth(); bpy.ops.export_scene.gltf(filepath=u, export_format="GLB", use_selection=True); print("RETE", u.split("/")[-1], len(o.data.polygons), round(time.time() - t0), "s", flush=True)
