# 14 — Fondamenti di game design

Si legge quando nasce l'idea di un gioco, quando si compila `00_design/GDD.md` e quando un prototipo "funziona ma non diverte". È l'ultima per numero, ma si usa per prima, insieme a `00_prototipo.md`. Parallelo VFX: sono le regole di regia e montaggio, non di resa; decidono perché si continua a guardare.

Fonte: le 20 tavole "Game Mechanics That Make Games Fun" di @gognaa (https://x.com/gognaa/status/2137959034422776174, 29 dicembre 2026), indicate dall'utente il 2026-12-30 come base per i nostri giochi. Qui sono riscritte con parole nostre; il numero è quello della tavola.

**Tutto è [L]: letto, mai provato da noi.** I numeri sono punti di partenza, li corregge il prototipo. Le righe [I] sono ipotesi nostre.

## Come si usa
1. **Prima idea, pilastri e ciclo di gioco** (`GDD.md`), poi le meccaniche. Una meccanica che non serve un pilastro non entra. [I]
2. **Le quattro basi** qui sotto si controllano in ogni gioco in cui si può sbagliare o perdere. [I]
3. **Due o tre meccaniche** dalle altre tabelle per il primo prototipo, scritte nel GDD con il motivo e la domanda a cui la prova deve rispondere. Metterle tutte insieme nasconde quale diverte. [I]
4. **Una alla volta nei blocchi grigi**, con i numeri in una variabile o in un Data Asset (scheda 07): si regolano giocando.
5. **Si tiene solo ciò che diverte.** Una riga in `DIARIO.md` per ogni prova: tenuta, cambiata, tolta. Se una regola di qui si conferma o si smentisce, si corregge questa scheda e la sigla diventa [P n].

All'utente e alla community non si mostra questa lista: si propongono due o tre idee in parole semplici, con il gioco famoso che fa la stessa cosa.

## Le quattro basi
| # | Meccanica | Perché funziona | Da dove si parte | Errore tipico | Esempio |
|---|---|---|---|---|---|
| 9 | **Pericolo annunciato** | Chi viene colpito dà la colpa a sé e riprova | Tre tempi: preparazione 0,6 s con posa e suono propri, colpo 0,1 s, recupero 0,8 s in cui tocca al giocatore | Troppo presto, la stessa preparazione per due attacchi diversi | Punch-Out!! |
| 14 | **Riprova immediata** | Un gioco difficile resta divertente se sbagliare costa poco | Di nuovo in gioco in meno di 1 s, un tasto, niente menu né conferme, ripartenza vicina, stato sempre uguale | Animazione di morte lenta che non si può saltare | Super Meat Boy |
| 13 | **C'ero quasi** | Vedere quanto mancava fa venire voglia di riprovare | Alla sconfitta una barra sola: dove sei arrivato, il tuo record, il traguardo; il tasto per riprovare subito sotto | Fingere che mancasse poco: ci si accorge e non ci si fida più | Cuphead |
| 18 | **Tensione e respiro** | Senza pause niente sembra intenso | Curva disegnata prima del livello; dopo un picco 20-30 s senza nemici e con musica calma; ogni picco più alto del precedente | Azione continua: dopo cinque minuti è rumore | Left 4 Dead |

## Scelte che pesano
| # | Meccanica | Perché funziona | Da dove si parte | Errore tipico | Esempio |
|---|---|---|---|---|---|
| 1 | **Rischio e premio** | Ci si spaventa da soli, per scelta | Accanto alla strada sicura una rischiosa, più veloce e con circa il triplo del premio; pericolo e premio nello stesso posto, visibili prima di scegliere | Premio così alto che la strada sicura non conviene mai | Burnout |
| 2 | **Lascia o raddoppia** | Più cresce il mucchio, più fa male perderlo | Ogni passo vale più del precedente; si incassa quando si vuole con un tasto; un errore porta via tutto | Incassare in automatico: sparisce la decisione | Tony Hawk's Pro Skater |
| 5 | **Una su tre** | Ogni partita diventa diversa e tua | A fine livello pausa e tre potenziamenti a caso, mai tutti dello stesso tipo; se ne tiene uno; devono cambiare il modo di giocare, non solo un numero | Un'opzione sempre migliore delle altre | Slay the Spire |
| 8 | **Una risorsa, due usi** | Non basta mai per tutte e due le cose | Una barra sola, per esempio per curarsi e per il colpo speciale; di solito basta per una; si riempie giocando bene | Farla ricaricare da sola: ci si nasconde e si aspetta | Hollow Knight |

## Ritmo e abilità
| # | Meccanica | Perché funziona | Da dove si parte | Errore tipico | Esempio |
|---|---|---|---|---|---|
| 3 | **Serie** | Premia chi non si ferma | Timer di 2 s che ogni colpo ricarica, alzando il moltiplicatore; numeri, colori e note che salgono | Una sola mossa ripetuta tiene viva la serie per sempre | Devil May Cry |
| 4 | **Tempismo perfetto** | Lo stesso tasto vale molto di più al momento giusto | Il tempo normale deve già funzionare; finestra perfetta di 80-120 ms, effetto triplo, lampo e suono propri | Segnale nascosto: non si va a tempo con ciò che non si vede o non si sente | Sekiro |
| 10 | **Attimo di gloria** | Sembra enorme perché il resto è basso | Prima pressione, poi 10 s inarrestabili con i ruoli invertiti; musica diversa; avviso negli ultimi 3 s | Darlo così spesso che diventa normale | Pac-Man |

## Profondità
| # | Meccanica | Perché funziona | Da dove si parte | Errore tipico | Esempio |
|---|---|---|---|---|---|
| 6 | **Combinazioni** | Due cose deboli insieme diventano assurde: sembra di aver rotto il gioco | Una o due etichette per oggetto; almeno un terzo reagisce alle etichette degli altri; alcuni effetti moltiplicano invece di sommare | Bilanciare finché niente è mai troppo forte | Balatro |
| 7 | **Ognuno ha il suo contrario** | Nessuna arma risolve tutto, quindi ci si adatta | Tre tipi in cerchio: ognuno batte uno e perde con uno; si capisce da forma e colore; gruppi misti | Contrari così forti che lo scontro è deciso prima di iniziare | Pokémon |
| 20 | **Regole che si scontrano** | Chi gioca inventa cose che non avevamo previsto | Regole generali, non eventi scritti: "il fuoco brucia l'erba", ovunque, anche per giocatore e nemici; ogni cosa nuova ne tocca almeno altre due; i trucchi divertenti e leali restano | Bloccare le soluzioni furbe perché funzioni solo la nostra | Breath of the Wild |

## Mondo e scoperta
| # | Meccanica | Perché funziona | Da dove si parte | Errore tipico | Esempio |
|---|---|---|---|---|---|
| 15 | **Premio a sorpresa** | Il bello è non sapere | Sempre qualcosa, mai vuoto; premio enorme circa 1 volta su 20, garantito dopo 30; circa 2 s di attesa prima di mostrarlo | Vendere la sorpresa per soldi veri: è azzardo | Vampire Survivors |
| 17 | **Scorciatoia nascosta** | Chi la trova si sente più furbo del gioco | Una per livello, con un piccolo indizio; serve abilità per usarla; fa risparmiare il 10-15% del tempo | Nasconderla così bene che nessuno la trova | Super Mario Bros. |
| 19 | **Attrezzi che aprono il mondo** | Il mondo è lo stesso, sei tu a essere cambiato | Tre posti che si vedono presto e non si raggiungono; poi un attrezzo che li apre tutti e serve anche nel resto del gioco; si ripassa lì poco dopo averlo avuto | Un attrezzo che apre una porta sola e non si usa più | Metroid |

## Sfida con altri o con sé stessi
| # | Meccanica | Perché funziona | Da dove si parte | Errore tipico | Esempio |
|---|---|---|---|---|---|
| 11 | **Rimonta** | Tutti credono di poter ancora vincere | Si misura il distacco (distanza, punti, vite); a chi è indietro oggetti migliori, un'occasione e non una vittoria; l'aiuto cala mentre recupera | Rallentare chi è in testa senza un motivo visibile: sembra un imbroglio | Mario Kart |
| 12 | **Spazio che si chiude** | La mappa spinge le persone insieme e porta al finale | Zona sicura che si stringe in cinque passi, il successivo visibile 30 s prima; danno fuori zona che cresce; finale in uno spazio minuscolo | Chiudere così in fretta che uccide la zona e non gli avversari | Fortnite |
| 16 | **Contro il tuo fantasma** | L'avversario è sempre del tuo livello | Partita migliore registrata 20 volte al secondo (posizione e rotazione); fantasma trasparente senza collisioni; distacco in diretta | Offrire solo il record del mondo | Trackmania |

## Note per Unreal [I]
- **Tempismo (4) e serie (3):** finestre in secondi, mai in fotogrammi. A 60 fotogrammi al secondo 100 ms sono 6 fotogrammi: il ritardo di mouse, schermo e audio ne mangia una parte, quindi si regola nella finestra di gioco vera.
- **Riprova immediata (14):** non si ricarica il livello; si rimettono a posto posizioni e stato in memoria. Va deciso all'inizio: ogni oggetto che cambia deve sapersi azzerare.
- **Combinazioni (6) e regole che si scontrano (20):** le etichette sono Gameplay Tags; le regole stanno in un componente comune, non in ogni Blueprint.
- **Pericolo annunciato (9):** i tre tempi sono sezioni della clip (Anim Montage); la posa di preparazione si legge dalla sagoma, alla distanza vera di gioco.

## Limiti
La fonte promette giochi che creano dipendenza: non è il nostro obiettivo. Prendiamo ciò che rende interessante una scelta. Restano fuori, come dicono anche le tavole 13 e 15, i quasi-successi finti e le sorprese vendute per soldi veri.

Le tavole sono un catalogo di meccaniche, non un corso intero. Non parlano di obiettivi del giocatore, di come si insegna un gioco, di curva di difficoltà lunga, di economia e di come si osserva chi prova. Quando uno di questi temi serve, si cerca una fonte e si aggiunge qui.

## Controllo prima di chiudere il GDD
- [ ] Ogni meccanica scelta serve un pilastro e ha la sua domanda da provare.
- [ ] Il suo "errore tipico" è stato riletto e non è nel progetto.
- [ ] Le quattro basi hanno una risposta, anche "qui non serve, perché…".
- [ ] C'è almeno una scelta in cui nessuna opzione è sempre la migliore.
