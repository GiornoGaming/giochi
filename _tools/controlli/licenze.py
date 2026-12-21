"""
Controllo "licenze" del repository di un gioco (regola 10, _docs/PUBBLICAZIONE.md, 3).

    python _tools/controlli/licenze.py <radice del repository del gioco>
    python _tools/controlli/licenze.py --prova

Blocca:
  - LICENSE, LICENSE-ASSETS, ATTRIBUZIONI.md o 00_design/TERZI.md mancanti;
  - file di contenuti di terzi non ridistribuibili nel repository: cartelle Fab, Megascans, MSPresets,
    StarterContent, Mannequin di Epic dentro una cartella Content/;
  - file o cartelle elencati in TERZI.md (colonna "Cartella in Content/", o percorso dalla radice del gioco);
  - file ricavati da un pacchetto Fab Standard secondo un elenco FONTI_LICENZE*.md, anche se rinominati e
    in qualunque formato (il .wav e il .uasset importato);
  - file CC BY di quegli elenchi il cui link non compare in ATTRIBUZIONI.md.
Avvisa:
  - cartella di TERZI.md che non compare nel .gitignore del gioco;
  - contenuti dei modelli di Epic (ThirdPerson, FirstPerson, LevelPrototyping, ...): da verificare a mano;
  - METODO.txt mancante.
"""
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repository import Esito, file_del_repository, principale, repository_di_prova  # noqa: E402

OBBLIGATORI = ["LICENSE", "LICENSE-ASSETS", "ATTRIBUZIONI.md", "00_design/TERZI.md"]
TERZI_NOTI = re.compile(r"(^|/)Content/(Fab|Megascans|MSPresets|StarterContent|Characters/Mannequins?|Characters/Mannequin_UE4|Mannequin)(/|$)", re.I)
DA_VERIFICARE = re.compile(r"(^|/)Content/(ThirdPerson|FirstPerson|TopDown|Vehicle|LevelPrototyping|Input|Variant_[A-Za-z]+)(/|$)")


def cartelle_terzi(testo):
    """Valori della colonna 'Cartella in Content/' di TERZI.md (senza apici, senza segnaposto)."""
    cartelle, colonna = [], None
    for riga in testo.splitlines():
        if not riga.strip().startswith("|"):
            colonna = None
            continue
        celle = [c.strip() for c in riga.strip().strip("|").split("|")]
        if colonna is None:
            colonna = next((i for i, c in enumerate(celle) if c.lower().startswith("cartella")), -1)
            continue
        if colonna < 0 or colonna >= len(celle) or set(celle[colonna]) <= set("-: "):
            continue
        for valore in celle[colonna].split(","):
            valore = valore.strip("` ").replace("\\", "/").strip("/")
            if valore and not valore.startswith("_") and " " not in valore:
                cartelle.append(valore)
    return cartelle


def nomi_file(cella):
    """Nomi senza estensione dei file scritti tra apici: `sfx/passo_01..03` -> passo_01, passo_02, passo_03."""
    nomi = []
    for valore in re.findall(r"`([^`]+)`", cella):
        nome = valore.replace("\\", "/").rsplit("/", 1)[-1]
        m = re.match(r"^(.*?)(\d+)\.\.(\d+)$", nome)
        if m:
            nomi += [f"{m.group(1)}{n:0{len(m.group(2))}d}" for n in range(int(m.group(2)), int(m.group(3)) + 1)]
        else:
            nomi.append(re.sub(r"\.[A-Za-z0-9]{2,6}$", "", nome))
    return nomi


def fonti(testo):
    """[(nomi dei file, licenza, link)] dalle tabelle di un FONTI_LICENZE.md; 'come sopra' ripete la riga prima."""
    righe, colonna, prima = [], None, ("", "")
    for riga in testo.splitlines():
        if not riga.strip().startswith("|"):
            colonna = None
            continue
        celle = [c.strip() for c in riga.strip().strip("|").split("|")]
        if colonna is None:
            colonna = next((i for i, c in enumerate(celle) if c.lower().startswith("licenza")), -1)
            prima = ("", "")
            continue
        if colonna < 0 or colonna >= len(celle) or set(celle[colonna]) <= set("-: "):
            continue
        link = re.search(r"https?://[^\s|)>]+", riga)
        licenza, link = celle[colonna], link.group(0) if link else ""
        if licenza.lower().startswith("come sopra"):
            licenza, link = prima[0], link or prima[1]
        prima = (licenza, link)
        righe.append((nomi_file(celle[0]), licenza, link))
    return righe


