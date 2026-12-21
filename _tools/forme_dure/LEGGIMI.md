# Forme dure

Strumenti della catena di `_docs/metodo/13_forme_dure.md` (ordine, soglie, stop).

| File | Cosa fa | Dove gira |
|---|---|---|
| `passi.py` | Lancia i passi: modello, gioco, uv, materiale, rig, pubblica. Comandi in testa al file | Blender aperto (MCP) |
| `costruttori.py`, `uv_atlante.py`, `rendi.py`, `materiale.py`, `rig_rigido.py` | Li usa `passi.py`, non si lanciano da soli | Blender |
| `camera_concept.py`, `dipingi.py`, `impagina.py`, `foglio_pose.py`, `foglio_gioco.py` | Camera del concept, texture, fogli | terminale, `uv run` (comando in testa) |
| `verifica_fbx.py` | Rilegge l'FBX pubblicato | `blender -b` |
| `crea_progetto.ps1` | Progetto Unreal dal template Third Person, con MCP | PowerShell |
| `unreal_personaggio.py` | Import, materiale, animazioni, personaggio giocabile, misure con verdetto | Unreal (MCP) |
| `collaudo_movimento.ps1` | Giro fisso in gioco e foglio | PowerShell |
| `esempio_robot/` | `asset.json`, `crea.py`, `ossa.py`, `texture_extra.py` del robot, da leggere come modello | |

`asset.json`, classi di colore: `tipo` è `vernice`, `metallo`, `vetro` o `luce`; `usura` da 0 a 1; `bordi`: `tutti` (ogni spigolo si può consumare), `scelti` (solo i pezzi di quella classe, o `usura=True` nel pezzo), assente (mai).
I percorsi delle immagini sono relativi alla cartella dell'asset.
