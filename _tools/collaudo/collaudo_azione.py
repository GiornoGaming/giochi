"""
Collaudo di un'azione del personaggio su un oggetto (sedersi, aprire, raccogliere): i cinque criteri della scheda
_docs/metodo/07_interazione.md, misurati sul log del gioco. Stesso schema di _tools/audio/analisi_giro.py: il gioco
scrive, lo script guida la finestra e poi fa i conti. Nessun giudizio a occhio; le foto dalle due camere fisse sono
l'allegato, non la prova.

Prima, una volta sola, nell'editor (vedi registro_collaudo.py): costruisci(), aggancia(personaggio), prepara(config).
Poi, da PowerShell o da un terminale (durante la prova non si toccano tastiera e mouse):
    python _tools/collaudo/collaudo_azione.py <gioco>/07_progetti/unreal/collaudo/azione_<nome>.json
    python _tools/collaudo/collaudo_azione.py <config> --analizza <gioco.log>      solo i conti, su un log gia' scritto
    python _tools/collaudo/collaudo_azione.py --prova                               caso buono e caso cattivo, senza gioco
Scrive in <gioco>/08_test/cancelli/azione_<nome>/: gioco_<ora>.log, esito.json, esito.md, lato.png, bassa.png.
Codice di uscita: 0 tutti i criteri passano, 1 almeno uno non passa, 2 prova non valida (disturbata o gioco non partito).

Config (JSON): gioco, nome, scheda (la scheda dell'azione), mappa, opzioni_mappa (per esempio ?game=...), personaggio,
comandi (comandi di console all'avvio, per esempio "viewmode unlit" se il livello parte al buio), attese_ms {entrata, uscita}.

Criteri e soglie (nascono come avvisi; quelle della scheda dell'azione, campo "criteri", hanno la precedenza):
  raggio       il tasto fuori dal raggio non fa partire niente; dentro e sul bordo interno parte
  aggancio     il personaggio e' PORTATO sul punto (nessun salto oltre salto_cm in un fotogramma); errore finale della
               capsula sotto 2 cm e 3 gradi; nessun arto con l'asse dentro l'oggetto, nella posa finale e durante l'entrata
  scivolamento piede in appoggio fermo: sotto 5 cm/s e sotto 2 cm per appoggio, dall'inizio dell'entrata alla fine dell'uscita
  ripetuto     dieci pressioni in due secondi, durante e dopo l'azione: l'azione non riparte e la posizione finale e'
               quella di una seduta o di un'uscita normali, entro 1 cm
  uscita       torna a camminare, con le collisioni, in un posto da cui si muove; il tasto di movimento durante
               l'azione non sposta il personaggio
"""
import json
import math
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time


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

QUI = os.path.dirname(os.path.abspath(__file__))
SOGLIE = {
    "scivolamento_cm_s_max": 5.0, "scivolamento_cm_per_passo_max": 2.0,
    "errore_aggancio_cm_max": 2.0, "errore_aggancio_gradi_max": 3.0,
    "penetrazione_cm_max": 1.0, "spostamento_dieci_pressioni_cm_max": 1.0,
    "salto_cm": 5.0,                 # spostamento della capsula in un solo fotogramma oltre il quale e' un teletrasporto
    "piede_in_appoggio_cm": 2.5,     # il piede e' "in appoggio" entro questa quota sopra la sua altezza da fermo
    "bacino_sul_punto_cm": 15.0,     # avviso: distanza orizzontale del bacino dal punto di seduta nella posa finale
}


# ---------------------------------------------------------------- lettura del log
_V = re.compile(r"X=(-?[\d.]+) Y=(-?[\d.]+) Z=(-?[\d.]+)")
_R = re.compile(r"P=(-?[\d.]+) Y=(-?[\d.]+) R=(-?[\d.]+)")


def _vec(s):
    m = _V.search(s)
    return tuple(float(x) for x in m.groups()) if m else None


def leggi_log(percorso):
    """Fotogrammi ed eventi dalle righe COLLAUDO del log."""
    fot, eventi, inizio = [], [], None
    for riga in open(percorso, encoding="utf-8", errors="replace"):
        i = riga.find("COLLAUDO ")
        if i < 0:
            continue
        r = riga[i + 9:].rstrip()
        if r.startswith("f "):
            parti = r.split(" | ")
            testa = parti[0]
            try:
                f = {"t": float(re.search(r"t=(-?[\d.]+)", testa).group(1)),
                     "p": _vec(testa[testa.index(" p="):testa.index(" r=")]),
                     "yaw": float(_R.search(testa).group(2)),
                     "v": _vec(testa[testa.index(" v="):testa.index(" terra=")]),
                     "terra": "terra=true" in testa, "coll": "coll=true" in testa,
                     "mont": re.search(r"mont=(\S*)", testa).group(1),
                     "pen": re.search(r"pen=(\S*)", testa).group(1), "ossa": {}}
                for o in parti[1:]:
                    nome, _, val = o.partition("=")
                    f["ossa"][nome.strip()] = _vec(val)
            except (AttributeError, ValueError):
                continue
            fot.append(f)
        elif r.startswith("inizio"):
            inizio = {"ossa": re.search(r"ossa=(\S+)", r).group(1).split(","),
                      "segmenti": re.search(r"segmenti=(\S+)", r).group(1).split(","),
                      "oggetto": re.search(r"oggetto=(\S*)", r).group(1)}
        else:
            m = re.match(r"(tasto|punto|vista) (\S+) t=(-?[\d.]+)", r)
            if m:
                eventi.append({"tipo": m.group(1), "cosa": m.group(2), "t": float(m.group(3))})
            elif r.startswith("errore"):
                eventi.append({"tipo": "errore", "cosa": r, "t": -1.0})
    return fot, eventi, inizio


