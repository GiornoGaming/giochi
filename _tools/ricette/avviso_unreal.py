"""
Avviso all'apertura del progetto in Unreal: se manca un pacchetto o una nostra modifica, lo dice e apre la pagina.
Nel gioco si copia cosi' com'e' in <progetto>/Content/Python/init_unreal.py (Unreal lo esegue da solo all'avvio).
"""
import json
import os

import unreal


def _controlla():
    riga = unreal.SystemLibrary.get_command_line().lower()
    if os.environ.get("GG_RICETTE") or "-game" in riga or "-run=" in riga or "-unattended" in riga:
        return
    progetto = os.path.abspath(unreal.Paths.project_dir())
    gioco = progetto
    while not os.path.isfile(os.path.join(gioco, "00_design", "da_scaricare.json")):
        sopra = os.path.dirname(gioco)
        if sopra == gioco:
            return
        gioco = sopra
    d = json.load(open(os.path.join(gioco, "00_design", "da_scaricare.json"), encoding="utf-8"))

    def manca(a):
        base = os.path.join(progetto, "Content", *a[len("/Game/"):].split("/"))
        return not (os.path.isfile(base + ".uasset") or os.path.isfile(base + ".umap"))
    pacchetti = [p["nome"] for p in d["pacchetti"] if any(manca(a) for a in p["controlla"])]
    ricette = [r["nome"] for r in d["ricette"] if any(manca(a) for a in r["crea"])]
    if not pacchetti and not ricette:
        return
    testo = "Al gioco manca ancora qualcosa.\n\n"
    if pacchetti:
        testo += "Da prendere in Window > Fab (gratis), con Add to Project:\n- " + "\n- ".join(pacchetti) + "\n\n"
    testo += "Poi chiudi Unreal e fai doppio clic su PREPARA.bat nella cartella del gioco: il resto lo fa lui."
    pagina = os.path.join(progetto, "Saved", "prepara", "cosa_scaricare.html")
    if not os.path.isfile(pagina):
        unreal.EditorDialog.show_message(d["gioco"], testo, unreal.AppMsgType.OK)
    elif unreal.EditorDialog.show_message(d["gioco"], testo + "\n\nVuoi aprire la pagina con le anteprime?",
                                          unreal.AppMsgType.YES_NO) == unreal.AppReturnType.YES:
        os.startfile(pagina)


def _quando_pronto(_delta):
    # la finestra dell'editor deve esistere prima di mostrare un messaggio
    unreal.unregister_slate_post_tick_callback(_attesa)
    _controlla()


_attesa = unreal.register_slate_post_tick_callback(_quando_pronto)