def controlla_fonti(cartella, file, esito):
    per_nome = {}
    for f in file:
        if not f.startswith("web/"):
            per_nome.setdefault(f.rsplit("/", 1)[-1].rsplit(".", 1)[0], []).append(f)
    p = os.path.join(cartella, "ATTRIBUZIONI.md")
    crediti = open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
    for elenco in [f for f in file if re.search(r"(^|/)FONTI_LICENZE[^/]*\.md$", f)]:
        for nomi, licenza, link in fonti(open(os.path.join(cartella, elenco), encoding="utf-8").read()):
            dentro = [f for n in nomi for f in per_nome.get(n, [])]
            if not dentro:
                continue
            if re.search(r"fab standard|standard fab|licenza standard", licenza, re.I):
                esito.blocco(f"{len(dentro)} file ricavati da un pacchetto Fab Standard secondo {elenco} (es. {dentro[0]}): "
                             "fuori dal repository, elencati in TERZI.md")
            elif re.search(r"cc[ -]by", licenza, re.I) and (not link or link not in crediti):
                esito.blocco(f"{len(dentro)} file CC BY senza credito in ATTRIBUZIONI.md secondo {elenco} (es. {dentro[0]}, {link or 'manca il link'})")


def controlla(cartella, _opzioni=()):
    esito = Esito("licenze")
    file = file_del_repository(cartella)
    presenti = set(file)
    for f in OBBLIGATORI:
        if f not in presenti:
            esito.blocco(f"{f} manca (si copia da _template/)")
    if "METODO.txt" not in presenti:
        esito.avviso("METODO.txt manca: non si sa con quale versione del metodo e' stato provato il gioco")

    terzi = []
    p_terzi = os.path.join(cartella, "00_design", "TERZI.md")
    if os.path.isfile(p_terzi):
        terzi = cartelle_terzi(open(p_terzi, encoding="utf-8").read())
    gitignore = open(os.path.join(cartella, ".gitignore"), encoding="utf-8").read() if os.path.isfile(os.path.join(cartella, ".gitignore")) else ""
    for c in terzi:
        dentro = [f for f in file if any(f"/Content/{c}{x}" in f"/{f}" or f.startswith(c + x) for x in "/.")]
        if dentro:
            esito.blocco(f"{len(dentro)} file in {c}, elencato in TERZI.md come contenuto di terzi (es. {dentro[0]})")
        if c not in gitignore:
            esito.avviso(f"{c} e' in TERZI.md ma non nel .gitignore: aggiungi la riga")
    controlla_fonti(cartella, file, esito)

    noti, verifica = {}, {}
    for f in file:
        m = TERZI_NOTI.search(f)
        if m:
            noti.setdefault(m.group(2), []).append(f)
            continue
        m = DA_VERIFICARE.search(f)
        if m:
            verifica.setdefault(m.group(2), []).append(f)
    for nome, lista in sorted(noti.items()):
        esito.blocco(f"{len(lista)} file in Content/{nome}/: contenuti di terzi non ridistribuibili (es. {lista[0]}). "
                     "Fuori dal repository, elencati in TERZI.md")
    for nome, lista in sorted(verifica.items()):
        esito.avviso(f"{len(lista)} file in Content/{nome}/: contenuti dei modelli di Epic, licenza da verificare a mano")
    return esito.chiudi(f"{len(file)} file, {len(terzi)} cartelle in TERZI.md")


