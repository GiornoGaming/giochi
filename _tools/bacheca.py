"""
Bacheca del gioco: una pagina statica con una scheda per asset (_docs/CONVENZIONI.md, "Bacheca del gioco").

    python _tools/bacheca.py <cartella del gioco>                      scrive <gioco>/bacheca/index.html e bacheca/img/
    python _tools/bacheca.py <cartella del gioco> --web                in piu' scrive le versioni web in <gioco>/web/
    python _tools/bacheca.py <cartella del gioco> --pubblica <uscita>  bacheca pubblica in <uscita>/ (per il sito)
    python _tools/bacheca.py --prova                                   prova interna (caso buono e cattivo), codice 0 se passa

Versioni web (_docs/PUBBLICAZIONE.md, 4 e 6): ogni immagine usata dalla bacheca, ridotta a 1200 px JPG, in
<gioco>/web/<stesso percorso>.jpg. Le scrive --web, che cancello.ps1 passa quando il cancello e' verde; stanno in
git normale, fuori da LFS (.gitattributes del gioco), cosi' il sito si costruisce senza scaricare i file LFS.
--pubblica legge le immagini SOLO da web/ (le sorgenti possono essere puntatori LFS) e lascia fuori i costi
(COSTI.csv mai pubblico) e i report di 08_test/report; le immagini senza versione web restano fuori e si elencano.
La prima schermata pubblica viene da <gioco>/00_design/vetrina.json (_tools/bacheca_vetrina.py); con --comune <percorso>
(relativo alla pagina, es. ../comune) usa logo e font che il sito mette in quella cartella.

Legge STATO.md (tabella "Asset"), 00_design/ASSET_LIST.md, 08_test/cancelli/<Asset>_<passaggio>.md e le immagini
nei posti fissi della convenzione. Le immagini si copiano ridotte (1200 px, JPG) se c'e' Pillow, altrimenti
come sono. La pagina e' pubblicabile: solo percorsi relativi, niente dati di macchina, niente script esterni.
Lo lancia _tools/cancello.ps1 alla fine di ogni cancello; un errore qui non cambia l'esito del cancello.
"""
import csv
import datetime
import glob
import html
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "controlli"))
from asset_list import leggi as leggi_asset_list  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bacheca_vetrina as vetrina  # noqa: E402

try:
    from PIL import Image
except ImportError:  # senza Pillow si copiano gli originali
    Image = None

LATO = 1200
MODO = "locale"          # locale | web | pubblica (lo imposta scrivi)
SENZA_WEB = []           # in modo pubblica: immagini senza versione web, lasciate fuori
# Crediti e soldi stanno solo in COSTI.csv (_docs/PUBBLICAZIONE.md, 6): --pubblica elenca le righe dei testi pubblici che li nominano
TESTI_PUBBLICI = ("DIARIO.md", "STATO.md", "00_design/DECISIONI.md", "00_design/GDD.md", "00_design/vetrina.json",
                  "01_concept/STYLE_BIBLE.md", "01_concept/PROMPT_LOG.md")
SPESA = re.compile(r"\d[\d.,]*\s*(crediti|credits|\$|usd|€|euro|dollari)(?![A-Za-z])|[\$€]\s*\d|\bspes[aoie]\b[^.|]*\d", re.I)


def spese_nei_testi(gioco):
    """[(file, riga, estratto)] delle righe dei testi pubblici che nominano crediti o soldi spesi."""
    trovate = []
    for rel in TESTI_PUBBLICI:
        p = os.path.join(gioco, rel)
        if not os.path.isfile(p):
            continue
        for n, riga in enumerate(open(p, encoding="utf-8"), 1):
            m = SPESA.search(riga)
            if m and "COSTI.csv" not in riga:  # la riga che ricorda la regola non e' una spesa
                trovate.append((rel, n, riga[max(0, m.start() - 30):m.end() + 10].strip()))
    return trovate
ULTIME = 8
IMMAGINI = (".png", ".jpg", ".jpeg", ".webp")
ESCLUSE = ("_analisi", "_giro", "_pose", "_confronto", "_bozza")

PASSI = ["concept", "tavola", "modellazione", "uv e texture", "rig", "animazione", "import", "in gioco"]
PASSI_SENZA_RIG = ["concept", "tavola", "modellazione", "uv e texture", "import", "in gioco"]
CHIAVI_PASSO = [  # (parola nel testo, passo): la prima che compare vince, dalla fine della catena
    ("gioco", "in gioco"), ("collaudo", "in gioco"), ("regia", "in gioco"), ("scena", "in gioco"),
    ("interazione", "in gioco"), ("import", "import"), ("motore", "import"), ("anima", "animazione"),
    ("rig", "rig"), ("uv", "uv e texture"), ("texture", "uv e texture"), ("modell", "modellazione"),
    ("blocco", "modellazione"), ("tavola", "tavola"), ("fascicolo", "tavola"), ("concept", "concept"),
]
STATI = [  # (parola, stato normalizzato, classe del colore)
    ("superat", "superato", "t-mute"), ("bocciat", "bocciato", "t-no"), ("provvisori", "provvisorio", "t-warn"), ("attesa", "attende l'utente", "t-acc"),
    ("approvat", "approvato", "t-ok"), ("passat", "approvato", "t-ok"), ("lavoro", "in corso", "t-mute"),
    ("corso", "in corso", "t-mute"),
]


# ---------------------------------------------------------------- lettura
def tabelle_md(testo):
    """Tutte le tabelle markdown del testo: lista di (titolo di sezione, [dict riga])."""
    risultato, titolo, intestazione, righe = [], "", None, []
    for riga in testo.splitlines() + [""]:
        s = riga.strip()
        if s.startswith("|"):
            celle = [c.strip() for c in s.strip("|").split("|")]
            if intestazione is None:
                intestazione = celle
            elif not all(set(c) <= set("-: ") for c in celle):
                righe.append(dict(zip(intestazione, celle)))
            continue
        if intestazione is not None:
            risultato.append((titolo, intestazione, righe))
            intestazione, righe = None, []
        if s.startswith("#"):
            titolo = s.lstrip("#").strip()
    return risultato


def codice(cella):
    """`SK_GuardianoP2` Guardiano P2.0 -> (SK_GuardianoP2, Guardiano P2.0); senza apici: (None, testo)."""
    m = re.match(r"`([A-Za-z0-9_]+)`\s*(.*)", cella)
    if m:
        return m.group(1), (m.group(2).strip(" —-") or m.group(1))
    if re.fullmatch(r"[A-Z][A-Za-z]*_[A-Za-z0-9_]+", cella):
        return cella, cella
    return None, cella