# ---------------------------------------------------------------- misure
def _d2(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _tra(fot, t0, t1):
    return [f for f in fot if t0 <= f["t"] <= t1]


def _in_azione(f):
    """Il personaggio e' nell'azione: non cammina (movimento spento), o non ha collisioni, o suona un montage."""
    return (not f["terra"]) or (not f["coll"]) or f["mont"] != "None"


def _fermo(fot, t, durata=0.4):
    """Posizione media della capsula attorno a t (None se non ci sono fotogrammi)."""
    q = _tra(fot, t - durata, t)
    if not q:
        return None
    return (statistics.fmean(f["p"][0] for f in q), statistics.fmean(f["p"][1] for f in q), statistics.fmean(f["p"][2] for f in q))


def _avvii(fot, t0, t1, montage=None):
    """Quante volte parte un montage (o quel montage) nell'intervallo: passaggi da un altro valore a quello."""
    n, prima = 0, None
    for f in _tra(fot, t0, t1):
        if prima is not None and f["mont"] != prima and f["mont"] != "None" and (montage is None or f["mont"] == montage):
            n += 1
        prima = f["mont"]
    return n


def _salto(fot, t0, t1):
    """Massimo spostamento orizzontale della capsula tra due fotogrammi consecutivi."""
    q = _tra(fot, t0, t1)
    return max((_d2(a["p"], b["p"]) for a, b in zip(q, q[1:])), default=0.0)


def _scivolamento(fot, t0, t1, quota_ferma, soglie):
    """Per ogni piede: intervalli in appoggio (basso e quasi fermo in verticale), cammino orizzontale e velocita' massima."""
    q = _tra(fot, t0, t1)
    peggiore = {"cm": 0.0, "cm_s": 0.0, "piede": None, "t": None}
    for piede in ("foot_l", "foot_r"):
        if piede not in quota_ferma:
            continue
        tratto = []
        def chiudi():
            if len(tratto) >= 4 and tratto[-1]["t"] - tratto[0]["t"] >= 0.15:
                cammino = sum(_d2(a["ossa"][piede], b["ossa"][piede]) for a, b in zip(tratto, tratto[1:]))
                # velocita' su finestre di 0,1 s: un fotogramma solo e' rumore
                vmax = 0.0
                for i, a in enumerate(tratto):
                    b = next((x for x in tratto[i + 1:] if x["t"] - a["t"] >= 0.1), None)
                    if b:
                        vmax = max(vmax, _d2(a["ossa"][piede], b["ossa"][piede]) / (b["t"] - a["t"]))
                if cammino > peggiore["cm"]:
                    peggiore.update({"cm": round(cammino, 2), "piede": piede, "t": round(tratto[0]["t"], 2)})
                peggiore["cm_s"] = max(peggiore["cm_s"], round(vmax, 1))
        for a, b in zip(q, q[1:]):
            pa, pb = a["ossa"].get(piede), b["ossa"].get(piede)
            dt = b["t"] - a["t"]
            giu = pa and pb and dt > 0 and pb[2] <= quota_ferma[piede] + soglie["piede_in_appoggio_cm"] and abs(pb[2] - pa[2]) / dt < 5.0
            if giu:
                if not tratto:
                    tratto.append(a)
                tratto.append(b)
            else:
                chiudi(); tratto = []
        chiudi()
    return peggiore


def analizza(fot, eventi, inizio, piano, cfg):
    """I cinque criteri. Le prove si riconoscono dagli eventi 'punto n' del log (n = indice in piano['sequenza'])."""
    soglie = dict(SOGLIE); soglie.update({k: v for k, v in piano.get("criteri", {}).items() if isinstance(v, (int, float))})
    tasto = piano["tasto"]
    seq = piano["sequenza"]
    agg = piano["aggancio"]
    segmenti = inizio["segmenti"] if inizio else []
    punti_ev = [e for e in eventi if e["tipo"] == "punto"]
    fine = fot[-1]["t"] if fot else 0.0
    prove = []
    for i, e in enumerate(punti_ev):
        n = int(e["cosa"])
        if n >= len(seq):
            continue
        t1 = punti_ev[i + 1]["t"] if i + 1 < len(punti_ev) else fine
        prove.append({"n": n, "voce": seq[n], "t0": e["t"], "t1": t1,
                      "tasti": [x for x in eventi if x["tipo"] == "tasto" and e["t"] <= x["t"] < t1]})
    # altezza dei piedi da fermo: mediana nei tratti in piedi e fermi (subito dopo ogni punto, prima del tasto)
    quota = {}
    for piede in ("foot_l", "foot_r"):
        zs = []
        for p in prove:
            t_tasto = p["tasti"][0]["t"] if p["tasti"] else p["t1"]
            zs += [f["ossa"][piede][2] for f in _tra(fot, p["t0"] + 0.2, t_tasto) if f["ossa"].get(piede) and not _in_azione(f)]
        if zs:
            quota[piede] = statistics.median(zs)

    R = {"raggio": [], "aggancio": [], "scivolamento": [], "ripetuto": [], "uscita": []}
    uscite_normali, sedute_normali = [], []
    for p in prove:
        v, tasti_c = p["voce"], [x for x in p["tasti"] if x["cosa"] == tasto]
        if not tasti_c:
            R[v["prova"] if v["prova"] in R else "raggio"].append({"punto": v["nome"], "passa": False, "nota": "nessuna pressione del tasto nel log"})
            continue
        tc = tasti_c[0]["t"]
        prima = _fermo(fot, tc - 0.02)
        partita = any(_in_azione(f) for f in _tra(fot, tc, min(tc + 1.0, p["t1"])))
        if v["prova"] == "raggio" or v["prova"] == "aggancio":
            R["raggio"].append({"punto": v["nome"], "distanza_cm": v["distanza"], "raggio_cm": piano["raggio_cm"],
                                "deve_partire": v["deve_partire"], "parte": partita, "passa": partita == v["deve_partire"]})
        if not partita or v["prova"] not in ("aggancio", "ripetuto_durante", "ripetuto_dopo", "uscita"):
            continue
        t_esce = tasti_c[1]["t"] if len(tasti_c) > 1 else p["t1"]
        if v["prova"] == "aggancio" or v["prova"] == "uscita":
            salto = _salto(fot, tc - 0.05, tc + 0.5)
            seduto = _fermo(fot, t_esce - 0.05)
            ultimo = (_tra(fot, t_esce - 0.3, t_esce - 0.02) or [None])[-1]
            err = _d2(seduto, agg["capsula"]) if seduto else None
            err_g = abs((ultimo["yaw"] - agg["yaw"] + 180) % 360 - 180) if ultimo else None
            entrata = _tra(fot, tc, t_esce)
            cinque = [entrata[int(k * (len(entrata) - 1) / 4)] for k in range(5)] if len(entrata) >= 5 else entrata
            dentro_fine = [s for s, b in zip(segmenti, ultimo["pen"]) if b == "1"] if ultimo else []
            dentro_cinque = sorted({s for f in cinque for s, b in zip(segmenti, f["pen"]) if b == "1"})
            quanti = sum(1 for f in entrata if "1" in f["pen"]) / max(1, len(entrata))
            bacino = ultimo["ossa"].get("pelvis") if ultimo else None
            misurabile = bool(inizio and inizio["oggetto"] not in ("", "None") and piano["oggetto"].get("collisione"))
            riga = {"punto": v["nome"], "partenza_cm": round(_d2(prima, agg["capsula"]), 1) if prima else None,
                    "salto_in_un_fotogramma_cm": round(salto, 1), "portato": salto <= soglie["salto_cm"],
                    "errore_cm": None if err is None else round(err, 2), "errore_gradi": None if err_g is None else round(err_g, 2),
                    "arti_dentro_posa_finale": dentro_fine, "arti_dentro_in_cinque_fotogrammi": dentro_cinque,
                    "quota_entrata_con_arti_dentro": round(quanti, 2), "penetrazione_misurabile": misurabile,
                    "bacino_dal_punto_cm": None if not bacino else round(_d2(bacino, agg["punto"]), 1),
                    "bacino_sopra_il_piano_cm": None if not bacino else round(bacino[2] - agg["punto"][2], 1)}
            riga["passa"] = bool(riga["portato"] and err is not None and err <= soglie["errore_aggancio_cm_max"]
                                 and err_g <= soglie["errore_aggancio_gradi_max"] and misurabile and not dentro_fine and not dentro_cinque)
            R["aggancio"].append(riga)
            if seduto:
                sedute_normali.append(seduto)
            # scivolamento: dall'entrata (dopo l'eventuale salto) alla fine dell'uscita
            # (fino al ritorno alla locomozione: i passi dopo sono materia della scheda 06)
            fine_azione = next((f["t"] for f in _tra(fot, t_esce + 0.3, p["t1"]) if not _in_azione(f)), p["t1"] - 0.1)
            sc = _scivolamento(fot, tc + 0.15, fine_azione, quota, soglie)
            sc.update({"punto": v["nome"], "passa": sc["cm"] <= soglie["scivolamento_cm_per_passo_max"] and sc["cm_s"] <= soglie["scivolamento_cm_s_max"]})
            R["scivolamento"].append(sc)
            # uscita
            if len(tasti_c) > 1:
                dopo = [f for f in _tra(fot, t_esce, p["t1"])]
                torna = next((f["t"] for f in dopo if not _in_azione(f) and f["t"] > t_esce + 0.3), None)
                finale = dopo[-1] if dopo else None
                mossi = [x for x in p["tasti"] if x["cosa"] in ("W", "A", "S", "D")]
                durante = [x for x in mossi if tc < x["t"] < t_esce]
                poi = [x for x in mossi if torna is not None and x["t"] > torna]
                u = {"punto": v["nome"], "torna_a_camminare_dopo_s": None if torna is None else round(torna - t_esce, 2),
                     "collisioni_accese": bool(finale and finale["coll"]), "a_terra": bool(finale and finale["terra"])}
                if durante:
                    a, b = _fermo(fot, durante[0]["t"] - 0.02, 0.2), _fermo(fot, min(durante[0]["t"] + 1.0, t_esce - 0.02), 0.2)
                    u["spostamento_con_tasto_di_movimento_durante_cm"] = round(_d2(a, b), 2) if a and b else None
                if poi:
                    a, b = _fermo(fot, poi[0]["t"] - 0.02, 0.1), _fermo(fot, min(poi[0]["t"] + 1.2, p["t1"]), 0.1)
                    u["cammina_dopo_cm"] = round(_d2(a, b), 1) if a and b else None
                else:
                    fermo_fuori = _fermo(fot, p["t1"] - 0.05)
                    if torna is not None and fermo_fuori:
                        uscite_normali.append(fermo_fuori)
                u["passa"] = bool(torna is not None and u["collisioni_accese"] and u["a_terra"]
                                  and u.get("spostamento_con_tasto_di_movimento_durante_cm", 0.0) <= 1.0
                                  and u.get("cammina_dopo_cm", 100.0) >= 20.0)
                R["uscita"].append(u)
        elif v["prova"] in ("ripetuto_durante", "ripetuto_dopo"):
            raffica = tasti_c[1:] if v["prova"] == "ripetuto_durante" else tasti_c[1:]
            if len(raffica) < 5:
                R["ripetuto"].append({"quando": v["prova"][9:], "passa": False, "nota": f"solo {len(raffica)} pressioni nel log"})
                continue
            tr0, tr1 = raffica[0]["t"], raffica[-1]["t"]
            p0 = _fermo(fot, tr0 - 0.02, 0.1)
            finale = _fermo(fot, p["t1"] - 0.05)
            ultimo = (_tra(fot, p["t1"] - 0.3, p["t1"]) or [None])[-1]
            seduto_alla_fine = bool(ultimo and _in_azione(ultimo))
            # ripartenze: montage che parte piu' volte di quanto serva (durante: zero nuove; dopo: una, l'uscita)
            avvii = _avvii(fot, tr0 - 0.02, p["t1"])
            ammessi = 0 if v["prova"] == "ripetuto_durante" else 1
            salto = _salto(fot, tr0, p["t1"])
            R["ripetuto"].append({"quando": v["prova"][9:], "pressioni": len(raffica), "in_secondi": round(tr1 - tr0, 2),
                                  "montage_ripartiti": avvii, "ammessi": ammessi, "salto_massimo_cm": round(salto, 1),
                                  "spostamento_dalla_prima_pressione_cm": round(_d2(p0, finale), 1) if p0 and finale else None,
                                  "finisce": "nell'azione" if seduto_alla_fine else "in piedi", "_finale": finale, "_seduto": seduto_alla_fine})
    # tasto ripetuto: la posizione finale contro una seduta o un'uscita normali
    for r in R["ripetuto"]:
        if "_finale" not in r:
            continue
        finale, seduto = r.pop("_finale"), r.pop("_seduto")
        rif = sedute_normali if seduto else uscite_normali
        r["scarto_da_posizione_normale_cm"] = round(min(_d2(finale, x) for x in rif), 2) if (finale and rif) else None
        r["passa"] = bool(r["montage_ripartiti"] <= r["ammessi"] and r["scarto_da_posizione_normale_cm"] is not None
                          and r["scarto_da_posizione_normale_cm"] <= soglie["spostamento_dieci_pressioni_cm_max"]
                          and r["salto_massimo_cm"] <= soglie["salto_cm"])
    esito = {"criteri": {}, "soglie": soglie, "fotogrammi": len(fot), "prove_trovate": len(prove), "prove_attese": len(seq),
             "quota_piedi_da_fermo": {k: round(v, 1) for k, v in quota.items()}}
    for nome, righe in R.items():
        esito["criteri"][nome] = {"passa": bool(righe) and all(r["passa"] for r in righe), "misure": righe,
                                  "nota": "" if righe else "nessuna misura: la prova non e' arrivata fin qui"}
    esito["passa"] = all(c["passa"] for c in esito["criteri"].values())
    return esito


# ---------------------------------------------------------------- guida della finestra
def sequenza(piano):
    """L'ordine delle prove: ogni voce e' un punto di prova (tasto F nel gioco) con cio' che si fa li'."""
    per_nome = {p["nome"]: p for p in piano["punti"]}
    voci = []
    for nome in ("doppio", "bordo_fuori"):
        if nome in per_nome:
            voci.append(dict(per_nome[nome], prova="raggio"))
    for nome in ("bordo_dentro", "dentro_davanti", "dentro_sinistra", "dentro_destra", "dentro_dietro"):
        if nome in per_nome:
            voci.append(dict(per_nome[nome], prova="aggancio"))
    base = per_nome.get("dentro_davanti") or piano["punti"][0]
    voci.append(dict(base, prova="uscita", nome="uscita_e_movimento"))
    voci.append(dict(base, prova="ripetuto_durante", nome="ripetuto_durante"))
    voci.append(dict(base, prova="ripetuto_dopo", nome="ripetuto_dopo"))
    return voci


def azioni(voce, piano, attese, foto):
    k = piano["tasto"].lower()
    k = {"spacebar": "spazio", "enter": "invio"}.get(k, k)
    ent, usc = attese.get("entrata", 6000), attese.get("uscita", 6000)
    a = ["f", "attesa:900"]
    if voce["prova"] == "raggio":
        return a + [k, "attesa:2500"]
    if voce["prova"] == "aggancio":
        a += [k, f"attesa:{ent}"]
        if foto:
            a += ["invio", "attesa:500", "foto:lato.png", "invio", "attesa:500", "foto:bassa.png", "invio", "attesa:300"]
        return a + [k, f"attesa:{usc}"]
    if voce["prova"] == "uscita":
        return a + [k, f"attesa:{ent}", "w:600", "attesa:900", k, f"attesa:{usc}", "w:700", "attesa:800"]
    raffica = []
    for _ in range(10):
        raffica += [k, "attesa:120"]
    if voce["prova"] == "ripetuto_durante":
        return a + [k, "attesa:500"] + raffica + [f"attesa:{ent + usc}"]
    return a + [k, f"attesa:{ent}"] + raffica + [f"attesa:{usc + 2000}"]


def _ps(righe, timeout):
    """Esegue righe di PowerShell da un file temporaneo (cosi' gli elenchi di azioni arrivano come elenchi)."""
    f = tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8-sig")
    f.write("\n".join(righe) + "\nexit $LASTEXITCODE\n"); f.close()
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", f.name], capture_output=True,
                           text=True, errors="replace", timeout=timeout)
    finally:
        os.unlink(f.name)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _apici(s):
    return "'" + str(s).replace("'", "''") + "'"


