"""Render di servizio: stessa camera del concept (camera.json, da camera_concept.py), fronte, lato, retro, primi piani di asset.json. La usa passi.py."""
import bpy, os, math, json
from mathutils import Vector, Matrix
CAM = json.load(open(B + "/camera.json"))["camera"] if os.path.exists(B + "/camera.json") else None; PX = A["px_immagine"]
def scena():
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.get("Servizio") or bpy.data.worlds.new("Servizio"); sc.world = w; w.use_nodes = True; nt = w.node_tree
    if not nt.nodes.get("Grad"):
        nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputWorld"); lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader")
        b1 = nt.nodes.new("ShaderNodeBackground"); b2 = nt.nodes.new("ShaderNodeBackground"); b2.inputs[0].default_value = (.24, .24, .25, 1)
        tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB"); r.name = "Grad"
        mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -1
        e = r.color_ramp.elements; e[0].color = (.10, .10, .11, 1); e[1].color = (1.5, 1.5, 1.5, 1); m = r.color_ramp.elements.new(.5); m.color = (.28, .28, .3, 1)
        for a, b in ((tc.outputs["Generated"], sp.inputs[0]), (sp.outputs[2], mp.inputs[0]), (mp.outputs[0], r.inputs[0]), (r.outputs[0], b1.inputs[0]), (lp.outputs["Is Camera Ray"], mx.inputs[0]), (b1.outputs[0], mx.inputs[1]), (b2.outputs[0], mx.inputs[2]), (mx.outputs[0], o.inputs[0])): nt.links.new(a, b)
    return sc
def scatta(path, occhio, mira=None, rot=None, orto=None, lente=50, res=(1200, 1200), nascondi=()):
    sc = scena(); sc.render.resolution_x, sc.render.resolution_y = res; tmp = []
    for en, col, loc in ((38, (1, .96, .9), (-1.6, -2.6, 2.6)), (14, (.85, .92, 1), (2.6, -1.2, 1.4)), (20, (1, 1, 1), (0.6, 2.4, 2.2))):
        l = bpy.data.lights.new("tmp", "AREA"); l.energy = en; l.color = col; l.size = 1.4; o = bpy.data.objects.new("tmp", l); o.location = Vector(loc) * (A["altezza_m"] / 1.2); l.energy *= (A["altezza_m"] / 1.2) ** 2; l.size *= A["altezza_m"] / 1.2
        o.rotation_euler = (Vector((0, 0, .5 * A["altezza_m"])) - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); tmp.append(o)
    c = bpy.data.cameras.new("tmp"); o = bpy.data.objects.new("tmp", c); sc.collection.objects.link(o); tmp.append(o); o.location = occhio
    o.rotation_euler = rot or (Vector(mira) - Vector(occhio)).to_track_quat("-Z", "Y").to_euler(); c.lens = lente; c.sensor_width = 36
    if orto: c.type = "ORTHO"; c.ortho_scale = orto
    v = [(x, x.hide_render) for x in bpy.data.objects if x.name in nascondi]
    for x, _ in v: x.hide_render = True
    sc.camera = o; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    for x, h in v: x.hide_render = h
    for o in tmp: d = o.data; bpy.data.objects.remove(o); (bpy.data.cameras if isinstance(d, bpy.types.Camera) else bpy.data.lights).remove(d)
def concept(path, res=1400):
    y, p, d, tx, tz, f = CAM; n = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); r = Vector((math.cos(y), math.sin(y), 0)); u = n.cross(r)
    scatta(path, Vector((tx, 0, tz)) + n * d, rot=Matrix((r, u, n)).transposed().to_euler(), lente=f / PX * 36, res=(res, res))
def tutte(U):
    os.makedirs(U, exist_ok=True); H = A["altezza_m"]; K = H / (A["px_terra"] - A["px_cima"]); z = (A["px_terra"] - PX / 2) * K; w = PX * K; k = H / 1.2
    if CAM: concept(U + "/v_concept.png")
    scatta(U + "/v_fronte.png", (0, -8 * k, z), (0, 0, z), orto=w); scatta(U + "/v_lato.png", (8 * k, 0, z), (0, 0, z), orto=w); scatta(U + "/v_retro.png", (-2.4 * k, 4 * k, 1.7 * k), (0, 0, .5 * H), lente=85)
    for p in A.get("primi_piani", []): scatta(U + f"/p_{p['nome']}.png", p["occhio"], p["mira"], lente=p.get("lente", 120))
