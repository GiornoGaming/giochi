"""
Prima schermata, stile e parole della bacheca PUBBLICA (_docs/PUBBLICAZIONE.md, 6). La usa _tools/bacheca.py con --pubblica;
la bacheca locale non cambia. Chi arriva dal canale vede il gioco: immagine, storia, a che punto siamo, come partecipare.
I dati stanno in <gioco>/00_design/vetrina.json (campi in _docs/CONVENZIONI.md, "Vetrina del gioco"). Se manca o e'
rotta la pagina si scrive lo stesso, con il nome del gioco e un avviso.
Logo e font del canale non stanno qui: li mette il sito in una cartella comune (--comune ../comune). Senza, il nome
del canale e' scritto e il carattere e' quello di sistema.
"""
import html
import json
import os
import re

FILE = "00_design/vetrina.json"
AVVISI = []
SENZA_FRASE = "La storia del gioco arriva presto: la scegliamo insieme in diretta."


def e(t):
    return html.escape(str(t), quote=True)


def leggi(gioco, nome):
    """Vetrina normalizzata: ogni campo c'e' sempre, gli errori finiscono in AVVISI."""
    AVVISI.clear()
    dati, p = {}, os.path.join(gioco, *FILE.split("/"))
    if not os.path.isfile(p):
        AVVISI.append(f"manca {FILE}")
    else:
        try:
            with open(p, encoding="utf-8") as f:
                dati = json.load(f)
            if not isinstance(dati, dict):
                raise ValueError("non e' un oggetto")
        except ValueError as err:
            AVVISI.append(f"{FILE} non si legge: {err}")
            dati = {}
    v = {k: str(dati.get(k) or "") for k in ("nome", "tag", "frase", "racconto", "repository")}
    v["nome"] = v["nome"] or nome
    if dati and not v["frase"]:
        AVVISI.append("frase vuota")
    if v["repository"] and not v["repository"].startswith("https://github.com/"):
        AVVISI.append("repository: serve un indirizzo https://github.com/...")
        v["repository"] = ""
    for k in ("copertina", "disegno", "in_gioco"):
        v[k] = immagine(dati.get(k), k)
    for k in ("fatto", "in_corso"):
        voci = dati.get(k)
        v[k] = [{"nome": str(x.get("nome") or ""), "testo": str(x.get("testo") or ""), "asset": str(x.get("asset") or ""),
                 "immagine": immagine(x.get("immagine"), f"{k}: {x.get('nome')}")}
                for x in (voci if isinstance(voci, list) else []) if isinstance(x, dict) and x.get("nome")]
    return v


def immagine(dato, dove):
    """"percorso" oppure {"file", "ritaglio": [sinistra, alto, destra, basso] in pixel, "posizione": "x% y%"}."""
    if not dato:
        return None
    d = {"file": dato} if isinstance(dato, str) else dict(dato) if isinstance(dato, dict) else {}
    f = str(d.get("file") or "").replace("\\", "/")
    if not f or f.startswith("/") or ":" in f or ".." in f.split("/"):
        AVVISI.append(f"{dove}: percorso non valido, serve relativo al gioco")
        return None
    r = d.get("ritaglio")
    r = r if isinstance(r, list) and len(r) == 4 and all(isinstance(n, int) and n >= 0 for n in r) else None
    pos = str(d.get("posizione") or "50% 50%").split()
    if not (len(pos) == 2 and all(x.endswith("%") and x[:-1].isdigit() for x in pos)):
        pos = ["50%", "50%"]
    return {"file": f, "ritaglio": r, "posizione": " ".join(pos)}


def immagini(v):
    return [x for x in [v["copertina"], v["disegno"], v["in_gioco"]] + [c["immagine"] for c in v["fatto"] + v["in_corso"]] if x]


