"""
Imperfezioni misurate per la geometria da script (regola 19: niente e' perfetto) — modulo per Blender.

Tre cose, tutte chiamate dagli script che generano architettura:
  1. valori comuni della prova di resa (fuori piombo 1,2 cm, grana 3 mm, rotazione 0,6 gradi, seme fisso):
     superficie() per muri, soffitti e intonaci; pezzi() per legni e parti rigide;
  2. apri_vano(): apre un vano in un muro leggendo l'ingombro dell'asset che lo riempie (porta, finestra),
     invece di ricevere misure scritte a mano; controlla_vano() misura a raggi il vano ottenuto;
  3. controlla(): segnala la geometria "perfetta" (grandi zone piane entro 1 mm, spigoli vivi e dritti).

Origine: _sandbox/Faro/07_progetti/blender/stanza_faro_resa/muri_resa.py (prova 9), generalizzato.
Parallelo VFX: e' il "break-up" che in un set digitale si fa con un displacement leggero e un jitter dei pezzi,
qui fatto sulla geometria perche' in gioco la sagoma contro luce e le ombre radenti leggono la mesh, non lo shader.

Uso nel Blender aperto (MCP) o da riga di comando:
    import sys; sys.path.insert(0, r"D:/ai/GIOCHI/_tools/geometria"); import imperfezioni as imp
    ing = imp.ingombro(bpy.data.objects["Porta"])            # oppure imp.ingombro({"larghezza": 105.5, ...}, unita="cm")
    imp.apri_vano(muro, ing, gioco=0.01)                     # vano = asset + 1 cm per lato
    imp.superficie(muro, materiale="Intonaco", vani=[ing])   # griglia + rumore, smorzato agli spigoli dei vani
    imp.pezzi(muro, materiale="Legno")                       # ogni pezzo appena storto
    esito = imp.controlla(muro)                              # {"perfetta": False, ...}

Prova del modulo (caso buono e caso cattivo, piu' il vano):
    blender -b --python _tools/geometria/imperfezioni.py -- --prova [cartella_esito]
    blender    --python _tools/geometria/imperfezioni.py -- --prova [cartella_esito] --mostra   (a schermo)
Controllo di un file esistente:
    blender -b file.blend --python _tools/geometria/imperfezioni.py -- --controlla [prefisso_oggetti] [--json esito.json]
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

# ---------------------------------------------------------------- VALORI (prova 9, muri_resa.py)
VALORI = {
    "seme": 19,                 # seme fisso: lo stesso muro si rifa' identico
    "fuori_piombo": 0.012,      # m: ondulazione lenta (pance, fuori piombo)
    "freq_lenta": 0.9,          # 1/m
    "grana": 0.003,             # m: grana della mano di calce
    "freq_grana": 7.0,          # 1/m
    "rotazione": 0.6,           # gradi: pezzi rigidi (legni, telai) appena storti
    "spostamento": 0.003,       # m: spostamento dei pezzi rigidi
    "passo": 0.10,              # m: griglia di taglio delle superfici
    "smorza_raggio": 0.6,       # m: vicino agli spigoli dei vani lo spostamento si riduce...
    "smorza_minimo": 0.25,      # ...fino a questa frazione, cosi' i telai restano appoggiati
    "fermo_sotto": 0.02,        # m: sotto questa quota lo spostamento in Z e' zero (il muro resta a terra)
}

# ---------------------------------------------------------------- SOGLIE del controllo (avvisi, [I] da tarare)
SOGLIE = {
    "piano_mm": 1.0,            # una zona e' "piana" se tutti i suoi vertici stanno entro questa distanza dal piano
    "zona_min_m2": 0.25,        # zone piu' piccole non contano (un davanzale, un listello)
    "zona_angolo": 8.0,         # gradi: facce vicine entro questo angolo fanno una zona sola
    "quota_piana_max": 0.5,     # oltre meta' dell'area in zone piane = geometria perfetta
    "spigolo_angolo": 30.0,     # gradi: sopra e' uno spigolo vivo
    "spigolo_min_m": 0.5,       # catene di spigoli piu' corte non contano
    "spigolo_dritto_mm": 1.0,   # catena "dritta perfetta" se nessun vertice si scosta dalla retta piu' di cosi'
    "quota_spigoli_max": 0.6,   # oltre questa quota della lunghezza degli spigoli vivi in catene dritte perfette = avviso
}


def _valori(v):
    out = dict(VALORI)
    out.update(v or {})
    return out


def _sfasamento(seme):
    """Il rumore di mathutils non ha seme: si sposta il campo di una quantita' che dipende dal seme."""
    r = random.Random(seme)
    return Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))


