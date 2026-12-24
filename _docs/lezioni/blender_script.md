# Lezioni — Blender da script (modellazione, UV, pesi, export)
Si legge prima di costruire, da script, un modello, le sue UV, il rig o l'export verso il motore.

## Fare
| Fare | Motivo | Origine |
|---|---|---|
| Prima di modellare, far concordare le viste della tavola in altezza (collo e altri punti entro il 6%) | Modellare attorno a viste che si contraddicono produce un modello che non torna con nessuna | P tav, PIP:93 |
| Ricavare dalla tavola una tabella dei punti di riferimento (pixel e quota in metri) e le proporzioni come frazioni, poi un elenco pezzi con quote | Il giudizio a occhio ha lasciato passare una mascella a 0,52 invece di 0,37 | P tav, PIP:94, PIP:98, PIP:109 |
| Costruire un pezzo alla volta dal basso, controllare distanze e compenetrazioni dopo ogni pezzo, al massimo tre giri di correzione prima di mostrare | Gli errori trovati alla fine costano un rifacimento; tre giri bastano a vedere se la strada regge | P tav, PIP:94, PIP:123 |
| Modellare a scatola su metà modello con Mirror (asse X, Clipping, Merge 0,001 m), vertici del centro a x = 0, alla risoluzione finale | Evita Subdivision applicata e retopology, e la simmetria resta esatta | P tav, PIP:85 |
| Mettere un loop a ogni giunto e a ogni confine di colore (orlo, polsino, bordo del berretto) | La tinta piatta ha un bordo netto senza dipingere, e il giunto si piega | P tav, PIP:100, PIP:101 |
| Fare tubi con pochi lati (4, poi 8 con un loop cut) e unire due pezzi solo se i due anelli hanno lo stesso numero di vertici | Si evitano gradini e raccordi forzati | P tav, PIP:87 |
| Fare ogni capo come guscio a strato singolo, oggetto a parte, staccato dal corpo e appoggiato solo a spalle e collo; cancellare le facce che nessuno vede | I capi larghi ricavati dal corpo bucano o si compenetrano | P tav, PIP:89 |
| Dare ai vestiti un guscio interno con spessore (circa 8 mm) costruito a mano: copia delle facce spostata lungo la normale, facce girate, anello di quad sull'orlo; poi controllare che nessuno spigolo superi 15 cm | Unreal non disegna le facce posteriori: da sotto il cappotto sembrava bucato | P tripo, TRP:422, TRP:426 |
| Prima di mostrare un modello portare a zero: bordi non manifold non voluti, facce doppie o ad area zero, normali incoerenti, vertici sciolti, pezzi volanti, triangoli che si compenetrano, n-gon | Sono i difetti che la texture non nasconde e che l'utente vede al primo giro | P tav, PIP:90 |
| Controllare il modello in grigio unico da 8 direzioni x 3 altezze (anche da sopra e da sotto), corpo intero e testa da vicino | Le viste di fronte e di lato passano mentre il modello è rovinato da sopra e da sotto | P 2, P tav, PIP:91 |
| Confrontare tavola e modello guardando le immagini, non il ricordo di ciò che si è costruito; ogni giro vota riga per riga una checklist numerica | Il ricordo giustifica ciò che si è fatto | P 2, PIP:108 |
| Per prop dalla sagoma: soglia sulla vista di lato, contorno ridotto a circa 30 punti, estrusione, bevel 2 mm, poi controllo di montaggio a numeri (distanza pezzo-attacco = 0, triangoli, ingombro) | Un prop si misura con il righello e si verifica con numeri | P 2, PIP:111 |
| Far nascere le UV con la primitiva: fianco in una striscia, tappi e coni a disco, sfere con due cuciture opposte, copie identiche sulla stessa isola, facce sepolte tolte; poi tutte le isole alla stessa scala e vicine per parte del corpo | Le UV automatiche frammentano i pezzi e una sfera con una sola cucitura diventa una striscia degenere | P 2, PIP:137, PIP:248 |
| Tagliare le UV dove non si vedono (interno di braccia e gambe, centro schiena, sotto) o sugli spigoli vivi, un pezzo alla volta, poi `Average Islands Scale`, margine 0,01; controllare la densità isola per isola | Una media buona può nascondere un'isola schiacciata | P 2, PIP:103, PIP:130 |
| Usare un atlante quadrato unico; colorare per riempimento di ogni faccia con la tinta del pezzo, allargata di 2-4 pixel oltre il bordo | Il margine evita le righe sulle giunzioni | P 2, PIP:131 |
| Tenere i colori di base senza luce, dentro 30-243 sRGB, e fare i dettagli come geometria quando possibile | Resta illuminabile nel motore; sopracciglia e bottoni dipinti perdono qualità | P 2, PIP:132, PIP:133 |
| Per i pezzi duri usare pesi rigidi: ogni pezzo segue un solo osso al 100%, scritto dal nome del pezzo; ossa con i nomi del manichino di Unreal | Nessun vertice conteso e retarget automatico | P 2, PIP:139, PIP:242 |
| Per i pezzi morbidi scrivere i pesi da script lungo catene di ossa (massimo 4 per vertice), mescolare le zone con fattore morbido e levigare con i vicini sulla mesh (circa 10 passate) | Un confine netto fra due zone diventa una punta o una frangia in posa | P 2, P tripo, PIP:245, PIP:292, PIP:112 |
| Dare a ogni bottone o accessorio sopra una stoffa la media dei pesi della stoffa sotto il suo centro; per i gusci larghi usare pesi a diffusione di calore su una copia della sola parte | Il bottone con regola di busto finiva dentro il cappotto nel salto | P tripo, TRP:423, TRP:411 |
| Fare i pesi della testa al 100% su `head`, le mani sulla loro ossa, e separare con due ossa sue la falda lunga | Il cappotto non si apre come un paio di pantaloni | P 2, PIP:112, PIP:246 |
| Esportare in centimetri veri: unità di scena 0.01, tutto ingrandito di 100, scala applicata, export, poi tornare in metri | Esportando in metri la radice dello scheletro arriva a scala 100 | P 2, PIP:243 |
| Esportare FBX con rig con `Apply Transform` spento, `Add Leaf Bones` spento, scala 1, e reimportare in una scena vuota stampando ossa, triangoli, altezza | Si scoprono le scale strane prima del motore | P 2, PIP:115 |
| Chiamare l'oggetto armatura `Armature`, con la radice `root` a terra tra i piedi | Unreal scarta il nome e la radice resta `root` | P 2, PIP:242 |
| Verificare l'orientamento misurando mano sinistra e punta del piede dopo l'import (in Blender il personaggio guarda -Y) | Una formula di conversione degli assi può essere sbagliata | P 2, PIP:244 |
| Dare a ogni slot di materiale il nome definitivo (`M_...`) e usare i materiali di Blender solo per distinguere gli slot | I materiali veri si fanno in Unreal | P 1, PIP:55 |
| Per un prop eroe da scansione: togliere la mesh di collisione `UCX_` dall'FBX esportato e cambiare il vetro in uno slot a parte selezionando le facce, senza tagliare la mesh | La fotogrammetria non cattura il vetro trasparente | P 4, PIP:409, PIP:410 |
| Per un prop eroe è ammesso cuocere e ritinteggiare da Blender sulle UV originali; ritinta con maschere da curvatura, altezza, occlusione | È l'unico modo di ottenere roughness e ruggine nostre senza Substance | P 4, DEC:143, PIP:411 |
| Cuocere l'occlusione nascondendo il resto della scena e con distanza corta; normal con verde invertito per Unreal | Altrimenti il guscio intorno la fa uscire tutta nera | P 4, PIP:428 |
| Dopo un voxel remesh tenere solo il guscio più grande e fondere i doppi; controllare i bordi aperti sull'asse di simmetria | QuadriFlow rifiuta i gusci staccati e lascia cuciture aperte | P tav, PIP:135 |
| Fare i tappi delle primitive a triangoli, non a n-gon | Gli n-gon sono fuori dai controlli a zero | P tav, PIP:135 |
| Dopo tagli a griglia su facce con un foro, togliere le facce col centro dentro il vano | Restano triangoli sopra il vano | P 9, PIP:711 |
| Per un clip fatto in Blender scrivere le chiavi sull'armatura su cui gireranno, dalla stessa posa di riposo; controllare scivolamento del piede, vertice più basso sopra il pavimento, primo e ultimo fotogramma uguali nei loop | Il clip deve funzionare sullo scheletro del gioco | P 2, PIP:114 |
| Importare un BVH con `update_scene_fps=False` e fissare 30 fps, `fps_base` 1 | La scena passava a 30,0003 fps e Unreal rifiutava l'FBX | P 3, PIP:347 |
| Riassegnare per intero la lista `mesh.materials` e rileggerla | La proprietà restituisce copie; lo slot vuoto si vede come grigio a scacchi | P 2, PIP:249 |
| Riscalare il capo alle misure del corpo prima di vestirlo (adattarlo, poi pesi con Data Transfer) | Un capo generato a parte esce in un'altra scala: vestito senza riscalare entra nel corpo o galleggia | L Stefan, `ricerca/stefan/` (2026-12-16) |
| Dare all'agente un compito alla volta, in ordine di difficoltà (prima il rischio maggiore), e controllare l'esito prima del successivo | Più compiti insieme si sporcano a vicenda e il difetto non si sa a chi attribuirlo | L Stefan, `ricerca/stefan/` (2026-12-16) |
| Fili, montature, cavi e maniglie tonde: curve di Blender con bevel tondo e torsione minima, poi convertite in mesh; i profili che seguono una superficie si lisciano (inviluppo e media mobile) prima di diventare punti di controllo | Il tubo calcolato a mano si strozza dove la sua terna si gira e copia gli scalini dei raggi sulla superficie | P semireal |
| Dopo ogni pezzo fatto da script lanciare `_tools/blender/controllo_pezzo.py` con i pezzi che tocca e la tavola, e guardare i tre fogli (8 x 3, primi piani, tavola) prima di mostrarlo; al terzo giro che non passa cambiare strada | Mani girate, gambe a pera, avambracci a ventaglio e occhiali nelle sopracciglia passavano le viste scelte a mano; il controllo li trova da solo | P semireal |
| Prima di giudicare un modello, viewport chiaro: sfondo neutro, oggetti di servizio nascosti, materiale grigio unico, vista inquadrata sul pezzo | Un viewport affollato o scuro nasconde i difetti e falsa il giudizio, dell'agente e dell'utente | L Stefan, `ricerca/stefan/` (2026-12-16) |
| Mano stilizzata da script: volumi con campi di distanza (numpy) fusi e incisi, poi mesh con `openvdb` di Blender. Posa di base aperta, dita staccate fino al palmo, presa del concept rifatta con le ossa per il confronto. Modello: `DamnCactus/07_progetti/blender/mano/crea_mano.py` | Alla prima versione era modellata già a pinza: non si poteva riusare per altri oggetti (utente, 2026-12-23). I volumi del palmo devono fermarsi prima delle nocche, altrimenti incollano le dita; i tratti di un solco si uniscono e si scavano una volta sola, altrimenti restano perline | P DamnCactus, mano |
| Mano da campi di distanza: i coni delle dita proseguono dentro il palmo e l'attaccatura si liscia solo lì, dal lato del dorso; il pollice nasce già girato nella scultura | Le dita appoggiate sul dorso sembravano ossa che escono, e girare il pollice con le ossa del rig lo rendeva innaturale (utente, 2026-12-24) | P DamnCactus, mano |
| Quando uno script rifà un pezzo, togliere prima l'oggetto e la mesh con quel nome, poi confrontare le misure esportate con quelle attese | Blender chiama il nuovo `.001` e si esporta il vecchio: il controllo di mesh era verde su quello sbagliato | P DamnCactus, cactus |

