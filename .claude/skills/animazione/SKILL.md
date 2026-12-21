---
name: animazione
description: Da usare prima di fare rig, pesi, retarget, clip, Animation Blueprint o un'azione del personaggio su un oggetto (sedersi, raccogliere, aprire) in Blender o Unreal. Dice quali schede leggere e quali criteri devono passare in gioco.
---

# Rig, animazione, interazione

Prima di iniziare:

1. Leggi `_docs/metodo/05_rig.md`, `06_animazione.md` e, per un'azione su un oggetto, `07_interazione.md`.
2. Leggi le lezioni: `_docs/lezioni/unreal_animazione.md`, `_docs/lezioni/prove_in_gioco.md`.
3. Se sono blocchi grigi (`_docs/metodo/00_prototipo.md`): manichino e sue animazioni, niente rig, niente cancelli. Fermati qui e gioca.
4. Cerca la base prima di costruire (regole 18 e 23): scheletro del manichino, rig e clip di libreria, progetti di esempio di Epic in `_docs/FAB-PUNTI-DI-PARTENZA.md`. Di' all'utente quale base usi.
   Personaggio a pezzi rigidi (robot, macchina): skill `forme-dure`, il rig e l'arrivo in Unreal sono già pronti.
5. Per un personaggio nostro controlla gli ingressi in `_docs/harness/CANCELLI.md`: i pesi partono solo dopo l'ok su modello e texture (regola 16).
6. Per un'azione finale su un oggetto scrivi prima la scheda azione (modello in `00_design/scheda_azione.json`). Senza scheda non si costruisce.

Durante:
- Si adatta una base, non si parte da capo (regola 23). Le clip di libreria non rendono l'asset "provvisorio": decide il collaudo in gioco.
- L'aggancio di un'azione è un punto dell'oggetto, mai una posizione fissa del livello.
- Mai salvare nell'editor con una finestra di gioco aperta. Prima di ogni prova controlla che gli asset su disco siano più recenti dei sorgenti.
- Consultazione facoltativa: skill gratuite di Scenario in locale, elenco e limiti in `_docs/STRUMENTI.md` ("Skill di Scenario"). Utili qui: `scenario-blender-rigging` per pesi e pose; `scenario-unreal-animation` solo da leggere. Valgono sempre le nostre schede.

Per chiudere:
- I criteri si misurano in gioco, con l'Animation Blueprint del personaggio: scivolamento dei piedi, distanza di attivazione, allineamento, tasto ripetuto, compenetrazione, uscita.
- Fogli di fotogrammi e strobo sono controlli interni: l'ok dell'utente arriva solo sulla finestra di gioco.
- "Fatto" solo con l'esito del collaudo allegato (`_docs/metodo/12_collaudo.md`, regola 21).
- Aggiorna `STATO.md` e `00_design/COSTI.csv`.