def spostamento(p, v=None, _cache={}):
    """Vettore di spostamento (m) nel punto mondo p: ondulazione lenta + grana. Continuo tra oggetti vicini."""
    v = _valori(v)
    s = _cache.setdefault(v["seme"], _sfasamento(v["seme"]))
    lento = noise.noise_vector((p + s) * v["freq_lenta"]) * v["fuori_piombo"]
    grana = noise.noise_vector((p + s) * v["freq_grana"] + Vector((7.1, 3.3, 1.7))) * v["grana"]
    return lento + grana


# ---------------------------------------------------------------- ingombro dell'asset
def ingombro(asset, unita="m"):
    """Ingombro orientato di un asset: larghezza (lungo il muro), altezza (Z), spessore, centro e assi in mondo.
    asset: un oggetto di Blender gia' messo al suo posto, oppure un dizionario
    {"larghezza", "altezza", "spessore", "centro": [x,y,z], "normale": [x,y,z]} (per esempio le misure prese in
    Unreal da scena_controllo.py, in cm: unita="cm"). Lo spessore e' la dimensione orizzontale minore."""
    k = {"m": 1.0, "cm": 0.01, "mm": 0.001}[unita]
    if isinstance(asset, dict):
        n = Vector(asset.get("normale", (0, 1, 0))); n.z = 0; n.normalize()
        return {"larghezza": asset["larghezza"] * k, "altezza": asset["altezza"] * k,
                "spessore": asset.get("spessore", 0.05) * k, "centro": Vector(asset.get("centro", (0, 0, 0))) * k,
                "normale": n, "tangente": Vector((-n.y, n.x, 0)), "nome": asset.get("nome", "asset")}
    m = asset.matrix_world
    angoli = [m @ Vector(c) for c in asset.bound_box]
    centro = sum(angoli, Vector()) / 8
    # assi locali orizzontali dell'oggetto: quello con l'ingombro minore e' lo spessore (normale del muro)
    assi = []
    for i in range(3):
        a = (m.to_3x3() @ Vector([1 if j == i else 0 for j in range(3)])).normalized()
        est = max(c.dot(a) for c in angoli) - min(c.dot(a) for c in angoli)
        assi.append((a, est))
    vert = max(assi, key=lambda t: abs(t[0].z))
    oriz = sorted([t for t in assi if t is not vert], key=lambda t: t[1])
    n = oriz[0][0].copy(); n.z = 0; n.normalize()
    return {"larghezza": oriz[1][1], "altezza": vert[1], "spessore": oriz[0][1], "centro": centro,
            "normale": n, "tangente": Vector((-n.y, n.x, 0)), "nome": asset.name}


def _dentro_vano(p, ing, gioco, spessore_muro=2.0, margine=0.004):
    """Il punto mondo p cade nel vano (asset + gioco, meno un margine), per tutta la profondita' del muro?"""
    d = p - ing["centro"]
    return (abs(d.dot(ing["tangente"])) < ing["larghezza"] / 2 + gioco - margine
            and abs(d.z) < ing["altezza"] / 2 + gioco - margine
            and abs(d.dot(ing["normale"])) < spessore_muro / 2)


def _facce_nel_vano(bm, ing, gioco, indici=None):
    """Facce con almeno un triangolo il cui centro cade nel vano. Si guarda il triangolo e non il centro della
    faccia: il centro di una faccia a U attorno al vano cade nel vuoto anche se la faccia e' giusta."""
    dentro = set()
    for tri in bm.calc_loop_triangles():
        f = tri[0].face
        if indici is not None and f.material_index not in indici:
            continue
        c = (tri[0].vert.co + tri[1].vert.co + tri[2].vert.co) / 3
        if _dentro_vano(c, ing, gioco):
            dentro.add(f)
    return list(dentro)