def leggi_stato(gioco):
    p = os.path.join(gioco, "STATO.md")
    if not os.path.isfile(p):
        return {}, [], ""
    testo = open(p, encoding="utf-8").read()
    m = re.search(r"Aggiornato:\s*(\S+)", testo)
    aggiornato = m.group(1) if m else ""
    testa, asset = {}, []
    for titolo, intestazione, righe in tabelle_md(testo):
        if titolo.lower().startswith("asset") and intestazione and intestazione[0].lower() == "asset":
            asset = righe
    for m in re.finditer(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*(.*?)\s*\|\s*$", testo, re.M):
        testa.setdefault(m.group(1), m.group(2))
    return testa, asset, aggiornato


def ultimo_esito(gioco, asset):
    """Esito piu' recente di 08_test/cancelli/<asset>_<passaggio>.md, o None."""
    migliori = []
    for f in glob.glob(os.path.join(gioco, "08_test", "cancelli", f"{asset}_*.md")):
        passo = os.path.basename(f)[len(asset) + 1:-3]
        if not re.fullmatch(r"[a-z_]+", passo):
            continue
        campi = {}
        for riga in open(f, encoding="utf-8"):
            m = re.match(r"\|\s*\*\*(.+?)\*\*\s*\|\s*(.*?)\s*\|\s*$", riga)
            if m:
                campi[m.group(1)] = m.group(2)
        campi["passaggio"] = passo
        migliori.append((campi.get("Data", ""), os.path.getmtime(f), campi))
    return max(migliori, key=lambda x: (x[0], x[1]))[2] if migliori else None


# ---------------------------------------------------------------- immagini
def nomi(cella, predefinito):
    voci = [v.strip(" `") for v in (cella or "").split(",") if v.strip(" `—-")]
    return voci or ([predefinito] if predefinito else [])


def cartella_da_codice(c):
    nome = re.sub(r"^[A-Z]+_", "", c or "")
    return re.sub(r"(?<!^)(?=[A-Z])", "_", nome).lower()


def escluso(p):
    parti = re.split(r"[\\/]", p)
    return any(x in parti for x in ESCLUSE)


def serie_e_iterazione(nome_file):
    base = os.path.splitext(os.path.basename(nome_file))[0]
    m = re.match(r"(.*)_(?:it|v)(\d{2,3})$", base)
    return (m.group(1), int(m.group(2))) if m else (base, 0)


def trova(gioco, *modello):
    """File e cartelle che rispondono al modello. In modo pubblica anche quelli che esistono solo in web/ (nel repository
    vanno solo le versioni leggere di molte immagini), al posto della sorgente: copia() ritrova la versione web."""
    trovati = glob.glob(os.path.join(gioco, *modello), recursive=True)
    if MODO == "pubblica":
        ci_sono = {os.path.splitext(f)[0] for f in trovati}
        web = os.path.join(gioco, "web")
        for f in glob.glob(os.path.join(web, *modello[:-1], re.sub(r"\.png$", ".jpg", modello[-1])), recursive=True):
            f = os.path.join(gioco, os.path.relpath(f, web))
            if os.path.splitext(f)[0] not in ci_sono:
                trovati.append(f)
    return trovati


def immagini_asset(gioco, cartelle, prefissi):
    concept, tavole, render, gioco_img = {}, {}, [], []
    for prefisso in prefissi:
        for f in trova(gioco, "01_concept", "**", f"{prefisso}_*"):
            if not f.lower().endswith(IMMAGINI) or escluso(f):
                continue
            serie, it = serie_e_iterazione(f)
            dest = tavole if re.search(r"(^|_)(tavola|fasc)(_|$)", serie) else concept
            dest.setdefault(serie, []).append((it, f))
    for c in cartelle:
        for d in trova(gioco, "07_progetti", "**", c):
            if escluso(d) or os.path.isfile(d):
                continue
            rel = os.path.relpath(d, gioco)
            render += trova(gioco, rel, "render", "*")
            render += [f for f in trova(gioco, rel, "*") if re.match(r"(foglio|confronto)_", os.path.basename(f))]
        gioco_img += trova(gioco, "08_test", "screenshot", c, "*") + trova(gioco, "08_test", "screenshot", f"{c}_*")
    esiste = lambda f: os.path.isfile(f) or (MODO == "pubblica" and os.path.isfile(web_di(f, gioco)))
    data = lambda f: os.path.getmtime(f) if os.path.isfile(f) else os.path.getmtime(web_di(f, gioco))
    ultime = lambda lista: sorted({f for f in lista if f.lower().endswith(IMMAGINI) and esiste(f)}, key=lambda f: (data(f), f))[-ULTIME:]
    ordina = lambda d: {k: [f for _, f in sorted(v)] for k, v in sorted(d.items())}
    return ordina(concept), ordina(tavole), ultime(render), ultime(gioco_img)


def web_di(sorgente, gioco):
    """Versione web di un'immagine: <gioco>/web/<percorso relativo senza estensione>.jpg."""
    return os.path.join(gioco, "web", os.path.splitext(os.path.relpath(sorgente, gioco))[0] + ".jpg")


def copia(sorgente, gioco, uscita):
    """Copia l'immagine in bacheca/img/ con un nome che ricalca il percorso relativo; restituisce il percorso web.
    In modo pubblica copia la versione web, o restituisce None se non c'e'."""
    rel = os.path.relpath(sorgente, gioco)
    if MODO == "pubblica":
        web = web_di(sorgente, gioco)
        if not os.path.isfile(web):
            SENZA_WEB.append(rel.replace("\\", "/"))
            return None
        nome = re.sub(r"[^A-Za-z0-9_.-]+", "_", os.path.splitext(rel)[0]) + ".jpg"
        dest = os.path.join(uscita, "img", nome)
        if not (os.path.isfile(dest) and os.path.getmtime(dest) >= os.path.getmtime(web)):
            shutil.copy2(web, dest)
        return "img/" + nome
    nome = re.sub(r"[^A-Za-z0-9_.-]+", "_", os.path.splitext(rel)[0]) + (".jpg" if Image else os.path.splitext(rel)[1].lower())
    dest = os.path.join(uscita, "img", nome)
    if not (os.path.isfile(dest) and os.path.getmtime(dest) >= os.path.getmtime(sorgente)):
        if Image:
            with Image.open(sorgente) as im:
                if im.mode in ("RGBA", "LA", "P"):
                    im = im.convert("RGBA")
                    fondo = Image.new("RGB", im.size, (255, 255, 255))
                    fondo.paste(im, mask=im.split()[-1])
                    im = fondo
                else:
                    im = im.convert("RGB")
                im.thumbnail((LATO, LATO))
                im.save(dest, quality=85, optimize=True)
        else:
            shutil.copy2(sorgente, dest)
    if MODO == "web":
        web = web_di(sorgente, gioco)
        if not (os.path.isfile(web) and os.path.getmtime(web) >= os.path.getmtime(dest)):
            os.makedirs(os.path.dirname(web), exist_ok=True)
            shutil.copy2(dest, web)
    return "img/" + nome


def foto_vetrina(d, gioco, uscita):
    """Immagine della prima schermata pubblica, con il suo ritaglio (es. la barra del titolo di una cattura)."""
    src = copia(os.path.join(gioco, *d["file"].split("/")), gioco, uscita)
    if not src or not d["ritaglio"] or not Image:
        return src
    with Image.open(os.path.join(uscita, *src.split("/"))) as im:
        s, a, dx, b = d["ritaglio"]
        if s + dx >= im.width or a + b >= im.height:
            vetrina.AVVISI.append(f"{d['file']}: ritaglio piu' grande dell'immagine")
            return src
        nuovo = "img/vetrina_" + os.path.basename(src)
        im.convert("RGB").crop((s, a, im.width - dx, im.height - b)).save(os.path.join(uscita, *nuovo.split("/")), quality=88)
    return nuovo


# ---------------------------------------------------------------- schede
def passo_da_testo(testo):
    t = (testo or "").lower()
    for parola, passo in CHIAVI_PASSO:
        if parola in t:
            return passo
    return None


def stato_da_testo(testo):
    t = (testo or "").lower()
    for parola, stato, classe in STATI:
        if parola in t:
            return stato, classe
    return ("da definire" if not t else "altro"), "t-mute"


def stop_per_livello(livello, categoria):
    l, c = (livello or "").lower(), (categoria or "").lower()
    if "serie" in l:
        return "in serie · 1 stop sul primo"
    if "principale" in l:
        return "principale · 3 stop" if "personaggio" in c else "principale · 2 stop"
    return "contorno · 1 stop"


def colonna(voce, *inizi):
    for k, v in (voce or {}).items():
        if any(k.lower().startswith(i) for i in inizi):
            return v
    return ""


def schede(gioco):
    testa, righe_stato, aggiornato = leggi_stato(gioco)
    lista_p = os.path.join(gioco, "00_design", "ASSET_LIST.md")
    lista = leggi_asset_list(lista_p) if os.path.isfile(lista_p) else {}
    lista = {k.strip("` "): v for k, v in lista.items()}
    ordine, dati = [], {}
    for r in righe_stato:
        c, nome = codice(list(r.values())[0])
        chiave = c or nome
        ordine.append(chiave)
        dati[chiave] = {"codice": c, "nome": nome, "stato_md": r}
    for c in lista:
        if c not in dati:
            ordine.append(c)
            dati[c] = {"codice": c, "nome": c, "stato_md": None}
    risultato = []
    for chiave in ordine:
        d = dati[chiave]
        voce = lista.get(d["codice"]) if d["codice"] else None
        r = d["stato_md"] or {}
        avvisi = []
        if d["stato_md"] is None:
            avvisi.append("in <code>ASSET_LIST.md</code> ma non nella tabella degli asset di <code>STATO.md</code>")
        elif not d["codice"]:
            avvisi.append("in <code>STATO.md</code> senza codice tra apici inversi: non si sa a quale riga di <code>ASSET_LIST.md</code> corrisponde")
        elif voce is None:
            avvisi.append(f"<code>{html.escape(d['codice'])}</code> è in <code>STATO.md</code> ma non in <code>ASSET_LIST.md</code>")
        liv_stato, liv_lista = colonna(r, "livello"), colonna(voce, "livello")
        if liv_stato and liv_lista and liv_stato.lower() != liv_lista.lower():
            avvisi.append(f"livello diverso: «{html.escape(liv_stato)}» in <code>STATO.md</code>, «{html.escape(liv_lista)}» in <code>ASSET_LIST.md</code>")
        categoria = colonna(voce, "categoria")
        livello = liv_stato or liv_lista
        passaggio_txt = colonna(r, "passaggio") or colonna(voce, "passaggio", "stato")
        stato_txt = colonna(r, "stato") if d["stato_md"] else ""
        cartelle = nomi(colonna(voce, "cartella"), cartella_da_codice(d["codice"]))
        prefissi = nomi(colonna(voce, "concept"), None) or cartelle
        concept, tavole, render, in_gioco = immagini_asset(gioco, cartelle, prefissi)
        if not colonna(voce, "cartella") and voce is not None:
            avvisi.append(f"manca la colonna <code>Cartella</code> in <code>ASSET_LIST.md</code>: immagini cercate come <code>{html.escape(cartelle[0])}</code>")
        risultato.append({
            "codice": d["codice"] or "", "nome": d["nome"], "categoria": categoria, "livello": livello,
            "stop": stop_per_livello(livello, categoria or (d["codice"] or "")[:3].replace("SK_", "personaggio")),
            "passaggio": passaggio_txt, "passo": passo_da_testo(passaggio_txt),
            "stato": stato_da_testo(stato_txt or colonna(voce, "ok")), "stato_txt": stato_txt,
            "ok": colonna(voce, "ok"), "esito": ultimo_esito(gioco, d["codice"]) if d["codice"] else None,
            "concept": concept, "tavole": tavole, "render": render, "gioco": in_gioco, "avvisi": avvisi, "prefissi": prefissi,
        })
    return testa, aggiornato, risultato


# ---------------------------------------------------------------- altre fonti
CATEGORIE = [("personaggio", "Personaggi"), ("ambiente", "Ambienti"), ("prop", "Prop"), ("interfaccia", "Interfaccia"),
             ("audio", "Audio"), ("effetti", "Effetti"), ("altro", "Altro")]
PREFISSI_CATEGORIA = {"SK": "personaggio", "SKEL": "personaggio", "SM": "prop", "L": "ambiente", "WBP": "interfaccia",
                      "FXS": "effetti", "Audio": "audio", "MS": "audio"}


def categoria_di(s):
    c = (s["categoria"] or "").lower()
    for chiave, _ in CATEGORIE:
        if c.startswith(chiave[:4]):
            return chiave
    return PREFISSI_CATEGORIA.get((s["codice"] or "").split("_")[0], "altro")


def pulisci(t):
    """Toglie i percorsi assoluti (regola: la bacheca si pubblica senza dati di macchina)."""
    return re.sub(r"\b[A-Za-z]:[\\/][^\s`|)\"'<>]*", "[percorso locale]", "" if t is None else str(t))


def e(t):
    return html.escape(pulisci(t))


def codice_md(t):
    s = e(t)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)


