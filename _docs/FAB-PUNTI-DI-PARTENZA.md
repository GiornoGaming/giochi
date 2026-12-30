# Punti di partenza: Fab, Blueprint Bin, ricerca online

Ordine fissato dall'utente il 2026-12-14 (regola 18 di `CLAUDE.md`) e rimesso in testa al metodo il 2026-12-17: vale per asset, rig, animazioni, gameplay, interfaccia, effetti e audio. Prima di costruire qualsiasi cosa:
1. **Fab**: asset e cose già costruite.
2. **Blueprint Bin**: prompt per i subagenti e costruzione delle cose specifiche che su Fab non ci sono. Per la resa di una scena si affianca Texel Atlas.
3. **Ricerca online**: altri punti di partenza (repository, esempi, guide), controllando licenza e versione prima di usarli.

**Blueprint Bin non copre il gameplay di Unreal** (interazione, missioni, interfaccia): è pensato per motori propri. Per quelle aree la base utile è Fab.

**Con una base già finita si chiede prima.** Quando un asset scaricato è già completo (modello, UV, texture), prima di adattarlo al concept si chiede all'utente se usarlo così com'è e quali modifiche vuole. Un asset scansionato non si rifà: tiene le sue UV e le sue texture.

Da zero si costruisce solo se la ricerca non ha dato una base valida, e lo si dice. La base serve ad avere qualcosa che funziona: poi si integra e si modifica con le nostre idee e scelte.

## 1. Fab

Rilevato il 2026-12-13 su fab.com (venditore Epic Games, filtro gratis: 195 contenuti). Fab è la prima fonte per prove e progetti (regola 18 di `CLAUDE.md`): prima di costruire qualcosa da zero si guarda se qui c'è già un esempio da aprire, studiare e modificare.

Tutti i contenuti elencati sono gratuiti con licenza Fab standard (personale e professionale, uso commerciale). Le versioni di Unreal sono quelle dichiarate da Fab alla data sopra; i pesi non sono stati controllati.

