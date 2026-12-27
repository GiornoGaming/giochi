# Lezioni — Generatori (Tripo, Nano Banana, Humanoit)
Si legge prima di preparare immagini di ingresso, generare un modello 3D o una tavola con un generatore esterno.

## Fare
| Fare | Motivo | Origine |
|---|---|---|
| Per personaggi da animare partire dalla serie P (Smart Mesh P2.0), non dalla H | La H è per stampa e arte, la P ha quad con loop per la deformazione | P tripo, TRP:319, TRP:339 |
| Dare in ingresso sfondo bianco o grigio piatto, luce uniforme, T-pose o A-pose, soggetto al 70-90% del quadro, vista frontale centrata, almeno 512x512 | È il passo che incide di più sul risultato | P tripo, TRP:322, TRP:350, TRP:351 |
| Dare 4 viste (fronte, sinistra, retro, destra) con stessa posa, luce, sfondo, stile, scala e design | Fonti diverse tornano come cuciture e dettagli in conflitto vengono fusi | P tripo, TRP:344, TRP:349 |
| Preparare le viste di lato con le braccia, nella stessa posa del fronte | La vista senza braccio serve a modellare a mano, non al generatore | P tripo, TRP:355 |
| Se manca un lato, generarlo da solo con Nano Banana dal fronte; la vista opposta specchiandola se il personaggio è simmetrico; portare tutte le viste alla stessa scala e linea dei piedi su sfondo bianco | Un lato inventato si corregge aggiungendo quella vista | P tripo, TRP:352, TRP:356, TRP:358 |
| Controllare gli slot Left e Right: Left è il lato in cui il personaggio guarda a sinistra | Slot scambiati danno un modello storto | P tripo, TRP:359 |
| Generare sempre senza texture | La texture di Tripo è una proiezione del concept e il colore sui fianchi è inventato | P tripo, AUD:150, DEC:166 |
| Chiedere un ventaglio di generazioni (fino a 4 conteggi diversi allo stesso costo) e stringere dopo | Costa uguale e mostra quale densità regge | P tripo, TRP:323 |
| Rigenerare solo la zona sbagliata con Edit Mesh; generare testa e corpo a parte se serve dettaglio sul viso | Si tiene il resto invariato | P tripo, TRP:324, TRP:325 |
| Usare lo Smart UV di Tripo (20 crediti, 3 rifacimenti gratis) su un oggetto solo | Rifiuta i modelli a più parti; Blender da solo fa più del doppio dei pezzi e usa metà texture | P tripo, TRP:326, TRP:374, TRP:388 |
| Esportare in FBX, e all'import in Tripo ruotare l'FBX di Blender di 90° sull'asse Y | GLB e OBJ triangolano i quad; l'FBX arriva di lato | P tripo, TRP:328, TRP:375 |
| Dopo il generatore: Merge by Distance, bordi aperti e non-manifold, schegge da una faccia, nomi uniformi dei set UV, vestiti che bucano il corpo sotto | Sono i difetti dichiarati di P2.0 | P tripo, TRP:331, TRP:328, TRP:373 |
| Usare il colore del generatore solo per scegliere le classi dei pezzi, correggendo per posizione 3D dove sbaglia | Il colore è una proiezione dalla sola vista frontale | P 5, PIP:300, PIP:283, PIP:284 |
| Per una tavola con Nano Banana chiedere un primo piano per ogni pezzo difficile (mano, viso, stivale), fondo grigio piatto, senza scritte, scala dichiarata nel prompt | Un pezzo che manca vuol dire una tavola che manca, non una forma inventata | P tav, PIP:120 |
| Con Nano Banana 3, su un profilo per modellare controllare che un solo orecchio e le sole zampe vicine siano visibili, e niente ombra a terra | Alla prima prova la camera era un po' girata; personaggio e squame però più fedeli che con Pro. Una sola immagine per richiesta | Armadillo di Damn Cactus, 2026-12-26 |
| Con una sola vista di fronte, Turbo e Pixal3D non vedono cio' che sporge in avanti o all'indietro: becco, ciuffo e coda si controllano di profilo e, se servono lunghi, si fanno in Blender | Sul picchio tutti e quattro i tentativi hanno fatto becco corto e ciuffo quasi piatto; posa dritta e viso invece giusti, circa 65 secondi l'uno | Picchio di Damn Cactus, 2026-12-26 |
| Dare a Pixal3D più viste solo se la figura ha la stessa altezza in tutte: il ritaglio automatico le riporta tutte alla stessa cornice, quindi si preparano prima e si salta il ritaglio. Serve anche il retro | Fronte e lati ritagliati da soli: armadillo largo il doppio. Alla pari: proporzioni giuste, ma senza la vista di retro due code, con due semi su due | Damn Cactus, armadillo, 2026-12-26 |
| Per Turbo scegliere una vista quasi di lato ma con un po' di tre quarti (si vedono tutte e due le orecchie e le quattro zampe) | Sull'armadillo una sola immagine così ha dato muso, orecchie e retro giusti con due semi su due | Damn Cactus, armadillo, 2026-12-26 |
| Se Nano Banana 3 risponde `PROHIBITED_CONTENT`, una sola riprova con lo stesso contenuto scritto in modo piu' semplice; se rifiuta ancora ci si ferma e si sceglie un'altra strada con l'utente | Il servizio non dice il motivo e girarci attorno non e' una soluzione. Il fronte era passato, profilo e retro no | Picchio di Damn Cactus, 2026-12-26 |
| Per correggere una tavola chiedere una modifica mirata dell'immagine, non rigenerarla; mettere in conto il secondo giro | Il primo giro è sempre più povero della tavola | P tav, PIP:137, PIP:121 |
| Per il lavoro di una scena con soggetti piccoli e testi (UI), disegnare con HTML sopra una cattura vera, non generare | Un modello di immagini sbaglia le lettere | P 10, PIP:733 |
| Per un modello da vendere usare il piano a pagamento con modelli privati | Sul piano gratuito i modelli sono pubblici e si rinuncia ai diritti | P 5, DEC:152 |
| Per una bassa a quad fedele alla H3.5: Retopology di Tripo sull'alta, Quad, Smart Mesh spento, poligoni vicini al P2.0 (27.000), export FBX con Pack UV | 10 crediti, 99,4% quad, 0,4-0,6 mm medi dall'alta, parti conservate. Faccette piccole attenuate, UV da rifare, animabilità non verificata. Scelta dell'utente del 2026-12-16: lo standard resta il P2.0, questa strada serve solo se si riapre la prova | P h35, `metodo/03_modellazione.md` |
| Riallineare il retopo all'alta prima di confrontare o cuocere | Esce in un'altra scala (0,948 contro 0,967 di altezza) | P h35 |
| Dare al corpo base i pesi riportati dal capo più vicino | Con i pesi automatici il corpo buca i capi circa il doppio nelle pose estreme | P h35 |
| Per l'immagine di un capo isolato (immagini per parte): ritagliarlo per colore dalla vista intera e far riempire al generatore solo i buchi (barba, mani) | Il capo chiesto da solo esce con lunghezza, maniche, cappuccio e retro inventati (tre giri bocciati sul cappotto del guardiano); il ritaglio tiene scala e posa delle viste. Un capo isolato di un personaggio tarchiato sembra corto: si confronta col ritaglio | P semireal, `_sandbox/Faro/07_progetti/guardiano_semireal/PARTI.md` |
| Per esportare da Tripo Studio più modelli: script nella pagina che apre il modello dal suo link, apre Export, scrive il nome e preme Export; i file arrivano nella cartella di download di Chrome, come ZIP con dentro l'FBX | Con i clic a coordinate un export su tre andava perso e un ridimensionamento della finestra li ha fatti fallire tutti; i doppi clic su Export danno copie doppie | P semireal |
| Con Smart Mesh P2.0 per parte, mettere in conto il 73-95% di quad e un conteggio di facce 10-25% sopra quello chiesto | Misurato su testa, cappotto e mano del guardiano semi-realistico: la regola 20 non è rispettata all'uscita, va sistemata in Blender | P semireal |
| Non togliere in automatico i triangoli sparsi di una mesh di Tripo (appaiamento lungo file di quad, QuadriFlow): i vertici restano sulla superficie ma i quad storti sporcano l'ombreggiatura. Si sistemano a mano solo dove la mesh si piega; sulle parti rigide restano | Guardiano semi-realistico: barba con ciocche meno nette e uno strappo sul baffo dopo l'appaiamento; QuadriFlow rumoroso e senza disegno delle forme. Confronto sempre Tripo/dopo con la stessa luce e senza cavita' | P semireal |
| Il foglio di un blocco montato da parti ha sempre le viste ravvicinate dei raccordi (polsi, orlo e gambe, stivali, occhiali), non solo la figura intera | Guardiano semi-realistico: mani staccate dalla manica, pantaloni a pera e stivali a disco non visti sul foglio intero e non segnalati dal revisore; li ha visti l'utente | P semireal |
| Per un personaggio vestito, generare le parti separate solo se i raccordi (polsi, orlo e bacino, collo) restano coperti; altrimenti generare la figura intera e separare dopo | Guardiano semi-realistico: tre giri di raccordi da script (mani nelle maniche, bacino sotto il cappotto) bocciati; da sotto si vede l'interno del cappotto e il bacino posticcio | P semireal |
| Multi-View di Tripo: vista con il personaggio rivolto verso la sinistra dell'immagine nello slot Left, mai in Right; prima di generare si mettono in fila gli ingressi accanto a quelli di un modello riuscito | Corpo del guardiano semi-realistico: fianchi scambiati, Tripo ha fatto il davanti anche dietro (bottoni, punte degli stivali) | P semireal |
| Se il credito generativo finisce (errore 402), fermarsi e chiedere all'utente la ricarica | La ricarica non è di Claude | P 2, PIP:254 |
| Humanoit: bloccare le camere di tutte le viste in ortografica con pitch e yaw a 0 prima del fit del corpo | Senza blocco il fit stima obiettivi diversi per vista (34 e 107 mm) e le braccia non tornano dritte | P humanoit |
| Humanoit: reference del viso ritagliate e ingrandite dalle viste approvate, mai un primo piano rigenerato | Il primo piano rigenerato ha cambiato capelli e viso: identità diversa dal concept | P humanoit |
| Humanoit: dopo il fit controllare in Overlay al 50%, non solo affiancato; il profilo si allinea a mano (Align, Eyes to chin) | Il fit aveva abbassato gli occhi (Eye height -51) e affiancato non si vedeva; MediaPipe non riconosce un profilo puro | P humanoit |
| Humanoit: palpebre, naso e mascella si fanno a mano dai comandi, con l'ingrandimento accanto alla reference | Il fit dà proporzioni e posizioni, non l'identità | P humanoit |
| Humanoit: dopo il fit del corpo azzerare i valori di nuca e gola (Neck profile) | Il fit riempie la sagoma dei capelli e del colletto: bozzo sulla nuca, gola piena | P humanoit |
| Humanoit: pennelli dei capelli con References spento | Il livello delle reference prende il mouse: ogni tratto sposta solo la camera | P humanoit |
| Humanoit: un limite di cursore si supera dal progetto esportato (`wardrobe.json`), aggiornando `wardrobeHash` in `project.json` (SHA-256) e reimportando con Import file | I limiti sono del pannello, non della geometria: così il crop top ha avuto la manica corta | P humanoit |
| Quadrupede da più viste: due sole zampe per vista (nel fronte e nel retro le altre stanno esattamente dietro, nel lato le lontane coperte dalle vicine) | Con quattro zampe in vista il generatore 3D le raddoppiava | Damn Cactus 2026-12-27 |