def _ultimo_input():
    """Istante dell'ultimo input di sistema (tastiera, mouse, o un programma che ne manda), in ms dall'avvio di Windows."""
    import ctypes

    class LII(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
    i = LII(8, 0)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(i))
    return i.dwTime


def _aspetta_input(massimo_s=70):
    """Aspetta il prossimo input esterno e torna subito dopo: se un programma ne manda uno a intervalli fissi
    (salvaschermo tenuto sveglio, strumenti di presenza), il blocco che parte qui ha davanti tutto l'intervallo libero."""
    u, t0 = _ultimo_input(), time.time()
    while time.time() - t0 < massimo_s:
        time.sleep(0.05)
        if _ultimo_input() != u:
            return round(time.time() - t0, 1)
    return None


def esegui(config):
    """Un giro; se un input esterno lo invalida, un secondo giro da capo (gioco riavviato) con i blocchi fatti partire
    subito dopo un input esterno. Al secondo disturbo si ferma: codice 2."""
    r = _giro(config, False)
    if r == "disturbo":
        print("PROVA DISTURBATA: la rifaccio da capo una volta, facendo partire ogni blocco subito dopo un input esterno.", flush=True)
        r = _giro(config, True)
    if r == "disturbo":
        print("PROVA NON VALIDA: input esterno anche al secondo giro. Si rilancia a PC fermo.")
        return 2
    return r


