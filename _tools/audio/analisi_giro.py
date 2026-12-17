# Analisi di un giro di gioco registrato: si incrocia il WAV dell'uscita (StartRecordingOutput) con le righe
# "AUDIO ..." del log del gioco. Per ogni evento: loudness momentanea (400 ms) prima e dopo, quanto sale.
# Un evento che non fa salire il livello e' un suono che forse non e' partito, o e' coperto dal resto del mix.
# Due misure: rapida (max 1,5 s dopo contro max 1 s prima, per i colpi) e lenta (max 8 s dopo contro la mediana
# dei 5,5 s prima, per suoni che crescono piano come il tuono, che arriva al massimo 3-6 s dopo l'evento).
# Uso:
#   python analisi_giro.py giro.wav Faro_2.log [--inizio "registrazione uscita avviata"] [--json esito.json]
# Serve ffmpeg nel PATH. Le misure sono EBU R128 (LUFS) come in audio_standard.py.
import json, re, statistics, subprocess, sys
from datetime import datetime


def momentanea(wav):
    """Serie (t, M) ogni 100 ms, e il riassunto (integrati, picco vero)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "verbose", "-i", wav, "-af",
                        "ebur128=peak=true:framelog=verbose", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace").stderr
    serie = [(float(t), float(m)) for t, m in re.findall(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)", r)]
    riass = r[r.rfind("Summary:"):]
    i = re.search(r"I:\s*(-?[\d.]+)", riass)
    p = re.search(r"Peak:\s*(-?[\d.]+|-inf)", riass)
    return serie, {"lufs_integrati": float(i.group(1)) if i else None,
                   "picco_vero_dbtp": float(p.group(1)) if p and p.group(1) != "-inf" else None}


def eventi(log, inizio):
    ev, t0 = [], None
    for riga in open(log, encoding="utf-8", errors="replace"):
        m = re.match(r"\[(\d{4}\.\d\d\.\d\d-\d\d\.\d\d\.\d\d:\d{3})\].*AUDIO (.*)$", riga.rstrip())
        if not m:
            continue
        t = datetime.strptime(m.group(1), "%Y.%m.%d-%H.%M.%S:%f").timestamp()
        if inizio in m.group(2):
            t0 = t
        ev.append((t, m.group(2)))
    if t0 is None:
        sys.exit(f"nel log manca la riga di inizio registrazione ('{inizio}')")
    return [(round(t - t0, 2), testo) for t, testo in ev if t >= t0]


def voci(log):
    """Le fotografie di au.DumpActiveSounds nel log: quante istanze di ogni suono erano vive. Un suono continuo
    che sale a 2 e' un doppione; un colpo che resta in ogni fotografia e' rimasto acceso."""
    import collections
    foto, cur = [], None
    for riga in open(log, encoding="utf-8", errors="replace"):
        m = re.search(r"-(\d\d\.\d\d\.\d\d):\d+\].*Active Sound Count: (\d+)", riga)
        if m:
            cur = [m.group(1), int(m.group(2)), collections.Counter()]
            foto.append(cur)
            continue
        m = re.search(r"LogAudio: Display: (\S+) \(.*AudioComponent", riga)
        if cur and m:
            cur[2][m.group(1)] += 1
    massimo, presenze = collections.Counter(), collections.Counter()
    for _, _, c in foto:
        for k, v in c.items():
            massimo[k] = max(massimo[k], v)
            presenze[k] += 1
    return {"fotografie": len(foto), "voci_min": min((f[1] for f in foto), default=0),
            "voci_max": max((f[1] for f in foto), default=0),
            "per_suono": {k: {"max_istanze": massimo[k], "presente_in": presenze[k]} for k in sorted(massimo)}}


def finestra(serie, a, b):
    v = [m for t, m in serie if a <= t < b]
    return max(v) if v else None


if __name__ == "__main__":
    wav, log = sys.argv[1], sys.argv[2]
    inizio = sys.argv[sys.argv.index("--inizio") + 1] if "--inizio" in sys.argv else "registrazione uscita avviata"
    serie, riass = momentanea(wav)
    durata = serie[-1][0] if serie else 0
    righe = []
    for t, testo in eventi(log, inizio):
        if t > durata:
            righe.append({"t": t, "evento": testo, "nota": "dopo la fine della registrazione"})
            continue
        prima, dopo = finestra(serie, t - 1.0, t), finestra(serie, t + 0.1, t + 1.6)
        sale = round(dopo - prima, 1) if prima is not None and dopo is not None else None
        base = [m for x, m in serie if t - 6.0 <= x < t - 0.5]
        lento = finestra(serie, t, t + 8.0)
        sale_lento = round(lento - statistics.median(base), 1) if base and lento is not None else None
        righe.append({"t": t, "evento": testo, "M_prima": prima, "M_dopo": dopo, "sale_db": sale,
                      "sale_lento_db": sale_lento})
    for r in righe:
        if "nota" in r:
            print(f"{r['t']:7.2f}  {r['evento'][:60]:<60}  {r['nota']}")
        else:
            f = lambda v, fmt: "   ---" if v is None else format(v, fmt)
            print(f"{r['t']:7.2f}  {r['evento'][:60]:<60}  M {f(r['M_prima'], '6.1f')} -> {f(r['M_dopo'], '6.1f')}  ({f(r['sale_db'], '+.1f')} dB, lento {f(r['sale_lento_db'], '+.1f')})")
    v = voci(log)
    print(f"\nvoci attive: {v['voci_min']}-{v['voci_max']} su {v['fotografie']} fotografie")
    for k, x in v["per_suono"].items():
        print(f"  {k:<24} max {x['max_istanze']} istanze, presente in {x['presente_in']}/{v['fotografie']}")
    print(f"durata {durata:.1f} s, integrati {riass['lufs_integrati']} LUFS, picco vero {riass['picco_vero_dbtp']} dBTP")
    if "--json" in sys.argv:
        json.dump({"riassunto": riass, "durata_s": durata, "eventi": righe, "voci": v},
                  open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
