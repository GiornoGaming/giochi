# Cancelli

Per ogni passaggio: cosa deve esistere prima di iniziare, cosa deve essere verde per uscire, dove ci si ferma per l'ok dell'utente. Un passaggio è chiuso solo quando il suo cancello è verde e l'esito è scritto in `08_test/cancelli/` del gioco.

**I cancelli valgono solo per ciò che si costruisce da noi, e sono lavoro di Claude** (`CLAUDE.md`, "Come si lavora"): all'utente arriva l'esito in una riga. Nei blocchi grigi (`metodo/00_prototipo.md`) non ci sono cancelli né stop: si gioca. Una base di libreria modificata ha un solo cancello a fine asset, come un prop; la tabella per passaggio qui sotto riguarda ciò che si costruisce da zero, cioè soprattutto i personaggi.

Il dettaglio dei controlli è nella scheda di metodo del passaggio. Questa pagina è il riepilogo e dice **cosa oggi è uno script e cosa no**.

## Stop per l'utente

| Livello dell'asset | Stop | Momento |
|---|---|---|
| Contorno (prop semplici) | 1 | alla fine, sul modello con texture |
| Principale: prop eroe, ambiente | 2, più l'ok sul concept | presto, sul blocco delle forme e sull'inquadratura, in grigio; tardi, sui primi piani in gioco |
| Principale: personaggio | 3, più l'ok sul concept | blocco delle forme; modello e texture in Blender (regola 16); collaudo in gioco |
| Forme dure da script (regola 26), prop o personaggio | 2 (prop: 1), più l'ok sul concept | modello e texture accanto al concept (regola 16); personaggio: prova in gioco |
| In serie (varianti) | 1 sul primo, poi a campione | |

Tra uno stop e l'altro non si fanno domande: decide il cancello; dove serve un giudizio lo dà un revisore separato (`.claude/agents/revisore-somiglianza.md`, `revisore-scena.md`).

**Finché i cancelli automatici segnati "da costruire" non esistono, i controlli corrispondenti si eseguono a mano dalla lista della scheda e l'esito si scrive lo stesso.** Meno stop non vuol dire meno controlli.

## Tabella dei cancelli

| Passaggio | Ingressi richiesti | Cancello d'uscita | Stop |
|---|---|---|---|
| Concept | asset in `ASSET_LIST.md` con scopo, livello, budget, "base cercata" (regola 18) | immagine coerente con la style bible | ok dell'utente |
| Tavola o fascicolo | concept approvato | viste concordi in altezza; fascicolo completo delle tavole previste | con il concept, salvo richiesta |
| Modellazione | concept approvato, tavola o fascicolo; elenco delle parti (solo per la strada da script) | mesh: difetti a zero, scala, origine, nome; misure contro la tavola; file salvato su disco | blocco delle forme (principale); poi modello con texture |
| UV e texture | modello che ha passato il controllo in grigio | isole, area usata, stiramento, sovrapposizioni; valori della texture | nessuno: sta nello stop del modello |
| Rig (su una base di libreria, regola 23) | **ok dell'utente su modello e texture** | nomi delle ossa, pesi, sei pose a numeri | nessuno |
| Animazione | rig verde | lunghezze delle ossa, root, piedi; scivolamento misurato in gioco; asset su disco più recenti dei sorgenti | in gioco |
| Import in Unreal | asset segnato "approvato" in `ASSET_LIST.md` | dimensioni contro Blender, materiali assegnati, collisioni | nessuno |
| Interazione | scheda azione scritta | i cinque criteri della scheda `07_interazione.md` | in gioco |
| Scena | brief del luogo, elenco asset con fonte e licenza | appoggio, compenetrazione, passaggi, vani; imperfezioni; tempo di fotogramma | blocco e inquadratura; poi primi piani |
| Effetti, audio, interfaccia | vedi schede 09, 10, 11 | vedi schede | vedi schede |
| "Fatto" | tutti i cancelli precedenti verdi | collaudo fisso del tipo di asset (`12_collaudo.md`), esito allegato | secondo il livello |

## Stato dei controlli automatici