def pagina(v, foto, ancora_di, guida=""):
    """foto(immagine) -> percorso nel sito o None; ancora_di(codice) -> ancora della scheda o None."""
    def img(d, alt):
        src = foto(d) if d else None
        return f'<img src="{e(src)}" alt="{e(alt)}" style="object-position:{e(d["posizione"])}">' if src else ""

    def carte(titolo, voci):
        righe = ""
        for c in voci:
            a = ancora_di(c["asset"]) if c["asset"] else None
            if c["asset"] and not a:
                AVVISI.append(f"{c['nome']}: asset {c['asset']} non trovato")
            im = img(c["immagine"], "")
            capo, coda = (f'<a class="carta{"" if im else " nuda"}" href="#{e(a)}">', "</a>") if a else (f'<div class="carta{"" if im else " nuda"}">', "</div>")
            righe += f'{capo}{im}<div><h3>{e(c["nome"])}</h3><p>{e(c["testo"])}</p></div>{coda}'
        return f"<div><h2>{titolo}</h2>{righe}</div>" if righe else ""

    eroe = img(v["copertina"], f'{v["nome"]}: immagine del gioco')
    prima, dopo = img(v["disegno"], "Il disegno di partenza"), img(v["in_gioco"], "Lo stesso posto nel gioco")
    confronto = (f'<h2>Dal disegno al gioco</h2><div class="confronto"><figure>{prima}<figcaption>Il disegno da cui siamo partiti</figcaption></figure>'
                 f'<figure>{dopo}<figcaption>Nel gioco, oggi</figcaption></figure></div>') if prima and dopo else ""
    colonne = carte("Già nel gioco", v["fatto"]) + carte("Ci stiamo lavorando", v["in_corso"])
    etich = f'<span class="etich">{e(v["tag"])}</span>' if v["tag"] else ""
    return (f'<div class="gg inizio">{f"""<div class="eroe">{eroe}</div>""" if eroe else ""}'
            f'<div class="testo"><div>{etich}<h1>{e(v["nome"])}</h1></div><div><p class="fr">{e(v["frase"] or SENZA_FRASE)}</p>'
            f'{f"<p>{e(v["racconto"])}</p>" if v["racconto"] else ""}'
            '<div class="bots"><button class="bot" data-vai="partecipa">Partecipa</button><a class="bot vu" href="#concept-personaggi">Guarda i disegni</a></div></div></div>'
            f'{confronto}{f"""<div class="colonne">{colonne}</div>""" if colonne else ""}'
            f'<div id="partecipa"><h2>Come si partecipa</h2>{partecipa(v["repository"], guida)}</div></div>')


def partecipa(repository="", guida=""):
    """guida: indirizzo della pagina "Come si partecipa" del sito (game-sito, partecipa.py)."""
    link = f' <a href="{e(repository)}">Ecco dove</a>.' if repository else ""
    return ('<div class="tre">'
            "<div class=\"bl\"><h3>Scegliete con me</h3><p>In diretta decidiamo l'idea, i disegni dei personaggi e degli ambienti. Bastano la chat e un'opinione.</p></div>"
            '<div class="ar"><h3>Proviamo insieme</h3><p>Ogni pezzo nuovo finisce subito nel gioco e lo proviamo in diretta. Se qualcosa non va me lo dite, e si rifà.</p></div>'
            f"<div class=\"ro\"><h3>Costruite un pezzo</h3><p>Un disegno, un modello, un suono, un po' di codice: lo fate con i vostri strumenti, anche a mano, e lo proponete su GitHub.{link}</p></div></div>"
            + (f'<div class="bots" style="margin-top:32px"><a class="bot" href="{e(guida)}">Come si fa, passo per passo</a></div>' if guida else ""))


def marchio(nome, comune, giochi=(), aperto=""):
    """Logo e nome del gioco; con l'elenco dei giochi del sito il nome diventa il menu per cambiare gioco."""
    logo = f'<img src="{e(comune)}/logo.svg" alt="GiornoGaming">' if comune else "GiornoGaming"
    titolo = f"<h1>{e(nome)}</h1>"
    giochi = [g for g in giochi if re.fullmatch(r"[a-z0-9-]+", g["indirizzo"])]
    if giochi:
        voci = "".join(f'<a href="../{g["indirizzo"]}/"{" aria-current=" + chr(34) + "page" + chr(34) if g["indirizzo"] == aperto else ""}>{e(g["nome"])}</a>' for g in giochi)
        titolo = (f'<details class="giochi"><summary title="Cambia gioco">{titolo}</summary>'
                  f'<nav aria-label="Cambia gioco">{voci}<a class="casa" href="../">Tutti i giochi</a></nav></details>')
    return (f'<div class="marchio"><a href="../" aria-label="Tutti i giochi">{logo}</a>{titolo}</div>'
            '<button class="apri" aria-expanded="false">Menu del gioco</button>')


