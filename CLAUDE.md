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
- `_reference/` — bibbia delle reference dell'utente (immagini e link), per tipo di gioco e per elemento. Solo in locale (regola 10).
- `_sandbox/` — test tecnici. Niente qui dentro è definitivo.
- `.claude/` — skill e agenti di progetto.
- `<NomeGioco>/` — un gioco, con il suo `CLAUDE.md`, il suo `STATO.md` e il suo `DIARIO.md`.

Le cartelle con `_` davanti sono condivise; tutto il resto è un gioco.

## Per questo compito leggi
Prima di iniziare un lavoro si leggono la scheda del passaggio e le sue lezioni. Non si legge `_docs/ricerca/` se non è chiesto.

| Compito | Metodo (`_docs/metodo/`) | Lezioni (`_docs/lezioni/`) | Altro |
|---|---|---|---|
| Idea di gioco, meccaniche, GDD; un prototipo che non diverte | `14_game_design` | `prove_in_gioco` | `_template/00_design/GDD.md` |
| Blocchi grigi, prototipo giocabile | `00_prototipo` | `prove_in_gioco`, `unreal_editor` | `_docs/FAB-PUNTI-DI-PARTENZA.md` |
| L'utente manda una reference (immagine, link, video) | | | `_docs/CONVENZIONI.md`, "Reference" |
| Concept, tavola, fascicolo | `01_concept`, `02_tavola_fascicolo` | `generatori` | `_docs/CONCEPT-MEMORIA.md` |
| Modellazione, UV, texture | `03_modellazione`, `04_uv_texture` | `blender_script`, `generatori` | `_docs/GENERATORI-3D.md`, `_docs/CONVENZIONI.md` |
| Forme dure costruite da noi (robot, macchine, mobili, attrezzi), dal concept al gioco | `13_forme_dure` | `blender_script`, `unreal_animazione` | skill `forme-dure`, `_tools/forme_dure/LEGGIMI.md` |
| Rig e animazione | `05_rig`, `06_animazione` | `unreal_animazione` | |
| Interazione e gameplay | `07_interazione`; con i blocchi grigi si prova con il manichino; solo l'azione di un personaggio nostro richiede prima rig e locomozione verdi (`05_rig`, `06_animazione`) e l'oggetto approvato | `unreal_animazione`, `unreal_editor`, `prove_in_gioco` | |
| Scena, luce, resa | `08_scena_resa` | `unreal_editor` | `_docs/VOCABOLARIO-RESA.md`, `_docs/FAB-PUNTI-DI-PARTENZA.md` |
| Effetti | `09_effetti` | `unreal_editor` | |
| Audio | `10_audio` | `audio` | |
| Interfaccia | `11_interfaccia` | `interfaccia` | |
| Collaudo, prima di dire "fatto" | `12_collaudo` | `prove_in_gioco` | |
| Qualsiasi passaggio | | | `_docs/harness/CANCELLI.md` (ingressi, cancello, stop) |
| Lavoro a un subagente | | | `_docs/harness/BRIEF_SUBAGENTI.md` |
| Strumenti, percorsi, macchina nuova | | | `_docs/STRUMENTI.md`, `AVVIO.md` |
| Fasi del gioco e catena dell'asset | | | `_docs/PIPELINE.md` (indice) |
| Pubblicazione, repository dei giochi, PR, licenze, sito, dirette | | | `_docs/PUBBLICAZIONE.md`; canali e testi di Discord: `_docs/DISCORD.md` |

Se una scheda e un documento della colonna "Altro" si contraddicono, **vale la scheda**. Dove una scheda scrive "da costruire (audit, proposta N)" lo strumento non esiste ancora: il controllo si fa a mano e si passa al cancello con `-AMano`. Ogni passaggio si apre e si chiude con `_tools/cancello.ps1`, che scrive l'esito in `08_test/cancelli/` del gioco. Non serve leggere l'audit.

Dove siamo in un gioco: `<NomeGioco>/STATO.md`. Perché si è deciso qualcosa: `<NomeGioco>/00_design/DECISIONI.md`.

## Come si lavora
Deciso dall'utente il 2026-12-17. Viene prima di tutte le regole qui sotto.

**Tre passi.**
1. **Idea e concept insieme.** L'idea del gioco e i concept di ambienti e personaggi si fanno con l'utente e la sua community (chat e iscritti). Scheda `01_concept`.
2. **Dai concept agli asset.** Il concept è il bersaglio. Prima si cerca in Fab ciò che gli si avvicina e lo si modifica; solo ciò che non si trova diventa un asset nostro (schede 02-06).
3. **Gameplay, blocchi grigi, level design, animazioni.** Prima da Fab e dalle altre librerie, poi su misura dove serve (`00_prototipo`, `07_interazione`). I blocchi grigi non aspettano gli asset: si gioca appena c'è l'idea.

**Prima le librerie.** Tutto ciò che serve al gioco (asset, personaggi, rig, animazioni, gameplay, interfaccia, effetti, audio) parte da una base che funziona già, cercata in quest'ordine: Fab, i siti di `_docs/FAB-PUNTI-DI-PARTENZA.md`, ricerca online. La base si usa e si modifica con le nostre scelte. Da zero (tavola, modello, rig da capo) si costruisce solo ciò che lì non c'è, e lo si dice prima di farlo. La catena dell'asset e i suoi cancelli riguardano solo quel caso.

