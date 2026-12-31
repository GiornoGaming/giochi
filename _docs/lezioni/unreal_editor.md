# Lezioni — Unreal Editor (script via MCP, import, materiali, Nanite, salvataggi, livelli, luce, effetti, Blueprint)
Si legge prima di costruire o modificare qualsiasi cosa in Unreal da script o via MCP.

## Fare
| Fare | Motivo | Origine |
|---|---|---|
| Se la compilazione resta su «All processes queued», guardare la memoria libera e chiudere ciò che non serve (ComfyUI tiene 9 GB anche da fermo), senza rilanciarla | Il compilatore aspetta che si liberi memoria: sembra bloccato e non dà errori | Damn Cactus, recipienti, 2026-12-31 |
| Guardare subito nel gioco gli oggetti di metallo grigio: se diventano quasi neri, si abbassa il metallo (0,45-0,65) e si schiarisce il colore solo dove c'è metallo (1,35-1,5), con due parametri nel materiale; le texture restano quelle | Il metallo pieno mostra solo ciò che riflette, e nel deserto riflette poco: il secchio di zinco, giusto in Blender, sembrava di ghisa | Damn Cactus, `importa_recipienti.py`, 2026-12-31 |
| Non chiudere il nome di un'immagine con un trattino basso e quattro cifre (`_1150`): mettere una lettera davanti (`_L1150`) | Unreal la prende per una tessera UDIM e la importa con il nome tagliato | Damn Cactus, interfaccia, 2026-12-30 |
| Salvare la copia di una mappa (`save_asset`) prima di aprirla con `load_level` | Una copia non salvata viene rifiutata | Damn Cactus, picchio, 2026-12-26 |
| Nei grafi scritti col DSL dei Blueprint, azzerare una variabile solo dopo averla letta; per gli input del giocatore usare un'azione di Enhanced Input (evento `Started`) invece di `IsInputKeyDown` | Un `bind` di una lettura pura non salva il valore: si rilegge al momento dell'uso, dopo l'azzeramento, e il tasto non fa niente | gioco in prova, blocchi grigi, giro 1 |
| Lanciare lo script con `UnrealEditor.exe progetto -ExecutePythonScript=script.py`, mai con `-nullrhi` | Senza grafica i materiali non si compilano e mancano sottosistemi | P 9, STR:84, STR:95 |
| Per uno script che lavora a passi davanti a chi guarda usare `-ExecCmds="py script.py"` | Con `-ExecutePythonScript` l'editor si chiude appena lo script ritorna, prima dei passi | DamnCactus 2026-12-24 |
| Cambiando i materiali di una Skeletal Mesh da Python riscrivere l'elemento nella lista (`mm[i] = x`), poi rileggere i nomi | Il ciclo lavora su copie: la mano era a scacchi grigi e nessun errore lo diceva | DamnCactus 2026-12-24 |
| Dopo aver aperto l'editor guardare che cosa ha scritto in `Config/`: aggiunge da solo un `SecurityToken` di Android in `DefaultEngine.ini` | Non deve finire in un repository pubblico | DamnCactus 2026-12-24 |
| Via MCP: `call_tool` con `toolset_name` e `tool_name` corto; `execute_python` con `script: {language, content}`; per leggere un esito scriverlo in un file | L'output di `print` non torna indietro | P 9, STR:85, STR:97 |
| Mettere le chiamate `await call_tool` dentro una funzione `async` e, durante build e download, riprovare quando l'editor risponde "slow task" | Ogni chiamata gira in background | P 1, PIP:212 |
| Prima di ogni sessione via MCP fare un commit; una funzione per richiesta con prova in gioco in mezzo; dopo due correzioni fallite tornare all'ultimo commit | Si limita il danno di una catena di script | P 2, PIP:117 |
| Prima di un lavoro in Unreal via MCP leggere le istruzioni di Epic per quell'area: `ListSkills`, poi `GetSkills` solo su quelle che servono (`_docs/STRUMENTI.md`, "Istruzioni di Epic per gli agenti"). Se dicono altro dalle nostre schede, valgono le schede | Sono già nel motore e descrivono gli errori che non danno avviso | letto nella 5.9 il 2026-12-25, non provato |
| Prima di modificare un livello o un Blueprint scrivere cosa deve restare com'è (percorso, Player Start, comandi, camera, oggetti approvati) e alla fine controllare che non sia cambiato | Una modifica chiesta su una cosa sola può rompere ciò che funzionava | articolo di rewind02, letto il 2026-12-25 |
| Se uno strumento manca o fallisce, fermarsi e dirlo prima di prendere un'altra strada | A chi aveva chiesto una città procedurale il modello ha posato le mesh a mano senza avvisare | articolo di rewind02 (prova di Puget Systems), letto il 2026-12-25 |
| Controllare `is_in_play_in_editor()` prima di uno script | Una sessione PIE rimasta aperta fa fallire ogni script con "NoneType" | P 7, PIP:712 |
| Regolare luci, esposizione e materiali dal vivo con l'editor aperto, riportare nello script solo i valori buoni; tenere le costanti in un blocco in testa | Ricostruire a editor chiuso costa circa 5 minuti a ritocco | P 1, P 9, PIP:160, PIP:161 |
| Salvare dopo ogni script con `save_asset(..., only_if_is_dirty=False)` e `save_dirty_packages` (anche per gli asset arrivati da Fab), poi controllare le date dei `.uasset` e che il registro non abbia `Error Code 32` | Una modifica da Python non sempre segna l'asset modificato; il gioco legge il disco | P 3, P 6, PIP:486, PIP:487, STR:101 |
| Chiudere ogni finestra di gioco PRIMA di salvare dall'editor e riaprire il gioco solo dopo aver controllato i file | I file in uso non si salvano, l'errore è solo nel log e in gioco resta la versione vecchia | P 1, P 3, PIP:210, PIP:358, PIP:377, DEC:129 |
| Al primo import misurare in Unreal la bounding box di un pezzo riconoscibile e confrontarla con Blender | Gli assi FBX sono (x, -y) con Forward -Y: non fidarsi di una formula | P 1, P 2, PIP:162, STR:107 |
| Pubblicare un ambiente a pezzi (muri, pavimento, soffitto, infissi) con `r.RayTracing` e `r.Lumen.HardwareRayTracing` attivi | Serve a Lumen, alle collisioni e al riuso | P 1, PIP:163, STR:108 |
| Luce nell'ordine: chiave e bianco confrontati con il concept, poi riempimento, accenti, atmosfera e post; valori bassi | Un materiale giudicato sotto luce sbagliata va rifatto | P 9, PIP:164, PIP:704 |
| Correggere i rapporti di temperatura tra le luci misurando la saturazione di un riquadro di muro contro il concept | Tingere il materiale non cambia nulla se il rimbalzo della lanterna tinge tutto | P 9, PIP:690 |
| Scartare la prima cattura dopo un cambio di luce e fissare l'esposizione manuale (il bias è in stop) | Lumen si assesta dopo qualche fotogramma | P 9, PIP:701, REG:75, STR:87 |
| Usare Lumen con luci iniziali basse: un rect light da 900 lm in 6 m brucia tutto con esposizione manuale | Si regola sulla finestra di gioco partendo dal basso | P 1, STR:108 |
| Dare ai materiali creati da script `used_with_nanite` alla creazione; lo strumento `unreal_ripara_materiali.py` ripara quelli vecchi | L'editor lo mette in memoria a ogni apertura senza salvarlo | P 1, PIP:203 |
| Spegnere Nanite sulle mesh con vetri o traslucidi; usare il bake su modello leggero per traslucidi, mascherati, deformabili | Nanite non disegna il traslucido | P 1, P 4, PIP:204, PIP:410, PIP:432 |
| Dare ai campionatori di un materiale madre una texture di default | Altrimenti non compila e mostra la griglia di errore | P 9, PIP:710 |
| Scalare la grana di una scansione sulle UV in metri con ripetizione di 2,5 per metro | A una per metro la grana è il doppio del vero; a 3,5 diventa stucco | P 9, PIP:693 |
| Nominare il materiale nostro diversamente dall'istanza che l'import FBX crea con il nome di Blender | Lo script prova a svuotare un'istanza e si ferma | P tripo, TRP:416 |
| Contare i triangoli con `get_static_mesh_description(0).get_triangle_count()` | `get_num_triangles(0)` dà un numero troppo basso sulle mesh con Nanite acceso: conta la mesh di ripiego, non il sorgente (misurato su 250 mesh del Faro il 2026-12-16; senza Nanite i due numeri coincidono) | P 4, STR:104 |
| Con un asset scaricato già finito, mostrarlo accanto al concept e chiedere "così com'è o cambiamo X?" prima di adattarlo | Il percorso di adattamento partiva senza chiedere ed era superfluo | P 4, PIP:408, PIP:416, DEC:148 |
| Misurare il vano di una porta con raggi (`line_trace_single` ogni mezzo cm) e dimensionarlo sull'asset vero | La porta era 90 cm davanti al muro; deformare l'asset non è accettabile | P 6, P 9, PIP:488, PIP:714 |
| Dopo un riavvio caricare il livello giusto prima del PIE | L'editor apre la mappa di default con il controller del manichino | P 10, PIP:789 |
| Per componenti di un Blueprint posato usare `modify()` e `set_relative_location`; `unreal.Rotator` sempre con i nomi (roll, pitch, yaw) | `set_editor_property("relative_location")` non resta | P 9, PIP:708, PIP:709 |
| Nel DSL dei Blueprint: pin senza spazi, `:!type` in fondo alla forma, bersaglio per nome nelle chiamate dubbie, `elif` annidati, enum con `enumliteral`, tipi col nome nativo, funzione di un altro widget col percorso della classe | Sono gli errori di sintassi che hanno mangiato il tempo | P 6, P 8, P 10, PIP:491, PIP:657, PIP:792, PIP:793, PIP:794 |
| Architettura del gameplay: interfaccia comune agli oggetti con "si può fare?" separato da "fallo", componente sul giocatore, GameMode con i passi | Aggiungere un oggetto interattivo costa quattro passi | P 6, PIP:450, PIP:458, PIP:468 |
| Far chiudere a ogni evento il suo passo e quelli precedenti | Altrimenti un giocatore che prende la chiave prima della lanterna blocca il giro | P 6, PIP:489 |
| Nascondere il corpo del personaggio quando la telecamera è sotto i 100 cm | Contro un muro il braccio della camera si accorcia e entra nel corpo | P 6, PIP:490 |
| Per effetti piccoli e vicini alla camera provare subito una card con materiale, non particelle | Sotto un pixel l'antialiasing temporale cancella gli sprite | P 7, PIP:544, PIP:573 |
| Leggere la `qualityLevelMask` prima di spegnere un emettitore di Niagara | Spegnendo quello giusto il sistema non partiva più | P 7, PIP:545 |
| Scrivere in spazio locale tutto ciò che è legato a una finestra o a un oggetto (vento della pioggia) | In spazio mondo la pioggia entrava nella stanza | P 7, PIP:546 |
| Giudicare gli effetti con sequenze di 4-6 fotogrammi | Un fotogramma solo con lampi o particelle veloci inganna | P 7, PIP:547 |
| Misurare il costo con un effetto spento alla volta, media su 3 s a FPS sbloccati; tenere d'occhio overdraw e istruzioni dei traslucidi | Sotto 0,2 ms è rumore; il costo vero erano gli shader dei vetri | P 7, PIP:536, PIP:551, PIP:559, PIP:560 |
| Per Niagara via MCP: `variablesToAdd`, `materialOrFunction`, `stackInputRef` con system, emitterName, scriptName, moduleName, inputNameStack | I parametri hanno nomi non intuitivi | P 7, PIP:549 |
| Chiedere gli accessi Epic e Fab (più licenza Fab) all'utente in un colpo solo all'inizio | Sono accessi separati che l'agente non può dare | P 1, PIP:205 |
| Su `r.GPUSkin.Support16BitBoneIndex` e `UnlimitedBoneInfluences` riavviare il progetto una volta | Le propone il Creator con "Abilita mancante" | P 1, PIP:211 |
| Con un crash GPU (`DXGI_ERROR_DEVICE_HUNG`) leggere i "GPU breadcrumbs" nel log: se è Lumen in async compute, `r.Lumen.AsyncCompute=0` | Ombre sulla coda grafica con Lumen in parallelo | P 1, PIP:202 |
| Prima di guardare la viewport dell'editor in secondo piano chiamare `editor_invalidate_viewports()` | Non ridisegna in secondo piano | P 4, PIP:441 |
| In Python gli enum del C++ perdono la E iniziale (`EMotoPezzo` diventa `unreal.MotoPezzo`) | `AttributeError` alla prima riga dello script | Damn Cactus 2026-12-27 |
| Chi lancia uno script all'apertura dell'editor controlla che sia partito: senza esito e con un errore di Python nel registro, chiude (`DamnCactus/07_progetti/unreal/script/lancia_editor.ps1`) | L'editor era rimasto aperto nove minuti senza fare niente | Damn Cactus 2026-12-27 |
| Una luce tenuta in mano da un personaggio si tara sul suo colore | 40 candele a 30 cm sbiancavano gli stracci neri del venditore; ne bastano 7 | Damn Cactus 2026-12-27 |
| Fogli e scritte che si leggono da vicino: `never_stream` acceso sulla texture | Il motore ne teneva in memoria una versione piccola e i testi erano sfocati | Damn Cactus 2026-12-27 |
| Un personaggio che cammina su un percorso ripetuto: la somma delle svolte di un giro non dev'essere un multiplo di 360 gradi, altrimenti si calcola che torni al punto di partenza | Cinghiale e serpente si allontanavano di qualche metro a ogni giro, fino a sparire dal livello | Damn Cactus 2026-12-27 |

