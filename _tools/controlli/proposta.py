"""
Tutti i controlli di una proposta (PR) in un colpo solo: nomi, segreti, licenze, peso e firma DCO.
Lo lancia l'azione .github/actions/controlli; si puo' lanciare anche a mano prima di aprire la PR.

    python _tools/controlli/proposta.py <repository> [--da <commit di partenza>] [--senza-licenze]
    python _tools/controlli/proposta.py --prova

Con --da controlla anche che ogni commit nuovo sia firmato (git commit -s) e, se i file pesanti non sono scaricati,
prende da LFS solo quelli cambiati, per poterci guardare dentro. Non esegue niente di cio' che c'e' nella proposta.
In Actions scrive il riassunto nella pagina della PR (GITHUB_STEP_SUMMARY).
"""
import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import licenze  # noqa: E402
import lfs_peso  # noqa: E402
import segreti  # noqa: E402
from repository import Esito, file_del_repository, git, principale, puntatore_lfs, repository_di_prova  # noqa: E402

MAX_MB = 500          # oltre, i file pesanti della proposta non si scaricano: li guarda una persona
FIRMA = re.compile(r"^Signed-off-by: .+ <.+@.+>$", re.M)


def nomi(cartella, _opzioni=()):
    esito = Esito("nomi")
    file = file_del_repository(cartella)
    for rel in file:
        if not re.fullmatch(r"[A-Za-z0-9._/-]+", rel):
            esito.blocco(f"{ascii(rel)}: spazi, accenti o caratteri speciali nel nome (regola 2)")
    return esito.chiudi(f"{len(file)} file")


def firme(cartella, da):
    esito = Esito("firma")
    commit = git(cartella, "log", "--no-merges", "--format=%h%x00%s%x00%B%x01", f"{da}..HEAD").decode("utf-8", "replace").split("\x01")
    commit = [c.strip("\n").split("\0") for c in commit if c.strip()]
    for sigla, titolo, corpo in commit:
        if not FIRMA.search(corpo):
            esito.blocco(f"commit {sigla} senza firma ({ascii(titolo[:50])}): rifallo con git commit -s, oppure git rebase --signoff")
    return esito.chiudi(f"{len(commit)} commit")


def scarica_cambiati(cartella, da):
    """Prende da LFS i soli file cambiati. L'indirizzo si fissa qui: un .lfsconfig nella proposta non deve poterlo spostare."""
    esito = Esito("file pesanti")
    cambiati = git(cartella, "diff", "--name-only", "-z", "--diff-filter=d", da, "HEAD").decode("utf-8", "replace").split("\0")
    pesi = {f: puntatore_lfs(os.path.join(cartella, f)) for f in cambiati if f}
    pesi = {f: p for f, p in pesi.items() if p is not None}
    totale = sum(pesi.values()) / 1024 / 1024
    if not pesi:
        return 0
    if totale > MAX_MB:
        esito.avviso(f"{totale:.0f} MB di file pesanti: troppi per guardarci dentro in automatico, li controlla una persona")
        return esito.chiudi()
    strani = [f for f in pesi if not re.fullmatch(r"[A-Za-z0-9._/-]+", f)]
    buoni = [f for f in pesi if f not in strani]
    comando = ["git", "-C", cartella]
    if os.environ.get("GITHUB_REPOSITORY"):
        comando += ["-c", f"lfs.url={os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ['GITHUB_REPOSITORY']}.git/info/lfs"]
    for i in range(0, len(buoni), 100):
        r = subprocess.run([*comando, "lfs", "pull", "--include", ",".join(buoni[i:i + 100])], capture_output=True)
        if r.returncode:
            esito.blocco("non riesco a scaricare i file pesanti: " + r.stderr.decode("utf-8", "replace").strip()[-300:])
            break
    for f in buoni:
        if puntatore_lfs(os.path.join(cartella, f)) is not None and not esito.blocchi:
            esito.blocco(f"{f}: file pesante non caricato su GitHub (git lfs push)")
    return esito.chiudi(f"{len(buoni)} cambiati, {totale:.1f} MB")


