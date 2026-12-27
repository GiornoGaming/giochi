"""
Genera un'immagine di concept per un gioco con Nano Banana (API Gemini),
usando come memoria la bibbia del gioco su disco.

Cosa fa a ogni chiamata:
- allega tutte le immagini approvate in <gioco>/01_concept/_bibbia/ (piu' quelle passate con --ref)
- antepone al prompt il "Blocco di prompt fisso" di STYLE_BIBLE.md, se e' stato scritto
- salva in <gioco>/01_concept/<tipo>/<nome>_itNN.png (iterazione automatica, CONVENZIONI.md)
- aggiunge una voce in <gioco>/01_concept/PROMPT_LOG.md

Uso:
    python concept.py <cartella_gioco> <nome_file> "<prompt>" [--tipo esplorazione] [--ref img ...]
                      [--formato 16:9] [--risoluzione 4K] [--modello ID] [--senza-bibbia]
    python concept.py --modelli        elenca i modelli immagine disponibili con la chiave

Chiave API: la tua, nella variabile d'ambiente GEMINI_API_KEY. Se manca, dal file indicato in
_tools/macchina.json ("file_chiave_gemini"), fuori dal repository. Nessuna chiave di riserva: ognuno usa la propria.
La chiave non va mai scritta dentro il repository.
Solo libreria standard: nessun pacchetto da installare.
"""

import argparse
import base64
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request

MODELLO_PREDEFINITO = "gemini-nano-banana-3"
BASE = "https://generativelanguage.googleapis.com/v1beta"
MACCHINA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "macchina.json")
MAX_RIFERIMENTI = 14
RISOLUZIONI = ["1K", "2K", "4K"]  # lato lungo circa 1024, 2048, 4096 px; senza parametro l'API usa 1K
# Prezzi indicativi (USD per milione di token: ingresso, immagine, ragionamento), solo per la stima a schermo
PREZZI = {
    "gemini-nano-banana-3": (1.5, 30.0, 7.5),
    "gemini-3-pro-image": (2.0, 120.0, 12.0),
}
TIPI = ["esplorazione", "personaggi", "ambienti", "props", "ui"]
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def leggi_chiave():
    chiave = os.environ.get("GEMINI_API_KEY")
    if chiave:
        return chiave.strip()
    # Riserva: un file fuori dal repository, indicato in _tools/macchina.json ("file_chiave_gemini").
    file_chiave = ""
    if os.path.isfile(MACCHINA):
        with open(MACCHINA, encoding="utf-8") as f:
            file_chiave = json.load(f).get("file_chiave_gemini", "")
    if file_chiave and os.path.isfile(file_chiave):
        with open(file_chiave, encoding="utf-8", errors="ignore") as f:
            trovata = re.search(r"AIza[0-9A-Za-z_\-]{30,}", f.read())
        if trovata:
            return trovata.group(0)
    sys.exit("Chiave non trovata: imposta la variabile d'ambiente GEMINI_API_KEY, "
             "oppure indica un file fuori dal repository in _tools/macchina.json (vedi AVVIO.md).")


