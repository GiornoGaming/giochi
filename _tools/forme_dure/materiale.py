"""Materiale di prova in Blender con le tre texture e fogli in controlli_texture. La lancia passi.py ("materiale"), su <lavoro>_uv.blend aperto.
Con bozza=True usa texture/bozza, scrive in controlli_bozza e non salva il file."""
U = B + ("/texture/bozza/" if BOZZA else "/texture/"); O = B + ("/controlli_bozza" if BOZZA else "/controlli_texture")
m = bpy.data.materials["M_" + A["nome"]]; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], out.inputs[0]); im = {}
for k, cs in (("BC", "sRGB"), ("ORM", "Non-Color"), ("E", "sRGB")):
    i = bpy.data.images.get(f"T_{A['nome']}_{k}.png"); i and bpy.data.images.remove(i)
    i = bpy.data.images.load(U + f"T_{A['nome']}_{k}.png"); i.colorspace_settings.name = cs; n = nt.nodes.new("ShaderNodeTexImage"); n.image = i; im[k] = n
s = nt.nodes.new("ShaderNodeSeparateColor"); L = nt.links.new; L(im["BC"].outputs[0], b.inputs["Base Color"]); L(im["ORM"].outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs["Roughness"]); L(s.outputs[2], b.inputs["Metallic"])
L(im["E"].outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.1
mv = bpy.data.materials.get("M_" + A["nome"] + "_Vetro")
if mv:      # parti trasparenti: colore e opacita' da T_<nome>_V, ruvidita' dalla stessa ORM
    mv.use_nodes = True; nv = mv.node_tree; nv.nodes.clear(); ou = nv.nodes.new("ShaderNodeOutputMaterial"); bv = nv.nodes.new("ShaderNodeBsdfPrincipled"); nv.links.new(bv.outputs[0], ou.inputs[0])
    i = bpy.data.images.get(f"T_{A['nome']}_V.png"); i and bpy.data.images.remove(i)
    i = bpy.data.images.load(U + f"T_{A['nome']}_V.png"); t = nv.nodes.new("ShaderNodeTexImage"); t.image = i; r = nv.nodes.new("ShaderNodeTexImage"); r.image = im["ORM"].image; s = nv.nodes.new("ShaderNodeSeparateColor")
    for a, c in ((t.outputs[0], bv.inputs["Base Color"]), (t.outputs[1], bv.inputs["Alpha"]), (r.outputs[0], s.inputs[0]), (s.outputs[1], bv.inputs["Roughness"])): nv.links.new(a, c)
    mv.surface_render_method = "BLENDED"; mv.use_backface_culling = True
tutte(O)
if not BOZZA: bpy.ops.wm.save_mainfile()
