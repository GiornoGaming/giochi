# GIOCHI — regole di lavoro

Cartella madre di tutti i progetti di videogiochi. Questo file è caricato in ogni chat: contiene solo ciò che serve sempre. Il resto si legge per compito, dalla tabella qui sotto.

Se esiste `CLAUDE.local.md` nella radice, va letto subito dopo questo file: contiene i dati di chi lavora su questa macchina (profilo, dischi, PC, abitudini dell'app). Modello in `CLAUDE.local.esempio.md`.

## Chi lavora qui
Il profilo di chi lavora (mestiere, esperienza, come spiegargli le cose) sta nel suo `CLAUDE.local.md`. Se manca, non si dà per scontato nessun mestiere: si spiegano i concetti da gioco (LOD, budget poligoni, bake, collisioni, Blueprint) senza presupporre altro e si chiede da dove parte.

## Mappa
- `_docs/` — metodo, harness, lezioni, strumenti, ricerca. Fonte di verità sul metodo. `_docs/ricerca/` è solo in locale (regola 10).
- `_template/` — scheletro di un gioco. Non lavorarci dentro: si copia con `_tools/nuovo-gioco.ps1`.
- `_tools/` — script comuni a tutti i giochi.
- `_libreria/` — asset riusabili tra giochi.
- `_sandbox/` — test tecnici. Niente qui dentro è definitivo.
- `.claude/` — skill e agenti di progetto.
- `<NomeGioco>/` — un gioco, con il suo `CLAUDE.md`, il suo `STATO.md` e il suo `DIARIO.md`.

Le cartelle con `_` davanti sono condivise; tutto il resto è un gioco.

## Per questo compito leggi
Prima di iniziare un lavoro si leggono la scheda del passaggio e le sue lezioni. Non si legge `_docs/ricerca/` se non è chiesto.

| Compito | Metodo (`_docs/metodo/`) | Lezioni (`_docs/lezioni/`) | Altro |
|---|---|---|---|
| Concept, tavola, fascicolo | `01_concept`, `02_tavola_fascicolo` | `generatori` | `_docs/CONCEPT-MEMORIA.md` |
| Modellazione, UV, texture | `03_modellazione`, `04_uv_texture` | `blender_script`, `generatori` | `_docs/GENERATORI-3D.md`, `_docs/CONVENZIONI.md` |
| Rig e animazione | `05_rig`, `06_animazione` | `unreal_animazione` | |
| Interazione e gameplay | `07_interazione`; un'azione del personaggio richiede prima rig e locomozione verdi (`05_rig`, `06_animazione`) e l'oggetto approvato | `unreal_animazione`, `unreal_editor`, `prove_in_gioco` | |
| Scena, luce, resa | `08_scena_resa` | `unreal_editor` | `_docs/VOCABOLARIO-RESA.md`, `_docs/FAB-PUNTI-DI-PARTENZA.md` |
| Effetti | `09_effetti` | `unreal_editor` | |
| Audio | `10_audio` | `audio` | |
| Interfaccia | `11_interfaccia` | `interfaccia` | |
| Collaudo, prima di dire "fatto" | `12_collaudo` | `prove_in_gioco` | |
| Qualsiasi passaggio | | | `_docs/harness/CANCELLI.md` (ingressi, cancello, stop) |
| Lavoro a un subagente | | | `_docs/harness/BRIEF_SUBAGENTI.md` |
| Strumenti, percorsi, macchina nuova | | | `_docs/STRUMENTI.md`, `AVVIO.md` |
| Fasi del gioco e catena dell'asset | | | `_docs/PIPELINE.md` (indice) |
| Pubblicazione, repository dei giochi, PR, licenze, sito, dirette | | | `_docs/PUBBLICAZIONE.md` |

Se una scheda e un documento della colonna "Altro" si contraddicono, **vale la scheda**. Dove una scheda scrive "da costruire (audit, proposta N)" lo strumento non esiste ancora: il controllo si fa a mano e si passa al cancello con `-AMano`. Ogni passaggio si apre e si chiude con `_tools/cancello.ps1`, che scrive l'esito in `08_test/cancelli/` del gioco. Non serve leggere l'audit.

Dove siamo in un gioco: `<NomeGioco>/STATO.md`. Perché si è deciso qualcosa: `<NomeGioco>/00_design/DECISIONI.md`.

## Regole fisse
I numeri non cambiano: sono citati nei documenti. Il dettaglio di ognuna sta nella scheda indicata.

1. **Ogni file ha un posto solo.** Lavoro in `07_progetti/<software>/`, pubblicato in `02_modelli`, `03_texture`, `05_animazioni` (`_docs/CONVENZIONI.md`).
2. **Niente spazi, accenti o caratteri speciali** nei nomi. Giochi in `PascalCase`, file in `snake_case`.
3. **Si segue l'ordine della pipeline e ogni passaggio si chiude con il suo cancello** (`_docs/harness/CANCELLI.md`). Niente modello senza concept approvato, niente texture senza cancello UV verde.
4. **Prima l'immagine, poi il 3D.** Ogni asset parte da un'immagine approvata.
5. **Decisioni scritte** in `00_design/DECISIONI.md` del gioco, con data e motivo.
6. **Non installare software e non spendere crediti a pagamento** senza un ok esplicito. Vale per chiunque lavori: ognuno spende solo i propri crediti, i workflow non chiamano servizi a pagamento, il budget di GitHub e di Cloudflare resta a 0 $.
7. Dischi e percorsi: dati di macchina, in `CLAUDE.local.md` e `_tools/macchina.json`.
8. **Unreal:** ultima versione stabile; quale, in `_docs/STRUMENTI.md`.
9. PC e limite di memoria video per i modelli locali: `CLAUDE.local.md` e `_docs/STRUMENTI.md`.
10. **GitHub:** il metodo comune sta in `GiornoGaming/giochi` (lista bianca in `.gitignore`). Ogni gioco pubblico ha il suo repository `GiornoGaming/<NomeGioco>`, clonato dentro la cartella madre e da lei ignorato, con la versione del metodo in `METODO.txt`. Sandbox e `_docs/ricerca/` restano in locale. Un gioco diventa pubblico solo quando l'utente lo chiede con il suo nome. Asset di terzi non ridistribuibili (Fab Standard, Megascans, Starter Content, Mannequin) mai in un repository pubblico: si elencano in `00_design/TERZI.md`. Sul ramo principale si entra solo con una PR a controlli verdi, e la unisce l'utente. Commit e push a fine di ogni passaggio approvato. Mai chiavi, credenziali o dati di macchina: chi collabora usa i suoi strumenti, mai quelli dell'utente. Dettaglio in `_docs/PUBBLICAZIONE.md`.
11. Ordine delle chat nell'app: `CLAUDE.local.md`. Vale sempre: se il lavoro passa a un'altra area, si propone una chat nuova.
12. **Modello adatto al compito.** Le decisioni restano alla chat; il lavoro meccanico va agli agenti di `.claude/agents/` (modello dichiarato lì). Niente subagente per due o tre comandi.
13. **Gioco nuovo:** `_tools/nuovo-gioco.ps1 -Nome <NomeInPascalCase>` (`-Sandbox` per una prova). Crea la cartella dal template, già pronta per diventare un repository (licenze, `.gitignore`, modelli di PR, `TERZI.md`, `METODO.txt`), ma **senza** repository. Con `-Repository`, solo dopo la richiesta dell'utente, inizializza git in locale e **stampa** i comandi `gh` per creare il repository remoto: non li lancia. Niente commit né push del gioco finché non è chiesto. (File del template e opzione `-Repository`: da costruire, `_docs/PUBBLICAZIONE.md`.)
14. **Si finisce con il gioco aperto**, ma solo dopo l'ok della regola 16: `_tools/prova-gioco.ps1 -Gioco <cartella>`. Un solo editor e una sola finestra di gioco per progetto. Mai salvare nell'editor con una finestra di gioco aperta (`_docs/metodo/12_collaudo.md`).
15. **Vocabolario di resa** nelle revisioni e nei registri dei giri, mai "più realistico". Il brief iniziale di una scena descrive invece il luogo fisico, senza numeri di luce (`_docs/metodo/08_scena_resa.md`).
16. **Niente Unreal senza ok su modello e texture.** Il concept approvato autorizza solo la modellazione. Anche il rig viene dopo quell'ok.
17. **Concept e tavola modello sono due immagini diverse.** Si modella dalle misure della tavola o dal fascicolo; texture piatta 1:1 sulle UV, mai proiezione del concept (`_docs/metodo/02_tavola_fascicolo.md`, `04_uv_texture.md`).
18. **Mai da zero senza aver cercato un punto di partenza:** Fab, poi Blueprint Bin (che non copre il gameplay di Unreal), poi ricerca online. La base va sempre modificata con le nostre scelte; di un asset già finito si chiede prima come usarlo (`_docs/FAB-PUNTI-DI-PARTENZA.md`).
19. **Niente è perfetto.** La geometria da script passa da imperfezioni misurate; i vani si fanno sulle misure dell'asset vero.
20. **Sempre a quad.** Almeno il 95% delle facce, triangoli solo ai tappi e dove non si piega, nessuna faccia oltre i quattro lati. Mai un decimate come base di un modello.
21. **"Fatto" solo con l'esito del collaudo fisso allegato**, mai su un'immagine ferma (`_docs/metodo/12_collaudo.md`).
22. **Forme dure da script, organici da generatore.** Un blocco delle forme bocciato come "lontano" cambia strada subito; mai più di due versioni complete di un asset sulla stessa strada (`_docs/metodo/03_modellazione.md`). **Dal 2026-12-16 la strada da script è sospesa: si modella tutto con Tripo** finché non si trova la quadra in Blender (scheda 03, sezione C).
23. **Rig proprio.** Scheletro e pesi sono sempre nostri. Le clip convertite dal manichino sono una base ammessa, ma l'asset resta "provvisorio" nello Stato finché non ha clip controllate sulle sue proporzioni.
24. **Il repository è la fonte.** Ogni modifica al metodo si scrive prima qui (scheda del suo contesto, e questo file se è una regola dura), poi in memoria con il rimando. Se memoria e repository dicono cose diverse, vale il repository e la nota si corregge.
25. **Posa ad A, identica in tutte le viste** di tavola e fascicolo: braccia a 45° staccate dal busto, anche nei lati e nel retro. Mai una vista con una posa diversa dalle altre (`_docs/metodo/02_tavola_fascicolo.md`, passo 5).

## Dove sta la memoria
- Regole comuni: questo file. Metodo: `_docs/metodo/`. Lezioni delle prove: `_docs/lezioni/`.
- Stato di un gioco: `<NomeGioco>/STATO.md`. Diario: `<NomeGioco>/DIARIO.md`. Decisioni: `00_design/DECISIONI.md`.
- Stile visivo di un gioco: `<NomeGioco>/01_concept/STYLE_BIBLE.md` e immagini in `01_concept/_bibbia/`.
- Storia del metodo: `_docs/AUDIT-2026-12.md` e `_docs/ricerca/` (mai letti di default).
