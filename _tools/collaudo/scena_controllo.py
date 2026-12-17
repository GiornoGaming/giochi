"""
Controllo di scena dopo ogni posa di oggetti (scheda _docs/metodo/08_scena_resa.md, cancello d'uscita).

Per ogni oggetto posato nel livello aperto nell'editor di Unreal:
  appoggio        raggi verso il basso dai punti piu' bassi dell'oggetto: se il sostegno e' oltre `sospeso_cm` e
                  l'oggetto non tocca niente, e' SOSPESO; se tocca solo di lato (un muro, un gancio) e' "appeso";
  compenetrazione punti della superficie di un oggetto che cadono dentro un altro: la profondita' e' la distanza
                  dalla superficie dell'altro; oltre `compenetra_cm` e' segnalata, salvo gli incastri voluti;
  passaggi        la capsula del personaggio sui punti del giro a piedi (ferma, e lungo i tratti tra un punto e l'altro);
  vani            ogni vano misurato a raggi contro l'ingombro dell'asset che lo riempie.

Appoggio, compenetrazione e vani si misurano sulla GEOMETRIA VISIBILE (Geometry Script), non sulle collisioni: gli
oggetti piccoli spesso non hanno collisioni e le collisioni semplici dei mobili sono grossolane. I passaggi invece
usano le collisioni vere del canale Pawn, perche' e' quello che ferma il personaggio in gioco.
Parallelo VFX: e' il controllo di "floating / intersecting geometry" che in layout si fa a occhio girando la camera;
qui e' una misura, come un QC di interpenetrazione su una cache.

Nell'editor di Unreal, via MCP (livello aperto, niente PIE):
    exec(open(r"<RADICE>/_tools/collaudo/scena_controllo.py", encoding="utf-8").read())
    await controlla(r"<gioco>/07_progetti/unreal/collaudo/scena_<livello>.json")
Scrive in <gioco>/08_test/cancelli/scena_<livello>/: esito.json, vista_alto.png (cattura dall'alto, soffitto nascosto)
e lascia nella viewport la vista dall'alto con gli oggetti segnalati selezionati.
Fuori da Unreal (serve Pillow):
    python _tools/collaudo/scena_controllo.py pianta <esito.json>     -> vista_alto_segnata.png e tabella a schermo

Configurazione (JSON, tutti i campi facoltativi):
    struttura   etichette (con *) di muri, pavimento, soffitto: fanno da sostegno, non si controlla il loro appoggio
    soffitto    etichette nascoste nella vista dall'alto
    ignora      etichette da saltare
    incastri    [{"a": "...", "b": "...", "motivo": "..."}] coppie che si compenetrano apposta
    giro        {"nome": [x, y], ...} punti del giro a piedi, nell'ordine
    vani        [{"nome": "porta", "asset": "etichetta", "componente": "nome (facoltativo)"}]
    capsula     {"raggio": .., "mezza_altezza": .., "gradino": ..} se non si vuole leggere quella del personaggio
    soglie      per cambiare le soglie qui sotto

Le soglie nascono come avvisi (CANCELLI.md): l'esito non blocca, conta e mostra.
"""
import asyncio
import fnmatch
import json
import math
import os
import sys
import time

try:
    import unreal
    IN_UNREAL = True
except ImportError:
    IN_UNREAL = False


def percorsi_relativi(dato, da):
    """Percorsi assoluti -> relativi al gioco, prima di scrivere un esito (_tools/percorsi.py, cercato risalendo da 'da')."""
    partenze = [os.path.dirname(os.path.abspath(__file__))] if "__file__" in globals() else []
    for c in partenze + [os.path.abspath(da)]:
        while c != os.path.dirname(c):
            strumenti = c if os.path.basename(c) == "_tools" else os.path.join(c, "_tools")
            if os.path.isfile(os.path.join(strumenti, "percorsi.py")):
                import sys as _sys
                if strumenti not in _sys.path:
                    _sys.path.insert(0, strumenti)
                import percorsi
                return percorsi.ripulisci(dato)
            c = os.path.dirname(c)
    return dato

# ---------------------------------------------------------------- SOGLIE (avvisi)
SOGLIE = {
    "sospeso_cm": 0.5,            # sostegno piu' lontano di cosi' dal punto piu' basso: l'oggetto non appoggia
    "compenetra_cm": 1.0,         # profondita' oltre la quale una compenetrazione e' segnalata
    "appeso_cm": 1.5,             # un oggetto a muro (quadro, mappa) puo' stare fino a qui dalla parete senza essere "sospeso"
    "banda_contatto_cm": 1.0,     # i vertici entro questa quota dal punto piu' basso sono i "piedi" dell'oggetto
    "margine_passaggio_cm": 10.0, # capsula allargata di tanto: se tocca, il passaggio e' "stretto"
    "gioco_vano_max_cm": 3.0,     # gioco per lato oltre il quale il vano e' "largo"
    "campioni": 3000,             # punti di superficie per coppia nel controllo di compenetrazione
    "rumore_cm": 0.2,             # sotto questa profondita' una compenetrazione non si elenca nemmeno
}
ALZA = 3.0                        # cm: i raggi dell'appoggio partono un po' sopra il punto di contatto
CLASSI_NO = ("CineCameraActor", "CameraActor", "SceneCapture2D", "DecalActor", "NiagaraActor", "PlayerStart")