def _assi_dominanti(facce):
    """Terna (tangente, normale, su) della direzione orizzontale con piu' area: la griglia segue il muro."""
    somma = {}
    for f in facce:
        n = f.normal
        if abs(n.z) > 0.7:
            continue
        ang = round(math.degrees(math.atan2(n.y, n.x)) % 180.0)
        somma[ang] = somma.get(ang, 0.0) + f.calc_area()
    if not somma:
        return (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    a = math.radians(max(somma, key=somma.get))
    n = Vector((math.cos(a), math.sin(a), 0))
    return (Vector((-n.y, n.x, 0)), n, Vector((0, 0, 1)))


# ---------------------------------------------------------------- vano dall'asset
def apri_vano(muro, ing, gioco=0.01, a_terra=True, profondita=2.0):
    """Apre nel muro un vano grande come l'asset piu' `gioco` per lato (e in alto). a_terra: il vano scende sotto
    la base dell'asset (porta); False per una finestra (gioco anche sotto). Booleana esatta, poi controllo.
    Restituisce le misure del vano prese a raggi (controlla_vano)."""
    L, H = ing["larghezza"] + 2 * gioco, ing["altezza"] + (gioco if a_terra else 2 * gioco)
    z0 = ing["centro"].z - ing["altezza"] / 2 - (0.5 if a_terra else gioco)
    z1 = ing["centro"].z + ing["altezza"] / 2 + gioco
    me = bpy.data.meshes.new("_taglio_vano")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me); bm.free()
    taglio = bpy.data.objects.new("_taglio_vano", me)
    bpy.context.scene.collection.objects.link(taglio)
    t, n = ing["tangente"], ing["normale"]
    rot = Matrix((t, n, Vector((0, 0, 1)))).transposed().to_4x4()
    c = Vector((ing["centro"].x, ing["centro"].y, (z0 + z1) / 2))
    taglio.matrix_world = Matrix.Translation(c) @ rot @ Matrix.Diagonal((L, profondita, z1 - z0, 1.0))
    mod = muro.modifiers.new("_vano", "BOOLEAN")
    mod.operation, mod.object, mod.solver = "DIFFERENCE", taglio, "EXACT"
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    nuova = bpy.data.meshes.new_from_object(muro.evaluated_get(dg))
    muro.modifiers.remove(mod)
    vecchia = muro.data
    for mat in vecchia.materials:
        if mat and mat.name not in nuova.materials:
            nuova.materials.append(mat)
    muro.data = nuova
    nuova.name = vecchia.name
    if vecchia.users == 0:
        bpy.data.meshes.remove(vecchia)
    bpy.data.objects.remove(taglio); bpy.data.meshes.remove(me)
    return controlla_vano(muro, ing, gioco, a_terra)


