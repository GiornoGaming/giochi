# 03 — Modellazione

Si legge dopo tavola o fascicolo e prima di UV e texture. Sigle: [P n] provato nella prova n (tabella in `_docs/ricerca/2026-12-14_audit-qualita.md`), [P tav] fascicolo da 18 immagini, [P tripo] prove Tripo Pro, [P h35] prova H3.5 a quad e corpo base del 2026-12-16, [L] letto e mai provato, [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi, [P vend] venditore di Damn Cactus fatto in Blender e con Pixal3D il 2026-12-24, [P gara] prova di 35 modelli del 2026-12-25 (`_sandbox/Gara3D/`, in locale), [P pixal rete] cisterna, tanica e secchio di Damn Cactus del 2026-12-31, [I] ipotesi.

## Ingressi richiesti
- Concept approvato e tavola (forme dure) o fascicolo ridotto (organici): scheda 02.
- `parti.json` per la strada da script: ogni parte con quota di inizio e fine, sezione, larghezza, profondità, colore, a cosa si attacca.
- Livello dell'asset in `ASSET_LIST.md`; ok sulle spese di generazione (regola 6).

## Passi

### A0. Quale strumento
Decisione dell'utente del 2026-12-25, dopo la prova di 35 modelli su cinque oggetti. [P gara]

| Cosa serve | Strumento |
|---|---|
| Qualsiasi cosa | prima Fab e le librerie gratuite (regola 18) |
| Parti che si muovono o si staccano, misure precise, vetro; macchine, mobili, attrezzi, architettura | **Blender** da script: scheda 13 per le forme dure, passo B0 per gli organici |
| Importante, pezzo unico, decorato | **Pixal3D**, meglio con quattro viste |
| Generico o di sfondo, organici compresi | **TRELLIS.2 Turbo**, da un'immagine |
| Organico importante, pezzo unico | **testa a testa** fra Blender, Pixal3D e Turbo (passo B0) |

- **Gli organici si fanno in locale** (ribadito dall'utente il 2026-12-26). Tripo e gli altri generatori a pagamento non si usano e non si propongono, nemmeno di riserva, salvo richiesta dell'utente. Se un documento più vecchio dice "con Tripo", vale questa riga.
- Conta se l'oggetto ha pezzi, non se è interagibile: un sasso che si raccoglie è un pezzo unico; una macchina ferma in primo piano resta in Blender.
- Pixal3D e Turbo girano in locale dentro ComfyUI: `_docs/GENERATORI-3D.md`, "Modelli locali".
- **Non ancora provato:** l'arrivo in Unreal di un modello di Pixal3D o Turbo. Si prova sul primo oggetto vero di un gioco.

### A. Script o no, e tetto di tentativi
**Script in Blender** quando ogni parte si descrive con quote: sezioni costanti o di rivoluzione, estrusioni, smussi, pezzi rigidi separati. In pratica prop, architettura, veicoli, macchine, personaggi dichiaratamente a pezzi duri. [P 2]

**Prova pratica, prima della prima mesh:** si scrive `parti.json`. Se una parte non si descrive senza scrivere "modellata a mano" o "scolpita", quella parte non è da script. [L]

**Vietato insistere con lo script** su superfici a doppia curvatura senza quote: corpi, visi, mani, stoffa, capelli, animali, piante, rocce. Eccezioni: lo stile squadrato dichiarato nel concept [P 2] e, dal 2026-12-24, le figure vestite con quattro viste coerenti, per la strada del passo B0 [P vend].

**Tetto:**
- per parte: tre giri di correzione, poi si mostra;
- per asset: **un solo blocco delle forme mostrato all'utente**. Se lo boccia come "lontano", la strada cambia subito. Mai una seconda versione da script della stessa forma;
- su qualsiasi strada: al massimo due versioni complete dello stesso asset. Alla terza ci si ferma e si propone il cambio.

**Organici** (personaggi, animali, piante, pieghe di stoffa): passi A0 e B0. Il gusto resta all'utente.

### B0. Organici importanti: testa a testa
Decisione dell'utente del 2026-12-25; sostituisce quella del 2026-12-24. Gli organici con pezzi da staccare (le spine di un cactus) vanno diretti in Blender, quelli di sfondo diretti a Turbo (passo A0).

**Il testa a testa, una volta sola per asset:**
1. Quattro viste coerenti (scheda 02). Blender e Pixal3D le usano tutte e quattro; Turbo solo il fronte.
2. Blender: blocco delle forme da script, senza rifiniture. Pixal3D e Turbo: due tentativi ciascuno, perché un difetto può essere un caso.
3. Foto dalle stesse viste, un foglio solo accanto al concept. L'utente sceglie; gli altri si cancellano.
4. Può vincere una combinazione: corpo da Pixal3D, oggetti e correzioni in Blender.

| Strada | Dalle prove |
|---|---|
| **Blender: script più Sculpt** | oggetti e pezzi separati migliori, misure esatte; stoffa peggiore [P vend] |
| **Pixal3D** | personaggi e decorazioni: il migliore sul venditore (quattro viste) e sull'ascia (una); colori a volte da correggere. Da una vista sola saguaro e botte pendono di lato [P gara] |
| **TRELLIS.2 Turbo** | piante e forme semplici: il migliore su saguaro e botte, dritto e pulito; sul venditore chiude il cappuccio con una parete [P gara] |

Rig sempre in Blender e Unreal (scheda 05).

**Script più Sculpt, nell'ordine:**
1. Forma di base da script, con le quote lette dalle quattro viste.
2. Pieghe grandi già nella forma di partenza; simulazione di stoffa solo per rifinirle. Allargare il tessuto nella simulazione lo accartoccia.
3. Sculpt da script, con Blender aperto a schermo: mesh rada (circa 4 mm) per lisciare e spostare, poi fitta (circa 2 mm) per pieghe e cuciture, poi di nuovo rada per fonderle. Forza del pennello Draw fra 0,10 e 0,20. Lontano dai bordi aperti.
4. Foto dalle stesse viste dei disegni dopo ogni giro: il pennello non vede il risultato. Vale il tetto di tre giri per parte.
5. Se serve, ultimo tocco dell'utente con la penna, su una copia: rilanciare lo script riscrive il file.

**Pixal3D e Turbo, dopo la generazione:** si controllano inclinazione, retro, colori, oggetti piccoli fusi al corpo e vetro. Escono solo triangoli, circa 200.000 con il limite usato in prova, in 1.000-2.400 isole UV: si alleggeriscono secondo il livello dell'asset, cuocendo normali e colore sulla versione leggera. Un personaggio da animare va rifatto di topologia. [P gara]

**Pixal3D: triangoli larghi dove è liscio, fitti sui dettagli** (richiesta dell'utente del 2026-12-31, come fa Tripo). Pixal3D disegna le curve a facce piatte e poi le riempie di triangoli tutti uguali. Quindi, sempre in quest'ordine: [P pixal rete]
1. salvare la forma densa, cioè l'uscita del nodo `RemeshMesh` (3-7 milioni di triangoli), non quella già alleggerita dal nodo `DecimateMesh`;
2. `_tools/mesh_generata/liscia_facce.py`: toglie le facce piatte e tiene fermi rivetti, bordi e giunture;
3. `_tools/mesh_generata/rete_adattiva.py`: alleggerisce, in un lancio solo, la versione alta e quella da gioco;
4. foto in argilla prima e dopo: spigoli mangiati o segni rimasti si correggono con `soglia` e `segui`.

Mai alleggerire senza il passo 2: i triangoli finirebbero sugli spigoli delle sfaccettature. Provato solo sulla forma di tre oggetti duri: **UV e cottura di colore e normali sulla rete nuova sono da provare**, e così gli organici.

Esempi in locale: `_sandbox/VenditoreBlender/` (pennelli in `sculpt/`) e `_sandbox/Gara3D/`.

### B. Ricetta Tripo per gli organici (archivio)
**Non si usa più dal 2026-12-26**: organici in locale, passi A0 e B0. Resta per le lezioni e per i modelli già fatti così.

| # | Passo | Chi | Provato? |
|---|---|---|---|
| 1 | Concept approvato | utente | regola 4 |
| 2 | Fascicolo ridotto (scheda 02) | noi, Nano Banana | [P tav] (il fascicolo ridotto non è mai stato generato) |
| 3 | Quattro viste coerenti con le braccia, stile finale | noi | [P tripo] |
| 4 | Generazione Smart Mesh P2.0 a quad, senza texture, privata, export FBX (100 crediti) | Tripo | [P tripo] |
| 5 | Pulizia: spigoli non manifold, schegge, parti nominate, pezzi riuniti | noi, script | [P tripo] |
| 6 | Smart UV sul modello unito (scheda 04) | Tripo, 20 crediti | [P tripo] |
| 7 | Spessore ai gusci aperti, raccordi (stivali, bottoni) | noi | [P tripo] |
| 8 | Corpo base con gli stessi ingombri del personaggio vestito (passo G) | noi, script | [P h35] una volta, con limiti |
| 9 | Texture piatta 1:1 sulle UV (scheda 04) | noi, script | [P tripo] |
| 10 | Controllo in grigio a facce posteriori nascoste, foglio di confronto, **stop** | noi, poi utente | foglio [P 2]; facce nascoste [P tripo] a mano |
| 11 | Rig nostro (scheda 05) | noi | [P tripo] |
| 12 | Unreal e collaudo in gioco | noi | [P tripo] |

Il passo 8 è obbligatorio; è stato provato una volta con i limiti scritti al passo G.

**Cosa fa Tripo:** volume, sagoma, pieghe, retro, quad, UV. **Resta a noi:** viste, pulizia, spessore, ciò che sta sotto i capi (Tripo non lo crea), viso (esce generico), texture, rig, animazioni, collaudo.

**Costo per personaggio:** circa 0,65 USD di viste più 120 crediti (circa 0,80 USD), più il fascicolo ridotto. I singoli prezzi sono [P tripo]; la somma è una stima [I].

Dettagli di passo:
- **Passo 4:** la simmetria di P2.0 è automatica e non si spegne; non è verificato quanto pesi. Una vista che contraddice le altre dà un secondo viso sulla nuca. [P tripo]
- **Passo 5:** si tolgono spigoli con 3-4 facce aperti e schegge da una faccia; le parti si nominano. Tutto in un oggetto solo per Smart UV, che rifiuta i modelli a più oggetti; le parti restano pezzi staccati dentro l'oggetto. [P tripo]
- **Passo 7, spessore dei gusci:** Unreal non disegna le facce posteriori, quindi un guscio senza spessore da sotto è bucato. Guscio interno di 8 mm con orlo a quad, costruito a mano: copia delle facce spostata lungo la normale, facce girate, anello di quad sull'orlo. `bmesh.ops.solidify` sulle mesh di Tripo spara vertici fino a 1 m dove le normali sono storte. Controllo: nessuno spigolo oltre 15 cm. [P tripo]
- **Passo 10:** il collaudo in Blender usa `use_backface_culling`, per vedere ciò che vedrebbe il motore. [P tripo]

### B2. Parte per parte — archivio, era in prova dal 2026-12-16
**Non si usa più dal 2026-12-26**, come il passo B da cui dipende.
Variante della strada B per i personaggi principali. **Non è ancora regola:** la prova è il guardiano semi-realistico del prompt 2 (`_docs/ricerca/stefan/PROMPT_DOPO_AUDIT.md`); se il collaudo passa, prende il posto dei passi 3-4 della tabella sopra. Fino ad allora vale la strada B. Motivo: nello studio dei video di Stefan (sezione 2) è la differenza principale tra il suo personaggio e il nostro; decisione dell'utente del 2026-12-16 di provarla. [L Stefan]

| # | Passo | Note |
|---|---|---|
| 1 | Immagini per parte in posa ad A, testa grande a sé (scheda 02, "Immagini per parte") | Prima di generare: crediti previsti contati e detti all'utente (regola 6) |
| 2 | **Parti semplici già basse:** Smart Mesh P2.0 a quad, una parte alla volta. **Il corpo vestito è una parte sola:** busto, capi, mani e pantaloni escono insieme da Tripo. Si separa solo ciò che si stacca davvero e ha la giunzione coperta: testa (collo sotto barba o colletto), capelli, cappello, stivali, accessori, armi | Mai generare mani, gambe o bacino come parti a sé e ricostruire i raccordi da script: tre giri bocciati sul guardiano semi-realistico (2026-12-16). Sotto i capi non si aggiunge niente: Tripo lascia un loop sul bordo delle maniche e il vuoto dentro [L Stefan] |
| 3 | **Quattro densità per parte**, si tiene la migliore | Fasce di partenza: testa circa 5.000 facce, pezzi piccoli 500-1.000, capelli e peluria 1.500-3.000 [L Stefan]; da tarare sulla prova |
| 4 | **Pezzi ricchi da alta:** H3.5 come alta (cappotto con pieghe, fibbie, cuoio lavorato), poi bassa a quad (Retopology di Tripo a quad o P2.0) e cottura di normali e AO (scheda 04, passo 13) | Scelta dell'utente del 2026-12-16: P2.0 bassa standard, H3.5 alta da cuocere (`_docs/GENERATORI-3D.md`) |
| 5 | **Se il personaggio è a pezzi, tutti i pezzi e i loro raccordi vengono da Tripo** (decisione dell'utente del 2026-12-16: Blender da script non è in grado di fare i raccordi organici). **Assemblaggio in Blender, solo a pennelli:** parti sull'immagine di riferimento (piedi a zero, raggi X), poi maschera, Mask Slice con chiusura dei buchi, Smooth, proportional editing; **RetopoFlow** su buchi, dita e loop mancanti. Da script solo le stesse operazioni (spostare, lisciare, chiudere un buco), mai geometria nuova per i raccordi | Quad, mai decimate come base. RetopoFlow: installazione approvata il 2026-12-16, si installa nella prova (`_docs/STRUMENTI.md`) |
| 6 | Budget dichiarato prima, ripartito per area | 40-60 mila triangoli per un personaggio principale; Stefan arriva a circa 60.000 [L Stefan] |
| 7 | Da qui la strada B riprende dal passo 6 (Smart UV, spessore, corpo base, texture, controllo in grigio, stop) | |

- **Geometria sempre coperta:** si toglie, d'accordo con il corpo base della sezione G (il corpo riempie i capi, non si duplica sotto). [L Stefan]
- **Cosa misura la prova:** quota di quad, triangoli per area, somiglianza (revisore e foglio di confronto), crediti spesi, tempo di assemblaggio; confronto con il P2.0 intero di oggi.
- **"Generate in Parts" di Tripo** non è questa strada: divide un modello già generato e ha spezzato la testa del guardiano in 8 pezzi senza corpo sotto i capi. [P tripo]

### C. Forme dure da script
**Riaperta dal 2026-12-20:** dopo la stufa del Faro e il robot v3 (`_sandbox/ProvaRobot`) l'utente ha detto che abbiamo trovato come modellare in Blender. Era sospesa dal 2026-12-16, dopo le v1 e v2 bocciate dello stesso robot. Vale per le **forme dure**; gli organici restano al generatore (B). UV e texture provate sul robot v3 (scheda 04, passo 14). Rig a pezzi rigidi e arrivo in Unreal provati sullo stesso robot (scheda 05, passo 3): snodi modellati come veri perni (sfere, tamburi) si animano senza altro lavoro.

**Ordine dei passi e strumenti pronti: scheda 13.** Qui resta il perché.

**Metodo che ha funzionato** [P stufa, P robot v3]. Esempio completo: `_tools/forme_dure/esempio_robot/crea.py`.
- **a. Guardare prima di scrivere.** In testa allo script, per ogni parte, la forma vista nel concept a parole ("pagnotta: raggi grandi in alto, piccoli in basso") e lo strumento. Mai la primitiva più vicina.
- **b. Misure dai pixel, tutte con la stessa scala.** La tavola dà le quote, ma **sulle forme e sugli spessori comanda il concept**: la tavola del robot assottigliava gli arti, e la v2 è nata sbagliata da lì. Lo script lavora in pixel e scala alla fine.
- **c. Camera del concept ricostruita** (`camera_concept.py`, una dozzina di punti riconoscibili): concept e modello si confrontano affiancati, a colori, dalla stessa inquadratura. È il passo che fa vedere gli errori.
- **d. Forma nelle sezioni, smusso alla fine.** Raggi diversi per spigolo si scrivono nel profilo; poi smusso piccolo e normali pesate (skill hard surface di Scenario, `_docs/STRUMENTI.md`). Se lo smusso risulta schiacciato (`clamp_probe` oltre 0,1) si corregge la forma sotto.
- **e. Rientri veri:** sportelli, tacche e fessure si tagliano, non si appoggiano sopra.
- **f. Tre giri al massimo**, ognuno con: render, confronto, primi piani, `bx_audit.deliverable`. Il `revisore-somiglianza` guarda prima dell'utente, ma le sue stime si verificano sulle misure: sul robot due su cinque erano sbagliate.
- **g. Dettaglio regolabile:** un solo numero nello script decide lati e segmenti, così la versione da gioco esce dallo stesso file.

Passi:

1. Tavola misurata (scheda 02), poi `parti.json`; un pezzo alla volta dal basso, ogni pezzo una funzione, confrontato con la tavola prima di passare al successivo. Distanza di ogni pezzo dal pezzo a cui si attacca = 0. [P 2]
2. **Mesh pulita:** modellazione a scatola su metà modello con Mirror (asse X, Clipping, Merge 0,001 m), vertici del centro a x = 0; alla risoluzione finale, niente Subdivision applicata, niente retopology. Vietati gli spostamenti casuali dei vertici e gli anelli impilati a fette per imitare una forma organica; le sezioni lungo un asse vanno bene per un solido rigido con profilo misurato. [P 2]
3. Tubi a pochi lati (4, poi 8 con un loop cut); un loop per ogni cambio di profilo e almeno uno a ogni giunto. Per unire due pezzi gli anelli hanno lo stesso numero di vertici. Mano: cubo a parte, palmo in 4 colonne, dita estruse. [L]
4. I confini di colore seguono gli edge loop (orlo, polsino, bordo del berretto). [L]
5. Abiti: un guscio a strato singolo per capo, oggetto a parte; i capi larghi non si ricavano dal corpo. Accessori rigidi: un oggetto per pezzo, appena staccato dal tessuto. [P 2]
6. Budget: 300-1.500 facce per mobile e indie, 1.500-5.000 per mid poly. [L]
7. Un personaggio fatto di pezzi misurabili (tornio, sfere, tubi, scatole) viene da codice al primo giro: un solido chiuso per pezzo, un attributo di faccia per il colore e uno per il pezzo (diventa gruppo di vertici, 100% su un osso). [P 2]
8. Forme organiche da script: non si fanno (A). Palle di argilla e voxel remesh sono [L], non provati.
9. Dopo un voxel remesh: tenere solo il guscio più grande, controllare i bordi non manifold; i tappi delle primitive vanno a triangoli, non a n-gon. [P 2]

### D. Prop da scansione
- Base da Fab prima di tutto (regola 18): è la strada normale per ogni asset, non solo per le scansioni. I generatori in locale e la catena da zero entrano solo se la ricerca non ha dato una base. Si chiede prima di adattarla (la usiamo così o cambiamo qualcosa?). [P 4]
- Con mesh, UV, texture e LOD già finiti **non si rifanno UV né modello**: si lavora solo dove manca qualcosa (vetro in uno slot a parte, ritinta sulle UV originali). [P 4]
- Nanite per mesh opache e statiche; bake su modello leggero per traslucidi, deformabili o dove conta la memoria. [P 4]
- La mesh di collisione `UCX_` dell'FBX esportato si toglie in Blender. [P 4]

### E. Topologia (la regola dei quad è tolta dal 2026-12-17)
- **La regola 20 non c'è più**: nessuna quota di quad da rispettare, nessun retopo fatto solo per arrivarci. Decisione dell'utente del 2026-12-17.
- Una mesh che si deforma (personaggio) si giudica dal collaudo in gioco: se spalle, gomiti e ginocchia reggono, la topologia va bene. Un modello generato in locale esce a triangoli: se non si piega bene si rifà la topologia in Blender. [P tripo]
- Una mesh statica si giudica da peso e aspetto: i triangoli vanno bene, il motore triangola comunque.
- `_tools/mesh_generata/pulisci_mesh.py` triangola: va bene per gli oggetti rigidi e per le alte da cui si cuoce.

### F. Controlli di misura e di somiglianza
- **La sovrapposizione delle sagome è un controllo di misure**: altezza, larghezze alle quote e ingombri del modello contro la tavola. Passa o non passa, in silenzio; la percentuale non si mostra e non si cita mai come prova di somiglianza. Soglia: da definire (le soglie 0,90, 0,95 e 0,98 dei vecchi testi spariscono). Ha dato 0,91-0,96 su quattro modelli bocciati. [P 2, P 5, P tav]
- **Somiglianza, in ordine di peso:**
  1. **Occhio dell'utente sul blocco delle forme**, presto: tre quarti davanti, tre quarti dietro e dall'alto, stesse camere della tavola di volume. [P 2, P tav]
  2. Elenco di 8-12 tratti che definiscono il personaggio, votati sì / in parte / no su ogni vista da un revisore separato che vede solo concept e render. **NON PROVATO** [L]
  3. Rapporti interni misurati (testa su altezza, spalle su altezza, altri sei) sul riferimento e sul render. **NON PROVATO** [L]
  4. Collaudo in gioco, mai su immagine ferma. [P tripo]
- Non esiste un numero che misuri la somiglianza: il cancello vero è il punto 1.

### G. Corpo base con gli stessi ingombri
Il modello base (corpo low poly sotto i vestiti, per scheletro e rig) ha gli stessi ingombri del personaggio finito: busto e braccia riempiono cappotto e maniche, gambe riempiono pantaloni e stivali, con solo lo spessore del tessuto di margine (1-1,5 cm). Se il corpo è più piccolo o diverso dai vestiti, rig e pesi non si assestano e creano errori. Le quote si prendono dalla sagoma del personaggio vestito, non dal corpo nudo; il corpo nudo serve solo per masse e linee di curvatura dove i vestiti non dicono nulla.

**Metodo provato una volta** (guardiano P2.0, 2026-12-16, script `_sandbox/Faro/07_progetti/blender/prova_h35_quad/corpo_base_ingombri.py`, locale). [P h35]
1. Scheletro di punti preso dalle ossa (bacino, busto, collo, spalla-polso, anca-punta del piede), modificatore Skin con Mirror e un livello di suddivisione: mesh unica, chiusa, a quad.
2. Ogni vertice si sposta lungo il raggio che parte dall'asse del suo osso fino alla faccia interna del capo, meno 1,2 cm. L'osso di un vertice è il più vicino **in rapporto al raggio dell'osso**: senza il rapporto il fianco del busto finisce sull'osso della spalla.
3. Dove il raggio esce da un'apertura (giromanica, orlo, collo) il vertice prende la scala dei vicini; alla fine nessun vertice resta a meno di 6 mm dal capo.
4. Pesi **riportati dal capo più vicino**, non automatici: il corpo si muove come il tessuto che lo copre.
5. Sei pose estreme a facce posteriori nascoste, con il corpo in rosso, contando i vertici del corpo che una camera vede attraverso i capi (48 direzioni).

| Misura | Valore |
|---|---|
| Facce, quad | 2.008, 100%, nessun difetto |
| Margine dal capo | media 14,7 mm; 86% dei vertici fra 6 e 20 mm |
| Vuoto mediano dalla faccia esterna del capo (spessa 8 mm) | maniche 22 mm, stivali e pantaloni 16 mm |
| Busto | petto a 1-2 cm dal cappotto; **fianchi e pancia 7-10 cm più stretti** |
| Vertici visibili su 2.010, pesi dal capo | riposo 6; braccia in alto 6; braccia avanti 7; torsione 7; piegato 4; **passo lungo 97; accovacciato 61** |
| Stessi, pesi automatici a calore | 6; 19; 10; 21; 17; 132; 117 |

Limiti trovati, da correggere prima dell'uso su un asset vero:
- fianchi e pancia non riempiono il cappotto: il metodo cede dove i raggi escono dalle aperture;
- il margine minimo non è rispettato ovunque: qualche vertice arriva a 0,2 mm dal capo;
- passo lungo e accovacciato mostrano il corpo dove il cappotto si apre sulle gambe e in qualche punto della schiena; buchi veri e aperture legittime non sono stati separati a numeri;
- provato con un'armatura di prova, senza rig definitivo e senza gioco.

### H. Imperfezioni (regola 19)
Ogni geometria fatta da script passa da imperfezioni misurate prima di andare in scena: fuori piombo e ondulazioni di 1-2 cm, spigoli smussati e irregolari, piccole rotazioni. Valori già usati: fuori piombo 1,2 cm, grana 3 mm, rotazione 0,6°, seme fisso. [P 9] I vani si fanno sulle misure dell'asset vero che li riempie. Modulo comune e controllo che segnala la geometria "perfetta" (più di metà dell'area su un piano entro 1 mm): `_tools/geometria/imperfezioni.py`, dal 2026-12-16 (uso nella scheda `08_scena_resa.md`, passo 4).

### Strade non usate
- **Scultura da agente da zero:** fuori dal metodo, giudicata dall'utente troppo costosa e poco precisa. [L] Dal 2026-12-24 i pennelli guidati da script sono ammessi per rifinire una forma già fatta (passo B0).
- **Image-to-sculpt in locale**, **generatore da una vista sola**, **decimate come base di un personaggio**, **Tripo gratuito da una vista**. Bocciati. [P 5, P tav, P tripo]
- **Quad da un modello 3D locale:** nessuno li dà. Pixal3D e Turbo escono a triangoli; se servono i quad si passa da Blender. [P vend]

### H3.5 a quad: prova fatta, resta il P2.0
Prova minima del 2026-12-16 sul guardiano (audit, proposta 3). Riferimento: H3.5 Ultra, 1.931.704 triangoli, senza UV. File, script e fogli in `_sandbox/Faro/07_progetti/blender/prova_h35_quad/` (locale). Sigla: [P h35].

| | P2.0 di oggi | C: P2.0 avvolto sulla H3.5 (shrinkwrap) | B: retopo a quad di Tripo sulla H3.5 |
|---|---|---|---|
| Facce | 26.778 | 26.778 | 27.624 |
| Quad | 92,3% | 92,3% | 99,4% |
| Distanza dal modello alla H3.5, media / massima | 31,5 / 168 mm | 6,3 / 145 mm | 0,39 / 94 mm |
| Distanza dalla H3.5 al modello, media / massima | 25,9 / 142 mm | 6,8 / 81 mm | 0,64 / 9,6 mm |
| Errore medio di normale | 46,9° | 21,5° | 10,4° |
| Bottoni: distanza media / normale | 11,0 mm / 59° | 5,5 mm / 50° | 1,25 mm / 16° |
| Colletto | 10,9 mm / 59° | 4,3 mm / 30° | 0,62 mm / 11° |
| Bocca degli stivali | 12,3 mm / 46° | 0,7 mm / 16° | 0,74 mm / 16° |
| UV | 74 isole, 81% (Smart UV) | invariate | 379 isole, 62% (uscite dal retopo, export con Pack UV) |
| Spigoli aperti / non manifold | 894 / 3 | 894 / 3 | 1.427 / 0 |
| Crediti | 100 + 20 | 0 in più | 10 in più sulla H3.5 (75) |

- **B, impostazioni:** Retopology, Quad, Smart Mesh spento, 27.000 poligoni (500-50.000), 10 crediti, circa un minuto. Tiene le 11 parti della H3.5 e i loop corrono regolari su maniche e cappotto. Esce già con le UV, una mappa per parte; l'export FBX con Pack UV le mette in un atlante solo. L'export porta anche mappe di normali, non provate. Il modello esce in un'altra scala (alto 0,948 contro 0,967 della H3.5) e va riallineato. [P h35]
- **Limiti di B:** le faccette piccole (barba, berretto) si attenuano e i bottoni esagonali escono tondi; le UV hanno 379 isole (215 sulla testa) contro il tetto di 100; lo Smart UV sul risultato (20 crediti) non è stato eseguito; niente rig né collaudo in gioco, quindi l'animabilità non è verificata. [P h35]
- **C, bocciata da noi dopo due versioni** (tetto del passo A): il volume si avvicina ma i piani netti non tornano, perché i loop del P2.0 non cadono sugli spigoli della H3.5; le dita dei due modelli non coincidono e le mani si rompono. Non si riprova. [P h35]
- **Il P2.0 del guardiano è sotto la soglia del 95% di quad** (92,3%): la soglia va rivista o il P2.0 va ripulito (passo E).
- **Scelta dell'utente (2026-12-16): resta il P2.0.** Era lo standard per i personaggi organici (passo B); dal 2026-12-26 gli organici si fanno in locale, passi A0 e B0. La strada H3.5 più retopo a quad di Tripo come **bassa** del personaggio intero non entra nel metodo.
- La raccomandazione di Claude era H3.5 più retopo per i personaggi a piani netti: non accolta. La H3.5 resta un'alta di riferimento (statue, oggetti rigidi, confronto con il concept).
- **Scelta chiusa dall'utente il 2026-12-16, dopo lo studio dei video di Stefan:** **P2.0 a quad = bassa standard dei personaggi; H3.5 = alta da cui cuocere normali e AO, solo per i pezzi ricchi** (sezione B2, passo 4). Motivo: da settembre a dicembre Stefan indica il P2 come bassa migliore per lo stilizzato e la serie H come alta per il dettaglio fine; la prova qui sopra ha bocciato la H3.5 come bassa, non come alta. La cottura sulla bassa P2.0 resta **in prova** (scheda 04, passo 13).
- Per riaprire la strada B servirebbero tre prove, nessuna fatta: Smart UV sul retopo (20 crediti), rig di prova e collaudo in gioco.
- Nel pannello Retopology c'è anche Smart Mesh P2.0 con Smart UV sull'alta H (60 crediti): non provato. [L]

## Cancello d'uscita
| Controllo | Strumento |
|---|---|
| Zero facce oltre quattro lati | `_tools/controlli/mesh.py`, lanciato da `_tools/cancello.ps1`: blocco. La quota di quad è solo un numero scritto nell'esito, senza soglia |
| Difetti a zero: spigoli con più di due facce, spigoli e vertici sciolti, facce doppie o ad area zero | `mesh.py`: blocco |
| Spigoli di bordo aperti, normali incoerenti | `mesh.py`: avviso (i gusci a strato singolo sono ammessi, C.5) |
| Pezzi volanti, compenetrazioni | a mano; `mesh.py` non li misura (da costruire) |
| Scala, origine, nome secondo `CONVENZIONI.md` | `mesh.py` (scala 1, lato maggiore plausibile, origine alla base o al centro: avviso) e `_tools/controlli/nomi.ps1` (caratteri: blocco; convenzione: avviso) |
| Misure contro la tavola | `_tools/modello_da_concept/confronto_concept.py` e `confronto_impagina.py` (da modificare: audit, proposta 4) |
| Controllo in grigio: 8 direzioni x 3 altezze, corpo e testa | `giro_grigio.py` e `giro_impagina.py` (`"GRIGIO": True` in `confronto_concept.py`) |
| Controllo di ogni pezzo fatto da script: compenetrazioni, pezzi staccati, ventagli, bocche aperte, 8 x 3 viste, primi piani sui difetti, sovrapposizione alla tavola | `_tools/blender/controllo_pezzo.py`, nel Blender aperto; procedura nella skill `blender-script` (dal 2026-12-16) |
| Budget di triangoli | `mesh.py`, con il budget letto da `ASSET_LIST.md`: avviso |
| File salvato su disco, più recente dell'inizio del passaggio | `cancello.ps1`: blocco. Serve aver aperto il passaggio con `-Apri`, altrimenti la data resta non verificata |
| Imperfezioni (regola 19) | `_tools/geometria/imperfezioni.py`: `blender -b <file.blend> --python _tools/geometria/imperfezioni.py -- --controlla <prefisso> [--json esito.json]`; avviso, non blocco |
| Revisore separato (tratti e rapporti) | da costruire (audit, proposta 20); non provato |

**Come si chiude.** All'inizio `_tools\cancello.ps1 -Gioco <cartella> -Asset <SM_Nome> -Passaggio modellazione -Apri`; alla fine lo stesso comando senza `-Apri`. Trova da solo `02_modelli/.../<SM_Nome>.fbx` e l'ultimo `.blend` di `07_progetti/blender/.../<cartella dell'asset>/`, controlla tutti e due, scrive l'esito in `08_test/cancelli/` e, se è verde, la riga in `COSTI.csv`. Se il file di lavoro contiene anche oggetti che non si pubblicano (alte da cui si cuoce, riferimenti, piani d'appoggio) si indica cosa controllare con `-Oggetto <nome>`: provato sulla lanterna eroe del Faro, dove senza `-Oggetto` il cancello bocciava l'alta del bake. I controlli a mano di questa tabella si registrano con `-AMano 'Misure contro la tavola|foglio allegato|si'`; quelli non registrati finiscono in "Non verificato".

## Stop per l'utente
Secondo la proposta 17:

| Livello | Stop | Momento |
|---|---|---|
| Contorno | 1 | alla fine, sul modello con texture |
| Principale: prop eroe, ambiente | 2, più l'ok sul concept | presto, sul blocco delle forme e sull'inquadratura (grigio, senza materiali); tardi, sui primi piani in gioco |
| Principale: personaggio | 3, più l'ok sul concept | blocco delle forme; modello e texture in Blender (regola 16); collaudo in gioco |
| In serie | 1 sul primo, poi a campione | foglio con tutte le varianti |

Tra uno stop e l'altro non arrivano domande. Il foglio del blocco delle forme ha tre quarti davanti, dietro e dall'alto, in grigio. Niente Unreal senza ok su modello e texture.

## Strumenti
- Blender (script, MCP), `_tools/modello_da_concept/`, `_tools/mesh_generata/pulisci_mesh.py`.
- `_tools/cancello.ps1` e `_tools/controlli/mesh.py` per il cancello; `_tools/controlli/prova_controlli.ps1` dopo ogni modifica alle soglie.
- ComfyUI in locale con Pixal3D e TRELLIS.2 Turbo (passi A0 e B0): `_docs/GENERATORI-3D.md`.
- Tripo Studio, non più in uso dal 2026-12-26: P2.0, Smart UV, H3.5 come alta da cuocere (B2). `_docs/GENERATORI-3D.md` (ricetta e prezzi), `_docs/ricerca/2026-12-15_tripo-pro-studio.md`.
- RetopoFlow (add-on gratuito di Blender) per l'assemblaggio della strada B2: installazione approvata il 2026-12-16, non ancora installato.
- Fab e `FabToolset` (MCP di Unreal) per le basi.

## Lezioni collegate
- `_docs/lezioni/blender_script.md`
- `_docs/lezioni/generatori.md`