| Regola o controllo | Meccanismo | Stato |
|---|---|---|
| Nomi senza spazi, accenti, caratteri speciali (regola 2) | `_tools/hooks/pre-commit` | attivo, dopo `_tools/avvio.ps1` |
| Niente chiavi nei file (regola 10) | `_tools/hooks/pre-commit` | attivo, dopo `_tools/avvio.ps1` |
| Solo cartelle della lista bianca (regola 10) | `.gitignore` | attivo |
| Una sola finestra di gioco, avviso su più editor (regola 14) | `_tools/prova-gioco.ps1` | attivo |
| Una sola finestra di gioco durante una prova guidata | `_tools/gioca-finestra.ps1` (si ferma, codice 3) | attivo dal 2026-12-16 |
| Input esterno durante una prova | `_tools/gioca-finestra.ps1`: scarta le immagini, ripete una volta, al secondo disturbo si ferma (codice 2); annuncio a schermo e conto alla rovescia | attivo dal 2026-12-16; provato sul Faro |
| Struttura completa del gioco nuovo (regola 13) | `_tools/nuovo-gioco.ps1` | attivo |
| Facce oltre quattro lati, difetti di mesh, triangoli contro il budget, scala, origine | `_tools/controlli/mesh.py`, in Blender senza interfaccia, su `.blend` o `.fbx`; lo lancia il cancello della modellazione | attivo dal 2026-12-16. Blocco: facce oltre quattro lati, spigoli con più di due facce, spigoli e vertici sciolti, facce doppie o ad area zero. Avviso: bordi aperti, normali incoerenti, budget, scala, origine. La quota di quad è scritta nell'esito senza soglia (regola 20 tolta il 2026-12-17). Non misura pezzi volanti e compenetrazioni |
| Nomi dei file dell'asset (regola 2, `CONVENZIONI.md`) | `_tools/controlli/nomi.ps1`, dal cancello | attivo dal 2026-12-16. Caratteri: blocco; convenzione: avviso |
| File salvati su disco e recenti | `_tools/cancello.ps1` | attivo dal 2026-12-16. La data si controlla solo se il passaggio è stato aperto con `-Apri` |
| Esito scritto in `08_test/cancelli/` | `_tools/cancello.ps1 -Gioco -Asset -Passaggio` | attivo dal 2026-12-16 per tutti i passaggi; controlli automatici propri solo per la modellazione, gli altri si registrano con `-AMano` |
| Mai salvare con il gioco aperto (regola 14) | modulo Python comune per Unreal | da costruire (audit, proposta 19) |
| Niente import senza "approvato" (regola 16) | `_tools/unreal_importa_fbx.py` con `_tools/controlli/asset_list.py` | attivo dal 2026-12-16. Provato dentro Unreal 5.9 (commandlet): asset non approvato respinto e niente importato (Faro e PipelineTest); asset approvato importato con triangoli e dimensioni giusti (PipelineTest, poi cancellato). Copre solo gli import fatti con questo script |
| Conferma prima di una spesa (regola 6) | impostazioni di progetto in `.claude/` | da costruire (audit, proposta 19) |
| Appoggio, compenetrazione, passaggi e vani in scena | `_tools/collaudo/scena_controllo.py`, nell'editor di Unreal via MCP: `await controlla(<config>)`; esito in `08_test/cancelli/scena_<livello>/` con tabella e vista dall'alto segnata | attivo dal 2026-12-16, tutto a livello **avviso**. Provato sul livello `L_StanzaFaro_Resa` del Faro e con il suo caso buono e cattivo (`await prova()`). Appoggio e compenetrazione si misurano sulla geometria visibile, non sulle collisioni; i passaggi sulle collisioni vere. Non lo lancia ancora `cancello.ps1`: l'esito si allega a mano |
| Criteri delle azioni | `_tools/collaudo/collaudo_azione.py` (guida la finestra, legge il log, passa o non passa per criterio, due foto da camere fisse) con il componente `BPC_RegistroCollaudo` costruito da `_tools/collaudo/registro_collaudo.py` | attivo dal 2026-12-16, a livello **avviso**. Provato sulla seduta del Faro e con un log buono e uno cattivo (`--prova`). Se la prova è disturbata si ferma con codice 2 e non dà esito. Non lo lancia ancora `cancello.ps1` |
| Imperfezioni e vano dall'asset (regola 19) | `_tools/geometria/imperfezioni.py`, in Blender: `superficie`, `pezzi`, `apri_vano`, `controlla` | attivo dal 2026-12-16, a livello **avviso**. Provato sui muri del Faro prima e dopo le imperfezioni e con il suo caso buono e cattivo (`--prova`). Non lo lancia ancora `cancello.ps1` |
| Registro di costi e tempi | `COSTI.csv` del gioco, scritto da `_tools/cancello.ps1` | attivo dal 2026-12-16: una riga quando il cancello è verde, con minuti dall'apertura, giri (uno per esecuzione del cancello) e bocciature (`-Bocciature`). Crediti e spesa si passano a mano (`-Crediti`, `-SpesaUsd`); la spesa stimata da `concept.py` e il riepilogo per asset sono da costruire (audit, proposta 26) |
| Bacheca del gioco rigenerata a ogni cancello | `_tools/bacheca.py`, lanciato in fondo a `cancello.ps1` | attivo dal 2026-12-16. Segnala sulla scheda gli asset presenti in una sola tra `STATO.md` e `ASSET_LIST.md`, il livello diverso e la colonna `Cartella` mancante; un suo errore non cambia l'esito del cancello. Provato sul Faro e con il suo caso buono e cattivo (`--prova`). Dal 2026-12-17 a cancello verde scrive anche le versioni web in `<gioco>/web/`; `--pubblica` fa la bacheca del sito (`_docs/PUBBLICAZIONE.md`) |
| Prova dei controlli stessi | `_tools/controlli/prova_controlli.ps1` con i casi di `_tools/controlli/prove/` | attivo dal 2026-12-16: mesh buona, a triangoli e con difetti; nomi; "approvato"; cancello verde e rosso su un gioco finto; più le prove interne di `imperfezioni.py`, `collaudo_azione.py`, `bacheca.py` e, dal 2026-12-17, dei controlli dei repository pubblici `segreti.py`, `licenze.py`, `lfs_peso.py` (`--prova`). La prova di `scena_controllo.py` gira solo dentro l'editor (`await prova()`) |