## Non fare
| Non fare | Motivo | Origine |
|---|---|---|
| Dare al generatore una vista che contraddice le altre (lato senza braccio, posa diversa) | Secondo viso sulla nuca: viso, occhiali e barba anche dietro | P tripo, TRP:342, TRP:348 |
| Generare da una sola vista frontale se serve una forma valida di lato | Di lato il modello è troppo profondo | P 5, PIP:278 |
| Usare la serie H per un personaggio da animare | Guscio unico da milioni di triangoli, niente quad né UV | P tripo, TRP:319, TRP:434 |
| Separare i pezzi di un modello generato tagliando per colore | Sotto i vestiti non c'è niente: bordi frastagliati e maniche vuote | P 5, DEC:164 |
| Aspettarsi che il Retopo di Tripo tenga le texture | Sulle H le perde. Dal 2026-12-16 il pannello Retopology offre anche Smart Mesh P2.0 sull'alta (60 crediti con Smart UV): non provato | P tripo, P h35, TRP:331, TRP:332 |
| Avvolgere il P2.0 sulla H3.5 con shrinkwrap per recuperarne la fedeltà | Il volume si avvicina (da 31,5 a 6,3 mm medi) ma i piani netti non tornano e le mani si rompono: i loop del P2.0 non cadono sugli spigoli dell'alta | P h35, `metodo/03_modellazione.md` |
| Dare per buone le UV che escono dal Retopo di Tripo | 379 isole sul guardiano (215 sulla testa), una mappa per parte | P h35 |
| Usare il rig automatico di Tripo | Pesi non modificabili; il rig resta nostro | P tripo, AUD:156, TRP:334 |
| Passare un modello a più oggetti a Smart UV | Il servizio lo rifiuta | P tripo, TRP:374 |
| Affidarsi a QuadriFlow dopo un voxel remesh del generatore | Rifiuta la mesh ("needs to be manifold") anche se chiusa | P tripo, TRP:305 |
| Humanoit: aspettarsi capelli e vestiti uguali al concept dalla libreria | Tre acconciature e capi con strappi e stampe fissi; niente bracciale. L'orecchio non si scopre: la collisione rimette le ciocche sopra e i tracciati curvi di Shape si fanno solo col mouse vero (gli eventi da script sono ignorati) | P humanoit |
| Humanoit: Cut sui capelli con profondità alta | Taglia tutti gli strati: chiazza di cute | P humanoit |
| Humanoit: Ctrl+Z durante il lavoro sui capelli senza ricontrollare | Annulla anche l'uscita dal modo Edit e porta la camera dall'alto | P humanoit |