def chiama(url, chiave, corpo=None):
    richiesta = urllib.request.Request(
        url,
        data=json.dumps(corpo).encode("utf-8") if corpo is not None else None,
        headers={"Content-Type": "application/json", "x-goog-api-key": chiave},
        method="POST" if corpo is not None else "GET",
    )
    try:
        with urllib.request.urlopen(richiesta, timeout=300) as risposta:
            return json.loads(risposta.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        sys.exit(f"Errore HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:800]}")


def elenca_modelli(chiave):
    dati = chiama(f"{BASE}/models?pageSize=200", chiave)
    for m in dati.get("models", []):
        nome = m.get("name", "").replace("models/", "")
        if "image" in nome or "banana" in nome:
            print(nome)


def parte_immagine(percorso):
    est = os.path.splitext(percorso)[1].lower()
    if est not in MIME:
        sys.exit(f"Formato non gestito: {percorso}")
    with open(percorso, "rb") as f:
        dati = base64.b64encode(f.read()).decode("ascii")
    return {"inline_data": {"mime_type": MIME[est], "data": dati}}


def blocco_fisso(concept_dir):
    """Testo del 'Blocco di prompt fisso' in STYLE_BIBLE.md, se compilato."""
    bibbia = os.path.join(concept_dir, "STYLE_BIBLE.md")
    if not os.path.isfile(bibbia):
        return ""
    with open(bibbia, encoding="utf-8") as f:
        testo = f.read()
    m = re.search(r"## Blocco di prompt fisso.*?```\w*\n(.*?)```", testo, re.S)
    if not m:
        return ""
    blocco = m.group(1).strip()
    return "" if blocco.startswith("_") else blocco


def prossimo_file(cartella, nome):
    os.makedirs(cartella, exist_ok=True)
    # Iterazioni _it01, _it02... (CONVENZIONI.md); i vecchi _v### contano, cosi' la numerazione prosegue.
    versioni = [
        int(m.group(1))
        for f in os.listdir(cartella)
        if (m := re.fullmatch(re.escape(nome) + r"_(?:it|v)(\d{2,3})\.png", f))
    ]
    return os.path.join(cartella, f"{nome}_it{max(versioni, default=0) + 1:02d}.png")


def scrivi_log(concept_dir, file_rel, modello, riferimenti, prompt):
    log = os.path.join(concept_dir, "PROMPT_LOG.md")
    voce = (
        f"### {datetime.date.today().isoformat()} — {file_rel}\n"
        f"- Modello: {modello}\n"
        f"- Riferimenti inviati: {', '.join(riferimenti) if riferimenti else 'nessuno'}\n"
        f"- Prompt: {prompt}\n"
        f"- Esito: da valutare\n\n"
    )
    testo = ""
    if os.path.isfile(log):
        with open(log, encoding="utf-8") as f:
            testo = f.read()
    # la piu' recente in alto: subito dopo il blocco "Modello di voce"
    m = re.search(r"## Modello di voce\s*```.*?```\s*", testo, re.S)
    if m:
        testo = testo[: m.end()].rstrip("\n") + "\n\n" + voce + testo[m.end():]
    else:
        testo = testo.rstrip("\n") + "\n\n" + voce
    with open(log, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)


def stampa_costo(uso, modello):
    """Stima del costo dalla risposta (token contati dall'API, prezzi in testa al file)."""
    if not uso:
        return
    ingresso = uso.get("promptTokenCount", 0)
    uscita = uso.get("candidatesTokenCount", 0)
    pensiero = uso.get("thoughtsTokenCount", 0)
    if modello in PREZZI:
        p_ingresso, p_immagine, p_ragionamento = PREZZI[modello]
        costo = (ingresso * p_ingresso + uscita * p_immagine + pensiero * p_ragionamento) / 1e6
        stima = f"Costo stimato: {costo:.3f} USD"
    else:
        stima = "Costo non stimato: prezzi di questo modello non in PREZZI"
    print(f"Token: ingresso {ingresso}, uscita {uscita}, ragionamento {pensiero}. {stima}")


def percorso_breve(file, base):
    """Percorso relativo per il registro; assoluto se il file sta su un altro disco (relpath li' fallisce)."""
    try:
        return os.path.relpath(file, base).replace("\\", "/")
    except ValueError:
        return os.path.abspath(file).replace("\\", "/")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("gioco", nargs="?", help="Cartella del gioco")
    p.add_argument("nome", nargs="?", help="Nome file in snake_case, senza versione ed estensione")
    p.add_argument("prompt", nargs="?", help="Prompt (in inglese rende meglio)")
    p.add_argument("--tipo", default="esplorazione", choices=TIPI)
    p.add_argument("--ref", nargs="*", default=[], help="Riferimenti in piu' oltre alla bibbia")
    p.add_argument("--formato", default=None, help="Proporzioni, es. 16:9, 1:1, 3:4")
    p.add_argument("--risoluzione", default=None, choices=RISOLUZIONI,
                   help="Risoluzione dell'immagine (1K, 2K, 4K). 4K e' la massima")
    p.add_argument("--modello", default=MODELLO_PREDEFINITO)
    p.add_argument("--senza-bibbia", action="store_true", help="Non allegare le immagini di _bibbia")
    p.add_argument("--modelli", action="store_true", help="Elenca i modelli immagine disponibili")
    a = p.parse_args()

    chiave = leggi_chiave()
    if a.modelli:
        elenca_modelli(chiave)
        return
    if not (a.gioco and a.nome and a.prompt):
        p.error("servono: cartella del gioco, nome file, prompt")
    if not re.fullmatch(r"[a-z0-9_]+", a.nome):
        p.error("nome file: solo minuscole, cifre e underscore")

    concept_dir = os.path.join(os.path.abspath(a.gioco), "01_concept")
    if not os.path.isdir(concept_dir):
        sys.exit(f"Non trovo {concept_dir}")

    riferimenti = []
    bibbia_dir = os.path.join(concept_dir, "_bibbia")
    if not a.senza_bibbia and os.path.isdir(bibbia_dir):
        riferimenti += sorted(
            os.path.join(bibbia_dir, f)
            for f in os.listdir(bibbia_dir)
            if os.path.splitext(f)[1].lower() in MIME
        )
    riferimenti += [os.path.abspath(r) for r in a.ref]
    if len(riferimenti) > MAX_RIFERIMENTI:
        sys.exit(f"Troppi riferimenti ({len(riferimenti)}): il massimo e' {MAX_RIFERIMENTI}.")

    # --senza-bibbia toglie anche il blocco di stile: serve per provare uno stile diverso da quello del gioco
    fisso = "" if a.senza_bibbia else blocco_fisso(concept_dir)
    prompt = f"{fisso}\n\n{a.prompt}" if fisso else a.prompt

    # immagini prima del testo: il modello le tratta come contesto fisso
    parti = [parte_immagine(r) for r in riferimenti] + [{"text": prompt}]
    config = {"responseModalities": ["IMAGE"], "candidateCount": 1}
    immagine = {}
    if a.formato:
        immagine["aspectRatio"] = a.formato
    if a.risoluzione:
        immagine["imageSize"] = a.risoluzione
    if immagine:
        config["imageConfig"] = immagine
    dati = chiama(
        f"{BASE}/models/{a.modello}:generateContent",
        chiave,
        {"contents": [{"parts": parti}], "generationConfig": config},
    )

    for cand in dati.get("candidates", []):
        for parte in cand.get("content", {}).get("parts", []):
            if "inlineData" in parte:
                uscita = prossimo_file(os.path.join(concept_dir, a.tipo), a.nome)
                with open(uscita, "wb") as f:
                    f.write(base64.b64decode(parte["inlineData"]["data"]))
                file_rel = os.path.relpath(uscita, concept_dir).replace("\\", "/")
                nomi_ref = [percorso_breve(r, concept_dir) for r in riferimenti]
                scrivi_log(concept_dir, file_rel, a.modello, nomi_ref, a.prompt)
                print(f"Salvato: {uscita}")
                print(f"Riferimenti inviati: {len(riferimenti)}")
                stampa_costo(dati.get("usageMetadata", {}), a.modello)
                return
            if "text" in parte:
                print(f"Testo dal modello: {parte['text'][:400]}")
    sys.exit(f"Nessuna immagine restituita: {json.dumps(dati)[:600]}")


if __name__ == "__main__":
    main()
