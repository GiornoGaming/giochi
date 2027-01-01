# 12 — Collaudo

Si legge prima di scrivere "fatto" su qualsiasi asset, e ogni volta che si lancia una prova in gioco.

Sigle: [P n] provato nella prova n; [L] letto e mai provato; [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi; [I] ipotesi.

## Ingressi richiesti
- Asset o livello al passaggio dichiarato; cancello del passaggio verde (schede 03-11).
- Ok esplicito dell'utente su modello e texture, se la prova è in Unreal (regola 16). La regola 14 ("si finisce con il gioco aperto") vale solo dopo quell'ok, mai prima.
- Asset su disco più recenti dei sorgenti: controllo delle date prima di ogni prova. [P 3]
- Un solo editor e una sola finestra di gioco per progetto (sotto).

## Passi
**1. Regola del "fatto".** "Fatto" si scrive solo con l'esito del collaudo allegato: file di esito più foglio di immagini. Mai su un'immagine ferma. [P tripo]
- Un personaggio dato per buono da un fotogramma è stato bocciato in gioco: bottoni dentro il cappotto nel salto, cappotto bucato da sotto (guscio senza spessore), pantaloni tagliati dalla bocca degli stivali.
- Le animazioni si approvano in gioco o su una sequenza registrata lì. Fogli di fotogrammi e strobo sono controlli interni, non materiale per l'ok. [P 3]

**2. Collaudo fisso per tipo.**

| Tipo | Collaudo | Sigla |
|---|---|---|
| Personaggio | Blender: giro di 8 direzioni per 3 altezze **a facce posteriori nascoste**, sei pose estreme. Gioco: fermo, camminata, corsa, salto, azioni previste; camera bassa (da sotto il cappotto), alta, e vicina ai raccordi (stivali e pantaloni, bottoni e cappotto); sequenze, non fotogrammi | [P tripo] |
| Prop interattivo | Scala contro il personaggio, appoggio, collisione, scheda azione completa | [P 6] più [I] |
| Livello | Controllo di appoggio e compenetrazione verde, giro a piedi sui punti, camera che non entra nei muri, tempo di fotogramma contro l'obiettivo, anche sulla build pacchettizzata (passo 5b) | [P 6, P 9]; build [L Stefan] |
| Effetto | Sequenza da tre camere a esposizione bloccata, costo con effetto acceso e spento, tetto di costo scritto prima | [P 7]; particelle e overdraw mai misurati |
| Audio | File nello standard, log degli eventi, giro registrato e analizzato, obiettivo di mix scritto prima, poi l'ascolto dell'utente | [P 8]; obiettivo di mix: da definire |
| Interfaccia | Giro completo con tastiera e con pad, 1080p e 1440p, margine di sicurezza, contrasto misurato, pausa | [P 10]; contrasto a 1440p aperto |

- Nei personaggi: gusci aperti con spessore verso l'interno; accessori rigidi (bottoni) con i pesi della stoffa che hanno sotto; gambale degli stivali sul polpaccio. [P tripo]
- Azioni su un oggetto: criteri e soglie nella scheda 07 (scivolamento, distanza, aggancio, tasto ripetuto). Soglie da tarare [I].

**3. Protezione dalle prove disturbate** (un tasto o un mouse toccati durante la prova la invalidano). [P 6-10]

| # | Misura | Stato oggi |
|---|---|---|
| 1 | Prova non valida = prova ripetuta: si scartano le immagini e si ripete una volta; al secondo disturbo ci si ferma e lo si dice | Attivo in `gioca-finestra.ps1` (2026-12-16). Disturbo = input esterno (tastiera, mouse, altro programma) o finestra di gioco che perde il primo piano. Rilascia i tasti, cancella le immagini del tentativo, ripete da capo; al secondo disturbo esce con codice 2. Provato sul Faro con un disturbo simulato. **Limite:** la ripetizione riparte dallo stato in cui il gioco si trova, non riavvia il livello: se la sequenza dipende dalla posizione di partenza si rilancia `prova-gioco.ps1` e si rifà |
| 2 | Blocchi brevi sotto il minuto, ciascuno valido o ripetuto | Attivo come avviso: ogni chiamata è un blocco, e una sequenza stimata oltre i 60 secondi riceve l'avviso di dividerla |
| 3 | Annuncio e conto alla rovescia prima di partire | Attivo: avviso rosso a schermo, in primo piano, con il conto alla rovescia (`-ContoAllaRovescia`, 5 secondi se non indicato), anche prima della ripetizione. L'annuncio in chat resta da fare |
| 4 | Una sola finestra di gioco: se `gioca-finestra.ps1` ne trova due si ferma | Attivo: codice 3 e l'elenco dei processi. `-Gioco <cartella>` guarda solo le finestre di quel progetto. `prova-gioco.ps1` chiude già da solo le finestre precedenti dello stesso progetto e avvisa se trova più editor |
| 5 | `guida-gioco.ps1` ritirato; funzioni utili in `gioca-finestra.ps1` | Fatto: `giu:w` / `su:w` (tasto tenuto durante una foto) e i tasti insieme (`shift+w:900`) sono in `gioca-finestra.ps1`; `guida-gioco.ps1` è stato tolto |
| 6 | Input generato dal gioco stesso (componente di prova che esegue la sequenza e scrive il log) | Valutato il 2026-12-16, non sviluppato. **Esito: fattibile, da fare come passo successivo; la prova fatta non è conclusiva.** Due strade. (a) `InputToolset.ApplyInput` dell'MCP di Unreal: preme tasti o azioni Enhanced Input nel gioco in PIE senza primo piano della finestra e dice se un gestore ha risposto. Provato in PIE sul Faro: i tasti arrivano (W tenuto 107 tick, `IA_Move` riconosciuta), ma il personaggio non si è mosso perché in PIE il livello parte con un altro personaggio (`BP_GuardianoProva`, senza gestore del movimento); con il personaggio giusto non è stato provato. Vale solo in PIE o in un gioco con l'MCP acceso, non nella finestra di `prova-gioco.ps1`. (b) Il componente `BPC_RegistroCollaudo` esegue già da dentro il gioco parte della sequenza (teletrasporto al punto di prova, cambio camera): manca solo la pressione del tasto dell'azione, che in Blueprint si può dare per le azioni Enhanced Input (`InjectInputForAction`) ma non per un tasto grezzo come il C della seduta. Guadagno atteso: niente prove invalidate da input esterni (sul PC di prova un programma manda un input ogni 50 secondi; `collaudo_azione.py` oggi lo aggira aspettandolo, circa 35 secondi persi per blocco). Regola che ne segue: le azioni nuove si legano a un'azione Enhanced Input, non a un tasto grezzo |

Non si blocca la tastiera dal sistema: toglierebbe il controllo all'utente mentre la prova gira.

**4. Prove sempre visibili e annunciate.** [P 6-10]
- **Si prova solo ciò che si è toccato** (utente, 2026-12-30). Cambiata una schermata, si apre quella schermata e si guarda; le prove automatiche di altre parti del gioco non si rilanciano. Il giro completo si fa una volta sola, alla fine, e solo se la modifica può aver toccato altro.
- Ogni prova di gioco sta sullo schermo dell'utente, in primo piano, e si annuncia prima: "sta per partire, non toccare tastiera e mouse".
- Si controlla subito la prima foto: se è nera o mostra un'altra finestra, ci si ferma e lo si dice. `gioca-finestra.ps1` si ferma da solo (codice 4) se la prima foto è quasi nera; che mostri la finestra giusta si guarda a occhio.
- Le prove si lanciano da PowerShell: da bash gli argomenti si spezzano e la mappa non parte (schermo nero).
- Vale anche in Blender: prove, render e controlli da script si vedono nel Blender aperto (oggetti in viewport, inquadratura sul pezzo, render nell'editor immagini), non solo PNG su disco.
- Vale anche in Unreal: import, spostamenti, sostituzioni e test si fanno con il livello aperto in viewport e la camera dell'editor sul pezzo che si tocca.

**5. Una sola finestra di gioco e un solo editor.** [P 3]
- Per progetto: un editor e al massimo una finestra di gioco.
- **Nell'editor lavora un agente solo** (utente, 2027-01-01). Gli altri, in parallelo, stanno fuori da Unreal: modelli in Blender, concept, suoni, ricerche, testi. Consegnano file, e chi ha l'editor li importa. Più agenti sullo stesso editor si bloccano a vicenda e il gioco non avanza.
- Mai salvare nell'editor con una finestra di gioco aperta: i file sono bloccati, il salvataggio fallisce in silenzio (errore 32) e in gioco resta la versione vecchia.
- Dopo un salvataggio si controllano le date dei file su disco. Le misure nel PIE non bastano: usano la memoria dell'editor, non il disco.

**5b. Dallo studio di Stefan** (decisioni del 2026-12-16). Il suo gioco del jam, senza collaudo, era pieno di bug: conferma i nostri cancelli e ne aggiunge tre. [L Stefan]
- **Collaudo sulla build pacchettizzata.** Dal primo livello giocabile in poi, il collaudo del livello e il tempo di fotogramma si fanno anche sulla build pacchettizzata, non solo nel PIE o nella finestra di `prova-gioco.ps1`. Build con Unreal Automation Tool (`RunUAT BuildCookRun`), lanciata dall'agente, in `09_delivery/build/` (fuori da git), con `_tools/build-gioco.ps1 -Gioco <cartella> [-Avvia]` (provato sul Faro il 2026-12-16: 4 minuti, il gioco parte). Il tempo di fotogramma si legge nella build Development con la console (`stat unit`). Motivo: a Stefan la build installata come app girava lenta e lo ha scoperto tardi.
- **Lista di controllo di transizioni e animazioni di danno.** Prima di dire "fatto" su un personaggio giocabile o un nemico: ogni passaggio tra stati (fermo, camminata, corsa, salto, atterraggio, azione, uscita dall'azione) e ogni reazione (colpito, danno, morte, rialzarsi se previsto) esiste ed è vista in gioco. Una transizione o una reazione mancante è un difetto, anche se le clip singole sono buone. Stefan le aveva dimenticate.
- **Playtest con persone esterne.** Quando un livello è giocabile dall'inizio alla fine: almeno una persona che non ha visto il lavoro gioca senza istruzioni oltre quelle del gioco; si annota dove si blocca, cosa non capisce, cosa salta. È lo stop dell'utente, non un controllo automatico. Le note vanno nel `DIARIO.md` del gioco e i difetti tornano alla scheda del passaggio.

**6. Chiusura del giro.** Se il lavoro è giocabile e l'ok della regola 16 c'è, si lancia `_tools/prova-gioco.ps1 -Gioco <cartella>`: si apre la finestra di gioco sul livello di prova, senza passare dall'editor. Si controlla da soli su un'immagine che il livello parta e si veda bene, poi si fa il collaudo del tipo.

## Cancello d'uscita
| Controllo | Strumento |
|---|---|
| Esito del collaudo del tipo allegato (file di esito più foglio) | `_tools/cancello.ps1 -Passaggio collaudo` scrive il file di esito; i controlli del collaudo fisso si passano con `-AMano`, perché uno script che li esegue è da costruire (audit, proposta 19) |
| Nessun input esterno durante la prova | `_tools/gioca-finestra.ps1` |
| Prova invalida ripetuta in automatico | `_tools/gioca-finestra.ps1` (una ripetizione, poi codice 2) |
| Una sola finestra di gioco | `_tools/prova-gioco.ps1` (chiude le precedenti) e `_tools/gioca-finestra.ps1` (si ferma, codice 3) |
| Salvataggio rifiutato con finestra di gioco aperta, poi date controllate | da costruire (audit, proposta 19) |
| Asset su disco più recenti dei sorgenti | in parte: `cancello.ps1 -File ...` controlla le date contro l'apertura del passaggio; il confronto con i sorgenti è da costruire (audit, proposta 19) |
| Collaudo delle azioni (scivolamento, raggio, aggancio, tasto ripetuto, uscita) | `_tools/collaudo/collaudo_azione.py <config>` (scheda `07_interazione.md`); esito in `08_test/cancelli/azione_<nome>/` |
| Appoggio e compenetrazione del livello | `_tools/collaudo/scena_controllo.py` nell'editor (scheda `08_scena_resa.md`); esito in `08_test/cancelli/scena_<livello>/` |
| Niente lavoro pesante a ogni fotogramma (C++): asset caricati, oggetti creati, file letti o scritti dentro `Tick` | `_tools/controlli/ogni_fotogramma.py <cartella del gioco>`, dopo ogni modifica al codice. Avvisa se si cercano attori in tutto il livello. Non vede i Blueprint |
| Tempo di fotogramma sulla build pacchettizzata | build con `_tools/build-gioco.ps1`; lettura del tempo di fotogramma a mano (`stat unit`), registrata con `-AMano`; misura automatica da costruire |
| Transizioni e reazioni di danno tutte viste in gioco | a mano, lista del passo 5b, con `-AMano` |
| Playtest esterno (livello giocabile dall'inizio alla fine) | note nel `DIARIO.md`; stop dell'utente |

## Stop per l'utente
- Personaggio: terzo controllo, dopo blocco delle forme e modello con texture: il collaudo in gioco (audit, proposta 17).
- Audio: ascolto. Interfaccia: prova a mano.
- Livello giocabile dall'inizio alla fine: playtest con almeno una persona esterna (passo 5b).
- Se la prova automatica è invalidata due volte, ci si ferma e si avvisa.

## Strumenti
- `_tools/prova-gioco.ps1 -Gioco <cartella>`: apre il livello senza editor. Opzioni: `-Mappa`, `-Risoluzione 1920x1080`, `-SchermoIntero`, `-Cattura file.png`, `-Extra '-RegistraAudio'`.
- `_tools/gioca-finestra.ps1 -Azioni ... -Cartella ... [-Gioco <cartella>] [-ContoAllaRovescia 5]`: guida la finestra aperta con prova-gioco. Azioni: tasti tenuti (`a:1200`), tasto breve (`e`), tasti insieme (`shift+w:900`), `giu:w` ... `su:w` (tasto giù durante una foto), `attesa:800`, `mouse:dx`, `mousev:dy`, `clic:x,y`, `punta:x,y`, `foto:file.png`. Tasti: w a s d e c f spazio shift esc invio e frecce. Codici di uscita: 0 valida, 2 disturbata due volte, 3 più finestre di gioco, 4 prima foto nera. Si lancia con `&` da PowerShell, non con `powershell -File` (l'elenco delle azioni arriverebbe come una stringa sola).
- `_tools/cancello.ps1 -Gioco <cartella> -Asset <nome> -Passaggio collaudo`: scrive l'esito e la riga dei costi.
- `mousev` alza o abbassa la visuale per guardare il personaggio da sotto o da sopra.
- `_tools/animazione/strobo_appoggio.py` e `foglio_fotogrammi.py`: controlli interni sulle clip.
## Lezioni collegate
- `_docs/lezioni/prove_in_gioco.md`
- `_docs/lezioni/unreal_editor.md`