# ================================================================ parte Unreal
if IN_UNREAL:
    V = unreal.Vector
    GL = unreal.GeometryScript_List
    TIPO = unreal.GeometryScriptMeshSelectionType
    QOPT = unreal.GeometryScriptSpatialQueryOptions()
    IDENT = unreal.Transform()

    def _di(r, tipo, quale=0):
        """Le funzioni di Geometry Script tornano una tupla (mesh, valori...): prende il valore del tipo chiesto."""
        if not isinstance(r, tuple):
            r = (r,)
        trovati = [x for x in r if isinstance(x, tipo)]
        return trovati[quale] if len(trovati) > quale else None

    def _vl(punti):
        return GL.convert_array_to_vector_list(punti)

    def _arr(vl):
        return list(GL.convert_vector_list_to_array(vl))

    def _corrisponde(etichetta, modelli):
        return any(fnmatch.fnmatchcase(etichetta, m) for m in modelli)

    class Pezzo:
        """Un attore del livello con la sua geometria visibile in coordinate mondo."""
        def __init__(self, attore, componenti, struttura):
            self.attore, self.etichetta, self.struttura = attore, attore.get_actor_label(), struttura
            self.dm = unreal.DynamicMesh()
            opt = unreal.GeometryScriptCopyMeshFromComponentOptions()
            for c in componenti:
                tmp = unreal.DynamicMesh()
                unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c, tmp, opt, True)
                self.dm.append_mesh(tmp, IDENT)
            self.bvh = _di(self.dm.build_bvh_for_mesh(), unreal.GeometryScriptDynamicMeshBVH)
            b = self.dm.get_mesh_bounding_box()
            self.min, self.max = b.min, b.max
            self.collisione = any(c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION for c in componenti)
            self.triangoli = self.dm.get_triangle_count()
            # impronta orientata (per la pianta): rettangolo dei bounds locali del primo componente, in mondo
            c0 = componenti[0]
            lb_min, lb_max = c0.get_local_bounds()
            t = c0.get_world_transform()
            self.impronta = [[round(p.x, 1), round(p.y, 1)] for p in (
                t.transform_location(V(x, y, lb_min.z)) for x, y in
                ((lb_min.x, lb_min.y), (lb_max.x, lb_min.y), (lb_max.x, lb_max.y), (lb_min.x, lb_max.y)))]

        def vicino_xy(self, altro, margine=0.5):
            return (self.min.x - margine <= altro.max.x and altro.min.x - margine <= self.max.x
                    and self.min.y - margine <= altro.max.y and altro.min.y - margine <= self.max.y)

    def _raccogli(cfg):
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        pezzi, saltati = [], []
        for a in eas.get_all_level_actors():
            et = a.get_actor_label()
            if a.get_class().get_name() in CLASSI_NO or _corrisponde(et, cfg.get("ignora", [])):
                continue
            if cfg.get("solo") and not _corrisponde(et, cfg["solo"]):
                continue
            comps = [c for c in a.get_components_by_class(unreal.StaticMeshComponent)
                     if c.static_mesh and c.is_visible() and not c.get_editor_property("hidden_in_game")]
            if not comps:
                continue
            if a.get_editor_property("hidden"):
                saltati.append(et)            # nascosto in gioco (per esempio gli originali sostituiti)
                continue
            pezzi.append(Pezzo(a, comps, _corrisponde(et, cfg.get("struttura", []))))
        return pezzi, saltati

    # ------------------------------------------------------------ campioni di superficie
    def _taglia(dm, bmin, bmax):
        """Copia della mesh tagliata al parallelepipedo [bmin, bmax] (sei tagli a piano)."""
        sub = unreal.DynamicMesh()
        sub.append_mesh(dm, IDENT)
        opt = unreal.GeometryScriptMeshPlaneCutOptions()
        opt.fill_holes = False
        opt.fill_spans = False
        # il taglio toglie la parte dal lato +Z del riferimento: per ogni faccia del box, Z verso l'esterno
        for origine, rot in ((V(bmax.x, 0, 0), unreal.Rotator(roll=0, pitch=-90, yaw=0)),     # +X
                             (V(bmin.x, 0, 0), unreal.Rotator(roll=0, pitch=90, yaw=0)),      # -X
                             (V(0, bmax.y, 0), unreal.Rotator(roll=90, pitch=0, yaw=0)),      # +Y
                             (V(0, bmin.y, 0), unreal.Rotator(roll=-90, pitch=0, yaw=0)),     # -Y
                             (V(0, 0, bmax.z), unreal.Rotator(roll=0, pitch=0, yaw=0)),       # +Z
                             (V(0, 0, bmin.z), unreal.Rotator(roll=180, pitch=0, yaw=0))):    # -Z
            if sub.get_triangle_count() == 0:
                break
            sub.apply_mesh_plane_cut(unreal.Transform(location=origine, rotation=rot), opt)
        return sub

    def _campioni(dm, quanti):
        """Punti sulla superficie: i vertici (fino a `quanti`) piu' un campionamento uniforme."""
        if dm.get_triangle_count() == 0:
            return []
        area = dm.get_mesh_volume_area()[0]
        opt = unreal.GeometryScriptMeshPointSamplingOptions()
        opt.sampling_radius = max(0.15, 0.5 * math.sqrt(max(area, 1e-6) / quanti))
        opt.max_num_samples = quanti
        r = dm.compute_point_sampling(opt)
        trasf = next((x for x in (r if isinstance(r, tuple) else (r,)) if isinstance(x, (list, unreal.Array))), [])
        punti = [t.translation for t in trasf]
        vert = _arr(_di(dm.get_all_vertex_positions(True), unreal.GeometryScriptVectorList))
        passo = max(1, len(vert) // quanti)
        return punti + vert[::passo]

    def _distanze(punti, pezzo):
        """Distanza di ogni punto dalla superficie del pezzo."""
        if not punti:
            return []
        vicini = _arr(_di(pezzo.dm.find_nearest_points_on_mesh(pezzo.bvh, _vl(punti), QOPT), unreal.GeometryScriptVectorList))
        return [(p - q).length() for p, q in zip(punti, vicini)]

    def _dentro(punti, pezzo):
        """Punti che cadono dentro il pezzo (numero di avvolgimento: regge anche con mesh aperte)."""
        fuori = []
        for p in punti:
            r = pezzo.dm.is_point_inside_mesh(pezzo.bvh, p, QOPT)
            if next((x for x in (r if isinstance(r, tuple) else (r,)) if isinstance(x, bool)), False):
                fuori.append(p)
        return fuori

    # ------------------------------------------------------------ appoggio
    def _piedi(p, banda):
        """Punti piu' bassi dell'oggetto (entro `banda` dal minimo), uno per casella di una griglia 8x8."""
        box = unreal.Box(min=V(p.min.x - 1, p.min.y - 1, p.min.z - 0.01), max=V(p.max.x + 1, p.max.y + 1, p.min.z + banda))
        sel = _di(p.dm.select_mesh_elements_in_box_with_bvh(p.bvh, box, QOPT, TIPO.VERTICES, 3), unreal.GeometryScriptMeshSelection)
        r = p.dm.convert_mesh_selection_to_index_array(sel)
        indici = next((x for x in (r if isinstance(r, tuple) else (r,)) if isinstance(x, (list, unreal.Array))), [])
        caselle = {}
        lx, ly = max(p.max.x - p.min.x, 0.1), max(p.max.y - p.min.y, 0.1)
        for i in list(indici)[:20000]:
            q = p.dm.get_vertex_position(i)
            q = q[0] if isinstance(q, tuple) else q
            k = (int(8 * (q.x - p.min.x) / lx * 0.999), int(8 * (q.y - p.min.y) / ly * 0.999))
            if k not in caselle or q.z < caselle[k].z:
                caselle[k] = q
        return list(caselle.values())

    def _appoggio(p, pezzi, soglie):
        piedi = _piedi(p, soglie["banda_contatto_cm"])
        if not piedi:
            return {"stato": "non misurato", "nota": "nessun vertice basso"}
        origini = [V(q.x, q.y, q.z + ALZA) for q in piedi]
        migliori = [None] * len(piedi)      # (gap, etichetta) per piede
        for n in pezzi:
            if n is p or not p.vicino_xy(n) or n.max.z < p.min.z - 300 or n.min.z > p.min.z + ALZA:
                continue
            r = n.dm.find_nearest_ray_intersections_with_mesh(n.bvh, _vl(origini), _vl([V(0, 0, -1)]), QOPT, False)
            dist = list(GL.convert_scalar_list_to_array(_di(r, unreal.GeometryScriptScalarList)))
            tri = list(GL.convert_index_list_to_array(_di(r, unreal.GeometryScriptIndexList)))
            for i, (d, t) in enumerate(zip(dist, tri)):
                if t >= 0 and (migliori[i] is None or d - ALZA < migliori[i][0]):
                    migliori[i] = (d - ALZA, n.etichetta)
        con = [m for m in migliori if m is not None]
        esito = {"piedi": len(piedi), "piedi_appoggiati": sum(1 for m in con if m[0] <= soglie["sospeso_cm"])}
        if con:
            gap, sotto = min(con)
            esito.update({"gap_cm": round(gap, 2), "sotto": sotto})
        return esito

    def _distanza(a, b, margine=5.0):
        """Distanza minima tra le superfici di due pezzi vicini (None se i loro ingombri distano piu' di `margine`)."""
        if any(getattr(a.min, k) - margine > getattr(b.max, k) or getattr(b.min, k) - margine > getattr(a.max, k) for k in "xyz"):
            return None
        d = []
        for p, q in ((a, b), (b, a)):      # la parte di p vicina a q, contro la superficie di q
            sub = _taglia(p.dm, V(q.min.x - margine, q.min.y - margine, q.min.z - margine),
                          V(q.max.x + margine, q.max.y + margine, q.max.z + margine))
            d += _distanze(_campioni(sub, 1500), q)
        return min(d) if d else None

    def _sostegni(oggetti, pezzi, misure, contatti, soglie):
        """Chi regge chi. Si parte dalla struttura (muri, pavimento) e ci si allarga: un oggetto e' retto se il
        sostegno che ha sotto e' retto ed e' entro soglia, oppure se tocca (o compenetra) qualcosa di retto.
        Due libri che si toccano a mezz'aria non si reggono a vicenda: nessuno dei due arriva alla struttura."""
        s = soglie["sospeso_cm"]
        struttura = {p.etichetta for p in pezzi if p.struttura}
        retti = set(struttura)
        stato = {}
        cambiato = True
        while cambiato:
            cambiato = False
            for p in oggetti:
                e = p.etichetta
                if e in retti:
                    continue
                m = misure[e]
                if m.get("sotto") in retti and m.get("gap_cm", 1e9) <= s:
                    stato[e] = {"stato": "appoggiato"}
                else:
                    vicini = sorted((d, o) for o, d in contatti.get(e, {}).items()
                                    if o in retti and d <= (soglie["appeso_cm"] if o in struttura else s))
                    if not vicini:
                        continue
                    d, o = vicini[0]
                    stato[e] = {"stato": "appeso" if o in struttura else "a contatto", "contatto_cm": round(d, 2), "tocca": o}
                retti.add(e); cambiato = True
        for p in oggetti:
            e = p.etichetta
            if e in stato:
                continue
            m = misure[e]
            # il piu' vicino tra i sostegni veri (retti): e' la distanza da chiudere
            cand = [(d, o) for o, d in contatti.get(e, {}).items() if o in retti]
            if m.get("sotto") in retti:
                cand.append((m["gap_cm"], m["sotto"]))
            d, o = min(cand) if cand else (None, None)
            # sta sopra un oggetto che a sua volta non e' retto: il difetto e' dell'altro
            su_sospeso = m.get("sotto") is not None and m["sotto"] not in retti and -s <= m.get("gap_cm", 1e9) <= s
            stato[e] = {"stato": "su un sospeso" if su_sospeso else "SOSPESO",
                        "distanza_cm": None if d is None else round(d, 2), "sostegno_vicino": o}
        return stato

    # ------------------------------------------------------------ compenetrazione
    def _profondita(a, b, soglie):
        """Quanto la superficie di `a` entra dentro `b`: (profondita' cm, punto piu' profondo)."""
        m = 0.1     # un filo oltre l'ingombro comune: una faccia che sta proprio sul piano di taglio non va persa
        bmin = V(max(a.min.x, b.min.x) - m, max(a.min.y, b.min.y) - m, max(a.min.z, b.min.z) - m)
        bmax = V(min(a.max.x, b.max.x) + m, min(a.max.y, b.max.y) + m, min(a.max.z, b.max.z) + m)
        sub = _taglia(a.dm, bmin, bmax)
        dentro = _dentro(_campioni(sub, soglie["campioni"]), b)
        if not dentro:
            return 0.0, None
        dist = _distanze(dentro, b)
        k = max(range(len(dist)), key=lambda i: dist[i])
        return dist[k], dentro[k]

    def _voluto(a, b, incastri):
        for inc in incastri:
            if (_corrisponde(a, [inc["a"]]) and _corrisponde(b, [inc["b"]])) or \
               (_corrisponde(b, [inc["a"]]) and _corrisponde(a, [inc["b"]])):
                return inc.get("motivo", "voluto")
        return None

    # ------------------------------------------------------------ passaggi
    def _capsula(cfg, mondo):
        c = dict(cfg.get("capsula", {}))
        if "raggio" not in c:
            try:
                gm = mondo.get_world_settings().get_editor_property("default_game_mode")
                pedina = unreal.get_default_object(gm).get_editor_property("default_pawn_class")
                cdo = unreal.get_default_object(pedina)
                cap = cdo.get_editor_property("capsule_component")
                c = {"raggio": cap.get_unscaled_capsule_radius(), "mezza_altezza": cap.get_unscaled_capsule_half_height(),
                     "gradino": cdo.get_editor_property("character_movement").get_editor_property("max_step_height"),
                     "personaggio": pedina.get_name()}
            except Exception as e:
                c = {"raggio": 34.0, "mezza_altezza": 88.0, "gradino": 45.0, "personaggio": "predefinita (" + str(e)[:60] + ")"}
        return c

    def _spazzata(mondo, da, a, raggio, mezza):
        hit = unreal.SystemLibrary.capsule_trace_single_by_profile(mondo, da, a, raggio, mezza, "Pawn", False, [],
                                                                    unreal.DrawDebugTrace.NONE, True)
        if hit is None:
            return None
        t = hit.to_tuple()
        # (blocking_hit, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, ...)
        attore = next((x for x in t if isinstance(x, unreal.Actor)), None)
        return {"ostacolo": attore.get_actor_label() if attore else "?", "parte_dentro": bool(t[1]),
                "a_cm": round(float(t[3]), 1), "punto": [round(t[5].x, 1), round(t[5].y, 1), round(t[5].z, 1)]}

    def _passaggi(cfg, mondo, soglie):
        giro = cfg.get("giro", {})
        if not giro:
            return {"nota": "nessun punto del giro nella configurazione"}
        cap = _capsula(cfg, mondo)
        r, h, g = cap["raggio"], cap["mezza_altezza"], cap.get("gradino", 45.0)
        mezza = max(r + 0.1, h - g / 2)            # capsula accorciata sotto: il personaggio sale i gradini fino a `gradino`
        marg = soglie["margine_passaggio_cm"]
        punti, centri = [], {}
        for nome, (x, y) in giro.items():
            terra = unreal.SystemLibrary.line_trace_single(mondo, V(x, y, 150), V(x, y, -200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                           False, [], unreal.DrawDebugTrace.NONE, True)
            z0 = terra.to_tuple()[4].z if terra else 0.0
            c = V(x, y, z0 + g + mezza + 0.5)
            centri[nome] = c
            fermo = _spazzata(mondo, c, V(c.x, c.y, c.z + 0.1), r, mezza)
            largo = _spazzata(mondo, c, V(c.x, c.y, c.z + 0.1), r + marg, max(mezza, r + marg + 0.1))
            punti.append({"nome": nome, "pos": [x, y, round(z0, 1)],
                          "stato": "ostruito" if fermo else ("stretto" if largo else "libero"),
                          "ostacolo": (fermo or largo or {}).get("ostacolo")})
        tratti, nomi = [], list(giro)
        for a, b in zip(nomi, nomi[1:]):
            urto = _spazzata(mondo, centri[a], centri[b], r, mezza)
            largo = None if urto else _spazzata(mondo, centri[a], centri[b], r + marg, max(mezza, r + marg + 0.1))
            tratti.append({"da": a, "a": b, "stato": "ostruito" if urto else ("stretto" if largo else "libero"),
                           "ostacolo": (urto or largo or {}).get("ostacolo"), "punto": (urto or largo or {}).get("punto")})
        return {"capsula": {k: (round(v, 1) if isinstance(v, float) else v) for k, v in cap.items()}, "punti": punti, "tratti": tratti}

    # ------------------------------------------------------------ vani
    def _raggio_struttura(strutture, origine, direzione, massimo=400.0):
        migliore = None
        for s in strutture:
            r = s.dm.find_nearest_ray_intersection_with_mesh(s.bvh, origine, direzione, QOPT)
            h = _di(r, unreal.GeometryScriptRayHitResult)
            if h and h.hit and 0 <= h.ray_parameter <= massimo and (migliore is None or h.ray_parameter < migliore):
                migliore = h.ray_parameter
        return migliore

    def _vani(cfg, pezzi, soglie):
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        attori = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
        strutture = [p for p in pezzi if p.struttura]
        esiti = []
        for v in cfg.get("vani", []):
            a = attori.get(v["asset"])
            if a is None:
                esiti.append({"nome": v.get("nome", v["asset"]), "stato": "asset non trovato"})
                continue
            comps = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]
            if v.get("componente"):
                comps = [c for c in comps if c.get_name() == v["componente"]] or comps
            c = comps[0]
            lmin, lmax = c.get_local_bounds()
            t = c.get_world_transform()
            sc = t.scale3d
            dims = [(lmax.x - lmin.x) * abs(sc.x), (lmax.y - lmin.y) * abs(sc.y), (lmax.z - lmin.z) * abs(sc.z)]
            centro = t.transform_location(V((lmin.x + lmax.x) / 2, (lmin.y + lmax.y) / 2, (lmin.z + lmax.z) / 2))
            assi = [t.transform_direction(V(1, 0, 0)).normal(), t.transform_direction(V(0, 1, 0)).normal()]
            i_sp = 0 if dims[0] < dims[1] else 1               # spessore = dimensione orizzontale minore
            norm, tang = assi[i_sp], assi[1 - i_sp]
            L, H, S = dims[1 - i_sp], dims[2], dims[i_sp]
            su = V(0, 0, 1)
            def misura(c0):
                larg, alt = [], []
                for fz in (-0.3, 0.0, 0.3):
                    o = c0 + su * (fz * H)
                    d1, d2 = _raggio_struttura(strutture, o, tang), _raggio_struttura(strutture, o, tang * -1.0)
                    larg.append(None if d1 is None or d2 is None else d1 + d2)
                for fx in (-0.3, 0.0, 0.3):
                    o = c0 + tang * (fx * L)
                    d1, d2 = _raggio_struttura(strutture, o, su), _raggio_struttura(strutture, o, su * -1.0)
                    alt.append(None if d1 is None or d2 is None else d1 + d2)
                return (None if any(x is None for x in larg) else min(larg)), (None if any(x is None for x in alt) else min(alt))
            # l'asset puo' stare davanti o dietro il muro: si cerca lungo la normale la profondita' dove il vano e' piu' stretto
            Lv = Hv = None; fuori_asse = 0.0
            for k in range(-12, 13):
                l, h = misura(centro + norm * (k * 5.0))
                if l is not None and h is not None and (Lv is None or l < Lv - 0.5 or (abs(l - Lv) <= 0.5 and abs(k) * 5.0 < abs(fuori_asse))):
                    Lv, Hv, fuori_asse = l, h, k * 5.0
            e = {"nome": v.get("nome", v["asset"]), "asset": v["asset"], "componente": c.get_name(),
                 "asset_larghezza": round(L, 1), "asset_altezza": round(H, 1), "asset_spessore": round(S, 1),
                 "centro": [round(centro.x, 1), round(centro.y, 1), round(centro.z, 1)],
                 "normale": [round(norm.x, 3), round(norm.y, 3), 0.0],
                 "vano_larghezza": None if Lv is None else round(Lv, 1), "vano_altezza": None if Hv is None else round(Hv, 1),
                 "vano_a_cm_dal_centro_asset": fuori_asse}
            if Lv is None or Hv is None or Lv > 2.5 * L:
                e["stato"] = "fuori dal vano"          # i raggi dal centro dell'asset non trovano le spallette
            else:
                e["gioco_per_lato"] = round((Lv - L) / 2, 1)
                e["gioco_in_alto"] = round(Hv - H, 1)
                if Lv < L or Hv < H:
                    e["stato"] = "stretto"             # l'asset e' piu' grande del vano: compenetra il muro
                elif (Lv - L) / 2 > soglie["gioco_vano_max_cm"] or Hv - H > 2 * soglie["gioco_vano_max_cm"]:
                    e["stato"] = "largo"
                else:
                    e["stato"] = "giusto"
            esiti.append(e)
        return esiti

    # ------------------------------------------------------------ vista dall'alto
    def _vista(cfg, pezzi, segnalati, cartella, mondo):
        """Cattura ortografica dall'alto (colore di base, soffitto nascosto) e viewport dell'editor sulla stessa vista."""
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        tetto = [p.attore for p in pezzi if _corrisponde(p.etichetta, cfg.get("soffitto", []))]
        dentro = [p for p in pezzi if not p.struttura] or pezzi
        x0, x1 = min(p.min.x for p in dentro), max(p.max.x for p in dentro)
        y0, y1 = min(p.min.y for p in dentro), max(p.max.y for p in dentro)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        lato = max(x1 - x0, y1 - y0) + 120.0
        quota = max(p.max.z for p in pezzi) + 100.0
        info = {"centro": [round(cx, 1), round(cy, 1)], "lato_cm": round(lato, 1), "pixel": 1600}
        try:
            cam = eas.spawn_actor_from_class(unreal.SceneCapture2D, V(cx, cy, quota), unreal.Rotator(roll=0, pitch=-90, yaw=0), True)
            cc = cam.capture_component2d
            rt = unreal.RenderingLibrary.create_render_target2d(mondo, 1600, 1600, unreal.TextureRenderTargetFormat.RTF_RGBA8)
            cc.set_editor_property("projection_type", unreal.CameraProjectionMode.ORTHOGRAPHIC)
            cc.set_editor_property("ortho_width", lato)
            cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_BASE_COLOR)
            cc.set_editor_property("texture_target", rt)
            cc.set_editor_property("capture_every_frame", False)
            for a in tetto:
                cc.hide_actor_components(a, False)
            cc.capture_scene()
            unreal.RenderingLibrary.export_render_target(mondo, rt, cartella, "vista_alto.png")
            eas.destroy_actor(cam)
            info["file"] = "vista_alto.png"
        except Exception as e:
            info["errore"] = str(e)[:200]
        # la stessa vista nella viewport dell'editor, con i segnalati selezionati: il lavoro si vede
        for a in tetto:
            a.set_is_temporarily_hidden_in_editor(True)
        ues.set_level_viewport_camera_info(V(cx, cy, quota + lato * 0.6), unreal.Rotator(roll=0, pitch=-90, yaw=0))
        eas.set_selected_level_actors([p.attore for p in pezzi if p.etichetta in segnalati])
        return info

    def mostra_soffitto():
        """Rimette visibili nell'editor gli attori nascosti per la vista dall'alto."""
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        for a in eas.get_all_level_actors():
            if a.is_temporarily_hidden_in_editor():
                a.set_is_temporarily_hidden_in_editor(False)

    # ------------------------------------------------------------ principale
    async def _misura(cfg, soglie):
        """Appoggio e compenetrazione di tutti i pezzi raccolti."""
        pezzi, saltati = _raccogli(cfg)
        await asyncio.sleep(0)
        oggetti = [p for p in pezzi if not p.struttura]

        # compenetrazioni (prima: servono all'appoggio)
        coppie = []
        for i, a in enumerate(pezzi):
            for b in pezzi[i + 1:]:
                if a.struttura and b.struttura:
                    continue
                if any(min(getattr(a.max, k), getattr(b.max, k)) - max(getattr(a.min, k), getattr(b.min, k)) < soglie["rumore_cm"] for k in "xyz"):
                    continue
                pa, qa = _profondita(a, b, soglie)
                pb, qb = _profondita(b, a, soglie)
                prof, punto = (pa, qa) if pa >= pb else (pb, qb)
                if prof >= soglie["rumore_cm"]:
                    motivo = _voluto(a.etichetta, b.etichetta, cfg.get("incastri", []))
                    coppie.append({"a": a.etichetta, "b": b.etichetta, "profondita_cm": round(prof, 2),
                                   "punto": [round(punto.x, 1), round(punto.y, 1), round(punto.z, 1)],
                                   "voluto": motivo, "segnalata": prof > soglie["compenetra_cm"] and motivo is None})
            await asyncio.sleep(0)
        coppie.sort(key=lambda c: -c["profondita_cm"])

        # contatti: distanza minima tra le superfici di ogni coppia vicina (0 se si compenetrano)
        contatti = {}
        for c in coppie:
            contatti.setdefault(c["a"], {})[c["b"]] = 0.0
            contatti.setdefault(c["b"], {})[c["a"]] = 0.0
        for i, a in enumerate(pezzi):
            for b in pezzi[i + 1:]:
                if (a.struttura and b.struttura) or b.etichetta in contatti.get(a.etichetta, {}):
                    continue
                d = _distanza(a, b)
                if d is not None and d <= 5.0:
                    contatti.setdefault(a.etichetta, {})[b.etichetta] = d
                    contatti.setdefault(b.etichetta, {})[a.etichetta] = d
            await asyncio.sleep(0)

        # appoggio
        misure = {p.etichetta: _appoggio(p, pezzi, soglie) for p in oggetti}
        sostegni = _sostegni(oggetti, pezzi, misure, contatti, soglie)
        righe = []
        for n, p in enumerate(oggetti, 1):
            ap = dict(misure[p.etichetta]); ap.update(sostegni[p.etichetta])
            ap["affonda"] = ap.get("gap_cm", 0.0) < -soglie["compenetra_cm"]     # sotto il piano che lo regge
            righe.append({"n": n, "etichetta": p.etichetta, "classe": p.attore.get_class().get_name(),
                          "cartella": str(p.attore.get_folder_path()),
                          "min": [round(p.min.x, 1), round(p.min.y, 1), round(p.min.z, 1)],
                          "max": [round(p.max.x, 1), round(p.max.y, 1), round(p.max.z, 1)],
                          "impronta": p.impronta, "collisione": p.collisione, "triangoli": p.triangoli, "appoggio": ap})
        return pezzi, saltati, oggetti, righe, coppie

    async def controlla(config=None, cartella=None):
        ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        if ues.get_game_world() is not None:
            raise RuntimeError("PIE aperto: il controllo di scena gira sul livello dell'editor, a gioco fermo")
        cfg = json.load(open(config, encoding="utf-8")) if config else {}
        soglie = dict(SOGLIE); soglie.update(cfg.get("soglie", {}))
        mondo = ues.get_editor_world()
        livello = mondo.get_name()
        if cartella is None:
            gioco = cfg.get("gioco") or (os.path.abspath(os.path.join(os.path.dirname(config), "..", "..", "..")) if config else unreal.Paths.project_saved_dir())
            cartella = os.path.join(gioco, "08_test", "cancelli", "scena_" + livello)
        os.makedirs(cartella, exist_ok=True)
        t0 = time.time()
        pezzi, saltati, oggetti, righe, coppie = await _misura(cfg, soglie)
        passaggi = _passaggi(cfg, mondo, soglie)
        vani = _vani(cfg, pezzi, soglie)
        sospesi = [r["etichetta"] for r in righe if r["appoggio"]["stato"] == "SOSPESO"]
        compen = [c for c in coppie if c["segnalata"]]
        affondati = [r["etichetta"] for r in righe if r["appoggio"]["affonda"]]
        segnalati = set(sospesi) | set(affondati) | {c[k] for c in compen for k in ("a", "b")}
        vista = _vista(cfg, pezzi, segnalati, cartella, mondo)
        esito = {
            "livello": mondo.get_path_name(), "data": time.strftime("%Y-%m-%d %H:%M"), "secondi": round(time.time() - t0, 1),
            "soglie": soglie, "struttura": [{"etichetta": p.etichetta, "impronta": p.impronta} for p in pezzi if p.struttura],
            "saltati_nascosti_in_gioco": saltati,
            "conteggi": {"oggetti": len(oggetti), "sospesi": len(sospesi),
                         "su_un_sospeso": sum(1 for r in righe if r["appoggio"]["stato"] == "su un sospeso"),
                         "appesi": sum(1 for r in righe if r["appoggio"]["stato"] == "appeso"),
                         "affondati_nel_sostegno": len(affondati),
                         "compenetrazioni_segnalate": len(compen),
                         "compenetrazioni_volute": sum(1 for c in coppie if c["voluto"]),
                         "senza_collisione": sum(1 for r in righe if not r["collisione"]),
                         "punti_del_giro_non_liberi": sum(1 for q in passaggi.get("punti", []) if q["stato"] != "libero"),
                         "tratti_ostruiti": sum(1 for q in passaggi.get("tratti", []) if q["stato"] == "ostruito"),
                         "vani_non_giusti": sum(1 for v in vani if v["stato"] != "giusto")},
            "oggetti": righe, "compenetrazioni": coppie, "passaggi": passaggi, "vani": vani, "vista": vista,
        }
        c = esito["conteggi"]
        esito["avvisi"] = c["sospesi"] + c["affondati_nel_sostegno"] + c["compenetrazioni_segnalate"] + c["punti_del_giro_non_liberi"] + c["vani_non_giusti"]
        esito["esito"] = "verde" if esito["avvisi"] == 0 else "avvisi"
        json.dump(percorsi_relativi(esito, cartella), open(os.path.join(cartella, "esito.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        return {"cartella": cartella, "secondi": esito["secondi"], "conteggi": c, "esito": esito["esito"],
                "sospesi": sospesi, "affondati": affondati, "compenetrazioni": [(x["a"], x["b"], x["profondita_cm"]) for x in compen]}


    async def prova():
        """Caso buono e caso cattivo, costruiti e poi tolti nel livello aperto (lontano dalla scena, a quota 5000):
        un piano, un cubo appoggiato, uno sospeso di 2 cm, uno che entra di 3 cm nel primo, uno sopra il sospeso."""
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        cubo = unreal.load_asset("/Engine/BasicShapes/Cube")           # 100 cm di lato, centro al centro
        fatti = []
        def metti(nome, x, y, z, sx=0.2, sy=0.2, sz=0.2):
            a = eas.spawn_actor_from_class(unreal.StaticMeshActor, V(x, y, 5000 + z), unreal.Rotator())
            a.static_mesh_component.set_static_mesh(cubo)
            a.set_actor_scale3d(V(sx, sy, sz)); a.set_actor_label(nome); fatti.append(a)
        try:
            metti("ProvaScena_Piano", 0, 0, -5, 4, 4, 0.1)             # piano: faccia alta a quota 0
            metti("ProvaScena_Buono", -100, 0, 10)                     # appoggiato
            metti("ProvaScena_Sospeso", 0, 0, 12)                      # 2 cm sopra il piano
            metti("ProvaScena_Sopra", 0, 0, 32)                        # appoggiato sul sospeso
            metti("ProvaScena_Dentro", -83, 0, 10)                     # entra di 3 cm nel buono
            metti("ProvaScena_Muro", 100, 0, 50, 0.1, 2, 1)            # parete: faccia a x = 95
            metti("ProvaScena_Quadro", 93.5, 0, 60, 0.02, 0.3, 0.3)    # a 0,5 cm dalla parete: appeso
            cfg = {"solo": ["ProvaScena_*"], "struttura": ["ProvaScena_Piano", "ProvaScena_Muro"]}
            pezzi, _, oggetti, righe, coppie = await _misura(cfg, dict(SOGLIE))
            st = {r["etichetta"][11:]: r["appoggio"] for r in righe}
            if len(st) < 5:
                return {"esito": "NON PASSA", "nota": "pezzi di prova non raccolti", "pezzi": [p.etichetta for p in pezzi]}
            prof = {(c["a"][11:], c["b"][11:]): c["profondita_cm"] for c in coppie if c["segnalata"]}
            attesi = {
                "buono appoggiato": st["Buono"]["stato"] == "appoggiato",
                "sospeso trovato": st["Sospeso"]["stato"] == "SOSPESO" and abs(st["Sospeso"]["distanza_cm"] - 2.0) < 0.2,
                "sopra un sospeso": st["Sopra"]["stato"] == "su un sospeso",
                "quadro appeso": st["Quadro"]["stato"] == "appeso",
                "compenetrazione trovata": len(prof) == 1 and abs(list(prof.values())[0] - 3.0) < 0.5 and set(list(prof)[0]) == {"Buono", "Dentro"},
            }
            return {"esito": "PASSA" if all(attesi.values()) else "NON PASSA", "controlli": attesi, "stati": st, "pezzi": [p.etichetta for p in pezzi],
                    "compenetrazioni": {a + "-" + b: v for (a, b), v in prof.items()}}
        finally:
            for a in fatti:
                eas.destroy_actor(a)


# ================================================================ parte fuori da Unreal: pianta segnata e tabella
COLORI = {"SOSPESO": (230, 40, 40), "compenetra": (240, 140, 0), "appeso": (60, 130, 230), "appoggiato": (60, 170, 80),
          "a contatto": (60, 170, 80), "su un sospeso": (230, 120, 120),
          "non misurato": (150, 150, 150)}


def tabella(e):
    righe = [f"Livello {e['livello']}  ({e['data']}, {e['secondi']} s)  esito: {e['esito']}  avvisi: {e['avvisi']}", ""]
    righe.append(f"{'n':>3} {'oggetto':<24} {'appoggio':<19} {'cm':>7} {'sotto / tocca':<22} {'coll':<5}")
    for r in e["oggetti"]:
        a = r["appoggio"]
        if a["stato"] == "appoggiato":
            chi, gap = a.get("sotto"), a.get("gap_cm")
        elif a["stato"] in ("appeso", "a contatto"):
            chi, gap = a.get("tocca"), a.get("contatto_cm")
        else:
            chi, gap = (a.get("sotto") if a["stato"] == "su un sospeso" else a.get("sostegno_vicino")), (a.get("gap_cm") if a["stato"] == "su un sospeso" else a.get("distanza_cm"))
        righe.append(f"{r['n']:>3} {r['etichetta']:<24} {a['stato'] + (' AFFONDA' if a.get('affonda') else ''):<19} {'' if gap is None else format(gap, '7.2f'):>7} {str(chi or '')[:22]:<22} {'si' if r['collisione'] else 'no':<5}")
    righe.append("")
    righe.append("Compenetrazioni (profondita' in cm; * = segnalata, v = voluta):")
    for c in e["compenetrazioni"]:
        segno = "*" if c["segnalata"] else ("v" if c["voluto"] else " ")
        righe.append(f"  {segno} {c['a']:<22} {c['b']:<22} {c['profondita_cm']:6.2f}  {c['voluto'] or ''}")
    p = e["passaggi"]
    if "punti" in p:
        righe.append("")
        righe.append(f"Passaggi (capsula {p['capsula']}):")
        for q in p["punti"]:
            righe.append(f"  punto  {q['nome']:<16} {q['stato']:<9} {q['ostacolo'] or ''}")
        for q in p["tratti"]:
            righe.append(f"  tratto {q['da']} -> {q['a']:<14} {q['stato']:<9} {q['ostacolo'] or ''}")
    if e["vani"]:
        righe.append("")
        righe.append("Vani:")
        for v in e["vani"]:
            righe.append(f"  {v['nome']:<10} {v['stato']:<15} asset {v.get('asset_larghezza')} x {v.get('asset_altezza')}  vano {v.get('vano_larghezza')} x {v.get('vano_altezza')}  gioco per lato {v.get('gioco_per_lato')}  in alto {v.get('gioco_in_alto')}")
    return "\n".join(righe)


def pianta(percorso_esito):
    """Vista dall'alto con gli oggetti segnati: sulla cattura di Unreal se c'e', altrimenti su fondo scuro."""
    from PIL import Image, ImageDraw, ImageFont
    e = json.load(open(percorso_esito, encoding="utf-8"))
    cartella = os.path.dirname(os.path.abspath(percorso_esito))
    v = e["vista"]
    N = v["pixel"]
    f = os.path.join(cartella, v.get("file", "_manca_"))
    img = Image.open(f).convert("RGB").resize((N, N)) if os.path.exists(f) else Image.new("RGB", (N, N), (25, 25, 28))
    if os.path.exists(f):                       # la cattura a colore di base e' scura: si schiarisce per leggerla
        img = Image.eval(img, lambda x: min(255, int(x * 1.6 + 18)))
    tela = Image.new("RGB", (N + 560, N), (18, 18, 20)); tela.paste(img, (0, 0)); img = tela
    d = ImageDraw.Draw(img, "RGBA")
    try:
        font = ImageFont.truetype("arial.ttf", 18); piccolo = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        font = piccolo = ImageFont.load_default()
    cx, cy = v["centro"]; k = N / v["lato_cm"]
    # camera in giu' con yaw 0: destra dell'immagine = +Y del mondo, alto dell'immagine = +X
    px = lambda x, y: (N / 2 + (y - cy) * k, N / 2 - (x - cx) * k)
    for s in e["struttura"]:
        d.polygon([px(*q) for q in s["impronta"]], outline=(120, 120, 120, 160))
    compen = {}
    for c in e["compenetrazioni"]:
        if c["segnalata"]:
            for kk in ("a", "b"):
                compen[c[kk]] = max(compen.get(c[kk], 0), c["profondita_cm"])
    legenda = []
    for r in e["oggetti"]:
        if r["appoggio"].get("affonda"):
            compen[r["etichetta"]] = max(compen.get(r["etichetta"], 0), -r["appoggio"]["gap_cm"])
        stato = r["appoggio"]["stato"]
        chiave = "SOSPESO" if stato == "SOSPESO" else ("compenetra" if r["etichetta"] in compen else stato)
        col = COLORI.get(chiave, (150, 150, 150))
        pol = [px(*q) for q in r["impronta"]]
        segnalato = chiave in ("SOSPESO", "compenetra")
        d.polygon(pol, outline=col + (255,), fill=col + ((70,) if segnalato else (0,)))
        if segnalato:
            d.line(pol + [pol[0]], fill=col + (255,), width=4)
            mx, my = sum(p[0] for p in pol) / 4, sum(p[1] for p in pol) / 4
            d.ellipse([mx - 15, my - 15, mx + 15, my + 15], fill=col + (255,), outline=(255, 255, 255, 255))
            d.text((mx, my), str(r["n"]), fill=(255, 255, 255), font=piccolo, anchor="mm")
            dett = (f"sospeso {r['appoggio'].get('distanza_cm', '?')} cm" if chiave == "SOSPESO" else f"compenetra {compen[r['etichetta']]:.1f} cm")
            if chiave == "SOSPESO" and r["etichetta"] in compen:
                dett += f", compenetra {compen[r['etichetta']]:.1f} cm"
            legenda.append((r["n"], r["etichetta"], dett, col))
    for c in e["compenetrazioni"]:
        if c["segnalata"]:
            x, y = px(c["punto"][0], c["punto"][1])
            d.line([x - 8, y - 8, x + 8, y + 8], fill=(255, 255, 0, 255), width=3)
            d.line([x - 8, y + 8, x + 8, y - 8], fill=(255, 255, 0, 255), width=3)
    pg = e["passaggi"]
    if "punti" in pg:
        pos = {q["nome"]: px(q["pos"][0], q["pos"][1]) for q in pg["punti"]}
        rr = pg["capsula"]["raggio"] * k
        for q in pg["tratti"]:
            col = {"libero": (90, 220, 220, 140), "stretto": (240, 220, 60, 200), "ostruito": (255, 60, 200, 230)}[q["stato"]]
            d.line([pos[q["da"]], pos[q["a"]]], fill=col, width=3)
        for q in pg["punti"]:
            col = {"libero": (90, 220, 220, 255), "stretto": (240, 220, 60, 255), "ostruito": (255, 60, 200, 255)}[q["stato"]]
            x, y = pos[q["nome"]]
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col, width=3)
            d.text((x, y - rr - 12), q["nome"], fill=col, font=piccolo, anchor="mm")
    # legenda, a destra della pianta
    c = e["conteggi"]; x0 = N + 16
    d.text((x0, 16), f"{os.path.basename(e['livello'].split('.')[0])}  {e['data']}", fill=(255, 255, 255), font=font)
    d.text((x0, 44), f"oggetti {c['oggetti']}   sospesi {c['sospesi']}   compenetrazioni {c['compenetrazioni_segnalate']}", fill=(220, 220, 220), font=piccolo)
    d.text((x0, 66), f"affondati {c['affondati_nel_sostegno']}   sopra un sospeso {c['su_un_sospeso']}   appesi {c['appesi']}", fill=(220, 220, 220), font=piccolo)
    for i, (nome, col) in enumerate((("sospeso", COLORI["SOSPESO"]), ("sopra un sospeso", COLORI["su un sospeso"]), ("compenetra o affonda", COLORI["compenetra"]),
                                     ("appeso a muro", COLORI["appeso"]), ("appoggiato", COLORI["appoggiato"]))):
        d.rectangle([x0, 98 + 22 * i, x0 + 14, 112 + 22 * i], fill=col + (255,))
        d.text((x0 + 22, 96 + 22 * i), nome, fill=(200, 200, 200), font=piccolo)
    d.text((x0, 210), "x gialla = punto piu' profondo; cerchi = giro a piedi", fill=(200, 200, 200), font=piccolo)
    for i, (n, et, dett, col) in enumerate(legenda):
        d.text((x0, 246 + 24 * i), f"{n:>2}  {et}: {dett}", fill=col, font=piccolo)
    out = os.path.join(cartella, "vista_alto_segnata.png")
    img.save(out)
    return out


if __name__ == "__main__" and not IN_UNREAL:
    if len(sys.argv) >= 3 and sys.argv[1] == "pianta":
        e = json.load(open(sys.argv[2], encoding="utf-8"))
        print(tabella(e))
        print("\nVista dall'alto segnata:", pianta(sys.argv[2]))
    else:
        print(__doc__)