def prova():
    from contextlib import redirect_stdout
    import io
    errori = []
    terzi = ("| Asset | Fonte (link) | Licenza | Versione o data | Cartella in `Content/` | Usato da |\n|---|---|---|---|---|---|\n"
             "| Faro | https://www.fab.com/x | Fab Standard | 2026-12 | `OldWest` | scena |\n")
    base = {"LICENSE": "MIT\n", "LICENSE-ASSETS": "CC BY 4.0\n", "ATTRIBUZIONI.md": "# Attribuzioni\n", "METODO.txt": "metodo-2026.12.1\n",
            "00_design/TERZI.md": terzi, "07_progetti/unreal/Gioco/Content/Gioco/SM_Sedia.uasset": b"\0"}
    with tempfile.TemporaryDirectory() as t:
        buono = repository_di_prova(os.path.join(t, "buono"), {**base, "07_progetti/unreal/Gioco/Content/OldWest/SM_Casa.uasset": b"\0",
                                                              "07_progetti/unreal/Gioco/Content/Fab/SM_Roccia.uasset": b"\0"},
                                    gitignore="07_progetti/unreal/Gioco/Content/OldWest/\n07_progetti/unreal/Gioco/Content/Fab/\n")
        senza = {k: v for k, v in base.items() if k not in ("LICENSE", "00_design/TERZI.md")}
        cattivo = repository_di_prova(os.path.join(t, "cattivo"), {**senza,
                                      "07_progetti/unreal/Gioco/Content/Megascans/3D/roccia.uasset": b"\0",
                                      "07_progetti/unreal/Gioco/Content/Characters/Mannequins/SKM_Manny.uasset": b"\0",
                                      "07_progetti/unreal/Gioco/Content/StarterContent/Props/SM_Chair.uasset": b"\0"})
        terzi_dentro = repository_di_prova(os.path.join(t, "terzi_dentro"), {**base, "07_progetti/unreal/Gioco/Content/OldWest/SM_Casa.uasset": b"\0"})
        elenco = ("| File | Sorgente | Licenza |\n|---|---|---|\n| `sfx/tuono_01..02` | https://www.fab.com/t | CC-BY 4.0 |\n"
                  "| `sfx/vento` | https://www.fab.com/v | Licenza standard Fab |\n| `sfx/porta_01..02` | stesso pacchetto | come sopra |\n"
                  "| `sfx/mare` | https://opengameart.org/m | CC0 |\n")
        onde = "07_progetti/unreal/Gioco/Content/Gioco/Audio/"
        liberi = {**base, "06_audio/FONTI_LICENZE.md": elenco, onde + "tuono_02.uasset": b"\0", onde + "mare.uasset": b"\0"}
        suoni_ok = repository_di_prova(os.path.join(t, "suoni_ok"), {**liberi, "ATTRIBUZIONI.md": "https://www.fab.com/t\n"})
        suoni_no = repository_di_prova(os.path.join(t, "suoni_no"), {**liberi, "06_audio/sfx/vento.wav": b"\0", onde + "porta_02.uasset": b"\0"})
        voce = terzi.replace("`OldWest`", "`Gioco/VFX/NS_Pioggia`, `02_modelli/props/lanterna`")
        singoli = repository_di_prova(os.path.join(t, "singoli"), {**base, "00_design/TERZI.md": voce,
                                      "07_progetti/unreal/Gioco/Content/Gioco/VFX/NS_Pioggia.uasset": b"\0", "02_modelli/props/lanterna/SM_L.fbx": b"\0"})
        for nome, cartella, attesi in (("buono", buono, 0), ("cattivo", cattivo, 5), ("cartella di TERZI.md nel repository", terzi_dentro, 1),
                                       ("suoni liberi con i crediti", suoni_ok, 0), ("suoni Fab rinominati e CC BY senza credito", suoni_no, 3),
                                       ("file singolo e cartella fuori da Content in TERZI.md", singoli, 2)):
            uscita = io.StringIO()
            with redirect_stdout(uscita):
                codice = controlla(cartella)
            blocchi = [r for r in uscita.getvalue().splitlines() if r.startswith("BLOCCO")]
            ok = (codice == 0) if attesi == 0 else (codice == 1 and len(blocchi) == attesi)
            print(("passa   " if ok else "NON PASSA ") + f"caso {nome}: codice {codice}, {len(blocchi)} blocchi (attesi {attesi})")
            if not ok:
                errori.append(nome)
                print(uscita.getvalue())
    return 1 if errori else 0


if __name__ == "__main__":
    principale(controlla, prova, __doc__)