**Semplice per chi partecipa.** Schede, cancelli, controlli e registri servono a Claude per orientarsi nel progetto: non si scaricano sull'utente né sulla community. A loro si chiedono solo tre cose: scegliere l'idea e i concept, scegliere tra le basi trovate (scheda visiva con anteprime), giocare e dire cosa cambia. Per un asset nostro si aggiunge uno sguardo solo, su modello e texture (regola 16). Niente gergo di pipeline nelle domande e nessuna approvazione di passaggi tecnici: i controlli li fa Claude e ne riporta l'esito in una riga.

## Regole fisse
I numeri non cambiano: sono citati nei documenti. Il dettaglio di ognuna sta nella scheda indicata.

1. **Ogni file ha un posto solo.** Lavoro in `07_progetti/<software>/`, pubblicato in `02_modelli`, `03_texture`, `05_animazioni` (`_docs/CONVENZIONI.md`).
2. **Niente spazi, accenti o caratteri speciali** nei nomi. Giochi in `PascalCase`, file in `snake_case`.
3. **Ciò che si costruisce da noi segue l'ordine della pipeline e si chiude con il cancello** (`_docs/harness/CANCELLI.md`): uno solo a fine asset per i prop, uno per passaggio per i personaggi costruiti da zero. Niente modello da zero senza concept approvato, niente texture senza cancello UV verde. I cancelli sono lavoro di Claude, non domande per l'utente. Nei blocchi grigi non ci sono cancelli.
4. **Prima l'immagine, poi il 3D.** Ogni ambiente e ogni personaggio parte da un concept approvato, che guida anche la scelta in Fab. Non serve un concept per ogni singolo prop preso da una libreria: basta la scheda visiva con anteprima e nome.
5. **Decisioni scritte** in `00_design/DECISIONI.md` del gioco, con data e motivo.
6. **Non installare software e non spendere crediti a pagamento** senza un ok esplicito. Vale per chiunque lavori: ognuno spende solo i propri crediti, i workflow non chiamano servizi a pagamento, il budget di GitHub e di Cloudflare resta a 0 $.
7. Dischi e percorsi: dati di macchina, in `CLAUDE.local.md` e `_tools/macchina.json`.
8. **Unreal:** ultima versione stabile; quale, in `_docs/STRUMENTI.md`.
9. PC e limite di memoria video per i modelli locali: `CLAUDE.local.md` e `_docs/STRUMENTI.md`.
10. **GitHub:** il metodo comune sta in `GiornoGaming/giochi` (lista bianca in `.gitignore`). Ogni gioco pubblico ha il suo repository `GiornoGaming/<NomeGioco>`, clonato dentro la cartella madre e da lei ignorato, con la versione del metodo in `METODO.txt`. Sandbox, `_docs/ricerca/` e `_reference/` restano in locale. Un gioco diventa pubblico solo quando l'utente lo chiede con il suo nome. Asset di terzi non ridistribuibili (Fab Standard, Megascans, Starter Content, Mannequin) mai in un repository pubblico: si elencano in `00_design/TERZI.md`. Sul ramo principale si entra solo con una PR a controlli verdi, e la unisce l'utente. Commit e push a fine di ogni passaggio approvato. Mai chiavi, credenziali o dati di macchina: chi collabora usa i suoi strumenti, mai quelli dell'utente. **Gli attuali Worker di Cloudflare non si toccano mai**: si lavora solo su `game-sito`. Dettaglio in `_docs/PUBBLICAZIONE.md`.
11. Ordine delle chat nell'app: `CLAUDE.local.md`. Vale sempre: se il lavoro passa a un'altra area, si propone una chat nuova.
12. **Modello adatto al compito.** Le decisioni restano alla chat; il lavoro meccanico va agli agenti di `.claude/agents/` (modello dichiarato lì). Niente subagente per due o tre comandi.
13. **Gioco nuovo:** `_tools/nuovo-gioco.ps1 -Nome <NomeInPascalCase>` (`-Sandbox` per una prova). Crea la cartella dal template, già pronta per diventare un repository (licenze, `.gitignore`, modelli di PR, `TERZI.md`, `METODO.txt`), ma **senza** repository. Con `-Repository`, solo dopo la richiesta dell'utente, inizializza git in locale e **stampa** i comandi `gh` per creare il repository remoto: non li lancia. Niente commit né push del gioco finché non è chiesto. Dettaglio in `_docs/PUBBLICAZIONE.md`.
14. **Si finisce con il gioco aperto** (con i blocchi grigi sempre; per un asset costruito da noi dopo l'ok della regola 16): `_tools/prova-gioco.ps1 -Gioco <cartella>`. Un solo editor e una sola finestra di gioco per progetto. Mai salvare nell'editor con una finestra di gioco aperta (`_docs/metodo/12_collaudo.md`).
15. **Vocabolario di resa** nelle revisioni e nei registri dei giri, mai "più realistico". Il brief iniziale di una scena descrive invece il luogo fisico, senza numeri di luce (`_docs/metodo/08_scena_resa.md`).
16. **Un asset costruito da noi entra in Unreal solo dopo l'ok su modello e texture.** Il concept approvato autorizza solo la modellazione; anche il rig viene dopo quell'ok. Non riguarda i blocchi grigi né le basi di libreria: manichino, blocchi grigi e asset scaricati entrano in Unreal subito.
17. **Concept e tavola modello sono due immagini diverse.** Tavola e fascicolo servono ai personaggi e ai prop eroe costruiti da zero; per un prop di contorno basta il concept. Si modella dalle misure della tavola o dal fascicolo; texture piatta 1:1 sulle UV, mai proiezione del concept (`_docs/metodo/02_tavola_fascicolo.md`, `04_uv_texture.md`).
18. **Mai da zero senza aver cercato un punto di partenza.** È il principio in testa a questa sezione e vale per tutto, non solo per gli asset: modelli, rig, animazioni, gameplay, interfaccia, effetti, audio. Ordine: Fab, poi Blueprint Bin (che non copre il gameplay di Unreal), poi ricerca online. Cosa si è cercato e dove si scrive prima di costruire. La base si modifica con le nostre scelte; di un asset già finito si chiede prima come usarlo (`_docs/FAB-PUNTI-DI-PARTENZA.md`).
19. **Niente è perfetto.** La geometria da script passa da imperfezioni misurate; i vani si fanno sulle misure dell'asset vero.
20. **Tolta il 2026-12-17** (era "sempre a quad"). La topologia non è più una regola: una mesh che si deforma si giudica dal collaudo in gioco, una mesh statica dal peso e dall'aspetto.
21. **"Fatto" solo con l'esito del collaudo fisso allegato**, mai su un'immagine ferma (`_docs/metodo/12_collaudo.md`).
22. **Lo strumento si sceglie dal tipo di oggetto** (deciso dall'utente il 2026-12-25; tabella nella scheda 03, passo A0). Prima le librerie (regola 18). Parti mobili o staccabili, misure precise, vetro, macchine e mobili: **Blender**. Pezzo unico importante e decorato: **Pixal3D**. Generico o di sfondo: **TRELLIS.2 Turbo**. Organico importante in un pezzo solo: testa a testa fra i tre, poi si va avanti con uno. **Gli organici si fanno in locale** (animali, piante, personaggi; ribadito dall'utente il 2026-12-26): Blender, Pixal3D e Turbo girano sul PC e non costano crediti. Tripo e gli altri generatori a pagamento non si usano e non si propongono, nemmeno di riserva, salvo richiesta dell'utente. Un blocco delle forme bocciato come "lontano" cambia strada subito; mai più di due versioni complete di un asset sulla stessa strada (`_docs/metodo/03_modellazione.md`). **Dal 2026-12-20 la strada da script è riaperta** per le forme dure che non si trovano nelle librerie, con il metodo della scheda 03, sezione C.
23. **Rig da una base.** Si parte dallo scheletro del manichino di Unreal o dal rig di un personaggio di libreria, con le sue animazioni, e lo si adatta: proporzioni, ossa in più, pesi sulla nostra mesh. Rig e clip da zero solo se nessuna base regge il personaggio (per esempio non umanoide), e lo si dice prima. Le animazioni di libreria non rendono l'asset "provvisorio": decide il collaudo in gioco (`_docs/metodo/05_rig.md`, `06_animazione.md`).
24. **Il repository è la fonte.** Ogni modifica al metodo si scrive prima qui (scheda del suo contesto, e questo file se è una regola dura), poi in memoria con il rimando. Se memoria e repository dicono cose diverse, vale il repository e la nota si corregge.
25. **Posa ad A, identica in tutte le viste** di tavola e fascicolo: braccia a 45° staccate dal busto, anche nei lati e nel retro. Mai una vista con una posa diversa dalle altre (`_docs/metodo/02_tavola_fascicolo.md`, passo 5).
26. **Forme dure: sempre la stessa catena.** Robot, macchine, mobili, attrezzi, architettura che non si trovano in libreria si fanno seguendo `_docs/metodo/13_forme_dure.md`, nell'ordine e con gli strumenti di `_tools/forme_dure/`: concept, modello da script, UV e texture da script, ok dell'utente, rig rigido sullo scheletro del manichino, Unreal, prova in gioco. Non si reinventano passi né script; se uno strumento sbaglia si corregge quello comune.

## Dove sta la memoria
- Regole comuni: questo file. Metodo: `_docs/metodo/`. Lezioni delle prove: `_docs/lezioni/`.
- Stato di un gioco: `<NomeGioco>/STATO.md`. Diario: `<NomeGioco>/DIARIO.md`. Decisioni: `00_design/DECISIONI.md`.
- Stile visivo di un gioco: `<NomeGioco>/01_concept/STYLE_BIBLE.md` e immagini in `01_concept/_bibbia/`.
- Storia del metodo: `_docs/AUDIT-2026-12.md` e `_docs/ricerca/` (mai letti di default).