def _albero(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new(); bm.from_object(ob, dg); bm.transform(ob.matrix_world)
    return BVHTree.FromBMesh(bm), bm


def controlla_vano(muro, ing, gioco=0.01, a_terra=True, tolleranza=0.004):
    """Misura a raggi il vano attorno al centro dell'asset: larghezza (tre quote), altezza (tre ascisse), facce
    rimaste dentro il vano (i cunei d'intonaco del giro g09). ok = l'asset entra e il gioco non supera il doppio."""
    albero, bm = _albero(muro)
    c, t, n = ing["centro"], ing["tangente"], ing["normale"]
    su = Vector((0, 0, 1))
    larghezze, altezze = [], []
    for fz in (-0.3, 0.0, 0.3):
        p = c + su * (fz * ing["altezza"])
        a, b = albero.ray_cast(p, t, 10.0), albero.ray_cast(p, -t, 10.0)
        larghezze.append((a[3] + b[3]) if a[0] is not None and b[0] is not None else None)
    for fx in (-0.3, 0.0, 0.3):
        p = c + t * (fx * ing["larghezza"])
        a = albero.ray_cast(p, su, 10.0)
        b = albero.ray_cast(p, -su, 10.0)
        if a[0] is None:
            altezze.append(None)
        elif a_terra:      # porta: sotto non c'e' il muro, l'altezza si conta dalla base dell'asset
            altezze.append(a[3] + ing["altezza"] / 2)
        else:
            altezze.append((a[3] + b[3]) if b[0] is not None else None)
    dentro = len(_facce_nel_vano(bm, ing, gioco))
    bm.free()
    misura = lambda v: None if any(x is None for x in v) else round(min(v), 4)
    Lv, Hv = misura(larghezze), misura(altezze)
    att_L, att_H = ing["larghezza"] + 2 * gioco, ing["altezza"] + (gioco if a_terra else 2 * gioco)
    ok = (Lv is not None and Hv is not None and dentro == 0
          and ing["larghezza"] <= Lv <= att_L + gioco + tolleranza
          and ing["altezza"] <= Hv <= att_H + gioco + tolleranza)
    return {"asset": ing["nome"], "asset_larghezza": round(ing["larghezza"], 4), "asset_altezza": round(ing["altezza"], 4),
            "vano_larghezza": Lv, "vano_altezza": Hv,
            "gioco_per_lato": None if Lv is None else round((Lv - ing["larghezza"]) / 2, 4),
            "gioco_in_alto": None if Hv is None else round(Hv - ing["altezza"], 4),
            "facce_nel_vano": dentro, "ok": ok}


# ---------------------------------------------------------------- superfici (muri, soffitti, intonaci)
def _indici_mat(ob, parola):
    if parola is None:
        return set(range(max(1, len(ob.data.materials))))
    return {i for i, m in enumerate(ob.data.materials) if m and parola in m.name}


def superficie(ob, materiale=None, valori=None, vani=(), gioco=0.01, bordi=(), assi=None):
    """Taglia a griglia (passo) le facce del materiale dato (None = tutte) e le sposta con il rumore comune, in
    coordinate mondo. vani: ingombri degli asset (da ingombro()): le facce rimaste dentro il vano si tolgono e lo
    spostamento si smorza vicino ai suoi spigoli. bordi: altri punti mondo dove smorzare. assi: terna di vettori
    lungo cui tagliare; None = la direzione del muro (la normale orizzontale con piu' area), cosi' i tagli restano
    ortogonali ai bordi e le facce restano quad anche su un muro ruotato.
    Resta a quad: si triangolano solo le facce con piu' di quattro lati (attorno ai vani)."""
    v = _valori(valori)
    idx = _indici_mat(ob, materiale)
    mw, mwi = ob.matrix_world, ob.matrix_world.inverted()
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bm.transform(mw)
    sel = lambda: [f for f in bm.faces if f.material_index in idx]
    bm.normal_update()
    if assi is None:
        assi = _assi_dominanti(sel())
    for nn in assi:
        nn = Vector(nn).normalized()
        cos = [x.co.dot(nn) for f in sel() for x in f.verts]
        if not cos:
            continue
        a, b = min(cos), max(cos)
        x = math.floor(a / v["passo"]) * v["passo"] + v["passo"]
        while x < b - 1e-6:
            facce = sel()
            geo = list({e for f in facce for e in f.edges}) + facce
            bmesh.ops.bisect_plane(bm, geom=geo, plane_co=nn * x, plane_no=nn)
            x += v["passo"]
    tolte = 0
    for ing in vani:
        via = _facce_nel_vano(bm, ing, gioco, idx)
        tolte += len(via)
        bmesh.ops.delete(bm, geom=via, context="FACES")
    ngoni = [f for f in sel() if len(f.verts) > 4]
    if ngoni:
        bmesh.ops.triangulate(bm, faces=ngoni)
    punti = list(bordi)
    for ing in vani:
        for s in (-1, 1):
            for fz in (-0.4, 0.0, 0.4):
                punti.append(ing["centro"] + ing["tangente"] * (s * ing["larghezza"] / 2) + Vector((0, 0, fz * ing["altezza"])))
            punti.append(ing["centro"] + Vector((0, 0, s * ing["altezza"] / 2)))
    mossi = {x for f in sel() for x in f.verts}
    fermi = {x for f in bm.faces if f.material_index not in idx for x in f.verts}
    zmin = min((x.co.z for x in bm.verts), default=0.0)
    for x in mossi - fermi:                      # i vertici condivisi con altri materiali (telai) restano fermi
        d = spostamento(x.co, v)
        if x.co.z < zmin + v["fermo_sotto"]:
            d.z = 0.0
        for c in punti:
            dist = (x.co - c).length
            if dist < v["smorza_raggio"]:
                d *= max(v["smorza_minimo"], dist / v["smorza_raggio"])
        x.co += d
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0005)
    quad = sum(1 for f in bm.faces if len(f.verts) == 4)
    tot = len(bm.faces)
    bm.transform(mwi)
    bm.to_mesh(ob.data); bm.free()
    ob.data.update()
    return {"facce": tot, "quota_quad": round(quad / tot, 3) if tot else 0.0, "tolte_nel_vano": tolte,
            "vertici_mossi": len(mossi - fermi)}


