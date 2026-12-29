# 06 — Animazione

Si legge quando un personaggio con rig verde deve camminare, correre, fermarsi o fare un'azione in gioco. Le azioni su un oggetto (sedersi, aprire) hanno anche la scheda 07.

Sigle: [P n] provato nella prova n; [L] letto e mai provato; [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi; [I] ipotesi.

## Ingressi richiesti
- Rig verde: nomi delle ossa, pesi, sei pose a numeri. [L, audit proposta 19]
- Ok esplicito dell'utente su modello e texture (regola 16).
- Animation Blueprint (ABP) del personaggio, da scrivere per lui o da convertire.
- Una base cercata prima (regola 18): progetto d'esempio di Epic, gratuito, in `<campioni_unreal>`.

## Passi
1. **Base.** Locomozione e azioni partono da un progetto d'esempio di Epic (Game Animation Sample o simili), mai da zero. La base si modifica con le nostre scelte. [P 3]
2. **Solo il necessario.** Si copiano le clip scelte e le loro dipendenze dirette, senza il resto del progetto. [P 3]
3. **Retarget.** Si usa il retargeter di Epic già pronto, duplicato con il nostro personaggio come bersaglio. [P 3]
   - Una modifica alla volta, misurando lo scivolamento dopo ognuna; si tiene la migliore.
   - Gambe in "Blend to Source" a 0 se il personaggio ha proporzioni diverse dal manichino. [P 3]
4. **Controlli numerici sul retarget** (valori già ottenuti [P 3]):

   | Controllo | Valore ottenuto |
   |---|---|
   | Ossa: lunghezza contro lo scheletro | scarto 0,04 cm |
   | Root | 0 gradi di rotazione, root motion presente |
   | Piedi a terra | 0,4-1,7 cm (riferimento 0,8) |
   | Scivolamento in appoggio | 1-5 cm/s (fonte 1-4,5) |
   | Ossa ausiliarie (`ik_foot`, `ik_hand`) | seguono quelle vere |
5. **Niente modifiche alle chiavi da Python.** Riscrivere le pose accorcia le ossa a ogni passaggio. Tagli, inversioni e loop si fanno in Blender sull'FBX prima dell'import. [P 3]
6. **Collegamento.** Blend space con le velocità misurate sul piede in appoggio, non sul root. L'asse deve contenere tutti i campioni. Velocità massima del personaggio uguale a quella della clip. [P 3]
   - `force_root_lock` su ogni clip del blend space: la capsula muove, la clip cammina sul posto. [P 3]
7. **Foot IK del manichino.** Nell'ABP convertito si scollega (`CR_Mannequin_FootIK`) su ogni personaggio con proporzioni diverse. Nelle clip ritargettate le ossa `ik_foot` restano a zero e il nodo inchioda i piedi. [P 3]
8. **Clip di libreria.** Le clip del manichino o convertite da un altro scheletro sono la base normale (regola 23, riscritta il 2026-12-17) e non rendono l'asset "provvisorio": decide il collaudo in gioco sulle proporzioni del personaggio.
9. **Prima di ogni prova in gioco** (lista di controllo, nell'ordine) [P 3]:
   1. Finestra di gioco chiusa prima di salvare. Date dei `.uasset` più nuove dell'FBX. Registro senza `Error Code 32`.
   2. Se serve esserne sicuri: esportare da Unreal la mesh che usa e guardarla in Blender.
   3. Foot IK scollegato nell'ABP convertito (`togli_ik_piedi`), su ogni personaggio con proporzioni diverse.
   4. Controllo finale in gioco, da vicino e da più lati, con l'ABP del gioco. Solo allora si dice "sistemato".
10. **Prova in gioco.** Finestra di gioco vera con `_tools/prova-gioco.ps1`, lanciato da PowerShell. Input con `_tools/gioca-finestra.ps1`. Prove annunciate, a schermo.
11. **Fisica di capi e appendici.** Coda, sciarpa, falde, mantello: in Unreal con Physics Asset, Chaos Cloth o il nodo AnimDynamics nell'ABP, sulle ossa extra della scheda 05 (passo 13). Collider sul corpo perché la stoffa non entri. Un capo simulato con Chaos Cloth si fa a piano singolo con materiale a due facce: è un'eccezione allo spessore dei gusci (scheda 03, passo 7), da provare sul primo capo simulato. Parallelo VFX: un nCloth in Maya con i collider sul corpo. [L Stefan]

12. **Quando la clip la facciamo noi (animali, creature).** Nata dalla bocciatura di Damn Cactus del 2026-12-27: «ingessate, poco naturali». [P Damn Cactus]
    - **Un umano parte da un attore vero** (Game Animation Sample e simili), anche solo per l'attesa. A mano si aggiunge ciò che manca: stoffa, oggetti, gesto delle dita.
    - **Prima gli appoggi, poi il corpo.** Le zampe si piantano in punti fissi del mondo; il bacino si muove verso chi regge il peso. Mai il corpo che oscilla da solo con le gambe che lo seguono.
    - **Niente seni in fase.** Ogni osso ha una molla con la sua frequenza; testa, orecchie e coda arrivano in ritardo sul corpo.
    - **Cicli di quattro o più falcate, tutte diverse,** e attese di dieci secondi o più con due o tre gesti riconoscibili.
    - **Partenza e arresto sono clip,** e la velocità si scrive fotogramma per fotogramma: il gioco sposta l'animale di quanto si sposta la clip.
    - **Nelle curve il corpo si piega sulla strada,** non ruota tutto insieme come un modellino.
    - **Fra due clip niente dissolvenza secca:** la nuova parte subito e la differenza dalla vecchia svanisce in 0,2-0,5 secondi.
    - **Un gesto lungo della mano è una curva sola** che passa per i punti (`naturale.filo`), non una fila di tappe: con le tappe la mano si ferma a ogni punto e si vede.
    - **Le compenetrazioni si misurano su tutta la clip** (`compenetra.py`: mani e avambracci contro corpo, altra mano, stoffa e oggetti), poi si guardano da vicino i fotogrammi peggiori. La stoffa si scosta davanti al braccio, non il contrario.
    - Esempio: `DamnCactus/07_progetti/blender/_comuni/peso.py` e `naturale.py`; in Unreal `AnimMano.cpp` e `Animale.cpp`.

### Fonti di clip (decisioni del 2026-12-16)
Ordine (decisione dell'utente del 2026-12-16, dopo la verifica delle licenze):
1. **Fab**: clip e pacchetti di animazione gratuiti, poi le librerie sotto "Strumenti" (Game Animation Sample, Motifect, CMU).
2. **MetaHuman Animator** in Unreal per il mocap da video: licenza Epic, gratuito, fa anche il volto. Nei confronti di Stefan è vicino a RGB MoCap; nella corsa i piedi derivano: controllo dello scivolamento (passo 4) sempre. [L Stefan]
3. **RGB MoCap solo con modelli che non usano SMPL-X né MANO.** Le licenze di SMPL-X e MANO (Max Planck) ammettono solo ricerca e progetti non commerciali e vietano di produrre materiale per un prodotto commerciale: le clip fatte con quei modelli non entrano in un gioco pubblico né in un video monetizzato. La licenza commerciale (Meshcapade, Max Planck) non si compra. Prima di installare: README e licenza del modello scelto nel Model Manager, ok dell'utente (regola 6). [L, licenze lette il 2026-12-16]
4. Clip da testo (Kimodo.cpp, sotto), con la licenza dei pesi verificata.

Tutte sono clip convertite: si giudicano nel collaudo in gioco (passo 8, regola 23).
- **Video di riferimento generati.** Il movimento si può far generare a un modello video e passare al mocap (MetaHuman Animator o RGB MoCap senza SMPL-X). I video generati durano **almeno 3 secondi** e sono spesso **al rallentatore**: dopo il mocap si controlla la velocità (passo, durata del ciclo, velocità del piede) contro una clip di libreria dello stesso tipo e si riscala il tempo in Blender prima dell'import (passo 5). Il video si approva prima del mocap. [L Stefan]
- **Kimodo.cpp tra le fonti di clip provvisorie,** solo dopo la verifica della licenza dei pesi. Clip da testo su CPU (o 2 GB di VRAM), circa 3 secondi in 5 minuti, GLB, niente dita. Codice Apache 2.0; i pesi SOMA v1.1 hanno la NVIDIA Open Model License e il modello di testo usa Llama 3 con termini propri: si legge la scheda ufficiale NVIDIA prima di usarlo in un gioco pubblico. Pesi circa 25 GB. Nota: `_docs/ricerca/stefan/2026-08-30_wknRD5g-vvk.md`. [L Stefan]
- MotionBricks.cpp (locomozione generata in tempo reale): da seguire, non nel metodo.

## Cancello d'uscita
| Controllo | Soglia | Strumento |
|---|---|---|
| Retarget: ossa, root, piedi a terra, scivolamento sulla clip | tabella del passo 4 | `_tools/azione_sample/azione.py` (`prepara`) per le azioni; per la locomozione da definire |
| Scivolamento in gioco, con l'ABP del personaggio | piede in appoggio sotto 5 cm/s e sotto 2 cm per passo [I, da tarare] | da costruire (audit, proposta 9) |
| Condizioni di misura | tre velocità, più partenza, arresto e curva | da costruire (audit, proposta 9) |
| Asset su disco più recenti dei sorgenti | tutti i `.uasset` toccati | in parte: `_tools/cancello.ps1 -Passaggio animazione -File <uasset>...` controlla che i file indicati siano su disco e più recenti dell'apertura del passaggio; il confronto con i sorgenti è da costruire (audit, proposta 19) |
| Ossa ausiliarie e lunghezze dopo il retarget | passo 4 | da costruire (audit, proposta 19) |
| Prova a schermo senza input esterni | prova valida, altrimenti ripetuta | `_tools/gioca-finestra.ps1`: scarta le immagini e ripete una volta, al secondo disturbo si ferma (scheda 12) |
| Velocità di una clip da video generato | durata del ciclo e velocità del piede entro il ±10% di una clip di libreria dello stesso tipo [I, da tarare] | da costruire; oggi a mano con `strobo_appoggio.py` |

Fogli di fotogrammi e strobo dell'appoggio (`_tools/animazione/foglio_fotogrammi.py`, `strobo_appoggio.py`) sono controlli interni. Non vanno all'utente come materiale di ok: fogli approvati e clip bocciate in gioco. [P 3]

## Stop per l'utente
- Un solo stop: l'ok sull'animazione in gioco, sulla finestra di gioco o su una sequenza registrata lì. [audit, proposta 10]
- Nessuna domanda tra uno stop e l'altro.

## Strumenti
| Strumento | Cosa fa |
|---|---|
| `_tools/animazione/strobo_appoggio.py` | foglio strobo dell'appoggio da `pose.json`; piede piantato = grappolo fermo, piede che pattina = striscia |
| `_tools/animazione/foglio_fotogrammi.py` | impagina i fotogrammi di una clip (controllo interno) |
| `_tools/animazione/asf_amc_a_bvh.py` | converte ASF/AMC della CMU in BVH. CMU richiede di allineare l'altezza del bacino prima dell'uso [P 3] |
| `_tools/azione_sample/` | copia, retarget, controlli e collegamento di un'azione (vedi `LEGGIMI.md`) |
| `_tools/prova-gioco.ps1` | apre la finestra di gioco sul livello di prova |
| `_tools/gioca-finestra.ps1` | tiene premuti i tasti e salva immagini della finestra; `giu:w` ... `su:w` tiene un tasto giù durante una foto (camminata) |
| `togli_ik_piedi` | scollega il foot IK; posizione nel repository da definire |

Fonti di clip gratuite adatte a un gioco commerciale: Game Animation Sample (Epic), Motifect (Fab), CMU. Per le prove ci sono anche 168 clip di Mixamo già in locale (`_docs/FAB-PUNTI-DI-PARTENZA.md`, "OpenGame"), mai in un repository pubblico. Si parte dalle librerie; quando il movimento non c'è, si passa al mocap da video con RGB MoCap (sezione "Fonti di clip"). [P 3]

## Lezioni collegate
- `_docs/lezioni/unreal_animazione.md`
- `_docs/lezioni/prove_in_gioco.md`