def controlla(cartella, opzioni=()):
    da = opzioni[opzioni.index("--da") + 1] if "--da" in opzioni else ""
    if da and not re.fullmatch(r"[A-Za-z0-9._/-]+", da) or da.startswith("-"):
        raise RuntimeError("commit di partenza non valido")
    passi = [("Nomi dei file", nomi)]
    if da:
        passi += [("Firma dei commit", lambda c: firme(c, da)), ("File pesanti", lambda c: scarica_cambiati(c, da))]
    passi += [("Dati personali e chiavi", segreti.controlla)]
    if "--senza-licenze" not in opzioni:
        passi += [("Licenze", licenze.controlla)]
    passi += [("Peso del repository", lfs_peso.controlla)]
    righe, rosso = ["## Controlli della proposta", "", "| Controllo | Esito |", "|---|---|"], False
    dettagli = []
    for nome, passo in passi:
        uscita = io.StringIO()
        with contextlib.redirect_stdout(uscita):
            codice = passo(cartella)
        testo = uscita.getvalue().strip()
        if testo:
            print(testo, flush=True)
        rosso = rosso or codice != 0
        righe.append(f"| {nome} | {'da sistemare' if codice else 'a posto'} |")
        dettagli += [r for r in testo.splitlines() if r.startswith(("BLOCCO", "avviso"))]
    if dettagli:
        righe += ["", "```text", *(d.replace("```", "'''") for d in dettagli[:60]), "```"]
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\n".join(righe) + "\n")
    print("PROPOSTA: " + ("da sistemare" if rosso else "a posto"))
    return 1 if rosso else 0


def prova():
    esiti = []
    with tempfile.TemporaryDirectory() as t:
        r = repository_di_prova(os.path.join(t, "r"), {"README.md": "ciao\n"}, gitattributes="* text=auto eol=lf\n")

        def fai(messaggio, *extra):
            git(r, "add", "-A")
            git(r, "-c", "user.name=x", "-c", "user.email=x@example.com", "commit", "-q", "--no-verify", "-m", messaggio, *extra)
        fai("inizio")
        inizio = git(r, "rev-parse", "HEAD").decode().strip()

        def lancia(*opzioni):
            uscita = io.StringIO()
            with contextlib.redirect_stdout(uscita):
                codice = controlla(r, ["--senza-licenze", *opzioni])
            return codice, uscita.getvalue()
        open(os.path.join(r, "nota.md"), "w").write("bene\n")
        fai("nota", "-s")
        os.environ["GITHUB_STEP_SUMMARY"] = os.path.join(t, "riassunto.md")
        codice, testo = lancia("--da", inizio)
        os.environ.pop("GITHUB_STEP_SUMMARY")
        esiti.append(("proposta firmata e pulita: a posto, con riassunto", codice == 0 and "| Firma dei commit | a posto |" in open(os.path.join(t, "riassunto.md"), encoding="utf-8").read()))
        open(os.path.join(r, "sedia rossa.md"), "w").write("scrivimi a mario.rossi@gmail.com\n")  # segreti: ok (caso di prova)
        fai("senza firma")
        codice, testo = lancia("--da", inizio)
        esiti.append(("nome con spazio, email e commit non firmato: tre blocchi", codice == 1 and testo.count("BLOCCO") == 3))
        try:
            lancia("--da", "--output=x")
            esiti.append(("commit di partenza che sembra un'opzione: rifiutato", False))
        except RuntimeError:
            esiti.append(("commit di partenza che sembra un'opzione: rifiutato", True))
    for nome, ok in esiti:
        print(("passa   " if ok else "NON PASSA ") + nome)
    return 0 if all(ok for _, ok in esiti) else 1


if __name__ == "__main__":
    principale(controlla, prova, __doc__)
