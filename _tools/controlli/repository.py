"""
Funzioni comuni ai controlli di un repository (segreti.py, licenze.py, lfs_peso.py).

I controlli guardano i file che andrebbero su GitHub: quelli gia' in git piu' quelli nuovi non ignorati
(git ls-files -co --exclude-standard). Cosi' girano uguali prima del commit, in locale, e in Actions.
Ogni controllo stampa una riga per problema ("BLOCCO ..." o "avviso ...") e chiude con codice 0 (nessun blocco),
1 (almeno un blocco) o 2 (errore: non e' un repository, argomenti sbagliati).
"""
import os
import subprocess
import sys


def git(cartella, *argomenti):
    r = subprocess.run(["git", "-C", cartella, *argomenti], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(argomenti)}: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def file_del_repository(cartella):
    """Percorsi relativi (con /) dei file che andrebbero su GitHub."""
    if not os.path.isdir(os.path.join(cartella, ".git")) and not os.path.isfile(os.path.join(cartella, ".git")):
        raise RuntimeError(f"non e' la radice di un repository git: {cartella}")
    uscita = git(cartella, "ls-files", "-z", "-c", "-o", "--exclude-standard")
    return sorted({p for p in uscita.decode("utf-8").split("\0") if p and os.path.isfile(os.path.join(cartella, p))})


def attributo(cartella, percorsi, nome):
    """{percorso: valore dell'attributo git} (es. filter -> 'lfs' oppure 'unset')."""
    valori = {}
    if not percorsi:
        return valori
    r = subprocess.run(["git", "-C", cartella, "check-attr", "-z", "--stdin", nome],
                       input="\0".join(percorsi).encode("utf-8") + b"\0", capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git check-attr: {r.stderr.decode('utf-8', 'replace').strip()}")
    uscita = r.stdout.decode("utf-8").split("\0")
    for j in range(0, len(uscita) - 2, 3):
        valori[uscita[j]] = uscita[j + 2]
    return valori


def puntatore_lfs(percorso):
    """Dimensione dichiarata se il file e' un puntatore LFS (checkout senza LFS), altrimenti None."""
    try:
        with open(percorso, "rb") as f:
            testa = f.read(200)
    except OSError:
        return None
    if not testa.startswith(b"version https://git-lfs.github.com/spec/v1"):
        return None
    for riga in testa.decode("ascii", "replace").splitlines():
        if riga.startswith("size "):
            return int(riga[5:].strip())
    return 0


def dimensione(cartella, rel):
    p = os.path.join(cartella, rel)
    d = puntatore_lfs(p)
    return d if d is not None else os.path.getsize(p)


class Esito:
    def __init__(self, nome):
        self.nome, self.blocchi, self.avvisi = nome, [], []

    def blocco(self, testo):
        self.blocchi.append(testo)

    def avviso(self, testo):
        self.avvisi.append(testo)

    def chiudi(self, riassunto=""):
        for b in self.blocchi:
            print(f"BLOCCO  {b}")
        for a in self.avvisi:
            print(f"avviso  {a}")
        stato = "ROSSO" if self.blocchi else "verde"
        print(f"{self.nome}: {stato}, {len(self.blocchi)} blocchi, {len(self.avvisi)} avvisi{'. ' + riassunto if riassunto else ''}")
        return 1 if self.blocchi else 0


def repository_di_prova(cartella, file, gitattributes=None, gitignore=None):
    """Crea un repository git in cartella con i file dati ({percorso: bytes o str}); niente commit."""
    os.makedirs(cartella, exist_ok=True)
    subprocess.run(["git", "init", "-q", cartella], check=True)
    if gitattributes is not None:
        file = {**file, ".gitattributes": gitattributes}
    if gitignore is not None:
        file = {**file, ".gitignore": gitignore}
    for rel, contenuto in file.items():
        p = os.path.join(cartella, rel)
        os.makedirs(os.path.dirname(p) or cartella, exist_ok=True)
        with open(p, "wb") as f:
            f.write(contenuto.encode("utf-8") if isinstance(contenuto, str) else contenuto)
    return cartella


def principale(controlla, prova, uso):
    """Riga di comando comune: <cartella> [opzioni] oppure --prova."""
    argomenti = sys.argv[1:]
    if argomenti[:1] == ["--prova"]:
        sys.exit(prova())
    if not argomenti or argomenti[0].startswith("-"):
        print(uso)
        sys.exit(2)
    try:
        sys.exit(controlla(os.path.abspath(argomenti[0]), argomenti[1:]))
    except RuntimeError as err:
        print(f"ERRORE  {err}")
        sys.exit(2)
