"""Costruttori di forme dure, nati sul robot di ProvaRobot (approvato il 2026-12-20). Si esegue nello stesso spazio dei nomi di crea.py (lo fa passi.py).
Tutto in pixel della tavola; la scala in metri si applica alla fine, in oggetto(). Il pezzo guarda -Y, la sua sinistra (_L) e' +X, terra a z = 0.
P(x, avanti, y) = punto: x dal centro verso la sinistra del pezzo, avanti in profondita', y la riga dell'immagine.

  giri      pelle tra sezioni chiuse (tubi vuoti, capsule, blocchi)      tornio    solido di rivoluzione da profilo [(raggio, t)]
  guscio    scatola con raggi diversi sopra e sotto, bombata sui lati    cil       profilo di cilindro con bordi raccordati
  spazza    barra lungo una curva (uncini, maniglie)                     smussa    poligono con un raggio per angolo
  giunto    snodo a disco sferico con fascia incassata                   oggetto   mesh qualsiasi, con smusso e normali pesate
Ogni faccia porta la sua isola UV e il segno del taglio: non si perdono, uv_atlante.py li usa."""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix
import bx_hardsurface as HS
Y0, CX = A["px_terra"], A["px_asse"]; S = A["altezza_m"] / (Y0 - A["px_cima"])
X, AV, SU = Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1))
def P(x, av, y): return Vector((x, -av, Y0 - y))
D = globals().get("DETTAGLIO", 1.0)      # 1 = pieno; sotto 1 = versione da gioco: meno lati, smusso a un segmento
def nn(k, minimo=2): return k if D >= 1 else max(minimo, round(k * D))
def lati(k): return k if D >= 1 else max(8, 2 * round(k * (D + .1) / 2))
cos, sin, pi = math.cos, math.sin, math.pi

# ---------- materiali: uno per classe di asset.json; MAT["crema"]
def materiale(n, col, metal=0.0, rough=0.45, em=0.0, alfa=1.0):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    for k, v in (("Base Color", (*col, 1)), ("Metallic", metal), ("Roughness", rough), ("Emission Color", (*col, 1)), ("Emission Strength", em), ("Alpha", alfa)):
        b.inputs[k].default_value = v
    m.diffuse_color = (*col, alfa); m.use_backface_culling = alfa < 1; m.surface_render_method = "BLENDED" if alfa < 1 else "DITHERED"; m.metallic = metal; m.roughness = rough; return m
def usurato(nome, base, quota):
    """Metallo scoperto sui bordi, interrotto da rumore: aiuto di lettura, la texture vera si fara' sulle UV."""
    m = materiale(nome, (0.40, 0.385, 0.36), 0.2, 0.5); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    if not nt.nodes.get("Rumore"):
        tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise"); no.name = "Rumore"; no.inputs["Scale"].default_value = 26; no.inputs["Detail"].default_value = 4
        ra = nt.nodes.new("ShaderNodeValToRGB"); ra.color_ramp.elements[0].position = quota; ra.color_ramp.elements[1].position = quota + .07
        ra.color_ramp.elements[0].color = (*base, 1); ra.color_ramp.elements[1].color = (0.40, 0.385, 0.36, 1)
        nt.links.new(tc.outputs["Object"], no.inputs["Vector"]); nt.links.new(no.outputs[0], ra.inputs[0]); nt.links.new(ra.outputs[0], b.inputs["Base Color"])
    return m
MAT, USURA, BORDI = {}, {}, set()
for c in A["classi"]:
    v = c["vista"]; m = MAT[c["nome"]] = materiale("M_" + c["nome"], v["colore"], v.get("metallo", 0), v.get("rough", .45), v.get("luce", 0), v.get("alfa", .3 if c["tipo"] == "trasparente" else 1))
    if "usura_vista" in c: USURA[m.name] = usurato("M_" + c["nome"] + "Usura", v["colore"], c["usura_vista"])
    if c.get("bordi") == "scelti": BORDI.add(m)

