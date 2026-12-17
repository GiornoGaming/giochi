---
name: concept-iterazioni
description: Da usare prima di generare o correggere un concept, una tavola o un'immagine del fascicolo di un asset (Nano Banana con _tools/concept.py o altro generatore), e quando l'utente porta un'immagine di riferimento da cui partire. Dice se è un'esplorazione o una modifica, come si numerano le iterazioni, cosa si registra e come si scarta.
---

# Concept per iterazioni

Prima di generare:

1. Leggi `_docs/metodo/01_concept.md` (e `02_tavola_fascicolo.md` se è una tavola o una parte del fascicolo) e `_docs/lezioni/generatori.md`.
2. Controlla gli ingressi: asset in `00_design/ASSET_LIST.md` con `Cartella`, livello e "base cercata" (regola 18); style bible del gioco; ok sulla spesa (regola 6).
3. Se l'utente ha passato un'immagine in chat, salvala prima in `<Gioco>/_inbox/` con la riga in `_inbox/INDICE.md` (`_docs/CONVENZIONI.md`, "Inbox del gioco"). Se esiste solo incollata e non su disco, chiedi di salvarla.
4. **Decidi e di' all'utente quale dei due lavori è:**
   - **Esplorazione**: si cercano strade diverse. Ogni variante cambia di proposito silhouette o proporzioni, non solo il colore. Al massimo tre varianti per giro.
   - **Modifica**: si parte da un'immagine già accettata. Prima di generare scrivi due righe: cosa resta uguale (identità, posa, luce, inquadratura, palette) e cosa cambia. La modifica è mirata sull'immagine esistente, non si rigenera da capo (scheda 01, passo 11).
5. Scegli la camera in base a cosa serve: concept nella luce e nell'inquadratura del gioco; tavola ortografica in posa ad A, fondo piatto (scheda 02).

Durante:
- Ogni immagine tenuta è un'iterazione: `<soggetto>_<variante>_it01.png`, `_it02`… (`_tools/concept.py` numera da solo e prosegue dopo i vecchi `_v###`). Niente sovrascritture, niente numeri saltati.
- Ogni iterazione ha la sua voce in `01_concept/PROMPT_LOG.md`: modello, riferimenti inviati, prompt, seed o identificativo della richiesta se il generatore li dà, esito.
- Prompt con il vocabolario di `_docs/VOCABOLARIO-RESA.md`, mai "più realistico" (regola 15).
- Guarda ogni immagine a piena risoluzione: identità, inquadratura, parti mancanti, aggiunte non chieste. Una miniatura non basta.
- Uno scarto resta su disco; la sua voce nel registro dice "scartato" e perché, in una riga.
- Tetto: tre iterazioni sulla stessa modifica. Alla terza che non passa ti fermi e chiedi all'utente se cambiare strada.

Per chiudere:
- Rigenera la bacheca (`_tools/bacheca.ps1 -Gioco <cartella>`): le iterazioni compaiono in fila sulla scheda dell'asset, l'ultima nel riquadro blu. Mostrala all'utente con l'iterazione proposta.
- Stop secondo il livello (scheda 01): l'ok dell'utente sul concept si scrive nella colonna "Ok dell'utente" di `ASSET_LIST.md` e in `STATO.md`. Un'immagine entra in `_bibbia/` solo con approvazione esplicita.
- Il concept approvato autorizza solo la tavola e la modellazione, mai Unreal (regole 16 e 17).

Da dove viene: riscritta dalla skill `image-reference-workflow` del repository MIT `witnesstodark/mr-mak-workspace`, senza i suoi servizi di generazione e adattata alle nostre regole (regola 18).
