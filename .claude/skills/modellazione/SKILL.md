---
name: modellazione
description: Da usare prima di modellare, pulire, fare UV o texture di un asset (prop, architettura, personaggio), in Blender da script o con un generatore 3D come Tripo; anche per tavola modello e fascicolo. Dice quali schede leggere, quale strada scegliere e quale cancello chiudere.
---

# Modellazione

Prima di toccare Blender o un generatore:

0. Prima di tutto la regola 18: c'è una base in Fab o negli altri siti di `_docs/FAB-PUNTI-DI-PARTENZA.md`? Se c'è, si modifica quella e il resto di questa lista vale solo per ciò che manca. Da zero solo se la ricerca non ha dato niente, e lo dici all'utente.
1. Leggi `_docs/metodo/02_tavola_fascicolo.md`, `03_modellazione.md`, `04_uv_texture.md`.
2. Leggi le lezioni: `_docs/lezioni/blender_script.md` e, se usi un generatore, `_docs/lezioni/generatori.md`. Se scrivi uno script che crea o cambia geometria, segui anche la skill `blender-script` (strada, strumenti, `controllo_pezzo.py` dopo ogni pezzo).
3. Controlla gli ingressi in `_docs/harness/CANCELLI.md`: concept approvato, tavola o fascicolo, elenco delle parti. Se ne manca uno, fermati e dillo.
4. Scegli la strada con il criterio della scheda 03 (regola 22): forme dure da script **con la skill `forme-dure`** (regola 26), organici da script più Sculpt o da AssetFurnace (passo B0), Tripo di riserva. Di' all'utente quale strada e perché.
5. Leggi il livello dell'asset in `00_design/ASSET_LIST.md` del gioco: decide quanti stop ha l'utente e quando.

Durante:
- Tetto: tre giri per parte; un blocco delle forme bocciato come "lontano" cambia strada; mai più di due versioni complete sulla stessa strada.
- Il lavoro si fa visibile nel Blender aperto.
- La percentuale di sovrapposizione delle sagome non si mostra come prova di somiglianza.
- Spese e installazioni: serve l'ok (regola 6).
- Consultazione facoltativa: skill gratuite di Scenario in locale, elenco e limiti in `_docs/STRUMENTI.md` ("Skill di Scenario"). Utili qui: `scenario-blender-retopology` per pulire una mesh generata, `bx_audit.deliverable()` prima dell'export, `scenario-blender-uv-baking`. Valgono sempre le nostre schede.

Per chiudere:
- Apri il passaggio con `_tools/cancello.ps1 -Gioco <cartella> -Asset <SM_Nome> -Passaggio modellazione -Apri` e chiudilo con lo stesso comando senza `-Apri`: esegue il controllo di mesh e scrive l'esito in `08_test/cancelli/` del gioco. I controlli senza script si passano con `-AMano`.
- Prima dello stop, fai giudicare il confronto all'agente `revisore-somiglianza`.
- Fermati con il foglio di confronto. Niente rig e niente Unreal prima dell'ok su modello e texture (regola 16).
- Aggiorna `STATO.md` e aggiungi la riga a `00_design/COSTI.csv`.
- Una correzione nuova dell'utente va scritta nella scheda delle lezioni del suo contesto.
