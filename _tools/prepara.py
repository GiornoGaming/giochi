"""
Prepara un gioco appena scaricato da GitHub: dice cosa prendere su Fab e rifa' da solo le nostre modifiche.

    PREPARA.bat (nella cartella del gioco)      oppure      _tools\\prepara.ps1 -Gioco <cartella>

Legge <gioco>/00_design/da_scaricare.json. Si puo' lanciare quante volte si vuole: fa solo cio' che manca.
  1. copia nel progetto i contenuti di Epic che sono gia' dentro Unreal (manichino, comandi di base);
  2. guarda quali pacchetti Fab mancano e apre una pagina con anteprima, nome e link di ognuno;
  3. con i pacchetti al loro posto esegue le ricette (_tools/ricette/esegui.py) e controlla che non manchi niente.
Opzioni: --stato (guarda e basta), --rifai (riesegue tutte le ricette), --niente-pagina, --visibile-fine (editor aperto).
Solo Python standard; le ricette che ne hanno bisogno usano numpy e Pillow, presi in Saved/prepara se non ci sono.
Prova: python _tools/prepara.py --prova
"""
import argparse
import filecmp
import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
ELENCO = os.path.join("00_design", "da_scaricare.json")


def su_disco(content, asset):
    base = os.path.join(content, *asset[len("/Game/"):].split("/"))
    return next((base + e for e in (".uasset", ".umap") if os.path.isfile(base + e)), None)


def leggi(gioco):
    d = json.load(open(os.path.join(gioco, ELENCO), encoding="utf-8"))
    progetto = os.path.join(gioco, *d["progetto"].split("/"))
    return d, progetto, os.path.join(os.path.dirname(progetto), "Content")


def puntatori_lfs(content):
    """File ancora da scaricare: git-lfs mancante lascia un testo di 130 byte al posto dell'asset."""
    n = 0
    for r, _, nomi in os.walk(content):
        for nome in nomi:
            p = os.path.join(r, nome)
            if nome.endswith((".uasset", ".umap")) and os.path.getsize(p) < 200:
                with open(p, "rb") as f:
                    n += f.read(20).startswith(b"version https://git")
    return n


def dal_motore(d, content, motore):
    """Contenuti di Epic installati con Unreal: si copiano solo i file che mancano."""
    copiati, assenti = 0, []
    for v in d.get("dal_motore", []):
        da = os.path.join(motore, *v["da"].split("/"))
        if not os.path.isdir(da):
            assenti.append(v["da"])
            continue
        for r, _, nomi in os.walk(da):
            for nome in nomi:
                dest = os.path.join(content, *v["a"].split("/"), os.path.relpath(os.path.join(r, nome), da))
                if not os.path.exists(dest):
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    shutil.copy2(os.path.join(r, nome), dest)
                    copiati += 1
    return copiati, assenti


def di_epic_cambiati(d, content, motore):
    """File di Epic che nel progetto sono diversi dall'originale: chi scarica non riceve quelle modifiche."""
    cambiati = []
    for v in d.get("dal_motore", []):
        da = os.path.join(motore, *v["da"].split("/"))
        for r, _, nomi in os.walk(da):
            for nome in nomi:
                rel = os.path.relpath(os.path.join(r, nome), da)
                qui = os.path.join(content, *v["a"].split("/"), rel)
                if os.path.exists(qui) and not filecmp.cmp(qui, os.path.join(r, nome), shallow=False):
                    cambiati.append("/".join([v["a"], *rel.split(os.sep)]))
    return sorted(cambiati)


def stato_pacchetto(p, content):
    """'ok', 'manca', oppure 'altra' se la cartella c'e' ma non e' la qualita' che serve."""
    if all(su_disco(content, a) for a in p["controlla"]):
        return "ok"
    return "altra" if p.get("cartella") and os.path.isdir(os.path.join(content, *p["cartella"].split("/"))) else "manca"


def da_altri_progetti(p, content):
    """I pacchetti che Fab da' come progetto intero: la cartella si copia dal progetto creato dal Launcher."""
    doc = [os.path.join(os.path.expanduser("~"), x, "Unreal Projects") for x in ("Documents", os.path.join("OneDrive", "Documents"))]
    for base in doc + os.environ.get("GG_PROGETTI", "").split(os.pathsep):
        for trovata in glob.glob(os.path.join(base, "*", "Content", *p["cartella"].split("/"))) if base else []:
            if all(su_disco(os.path.dirname(trovata), a) for a in p["controlla"]):
                shutil.copytree(trovata, os.path.join(content, *p["cartella"].split("/")), dirs_exist_ok=True)
                return True
    return False