# ---------- costruttori (tutto in px, scala alla fine)
def oggetto(nome, v, f, mat, micro=2.5, seg=2, ang=32, usura=None, bande=None, isole=None):
    """micro = larghezza dello smusso in px; usura=None: i bordi si consumano se la classe ha "bordi": "scelti"."""
    old = bpy.data.objects.get(nome)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(nome); bm = bmesh.new(); vs = [bm.verts.new(p * S) for p in v]
    for k, q in enumerate(f): bm.faces.new([vs[i] for i in q]).material_index = int(bool(bande and bande(k)))
    if isole:      # (isola UV, segno del taglio) per faccia: smusso e booleane se li portano dietro
        li, lt = bm.faces.layers.int.new("isola"), bm.faces.layers.int.new("taglio"); bm.faces.ensure_lookup_table()
        for q, (i, t) in zip(bm.faces, isole): q[li] = i; q[lt] = t
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(mat); me.materials.append(USURA.get(mat.name, mat))
    c = bpy.data.collections.get(A["nome"]) or bpy.data.collections.new(A["nome"])
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    ob = bpy.data.objects.new(nome, me); c.objects.link(ob); bpy.context.view_layer.update()
    HS.hard_surface_stack(ob, micro_width=micro * S, micro_segments=seg if D >= 1 else 1, angle=ang)
    if usura is None: usura = mat in BORDI
    if usura: next(m for m in ob.modifiers if m.type == "BEVEL").material = 1
    return ob

def smussa(poli, n=6, chiuso=True):
    """Poligono [(a, b, raggio)] -> punti con angoli raccordati. Anche profili aperti."""
    out = []; N = len(poli); n = nn(n)
    for i, (a, b, r) in enumerate(poli):
        if r <= 0 or (not chiuso and i in (0, N - 1)): out.append((a, b)); continue
        p = Vector((a, b)); u = Vector(poli[i - 1][:2]) - p; w = Vector(poli[(i + 1) % N][:2]) - p
        u.normalize(); w.normalize(); m = math.acos(max(-1, min(1, u.dot(w)))); t = r / math.tan(m / 2)
        p1, p2 = p + u * t, p + w * t; c = p + (u + w).normalized() * (r / sin(m / 2))
        a1 = math.atan2(*(p1 - c).yx); d = math.atan2(*(p2 - c).yx) - a1; d = (d + pi) % (2 * pi) - pi
        out += [(c.x + r * cos(a1 + d * k / n), c.y + r * sin(a1 + d * k / n)) for k in range(n + 1)]
    return out

