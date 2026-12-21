"""
Toglie dai file binari di un repository i percorsi di questa macchina e il nome utente (_docs/PUBBLICAZIONE.md, 1).

    python _tools/pulisci_binari.py <repository> [--applica]
    python _tools/pulisci_binari.py --prova

Senza --applica dice solo quali file cambierebbero. Blender e Unreal scrivono nei .blend, .fbx e .uasset il percorso da
cui si e' salvato o importato. Si sostituisce con un testo della STESSA lunghezza: nei binari la lunghezza e' scritta
prima del testo, e cambiarla romperebbe il file. Si lavora sulla copia da pubblicare, dopo l'ultimo salvataggio: salvare di nuovo
rimette i percorsi. Dopo --applica si riaprono i file in Blender e in Unreal prima del commit.
Prima di scrivere, l'originale si copia nella cartella temporanea indicata a schermo.
"""
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "controlli"))
from repository import file_del_repository, principale, puntatore_lfs, repository_di_prova  # noqa: E402
from segreti import ZSTD, nei_binari, scomprimi  # noqa: E402

ESTENSIONI = (".blend", ".fbx", ".uasset", ".umap")
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def schemi(radice, utente):
    """[(espressione, sostituto)] per ASCII e UTF-16: radice del metodo -> RADICE____, Users/<nome> -> Users/____."""
    pezzi = [p for p in re.split(r"[\\/]+", radice) if p]
    regole = []
    for largo in (False, True):
        cod = (lambda t: b"".join(re.escape(c.encode()) + b"\\x00" for c in t)) if largo else (lambda t: re.escape(t.encode()))
        testo = (lambda t: t.encode("utf-16-le")) if largo else (lambda t: t.encode())
        sep = rb"(?:[\\/]\x00)+" if largo else rb"[\\/]+"
        fine = rb"(?=[\\/])"
        uni = 2 if largo else 1
        regole.append((re.compile(sep.join(cod(p) for p in pezzi) + fine, re.I),
                       lambda m, t=testo, u=uni: t(("RADICE" + "_" * 300)[:len(m.group(0)) // u])))
        if utente:
            regole.append((re.compile(b"(" + cod("Users") + sep + b")" + cod(utente) + fine, re.I),
                           lambda m, t=testo, u=uni: m.group(1) + t("_" * ((len(m.group(0)) - len(m.group(1))) // u))))
    return regole


def pulisci(dati, regole):
    nuovi = dati
    for schema, con in regole:
        nuovi = schema.sub(con, nuovi)
    assert len(nuovi) == len(dati)
    return nuovi


def controlla(cartella, opzioni=(), radice=RADICE, utente=os.path.basename(os.path.expanduser("~"))):
    applica, regole = "--applica" in opzioni, schemi(radice, utente)
    copie = tempfile.mkdtemp(prefix="pulisci_binari_") if applica else ""
    cambiati, restano = 0, 0
    for rel in file_del_repository(cartella):
        p = os.path.join(cartella, rel)
        if not rel.lower().endswith(ESTENSIONI) or puntatore_lfs(p) is not None:
            continue
        with open(p, "rb") as f:
            dati = f.read()
        compresso = dati[:4] == ZSTD
        if compresso:
            dati = scomprimi(dati)
            if dati is None:
                raise RuntimeError(f"{rel}: compresso, serve Python 3.14 o il pacchetto zstandard")
        nuovi = pulisci(dati, regole)
        if nuovi != dati:
            cambiati += 1
            print(f"{'pulito  ' if applica else 'da pulire  '}{rel}")
            if applica:
                copia = os.path.join(copie, rel)
                os.makedirs(os.path.dirname(copia), exist_ok=True)
                shutil.copy2(p, copia)
                if compresso:
                    nuovi_file = comprimi(nuovi)
                else:
                    nuovi_file = nuovi
                with open(p, "wb") as f:
                    f.write(nuovi_file)
        for tipo, trovato in nei_binari(nuovi):
            restano += 1
            print(f"RESTA  {rel}: {tipo} ({trovato}), da togliere a mano")
    print(f"{cambiati} file {'puliti' if applica else 'da pulire'}, {restano} problemi che restano" + (f". Originali in {copie}" if cambiati and applica else ""))
    return 1 if restano or (cambiati and not applica) else 0


def comprimi(dati):
    try:
        from compression import zstd
        return zstd.compress(dati, level=9)
    except ImportError:
        import zstandard
        return zstandard.ZstdCompressor(level=9).compress(dati)


def prova():
    from contextlib import redirect_stdout
    import io
    radice, utente = "E:\\lavoro\\GIOCHI", "luigi"  # segreti: ok (caso di prova)
    dentro = b"\0x\0" + radice.encode() + b"\\Faro\\a.blend\0" + b"C:/Users/luigi/AppData/x\0" + (radice.replace("\\", "/") + "/b/c.png").encode("utf-16-le")  # segreti: ok (caso di prova)
    esiti = []
    with tempfile.TemporaryDirectory() as t:
        r = repository_di_prova(os.path.join(t, "r"), {"a.blend": comprimi(dentro), "b.fbx": dentro, "c.png": b"\0niente", "Users.uasset": b"\0\0Users/luigina/x"})
        with redirect_stdout(io.StringIO()):
            esiti.append(("senza --applica non scrive e lo dice", controlla(r, (), radice, utente) == 1 and open(os.path.join(r, "b.fbx"), "rb").read() == dentro))
            esiti.append(("con --applica pulisce tutto", controlla(r, ("--applica",), radice, utente) == 0))
            esiti.append(("seconda volta: niente da fare", controlla(r, (), radice, utente) == 0))
        b, a = open(os.path.join(r, "b.fbx"), "rb").read(), scomprimi(open(os.path.join(r, "a.blend"), "rb").read())
        esiti.append(("stessa lunghezza, anche nel .blend compresso", len(a) == len(b) == len(dentro) and a == b and b"luigi" not in b))
        esiti.append(("un nome che comincia uguale non si tocca", open(os.path.join(r, "Users.uasset"), "rb").read() == b"\0\0Users/luigina/x"))
    for nome, ok in esiti:
        print(("passa   " if ok else "NON PASSA ") + nome)
    return 0 if all(ok for _, ok in esiti) else 1


if __name__ == "__main__":
    principale(controlla, prova, __doc__)