# ---------------------------------------------------------------- pezzi rigidi (legni, telai, travi)
def pezzi(ob, materiale=None, valori=None):
    """Ogni isola di facce del materiale dato (None = tutte) ruota e si sposta appena attorno al suo centro:
    rotazione entro +-`rotazione` gradi per asse, spostamento entro `spostamento`. Ripetibile (seme)."""
    v = _valori(valori)
    caso = random.Random(v["seme"])
    idx = _indici_mat(ob, materiale)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    facce = {f for f in bm.faces if f.material_index in idx}
    visti, n = set(), 0
    for f0 in sorted(facce, key=lambda f: f.index):
        if f0 in visti:
            continue
        isola, pila = [], [f0]
        while pila:
            g = pila.pop()
            if g in visti:
                continue
            visti.add(g); isola.append(g)
            for e in g.edges:
                pila.extend(x for x in e.link_faces if x in facce and x not in visti)
        vs = {x for f in isola for x in f.verts}
        c = sum((x.co for x in vs), Vector()) / len(vs)
        r = Matrix.Identity(4)
        for asse in "XYZ":
            r = r @ Matrix.Rotation(math.radians(caso.uniform(-v["rotazione"], v["rotazione"])), 4, asse)
        t = Vector((caso.uniform(-1, 1), caso.uniform(-1, 1), caso.uniform(-1, 1))) * v["spostamento"]
        m = Matrix.Translation(c + t) @ r @ Matrix.Translation(-c)
        for x in vs:
            x.co = m @ x.co
        n += 1
    bm.to_mesh(ob.data); bm.free()
    ob.data.update()
    return n