def da_fare(d, content, stati, rifai=False):
    """(ricette eseguibili adesso, ricette che aspettano un pacchetto)."""
    ora, dopo = [], []
    for r in d.get("ricette", []):
        if not rifai and all(su_disco(content, a) for a in r["crea"]):
            continue
        (ora if all(stati[x] == "ok" for x in r.get("serve", [])) else dopo).append(r)
    return ora, dopo


def editor_aperto(progetto):
    c = ("Get-CimInstance Win32_Process -Filter \"Name like 'UnrealEditor%'\" | ForEach-Object { $_.CommandLine }")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", c], capture_output=True, text=True, errors="replace").stdout
    n = os.path.normpath(progetto).lower()
    return any(n in riga.lower().replace("/", "\\") for riga in r.splitlines())


def pacchetti_python(cartella):
    """numpy e Pillow per le ricette: quelli di questo Python, altrimenti scaricati in Saved/prepara (non in Windows)."""
    prova = [sys.executable, "-c", "import numpy, PIL"]
    amb = dict(os.environ)
    if subprocess.run(prova, capture_output=True, env=amb).returncode == 0:
        return amb
    amb["PYTHONPATH"] = cartella
    if subprocess.run(prova, capture_output=True, env=amb).returncode != 0:
        print("Scarico due librerie Python (numpy, Pillow) nella cartella del progetto...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                        "--only-binary", ":all:", "--target", cartella, "numpy", "pillow"], check=True)
    return amb


def percorso_ricetta(gioco, script):
    """'comune/x.py' sta in _tools/ricette, il resto nel gioco."""
    return os.path.join(QUI, "ricette", script[7:]) if script.startswith("comune/") else os.path.join(gioco, *script.split("/"))


def esegui(gioco, progetto, motore, ricette, mappa, chiudi):
    lavoro = os.path.join(os.path.dirname(progetto), "Saved", "prepara")
    os.makedirs(lavoro, exist_ok=True)
    amb = pacchetti_python(os.path.join(lavoro, "python"))
    esito, voce = os.path.join(lavoro, "esito.json"), os.path.join(lavoro, "lavoro.json")
    if os.path.exists(esito):
        os.remove(esito)
    voci = [{"nome": r["nome"], "script": percorso_ricetta(gioco, r["script"]), "funzione": r["funzione"]} for r in ricette]
    with open(voce, "w", encoding="utf-8") as f:
        json.dump({"gioco": gioco.replace("\\", "/"), "esito": esito, "chiudi": chiudi, "mappa": mappa, "ricette": voci}, f, indent=1)
    amb.update(GG_RICETTE=voce, GG_PYTHON=sys.executable, GG_TOOLS=QUI)
    subprocess.run([os.path.join(motore, "Engine", "Binaries", "Win64", "UnrealEditor.exe"), progetto, "/Engine/Maps/Entry",
                    "-ExecutePythonScript=" + os.path.join(QUI, "ricette", "esegui.py"),
                    "-abslog=" + os.path.join(lavoro, "unreal.log")], env=amb)
    if not os.path.exists(esito):
        return {"finito": False, "ricette": [], "mancanti": None}
    return json.load(open(esito, encoding="utf-8"))


def pagina(d, stati, avvisi, dove):
    ordine = sorted(d["pacchetti"], key=lambda p: stati[p["nome"]] == "ok")
    mancano = sum(s != "ok" for s in stati.values())
    e = html.escape
    carte = []
    for p in ordine:
        s = stati[p["nome"]]
        frase = {"ok": "C'è già", "manca": "Da scaricare", "altra": "C'è, ma in un'altra qualità"}[s]
        scelta = f"<p class=scelta>{e(p['scelta'])}</p>" if p.get("scelta") else ""
        bottone = "" if s == "ok" else (f"<a href='{e(p['link'])}' target=_blank rel=noreferrer>Apri su Fab</a>"
                                        f"<button data-n='{e(p['nome'])}'>Copia il nome</button>")
        carte.append(f"<article class={s}><img src='{e(p['anteprima'])}' alt='' loading=lazy referrerpolicy=no-referrer><div>"
                     f"<small>{frase}</small><h2>{e(p['nome'])}</h2><p>di {e(p['autore'])}. Serve per {e(p['serve_per'])}.</p>"
                     f"{scelta}<div class=azioni>{bottone}</div></div></article>")
    if mancano:
        titolo = f"{'Manca' if mancano == 1 else 'Mancano'} {mancano} {'pacchetto' if mancano == 1 else 'pacchetti'} di Fab"
        testo = ("Sono tutti gratuiti, ma la licenza non ci permette di metterli su GitHub: ognuno li prende con il suo account Epic. "
                 "Apri il progetto in Unreal, poi <b>Window &gt; Fab</b>, cerca il nome e premi <b>Add to Project</b>. "
                 "Quando hai finito chiudi Unreal e rilancia <b>PREPARA.bat</b>: le nostre modifiche le rifà lui.")
    else:
        titolo, testo = "Tutto pronto", "I pacchetti ci sono e le nostre modifiche sono applicate. Apri il progetto e gioca."
    if avvisi:
        titolo = titolo if mancano else "Ci siamo quasi"
        testo += "<br><br>" + "<br>".join(e(a) for a in avvisi)
    with open(dove, "w", encoding="utf-8") as f:
        f.write(f"""<!doctype html><html lang=it><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>{e(d['gioco'])}: cosa scaricare</title><style>
body{{margin:0;background:#141210;color:#f3eee8;font:17px/1.5 system-ui,sans-serif}}main{{max-width:980px;margin:auto;padding:40px 20px 80px}}
h1{{font-size:34px;margin:0 0 10px}}header p{{max-width:70ch;color:#cfc6bb;margin:0 0 30px}}
article{{display:grid;grid-template-columns:240px 1fr;gap:22px;background:#201c18;border-radius:14px;overflow:hidden;margin-bottom:16px}}
article.ok{{opacity:.55}}img{{width:100%;height:100%;min-height:150px;object-fit:cover;background:#2b2621}}article>div{{padding:18px 18px 18px 0}}
h2{{font-size:20px;margin:2px 0 4px}}article p{{margin:0 0 8px;color:#cfc6bb}}small{{color:#ffa45c;font-weight:600}}.ok small{{color:#9bd08a}}
.scelta{{color:#f3eee8!important;font-weight:600}}.azioni{{display:flex;gap:10px;flex-wrap:wrap}}
a,button{{font:600 15px system-ui;padding:9px 16px;border-radius:9px;border:0;cursor:pointer;text-decoration:none;background:#c2500c;color:#fff}}
button{{background:#3a332c}}@media(max-width:640px){{article{{grid-template-columns:1fr}}article>div{{padding:0 18px 18px}}}}
</style><main><header><h1>{titolo}</h1><p>{testo}</p></header>{''.join(carte)}</main><script>
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{{navigator.clipboard.writeText(b.dataset.n);b.textContent='Copiato'}})
</script></html>""")


def principale(a):
    gioco = os.path.abspath(a.gioco)
    if not os.path.isfile(os.path.join(gioco, ELENCO)):
        print(f"Questo gioco non ha {ELENCO}: non c'e' niente da scaricare a parte.")
        return 0
    d, progetto, content = leggi(gioco)
    print(f"\n{d['gioco']}\n")
    if not (d["dal_motore"] or d["pacchetti"] or d["ricette"]):
        print("Questo gioco non ha niente da scaricare a parte.")
        return 0
    n = puntatori_lfs(content)
    if n:
        print(f"{n} file del gioco sono ancora da scaricare: installa Git LFS (https://git-lfs.com), poi in questa cartella:\n  git lfs pull")
        return 2
    if not a.stato:
        copiati, assenti = dal_motore(d, content, a.motore)
        print(f"Contenuti di base di Unreal: {'copiati ' + str(copiati) + ' file' if copiati else 'ci sono gia'}.")
        for x in assenti:
            print(f"  Non trovo {x} in Unreal: dal Launcher di Epic aggiungi 'Templates and Feature Packs' alla versione {d['unreal']}.")
        for p in d["pacchetti"]:
            if p.get("progetto_intero") and stato_pacchetto(p, content) != "ok" and da_altri_progetti(p, content):
                print(f"  {p['nome']}: trovato in un altro tuo progetto e copiato qui.")
    stati = {p["nome"]: stato_pacchetto(p, content) for p in d["pacchetti"]}
    for p in d["pacchetti"]:
        s = stati[p["nome"]]
        print(f"  [{'ok' if s == 'ok' else '--'}] {p['nome']}" + ("" if s != "altra" else f"  (qualita' diversa: {p.get('scelta', '')})"))
    ora, dopo = da_fare(d, content, stati, a.rifai)
    avvisi, mancano = [], [p for p in d["pacchetti"] if stati[p["nome"]] != "ok"]
    if not a.stato and (ora or (not mancano and not dopo)):
        if editor_aperto(progetto):
            print("\nIl progetto e' aperto in Unreal: chiudilo e rilancia PREPARA.bat.")
            return 3
        print("\nApro Unreal e " + ("applico le nostre modifiche: " + ", ".join(r["nome"] for r in ora) if ora else "controllo che non manchi niente") +
              ".\nLa prima volta possono volerci diversi minuti. Si chiude da solo: non toccarlo.")
        esito = esegui(gioco, progetto, a.motore, ora, "" if mancano else d.get("mappa", ""), not a.visibile_fine)
        for r in esito["ricette"]:
            print(f"  [{'ok' if r['ok'] else 'NO'}] {r['nome']}")
            if not r["ok"]:
                avvisi.append(f"La modifica '{r['nome']}' non è riuscita: {r['errore'].strip().splitlines()[-1]}")
        if not esito["finito"]:
            avvisi.append("Unreal si è chiuso prima di finire: rilancia PREPARA.bat. Il registro è in Saved/prepara/unreal.log.")
        for x in esito.get("mancanti") or []:
            avvisi.append(f"Alla scena manca ancora {x['asset']} (lo usa {x['usato_da']}).")
        avvisi += [f"La modifica '{r['nome']}' non ha creato tutti i suoi file."
                   for r in da_fare(d, content, stati)[0] if not any(r["nome"] in x for x in avvisi)]
    elif a.stato:
        avvisi += [f"Da applicare: {r['nome']}." for r in ora]
        avvisi += [f"{x} è di Epic ma qui è modificato: chi scarica riceve l'originale. Sposta la modifica in un file del gioco."
                   for x in di_epic_cambiati(d, content, a.motore)]
    dove = os.path.join(os.path.dirname(progetto), "Saved", "prepara")
    os.makedirs(dove, exist_ok=True)
    pagina(d, stati, avvisi, os.path.join(dove, "cosa_scaricare.html"))
    if mancano:
        print(f"\nMancano {len(mancano)} pacchetti di Fab, tutti gratuiti: li trovi nella pagina che si apre.")
    elif avvisi:
        print("\nNon e' ancora tutto a posto:\n  " + "\n  ".join(avvisi))
    else:
        print("\nTutto pronto. Per giocare: apri " + os.path.relpath(progetto, gioco) + " e premi Play.")
    if (mancano or avvisi) and not a.niente_pagina and hasattr(os, "startfile"):
        os.startfile(os.path.join(dove, "cosa_scaricare.html"))
    return 1 if mancano or avvisi else 0


def prova():
    with tempfile.TemporaryDirectory() as t:
        def file(*p):
            p = os.path.join(t, *p)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(b"x" * 300)
        c = os.path.join(t, "Content")
        file("motore", "T", "A.uasset"); file("Content", "Uno", "Alta", "T.uasset"); file("Content", "Due", "S.uasset")
        d = {"dal_motore": [{"da": "T", "a": "Base"}],
             "pacchetti": [{"nome": "uno", "cartella": "Uno", "controlla": ["/Game/Uno/Media/T"]},
                           {"nome": "due", "cartella": "Due", "controlla": ["/Game/Due/S"]},
                           {"nome": "tre", "cartella": "Tre", "controlla": ["/Game/Tre/S"]}],
             "ricette": [{"nome": "a", "serve": ["due"], "crea": ["/Game/Mio/A"]}, {"nome": "b", "serve": ["tre"], "crea": ["/Game/Mio/B"]},
                         {"nome": "c", "serve": ["due"], "crea": ["/Game/Due/S"]}]}
        assert dal_motore(d, c, os.path.join(t, "motore")) == (1, []) and dal_motore(d, c, os.path.join(t, "motore")) == (0, [])
        assert di_epic_cambiati(d, c, os.path.join(t, "motore")) == []
        with open(os.path.join(c, "Base", "A.uasset"), "ab") as f:
            f.write(b"nostro")
        assert di_epic_cambiati(d, c, os.path.join(t, "motore")) == ["Base/A.uasset"]
        s = {p["nome"]: stato_pacchetto(p, c) for p in d["pacchetti"]}
        assert s == {"uno": "altra", "due": "ok", "tre": "manca"}, s
        nomi = lambda x: [[r["nome"] for r in y] for y in x]
        assert nomi(da_fare(d, c, s)) == [["a"], ["b"]] and nomi(da_fare(d, c, s, True)) == [["a", "c"], ["b"]]
        file("altri", "P", "Content", "Tre", "S.uasset")
        os.environ["GG_PROGETTI"] = os.path.join(t, "altri")
        assert da_altri_progetti(d["pacchetti"][2], c) and stato_pacchetto(d["pacchetti"][2], c) == "ok"
        with open(os.path.join(c, "L.uasset"), "w") as f:
            f.write("version https://git-lfs.github.com/spec/v1\n")
        assert puntatori_lfs(c) == 1
    print("prova di prepara.py: tutto come atteso")


if __name__ == "__main__":
    x = argparse.ArgumentParser()
    x.add_argument("--gioco", default=".")
    x.add_argument("--motore", default="")
    for o in ("--stato", "--rifai", "--niente-pagina", "--visibile-fine", "--prova"):
        x.add_argument(o, action="store_true")
    a = x.parse_args()
    if a.prova:
        prova()
    else:
        sys.exit(principale(a))
