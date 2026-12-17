"""
Controllo "segreti" (regola 10, _docs/PUBBLICAZIONE.md, 1 e 5): niente dell'utente in un repository.

    python _tools/controlli/segreti.py <radice del repository>
    python _tools/controlli/segreti.py --prova

Guarda i file che andrebbero su GitHub (vedi repository.py) e blocca:
  - file privati: CLAUDE.local.md, macchina.json, .mcp.json, .env, file di chiavi, COSTI.csv;
  - chiavi e token nel contenuto (Google/Gemini, OpenAI e simili, GitHub, Slack, chiavi private);
  - email che non siano private di GitHub o di esempio;
  - percorsi assoluti di una macchina (lettere di disco, cartelle utente). Ammessi i percorsi di sistema
    (C:\\Windows) e quelli d'esempio di _tools/macchina.esempio.json (C:\\Program Files..., C:\\Strumenti,
    C:\\UnrealCampioni); le espressioni regolari come "t:\\s*" non contano.
Si leggono solo i file di testo (niente byte nulli nei primi 8 KB, sotto i 2 MB). Una riga che contiene
"segreti: ok" non si controlla: si usa solo nei casi di prova scritti apposta, con un commento accanto.
"""
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repository import Esito, file_del_repository, principale, repository_di_prova  # noqa: E402

PRIVATI = re.compile(r"(^|/)(CLAUDE\.local\.md|macchina\.json|\.mcp\.json|\.env(\..+)?|credentials\.json|COSTI\.csv"
                     r"|[^/]+\.(key|pem|p12|pfx))$")