def md_html(testo, salta_titolo=True):
    """Markdown essenziale: titoli, paragrafi, elenchi, tabelle, blocchi di codice. I link restano testo."""
    out, para, lista, tabella, codice_blocco = [], [], None, [], None

    def chiudi():
        nonlocal para, lista, tabella
        if para:
            out.append(f"<p>{codice_md(' '.join(para))}</p>")
            para = []
        if lista:
            out.append(f"<{lista[0]}>" + "".join(f"<li>{codice_md(x)}</li>" for x in lista[1]) + f"</{lista[0]}>")
            lista = None
        if tabella:
            testa, *corpo = tabella
            out.append('<div class="tab"><table><thead><tr>' + "".join(f"<th>{codice_md(c)}</th>" for c in testa)
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{codice_md(c)}</td>" for c in r) + "</tr>" for r in corpo)
                       + "</tbody></table></div>")
            tabella = []

    primo = True
    for riga in testo.splitlines():
        s = riga.rstrip()
        if codice_blocco is not None:
            if s.strip().startswith("```"):
                out.append(f"<pre>{e(chr(10).join(codice_blocco))}</pre>")
                codice_blocco = None
            else:
                codice_blocco.append(s)
            continue
        if s.strip().startswith("```"):
            chiudi()
            codice_blocco = []
            continue
        if s.startswith("|"):
            if para or lista:
                chiudi()
            celle = [c.strip() for c in s.strip().strip("|").split("|")]
            if not all(set(c) <= set("-: ") for c in celle):
                tabella.append(celle)
            continue
        if tabella:
            chiudi()
        m = re.match(r"(#{1,4})\s+(.*)", s)
        if m:
            chiudi()
            if primo and salta_titolo and len(m.group(1)) == 1:
                primo = False
                continue
            livello = min(len(m.group(1)) + 1, 4)
            out.append(f"<h{livello}>{codice_md(m.group(2))}</h{livello}>")
            primo = False
            continue
        m = re.match(r"\s*([-*]|\d+\.)\s+(.*)", s)
        if m:
            tipo = "ol" if m.group(1)[0].isdigit() else "ul"
            if para:
                chiudi()
            if lista and lista[0] != tipo:
                chiudi()
            lista = lista or (tipo, [])
            lista[1].append(m.group(2))
            continue
        if not s.strip():
            chiudi()
            continue
        if lista and riga.startswith("  "):
            lista[1][-1] += " " + s.strip()
            continue
        para.append(s.strip())
        primo = False
    chiudi()
    return "".join(out)


def sezione_md(testo, titolo):
    m = re.search(rf"^##\s+{re.escape(titolo)}\s*$(.*?)(?=^##\s|\Z)", testo, re.M | re.S)
    return m.group(1).strip() if m else ""


def leggi_documenti(gioco):
    documenti = []
    for chiave, titolo, percorso in (("gdd", "Design (GDD)", "00_design/GDD.md"), ("stile", "Style bible", "01_concept/STYLE_BIBLE.md"),
                                     ("decisioni", "Decisioni", "00_design/DECISIONI.md"),
                                     ("diario", "Diario", "DIARIO.md")):
        p = os.path.join(gioco, percorso)
        if os.path.isfile(p):
            documenti.append({"chiave": chiave, "titolo": titolo, "file": percorso, "html": md_html(open(p, encoding="utf-8").read())})
    return documenti


CONCEPT_CATEGORIE = [("personaggi", "Personaggi"), ("ambienti", "Ambienti"), ("props", "Prop"), ("gameplay", "Gameplay"),
                     ("ui", "Interfaccia"), ("esplorazione", "Esplorazione")]


def leggi_prompt_log(gioco):
    """{percorso relativo a 01_concept: esito} da 01_concept/PROMPT_LOG.md."""
    p = os.path.join(gioco, "01_concept", "PROMPT_LOG.md")
    esiti, file_corrente = {}, None
    if os.path.isfile(p):
        for riga in open(p, encoding="utf-8"):
            m = re.match(r"###\s+\S+\s+[—-]\s+(\S+)", riga)
            if m:
                file_corrente = m.group(1).strip("`")
                continue
            m = re.match(r"-\s*Esito:\s*(.*)", riga.strip())
            if m and file_corrente:
                esiti[file_corrente.replace("\\", "/")] = m.group(1).strip()
    return esiti


def leggi_concept(gioco):
    """{cartella: {serie: [file]}} per le sottocartelle di 01_concept (quelle con _ davanti escluse)."""
    cartelle = [c for c, _ in CONCEPT_CATEGORIE]
    cartelle += sorted({os.path.basename(d) for d in trova(gioco, "01_concept", "*") if not os.path.splitext(d)[1]
                        and not os.path.isfile(d) and not os.path.basename(d).startswith("_")} - set(cartelle))
    risultato = {}
    for c in cartelle:
        soggetti = {}
        for f in trova(gioco, "01_concept", c, "**", "*"):
            if not f.lower().endswith(IMMAGINI) or escluso(f):
                continue
            serie, it = serie_e_iterazione(f)
            soggetti.setdefault(serie, []).append((it, f))
        risultato[c] = {k: [f for _, f in sorted(v)] for k, v in sorted(soggetti.items())}
    return risultato


def leggi_azioni(gioco, uscita):
    azioni = []
    for d in sorted(glob.glob(os.path.join(gioco, "08_test", "cancelli", "azione_*"))):
        j = os.path.join(d, "esito.json")
        if not os.path.isfile(j):
            continue
        dati = json.load(open(j, encoding="utf-8"))
        md = os.path.join(d, "esito.md")
        corpo = md_html(open(md, encoding="utf-8").read()) if os.path.isfile(md) else ""
        foto = [x for x in (copia(os.path.join(d, f), gioco, uscita) for f in dati.get("foto", [])
                            if os.path.isfile(os.path.join(d, f)) or (MODO == "pubblica" and os.path.isfile(web_di(os.path.join(d, f), gioco)))) if x]
        azioni.append({"nome": dati.get("azione", os.path.basename(d)[7:]), "data": dati.get("data", ""), "passa": bool(dati.get("passa")),
                       "livello": dati.get("livello", ""), "oggetto": (dati.get("oggetto") or {}).get("etichetta", ""),
                       "criteri": {k: bool(v.get("passa")) for k, v in (dati.get("criteri") or {}).items()},
                       "foto": foto, "html": corpo})
    return azioni


def leggi_scene(gioco, uscita):
    scene = []
    for d in sorted(glob.glob(os.path.join(gioco, "08_test", "cancelli", "scena_*"))):
        j = os.path.join(d, "esito.json")
        if not os.path.isfile(j):
            continue
        dati = json.load(open(j, encoding="utf-8"))
        immagini = [x for x in (copia(f, gioco, uscita) for f in sorted(trova(gioco, os.path.relpath(d, gioco), "*segnata*.png")) or sorted(trova(gioco, os.path.relpath(d, gioco), "*.png"))[:1]) if x]
        livello = dati.get("livello", os.path.basename(d)[6:]).split(".")[-1].split("/")[-1]
        scene.append({"livello": livello, "data": dati.get("data", ""), "esito": dati.get("esito", ""),
                      "conteggi": dati.get("conteggi") or {}, "avvisi": dati.get("avvisi", 0), "immagini": immagini})
    return scene


def leggi_costi(gioco):
    p = os.path.join(gioco, "00_design", "COSTI.csv")
    if not os.path.isfile(p):
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f)]


def leggi_report(gioco, uscita):
    sorgente = os.path.join(gioco, "08_test", "report")
    elenco = []
    for f in sorted(glob.glob(os.path.join(sorgente, "*.html")), reverse=True):
        nome = os.path.basename(f)
        if nome.startswith("report_modello"):
            continue
        os.makedirs(os.path.join(uscita, "report"), exist_ok=True)
        testo = pulisci(open(f, encoding="utf-8").read())
        open(os.path.join(uscita, "report", nome), "w", encoding="utf-8", newline="\n").write(testo)
        m = re.search(r"<title>(.*?)</title>", testo, re.S)
        elenco.append({"file": "report/" + nome, "titolo": html.unescape(m.group(1)).strip() if m else nome, "data": nome[:10]})
    if elenco and os.path.isdir(os.path.join(sorgente, "img")):
        shutil.copytree(os.path.join(sorgente, "img"), os.path.join(uscita, "report", "img"), dirs_exist_ok=True)
    return elenco


