"""Giro in grigio: il modello senza colore da 8 direzioni (ogni 45 gradi) x 3 altezze (-35, 0, +35 gradi), corpo intero
e, se data, testa da vicino. Le viste di fronte e di lato possono passare mentre il modello e' rovinato da sopra e da
sotto: questo foglio e' il controllo da mostrare all'utente prima di UV e texture.

Uso nel Blender aperto:
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"CARTELLA": r"<cartella di lavoro>", "ALTEZZA": 1.47, "TESTA_Z": 1.2})      TESTA_Z facoltativa
poi:  python giro_impagina.py <cartella di lavoro> <foglio.png>
"""
import math
import os

import bpy
from mathutils import Vector

TMP = os.path.join(CARTELLA, "_giro")                         # noqa: F821
os.makedirs(TMP, exist_ok=True)
s = bpy.context.scene
cam_d = bpy.data.cameras.new("CamGiro")
cam = bpy.data.objects.new("CamGiro", cam_d)
s.collection.objects.link(cam)
s.camera = cam
s.render.engine = "BLENDER_WORKBENCH"
sh = s.display.shading
sh.light, sh.color_type, sh.single_color = "STUDIO", "SINGLE", (0.62, 0.62, 0.62)
sh.show_cavity, sh.cavity_type, sh.show_shadows, sh.show_backface_culling = True, "BOTH", False, False
s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
s.render.film_transparent = True
s.render.resolution_x, s.render.resolution_y = 360, 420
for o in s.objects:
    o.hide_render = o.type != "MESH"
H = ALTEZZA                                                   # noqa: F821
gruppi = [("corpo", Vector((0, 0, H * 0.5)), H * 1.25)]
if globals().get("TESTA_Z"):
    gruppi.append(("testa", Vector((0, 0, TESTA_Z)), H * 0.42))           # noqa: F821
cam_d.type = "ORTHO"
for nome, centro, campo in gruppi:
    cam_d.ortho_scale = campo
    for alt in (35, 0, -35):
        for az in range(0, 360, 45):
            a, e = math.radians(az), math.radians(alt)
            cam.location = centro + 20 * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
            cam.rotation_euler = (centro - cam.location).to_track_quat("-Z", "Y").to_euler()
            s.render.filepath = os.path.join(TMP, f"{nome}_{alt:+03d}_{az:03d}.png")
            bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(cam)
result = {"cartella": TMP, "gruppi": [g[0] for g in gruppi]}