# ---------------------------------------------------------------- controllo della geometria "perfetta"
def controlla(ob, soglie=None):
    """Segnala la geometria perfetta. Due misure:
    - zone piane: facce vicine con normali entro `zona_angolo` fanno una zona; una zona di almeno `zona_min_m2`
      i cui vertici stanno tutti entro `piano_mm` dal suo piano e' "perfetta";
    - spigoli vivi dritti: catene di spigoli oltre `spigolo_angolo`, lunghe almeno `spigolo_min_m`, in cui nessun
      vertice si scosta dalla retta piu' di `spigolo_dritto_mm`.
    perfetta = oltre `quota_piana_max` dell'area sta in zone piane perfette. Gli spigoli danno un avviso a parte."""
    s = dict(SOGLIE); s.update(soglie or {})
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    bm.normal_update()
    cos_zona = math.cos(math.radians(s["zona_angolo"]))
    area_tot = sum(f.calc_area() for f in bm.faces)
    visti, zone = set(), []
    for f0 in bm.faces:
        if f0 in visti or f0.calc_area() < 1e-10:
            continue
        n0, zona, pila = f0.normal.copy(), [], [f0]
        while pila:
            g = pila.pop()
            if g in visti:
                continue
            visti.add(g); zona.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in visti and h.normal.dot(n0) > cos_zona:
                        pila.append(h)
        area = sum(f.calc_area() for f in zona)
        if area < s["zona_min_m2"]:
            continue
        n = sum((f.normal * f.calc_area() for f in zona), Vector()).normalized()
        vs = {x for f in zona for x in f.verts}
        c = sum((x.co for x in vs), Vector()) / len(vs)
        scarti = [(x.co - c).dot(n) for x in vs]
        zone.append({"area_m2": round(area, 3), "scarto_mm": round((max(scarti) - min(scarti)) * 1000, 2),
                     "normale": [round(k, 2) for k in n], "centro": [round(k, 2) for k in c]})
    piane = [z for z in zone if z["scarto_mm"] <= s["piano_mm"]]
    area_piana = sum(z["area_m2"] for z in piane)
    # spigoli vivi
    vivi = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(s["spigolo_angolo"])]
    vivi_set, usati = set(vivi), set()
    lung_tot = sum(e.calc_length() for e in vivi)
    lung_dritta, catene_dritte = 0.0, 0
    for e0 in vivi:
        if e0 in usati or e0.calc_length() < 1e-6:
            continue
        d0 = (e0.verts[1].co - e0.verts[0].co).normalized()
        catena, pila = [], [e0]
        while pila:
            e = pila.pop()
            if e in usati:
                continue
            usati.add(e); catena.append(e)
            for x in e.verts:
                for e2 in x.link_edges:
                    if e2 in vivi_set and e2 not in usati and e2.calc_length() > 1e-6:
                        d2 = (e2.verts[1].co - e2.verts[0].co).normalized()
                        if abs(d2.dot(d0)) > 0.985:          # entro 10 gradi: stessa catena
                            pila.append(e2)
        lung = sum(e.calc_length() for e in catena)
        if lung < s["spigolo_min_m"]:
            continue
        pts = [x.co for e in catena for x in e.verts]
        a = min(pts, key=lambda p: p.dot(d0)); b = max(pts, key=lambda p: p.dot(d0))
        asse = (b - a).normalized() if (b - a).length > 1e-9 else d0
        scarto = max(((p - a) - asse * (p - a).dot(asse)).length for p in pts)
        if scarto * 1000 <= s["spigolo_dritto_mm"]:
            lung_dritta += lung; catene_dritte += 1
    bm.free()
    quota_piana = area_piana / area_tot if area_tot else 0.0
    quota_spigoli = lung_dritta / lung_tot if lung_tot else 0.0
    return {"oggetto": ob.name, "area_m2": round(area_tot, 3),
            "zone_grandi": len(zone), "zone_piane": len(piane), "quota_area_piana": round(quota_piana, 3),
            "scarto_minimo_mm": min((z["scarto_mm"] for z in zone), default=None),
            "scarto_massimo_mm": max((z["scarto_mm"] for z in zone), default=None),
            "spigoli_vivi_m": round(lung_tot, 2), "spigoli_dritti_m": round(lung_dritta, 2),
            "catene_dritte": catene_dritte, "quota_spigoli_dritti": round(quota_spigoli, 3),
            "perfetta": quota_piana > s["quota_piana_max"],
            "avviso_spigoli": quota_spigoli > s["quota_spigoli_max"],
            "zone_piane_elenco": sorted(piane, key=lambda z: -z["area_m2"])[:8]}


def controlla_tutti(prefisso="", soglie=None):
    return [controlla(o, soglie) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(prefisso)]


# ---------------------------------------------------------------- prova del modulo
def _muro(nome, L=3.0, H=2.6, T=0.3, yaw=0.0, pos=(0, 0, 0)):
    me = bpy.data.meshes.new(nome)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(L, T, H), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, H / 2), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    bpy.context.view_layer.update()
    return ob