## Non fare
| Non fare | Motivo | Origine |
|---|---|---|
| Impilare anelli (loft a fette) o spostare vertici a caso | Lasciano gradini orizzontali che la texture non nasconde | P 2, PIP:86 |
| Dipingere per nascondere una forma sbagliata, o abbassare una soglia per passare | Il difetto resta e il controllo perde senso | P 2, PIP:95 |
| Costruire da codice personaggi organici (viso, mani, pieghe) | Viene un robot giocattolo; da codice riesce ciò che si misura con un righello | P 2, PIP:107, PIP:143 |
| Usare Smart UV su tutto un personaggio per dipingerci sopra | Centinaia di isole per parte: vanno bene per il bake, non per dipingere | P 2, P tripo, PIP:137, TRP:306 |
| Usare i pesi automatici di Blender su pezzi che si compenetrano o su un guscio unico | Falliscono; servono pesi per zona scritti da script | P 2, P tripo, PIP:245, PIP:290 |
| Lisciare i pesi tra due pezzi diversi | L'osso della mano entra nel cappotto e tira fuori una punta | P 2, PIP:112 |
| Esportare in metri | La radice dello scheletro arriva con scala 100 anche con `FBX_SCALE_ALL` | P 2, PIP:243 |
| Usare `bmesh.ops.solidify` su una mesh di Tripo | Vertici sparati fino a un metro dove le normali sono storte | P tripo, TRP:426 |
| Rifare le UV di una sola parte dopo il pack comune | Si sovrappone alle altre e il bake si sporca | P tripo, TRP:310 |
| Usare foil su una mesh a quad | Le cuciture cadono su diagonali che non esistono; maniche e cappotto stirati | P tripo, TRP:396, TRP:398 |
| Rifare UV, modello leggero e bake su una base scaricata già finita | Si rifà peggio il lavoro del fornitore | P 4, PIP:416, DEC:139 |
| Fidarsi di una vista di fronte e di lato mentre il modello è rovinato da sopra | Le viste ortografiche coincidono per costruzione | P tav, PIP:80, PIP:91 |
| Tradurre ogni parte del concept nella primitiva più vicina (scatola, cilindro, anello) e misurare solo gli ingombri | Ingombri giusti, design sbagliato: "completamente off" (utente, robot ProvaRobot, 2026-12-16). Prima del codice si scrive, parte per parte, la forma vista nel concept (bordi, tamburi, conchiglie, tagli obliqui) e la si confronta col concept a colori | P robot, DIARIO ProvaRobot |
| Sovrapporre il modello alla tavola come velatura piena | Copre gli scarti e fa dire "combacia": controllo_pezzo ora disegna la differenza (rosso solo modello, blu solo tavola) | P robot, DIARIO ProvaRobot |