def _giro(config, sincrono):
    cfg = json.load(open(config, encoding="utf-8"))
    piano = json.load(open(os.path.splitext(config)[0] + "_piano.json", encoding="utf-8"))
    piano["sequenza"] = sequenza(piano)
    cartella = os.path.join(cfg["gioco"], "08_test", "cancelli", "azione_" + cfg["nome"])
    os.makedirs(cartella, exist_ok=True)
    # un log per giro: quello del giro prima puo' essere ancora tenuto aperto dalla finestra di gioco precedente
    log = os.path.join(cartella, f"gioco_{time.strftime('%H%M%S')}.log").replace("\\", "/")
    for vecchio in os.listdir(cartella):
        if vecchio in ("lato.png", "bassa.png") or (vecchio.startswith("gioco") and vecchio.endswith(".log")):
            try:
                os.remove(os.path.join(cartella, vecchio))
            except OSError:
                pass
    punti = "/".join(f"{v['x']}:{v['y']}:{v['yaw']}" for v in piano["sequenza"])
    camere = "/".join(f"{c['x']}:{c['y']}:{c['z']}:{c['pitch']}:{c['yaw']}" for c in piano["camere"])
    extra = ["-CollaudoAzione", f"-CollaudoOggetto={piano['oggetto']['nome']}", f"-CollaudoPunti={punti}", f"-CollaudoCamere={camere}",
             f"-abslog={log}", "-FORCELOGFLUSH"]
    # 60 fotogrammi al secondo fissi: senza tetto il gioco ne scrive centinaia e le soglie in cm per fotogramma non valgono
    extra.append('-ExecCmds="' + ",".join(list(cfg.get("comandi", [])) + ["t.MaxFPS 60"]) + '"')
    print("PROVA IN GIOCO: sta per aprirsi la finestra di gioco. Non toccare tastiera e mouse fino alla fine.", flush=True)
    codice, testo = _ps([f"& {_apici(os.path.join(QUI, '..', 'prova-gioco.ps1'))} -Gioco {_apici(cfg['gioco'])} "
                         f"-Mappa {_apici(cfg['mappa'] + cfg.get('opzioni_mappa', ''))} -Extra {','.join(_apici(e) for e in extra)}"], 180)
    print(testo.strip(), flush=True)
    t0 = time.time()
    while time.time() - t0 < 150:                      # il registro scrive "COLLAUDO inizio" quando il personaggio e' in scena
        if os.path.exists(log) and "COLLAUDO inizio" in open(log, encoding="utf-8", errors="replace").read():
            break
        time.sleep(2)
    else:
        print("PROVA NON VALIDA: il gioco non ha scritto 'COLLAUDO inizio' (componente non agganciato o livello non partito).")
        return 2
    u = _ultimo_input()
    time.sleep(8)                                      # shader e primo assestamento
    if _ultimo_input() != u and not sincrono:
        sincrono = True
        print("Input esterno visto durante l'avvio: ogni blocco parte subito dopo un input esterno.", flush=True)
    foto_fatte = False
    for i, voce in enumerate(piano["sequenza"]):
        fai_foto = voce["prova"] == "aggancio" and voce.get("deve_partire") and not foto_fatte and voce["nome"] == "dentro_davanti"
        az = azioni(voce, piano, cfg.get("attese_ms", {}), fai_foto)
        foto_fatte = foto_fatte or fai_foto
        print(f"[{i + 1}/{len(piano['sequenza'])}] {voce['nome']} ({voce['prova']}, {voce['distanza']} cm)", flush=True)
        if sincrono:
            atteso = _aspetta_input()
            print(f"    atteso l'input esterno: {atteso if atteso is not None else 'nessuno in 70'} s", flush=True)
        codice, testo = _ps([f"& {_apici(os.path.join(QUI, '..', 'gioca-finestra.ps1'))} -Azioni {','.join(_apici(a) for a in az)} "
                             f"-Cartella {_apici(cartella)} -Gioco {_apici(cfg['gioco'])} -ContoAllaRovescia {5 if i == 0 else 1}"], 240)
        if codice != 0 or "secondo tentativo" in testo:
            # dopo un disturbo la sequenza riparte dallo stato in cui il gioco si trova: per un'azione a interruttore non vale piu'
            print(testo.strip()[-1200:], flush=True)
            if "DISTURBO" in testo:
                return "disturbo"
            print("PROVA NON VALIDA: errore durante la guida della finestra.")
            return 2
    time.sleep(1.5)
    return concludi(config, log, piano, cfg, cartella)