Restano testo, perché non si verificano da script: regole 15, 17, 18.

## Due precisazioni
- **Prototipo, blocchi grigi e basi di libreria non sono import nostri.** Volumi grigi costruiti in Unreal per provare scala, percorso e inquadratura si possono fare prima dell'ok sui modelli. La regola 16 riguarda gli asset nostri: quelli entrano nel motore solo quando sono segnati "approvato" in `ASSET_LIST.md`. Gli asset scaricati da Fab entrano quando la scheda visiva è approvata.
- **L'esito lo scrive `_tools/cancello.ps1`**, nel formato di `08_test/cancelli/ESITO_MODELLO.md`. All'inizio del passaggio `cancello.ps1 ... -Apri` (segna l'ora), alla fine lo stesso comando senza `-Apri`. I controlli della scheda che non hanno uno script si passano con `-AMano 'Controllo|valore|si'` (o `no`); quelli non passati finiscono in "Non verificato". "Verde" vuol dire: nessun blocco tra i controlli eseguiti. Un esito verde con voci non verificate non chiude il passaggio da solo: le voci vanno fatte a mano e registrate.
- **Avviso e blocco.** Un controllo a livello "avviso" non fa diventare rosso il cancello, ma sta scritto nell'esito e nella nota dei costi. I livelli stanno in testa a `_tools/controlli/mesh.py` (`LIVELLI`) e in `cancello.ps1`.

## Regole dei cancelli
- Una soglia nuova nasce come **avviso**; diventa **blocco** dopo il primo asset vero che la attraversa.
- Ogni controllo nuovo arriva con un caso buono e uno cattivo in `_tools/controlli/prove/` (attesi in `attesi.json`), oppure dentro lo strumento stesso con una funzione di prova che `prova_controlli.ps1` lancia, così una modifica al metodo che lo rompe si vede subito: dopo ogni modifica a un controllo o a una soglia si rilancia `_tools\controlli\prova_controlli.ps1`.
- Ciò che una lezione dice e uno script può verificare esce da `_docs/lezioni/` e diventa un controllo qui.
- La riga di `00_design/COSTI.csv` la scrive `cancello.ps1` a cancello verde; a mano solo per un esito scritto a mano. Giri e bocciature dell'utente sono i due numeri che contano: ogni bocciatura si registra con `-Bocciature 1` al giro successivo.
