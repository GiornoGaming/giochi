"""
Controllo "licenze" del repository di un gioco (regola 10, _docs/PUBBLICAZIONE.md, 3).

    python _tools/controlli/licenze.py <radice del repository del gioco>
    python _tools/controlli/licenze.py --prova

Blocca:
  - LICENSE, LICENSE-ASSETS, ATTRIBUZIONI.md o 00_design/TERZI.md mancanti;
  - file di contenuti di terzi non ridistribuibili nel repository: cartelle Fab, Megascans, MSPresets,
    StarterContent, Mannequin di Epic dentro una cartella Content/;
  - file dentro una cartella elencata in TERZI.md (colonna "Cartella in Content/").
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
        dentro = [f for f in file if f"/Content/{c}/" in f"/{f}" or f.startswith(c + "/")]
        if dentro:
            esito.blocco(f"{len(dentro)} file in Content/{c}/, elencata in TERZI.md come contenuto di terzi (es. {dentro[0]})")
        if c not in gitignore:
            esito.avviso(f"Content/{c}/ e' in TERZI.md ma non nel .gitignore: aggiungi la riga della cartella")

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
        for nome, cartella, attesi in (("buono", buono, 0), ("cattivo", cattivo, 5), ("cartella di TERZI.md nel repository", terzi_dentro, 1)):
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