# ---------------------------------------------------------------- pagina
CSS = """
:root{--bg:#161719;--pan:#1c1d20;--card:#212226;--soft:#2a2b2f;--line:#303136;--ink:#e6e5e1;--muted:#8d8e8a;--dim:#6b6c69;
--ok:#93c19e;--ok-bg:#223228;--warn:#e2b56c;--warn-bg:#382f21;--no:#e48c82;--no-bg:#3a2523;--acc:#b4c2d4;--acc-bg:#272e38}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 "Segoe UI",system-ui,sans-serif}
code{font:12px Consolas,monospace;color:var(--acc)}
a{color:inherit}
.wrap{display:grid;grid-template-columns:272px minmax(0,1fr);min-height:100vh}
aside{position:sticky;top:0;height:100vh;overflow:auto;background:var(--pan);border-right:1px solid var(--line);padding:20px 14px 30px;scrollbar-color:#3a3b40 transparent}
.marchio{padding:0 8px 14px;border-bottom:1px solid var(--line);margin-bottom:12px}
.marchio h1{font-size:18px;margin:0}
.marchio .sub{color:var(--dim);font-size:12px}
.cerca{width:100%;background:var(--card);border:1px solid var(--line);border-radius:8px;color:var(--ink);font:inherit;font-size:13px;padding:7px 10px;margin:0 0 10px}
.cerca:focus{outline:none;border-color:#55575c}
.gruppo{margin-top:12px;padding-top:12px;border-top:1px solid var(--line)}
.gruppo.primo{border-top:none;padding-top:0;margin-top:4px}
.gruppo>.etic{font-size:11px;color:#b9b8b3;font-weight:700;text-transform:uppercase;letter-spacing:.14em;padding:0 8px;margin-bottom:6px}
.menu a,.menu summary{display:flex;align-items:center;gap:8px;text-decoration:none;padding:6px 8px;border-radius:6px;color:#cfcec9;cursor:pointer;font-size:13.5px;font-weight:500}
.menu details>summary{font-weight:600;color:var(--ink)}
.menu a:hover,.menu summary:hover{background:var(--soft);color:var(--ink)}
.menu a.attivo{background:var(--soft);color:var(--ink);box-shadow:inset 2px 0 0 var(--ink)}
.menu a[hidden]{display:none}
.menu .n{margin-left:auto;font-size:11px;color:var(--dim)}
.menu a.zero{opacity:.45}
.menu details>summary{list-style:none}
.menu details>summary::-webkit-details-marker{display:none}
.menu details>summary::before{content:"";width:0;height:0;border:4px solid transparent;border-left:5px solid var(--dim);margin:0 -2px 0 2px;transition:transform .15s}
.menu details[open]>summary::before{transform:rotate(90deg) translateX(2px)}
.menu .figli{margin:2px 0 6px 13px;padding-left:8px;border-left:1px solid #3a3b40}
.menu .figli a{font-size:12.5px;font-weight:400;color:var(--muted);padding:3px 8px}
.menu .figli a.tutti{font-size:11.5px;color:var(--dim);font-style:italic}
.menu .nome{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pallino{width:7px;height:7px;border-radius:50%;flex:0 0 7px;background:var(--dim)}
.pallino.t-ok{background:var(--ok)}.pallino.t-warn{background:var(--warn)}.pallino.t-no{background:var(--no)}.pallino.t-acc{background:var(--acc)}
main{padding:26px 34px 60px;min-width:0;max-width:1260px}
.vista[hidden]{display:none}
.titolo{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin:0 0 18px}
.titolo h2{font-size:22px;margin:0;font-weight:600}
.titolo .m{color:var(--dim);font-size:13px}
.riassunto{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:10px;overflow:hidden;margin-bottom:18px}
.riassunto div{background:var(--card);padding:12px 16px;font-size:13px;color:var(--muted);overflow-wrap:anywhere}
.riassunto b,.dati b,.cont b{display:block;font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em;margin-bottom:2px;font-weight:600}
.contatori{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:18px}
.cont{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px}
.cont .v{font-size:24px;font-weight:600}
.due{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-bottom:18px}
.pannello{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px;min-width:0}
.pannello>h3{margin:0 0 10px;font-size:12px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em;font-weight:600}
.doc{color:#cfceca;font-size:14px}
.doc h2,.doc h3,.doc h4{color:var(--ink);margin:22px 0 8px}
.doc h2{font-size:18px}.doc h3{font-size:15px}.doc h4{font-size:14px}
.doc p{margin:8px 0}
.doc ul,.doc ol{padding-left:20px;margin:6px 0}
.doc li{margin:3px 0}
.doc pre{white-space:pre-wrap;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow:auto;font:12px Consolas,monospace}
.tab{overflow-x:auto;margin:10px 0}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}
th{color:var(--dim);font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.06em;background:var(--soft)}
td.num{text-align:right;font-variant-numeric:tabular-nums}
tr:last-child td{border-bottom:none}
.griglia td.num{color:var(--dim)}
.griglia .pieno{color:var(--ink);font-weight:600}
.filtri{display:flex;flex-wrap:wrap;gap:6px 18px;margin-bottom:16px;padding:10px 14px;background:var(--pan);border:1px solid var(--line);border-radius:10px}
.filtri .g{display:flex;flex-wrap:wrap;align-items:center;gap:4px}
.filtri .l{font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em;margin-right:4px}
.chip{border:1px solid var(--line);background:transparent;color:var(--muted);border-radius:999px;padding:3px 10px;font:inherit;font-size:12px;cursor:pointer}
.chip:hover{color:var(--ink);border-color:#45464c}
.chip.on{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.scheda{background:var(--card);border:1px solid var(--line);border-radius:12px;margin-bottom:18px;scroll-margin-top:16px}
.scheda[hidden]{display:none}
.torna{display:none;margin:0 0 16px;font-weight:600}#v-asset.uno .torna{display:inline-block}#v-asset.uno .titolo,#v-asset.uno .filtri{display:none}
.testa{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;padding:16px 20px 12px}
.testa .cod{font:12px Consolas,monospace;color:var(--dim);margin-bottom:2px}
.testa h3{margin:0;font-size:19px;font-weight:600}
.tags{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.tag{display:inline-block;font-size:11px;font-weight:600;padding:3px 9px;border-radius:999px;white-space:nowrap;letter-spacing:.02em}
.t-ok{background:var(--ok-bg);color:var(--ok)}.t-warn{background:var(--warn-bg);color:var(--warn)}
.t-no{background:var(--no-bg);color:var(--no)}.t-acc{background:var(--acc-bg);color:var(--acc)}.t-mute{background:var(--soft);color:var(--muted)}
.passi{display:flex;list-style:none;margin:0;padding:0 20px 14px}
.passi li{flex:1;position:relative;font-size:11px;color:var(--dim);padding-top:14px;text-align:center;white-space:nowrap}
.passi li::before{content:"";position:absolute;top:4px;left:0;right:0;height:2px;background:var(--line)}
.passi li::after{content:"";position:absolute;top:0;left:50%;width:10px;height:10px;margin-left:-5px;border-radius:50%;background:var(--card);border:2px solid var(--line)}
.passi li.fatto{color:var(--muted)}
.passi li.fatto::before{background:#55575c}
.passi li.fatto::after{background:#8d8e8a;border-color:#8d8e8a}
.passi li.qui{color:var(--ink);font-weight:600}
.passi li.qui::before{background:linear-gradient(90deg,#55575c 50%,var(--line) 50%)}
.passi li.qui::after{background:var(--ink);border-color:var(--ink);box-shadow:0 0 0 3px #3a3b40}
.dati{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.dati div{padding:10px 20px;border-right:1px solid var(--line);font-size:13px;min-width:0}
.dati div:last-child{border-right:none}
.dati .m{color:var(--muted);font-size:12px}
.nota{margin:12px 20px 0;padding:8px 12px;border-left:3px solid var(--warn);background:var(--warn-bg);color:#ecd3a8;font-size:13px;border-radius:0 6px 6px 0}
.gallerie{padding:6px 20px 16px}
.galleria{display:grid;grid-template-columns:96px minmax(0,1fr);gap:12px;padding:12px 0;border-bottom:1px solid var(--line)}
.galleria:last-child{border-bottom:none}
.galleria h4{margin:4px 0 0;font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em;font-weight:600}
.galleria h4 span{display:block;text-transform:none;letter-spacing:0;font-weight:400;margin-top:2px}
.serie+.serie{margin-top:10px}
.serie .n{font:11px Consolas,monospace;color:var(--dim);margin-bottom:4px}
.imm{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px;scrollbar-color:#3a3b40 transparent}
.imm figure{margin:0;flex:0 0 auto}
.imm img{height:132px;border-radius:6px;display:block;background:var(--soft);border:1px solid var(--line)}
.imm.grande img{height:240px}
.imm a:hover img{border-color:#6b6c69}
.imm figcaption{font:11px Consolas,monospace;color:var(--dim);margin-top:4px;max-width:220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.imm figure.ultima img{border:2px solid var(--ink)}
.imm figure.ultima figcaption{color:var(--ink)}
details.storia{margin-top:8px}
details.storia summary{cursor:pointer;color:var(--muted);font-size:12px}
details.storia[open] summary{margin-bottom:8px}
.vuoto{padding:14px 20px;color:var(--dim);font-size:13px}
.criteri{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 12px}
footer{margin-top:28px;color:var(--dim);font-size:12px}
@media (max-width:1100px){.riassunto{grid-template-columns:1fr 1fr}.due{grid-template-columns:1fr}}
@media (max-width:900px){.wrap{grid-template-columns:1fr}aside{position:static;height:auto}.dati{grid-template-columns:1fr 1fr}
main{padding:18px 14px}.galleria{grid-template-columns:minmax(0,1fr)}.passi li{font-size:0}.passi li.qui{font-size:11px}}
"""

JS = """
const scelta={cat:'tutte',passo:'tutti',stato:'tutti',testo:'',sola:''};
const viste=[...document.querySelectorAll('.vista')];
function applica(){
  let n=0;
  document.querySelectorAll('.scheda[data-cat]').forEach(s=>{
    const ok=(scelta.cat==='tutte'||s.dataset.cat===scelta.cat)&&(scelta.passo==='tutti'||s.dataset.passo===scelta.passo)
      &&(scelta.stato==='tutti'||s.dataset.stato===scelta.stato)&&(!scelta.testo||s.dataset.cerca.includes(scelta.testo));
    s.hidden=scelta.sola?s.id!==scelta.sola:!ok;if(!s.hidden)n++;});
  document.getElementById('v-asset').classList.toggle('uno',!!scelta.sola);
  document.querySelectorAll('.menu a[data-cerca]').forEach(a=>a.hidden=!!scelta.testo&&!a.dataset.cerca.includes(scelta.testo));
  document.querySelectorAll('.chip').forEach(c=>c.classList.toggle('on',scelta[c.dataset.f]===c.dataset.v));
  document.getElementById('mostrati').textContent=n;
}
function mostra(){
  const h=decodeURIComponent(location.hash.slice(1))||'panoramica';
  let vista=h,scheda=null;scelta.sola='';
  if(h.startsWith('a-')){vista='asset';scheda=document.getElementById(h);if(scheda)scelta.sola=h;scelta.cat='tutte';scelta.passo='tutti';scelta.stato='tutti';}
  else if(h.startsWith('cat-')){vista='asset';scelta.cat=h.slice(4);}
  else if(h==='asset'){scelta.cat='tutte';}
  if(!document.getElementById('v-'+vista))vista='panoramica';
  viste.forEach(v=>v.hidden=v.id!=='v-'+vista);
  document.querySelectorAll('.menu a').forEach(a=>a.classList.toggle('attivo',a.getAttribute('href')==='#'+h));
  applica();
  window.scrollTo(0,0);
}
document.querySelectorAll('.chip').forEach(b=>b.addEventListener('click',()=>{scelta[b.dataset.f]=b.dataset.v;applica();}));
document.querySelector('.cerca').addEventListener('input',ev=>{scelta.testo=ev.target.value.trim().toLowerCase();
  if(scelta.testo){scelta.cat='tutte';scelta.passo='tutti';scelta.stato='tutti';if(location.hash!=='#asset')location.hash='asset';}applica();});
window.addEventListener('hashchange',mostra);mostra();
"""


def figure(src, didascalia, ultima=False, originale=""):
    if not src:
        return ""
    classe = ' class="ultima"' if ultima else ""
    return (f'<figure{classe}><a href="{e(src)}" target="_blank"><img src="{e(src)}" alt="{e(didascalia)}" loading="lazy" '
            f'title="{e(originale)}"></a><figcaption>{e(didascalia)}</figcaption></figure>')


def rel(f, gioco):
    return os.path.relpath(f, gioco).replace("\\", "/")


def nota_it(f, ultima):
    _, it = serie_e_iterazione(f)
    return (f"it{it:02d}" if it else os.path.splitext(os.path.basename(f))[0]) + (" · ultima" if ultima else "")


