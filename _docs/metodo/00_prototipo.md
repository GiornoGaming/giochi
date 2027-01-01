# 00 — Blocchi grigi e prototipo giocabile

Si legge quando si costruisce il gameplay di un gioco nuovo e ogni volta che si prova un'idea. È il terzo passo di `CLAUDE.md` ("Come si lavora", 2026-12-17), ma non aspetta gli asset: si gioca appena c'è l'idea, mentre concept e asset vanno avanti. Parallelo VFX: previs e layout accanto al lavoro sugli asset.

Niente di questa scheda è stato ancora provato su un gioco vero: il primo prototipo la corregge.

## Ingressi richiesti
- L'idea in due frasi e la meccanica da provare, in `00_design/GDD.md`. Le meccaniche si scelgono con `14_game_design.md`: due o tre, provate una alla volta.
- I concept di ambiente e personaggi, se ci sono già: danno scala e atmosfera, non servono per partire.
- Niente `ASSET_LIST.md`, niente ok intermedi.

## Passi
1. **Base cercata prima** (regola 18): un template di Unreal o un progetto di esempio di Epic che fa già qualcosa di vicino, poi Fab, poi ricerca online (`_docs/FAB-PUNTI-DI-PARTENZA.md`). In `00_design/DECISIONI.md` una riga: cosa si è scelto e cosa si è scartato.
2. **Progetto Unreal dalla base**, in `07_progetti/unreal/`. Si parte da qualcosa che gira già e lo si modifica.
3. **Livello a blocchi grigi.** Volumi semplici costruiti in Unreal: scala, percorso, inquadratura. Niente luce curata, niente materiali.
4. **Personaggio: il manichino** con le sue animazioni, così com'è.
5. **Oggetti: cubi o asset di libreria usati come sono.** Il look si decide sui concept, non qui.
6. **La meccanica** si prende dalla base e si modifica. Si costruisce da zero solo il pezzo che nella base manca.
7. **Due tasti per chi prova**, dal primo giocabile (utente, 2027-01-01; il pannello è già in DamnCactus con Tab):
   - **pannello di taratura**: i numeri che decidono se diverte (camera, velocità, tempi, costi) si cambiano giocando, senza ricompilare;
   - **trucchi**: riempire o svuotare le risorse, darsi i soldi per provare un acquisto, avere tutti gli oggetti, tornare all'inizio. Serve ad arrivare subito al punto da provare.
   I trucchi stanno fuori dalla build pubblica, non scrivono nei salvataggi, e a schermo si vede che sono stati usati: un giudizio sul ritmo dato con i trucchi non vale.
8. **Si gioca.** `_tools/prova-gioco.ps1 -Gioco <cartella>`, a schermo e annunciato. Mai salvare nell'editor con la finestra di gioco aperta.
9. **Dopo ogni giro, una riga in `DIARIO.md`:** cosa diverte, cosa no, cosa cambia al giro dopo. Se non diverte, si rilegge `14_game_design.md`: prima le quattro basi, poi l'errore tipico della meccanica provata.

## Più versioni con un tasto (facoltativo)
[I] L'utente non ne è convinto: si propone solo quando una meccanica ha due o tre strade davvero diverse e a parole non si sceglie. Le versioni stanno nello stesso livello, si passa dall'una all'altra con un tasto, e quelle scartate si tolgono dal codice appena si è scelto. Durante una diretta se ne costruisce una alla volta. Se al primo uso non aiuta a decidere, questa sezione si cancella.

## Cosa non si fa qui
- Cancelli, esiti in `08_test/cancelli/`, stop per l'utente.
- Tavole, modelli nostri, texture, rig.
- Rifinire. Un difetto che non cambia la risposta a "diverte?" resta dov'è.

Un segnaposto nostro (per esempio un modello grezzo di Turbo) si importa a mano dall'editor: `_tools/unreal_importa_fbx.py` rifiuta ciò che non è "approvato" in `ASSET_LIST.md`, ed è giusto così per gli asset nostri.

## Restano valide anche qui
- Nomi e cartelle (regole 1 e 2), decisioni scritte (regola 5), nessuna spesa o installazione senza ok (regola 6).
- Asset di terzi non ridistribuibili mai in un repository pubblico (regola 10, `00_design/TERZI.md`).

## Uscita
L'utente gioca e dice che la meccanica regge. Allora si compila `00_design/ASSET_LIST.md` con ciò che il gioco usa davvero, guardando i concept, e per ogni voce si scrive la strada:
- **base di libreria da modificare** (il caso normale), con fonte e licenza;
- **da zero**, solo se la ricerca non ha dato niente, e allora vale la catena dell'asset (schede 01-06).

Ciò che il gioco non usa non si costruisce.
