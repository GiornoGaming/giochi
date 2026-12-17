"""Foglio di confronto tavola modello / modello, parte Blender: rende il modello dalle stesse viste della tavola
(ortografiche, stessa scala e stesso allineamento, letti da misure.json) piu' due viste di tre quarti.
E' il controllo da mostrare all'utente prima di qualsiasi passaggio in Unreal (regola 16).

Uso nel Blender aperto, con il modello in scena (unica mesh visibile in render):
    p = r"D:/ai/GIOCHI/_tools/modello_da_concept/confronto_concept.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"CARTELLA": r"<cartella di lavoro con misure.json>", "USCITA": r"<foglio.png>"})
    aggiungere "GRIGIO": True per il controllo in grigio (prima di UV e texture)
    aggiungere "OGGETTO": "<nome>" se in scena ci sono altre mesh visibili (altrimenti si sovrappongono)
poi fuori da Blender:  python confronto_impagina.py <cartella di lavoro>
"""
import json
import math
import os

import bpy
from mathutils import Vector

with open(os.path.join(CARTELLA, "misure.json")) as f:      # noqa: F821  CARTELLA e USCITA arrivano da chi esegue
    VM = json.load(f)["viste"]
TMP = os.path.join(CARTELLA, "_confronto")                  # noqa: F821
os.makedirs(TMP, exist_ok=True)

s = bpy.context.scene
cam_d = bpy.data.cameras.new("CamConfronto")
cam = bpy.data.objects.new("CamConfronto", cam_d)
s.collection.objects.link(cam)
s.camera = cam
s.render.engine = "BLENDER_WORKBENCH"
sh = s.display.shading
sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "FLAT", "TEXTURE", False, False
if globals().get("GRIGIO"):                                  # controllo in grigio: forma senza colore
    sh.light, sh.color_type, sh.single_color = "STUDIO", "SINGLE", (0.62, 0.62, 0.62)
    sh.show_cavity, sh.cavity_type = True, "BOTH"
s.view_settings.view_transform = "Standard"
s.view_settings.look, s.view_settings.exposure, s.view_settings.gamma = "None", 0.0, 1.0   # colori della texture cosi' come sono
s.render.film_transparent = True
SOLO = globals().get("OGGETTO")                              # facoltativo: rende solo questo oggetto
for o in s.objects:
    o.hide_render = o.type != "MESH" or (SOLO is not None and o.name != SOLO)
ROT = {"fronte": (math.pi / 2, 0, 0), "lato": (math.pi / 2, 0, math.pi / 2), "retro": (math.pi / 2, 0, math.pi)}
viste, alto = [], 1.0
cam_d.type = "ORTHO"
for nome, v in VM.items():
    if not v["confronta"]:
        continue
    w, h, m = v["larghezza"], v["altezza"], v["m_px"]
    s.render.resolution_x, s.render.resolution_y = w, h
    cam_d.ortho_scale = max(w, h) * m
    scarto = (w / 2 - v["asse"]) * m                       # distanza tra il centro dell'immagine e l'asse dell'asset
    z = (v["suole"] - h / 2) * m
    alto = (v["suole"] - v["cima"]) * m
    cam.location = {"fronte": (scarto, -50, z), "retro": (-scarto, 50, z), "lato": (50, scarto, z)}[v["camera"]]
    cam.rotation_euler = ROT[v["camera"]]
    s.render.filepath = os.path.join(TMP, f"{nome}.png")
    bpy.ops.render.render(write_still=True)
    viste.append((nome, s.render.filepath))
cam_d.type, cam_d.lens = "PERSP", 110
s.render.resolution_x, s.render.resolution_y = 640, 730
quarti = []
for nome, gradi in (("tre_quarti_davanti", -35), ("tre_quarti_dietro", 145)):
    a, r = math.radians(gradi), alto * 3.5
    cam.location = (r * math.sin(-a), -r * math.cos(a), alto * 0.85)
    cam.rotation_euler = (Vector((0, 0, alto * 0.48)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = os.path.join(TMP, f"{nome}.png")
    bpy.ops.render.render(write_still=True)
    quarti.append(s.render.filepath)
bpy.data.objects.remove(cam)
with open(os.path.join(TMP, "confronto.json"), "w") as f:
    json.dump({"viste": viste, "quarti": quarti, "uscita": USCITA}, f)      # noqa: F821
result = {"dati": os.path.join(TMP, "confronto.json")}
