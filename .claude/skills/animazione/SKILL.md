---
name: animazione
description: Da usare prima di fare rig, pesi, retarget, clip, Animation Blueprint o un'azione del personaggio su un oggetto (sedersi, raccogliere, aprire) in Blender o Unreal. Dice quali schede leggere e quali criteri devono passare in gioco.
---

# Rig, animazione, interazione

Prima di iniziare:

1. Leggi `_docs/metodo/05_rig.md`, `06_animazione.md` e, per un'azione su un oggetto, `07_interazione.md`.
2. Leggi le lezioni: `_docs/lezioni/unreal_animazione.md`, `_docs/lezioni/prove_in_gioco.md`.
3. Controlla gli ingressi in `_docs/harness/CANCELLI.md`. Il rig parte solo dopo l'ok dell'utente su modello e texture (regola 16).
4. Cerca una base prima di costruire (regola 18): progetti di esempio di Epic in `_docs/FAB-PUNTI-DI-PARTENZA.md`.
5. Per un'azione su un oggetto scrivi prima la scheda azione (modello in `00_design/scheda_azione.json`). Senza scheda non si costruisce.

Durante:
- Scheletro e pesi sono sempre nostri (regola 23). Le clip convertite dal manichino sono una base: l'asset resta "provvisorio" in `STATO.md`.
- L'aggancio di un'azione è un punto dell'oggetto, mai una posizione fissa del livello.
- Mai salvare nell'editor con una finestra di gioco aperta. Prima di ogni prova controlla che gli asset su disco siano più recenti dei sorgenti.

Per chiudere:
- I criteri si misurano in gioco, con l'Animation Blueprint del personaggio: scivolamento dei piedi, distanza di attivazione, allineamento, tasto ripetuto, compenetrazione, uscita.
- Fogli di fotogrammi e strobo sono controlli interni: l'ok dell'utente arriva solo sulla finestra di gioco.
- "Fatto" solo con l'esito del collaudo allegato (`_docs/metodo/12_collaudo.md`, regola 21).
- Aggiorna `STATO.md` e `00_design/COSTI.csv`.