def riga_serie(nome, files, gioco, uscita, esiti=None):
    senza_est = {os.path.splitext(k)[0]: v for k, v in (esiti or {}).items()}      # del concept puo' esserci solo la versione web

    def nota(f, ultima):
        testo = nota_it(f, ultima)
        chiave = os.path.splitext(os.path.relpath(f, os.path.join(gioco, "01_concept")))[0].replace("\\", "/")
        esito = senza_est.get(chiave, "")
        parole = ("approvato", "scartato", "da rifare", "da valutare", "usato", "bocciato")
        breve = next((x for x in parole if esito.lower().startswith(x)), " ".join(esito.split()[:2])) if esito else ""
        return testo + (" · " + breve if breve else "")
    figure_html = "".join(figure(copia(f, gioco, uscita), nota(f, i == len(files)), i == len(files), rel(f, gioco))
                          for i, f in enumerate(files, 1))
    return (f'<div class="serie"><div class="n">{e(nome)} · {len(files)} {"iterazione" if len(files) == 1 else "iterazioni"}</div>'
            f'<div class="imm">{figure_html}</div></div>')


def galleria(titolo, sotto, corpo):
    return f'<div class="galleria"><h4>{e(titolo)}<span>{e(sotto)}</span></h4><div>{corpo}</div></div>'


def galleria_concept(serie, gioco, uscita):
    if not serie:
        return ""
    return galleria("Concept", "iterazioni in fila", "".join(riga_serie(n, f, gioco, uscita) for n, f in serie.items()))


def galleria_tavole(serie, gioco, uscita):
    """Una miniatura per tavola (l'ultima iterazione); la cronologia completa si apre sotto."""
    if not serie:
        return ""
    ultime = "".join(figure(copia(f[-1], gioco, uscita), f"{n.split('_', 1)[-1]} · it{serie_e_iterazione(f[-1])[1]:02d}/{len(f)}",
                            False, rel(f[-1], gioco)) for n, f in serie.items())
    corpo = f'<div class="imm">{ultime}</div>'
    if any(len(f) > 1 for f in serie.values()):
        storia = "".join(riga_serie(n, f, gioco, uscita) for n, f in serie.items() if len(f) > 1)
        corpo += f'<details class="storia"><summary>iterazioni delle tavole</summary>{storia}</details>'
    return galleria("Tavole", f"{len(serie)} tavole, l'ultima di ognuna", corpo)


def galleria_semplice(titolo, files, gioco, uscita):
    if not files:
        return ""
    corpo = "".join(figure(copia(f, gioco, uscita), os.path.splitext(os.path.basename(f))[0], False, rel(f, gioco))
                    for f in reversed(files))
    return galleria(titolo, f"ultime {len(files)}, recente a sinistra", f'<div class="imm">{corpo}</div>')


def passi_di(s):
    if s["cat"] in ("interfaccia", "audio"):
        return ["concept", "produzione", "in gioco"]
    if s["cat"] == "personaggio":
        return PASSI
    return PASSI_SENZA_RIG


def barra(s):
    passi = passi_di(s)
    k = passi.index(s["passo"]) if s["passo"] in passi else -1
    return "".join(f'<li class="{"fatto" if i < k else "qui" if i == k else ""}">{p}</li>' for i, p in enumerate(passi))


def tag_esito(parola):
    parola = (parola or "?").split(" ")[0].lower()
    classe = "t-ok" if parola in ("verde", "passa") else "t-warn" if parola in ("avvisi", "avviso") else "t-no"
    return f'<span class="tag {classe}">{e(parola)}</span>'


def cancello_breve(esito):
    if not esito:
        return '<span class="tag t-mute">nessuno</span>'
    return (f'{tag_esito(esito.get("Esito"))} {e(esito["passaggio"])}'
            f'<div class="m">{e(esito.get("Data"))} · giri {e(esito.get("Giri di correzione", "—"))} · '
            f'bocciature {e(esito.get("Bocciature dell" + chr(39) + "utente", "—"))}</div>')


def ancora(s):
    return "a-" + re.sub(r"[^A-Za-z0-9_-]", "_", s["codice"] or s["nome"])


def html_scheda(s, gioco, uscita):
    stato, classe = s["stato"]
    gallerie = (galleria_concept(s["concept"], gioco, uscita) + galleria_tavole(s["tavole"], gioco, uscita)
                + galleria_semplice("Render", s["render"], gioco, uscita)
                + galleria_semplice("In gioco", s["gioco"], gioco, uscita))
    gallerie = f'<div class="gallerie">{gallerie}</div>' if gallerie else '<div class="vuoto">Nessuna immagine nei posti della convenzione.</div>'
    avvisi = "".join(f'<div class="nota">{a}</div>' for a in s["avvisi"]) if MODO != "pubblica" else ""   # note per chi lavora, non per il pubblico
    categoria = f" · {e(s['categoria'])}" if s["categoria"] else ""
    cerca = e((s["nome"] + " " + (s["codice"] or "")).lower())
    return f"""
<article class="scheda" id="{ancora(s)}" data-cat="{s['cat']}" data-passo="{e(s['passo'] or 'altro')}" data-stato="{e(stato)}" data-cerca="{cerca}">
  <div class="testa">
    <div><div class="cod">{e(s['codice'] or 'senza codice')}{categoria}</div><h3>{e(s['nome'])}</h3></div>
    <div class="tags"><span class="tag {classe}">{e(stato)}</span><span class="tag t-mute">{e(s['stop'])}</span></div>
  </div>
  <ol class="passi">{barra(s)}</ol>
  <div class="dati">
    <div><b>Passaggio</b>{e(s['passaggio'] or '—')}</div>
    <div><b>Stato</b>{codice_md(s['stato_txt'] or '—')}</div>
    <div><b>Ok dell'utente</b>{e((s['ok'] or '—').replace('*', ''))}</div>
    <div><b>Ultimo cancello</b>{cancello_breve(s['esito'])}</div>
  </div>
  {avvisi}
  {gallerie}
</article>"""


def chips(nome, valori, etichette=None, tutti="tutti"):
    etichette = etichette or {}
    return (f'<button class="chip" data-f="{nome}" data-v="{tutti}">{tutti}</button>'
            + "".join(f'<button class="chip" data-f="{nome}" data-v="{e(v)}">{e(etichette.get(v, v))}</button>' for v in valori))


def titolo_vista(titolo, nota=""):
    return f'<div class="titolo"><h2>{e(titolo)}</h2><span class="m">{nota}</span></div>'


def vista(chiave, corpo):
    return f'<section class="vista" id="v-{chiave}" hidden>{corpo}</section>'


def num(x):
    try:
        return float(str(x).replace(",", "."))
    except ValueError:
        return 0.0