ESEMPI_PRIVATI = re.compile(r"\.env\.(example|esempio)$|\.esempio\.")
LICENZE = re.compile(r"(^|/)(LICEN[CS]E|COPYING|NOTICE|OFL|AUTHORS)[^/]*$|(^|/)OFL[_-][^/]*$", re.I)   # email dell'autore dovute
CHIAVI = [
    ("chiave Google (Gemini)", re.compile(r"AIza[0-9A-Za-z_-]{30,}")),
    ("chiave sk- (OpenAI, Anthropic e simili)", re.compile(r"\bsk-[A-Za-z0-9_-]{30,}")),
    ("token GitHub", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})")),
    ("token Slack", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{20,}")),
    ("chiave privata", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("chiave AWS", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
EMAIL_AMMESSE = re.compile(r"@(users\.noreply\.github\.com|example\.(com|org|net)|esempio\.it|github\.com)$|^noreply@", re.I)
PERCORSO = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]+[A-Za-z_$%]|(?<![A-Za-z0-9.])/(Users|home)/[A-Za-z0-9_.-]+")
PERCORSI_AMMESSI = re.compile(r"[Cc]:[\\/]+(Program Files( \(x86\))?|Strumenti|UnrealCampioni|Windows)\b")
ESCAPE_REGEX = re.compile(r"[A-Za-z]:(\\){1,2}[sdwSDWbBn](?![A-Za-z0-9])")   # t:\s*  d:\d{3}: espressioni regolari
SALTA = "segreti: ok"
MAX_BYTE = 2 * 1024 * 1024


def leggi_testo(percorso):
    try:
        if os.path.getsize(percorso) > MAX_BYTE:
            return None
        dati = open(percorso, "rb").read()
    except OSError:
        return None
    if b"\0" in dati[:8192]:
        return None
    return dati.decode("utf-8", "replace")


def controlla(cartella, _opzioni=()):
    esito = Esito("segreti")
    file = file_del_repository(cartella)
    letti = 0
    for rel in file:
        if PRIVATI.search(rel) and not ESEMPI_PRIVATI.search(rel):
            esito.blocco(f"{rel}: file privato, non va nel repository (mettilo nel .gitignore)")
            continue
        testo = leggi_testo(os.path.join(cartella, rel))
        if testo is None:
            continue
        letti += 1
        for n, riga in enumerate(testo.splitlines(), 1):
            if SALTA in riga:
                continue
            for nome, schema in CHIAVI:
                m = schema.search(riga)
                if m:
                    esito.blocco(f"{rel}:{n}: {nome} ({m.group(0)[:8]}...)")
            for m in ([] if LICENZE.search(rel) else EMAIL.finditer(riga)):
                if not EMAIL_AMMESSE.search(m.group(0)):
                    esito.blocco(f"{rel}:{n}: email ({m.group(0)[:3]}...@{m.group(0).split('@')[1]}); usa l'email privata di GitHub")
            for m in PERCORSO.finditer(riga):
                if not PERCORSI_AMMESSI.match(riga, m.start()) and not ESCAPE_REGEX.match(riga, m.start()):
                    esito.blocco(f"{rel}:{n}: percorso di una macchina ({riga[m.start():m.start() + 24].strip()}...); usa <RADICE> o una voce di macchina.json")
    return esito.chiudi(f"{len(file)} file, {letti} di testo letti")


def prova():
    """Caso buono: deve passare. Caso cattivo: ogni tipo di problema deve bloccare."""
    from contextlib import redirect_stdout
    import io
    errori = []
    chiave = "AIza" + "SyA1234567890abcdefghijklmnopqrstuv"   # finta, spezzata per non fermare l'hook di git
    with tempfile.TemporaryDirectory() as t:
        buono = repository_di_prova(os.path.join(t, "buono"), {
            "README.md": "Clona https://github.com/GiornoGaming/giochi e lancia <RADICE>/_tools/avvio.ps1.\n"
                         "Firma: Nome <123+utente@users.noreply.github.com>. Esempio: chi@example.com\n",
            "_tools/macchina.esempio.json": '{"blender": "C:\\\\Program Files\\\\Blender Foundation\\\\blender.exe"}\n',
            ".env.example": "GEMINI_API_KEY=\n",
            "font/OFL_carattere.txt": "Copyright 2010 Autore (autore@dominio.it), with Reserved Font Name\n",  # licenza: email ammessa (segreti: ok nel sorgente)
            "img.png": b"\x89PNG\r\n\x1a\n\0\0" + chiave.encode(),   # binario: non si legge
        })
        cattivo = repository_di_prova(os.path.join(t, "cattivo"), {
            "CLAUDE.local.md": "profilo\n",
            "00_design/COSTI.csv": "data,spesa_usd\n",
            "_tools/macchina.json": "{}\n",
            "concept.py": f'CHIAVE = "{chiave}"\n',
            "DIARIO.md": "Scritto da mario.rossi@gmail.com\n",  # segreti: ok (caso di prova)
            "note.md": "Il file e' in D:\\ai\\GIOCHI\\_sandbox\\Faro e in /Users/mario/Desktop\n",  # segreti: ok (caso di prova)
            "regex.py": 'r"t:\\s*([\\d.]+)"  e "C:/Windows/Fonts/arial.ttf"\n',     # non sono percorsi: deve passare
        })
        for nome, cartella, attesi in (("buono", buono, 0), ("cattivo", cattivo, 7)):
            uscita = io.StringIO()
            with redirect_stdout(uscita):
                codice = controlla(cartella)
            blocchi = [r for r in uscita.getvalue().splitlines() if r.startswith("BLOCCO")]
            ok = (codice == 0) if attesi == 0 else (codice == 1 and len(blocchi) == attesi)
            print(("passa   " if ok else "NON PASSA ") + f"caso {nome}: codice {codice}, {len(blocchi)} blocchi (attesi {attesi})")
            if not ok:
                errori.append(nome)
                print(uscita.getvalue())
            if nome == "cattivo" and chiave in uscita.getvalue():
                errori.append("chiave stampata per intero")
                print("NON PASSA la chiave compare per intero nell'uscita")
    return 1 if errori else 0


if __name__ == "__main__":
    principale(controlla, prova, __doc__)
