"""
Controllo "lfs-peso" di un repository (_docs/PUBBLICAZIONE.md, 4: strada A, GitHub LFS con budget 0).

    python _tools/controlli/lfs_peso.py <radice del repository> [--limite-gb 3]
    python _tools/controlli/lfs_peso.py --prova

Funziona anche su un checkout senza LFS: dei puntatori legge la dimensione dichiarata.
Blocca:
  - file binari (immagini, 3D, Unreal, audio, video, caratteri) fuori da LFS, tranne le versioni web in web/;
  - versioni web finite in LFS (manca l'eccezione in .gitattributes: il sito consumerebbe banda LFS);
  - file oltre 100 MB fuori da LFS (limite di GitHub) o oltre 2 GB in LFS (limite di LFS);
  - file in LFS che in tutto superano il limite (3 GB di default: repository snello, quota gratuita 10 GiB).
Avvisa:
  - LFS oltre l'80% del limite;
  - versioni web oltre 600 KB o non JPG;
  - file di testo fuori da LFS oltre 5 MB.
"""
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repository import Esito, attributo, dimensione, file_del_repository, principale, repository_di_prova  # noqa: E402

BINARI = re.compile(r"\.(png|jpe?g|webp|tga|tiff?|exr|hdr|psd|blend|fbx|obj|glb|gltf|abc|usd[az]?|uasset|umap|wav|mp3|ogg|flac"
                    r"|mp4|mov|avi|ttf|otf|zip|7z)$", re.I)
MB = 1024 * 1024
GB = 1024 * MB


def nella_web(rel):
    return rel.startswith("web/") or "/web/" in rel


def controlla(cartella, opzioni=()):
    limite_gb = 3.0
    if "--limite-gb" in opzioni:
        limite_gb = float(opzioni[list(opzioni).index("--limite-gb") + 1])
    esito = Esito("lfs-peso")
    file = file_del_repository(cartella)
    filtro = attributo(cartella, file, "filter")
    tot_lfs = tot_git = tot_web = 0
    for rel in file:
        d = dimensione(cartella, rel)
        lfs = filtro.get(rel) == "lfs"
        web = nella_web(rel)
        if web:
            tot_web += d
            if lfs:
                esito.blocco(f"{rel}: versione web in LFS; nel .gitattributes del gioco manca l'ultima regola '**/web/** -filter -diff -merge -text'")
            if not rel.lower().endswith(".jpg"):
                esito.avviso(f"{rel}: in web/ vanno solo JPG ridotti (li scrive bacheca.py --web)")
            elif d > 600 * 1024:
                esito.avviso(f"{rel}: versione web di {d / MB:.1f} MB, attesa sotto 600 KB")
        if lfs:
            tot_lfs += d
            if d > 2 * GB:
                esito.blocco(f"{rel}: {d / GB:.1f} GB, oltre il limite di 2 GB per file di LFS")
            continue
        tot_git += d
        if BINARI.search(rel) and not web:
            esito.blocco(f"{rel}: file binario fuori da LFS ({d / MB:.1f} MB); controlla il .gitattributes")
        elif d > 100 * MB:
            esito.blocco(f"{rel}: {d / MB:.0f} MB fuori da LFS, oltre il limite di 100 MB di GitHub")
        elif d > 5 * MB:
            esito.avviso(f"{rel}: {d / MB:.1f} MB fuori da LFS")
    limite = limite_gb * GB
    if tot_lfs > limite:
        esito.blocco(f"LFS: {tot_lfs / GB:.2f} GB, oltre il limite di {limite_gb:g} GB del repository")
    elif tot_lfs > 0.8 * limite:
        esito.avviso(f"LFS: {tot_lfs / GB:.2f} GB, oltre l'80% del limite di {limite_gb:g} GB")
    return esito.chiudi(f"{len(file)} file; LFS {tot_lfs / MB:.1f} MB, git {tot_git / MB:.1f} MB (di cui web {tot_web / MB:.1f} MB)")


def prova():
    from contextlib import redirect_stdout
    import io
    errori = []
    radice = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    attributi = open(os.path.join(radice, "_template", "_git", "gitattributes"), encoding="utf-8").read()
    puntatore = lambda n: f"version https://git-lfs.github.com/spec/v1\noid sha256:{'0' * 64}\nsize {n}\n"
    with tempfile.TemporaryDirectory() as t:
        buono = repository_di_prova(os.path.join(t, "buono"), {
            "02_modelli/props/sedia/SM_Sedia.fbx": puntatore(30 * MB),
            "01_concept/props/sedia_it01.png": puntatore(4 * MB),
            "web/01_concept/props/sedia_it01.jpg": b"\xff\xd8" + b"0" * 200 * 1024,
            "STATO.md": "# Stato\n",
        }, gitattributes=attributi)
        cattivo = repository_di_prova(os.path.join(t, "cattivo"), {
            "02_modelli/props/sedia/SM_Sedia.fbx": b"\0" * 1024,              # binario fuori da LFS
            "03_texture/T_Sedia_D.tga": b"\0" * 1024,                          # binario fuori da LFS
            "07_progetti/blender/mondo.blend": puntatore(int(3.5 * GB)),       # oltre 2 GB per file, e oltre il limite
            "web/01_concept/sedia_it01.jpg": b"\xff\xd8" + b"0" * 1024,         # web in LFS: eccezione tolta sotto
        }, gitattributes=attributi.replace("**/web/** -filter -diff -merge -text", "") + "*.fbx -filter\n*.tga -filter\n")
        for nome, cartella, attesi in (("buono", buono, 0), ("cattivo", cattivo, 5)):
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
