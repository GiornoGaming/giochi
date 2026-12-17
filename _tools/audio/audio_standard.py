"""
Audio di gioco: porta i file sorgente allo standard comune e misura i livelli (anche dell'uscita registrata).

Standard (scelto il 2026-12-14, prova audio di Faro; spiegato in _docs/PIPELINE.md, "Audio"):
  - WAV PCM 48 kHz, 24 bit. 48 kHz e' la frequenza del mixer di Unreal: niente ricampionamento in gioco.
  - Mono per tutto cio' che sta in un punto dello spazio (oggetti, passi, emettitori alle finestre): la
    spazializzazione di Unreal lavora su sorgenti mono. Stereo solo per i letti d'ambiente e la musica.
  - Loudness uniforme per tipo, misurata in LUFS (EBU R128, la stessa scala dei master video):
        loop (ambienti, musica)  -23 LUFS integrati
        colpo (effetto singolo)  -16 LUFS di loudness momentanea massima (finestra 400 ms): un colpo corto
                                 non ha una loudness integrata (sotto i 400 ms la misura non esiste), il
                                 massimo momentaneo si', ed e' quello che l'orecchio sente come "forza"
    Picco vero massimo -1 dBTP. I file escono "linearizzati": il mix si fa nel motore (classi, submix),
    come in comp si linearizzano le lastre e il grade si fa dopo.
  - Loop chiusi con dissolvenza incrociata coda->testa (default 2 s): nessuno scatto alla ripetizione.
  - Colpi: silenzio iniziale tolto (soglia -50 dBFS), dissolvenza d'uscita di 10 ms.

Uso:
  python audio_standard.py standardizza manifesto.json      # crea i file e scrive manifesto_esito.json
  python audio_standard.py misura file.wav [--serie 1.0]     # LUFS integrati, picco vero, picco campione,
                                                              # e (con --serie) loudness a finestre di N s
Il manifesto e' una lista di voci:
  {"sorgente": "percorso", "nome": "amb_vento_loop", "tipo": "loop"|"colpo", "canali": 1|2,
   "inizio": 0.0, "fine": null, "dissolvenza": 2.0, "cartella": "percorso di uscita", "gruppo": "passi"}
"gruppo" (facoltativo) lega le varianti dello stesso suono: i colpi molto impulsivi toccano il tetto di picco
prima dell'obiettivo e restano piu' bassi; dentro un gruppo tutti scendono al livello del piu' basso, cosi' le
varianti sono uniformi tra loro (la differenza la decide poi la variazione casuale nel motore).
Serve ffmpeg nel PATH e numpy.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

SR = 48000
OBIETTIVO = {"loop": -23.0, "colpo": -16.0}
MISURA = {"loop": "lufs_integrati", "colpo": "momentanea_max"}
PICCO_MAX = -1.0


def leggi(percorso, canali, inizio=0.0, fine=None):
    cmd = ["ffmpeg", "-v", "error", "-i", percorso, "-ss", str(inizio)]
    if fine:
        cmd += ["-to", str(fine)]
    cmd += ["-ac", str(canali), "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, canali).copy()


def scrivi(percorso, x):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "-",
           "-c:a", "pcm_s24le", percorso]
    subprocess.run(cmd, input=x.astype(np.float32).tobytes(), check=True)


def misura_file(percorso, serie=None):
    """EBU R128 con ffmpeg: integrati, LRA, picco vero; picco campione con astats."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "verbose", "-i", percorso, "-af",
                        "ebur128=peak=true+sample:framelog=verbose", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace").stderr
    riass = r[r.rfind("Summary:"):]
    def num(chiave):
        m = re.search(chiave + r"\s*:\s*(-?[\d.]+|-inf)", riass)
        return float(m.group(1)) if m and m.group(1) != "-inf" else None
    esito = {"file": percorso, "lufs_integrati": num(r"I"), "lra": num(r"LRA"),
             "picco_vero_dbtp": num(r"Peak"), }
    m = re.findall(r"Sample peak:\s*\n\s*Peak:\s*(-?[\d.]+|-inf)", riass)
    esito["picco_campione_dbfs"] = float(m[0]) if m and m[0] != "-inf" else None
    mom = [float(v) for v in re.findall(r"\bM:\s*(-?[\d.]+)", r)]
    esito["momentanea_max"] = max(mom) if mom else None
    if serie:
        # loudness a breve termine (3 s) campionata ogni "serie" secondi
        punti = re.findall(r"t:\s*([\d.]+).*?S:\s*(-?[\d.]+|-inf)", r)
        passo, ultimo, s = float(serie), -1e9, []
        for t, v in punti:
            t = float(t)
            if t - ultimo >= passo:
                s.append([round(t, 1), None if v == "-inf" else float(v)])
                ultimo = t
        esito["breve_termine"] = s
    return esito


def chiudi_loop(x, dissolvenza):
    n = int(dissolvenza * SR)
    if n <= 0 or len(x) < 3 * n:
        return x
    t = np.linspace(0, np.pi / 2, n)[:, None]
    testa, coda = x[:n], x[-n:]
    corpo = x[n:-n].copy()
    # la coda sfuma dentro la testa (potenza costante): l'ultimo campione e' seguito dal primo senza salto
    unione = coda * np.cos(t) + testa * np.sin(t)
    return np.concatenate([corpo, unione])