## Non fare
| Non fare | Motivo | Origine |
|---|---|---|
| Collegare i colori dei vertici direttamente al colore di base | Arrivano come numeri da schermo e il pezzo esce slavato: ci vuole una potenza a 2,2 in mezzo | Damn Cactus, moneta, 2026-12-28 |
| Usare `save_directory` sulla cartella del gioco a fine import | Riscrive anche gli asset che non c'entrano: 27 file del gioco da ripristinare. Si salvano solo quelli toccati | Damn Cactus, picchio, 2026-12-26 |
| Cancellare e ricreare una mappa da uno script con l'editor aperto | La mappa resta in memoria e gli attori finiscono in un livello temporaneo | P 1, STR:94 |
| Cancellare in modo forzato un widget o un Blueprint usato da altri asset | Ha fatto crollare l'editor | P 10, PIP:783 |
| Usare una mesh con vetri trasparenti con Nanite acceso | Nanite non li disegna | P 1, PIP:204 |
| Tenere in un solo guscio l'ambiente | Serve diviso per Lumen e collisioni | P 1, PIP:163 |
| Modificare le chiavi di animazione da Python | Vedi `unreal_animazione.md`: accorcia lo scheletro | P 3, PIP:354 |
| Usare `KismetMaterialLibrary` o `get_pawn` del controller | Non sono esposti: istanze dinamiche nel Blueprint e `GameplayStatics.get_player_pawn` | P 7, PIP:548 |
| Spostare o cancellare a mano ciò che ha generato un grafo PCG (etichette "PCG Generated Actor" e "PCG Generated Component") | Alla rigenerazione torna com'era, senza avvisi: si cambia il grafo | istruzioni PCG di Epic, lette il 2026-12-25, non provate |
| Fidarsi della posizione di una mesh piazzata prima | La porta del livello era fuori dal vano | P 6, PIP:488 |
| Salvare asset di Fab e darli per presenti senza controllare su disco | Il gioco non trova la mesh e mostra superfici lisce | P 4, P 6, PIP:487, STR:101 |