def righe_cancelli(gioco, elenco, azioni, scene):
    righe = []
    for s in elenco:
        if not s["codice"]:
            continue
        for f in glob.glob(os.path.join(gioco, "08_test", "cancelli", f"{s['codice']}_*.md")):
            passo = os.path.basename(f)[len(s["codice"]) + 1:-3]
            if not re.fullmatch(r"[a-z_]+", passo):
                continue
            campi = dict(re.findall(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*(.*?)\s*\|\s*$", open(f, encoding="utf-8").read(), re.M))
            righe.append((campi.get("Data", ""), f'<a href="#{ancora(s)}">{e(s["nome"])}</a>', e(passo), tag_esito(campi.get("Esito")),
                          e(campi.get("Giri di correzione", "")), e(campi.get("Bocciature dell'utente", "")), e(campi.get("Esito", ""))))
    for a in azioni:
        righe.append((a["data"][:10], f'<a href="#azioni">azione: {e(a["nome"])}</a>', "interazione", tag_esito("passa" if a["passa"] else "non passa"),
                      "", "", e(", ".join(k for k, v in a["criteri"].items() if not v)) and "non passano: " + e(", ".join(k for k, v in a["criteri"].items() if not v))))
    for sc in scene:
        righe.append((sc["data"][:10], f'<a href="#scene">scena: {e(sc["livello"])}</a>', "scena", tag_esito(sc["esito"]), "", "", f"{e(sc['avvisi'])} avvisi"))
    return sorted(righe, key=lambda r: r[0], reverse=True)


def tabella(intestazione, righe, numeriche=()):
    testa = "".join(f"<th>{e(h)}</th>" for h in intestazione)
    corpo = "".join("<tr>" + "".join(f'<td{" class=num" if i in numeriche else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in righe)
    return f'<div class="tab"><table><thead><tr>{testa}</tr></thead><tbody>{corpo}</tbody></table></div>'


def menu_link(href, testo, n=None, pallino=None, cerca=None):
    p = f'<span class="pallino {pallino}"></span>' if pallino else ""
    c = f' data-cerca="{cerca}"' if cerca is not None else ""
    conta = f'<span class="n">{n}</span>' if n is not None else ""
    if n == 0:
        return f'<a href="#{href}" class="zero"{c}>{p}<span class="nome">{e(testo)}</span>{conta}</a>'
    return f'<a href="#{href}"{c}>{p}<span class="nome">{e(testo)}</span>{conta}</a>'


def scrivi(gioco, modo="locale", uscita=None, comune="", giochi=()):
    """modo: locale (bacheca/ del gioco), web (in piu' le versioni web), pubblica (in uscita, solo da web/)."""
    global MODO
    if modo == "web" and not Image:
        raise RuntimeError("--web vuole Pillow (pip install pillow): senza, le versioni web sarebbero le immagini piene")
    if modo == "pubblica" and not uscita:
        raise RuntimeError("--pubblica vuole la cartella di uscita")
    MODO = modo
    SENZA_WEB.clear()
    pubblica = modo == "pubblica"
    gioco = os.path.abspath(gioco)
    nome_gioco = os.path.basename(gioco)
    uscita = os.path.abspath(uscita) if pubblica else os.path.join(gioco, "bacheca")
    os.makedirs(os.path.join(uscita, "img"), exist_ok=True)
    usate_prima = set(os.listdir(os.path.join(uscita, "img")))
    if os.path.isdir(os.path.join(uscita, "report")):
        shutil.rmtree(os.path.join(uscita, "report"))
    testa, aggiornato, elenco = schede(gioco)
    for s in elenco:
        s["cat"] = categoria_di(s)
    ordine_cat = [c for c, _ in CATEGORIE]
    elenco.sort(key=lambda s: ordine_cat.index(s["cat"]))
    etichette_cat = dict(CATEGORIE)
    stato_md = open(os.path.join(gioco, "STATO.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(gioco, "STATO.md")) else ""
    azioni, scene = leggi_azioni(gioco, uscita), leggi_scene(gioco, uscita)
    # bacheca pubblica: COSTI.csv mai, report di prova no (_docs/PUBBLICAZIONE.md, 6)
    costi = [] if pubblica else leggi_costi(gioco)
    documenti = leggi_documenti(gioco)
    report = [] if pubblica else leggi_report(gioco, uscita)
    cancelli = righe_cancelli(gioco, elenco, azioni, scene)

    # --- asset
    schede_html = "".join(html_scheda(s, gioco, uscita) for s in elenco)
    cat_presenti = [c for c in ordine_cat if any(s["cat"] == c for s in elenco)]
    passi = [p for p in PASSI + ["produzione"] if any(s["passo"] == p for s in elenco)] + (["altro"] if any(not s["passo"] for s in elenco) else [])
    ordine_stati = ["in corso", "attende l'utente", "provvisorio", "approvato", "bocciato", "superato"]
    stati = sorted({s["stato"][0] for s in elenco}, key=lambda x: (ordine_stati.index(x) if x in ordine_stati else 99, x))
    v_asset = vista("asset", '<a class="torna" href="#asset">← Tutti gli asset</a>' + titolo_vista("Asset", f'<span id="mostrati">{len(elenco)}</span> di {len(elenco)}')
                    + f'<div class="filtri"><div class="g"><span class="l">Categoria</span>{chips("cat", cat_presenti, etichette_cat, "tutte")}</div>'
                    f'<div class="g"><span class="l">Passaggio</span>{chips("passo", passi)}</div>'
                    f'<div class="g"><span class="l">Stato</span>{chips("stato", stati)}</div></div>' + schede_html)

    # --- panoramica
    riassunto = "".join(f"<div><b>{e(k)}</b>{codice_md(v)}</div>" for k, v in testa.items() if k in ("Fase", "Ultimo approvato", "Prossimo", "In corso"))
    conta = lambda st: sum(1 for s in elenco if s["stato"][0] == st)
    spesa = sum(num(r.get("spesa_usd")) for r in costi)
    verdi = sum(1 for r in cancelli if "t-ok" in r[3])
    contatori = "".join(f'<div class="cont"><b>{e(k)}</b><div class="v">{v}</div></div>' for k, v in (
        ("Asset", len(elenco)), ("Approvati", conta("approvato")), ("Attendono l'utente", conta("attende l'utente")),
        ("Provvisori", conta("provvisorio")), ("Cancelli verdi", f"{verdi}/{len(cancelli)}"))
        + ((("Spesa registrata", f"{spesa:.2f} $"),) if not pubblica else ()))
    passi_griglia = PASSI + ["produzione"]
    righe_griglia = []
    for c in cat_presenti:
        celle = [f'<a href="#cat-{c}">{e(etichette_cat[c])}</a>']
        for p in passi_griglia:
            n = sum(1 for s in elenco if s["cat"] == c and s["passo"] == p and s["stato"][0] != "superato")
            celle.append(f'<span class="{"pieno" if n else ""}">{n or "·"}</span>')
        righe_griglia.append(celle)
    griglia = tabella(["Categoria"] + passi_griglia, righe_griglia, numeriche=range(1, len(passi_griglia) + 1)).replace("<table>", '<table class="griglia">')
    attesa = md_html(sezione_md(stato_md, "Aspettano l'utente"), False) or '<p class="vuoto">niente</p>'
    provv = md_html(sezione_md(stato_md, "Provvisorio"), False) or '<p class="vuoto">niente</p>'
    ultimi = tabella(["Data", "Cosa", "Passaggio", "Esito"], [r[:4] for r in cancelli[:6]]) if cancelli else '<p class="vuoto">nessun cancello registrato</p>'
    v_pano = vista("panoramica", titolo_vista("Panoramica", f"STATO.md aggiornato il {e(aggiornato)}" if aggiornato else "")
                   + f'<div class="riassunto">{riassunto}</div><div class="contatori">{contatori}</div>'
                   + f'<div class="pannello" style="margin-bottom:18px"><h3>Avanzamento: asset per categoria e passaggio (esclusi i superati)</h3>{griglia}</div>'
                   + f'<div class="due"><div class="pannello"><h3>Aspettano l\'utente</h3><div class="doc">{attesa}</div></div><div class="pannello"><h3>Provvisorio</h3><div class="doc">{provv}</div></div></div>'
                   + f'<div class="pannello"><h3>Ultimi cancelli</h3>{ultimi}</div>')

    scheda_vetrina = vetrina.leggi(gioco, nome_gioco)
    if modo == "web":  # le immagini della vetrina possono non stare in nessuna galleria: la versione web si fa qui
        for d in vetrina.immagini(scheda_vetrina):
            f = os.path.join(gioco, *d["file"].split("/"))
            if os.path.isfile(f):
                copia(f, gioco, uscita)
    if pubblica:  # davanti la prima schermata per il pubblico; la panoramica tecnica diventa "Stato dei lavori"
        codici = {s["codice"]: ancora(s) for s in elenco if s["codice"]}
        v_pano = (vista("panoramica", vetrina.pagina(scheda_vetrina, lambda d: foto_vetrina(d, gioco, uscita), codici.get, "../partecipa/" if comune else ""))
                  + v_pano.replace('id="v-panoramica"', 'id="v-stato"', 1))

    # --- concept
    concept, esiti_concept = leggi_concept(gioco), leggi_prompt_log(gioco)
    etichette_concept = dict(CONCEPT_CATEGORIE)
    v_concept = ""
    for c, tutte in concept.items():
        # gruppi: l'asset il cui prefisso di concept e' il piu' lungo che combacia; se nessuno, la prima parola del nome
        soggetti = {}
        for k, v in tutte.items():
            candidati = [(len(x), s) for s in elenco for x in (s.get("prefissi") or []) if k == x or k.startswith(x + "_")]
            chiave = ("a", max(candidati, key=lambda z: z[0])[1]["nome"]) if candidati else ("b", k.split("_")[0])
            soggetti.setdefault(chiave, {})[k] = v
        blocchi = []
        for (tipo, soggetto), serie in sorted(soggetti.items()):
            aperte = {k: v for k, v in serie.items() if not re.search(r"(^|_)(tavola|fasc)(_|$)", k)}
            tavole = {k: v for k, v in serie.items() if k not in aperte}
            legati = [s for s in elenco if any(k == x or k.startswith(x + "_") for k in serie for x in (s.get("prefissi") or []))]
            link = "".join(f'<a class="tag t-mute" href="#{ancora(s)}">asset: {e(s["nome"])}</a> ' for s in legati)
            n_img = sum(len(v) for v in serie.values())
            corpo = "".join(riga_serie(k, v, gioco, uscita, esiti_concept) for k, v in aperte.items())
            if tavole:
                storia = "".join(riga_serie(k, v, gioco, uscita, esiti_concept) for k, v in tavole.items())
                corpo += f'<details class="storia"{" open" if not aperte else ""}><summary>tavole e fascicolo · {len(tavole)} serie</summary>{storia}</details>'
            blocchi.append(f'<div class="scheda"><div class="testa"><div><div class="cod">{e(etichette_concept.get(c, c))} · {n_img} immagini</div>'
                           f'<h3>{e(soggetto)}</h3></div><div class="tags">{link}</div></div><div class="gallerie">{corpo}</div></div>')
        n = sum(len(v) for v in tutte.values())
        v_concept += vista("concept-" + c, titolo_vista(f"Concept · {etichette_concept.get(c, c)}", f"{n} immagini in <code>01_concept/{e(c)}/</code>, iterazioni in fila con l'esito del registro")
                           + ("".join(blocchi) or f'<div class="pannello vuoto">Nessuna immagine in <code>01_concept/{e(c)}/</code>.</div>'))
    bibbia = sorted(trova(gioco, "01_concept", "_bibbia", "*"))
    bibbia_html = "".join(figure(copia(f, gioco, uscita), os.path.basename(f)) for f in bibbia if f.lower().endswith(IMMAGINI))

    # --- gameplay e livelli
    blocchi = []
    for a in azioni:
        criteri = "".join(f'<span class="tag {"t-ok" if v else "t-no"}">{e(k)}</span>' for k, v in a["criteri"].items())
        foto = "".join(figure(f, os.path.basename(f)) for f in a["foto"])
        blocchi.append(f'<div class="scheda"><div class="testa"><div><div class="cod">azione · {e(a["data"])} · {e(a["oggetto"])}</div><h3>{e(a["nome"])}</h3></div>'
                       f'<div class="tags">{tag_esito("passa" if a["passa"] else "non passa")}</div></div>'
                       f'<div class="gallerie"><div class="criteri">{criteri}</div><div class="imm grande">{foto}</div><div class="doc">{a["html"]}</div></div></div>')
    v_azioni = vista("azioni", titolo_vista("Azioni", "collaudo delle interazioni, da 08_test/cancelli/azione_*")
                     + ("".join(blocchi) or '<div class="pannello vuoto">Nessuna azione collaudata.</div>'))
    blocchi = []
    for sc in scene:
        conti = tabella(["Misura", "Valore"], [(e(k.replace("_", " ")), e(v)) for k, v in sc["conteggi"].items()], numeriche=(1,))
        imm = "".join(figure(f, "vista dall'alto segnata") for f in sc["immagini"])
        blocchi.append(f'<div class="scheda"><div class="testa"><div><div class="cod">livello · {e(sc["data"])}</div><h3>{e(sc["livello"])}</h3></div>'
                       f'<div class="tags">{tag_esito(sc["esito"])}<span class="tag t-mute">{e(sc["avvisi"])} avvisi</span></div></div>'
                       f'<div class="gallerie"><div class="due"><div class="imm grande">{imm}</div><div>{conti}</div></div></div></div>')
    v_scene = vista("scene", titolo_vista("Livelli", "controllo della posa, da 08_test/cancelli/scena_*")
                    + ("".join(blocchi) or '<div class="pannello vuoto">Nessun livello controllato.</div>'))

    # --- qualità
    v_cancelli = vista("cancelli", titolo_vista("Cancelli", f"{len(cancelli)} esiti, il più recente in alto")
                       + (f'<div class="pannello">{tabella(["Data", "Cosa", "Passaggio", "Esito", "Giri", "Bocciature", "Nota"], cancelli, (4, 5))}</div>'
                          if cancelli else '<div class="pannello vuoto">Nessun cancello registrato.</div>'))
    per_asset = {}
    for r in costi:
        p = per_asset.setdefault(r.get("asset", ""), [0, 0, 0, 0.0])
        p[0] += num(r.get("minuti")); p[1] += num(r.get("giri")); p[2] += num(r.get("bocciature_utente")); p[3] += num(r.get("spesa_usd"))
    sintesi = tabella(["Asset", "Minuti", "Giri", "Bocciature", "Spesa $"],
                      [(e(k), f"{v[0]:.0f}", f"{v[1]:.0f}", f"{v[2]:.0f}", f"{v[3]:.2f}") for k, v in per_asset.items()], (1, 2, 3, 4))
    dettaglio = tabella(["Data", "Asset", "Passaggio", "Minuti", "Giri", "Bocc.", "Spesa $", "Esito", "Note"],
                        [tuple(e(r.get(k, "")) for k in ("data", "asset", "passaggio", "minuti", "giri", "bocciature_utente", "spesa_usd", "esito", "note")) for r in costi],
                        (3, 4, 5, 6))
    v_costi = "" if pubblica else vista("costi", titolo_vista("Costi e tempi", "da 00_design/COSTI.csv")
                    + (f'<div class="pannello" style="margin-bottom:18px"><h3>Per asset</h3>{sintesi}</div><div class="pannello"><h3>Righe</h3>{dettaglio}</div>'
                       if costi else '<div class="pannello vuoto">Nessuna riga in COSTI.csv.</div>'))

    # --- progetto
    v_doc = "".join(vista("doc-" + d["chiave"], titolo_vista(d["titolo"], f'<code>{e(d["file"])}</code>')
                          + (f'<div class="pannello" style="margin-bottom:18px"><h3>Immagini canoniche · 01_concept/_bibbia</h3><div class="imm grande">{bibbia_html}</div></div>'
                             if d["chiave"] == "stile" and bibbia_html else "")
                          + f'<div class="pannello doc">{d["html"]}</div>') for d in documenti)
    righe_report = [(e(r["data"]), f'<a href="{e(r["file"])}" target="_blank">{e(r["titolo"])}</a>') for r in report]
    v_report = "" if pubblica else vista("report", titolo_vista("Report", "prove e ricerche, da 08_test/report")
                     + (f'<div class="pannello">{tabella(["Data", "Report"], righe_report)}</div>' if report else '<div class="pannello vuoto">Nessun report.</div>'))

    # --- menu
    gruppi_asset = ""
    for c in cat_presenti:
        figli = "".join(menu_link(ancora(s), s["nome"], None, s["stato"][1], e((s["nome"] + " " + (s["codice"] or "")).lower()))
                        for s in elenco if s["cat"] == c)
        n = sum(1 for s in elenco if s["cat"] == c)
        gruppi_asset += (f'<details open><summary><span class="nome">{e(etichette_cat[c])}</span><span class="n">{n}</span></summary>'
                         f'<div class="figli">{menu_link("cat-" + c, {"personaggio": "tutti i personaggi", "ambiente": "tutti gli ambienti", "prop": "tutti i prop", "effetti": "tutti gli effetti"}.get(c, "tutta la categoria")).replace("<a ", '<a class="tutti" ', 1)}{figli}</div></details>')
    menu_concept = "".join(menu_link("concept-" + c, etichette_concept.get(c, c), sum(len(v) for v in s.values()))
                           for c, s in concept.items())
    menu = (f'<div class="gruppo menu primo">{menu_link("panoramica", "Panoramica")}</div>'
            f'<div class="gruppo menu"><div class="etic">Progetto</div>' + "".join(menu_link("doc-" + d["chiave"], d["titolo"]) for d in documenti)
            + ("" if pubblica else menu_link("report", "Report", len(report))) + '</div>'
            f'<div class="gruppo menu"><div class="etic">Concept</div>{menu_concept}</div>'
            f'<div class="gruppo menu"><div class="etic">Produzione</div>{menu_link("asset", "Tutti gli asset", len(elenco))}{gruppi_asset}</div>'
            f'<div class="gruppo menu"><div class="etic">Gameplay e livelli</div>{menu_link("azioni", "Azioni", len(azioni))}{menu_link("scene", "Livelli", len(scene))}</div>'
            f'<div class="gruppo menu"><div class="etic">Qualità</div>{menu_link("stato", "Stato dei lavori") if pubblica else ""}{menu_link("cancelli", "Cancelli", len(cancelli))}{"" if pubblica else menu_link("costi", "Costi e tempi", len(costi))}</div>')

    corpo = v_pano + v_doc + v_report + v_concept + v_asset + v_azioni + v_scene + v_cancelli + v_costi
    usate = set(re.findall(r'src="img/([^"]+)"', corpo))
    for vecchia in usate_prima - usate:  # solo file nostri: la cartella img/ la scrive questo script
        os.remove(os.path.join(uscita, "img", vecchia))
    ora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    if pubblica:
        corpo, menu = vetrina.parole(corpo), vetrina.parole(menu)
    titolo = f'{scheda_vetrina["nome"]} — GiornoGaming' if pubblica else f"{nome_gioco} — bacheca"
    marchio = vetrina.marchio(scheda_vetrina["nome"], comune, giochi, os.path.basename(uscita)) if pubblica else \
        f'<div class="marchio"><h1>{e(nome_gioco)}</h1><div class="sub">bacheca · {ora}</div></div>'
    icona = f'\n<link rel="icon" href="{e(comune)}/marchio.svg">' if pubblica and comune else ""
    cerca = "Cerca un pezzo" if pubblica else "Cerca un asset"
    pagina = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titolo)}</title>{icona}
<style>{CSS}{vetrina.font(comune) + vetrina.STILE if pubblica else ""}</style>
</head>
<body>
<div class="wrap">
<aside>
  {marchio}
  <input class="cerca" type="search" placeholder="{cerca}…" aria-label="{cerca}">
  {menu}
</aside>
<main>
{corpo}
<footer>{f"{PIEDE_PUBBLICO} Aggiornata il {ora}." if pubblica else PIEDE_LOCALE}</footer>
</main>
</div>
<script>{JS}{vetrina.JS if pubblica else ""}</script>
</body>
</html>
"""
    destinazione = os.path.join(uscita, "index.html")
    with open(destinazione, "w", encoding="utf-8", newline="\n") as f:
        f.write(pagina)
    return destinazione, elenco


PIEDE_LOCALE = ('Pagina generata da <code>_tools/bacheca.py</code>: non si modifica a mano. Regole in <code>_docs/CONVENZIONI.md</code>, '
                '"Bacheca del gioco".')
PIEDE_PUBBLICO = ('Bacheca di un gioco della serie "Creo il mio gioco in IA" di GiornoGaming, generata dal repository del gioco. '
                  'Asset e documenti: CC BY 4.0. Codice: MIT. Parte del lavoro è fatta con strumenti di intelligenza artificiale.')


# ---------------------------------------------------------------- prova
def prova():
    """Gioco finto in una cartella temporanea: un asset a posto, uno senza riga in ASSET_LIST, uno solo in lista."""
    import tempfile
    errori = []
    with tempfile.TemporaryDirectory() as t:
        g = os.path.join(t, "GiocoProva")
        for d in ("00_design", "01_concept/props", "08_test/cancelli", "08_test/screenshot/sedia", "07_progetti/blender/props/sedia/render"):
            os.makedirs(os.path.join(g, d))
        open(os.path.join(g, "STATO.md"), "w", encoding="utf-8").write(
            "# Prova\n\nAggiornato: 2026-12-16\n\n| | |\n|---|---|\n| **Fase** | prova |\n\n## Asset\n\n"
            "| Asset | Livello | Passaggio | Stato |\n|---|---|---|---|\n"
            "| `SM_Sedia` Sedia | contorno | modellazione | approvato |\n"
            "| `SM_Fantasma` Fantasma | contorno | concept | in lavoro |\n")
        open(os.path.join(g, "00_design", "ASSET_LIST.md"), "w", encoding="utf-8").write(
            "| Asset | Cartella | Categoria | Livello | Ok dell'utente |\n|---|---|---|---|---|\n"
            "| SM_Sedia | sedia | prop | principale | **approvato** |\n| SM_Tavolo | tavolo | prop | contorno | — |\n")
        open(os.path.join(g, "08_test", "cancelli", "SM_Sedia_modellazione.md"), "w", encoding="utf-8").write(
            "| **Data** | 2026-12-16 |\n| **Esito** | verde |\n| **Giri di correzione** | 2 |\n")
        for f in ("01_concept/props/sedia_fronte_v001.png", "01_concept/props/sedia_fronte_it02.png",
                  "01_concept/props/sedia_tavola_it01.png", "08_test/screenshot/sedia/a.png",
                  "07_progetti/blender/props/sedia/render/fronte.png"):
            if Image:
                Image.new("RGB", (2400, 1200), (200, 100, 50)).save(os.path.join(g, f))
            else:
                open(os.path.join(g, f), "wb").write(b"\x89PNG\r\n\x1a\n")
        open(os.path.join(g, "00_design", "DECISIONI.md"), "w", encoding="utf-8").write(
            "# Decisioni\n\n| Data | Decisione |\n|---|---|\n| 2026-12-16 | file in C:\\Users\\qualcuno\\segreto.txt |\n")  # segreti: ok (caso di prova)
        os.makedirs(os.path.join(g, "08_test", "cancelli", "azione_seduta"))
        json.dump({"azione": "seduta", "data": "2026-12-16 01:00", "passa": False, "log": "D:/percorso/di/macchina/gioco.log",  # segreti: ok (caso di prova)
                   "criteri": {"raggio": {"passa": True}, "aggancio": {"passa": False}}, "foto": []},
                  open(os.path.join(g, "08_test", "cancelli", "azione_seduta", "esito.json"), "w", encoding="utf-8"))
        open(os.path.join(g, "00_design", "COSTI.csv"), "w", encoding="utf-8").write(
            "data,asset,passaggio,minuti,giri,bocciature_utente,crediti,spesa_usd,esito,note\n2026-12-16,SM_Sedia,modellazione,30,2,1,,0.26,verde,\n")
        pagina, elenco = scrivi(g)
        testo = open(pagina, encoding="utf-8").read()
        per = {s["codice"]: s for s in elenco}
        attese = [
            ("tre schede", len(elenco) == 3),
            ("concept in una serie con due iterazioni", list(per["SM_Sedia"]["concept"].get("sedia_fronte", [])).__len__() == 2),
            ("tavola separata dal concept", "sedia_tavola" in per["SM_Sedia"]["tavole"]),
            ("render e cattura trovati", len(per["SM_Sedia"]["render"]) == 1 and len(per["SM_Sedia"]["gioco"]) == 1),
            ("esito verde letto", (per["SM_Sedia"]["esito"] or {}).get("Esito") == "verde"),
            ("livello diverso segnalato", any("livello diverso" in a for a in per["SM_Sedia"]["avvisi"])),
            ("asset assente da ASSET_LIST segnalato", any("non in <code>ASSET_LIST" in a for a in per["SM_Fantasma"]["avvisi"])),
            ("asset assente da STATO segnalato", any("non nella tabella" in a for a in per["SM_Tavolo"]["avvisi"])),
            ("nessun percorso assoluto", t not in testo and not re.search(r"[A-Za-z]:[\\\\/]", testo) and "segreto" not in testo),
            ("viste del menu presenti", all(f'id="v-{v}"' in testo for v in ("panoramica", "asset", "azioni", "scene", "cancelli", "costi", "doc-decisioni", "report"))),
            ("azione letta con i criteri", 'azione: seduta' in testo and '>aggancio<' in testo),
            ("costi sommati per asset", "0.26" in testo),
            ("categorie nel menu", "cat-prop" in testo),
            ("concept per cartella, raggruppati per asset", 'id="v-concept-props"' in testo and 'id="v-concept-gameplay"' in testo
             and "asset: Sedia" in testo),
            ("immagini ridotte", not Image or all(max(Image.open(os.path.join(g, "bacheca", "img", f)).size) <= LATO
                                                  for f in os.listdir(os.path.join(g, "bacheca", "img")))),
        ]
        # versioni web e bacheca pubblica: le sorgenti diventano puntatori LFS (come nel sito, senza LFS),
        # una versione web manca, COSTI.csv e report non devono comparire
        scrivi(g, "web")
        web = sorted(os.path.relpath(f, g).replace("\\", "/") for f in glob.glob(os.path.join(g, "web", "**", "*.jpg"), recursive=True))
        for f in glob.glob(os.path.join(g, "0[178]_*", "**", "*.png"), recursive=True):
            if "web" not in f.split(os.sep):
                open(f, "w").write("version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n")
        shutil.rmtree(os.path.join(g, "08_test", "screenshot"))          # fuori dal repository: resta solo web/
        os.remove(os.path.join(g, "01_concept", "props", "sedia_fronte_v001.png"))
        os.remove(os.path.join(g, "web", "07_progetti", "blender", "props", "sedia", "render", "fronte.jpg"))
        os.makedirs(os.path.join(g, "08_test", "report"))
        open(os.path.join(g, "08_test", "report", "2026-12-16_prova.html"), "w", encoding="utf-8").write("<title>report privato</title>")
        pub = os.path.join(t, "sito", "giocoprova")
        senza_vetrina = open(scrivi(g, "pubblica", pub)[0], encoding="utf-8").read()
        avvisi_senza = list(vetrina.AVVISI)
        json.dump({"nome": "Gioco <b>", "tag": "/prova", "frase": "Una sedia.", "repository": "javascript:alert(1)",
                   "copertina": {"file": "08_test/screenshot/sedia/a.png", "ritaglio": [0, 100, 0, 0]},
                   "disegno": "../fuori.png", "in_gioco": "01_concept/props/sedia_fronte_it02.png",
                   "fatto": [{"nome": "Sedia", "testo": "c'e'", "asset": "SM_Sedia"}, {"nome": "Nulla", "asset": "SM_Nulla"}]},
                  open(os.path.join(g, "00_design", "vetrina.json"), "w", encoding="utf-8"))
        pagina_pub, _ = scrivi(g, "pubblica", pub, "../comune", [{"nome": "Prova", "indirizzo": "giocoprova"}, {"nome": "Altro <i>", "indirizzo": "altro"}, {"nome": "Male", "indirizzo": "../fuori"}])
        avvisi_vetrina = " | ".join(vetrina.AVVISI)
        testo_pub = open(pagina_pub, encoding="utf-8").read()
        immagini_pub = os.listdir(os.path.join(pub, "img"))
        open(os.path.join(g, "DIARIO.md"), "w", encoding="utf-8").write(
            "# Diario\n\n## 2026-12-16\n- Sedia da Tripo, spesi 40 crediti.\n- Concept a 0,04 $.\n- Tre iterazioni, la seconda approvata.\n")
        spese = spese_nei_testi(g)
        attese += [
            ("crediti e soldi nei testi pubblici trovati, il resto no", [(r, n) for r, n, _ in spese] == [("DIARIO.md", 4), ("DIARIO.md", 5)]),
            ("versioni web scritte per ogni immagine usata", len(web) == 5 and "web/01_concept/props/sedia_fronte_it02.jpg" in web),
            ("pubblica: niente costi", 'id="v-costi"' not in testo_pub and "0.26" not in testo_pub and "Spesa" not in testo_pub),
            ("pubblica: niente report", 'id="v-report"' not in testo_pub and "report privato" not in testo_pub),
            ("pubblica: immagini solo dalle versioni web", len([x for x in immagini_pub if not x.startswith("vetrina_")]) == 4 and SENZA_WEB == ["07_progetti/blender/props/sedia/render/fronte.png"]),
            ("pubblica: concept intermedio trovato in web/ senza la sorgente", any("sedia_fronte_v001" in x for x in immagini_pub)),
            ("pubblica: cattura in gioco trovata in web/ senza la sorgente", any("screenshot" in x for x in immagini_pub)),
            ("pubblica: niente percorsi assoluti", t not in testo_pub and not re.search(r"[A-Za-z]:[\\/]", testo_pub)),
            ("pubblica: licenze nel piede", "CC BY 4.0" in testo_pub),
            ("vetrina assente: pagina scritta lo stesso, con avviso", vetrina.SENZA_FRASE in senza_vetrina and "GiocoProva" in senza_vetrina
             and "comune/" not in senza_vetrina and avvisi_senza == ["manca 00_design/vetrina.json"]),
            ("vetrina: prima schermata, link alla scheda, testo protetto", "Una sedia." in testo_pub and "Gioco &lt;b&gt;" in testo_pub
             and "Gioco <b>" not in testo_pub and 'class="carta nuda" href="#a-SM_Sedia"' in testo_pub and 'id="v-stato"' in testo_pub),
            ("vetrina: percorso esterno, link non GitHub e asset inesistente rifiutati", "javascript:" not in testo_pub
             and "fuori.png" not in testo_pub and all(x in avvisi_vetrina for x in ("disegno", "repository", "SM_Nulla"))),
            ("vetrina: ritaglio applicato", not Image or Image.open(os.path.join(pub, "img", "vetrina_08_test_screenshot_sedia_a.jpg")).size == (1200, 500)),
            ("pubblica: parole senza gergo, locale invariata", all(x not in testo_pub for x in ("Style bible", ">Cancelli<", ">Tutti gli asset<", "Cerca un asset"))
             and ">Cancelli<" in testo and "Cerca un asset" in testo and "v-stato" not in testo),
            ("pubblica: menu dei giochi, con quello aperto segnato e gli indirizzi strani scartati", 'href="../giocoprova/" aria-current="page"' in testo_pub
             and 'href="../altro/">Altro &lt;i&gt;<' in testo_pub and "fuori" not in testo_pub and 'class="giochi"' not in testo),
            ("pubblica: niente avvisi di lavoro nelle schede, in locale si'", "non nella tabella" in testo and "non nella tabella" not in testo_pub),
            ("pubblica: link alla guida per partecipare, solo dentro il sito", 'href="../partecipa/"' in testo_pub and "../partecipa/" not in senza_vetrina),
            ("un pezzo aperto si vede da solo, con il ritorno all'elenco", 'class="torna" href="#asset">← Tutti i pezzi<' in testo_pub and "scelta.sola" in testo_pub),
            ("pubblica: diario e decisioni presenti", 'id="v-doc-decisioni"' in testo_pub),
        ]
        for nome, ok in attese:
            print(("passa   " if ok else "NON PASSA ") + nome)
            if not ok:
                errori.append(nome)
    return 0 if not errori else 1


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--prova":
        sys.exit(prova())
    argomenti = sys.argv[1:]
    modo, uscita, comune, giochi = "locale", None, "", []
    if "--elenco" in argomenti:            # i giochi del sito, per il menu in alto: [{"nome": ..., "indirizzo": ...}]
        i = argomenti.index("--elenco")
        with open(argomenti[i + 1], encoding="utf-8") as f:
            giochi = json.load(f)
        del argomenti[i:i + 2]
    if "--comune" in argomenti:
        i = argomenti.index("--comune")
        comune = argomenti[i + 1].rstrip("/") if i + 1 < len(argomenti) else ""
        del argomenti[i:i + 2]
    if "--web" in argomenti:
        argomenti.remove("--web"); modo = "web"
    if "--pubblica" in argomenti:
        i = argomenti.index("--pubblica")
        uscita = argomenti[i + 1] if i + 1 < len(argomenti) else None
        del argomenti[i:i + 2]; modo = "pubblica"
    if len(argomenti) != 1 or not os.path.isdir(os.path.join(argomenti[0], "00_design")) or (modo == "pubblica" and not uscita):
        print(__doc__)
        sys.exit(2)
    try:
        pagina, elenco = scrivi(argomenti[0], modo, uscita, comune, giochi)
    except RuntimeError as err:
        print(f"Bacheca non scritta: {err}")
        sys.exit(2)
    avvisi = sum(len(s["avvisi"]) for s in elenco)
    nota = "" if Image or modo == "pubblica" else " — Pillow assente: immagini copiate senza ridurle"
    if modo == "web":
        nota += ", versioni web aggiornate in web/"
    if modo == "pubblica":
        spese = spese_nei_testi(argomenti[0])
        if spese:
            nota += f", {len(spese)} righe dei testi pubblici nominano crediti o soldi (vanno solo in COSTI.csv)"
            for rel, n, estratto in spese[:30]:
                print(f"  spesa nel testo: {rel}:{n}: ...{estratto}...")
    if modo == "pubblica" and vetrina.AVVISI:
        nota += f", vetrina da completare ({len(vetrina.AVVISI)})"
        for x in vetrina.AVVISI:
            print(f"  vetrina: {x}")
    if modo == "pubblica" and SENZA_WEB:
        nota += f", {len(SENZA_WEB)} immagini senza versione web lasciate fuori (si fanno con --web al cancello verde)"
        for x in SENZA_WEB[:20]:
            print(f"  senza versione web: {x}")
    print(f"Bacheca{' pubblica' if modo == 'pubblica' else ''}: {pagina} ({len(elenco)} asset, {avvisi} cose da sistemare){nota}")
