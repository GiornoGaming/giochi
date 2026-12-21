"""Materiale di prova in Blender con le tre texture e fogli in controlli_texture. La lancia passi.py ("materiale"), su <lavoro>_uv.blend aperto."""
U = B + "/texture/"; O = B + "/controlli_texture"
m = bpy.data.materials["M_" + A["nome"]]; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(b.outputs[0], out.inputs[0]); im = {}
for k, cs in (("BC", "sRGB"), ("ORM", "Non-Color"), ("E", "sRGB")):
    i = bpy.data.images.get(f"T_{A['nome']}_{k}.png"); i and bpy.data.images.remove(i)
    i = bpy.data.images.load(U + f"T_{A['nome']}_{k}.png"); i.colorspace_settings.name = cs; n = nt.nodes.new("ShaderNodeTexImage"); n.image = i; im[k] = n
s = nt.nodes.new("ShaderNodeSeparateColor"); L = nt.links.new; L(im["BC"].outputs[0], b.inputs["Base Color"]); L(im["ORM"].outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs["Roughness"]); L(s.outputs[2], b.inputs["Metallic"])
L(im["E"].outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.1
tutte(O)
bpy.ops.wm.save_mainfile()