def prova(cartella=None, mostra=False):
    """Caso cattivo (muro perfetto), caso buono (stesso muro con vano dall'asset e imperfezioni), ripetibilita'.
    Scrive prova_imperfezioni.json in `cartella`. Esce con errore se un caso non da' l'esito atteso."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    esito = {}
    cattivo = _muro("Muro_perfetto", pos=(-2.2, 0, 0))
    esito["cattivo"] = controlla(cattivo)
    # asset: una porta 105,5 x 190 x 5 cm, ruotata come il muro (37 gradi), messa al suo posto
    buono = _muro("Muro_imperfetto", yaw=37.0, pos=(2.2, 0, 0))
    porta = _muro("Porta_asset", L=1.055, H=1.90, T=0.05, yaw=37.0, pos=(2.2, 0, 0))
    ing = ingombro(porta)
    esito["ingombro"] = {k: (round(x, 4) if isinstance(x, float) else [round(c, 4) for c in x] if isinstance(x, Vector) else x)
                         for k, x in ing.items()}
    esito["vano"] = apri_vano(buono, ing, gioco=0.01)
    esito["superficie"] = superficie(buono, vani=[ing])
    esito["vano_dopo"] = controlla_vano(buono, ing, gioco=0.01)
    esito["buono"] = controlla(buono)
    # ripetibilita': stesso seme, stesso muro
    copia = _muro("Muro_ripetuto", yaw=37.0, pos=(2.2, 0, 0))
    apri_vano(copia, ing, gioco=0.01); superficie(copia, vani=[ing])
    a = sorted(tuple(round(c, 6) for c in v.co) for v in buono.data.vertices)
    b = sorted(tuple(round(c, 6) for c in v.co) for v in copia.data.vertices)
    esito["ripetibile"] = a == b
    bpy.data.objects.remove(copia)
    # vano sbagliato di proposito: 4 cm piu' stretto dell'asset, il controllo deve bocciarlo
    stretto = _muro("Muro_vano_stretto", pos=(-2.2, 4.0, 0))
    porta2 = _muro("Porta_asset_2", L=1.055, H=1.90, T=0.05, pos=(-2.2, 4.0, 0))
    ing2 = ingombro(porta2)
    finto = dict(ing2); finto["larghezza"] = ing2["larghezza"] - 0.06
    apri_vano(stretto, finto, gioco=0.01)
    esito["vano_stretto"] = controlla_vano(stretto, ing2, gioco=0.01)
    attese = {
        "cattivo segnalato come perfetto": esito["cattivo"]["perfetta"] is True,
        "buono non segnalato": esito["buono"]["perfetta"] is False,
        "vano dall'asset ok": esito["vano"]["ok"] is True and esito["vano_dopo"]["ok"] is True,
        "nessuna faccia nel vano": esito["vano_dopo"]["facce_nel_vano"] == 0,
        "vano stretto bocciato": esito["vano_stretto"]["ok"] is False,
        "ripetibile": esito["ripetibile"] is True,
        "quad almeno 95%": esito["superficie"]["quota_quad"] >= 0.95,
    }
    esito["attese"] = attese
    esito["passa"] = all(attese.values())
    if cartella:
        os.makedirs(cartella, exist_ok=True)
        json.dump(esito, open(os.path.join(cartella, "prova_imperfezioni.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if mostra:
        _inquadra()
    return esito


def _inquadra():
    """A schermo: inquadra i pezzi nella viewport 3D (le prove si vedono mentre succedono)."""
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type == "VIEW_3D":
            for regione in area.regions:
                if regione.type == "WINDOW":
                    with bpy.context.temp_override(area=area, region=regione):
                        bpy.ops.view3d.view_all()
            area.spaces[0].shading.type = "SOLID"
            area.spaces[0].shading.light = "MATCAP"
            area.spaces[0].shading.show_cavity = True


if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--prova" in arg:
        resto = [a for a in arg if not a.startswith("--")]
        e = prova(resto[0] if resto else None, mostra="--mostra" in arg)
        print("PROVA IMPERFEZIONI:", "PASSA" if e["passa"] else "NON PASSA")
        for k, ok in e["attese"].items():
            print(f"  {'ok ' if ok else 'NO '} {k}")
        if bpy.app.background:
            sys.exit(0 if e["passa"] else 1)
    elif "--controlla" in arg:
        resto = [a for a in arg if not a.startswith("--") and not a.endswith(".json")]
        righe = controlla_tutti(resto[0] if resto else "")
        for r in righe:
            print(f"{r['oggetto']:<28} area {r['area_m2']:7.2f} m2  piana {r['quota_area_piana']:5.0%}  "
                  f"scarto {r['scarto_minimo_mm']}-{r['scarto_massimo_mm']} mm  spigoli dritti {r['quota_spigoli_dritti']:5.0%}"
                  f"  {'PERFETTA' if r['perfetta'] else 'ok'}{'  (avviso spigoli)' if r['avviso_spigoli'] else ''}")
        if "--json" in arg:
            json.dump(righe, open(arg[arg.index("--json") + 1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