# Parole per chi non conosce la pipeline: (com'e' nella bacheca locale, com'e' in pubblico)
PAROLE = [(f'<span class="nome">{a}</span>', f'<span class="nome">{b}</span>') for a, b in (
    ("Panoramica", "Il gioco"), ("Design (GDD)", "Il progetto"), ("Style bible", "Lo stile"), ("Prop", "Oggetti"),
    ("Tutti gli asset", "Tutti i pezzi"), ("Cancelli", "Controlli"))] + [(f'<div class="etic">{a}</div>', f'<div class="etic">{b}</div>') for a, b in (
        ("Concept", "Disegni"), ("Produzione", "I pezzi del gioco"), ("Qualità", "Dietro le quinte"))] + [(f"<h2>{a}</h2>", f"<h2>{b}</h2>") for a, b in (
            ("Panoramica", "Stato dei lavori"), ("Design (GDD)", "Il progetto"), ("Style bible", "Lo stile"), ("Asset", "I pezzi del gioco"),
            ("Cancelli", "Controlli"), ("Concept · Prop", "Disegni · Oggetti"))] + [
    ("<h2>Concept · ", "<h2>Disegni · "), (">tutti i prop<", ">tutti gli oggetti<"), ("Cerca un asset", "Cerca un pezzo"), ("← Tutti gli asset<", "← Tutti i pezzi<"),
    ("<h3>Aspettano l'utente</h3>", "<h3>Aspettano una decisione</h3>"), ("<h3>Ultimi cancelli</h3>", "<h3>Ultimi controlli</h3>"),
    ("<b>Attendono l&#x27;utente</b>", "<b>Aspettano una decisione</b>"), ("<b>Attendono l'utente</b>", "<b>Aspettano una decisione</b>"),
    ("<b>Ok dell'utente</b>", "<b>Ok di Giorno</b>"), ("<b>Cancelli verdi</b>", "<b>Controlli passati</b>"), (">attende l&#x27;utente<", ">aspetta una decisione<"), (">attende l'utente<", ">aspetta una decisione<"),
]


def parole(testo):
    for a, b in PAROLE:
        testo = testo.replace(a, b)
    return testo


def font(comune):
    if not comune:
        return ""
    return "".join(f'@font-face{{font-family:"{f}";font-weight:{p};src:url({comune}/{n}.ttf);font-display:swap}}\n'
                   for f, p, n in (("Geist", 700, "Geist-Bold"), ("Geist", 500, "Geist-Medium"), ("Geist Mono", 400, "GeistMono-Regular")))


# Pezzi comuni alla pagina iniziale del sito e alla prima schermata di un gioco (classe .gg)
BASE = """
:root{color-scheme:dark;--k:#0a0a0a;--w:#f5f5f5;--gr:#c4c4c4;--bl:#0066ff;--or:#ff4500;--pk:#ffb2e5;--sc:#141517;--bd:#33373e}
.gg{font:500 18px/1.55 Geist,system-ui,sans-serif;color:var(--w)}
.gg *{box-sizing:border-box;min-width:0}
.gg h1,.gg h2,.gg h3,.gg p,.gg figure{margin:0}
.gg h1,.gg h2{font-weight:700;line-height:1.04;letter-spacing:-.025em;text-wrap:balance}
.gg h1{font-size:clamp(40px,6.2vw,84px);overflow-wrap:anywhere}.gg h2{font-size:clamp(30px,3.6vw,46px)}
.gg h3{font-size:23px;line-height:1.2;letter-spacing:-.015em}
.gg p{color:var(--gr);text-wrap:pretty}
.gg img{display:block;width:100%;object-fit:cover}
.gg .etich{display:inline-block;font:15px/1 "Geist Mono",Consolas,monospace;letter-spacing:.05em;text-transform:uppercase;padding:8px 11px;background:var(--or);color:#fff}
.gg .bot{display:inline-flex;align-items:center;min-height:50px;padding:0 24px;font:700 18px/1 Geist,system-ui,sans-serif;background:var(--or);color:#fff;border:2px solid var(--or);text-decoration:none;cursor:pointer}
.gg .bot.vu{background:transparent;border-color:var(--bd)}
.gg .bot:hover{background:var(--w);border-color:var(--w);color:var(--k)}
.gg .bots{display:flex;flex-wrap:wrap;gap:12px}
a:focus-visible,button:focus-visible{outline:3px solid var(--bl);outline-offset:3px}
.gg .tre{display:grid;grid-template-columns:repeat(3,1fr);gap:36px}
.gg .tre>div{border-top:4px solid var(--or);padding-top:18px}.gg .tre>.bl{border-color:var(--bl)}.gg .tre>.ro{border-color:var(--pk)}.gg .tre h3{margin-bottom:8px}
"""