def isole_giri(rings, chiuso=False):
    """UV alla nascita: ogni fascia tra due giri e' 'piana' o 'fianco'; isola nuova quando cambia. I fianchi si aprono dietro e in basso."""
    R = len(rings); n = len(rings[0]); C = [sum(r, Vector()) / n for r in rings]; via = -AV + SU * -.5
    t = max(range(n), key=lambda i: sum((r[i] - c).dot(via) for r, c in zip(rings, C))); out = []; lab = 1; prima = True
    for j in range(R if chiuso else R - 1):
        k = (j + 1) % R; d = C[k] - C[j]; nn_ = (rings[j][n // 4] - C[j]).cross(rings[j][n // 2 - 1] - C[j]); ax = d.length if nn_.length < 1e-6 else abs(d.dot(nn_.normalized()))
        ra = sum(((rings[k][i] - C[k]) - (rings[j][i] - C[j])).length for i in range(n)) / n; piana = ra > ax * 1.05
        if piana != prima: lab += 1; prima = piana
        out += [(lab, 0 if piana else 1 if i == t else 2 if i == (t - 1) % n else 0) for i in range(n)]
    return out, (lab if prima else lab + 1)
def giri(nome, rings, mat, chiuso=False, tappi=True, bande=(), **k):
    n = len(rings[0]); v = [p for r in rings for p in r]; f = []; R = len(rings)
    for a in range(R if chiuso else R - 1):
        for i in range(n): f.append((a * n + i, a * n + (i + 1) % n, ((a + 1) % R) * n + (i + 1) % n, ((a + 1) % R) * n + i))
    if bande: k['bande'] = lambda q: q // n in bande
    if not chiuso and tappi: f += [tuple(range(n)), tuple((R - 1) * n + i for i in range(n))]
    k['isole'], u = isole_giri(rings, chiuso); k['isole'] += [(1, 0), (u, 0)]
    return oggetto(nome, v, f, mat, **k)

def tornio(nome, prof, o, asse, mat, seg=24, bande=(), **k):
    """prof [(raggio, t)] lungo asse da o; raggio 0 = polo."""
    if D < 1: k["micro"] = k.get("micro", 2.5) * .5
    seg = lati(seg); asse = asse.normalized(); u = asse.cross(AV if abs(asse.dot(AV)) < .9 else X).normalized(); w = asse.cross(u)
    v, f, g = [], [], []
    for r, t in prof:
        c = o + asse * t
        if r <= 1e-6: g.append([len(v)]); v.append(c)
        else: g.append([len(v) + i for i in range(seg)]); v += [c + (u * cos(2 * pi * i / seg) + w * sin(2 * pi * i / seg)) * r for i in range(seg)]
    for a, b in zip(g, g[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            f.append((a[0], b[j], b[i]) if len(a) == 1 else (a[i], a[j], b[0]) if len(b) == 1 else (a[i], a[j], b[j], b[i]))
    if bande: k['bande'] = lambda q: q // seg in bande
    rr = [[c for _ in range(seg)] if len(q) == 1 else [v[i] for i in q] for q in g for c in [v[q[0]]]]
    k['isole'], u_ = isole_giri(rr)
    for q, i in ((g[0], 1), (g[-1], u_)):
        if len(q) > 1: f.append(tuple(q)); k['isole'].append((i, 0))
    return oggetto(nome, v, f, mat, **k)

def cil(r, t0, t1, f0=4, f1=4, n=3):      # cilindro con bordi raccordati
    return smussa([(0.01, t0, 0), (r, t0, f0), (r, t1, f1), (0.01, t1, 0)], n, False)[1:-1]

def spazza(nome, punti, o, a, b, prof, mat, **k):
    """Barra a sezione rettangolare lungo punti [(a, b, larghezza)] nel piano (a, b), spessa 2*prof lungo AVL."""
    n = a.cross(b).normalized(); pts = []
    q = [punti[0]] + list(punti) + [punti[-1]]
    for i in range(1, len(q) - 2):
        for s in range(nn(3)):
            t = s / nn(3); pts.append([0.5 * (2 * q[i][j] + (q[i + 1][j] - q[i - 1][j]) * t + (2 * q[i - 1][j] - 5 * q[i][j] + 4 * q[i + 1][j] - q[i + 2][j]) * t * t + (-q[i - 1][j] + 3 * q[i][j] - 3 * q[i + 1][j] + q[i + 2][j]) * t ** 3) for j in range(3)])
    pts.append(list(punti[-1])); R = []
    for i, (x, y, w) in enumerate(pts):
        p0, p1 = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]; d = (a * (p1[0] - p0[0]) + b * (p1[1] - p0[1])).normalized(); l = n.cross(d); c = o + a * x + b * y
        R.append([c + l * (w / 2) + n * prof, c - l * (w / 2) + n * prof, c - l * (w / 2) - n * prof, c + l * (w / 2) - n * prof])
    return giri(nome, R, mat, **k)

def sezione(hd, y0, y1, rs, ri, d, db, n=7):     # ri = 0: spigolo vivo, un punto solo
    if ri == 0: return smussa([(-(hd - d), y0 + d, rs - d), (hd - d, y0 + d, rs - d), (hd - d, y1, 0), (-(hd - d), y1, 0)], n)
    return _sez(hd, y0, y1, rs, ri, d, db, n)
def _sez(hd, y0, y1, rs, ri, d, db, n):      # contorno di fianco (avanti, y) rientrato di d (in basso di db)
    return smussa([(-(hd - d), y0 + d, max(rs - d, 8)), (hd - d, y0 + d, max(rs - d, 8)), (hd - d, y1 - db, ri), (-(hd - d), y1 - db, ri)], n)
def guscio(nome, hd, y0, y1, rs, ri, staz, kb, mat, n=7, ka=1, **k):     # ka: quanto rientra davanti rispetto a sopra
    return giri(nome, [[P(x, a, y) for a, y in sezione(hd + d * (1 - ka), y0, y1, rs, ri, d, d * kb, n)] for x, d in staz], mat, **k)
def simm(st): return [(-x, d) for x, d in reversed(st)] + st

def giunto(nome, o, asse, r, b, rb, mat):
    """Disco sferico con fascia centrale incassata: due gote e un mozzo."""
    a0 = math.asin(b / r); g = [(r * cos(a), r * sin(a)) for a in [a0 + (pi / 2 * .93 - a0) * k / nn(7) for k in range(nn(7) + 1)]]
    prof = [(q, -t) for q, t in reversed(g)] + [(rb, -b), (rb, b)] + g
    return tornio(nome, prof, o, asse, mat, seg=28, micro=1)

def ruota(nomi, gradi, asse, perno):
    """Imperfezione misurata (regola 19): piccola rotazione cotta nella mesh attorno a un perno in px."""
    q = perno * S
    for k in nomi: bpy.data.objects[k].data.transform(Matrix.Translation(q) @ Matrix.Rotation(math.radians(gradi), 4, asse) @ Matrix.Translation(-q))

# ---------- dalla macchinetta di Damn Cactus (2026-12-26): un crea.py che ha gia' funzioni con questi nomi usa le sue
def tubo(nome, p, r, mat, seg=8, **k):
    """Tubo lungo una linea di punti; r numero o funzione di 0..1. La terna e' trasportata: non si torce."""
    seg = seg if D >= 1 else max(5, seg - 2); R = []; t0 = (p[1] - p[0]).normalized(); u = t0.orthogonal().normalized()
    for i, c in enumerate(p):
        t = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized(); u = (u - t * u.dot(t)).normalized(); w = t.cross(u); q = r(i / (len(p) - 1)) if callable(r) else r
        R.append([c + (u * cos(2 * pi * j / seg) + w * sin(2 * pi * j / seg)) * q for j in range(seg)])
    return giri(nome, R, mat, micro=k.pop("micro", .3), ang=k.pop("ang", 80), **k)
def fondi(nome, obs):
    """Pezzi uguali in un oggetto solo: isole UV rinumerate, stessi modificatori del primo."""
    a = obs[0]; bm = bmesh.new(); li = bm.faces.layers.int.new("isola"); bm.faces.layers.int.new("taglio"); base = 0
    for o in obs:
        n = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]: f[li] += base
        base = max(f[li] for f in bm.faces) + 1
    bm.to_mesh(a.data); bm.free()
    for o in obs[1:]: bpy.data.objects.remove(o, do_unlink=True)
    a.name = a.data.name = nome; return a
def scava(ob, rings):
    """Toglie da ob il solido tra le sezioni date (booleana, isole UV sue)."""
    t = giri(f"taglio_{ob.name}_{len(ob.modifiers)}", rings, ob.data.materials[0])
    for q in t.data.attributes["isola"].data: q.value += 50 + len(ob.modifiers) * 10
    t.modifiers.clear(); HS.as_cutter(t, ob); HS.add_boolean(ob, t)
