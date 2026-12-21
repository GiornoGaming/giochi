"""
Percorsi negli esiti scritti su disco: mai assoluti (regola 10; _docs/CONVENZIONI.md, "Percorsi nei documenti e negli
script"). Un esito finisce nel repository del gioco e nella bacheca pubblica: un percorso come
<RADICE>/<Gioco>/02_modelli/... (percorso intero) diventa 02_modelli/..., relativo alla cartella del gioco.

    import percorsi
    json.dump(percorsi.ripulisci(esito), f)          # stringhe con percorsi assoluti -> relative al gioco

Regole di relativo(p):
  - p dentro un gioco (prima cartella risalendo che contiene 00_design/)   -> relativo al gioco
  - p dentro la cartella madre (quella con _tools/ e CLAUDE.md)           -> "<RADICE>/..."
  - altrimenti                                                            -> "<fuori>/<nome del file>"
Solo Python standard: si usa anche dentro Blender e Unreal. Prova: python _tools/percorsi.py --prova
"""
import ntpath
import os
import re

ASSOLUTO = re.compile(r"^([A-Za-z]:[\\/]|/(Users|home|tmp|mnt|var)/)")


def _risali(cartella, condizione):
    cartella = os.path.abspath(cartella)
    while True:
        if condizione(cartella):
            return cartella
        sopra = os.path.dirname(cartella)
        if sopra == cartella:
            return None
        cartella = sopra


def radice_gioco(p):
    return _risali(os.path.dirname(p), lambda c: os.path.isdir(os.path.join(c, "00_design")))


def radice_madre(p):
    return _risali(os.path.dirname(p), lambda c: os.path.isdir(os.path.join(c, "_tools")) and os.path.isfile(os.path.join(c, "CLAUDE.md")))


def relativo(p):
    if not isinstance(p, str) or not ASSOLUTO.match(p):
        return p
    if os.name != "nt" and re.match(r"[A-Za-z]:[\\/]", p):     # percorso di Windows letto su un altro sistema (in Actions)
        return "<fuori>/" + ntpath.basename(p)
    p = os.path.normpath(p)
    gioco = radice_gioco(p)
    if gioco:
        return os.path.relpath(p, gioco).replace("\\", "/")
    madre = radice_madre(p)
    if madre:
        return "<RADICE>/" + os.path.relpath(p, madre).replace("\\", "/")
    return "<fuori>/" + os.path.basename(p)


def ripulisci(dato):
    """Copia di dato (dict, lista, stringa) con i percorsi assoluti resi relativi."""
    if isinstance(dato, dict):
        return {k: ripulisci(v) for k, v in dato.items()}
    if isinstance(dato, (list, tuple)):
        return [ripulisci(v) for v in dato]
    return relativo(dato)


def prova():
    import tempfile
    errori = []
    with tempfile.TemporaryDirectory() as t:
        madre = os.path.join(t, "giochi")
        gioco = os.path.join(madre, "_sandbox", "Prova")
        os.makedirs(os.path.join(madre, "_tools"))
        open(os.path.join(madre, "CLAUDE.md"), "w").close()
        os.makedirs(os.path.join(gioco, "00_design"))
        os.makedirs(os.path.join(gioco, "02_modelli", "props"))
        fbx = os.path.join(gioco, "02_modelli", "props", "SM_Sedia.fbx")
        casi = [
            ({"file": fbx}, {"file": "02_modelli/props/SM_Sedia.fbx"}),
            ({"log": os.path.join(madre, "_tools", "x.log").replace("\\", "/")}, {"log": "<RADICE>/_tools/x.log"}),
            ({"foto": ["C:\\altrove\\a.png"]}, {"foto": ["<fuori>/a.png"]}),  # segreti: ok (caso di prova)
            ({"asset": "/Game/Faro/BP_X", "testo": "ok", "n": 3}, {"asset": "/Game/Faro/BP_X", "testo": "ok", "n": 3}),
        ]
        for dato, atteso in casi:
            ottenuto = ripulisci(dato)
            ok = ottenuto == atteso
            print(("passa   " if ok else "NON PASSA ") + f"{dato} -> {ottenuto}")
            if not ok:
                errori.append(dato)
    return 1 if errori else 0


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--prova"]:
        sys.exit(prova())
    print(__doc__)