def taglia_silenzio(x, soglia_db=-50.0):
    liv = np.abs(x).max(axis=1)
    sopra = np.where(liv > 10 ** (soglia_db / 20))[0]
    if len(sopra) == 0:
        return x
    a = max(0, sopra[0] - int(0.005 * SR))
    b = min(len(x), sopra[-1] + int(0.05 * SR))
    return x[a:b]


def standardizza(voce):
    x = leggi(voce["sorgente"], voce["canali"], voce.get("inizio", 0.0), voce.get("fine"))
    if voce["tipo"] == "loop":
        x = chiudi_loop(x, voce.get("dissolvenza", 2.0))
    else:
        x = taglia_silenzio(x)
        f = min(len(x), int(0.01 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    dest = os.path.join(voce["cartella"], voce["nome"] + ".wav")
    tmp = dest + ".tmp.wav"
    # i sorgenti in virgola mobile possono superare 0 dBFS: si abbassano prima di scrivere la prova,
    # altrimenti il file di misura e' tagliato e il picco vero letto e' falso
    pre = 0.5 / max(1e-9, float(np.abs(x).max()))
    x = x * pre
    # la misura momentanea vuole almeno 400 ms: i colpi corti si misurano con 0.5 s di silenzio dopo
    scrivi(tmp, np.concatenate([x, np.zeros((SR // 2, x.shape[1]), np.float32)]) if voce["tipo"] == "colpo" else x)
    m = misura_file(tmp)
    guadagno = OBIETTIVO[voce["tipo"]] - m[MISURA[voce["tipo"]]]
    # il picco vero non deve superare -1 dBTP: se servirebbe di piu' si accetta un file piu' basso e si segnala
    if m["picco_vero_dbtp"] is not None and m["picco_vero_dbtp"] + guadagno > PICCO_MAX:
        guadagno = PICCO_MAX - m["picco_vero_dbtp"]
    x = x * 10 ** (guadagno / 20)
    scrivi(dest, x)
    os.remove(tmp)
    finale = misura_file(dest)
    finale.update({"nome": voce["nome"], "tipo": voce["tipo"], "canali": voce["canali"],
                   "durata_s": round(len(x) / SR, 2), "guadagno_db": round(guadagno, 2),
                   "sotto_obiettivo": round(OBIETTIVO[voce["tipo"]] - finale[MISURA[voce["tipo"]]], 1)})
    if voce["tipo"] == "colpo":  # misura finale anch'essa con la coda di silenzio
        scrivi(tmp, np.concatenate([x, np.zeros((SR // 2, x.shape[1]), np.float32)]))
        finale["momentanea_max"] = misura_file(tmp)["momentanea_max"]
        finale["sotto_obiettivo"] = round(OBIETTIVO["colpo"] - finale["momentanea_max"], 1)
        os.remove(tmp)
    return finale


if __name__ == "__main__":
    if sys.argv[1] == "standardizza":
        voci = json.load(open(sys.argv[2], encoding="utf-8"))
        esiti = []
        for v in voci:
            try:
                esiti.append(standardizza(v))
                e = esiti[-1]
                lv = e["momentanea_max"] if e["tipo"] == "colpo" else e["lufs_integrati"]
                print(f"{e['nome']:<34} {e['durata_s']:>6.1f} s  {lv:>6.1f} LUFS {'M max' if e['tipo'] == 'colpo' else 'I    '}  "
                      f"{e['picco_vero_dbtp']:>5.1f} dBTP  sotto obiettivo {e['sotto_obiettivo']:>4.1f} dB")
            except Exception as ex:
                esiti.append({"nome": v["nome"], "errore": str(ex)})
                print("ERRORE", v["nome"], ex)
        gruppi = {}
        for v, e in zip(voci, esiti):
            if v.get("gruppo") and "errore" not in e:
                gruppi.setdefault(v["gruppo"], []).append((v, e))
        for g, membri in gruppi.items():
            chiave = MISURA[membri[0][0]["tipo"]]
            basso = min(e[chiave] for _, e in membri)
            for v, e in membri:
                d = basso - e[chiave]
                if d < -0.05:
                    dest = os.path.join(v["cartella"], v["nome"] + ".wav")
                    scrivi(dest, leggi(dest, v["canali"]) * 10 ** (d / 20))
                    e[chiave] = round(e[chiave] + d, 1)
                    e["picco_vero_dbtp"] = round(e["picco_vero_dbtp"] + d, 1)
                    e["guadagno_db"] = round(e["guadagno_db"] + d, 2)
                    e["sotto_obiettivo"] = round(OBIETTIVO[v["tipo"]] - e[chiave], 1)
                e["gruppo"] = g
            print(f"gruppo {g}: {len(membri)} varianti portate a {basso:.1f} LUFS ({chiave})")
        json.dump(esiti, open(sys.argv[2].replace(".json", "_esito.json"), "w", encoding="utf-8"), indent=1)
    elif sys.argv[1] == "misura":
        serie = sys.argv[sys.argv.index("--serie") + 1] if "--serie" in sys.argv else None
        print(json.dumps(misura_file(sys.argv[2], serie), indent=1))
