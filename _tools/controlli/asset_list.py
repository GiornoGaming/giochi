"""
Lettura di 00_design/ASSET_LIST.md di un gioco. Solo libreria standard: lo usano sia il Python di sistema
sia il Python di Unreal (_tools/unreal_importa_fbx.py).

    python _tools/controlli/asset_list.py <ASSET_LIST.md> <Asset>     stampa APPROVATO oppure NON APPROVATO: motivo
                                                                      (codice di uscita 0 oppure 1)
Regola 16: un asset entra in Unreal solo se la colonna "Ok dell'utente" della sua riga contiene "approvato".
"""
import os
import sys


def leggi(percorso):
    """Restituisce {nome asset: {colonna: valore}} dalla prima tabella del file."""
    voci, intestazione = {}, None
    with open(percorso, encoding="utf-8") as f:
        for riga in f:
            riga = riga.strip()
            if not riga.startswith("|"):
                continue
            celle = [c.strip() for c in riga.strip("|").split("|")]
            if intestazione is None:
                intestazione = celle
                continue
            if set(celle[0]) <= set("-: ") or not celle[0]:
                continue
            voci[celle[0]] = dict(zip(intestazione, celle))
    return voci


def approvato(percorso, asset):
    """(True, motivo) se l'asset ha l'ok dell'utente su modello e texture, altrimenti (False, motivo)."""
    if not os.path.isfile(percorso):
        return False, f"manca {percorso}"
    voce = leggi(percorso).get(asset)
    if voce is None:
        return False, f"{asset} non e' in ASSET_LIST.md"
    colonna = next((c for c in voce if c.lower().startswith("ok")), None)
    if colonna is None:
        return False, "ASSET_LIST.md non ha la colonna \"Ok dell'utente\" (formato precedente all'audit 2026-12)"
    valore = voce[colonna].replace("*", "").strip().lower()
    if valore.startswith("approvato"):
        return True, f"{asset}: {voce[colonna]}"
    return False, f"{asset} ha \"{voce[colonna] or 'vuoto'}\" nella colonna \"{colonna}\", serve \"approvato\""


def lista_del_gioco(percorso_dentro_il_gioco):
    """Risale le cartelle da un file o da una cartella del gioco fino a trovare 00_design/ASSET_LIST.md."""
    p = os.path.abspath(percorso_dentro_il_gioco)
    while True:
        candidato = os.path.join(p, "00_design", "ASSET_LIST.md")
        if os.path.isfile(candidato):
            return candidato
        su = os.path.dirname(p)
        if su == p:
            return None
        p = su


if __name__ == "__main__":
    ok, motivo = approvato(sys.argv[1], sys.argv[2])
    print(("APPROVATO: " if ok else "NON APPROVATO: ") + motivo)
    sys.exit(0 if ok else 1)
