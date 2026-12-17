"""Texture piatta 1:1 sul layout UV: mai per proiezione.

Prende un mesh che ha un attributo intero di faccia "colore" (indice in COLORI) e dipinge ogni faccia con il suo colore pieno direttamente nello spazio UV, allargando i bordi delle isole di qualche pixel
(cosi' il filtro della texture non pesca il fondo). Scrive la texture come file a parte e un secondo file con il layout
UV disegnato sopra: e' la base su cui si puo' dipingere a mano.

Uso, dentro lo script che costruisce il modello (Blender aperto, oggetto in Object Mode):
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"OGGETTO": ob, "COLORI": [(r, g, b) sRGB 0-1, ...], "LATO": 1024,
          "USCITA": r"<T_Nome_D.png>", "USCITA_LAYOUT": r"<layout.png>"})
Con "UV_PRONTE": True usa le UV che il mesh ha gia (la via giusta: isole unite, cuciture scelte); senza, le apre in
automatico con Smart UV (tante isole piccole: va bene solo per colori pieni).
"SOLO_FILE": True scrive solo l immagine (per una seconda mappa, es. emissione) senza toccare UV e materiale.
Facoltativi: "MARGINE": 0.012 (spazio tra le isole), "ANGOLO": 66 (gradi, taglio delle isole), "ALLARGA": 4 (pixel).
"""
import math

import bpy
import numpy as np

ob, lato = OGGETTO, int(LATO)                                 # noqa: F821
me = ob.data
margine, angolo, allarga = globals().get("MARGINE", 0.012), globals().get("ANGOLO", 66), globals().get("ALLARGA", 4)

# --- UV: isole per angolo, impacchettate in un atlante unico ---------------------------------------
for o in bpy.context.scene.objects:
    o.select_set(False)
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
if not me.uv_layers:
    me.uv_layers.new(name="UVMap")
if not globals().get("UV_PRONTE"):                            # riserva: isole automatiche. Meglio UV fatte col pezzo
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angolo), island_margin=margine, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")

# --- pittura nello spazio UV: un triangolo alla volta, colore pieno ----------------------------------
me.calc_loop_triangles()
uv = np.zeros(len(me.loops) * 2, np.float32)
me.uv_layers.active.data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
colore = np.zeros(len(me.polygons), np.int32)
me.attributes["colore"].data.foreach_get("value", colore)
img = np.zeros((lato, lato, 3), np.float32)
pieno = np.zeros((lato, lato), bool)
for t in me.loop_triangles:
    p = uv[list(t.loops)] * lato
    x0, x1 = int(max(0, math.floor(p[:, 0].min()))), int(min(lato - 1, math.ceil(p[:, 0].max())))
    y0, y1 = int(max(0, math.floor(p[:, 1].min()))), int(min(lato - 1, math.ceil(p[:, 1].max())))
    if x1 < x0 or y1 < y0:
        continue
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
    if abs(d) < 1e-9:
        continue
    a = ((p[1, 1] - p[2, 1]) * (xs - p[2, 0]) + (p[2, 0] - p[1, 0]) * (ys - p[2, 1])) / d
    b = ((p[2, 1] - p[0, 1]) * (xs - p[2, 0]) + (p[0, 0] - p[2, 0]) * (ys - p[2, 1])) / d
    dentro = (a >= -0.02) & (b >= -0.02) & (a + b <= 1.02)
    img[y0:y1 + 1, x0:x1 + 1][dentro] = COLORI[colore[t.polygon_index]]            # noqa: F821
    pieno[y0:y1 + 1, x0:x1 + 1][dentro] = True
coperto = float(pieno.mean())
for _ in range(allarga):                                      # allarga i bordi delle isole nel vuoto
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        vicino, col = np.roll(pieno, (dy, dx), (0, 1)), np.roll(img, (dy, dx), (0, 1))
        nuovo = vicino & ~pieno
        img[nuovo] = col[nuovo]
        pieno = pieno | nuovo
img[~pieno] = np.mean(np.array(COLORI), axis=0)               # noqa: F821  fondo neutro, mai nero


def salva(nome, rgb, percorso):
    im = bpy.data.images.get(nome) or bpy.data.images.new(nome, lato, lato, alpha=False)
    im.colorspace_settings.name = "sRGB"
    im.pixels.foreach_set(np.concatenate([rgb, np.ones((lato, lato, 1), np.float32)], axis=2).ravel())
    im.filepath_raw, im.file_format = percorso, "PNG"
    im.save()
    return im


import os
texture = salva(os.path.splitext(os.path.basename(USCITA))[0], img, USCITA)                   # noqa: F821
if globals().get("USCITA_LAYOUT"):                            # la stessa texture con i bordi delle facce sopra
    carta = img.copy()
    for pol in me.polygons:
        pts = uv[list(pol.loop_indices)] * lato
        for q0, q1 in zip(pts, np.roll(pts, -1, axis=0)):
            n = int(max(abs(q1 - q0).max(), 1)) + 1
            xs = np.clip(np.linspace(q0[0], q1[0], n).astype(int), 0, lato - 1)
            ys = np.clip(np.linspace(q0[1], q1[1], n).astype(int), 0, lato - 1)
            carta[ys, xs] = (0.05, 0.05, 0.05)
    salva("layout_uv", carta, USCITA_LAYOUT)                  # noqa: F821
    bpy.data.images.remove(bpy.data.images["layout_uv"])

# --- materiale: la texture sul colore di base, niente altro -------------------------------------------
if not globals().get("SOLO_FILE"):                           # SOLO_FILE: una seconda mappa (es. emissione), senza materiale
    mat = bpy.data.materials.new(me.name.replace("SK_", "M_"))
    mat.use_nodes = True
    nodi = mat.node_tree
    bsdf = next(n for n in nodi.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nodi.nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation = texture, "Closest"
    nodi.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.8
    nodi.nodes.active = tex
    me.materials.clear()
    me.materials.append(mat)
fuori = int(((uv < 0) | (uv > 1)).any(axis=1).sum())
result = {"file": USCITA, "lato": lato, "atlante_coperto": round(coperto, 3), "uv_fuori_da_0_1": fuori}   # noqa: F821
