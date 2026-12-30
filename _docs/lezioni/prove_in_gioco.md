# Lezioni — Prove in gioco (finestra di gioco, PIE, catture, input esterni, processi)
Si legge prima di lanciare il gioco, catturarne immagini, guidarlo da script o dichiarare che un risultato "regge".

## Fare
| Fare | Motivo | Origine |
|---|---|---|
| Nelle prove a tempo aspettare l'evento e poi contare i secondi, non guardare a un orario fisso; e tenere la finestra di gioco davanti alle altre | Con foto pesanti un controllo giusto falliva, perché guardava prima che la camera fosse tornata; dietro alle altre finestre il gioco scende a circa 3 immagini al secondo e la prova dura il triplo | Damn Cactus, macchinetta, 2026-12-30 |
| La copia da pubblicare si prova con la prova automatica della novità, non solo compilandola: lì mancano i file che non si possono ridistribuire. Ciò che dipende da uno di loro deve funzionare anche senza | Senza le sue animazioni il venditore era spento del tutto: chi scaricava il gioco non poteva comprare | Damn Cactus, raccolta, 2026-12-30 |
| Lanciare `prova-gioco.ps1` da PowerShell, mai da bash | Da bash gli argomenti si spezzano e la mappa non parte (schermo nero) | P 3, PIP:379 |
| Chiudere la finestra di gioco prima di compilare o salvare Blueprint da script, e prima di riaprirla confrontare la data dei `.uasset` con l'ultima modifica | Con il gioco aperto il salvataggio fallisce senza errore: l'editor ha il nuovo, il gioco riapre il vecchio | gioco in prova, blocchi grigi, giro 1 |
| Rifare la cattura qualche secondo dopo l'avvio | La prima cattura può essere nera o col materiale grigio di default per la compilazione degli shader | P 2, PIP:251, STR:105 |
| Portare il gioco in primo piano prima di premere tasti; per fotografare mentre cammina serve un tasto tenuto giù durante la foto (`giu:w` / `su:w` in `gioca-finestra.ps1`; `guida-gioco.ps1` è stato ritirato il 2026-12-16) | Fuori dal primo piano i tasti finiscono in un'altra finestra | P 3, PIP:379, PIP:378 |
| Controllare che ogni script di prova segnali gli input esterni e scartare le immagini da quel punto | Un tasto fisico premuto ha prodotto il falso difetto "lanterna già accesa" | P 8, P 9, PIP:650, PIP:713 |
| Lasciare mouse e tastiera quando gira una prova guidata | La finestra di gioco prende il mouse e la camera segue qualsiasi mouse fisico | P 6, PIP:496, PIP:518 |
| Chiudere la finestra di gioco per numero di processo, mai per titolo | Il titolo dell'editor comincia con lo stesso nome del gioco | P 10, PIP:790 |
| Dichiarare una correzione "a posto" solo dopo averla vista nella finestra di gioco, non nel PIE | Il PIE usa la versione in memoria, la finestra legge il file vecchio su disco | P 3, PIP:377 |
| Collaudare un personaggio in movimento: salto, camminata, camera bassa, raccordi, da più lati | Un fotogramma fermo aveva dato per buono un modello con il cappotto bucato | P tripo, TRP:418, TRP:427 |
| Giudicare effetti e luci su sequenze di 4-6 fotogrammi | Un fotogramma solo non dice niente con lampi o particelle veloci | P 7, PIP:547 |
| Usare `viewmode unlit` per controllare colori e sagome in una stanza buia | Le catture con le luci servono solo alla resa | P 2, PIP:250 |
| Catturare l'interfaccia con `CaptureGameViewport`, non con `HighResShot` | `HighResShot` non include i widget | P 10, PIP:752 |
| Mettere la SceneCapture nel livello prima di avviare il PIE | Da Python non si crea un attore nel mondo di gioco | P 3, PIP:351 |
| Provare i casi limite: E lontano da tutto, porta senza chiave, oggetto già aperto, ordine dei passi invertito | I difetti stavano nelle posizioni e nell'ordine, non nella logica | P 6, PIP:498, PIP:516 |
| Fare un giro a piedi su più punti della stanza misurando quanto il personaggio viene spinto via, oltre alle viste fisse | Una vista sola nasconde i buchi | P 9, PIP:677 |
| Fare ogni giro di regia cambiando una cosa sola e dicendo cosa resta fermo e cosa guardare; camere fisse a esposizione bloccata | Altrimenti non si sa cosa ha cambiato la resa | P 9, PIP:172, PIP:677 |
| Scrivere il brief come inquadrature di prova verificabili su un'immagine, non come aggettivi | Ogni prova diventa una cattura da fare | P 9, PIP:169 |
| Misurare i costi nel gioco fuori dall'editor alla risoluzione vera, FPS sbloccati | L'editor in finestra bassa dà numeri diversi (circa 7 ms contro 14) | P 9, PIP:696, PIP:697 |
| Fermare una prova quando il passaggio è dimostrato e scrivere cosa si è imparato | In sandbox non si insegue la resa finale | P 1, PIP:165 |
| Confrontare il contrasto della UI a 1440p con il PC fermo | Il giro era stato disturbato da input esterni | P 10, PIP:807 |

## Non fare
| Non fare | Motivo | Origine |
|---|---|---|
| Curare il mal di mare con una camera più lenta che aspetta prima di muoversi | Resta ferma, poi recupera a scatti: rimane indietro rispetto alla scelta e il picco sale (225 gradi al secondo contro 152). Prima si guarda il campo visivo: largo e fisso | Damn Cactus, 2026-12-29, da confermare |
| Tenere aperte più finestre di gioco o una prova PIE interrotta | Le finestre vecchie e il PIE bloccano salvataggi e script | P 1, PIP:210, PIP:712 |
| Dare per buono un risultato da un solo fotogramma fermo | Salto, camera bassa e raccordi mostrano i difetti | P tripo, P 3, TRP:418, PIP:358 |
| Giudicare la prima cattura dopo un cambio di luce | Lumen non si è ancora assestato | P 9, PIP:701, REG:75 |
| Usare un percorso automatico a tasti fino alla porta come prova della logica | Il personaggio si incastra tra gli oggetti; è un limite della prova | P 8, PIP:658 |
| Nominare parametri PowerShell che differiscono solo per maiuscole | PowerShell non le distingue (`$Argomenti` e `$argomenti`) | P 8, PIP:656 |
| Prendere le immagini quando l'editor è in secondo piano | La viewport non si ridisegna | P 4, PIP:441 |
| Contare le righe `LogAutomationTest: Condition failed` e gli avvisi di widget in `-game` come difetti del progetto | Sono autotest del motore e porta MCP occupata dall editor aperto | P 1, PIP:214 |