def concludi(config, log, piano, cfg, cartella):
    fot, eventi, inizio = leggi_log(log)
    esito = analizza(fot, eventi, inizio, piano, cfg)
    esito.update({"azione": cfg["nome"], "data": time.strftime("%Y-%m-%d %H:%M"), "livello": piano["livello"], "log": log,
                  "aggancio": piano["aggancio"], "raggio_cm": piano["raggio_cm"], "oggetto": piano["oggetto"],
                  "foto": [f for f in ("lato.png", "bassa.png") if os.path.exists(os.path.join(cartella, f))]})
    json.dump(percorsi_relativi(esito, cartella), open(os.path.join(cartella, "esito.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    open(os.path.join(cartella, "esito.md"), "w", encoding="utf-8").write(foglio(esito))
    print(foglio(esito))
    return 0 if esito["passa"] else 1


def foglio(e):
    r = [f"# Collaudo dell'azione: {e.get('azione', '')}", "",
         f"{e.get('data', '')} — livello `{e.get('livello', '')}` — {e['fotogrammi']} fotogrammi nel log, prove trovate {e['prove_trovate']} su {e['prove_attese']}", "",
         f"**Esito: {'PASSA' if e['passa'] else 'NON PASSA'}**", "", "| Criterio | Esito | Misura peggiore |", "|---|---|---|"]
    c = e["criteri"]
    def peggiore(nome):
        m = c[nome]["misure"]
        if not m:
            return c[nome]["nota"]
        if nome == "raggio":
            sbagli = [x for x in m if not x["passa"]]
            return "; ".join(f"{x['punto']} a {x.get('distanza_cm')} cm: {'parte' if x.get('parte') else 'non parte'}" for x in (sbagli or m))
        if nome == "aggancio":
            x = max(m, key=lambda y: y["salto_in_un_fotogramma_cm"])
            dentro = sorted({s for y in m for s in y["arti_dentro_in_cinque_fotogrammi"]})
            return (f"salto di {x['salto_in_un_fotogramma_cm']} cm in un fotogramma da {x['partenza_cm']} cm ({x['punto']}); errore finale "
                    f"{max((y['errore_cm'] or 0) for y in m)} cm; arti con l'asse dentro l'oggetto: {', '.join(dentro) or 'nessuno'}"
                    + ("" if all(y["penetrazione_misurabile"] for y in m) else " (penetrazione NON misurabile: oggetto senza collisioni)"))
        if nome == "scivolamento":
            x = max(m, key=lambda y: y["cm"])
            return f"{x['piede']}: {x['cm']} cm in appoggio, {max(y['cm_s'] for y in m)} cm/s ({x['punto']})"
        if nome == "ripetuto":
            return "; ".join(f"{x.get('quando')}: montage ripartiti {x.get('montage_ripartiti')} (ammessi {x.get('ammessi')}), scarto dalla posizione normale "
                             f"{x.get('scarto_da_posizione_normale_cm')} cm, finisce {x.get('finisce')}" if "pressioni" in x else f"{x.get('quando')}: {x.get('nota')}" for x in m)
        x = [y for y in m if not y["passa"]] or m
        return "; ".join(f"{y['punto']}: torna a camminare dopo {y['torna_a_camminare_dopo_s']} s, collisioni {'si' if y['collisioni_accese'] else 'no'}"
                         + (f", con W durante l'azione si sposta di {y['spostamento_con_tasto_di_movimento_durante_cm']} cm" if 'spostamento_con_tasto_di_movimento_durante_cm' in y else "")
                         + (f", poi cammina {y['cammina_dopo_cm']} cm" if 'cammina_dopo_cm' in y else "") for y in x)
    nomi = {"raggio": "Raggio di attivazione", "aggancio": "Aggancio e penetrazione", "scivolamento": "Scivolamento dei piedi",
            "ripetuto": "Tasto ripetuto dieci volte", "uscita": "Uscita"}
    for k in ("scivolamento", "raggio", "aggancio", "ripetuto", "uscita"):
        r.append(f"| {nomi[k]} | {'passa' if c[k]['passa'] else '**non passa**'} | {peggiore(k)} |")
    r += ["", "Foto dalle camere fisse: " + (", ".join(f"`{f}`" for f in e.get("foto", [])) or "nessuna"), "",
          "Misure complete in `esito.json`. Soglie: " + ", ".join(f"{k} {v}" for k, v in e["soglie"].items()), ""]
    return "\n".join(r)


# ---------------------------------------------------------------- prova senza gioco: caso buono e caso cattivo
def _log_finto(cattivo):
    """Un log sintetico: azione fatta bene (portato in 0,4 s, fermo, uscita pulita) oppure male (teletrasporto, piedi
    che scivolano, arto dentro, tasto ripetuto che fa ripartire e sposta)."""
    righe, t = ["COLLAUDO inizio corpo=Body oggetto=Sedia punti=x ossa=pelvis,foot_l,foot_r segmenti=thigh_l-calf_l"], 0.0
    stato = {"p": [300.0, 0.0, 90.0], "mont": "None", "terra": True, "coll": True, "pen": "0", "scivola": 0.0, "piedi": 8.0}
    def fot(n=1):
        nonlocal t
        for _ in range(n):
            t += 1 / 60
            x, y, z = stato["p"]
            stato["scivola"] += 0.12 if (cattivo and stato["mont"] != "None") else 0.0
            righe.append(f"COLLAUDO f t={t:.4f} p=X={x:.3f} Y={y:.3f} Z={z:.3f} r=P=0.000000 Y=180.000000 R=0.000000 v=X=0.000 Y=0.000 Z=0.000 "
                         f"terra={'true' if stato['terra'] else 'false'} coll={'true' if stato['coll'] else 'false'} mont={stato['mont']} pen={stato['pen']}"
                         f" | pelvis=X={x:.3f} Y={y:.3f} Z=95.000 | foot_l=X={x + stato['scivola']:.3f} Y={y + 10:.3f} Z={stato['piedi']:.3f} | foot_r=X={x + stato['scivola']:.3f} Y={y - 10:.3f} Z={stato['piedi']:.3f}")
    def ev(s):
        righe.append(f"COLLAUDO {s} t={t:.4f}")
    def siedi(da):
        ev("tasto C")
        stato.update({"terra": False, "coll": False, "mont": "AM_Siede"})
        passi = 1 if cattivo else 24
        stato["piedi"] = 8.0 if cattivo else 20.0          # nel caso buono i piedi si alzano mentre la capsula si sposta
        for k in range(passi):
            stato["p"][0] = da + (0.0 - da) * (k + 1) / passi; fot()
        stato["piedi"] = 8.0
        fot(120); stato["mont"] = "None"; stato["pen"] = "1" if cattivo else "0"; fot(60)
    def alzati():
        ev("tasto C"); stato["mont"] = "AM_Alza"; stato["pen"] = "0"
        stato["piedi"] = 8.0 if cattivo else 20.0
        for k in range(60):
            stato["p"][0] = 40.0 * (k + 1) / 60; fot()
        stato["piedi"] = 8.0
        stato.update({"mont": "None", "terra": True, "coll": True}); fot(60)
    seq = [("doppio", 200, False, "raggio"), ("bordo_fuori", 110, False, "raggio"), ("bordo_dentro", 95, True, "aggancio"),
           ("dentro_davanti", 50, True, "aggancio"), ("uscita_e_movimento", 50, True, "uscita"),
           ("ripetuto_durante", 50, True, "ripetuto_durante"), ("ripetuto_dopo", 50, True, "ripetuto_dopo")]
    for n, (nome, dist, parte, prova) in enumerate(seq):
        stato["p"][0] = float(dist); stato["scivola"] = 0.0; ev(f"punto {n}"); fot(50)
        if prova == "raggio":
            if cattivo and nome == "bordo_fuori":
                siedi(dist); alzati()
            else:
                ev("tasto C"); fot(120)
        elif prova == "aggancio":
            siedi(dist); alzati()
        elif prova == "uscita":
            siedi(dist); ev("tasto W")
            if cattivo:
                stato["p"][0] += 6.0
            fot(60); alzati(); ev("tasto W")
            for _ in range(40):
                stato["p"][0] += 3.0; fot()
        else:
            siedi(dist)
            for k in range(10):
                ev("tasto C")
                if cattivo:
                    stato["mont"] = "AM_Alza" if k % 2 == 0 else "AM_Siede"; stato["p"][0] += 4.0
                elif prova == "ripetuto_dopo" and k == 0:
                    stato["mont"] = "AM_Alza"
                fot(8)
            if prova == "ripetuto_dopo" and not cattivo:
                stato["piedi"] = 20.0
                for k in range(60):
                    stato["p"][0] = 40.0 * (k + 1) / 60; fot()
                stato["piedi"] = 8.0
                stato.update({"mont": "None", "terra": True, "coll": True})
            else:
                stato["mont"] = "None"
            fot(120)
    piano = {"tasto": "C", "raggio_cm": 100, "aggancio": {"capsula": [0.0, 0.0], "yaw": 180.0, "punto": [0.0, 0.0, 45.0]},
             "oggetto": {"collisione": True}, "criteri": {},
             "sequenza": [{"nome": n, "distanza": d, "deve_partire": p, "prova": pr} for n, d, p, pr in seq]}
    return righe, piano


def prova():
    esiti = {}
    for nome, cattivo in (("buono", False), ("cattivo", True)):
        righe, piano = _log_finto(cattivo)
        f = tempfile.NamedTemporaryFile("w", suffix=".log", delete=False, encoding="utf-8"); f.write("\n".join(righe)); f.close()
        fot, eventi, inizio = leggi_log(f.name); os.unlink(f.name)
        e = analizza(fot, eventi, inizio, piano, {})
        esiti[nome] = {k: v["passa"] for k, v in e["criteri"].items()}
    ok = all(esiti["buono"].values()) and not any(esiti["cattivo"].values())
    print(json.dumps(esiti, indent=1))
    print("PROVA DEL COLLAUDO:", "PASSA (il buono passa su tutti i criteri, il cattivo e' bocciato su tutti)" if ok else "NON PASSA")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--prova":
        sys.exit(prova())
    if len(sys.argv) >= 4 and sys.argv[2] == "--analizza":
        cfg = json.load(open(sys.argv[1], encoding="utf-8"))
        piano = json.load(open(os.path.splitext(sys.argv[1])[0] + "_piano.json", encoding="utf-8"))
        piano["sequenza"] = sequenza(piano)
        sys.exit(concludi(sys.argv[1], sys.argv[3], piano, cfg, os.path.dirname(os.path.abspath(sys.argv[3]))))
    if len(sys.argv) == 2:
        sys.exit(esegui(sys.argv[1]))
    print(__doc__)
    sys.exit(1)