STILE = BASE + """
:root{--bg:#0a0a0a;--pan:#0a0a0a;--card:#141517;--soft:#1f2126;--line:#33373e;--ink:#f5f5f5;--muted:#c4c4c4;--dim:#9a9fa6;--acc:#ffb2e5;--acc-bg:#2b2028}
body{font:500 15px/1.55 Geist,system-ui,sans-serif}code,.testa .cod,.imm figcaption,.serie .n{font-family:"Geist Mono",Consolas,monospace}
.pannello,.scheda,.cont,.riassunto,.cerca,.filtri,.tag,.chip,.imm img,.nota,.menu a,.menu summary{border-radius:0}
.marchio a{display:block;margin-bottom:22px;font-weight:700;text-decoration:none}.marchio img{width:128px;display:block}
.marchio h1{font-size:28px;letter-spacing:-.02em;line-height:1.1;overflow-wrap:anywhere}
.giochi{position:relative}.giochi summary{display:flex;align-items:center;justify-content:space-between;gap:10px;cursor:pointer;list-style:none;min-height:44px}
.giochi summary::-webkit-details-marker{display:none}.giochi summary::after{content:"";width:9px;height:9px;border:solid var(--or);border-width:0 3px 3px 0;transform:translateY(-3px) rotate(45deg);flex:none;margin-right:6px}
.giochi[open] summary::after{transform:translateY(3px) rotate(225deg)}.giochi summary:hover h1{color:var(--or)}.giochi summary:focus-visible{outline:3px solid var(--bl)}
.giochi nav{background:var(--sc);border:1px solid var(--bd);margin-top:8px}.marchio .giochi nav a{display:flex;align-items:center;min-height:46px;margin:0;padding:0 14px;font-size:16px;border-left:4px solid transparent}
.marchio .giochi nav a:hover{background:var(--soft)}.marchio .giochi nav a[aria-current]{border-color:var(--or)}.marchio .giochi nav .casa{border-top:1px solid var(--bd);color:var(--gr);font-weight:500}
.menu a{padding:8px}.menu a.attivo{background:var(--or);color:#fff;box-shadow:none}.menu a.attivo .n{color:#fff}.menu a.zero{display:none}
.chip.on{background:var(--or);border-color:var(--or);color:#fff}
code{overflow-wrap:anywhere}.titolo h2{font-size:32px;font-weight:700;letter-spacing:-.02em}.apri{display:none}
.inizio h2{margin:72px 0 24px}.inizio .eroe img{aspect-ratio:16/8.2}
.inizio .testo{display:grid;grid-template-columns:2fr 3fr;gap:40px;margin-top:36px}.inizio .etich{margin-bottom:18px}
.inizio .fr{font-size:24px;line-height:1.35;color:var(--w);margin-bottom:16px}.inizio .bots{margin-top:26px}
.confronto,.colonne{display:grid;grid-template-columns:1fr 1fr;gap:20px}.colonne{gap:0 40px}
.confronto img{aspect-ratio:16/9}.confronto figcaption{margin-top:10px;color:var(--gr);font-size:16px}
.carta{display:grid;grid-template-columns:150px 1fr;gap:20px;align-items:center;background:var(--sc);border:1px solid var(--bd);text-decoration:none;margin-bottom:14px}
.carta.nuda{grid-template-columns:1fr}.carta.nuda>div{padding-left:18px}
a.carta:hover{border-color:var(--or)}.carta img{height:100%;min-height:150px}.carta>div{padding:16px 18px 16px 0}.gg .carta p{font-size:16px;line-height:1.45;margin-top:6px}
@media(max-width:1200px){.colonne{grid-template-columns:1fr}.gg .tre{gap:24px}}
@media(max-width:900px){aside{padding:16px;border-right:0;border-bottom:1px solid var(--line);position:relative;z-index:5;overflow:visible}.titolo{flex-wrap:wrap;gap:4px 16px}.titolo>*,.testa>*{min-width:0;overflow-wrap:anywhere}.testa .tag{white-space:normal}
.marchio{display:flex;align-items:center;justify-content:space-between;gap:16px;border:0;margin:0;padding:0 0 12px}.marchio a{margin:0}.marchio img{width:104px}.marchio h1{font-size:22px}.giochi nav{position:absolute;right:0;top:100%;z-index:5;min-width:220px}
.apri{display:block;width:100%;min-height:46px;background:var(--card);border:1px solid var(--line);color:var(--ink);font:700 16px Geist,system-ui,sans-serif}
aside:not(.aperto)>.cerca,aside:not(.aperto)>.gruppo{display:none}aside.aperto .cerca{margin-top:12px}
.inizio .testo,.confronto,.gg .tre{grid-template-columns:1fr;gap:22px}.inizio h2{margin-top:52px}.carta{grid-template-columns:112px 1fr;gap:16px}.passi{overflow:hidden}}
"""

JS = """
document.querySelectorAll('[data-vai]').forEach(b=>b.onclick=()=>document.getElementById(b.dataset.vai).scrollIntoView({behavior:'smooth'}));
const lato=document.querySelector('aside'),apri=document.querySelector('.apri');
const menuAperto=v=>{lato.classList.toggle('aperto',v);apri.setAttribute('aria-expanded',v)};
apri.onclick=()=>menuAperto(!lato.classList.contains('aperto'));window.addEventListener('hashchange',()=>menuAperto(false));
const giochi=document.querySelector('.giochi');
if(giochi){document.addEventListener('click',ev=>{if(!giochi.contains(ev.target))giochi.open=false});
giochi.addEventListener('keydown',ev=>{if(ev.key==='Escape'){giochi.open=false;giochi.querySelector('summary').focus()}})}
"""