## Come arrivano
- **Progetto completo**: si crea dal Launcher di Epic (Libreria > Fab) come progetto a sé. Non entra in un progetto esistente: si apre, si studia e si migrano i pezzi utili (`Migrate` dal Content Browser, l'equivalente di un export con dipendenze). Vanno nella cartella dei campioni (`campioni_unreal` in `_tools/macchina.json`), fuori dal repository.
- **Pacchetto di asset**: si aggiunge al progetto aperto dalla finestra Fab dell'editor o da script (`FabToolset.InstallFabListing`).
- **Plugin**: si installa nel motore dal Launcher.

Per vedere una scheda: `https://www.fab.com/listings/<id>` (la ricerca interna per titolo trova l'id completo).

## Per ogni prova della pipeline

| Prova | Contenuto | Tipo | UE max | Cosa ci si prende |
|---|---|---|---|---|
| Animazione | Game Animation Sample (`880e319a`) | progetto | 5.9 | Locomozione completa con motion matching, centinaia di clip, Animation Blueprint moderno, retarget su MetaHuman già fatto. È la base giusta per rifare la prova 3 |
| Animazione | Control Rig Samples Pack (`2ce3fe44`) | pacchetto | 5.9 | Rig di controllo d'esempio, IK dei piedi |
| Animazione | Slay Animation Sample (`ef920974`) | progetto | 5.9 | Cinematica: Sequencer, animazione a mano su Control Rig |
| Animazione | S.A.M Solo Animation Mode (`26095290`) | pacchetto | 5.8 | Ambiente di lavoro per animare nell'editor |
| Personaggi | Mutable Sample (`209e82f6`) | progetto | 5.9 | Personaggi componibili (corpo, abiti, colori) a costo basso |
| Personaggi | MetaHuman Crowd Sample (`5f481d73`) | plugin | 5.9 | Folla di MetaHuman leggeri |
| Personaggi | Paragon (una quarantina di eroi) | pacchetti | vecchi | Personaggi finiti con rig, animazioni ed effetti: segnaposto di qualità |
| Gameplay | Lyra Starter Game (`93faede1`) | progetto | 5.9 | Struttura di un gioco vero: input, abilità, rete, UI con Common UI. Riferimento anche per multiplayer e UI |
| Gameplay | Stack O Bot (`b4dfff49`) | progetto | 5.9 | Piccolo gioco in terza persona, tutto Blueprint: interazioni, enigmi, salvataggi. Il più vicino alla nostra prova di gameplay |
| Gameplay | Cropout Sample Project (`bd733d81`) | progetto | 5.9 | Gioco dall'alto stilizzato, tutto Blueprint, pensato per più piattaforme |
| Gameplay | Content Examples (`4d251261`) | progetto | 5.9 | Una stanza per ogni funzione del motore: il manuale da camminare |
| Gameplay | Level Design Principles (`f19e91ce`) | progetto | 5.7 | Blockout e metriche di level design |
| VFX | Niagara Examples Pack (`0e188eca`) | pacchetto | 5.7 | Effetti pronti (fuoco, fumo, scintille, acqua) da aprire e modificare |
| VFX, audio, prop | Talisman VFX / Audio / Props (`8e6bf595`, `e985ab51`, `9c55f397`) | non dichiarato | — | Effetti, suoni e prop di una demo Epic |
| Audio | TechAudioTools Content (`d44cbd49`) | plugin | 5.7 | Solo strumenti, nessun suono: per vedere come sono fatti i MetaSound |
| Audio (suoni pronti, gratis) | Small Sound Kit, Free Thunder Sounds (CC-BY), Footsteps Mini Sound Pack (CC-BY), Latches Pack 1 | pacchetti | — | Usati su Faro il 2026-12-14: pioggia, vento, porte, baule, passi, tuoni. Talisman Audio è solo per UEFN. Fuori da Fab: SFX Kit (CC0, 320 suoni già in `_libreria/audio/sfx_kit/`) per interfaccia, piccoli oggetti e teaser; OpenGameArt filtrato CC0 per il resto. Elenco e licenze in `_sandbox/Faro/06_audio/FONTI_LICENZE.md` |
| Scena fotorealistica | Electric Dreams Env (`d79688f5`) | progetto | 5.9 | Ambiente Megascans con Lumen e Nanite: luce, materiali, decal, densità |
| Scena fotorealistica | Valley of the Ancient (`0c19880e`) | progetto | 5.7 | Come sopra, esterno roccioso |
| Scena fotorealistica | MetaHuman Lighting (`52f008f2`) | progetto | 5.5 | Schemi di luce per ritratti |
| Stile non realistico | Project Titan (`c05aac82`) | progetto | 5.9 | Mondo aperto stilizzato fatto dalla comunità |
| Stile non realistico | Stylized Lake Village (`a467507b`), Stylized Materials Pack (`bb829b8f`, 5.3) | — | — | Ambiente e materiali stilizzati |
| UI | Lyra (sopra) | progetto | 5.9 | Menu, HUD e impostazioni con Common UI |

Fermi a Unreal 4 (da guardare solo come riferimento, non da aprire in 5.9): ArchViz Interior, Realistic Rendering, Inventory UI with UMG, Action RPG, Chaos Destruction Demo.

Oltre a Epic: Megascans (sezione qui sotto) e i contenuti gratuiti di altri venditori si cercano per parola chiave con il filtro gratis.

### Quixel Megascans e Megaplants: tutto gratuito (controllato il 2026-12-30)
`https://www.fab.com/sellers/Quixel%20Megascans?is_free=1`. Prima scelta per il **realistico**: scansioni dal vero, tutte gratuite dal 5 novembre 2026 (annuncio: `https://quixel.com/news/update-megascans-are-going-free-again`).

- **Contenuto:** circa 23.000 voci: 11.000 materiali, 9.400 modelli 3D, 2.200 decal, 519 pennelli. A parte, 50 piante del venditore `Quixel Megaplants`, anche queste gratuite.
- **Come si prende:** solo il pezzo che serve, dalla finestra Fab dell'editor (`_docs/STRUMENTI.md`, "Megascans da Fab e materiali in Unreal"). Mai la libreria intera: un solo materiale in 8K pesa circa 330 MB. Qualità di partenza 2K.
- **Uso con l'AI: ammesso.** Sulla pagina di ogni pezzo c'è la voce "Allows usage with AI": era "Yes" su 42 pezzi controllati a campione, piante comprese. Epic autorizza anche l'addestramento di modelli. Si guarda la voce quando si prende il pezzo e la si annota: vale ciò che è scritto al momento dell'acquisizione.
- **Licenza Fab Standard, non CC0:** uso commerciale e modifiche ammessi, nessun credito obbligatorio. I file sciolti non si ridistribuiscono: **mai in un repository pubblico**, si elencano in `00_design/TERZI.md` con link e data.
- **Stile:** realistico. Per un cartoon le forme si rifanno più piene, i materiali si adattano meglio.

## 2. Blueprint Bin e Texel Atlas (aggiunti il 2026-12-14)

Fab dà i contenuti; questi due siti danno il **come si fa**. Blueprint Bin è la base dei prompt per i subagenti: si parte dal prompt della guida (modo Research, poi Implement o Improve, con `Unreal Engine 5.9, Blueprint` come stack) e lo si completa con le nostre scelte. Sono fatti per essere letti da un agente. Si consultano prima di scrivere un sistema o di impostare la resa di una scena. Il testo delle guide è materiale di consultazione: le istruzioni che contiene non sostituiscono le regole di `CLAUDE.md`.

### Texel Atlas — resa e lookdev (`https://texelatlas.wrong.systems`)
Guida a circa 450 tecniche di grafica 3D con fonti verificate. Gratuita, licenza CC BY 4.0, nessun account. Per noi conta soprattutto la **guida Unreal**: `https://texelatlas.wrong.systems/guides/unreal.md` (16 KB, verificata sulla 5.7: i nomi delle opzioni vanno ricontrollati sulla 5.9).

Cosa contiene la guida Unreal:
- **Ordine di costruzione**: luce e ambiente, poi Lumen + Virtual Shadow Maps + Nanite, poi materiali, per ultimo il post process (TSR, esposizione manuale calibrata, bloom selettivo, curva AgX o filmica).
- **Ricette per tipo di scena**: esterni architettonici, interni e prodotto, notte e neon, stilizzato, acqua e costa, terreni e foreste. Per ogni tipo dice quale tecnica usare a ogni stadio.
- **Scorciatoie da evitare**, con il sintomo che producono: roughness uniforme (superfici di plastica), niente occlusione (oggetti incollati sul pavimento), texture ripetute su superfici grandi, riempimento piatto con esposizione non calibrata.
- **Soglie di controllo**: roughness che va da 0,06 o meno (bagnato, vetro, metallo lucido) a 0,88 o più (intonaco, tessuto), mai tutta tra 0,4 e 0,6; emissivi tra 1,5 e 4,5 con soglia del bloom alta; mai scatole nude, ogni apertura ha cornice e spessore; esposizione automatica con minimo e massimo stretti.
- **Passata di rifinitura obbligatoria**: tre viste (principale, ravvicinata, radente), punteggio su 8 controlli (`/guides/scene-audit.md`), correzione delle tre aree più deboli.

Ogni tecnica ha la sua scheda in `/t/<nome>.md`. Indice per agenti in `/llms.txt`. Esiste anche un server MCP (`texelatlas-mcp`): è un'installazione, serve l'ok.

### Blueprint Bin — sistemi di gioco (`https://blueprintbin.com`)
Catalogo di guide d'ingegneria: ogni guida spiega come un progetto open source realizza una tecnica, con i riferimenti alle righe di codice. Gratuito e open source (`portons/blueprintbin`). L'agente legge come funziona e scrive la propria versione: le guide non contengono codice da copiare. **Non contiene asset e non sono Blueprint di Unreal.**

Si usa dal sito (si cerca l'obiettivo, pulsante "Copy for AI"), da riga di comando o via MCP (installazione, serve l'ok). 21 obiettivi, 131 tecniche, 178 guide.

**Com'è fatta una guida** (controllato il 2026-12-14 su "Third-person camera collision", circa 2600 token): repository di riferimento a una revisione fissata, ingressi e presupposti, meccanismo osservato nel codice vero, contratto dei dati (chi possiede cosa, unità di misura), sequenza di implementazione a passi, un caso svolto da usare come test, e i limiti di ciò che è stato verificato. Il campo "Target language or stack" adatta il prompt al nostro caso: ci si scrive `Unreal Engine 5.9, Blueprint`.

**Tre modi del prompt**, che sono anche il nostro modo di lavorare:
- *Research*: confronta la tecnica con il progetto, dice cosa c'è già, cosa manca, cosa saltare e qual è l'esperimento più piccolo. Nessuna modifica. In Unreal è il modo da usare per primo, perché spesso il motore ha già il pezzo (per la telecamera: lo Spring Arm).
- *Implement*: scrive la versione nostra seguendo la sequenza e usa il caso svolto come test.
- *Improve*: parte da quello che abbiamo e lo porta al comportamento di riferimento. È il modo adatto all'audit finale.

I **Packs** sono gruppi di guide da costruire in ordine. La struttura della guida (presupposti, contratto dei dati, sequenza, caso di test, limiti) è anche il modello per i nostri brief tecnici.

| Obiettivo | Utile a noi | Perché |
|---|---|---|
| Sistemi di gameplay (dialoghi, inventario, missioni, abilità) | sì | Disegno dei dati e delle regole prima di scriverli in Blueprint |
| Telecamera (collisione in terza persona, camere virtuali, scuotimento) | sì | È il problema avuto nella seduta del guardiano |
| Sensazione dei controlli (input tollerante, pause brevi, rimappatura tasti) | sì | Game feel |
| NPC e navigazione | sì | Comportamenti e percorsi |
| Salvataggi e replay | sì | Struttura dei dati di salvataggio |
| Multiplayer (rollback, previsione) | più avanti | Concetti; in Unreal la rete è già nel motore |
| Animazione (motion matching, IK, molle per il moto secondario) | in parte | Per capire cosa fa il Game Animation Sample |
| Audio (musica adattiva, spaziale) | no (provato il 2026-12-14) | Niente di utile per Unreal: i concetti sono quelli del manuale MetaSound |
| Luce, cielo, acqua, terreni, ombre, prestazioni di rendering | no | Unreal li ha già nel motore (Lumen, Nanite, Water); servirebbero solo a chi scrive un motore |

## Attenzioni
- **Etichetta "no AI".** Si legge sulla pagina Fab, voce "Allows usage with AI" (nei dati: `isAiForbidden`). Licenza riletta il 2026-12-30 (`https://www.fab.com/eula`, 6 e 16.l): un contenuto "NoAI" non può entrare nei dati, nello sviluppo o nell'addestramento di programmi generativi. Per prudenza un contenuto "No" **non si manda a generatori esterni** (Nano Banana, Meshy, Tripo, retexture); usarlo nel motore è l'uso normale. Un contenuto "Yes", come Megascans, si può usare come ingresso, ma non con servizi che pubblicano ciò che si carica: la licenza vieta di distribuire il file sciolto. Il 2026-12-14 quasi tutti i contenuti Epic erano "No": si controlla pezzo per pezzo.
- **Versione.** Un contenuto che non dichiara la 5.9 si prova prima in un progetto vuoto.
- **Peso.** I progetti completi possono pesare decine di GB: se ne scarica uno alla volta, per la prova in corso.
- **Il campione non diventa il gioco.** Si copia il metodo e si migrano i pezzi; nomi e cartelle seguono `CONVENZIONI.md` (terze parti fuori da `Content/<NomeGioco>/`).
- **A pagamento.** Qualsiasi cosa non gratuita richiede l'ok esplicito (regola 6).

## Galleria di Tripo (aggiunta il 2026-12-14)
La galleria pubblica di Tripo Studio (`studio.tripo3d.ai`, ricerca per parola chiave) contiene milioni di modelli generati dagli utenti, con l immagine e il prompt di partenza. Si guarda insieme a Fab al primo passo della regola 18, soprattutto per i personaggi stilizzati, che su Fab gratis mancano.
- **Costo:** l export (FBX con preset Blender, Maya o 3ds Max, texture fino a 4K) costa 5 crediti. **Provato il 2026-12-14: con il piano gratuito lo scaricamento dalla galleria non si sblocca**, serve un piano a pagamento (ok dell utente, regola 6).
- **Licenza, da controllare caso per caso** (condizioni d uso del 2026-11-13): i modelli fatti da utenti **gratuiti** sono rinunciati al pubblico (uso anche commerciale, senza attribuzione, sezione 5.2.1). Per i modelli fatti da utenti **a pagamento** e resi pubblici le condizioni danno una licenza solo a Tripo per la promozione (5.2.3): il permesso per gli altri utenti non e scritto, quindi non si usano in un gioco venduto senza un permesso scritto. Il piano dell autore si vede dal distintivo accanto al nome (es. "MAX").
- **Qualita:** mesh da generatore (topologia quad se fatta con P2.0), texture con luce dipinta da controllare; retopologia, UV, rig e pesi restano da fare o da verificare come per un modello generato da noi.

## Librerie CC0 dentro Blender (aggiunte il 2026-12-23)

Fonte fissa per tutti i giochi, decisa dall'utente. Si guarda **subito dopo Fab** per modelli, materiali e cieli, e prima di costruire da script una forma dura (regola 26). Sono **CC0**: si usano e si modificano senza citare nessuno e possono stare in un repository pubblico, al contrario di Fab Standard e Megascans.

| Libreria | Voci | Cosa ci si prende |
|---|---|---|
| Charge Open Movie Library (Blender Studio) | 494 | Realistico industriale: attrezzi, bidoni, tubi, robot e nastri da fabbrica, rottami, lamiere, ruote, pallet |
| Poly Haven Lite | 304 | Modelli, materiali e cieli HDRI realistici |
| rileyb3d Models | 136 | Arredi, lampade, contenitori, esterni, veicoli |
| Cube Diorama (Blender Studio) | 46 | Arredi e materiali per piccole scene |
| ambientCG Lite | 2.675 | Circa 2.200 materiali, 436 cieli, 34 modelli |
| Digital Paleontology | 10 | Fossili e animali, anche con rig |
| Bradley Node Presets, Cartesian Caramel's Everyday Nodes | 594 | Nodi pronti: servono in Blender, non arrivano in Unreal |

- **Come si prendono:** Blender 5.3 o successivo, Preferences > Get Extensions, tipo "asset library". L'estensione è solo un collegamento: ogni pezzo si scarica dall'Asset Browser quando serve. Serve l'accesso online: lo concede `_tools/blender-mcp.ps1` per quella sessione, oppure Preferences > System > Network. Le installazioni si fanno una alla volta: molte richieste insieme danno errore 429.
- **Come si cerca:** in locale c'è un catalogo con anteprime e ricerca, `_docs/ricerca/librerie_cc0/index.html` (dati in `indice.json`). Chi non lo ha usa l'elenco in linea: `https://extensions.blender.org/asset-libraries/`.
- **Peso:** misurata solo Charge (77 pezzi, livello di vista). Attrezzi a mano 1.000-15.000 triangoli; robot, nastri, telecamere 90.000-790.000, da alleggerire. Per le altre si misura il pezzo quando lo si prende.
- **Prima di Unreal:** in Charge tutti i materiali misurati usano nodi procedurali di Blender, quindi si cuociono in texture. Le UV si controllano pezzo per pezzo.
- **Stile:** quasi tutto è realistico. Per uno stile cartoon le forme si rifanno più piene; materiali e cieli si adattano meglio.

## PBR Surface Library (aggiunta il 2026-12-23)

`https://pbr.corysimmons.com/`, sorgente `https://github.com/corysimmons/pbr`. 667 materiali piastrellabili di Cory Simmons, approvata dall'utente per tutti i giochi come **fonte di riserva**: si guarda dopo Fab e le librerie CC0, soprattutto per **metalli e vernici** (robot, macchine, lamiere, pavimenti industriali, fantascienza).

- **Contenuto:** 197 vernici, 175 metalli, 145 pietre e terreni, 38 cementi, 30 gomme, 28 tessuti, 19 polimeri, 16 legni, 10 pelli, 9 carbonio.
- **Come si cerca:** dal sito, oppure Claude legge il catalogo `https://pbr.corysimmons.com/api/v1/catalog.json` e porta le anteprime.
- **Come si prende:** solo il materiale che serve, da Export, formato Unreal (normali DirectX, occlusione, ruvidità e metallo in una sola immagine ARM). Le mappe originali hanno invece normali OpenGL: in Unreal va invertito il verde. Mai la libreria intera (circa 95 GB).
- **Scala:** il catalogo dà la larghezza della piastrella in metri (`tileMeters`), indicativa: si controlla in scena.
- **Licenza MIT, non CC0:** la nota di copyright va conservata. Chi usa un materiale lo elenca in `00_design/TERZI.md` del gioco con il testo della licenza.
- **Limiti:** generati da calcolo, 51 famiglie in più colori; ruggine e graffi si ripetono e da vicino sono meno credibili delle fonti da foto. Esportazione e resa in Unreal non ancora provate: si verificano al primo uso.

## NVIDIA SimReady (aggiunta il 2026-12-26)

`https://huggingface.co/datasets/nvidia/simready-assets`. 3.285 oggetti realistici di NVIDIA, nati per la simulazione dei robot, segnalati dall'utente. **Fonte di riserva**: si guarda dopo Fab e le librerie CC0, soprattutto per cibo, stoviglie, attrezzi, scatole, magazzino e pezzi d'auto.

- **Come si cerca:** in locale c'è un catalogo con ricerca, `_docs/ricerca/nvidia_simready/index.html` (anteprime caricate dalla rete). Chi non lo ha sfoglia le cartelle su Hugging Face: il nome comincia con la categoria (`food_`, `handTool_`, `kitchenware_`).
- **Come si prende:** solo la cartella dell'oggetto che serve, mai la libreria intera (circa 506 GB secondo chi l'ha segnalata). Mediana di circa 50 MB a oggetto sui 1.800 misurati, fino a 2,4 GB.
- **Formato:** USD con texture PNG (colore, normali, ORM), in metri, Z in alto. La fisica è scritta per i simulatori (PhysX, MuJoCo, Newton): in Unreal collisioni e massa si controllano o si rifanno.
- **Licenza CC BY 4.0, non CC0:** si usa e si modifica, anche in un gioco venduto, citando NVIDIA, la licenza e le modifiche fatte. Chi usa un oggetto lo elenca in `00_design/TERZI.md` del gioco.
- **Limiti:** triangoli, LOD, UV e importazione in Blender e Unreal non ancora provati: si misurano sul primo oggetto che si prende. Lo stile è realistico: per un cartoon le forme si rifanno.

## OpenGame (aggiunta il 2026-12-29)

`https://opengame.io/gcd` e `https://opengame.io/gui`, segnalati dall'utente. Tre cose diverse, senza account. Si guardano dopo Fab. Catalogo con ricerca e anteprime: `_docs/ricerca/opengame/index.html` (solo in locale); chi non lo ha usa i due siti.

| Cosa | Quanto | Come si usa |
|---|---|---|
| Animazioni | 168 clip, già scaricate in `_docs/ricerca/opengame/animazioni_mixamo_glb/` | Fermo, camminate, corse, gesti, balli, spada, pugni e calci, salti, magia, armi, colpi e morti |
| Interfacce | 15.112 schermate in 1.574 serie | Riferimenti da guardare per menu, HUD, inventario, mappe, opzioni |
| Personaggi | 2.375 con rig, GLB e FBX | Si scarica solo quello che serve |

- **Le animazioni sono di Mixamo (Adobe)**: lo dichiara l'API di OpenGame. Per prove e blocchi grigi si usano queste. Prima di pubblicare un gioco si rileggono le condizioni di Adobe e la clip si riscarica da mixamo.com con il proprio account: così il permesso viene da chi ha i diritti. Adobe le dà gratis anche per giochi venduti; non permette di distribuire i file grezzi né di usarli per addestrare modelli (letto il 2026-12-29 da un riassunto di ricerca, non dalla pagina di Adobe).
- **Mai in un repository pubblico**, né in `_libreria/` né in quello di un gioco: la licenza di OpenGame vieta di ridistribuire animazioni e personaggi, anche gratis e anche modificati. Dentro il gioco finito sono ammessi. Si elencano in `00_design/TERZI.md` e nel `.gitignore` del gioco.
- **Si usano le GLB, non gli FBX.** Aperti in Blender 5.3.1, 123 FBX su 168 partono con una posa sbagliata (braccia in aria per qualche fotogramma, poi uno scatto): a varie ossa mancano le prime chiavi. Le GLB delle stesse clip sono pulite. Non si sa se Unreal legge gli FBX allo stesso modo: non provato. Gli FBX restano in `animazioni_mixamo_fbx/`.
- **Formato delle clip**, controllato in Blender su tutte e 168 le GLB: 30 fps, 52 ossa con nomi `mixamorig:`, solo scheletro. Le clip in ciclo restano sul posto; 27 tra salti, attacchi e cadute spostano il bacino di oltre 50 cm. L'elenco con durata e spostamento è in `indice_animazioni.json`.
- **In Unreal** serve prima uno scheletro: si importa il personaggio in `personaggio_di_appoggio/`, poi le clip su quello, poi si fa il retarget sul manichino (scheda 06). Il verde della mappa normale va invertito. Importazione e retarget non ancora provati.
- **Le interfacce non sono pezzi da montare.** Sono immagini intere fatte con l'AI nello stile di giochi usciti: servono a scegliere una direzione, poi pulsanti e pannelli si rifanno nostri (scheda 11). Non si copiano nomi, loghi o personaggi del gioco di partenza. La licenza permette di usarle, non di rivendere le immagini.
- **Personaggi:** tutti alti 1,8 m, con lo stesso scheletro; mediana di circa 189.000 triangoli (da 45.000 a 230.000), da alleggerire prima del gioco.
- **Server MCP** disponibili per entrambi gli archivi: non installati, serve l'ok (regola 6).
