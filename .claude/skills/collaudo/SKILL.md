---
name: collaudo
description: Da usare prima di dire che un personaggio, un prop interattivo, un livello, un effetto, un suono o una schermata è fatto, a posto o funziona, e ogni volta che si prova qualcosa nella finestra di gioco di Unreal. Dice quale collaudo fisso eseguire e come proteggere la prova.
---

# Collaudo, prima di dire "fatto"

"Fatto" si scrive solo con l'esito del collaudo allegato: file di esito più foglio di immagini. Mai su un'immagine ferma (regola 21).

1. Leggi `_docs/metodo/12_collaudo.md` e `_docs/lezioni/prove_in_gioco.md`.
2. Scegli il collaudo fisso del tipo di asset: personaggio, prop interattivo, livello, effetto, audio, interfaccia.
3. Controlla che i cancelli precedenti siano verdi (`_docs/harness/CANCELLI.md`). Per un asset costruito da noi la finestra di gioco si apre solo dopo l'ok su modello e texture (regola 16); con i blocchi grigi si gioca subito, senza cancelli (`_docs/metodo/00_prototipo.md`).

La prova:
- A schermo e annunciata prima: "sta per partire, non toccare tastiera e mouse".
- Si lancia con `_tools/prova-gioco.ps1` dallo strumento PowerShell e si guida con `_tools/gioca-finestra.ps1`.
- Un solo editor e una sola finestra di gioco per progetto. Mai salvare nell'editor con il gioco aperto.
- Controlla subito la prima immagine: se è nera o mostra un'altra finestra, fermati e dillo.
- Se lo strumento segnala un input esterno, la prova non vale: si rifà. Mai riportare come buono un esito disturbato.
- **Confronto alla pari** quando si giudica una modifica (prima e dopo, spento e acceso): stessa camera, stessa luce, stessa velocità e stesso punto della sequenza, con la sola modifica che cambia, dentro il livello vero e non in una mappa di prova a parte. Aspetto e comportamento si giudicano separati.
- Un contatore, un log o un hash che torna prova che la cosa è collegata, non che si vede bene: la resa la giudica l'occhio, e l'ok resta dell'utente.
- Sequenze, non fotogrammi singoli. Per un personaggio: camminata, corsa, salto, camera bassa e vicino ai raccordi.

Per chiudere:
- Riporta l'esito vero, voce per voce, compreso ciò che non è stato possibile provare.
- Chiudi con `_tools/cancello.ps1 -Gioco <cartella> -Asset <nome> -Passaggio collaudo`: scrive l'esito in `08_test/cancelli/` e la riga in `00_design/COSTI.csv`. I controlli senza script si passano con `-AMano 'Controllo|valore|si'`. Poi aggiorna `STATO.md`.
- Azioni su un oggetto: `_tools/collaudo/collaudo_azione.py`. Livello: `_tools/collaudo/scena_controllo.py` (uso in `_tools/collaudo/LEGGIMI.md`).
- Lascia aperta la finestra di gioco sul livello di prova (regola 14).
