"""
Genera i casi di prova del controllo di mesh: tre oggetti in un solo file, piu' l'FBX del caso buono.

    blender -b --python _tools/controlli/prove/genera_casi.py -- <cartella di uscita>

  buona_quad    scatola a soli quad, origine alla base, scala 1            -> deve passare senza avvisi
  a_triangoli   icosfera, tutta a triangoli, per il resto pulita           -> avviso sulla quota di quad
  con_difetti   una faccia a sei lati, una faccia doppia, una ad area zero, un vertice e uno spigolo sciolti,
                uno spigolo con tre facce, una faccia girata, scala 2 non applicata, origine al centro
                                                                           -> rosso, ogni difetto contato
I valori attesi stanno in attesi.json; li confronta prova_controlli.ps1.
I file generati (.blend, .fbx) non vanno su GitHub: si rifanno da qui.
"""
import os
import sys

import bmesh
import bpy

uscita = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(uscita, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def oggetto(nome, bm, posizione):
    mesh = bpy.data.meshes.new(nome)
    bm.to_mesh(mesh)
    bm.free()
    ogg = bpy.data.objects.new(nome, mesh)
    ogg.location = posizione
    bpy.context.scene.collection.objects.link(ogg)
    return ogg


def scatola(lato=0.8, tagli=3):
    """Cubo suddiviso, solo quad, con la base a quota zero."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=lato)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=tagli, use_grid_fill=True)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0, lato / 2))
    return bm


# 1. caso buono
oggetto("buona_quad", scatola(), (0, 0, 0))

# 2. tutta a triangoli
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.4)
bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0, 0.4))
bm.verts.ensure_lookup_table()
basso = min(v.co.z for v in bm.verts)
bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0, -basso))
oggetto("a_triangoli", bm, (1.5, 0, 0))

# 3. con difetti
bm = scatola()
bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0, -0.4))          # origine al centro, non alla base
bm.faces.ensure_lookup_table()
bm.edges.ensure_lookup_table()
alto = [f for f in bm.faces if f.normal.z > 0.9]
# faccia a sei lati: si scioglie lo spigolo tra due quad complanari del lato superiore
comune = next(e for e in alto[0].edges if len(e.link_faces) == 2 and all(f in alto for f in e.link_faces))
bmesh.ops.dissolve_edges(bm, edges=[comune], use_verts=False)
bm.faces.ensure_lookup_table()
# faccia doppia: copia di un quad del fianco, negli stessi punti
fianco = [f for f in bm.faces if f.normal.x > 0.9]
bmesh.ops.duplicate(bm, geom=[fianco[0]])
# faccia girata
fianco[5].normal_flip()
# spigolo con tre facce: un'aletta attaccata a uno spigolo del lato inferiore
bm.faces.ensure_lookup_table()
sotto = [f for f in bm.faces if f.normal.z < -0.9]
sp = next(e for e in sotto[5].edges if len(e.link_faces) == 2 and all(f in sotto for f in e.link_faces))
a, b = sp.verts
bm.faces.new((a, b, bm.verts.new((b.co.x, b.co.y, b.co.z - 0.2)),
              bm.verts.new((a.co.x, a.co.y, a.co.z - 0.2))))
# faccia ad area zero: tre vertici in linea
bm.faces.new((bm.verts.new((0.6, 0, 0)), bm.verts.new((0.7, 0, 0)), bm.verts.new((0.8, 0, 0))))
# vertice sciolto e spigolo sciolto
bm.verts.new((0, 0.6, 0.6))
bm.edges.new((bm.verts.new((0, 0.6, 0)), bm.verts.new((0, 0.7, 0))))
difetti = oggetto("con_difetti", bm, (3.5, 0, 0.8))
difetti.scale = (2, 2, 2)                                              # scala non applicata

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(uscita, "casi_mesh.blend"))

# FBX del solo caso buono, per provare anche la lettura degli .fbx
for o in bpy.context.scene.objects:
    o.select_set(o.name == "buona_quad")
bpy.ops.export_scene.fbx(filepath=os.path.join(uscita, "SM_BuonaQuad.fbx"), use_selection=True,
                         axis_forward="-Y", axis_up="Z", mesh_smooth_type="FACE")
print("CASI_GENERATI", uscita)
