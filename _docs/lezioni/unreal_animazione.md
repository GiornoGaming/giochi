# Lezioni — Unreal animazione (retarget, Animation Blueprint, foot IK, root motion, montage)
Si legge prima di portare animazioni su uno scheletro, scrivere o convertire un Animation Blueprint, o collegare azioni su un oggetto.

## Fare
| Fare | Motivo | Origine |
|---|---|---|
| Se la posizione dell'attore cambia insieme alla clip (dal volo alla posa), `Corpo->AddTickPrerequisiteActor(this)` in `BeginPlay` | Senza, la posa si calcola prima dello spostamento e il corpo salta per un fotogramma (35 cm sul picchio) | Damn Cactus, picchio, 2026-12-26 |
| Misurare in ogni clip se dita e zampe entrano nel corpo, non solo guardare i filmati | In volo un artiglio entrava nella pancia; visto solo ingrandendo i fotogrammi del gioco | Damn Cactus, picchio, 2026-12-26 |
| Nelle prese misurare il contatto sui soli polpastrelli (ultima falange), con il segno, in ogni fotogramma | Misurando tutto il dito la presa risultava giusta, ma l'indice toccava con la base e il polpastrello era staccato di 7 mm: l'ha visto l'utente in gioco | Damn Cactus, cannuccia, 2026-12-28, `presa_cannuccia.py` `giudica()` |
| Chiamare le ossa con i nomi del manichino di Unreal | Il retargeter automatico riconosce lo scheletro senza mapparlo a mano | P 2, PIP:242 |
| Correggere il retarget alla fonte, nel retargeter: posa di retarget di root e pelvi, un'impostazione alla volta misurando lo scivolamento | Dopo non si può più correggere senza riscrivere chiavi | P 3, PIP:363, PIP:375 |
| Con gambe più corte del manichino mettere a 0 il Blend to Source delle gambe | Con 1 il piede va dove lo metterebbe il manichino e striscia (9,4 contro 2,6 cm/s) | P 3, PIP:374 |
| Con un personaggio tozzo e animazioni di un adulto snello alzare le braccia di circa 20° nella posa di retarget | Le braccia cadono dentro il corpo; si corregge lì, non nel modello | P 2, PIP:247, PIP:234 |
| Ricavare il root dal retarget (proiezione del bacino a terra) prima di usare root motion, Motion Warping o Stride Warping | Lo spostamento stava sul bacino e il root motion non muoveva la capsula | P 3, PIP:356 |
| Con la clip che cammina sul posto accendere `force_root_lock` su ogni clip del blend space | L'ABP in "root motion solo dai montage" non toglie il root motion e il corpo avanza da solo | P 3, PIP:377 |
| Riempire il blend space con la velocità del piede in appoggio (o della radice della clip) e fare la `MaxWalkSpeed` uguale; i campioni dentro l'asse | Il campione fuori asse viene scartato in silenzio e il passo suona a velocità doppia | P 3, P tripo, PIP:340, PIP:357, PIP:377, PIP:304 |
| Scollegare il nodo `CR_Mannequin_FootIK` (`togli_ik_piedi`) dall'ABP convertito su ogni personaggio con proporzioni diverse; se serve il foot IK su terreno irregolare rifarlo sulle sue gambe | Su proporzioni non umane divarica le gambe, gira le suole, inchioda i piedi | P 1, P 2, P 3, P tripo, PIP:139, PIP:294, PIP:360, PIP:377, DEC:113, DEC:177 |
| Dopo un retarget verificare che le ossa ausiliarie (`ik_foot`, `ik_hand`) seguano quelle vere | Restano a (0,0,0) in ogni fotogramma | P 3, PIP:377 |
| Per ogni clip controllare lunghezza bacino-testa e coscia, root dritto, piede in appoggio fermo, salto al loop; fare i fogli anche con l'ABP del gioco | Il controllo sulla clip da sola era giusto e il gioco no | P 3, P tripo, PIP:294, PIP:367, PIP:377 |
| Verificare una camminata con l'animazione vera: esportare da Unreal l'FBX convertito, metterlo su una copia della mesh in Blender e rendere 4 fotogrammi da 3 viste | Le pose di prova inventate non bastano | P tripo, PIP:295 |
| Dopo ogni modifica a pesi, scheletro o animazioni esportare da Unreal la mesh che usa il gioco e controllarla | L'utente ha visto due volte "la versione vecchia" | P 3, P tripo, PIP:294, PIP:377 |
| Correggere tagli, loop, inversioni e altezze di una clip in Blender sull'FBX prima dell'import | I dati sono sotto controllo e non si riscrivono le pose | P 3, PIP:354, PIP:364 |
| Prendere una locomozione pulita da un progetto di Epic (Game Animation Sample) copiando solo le dipendenze con un commandlet | Clip coerenti, 30 MB invece di 7 GB | P 3, PIP:373, PIP:365 |
| Per le interazioni (sedersi, raccogliere) usare un montage con root motion verso un punto sull'oggetto; sostituire l'attesa convertita con quella del campione nello stato Idle | Una posizione fissa nel livello compenetra la sedia | P 3, P 6, AUD:172, PIP:366, PIP:377 |
| Nell'azione disattivare le collisioni della capsula, far girare la camera davanti senza collisioni e fare il passo di uscita con la capsula | Sono le correzioni già trovate sulla seduta | P 3, PIP:394, PIP:397 |
| Costruire la catena della seduta con Seduto che parta dove Siede lo lascia, Alza = Siede al contrario | Le clip mettono la sedia in punti diversi (50-70 cm) | P 3, PIP:339, PIP:353 |
| Per catturare una posa in un tempo dato usare il PIE con play rate 0 e `set_position`; per guidare il personaggio dare la spinta a ogni frame e leggere `get_anim_instance()` al momento | Nell'editor la posa non si valuta; tra le spinte il personaggio frena | P 3, PIP:350, PIP:352 |
| Fare il foglio strobo (figura a bastoncini ogni 5 fotogrammi con traccia dei piedi) per vedere lo scivolamento | Piede piantato = grappolo, piede che pattina = striscia | P 3, PIP:376 |
| Per un clip da una fonte con riposo diverso allineare l'altezza del bacino nelle due pose prima di usarlo | Il bacino finiva 80 cm sotto il pavimento | P 3, PIP:348 |
| Su un corpo di pezzi rigidi spegnere le clavicole nel retarget (`FK Chains`, `EnableFK=False` per `LeftClavicle` e `RightClavicle`) | Nell'uomo la spalla scorre sul torace; nel robot il braccio usciva dalla flangia di 9,8 cm nel salto, ora 0 | ProvaRobot 2026-12-20, `robot_unreal.py` `corpo_rigido()` |
| Dopo il retargeter automatico rimettere i piedi in piano nella posa di retarget e confrontare la suola con quella del manichino nella stessa clip | L'allineamento raddrizza coscia e polpaccio e il piede ne eredita l'angolo: 3 gradi di troppo da fermo, ora uguale | ProvaRobot 2026-12-20, `misura_retarget.py` |
| Nel blend space togliere `snap_to_grid` dall'asse della velocita' prima di scrivere i campioni | La griglia spostava la camminata da 141 a 126 cm/s in silenzio | ProvaRobot 2026-12-20 |
| Arrotondare **in su** il massimo dell'asse della velocita' e chiedere al blend space i pesi (`get_sample_weights_at_position`) alle velocita' di camminata e corsa | Con il massimo a 272,8 il valore salvato era 272,799988: il campione della corsa cadeva fuori e veniva scartato in silenzio. Il robot andava a velocita' di corsa con la clip della camminata, e il collaudo era passato | ProvaRobot 2026-12-20, `_tools/forme_dure/unreal_personaggio.py` `controllo_miscela()` |
| Non chiamare il materiale dentro l'FBX come quello di Unreal (`M_<nome>`): lo slot si chiama `Corpo` | L'import crea da se' un'istanza con il nome dello slot e blocca la creazione del nostro materiale | ProvaRobot 2026-12-20 |
| Allargare l'ingombro della mesh (`positive/negative_bounds_extension`) a un cubo grande quanto il lato più lungo, per chi si piega o si alza | Fuori dall'ingombro il motore non aggiorna le ombre: il serpente lasciava pezzi d'ombra sulla sabbia | Damn Cactus, 2026-12-27, `importa_animali.py` `ingombro()` |
| Calcolare le curve del percorso con gli stessi conti del gioco (`percorsi.py`) | A occhio il giro non si chiude e l'animale esce di scena | Damn Cactus, 2026-12-27 |
| Provare un'interazione con il personaggio che cammina e il tasto vero, anche da lontano e a metà gesto | Far partire la clip da codice non prova né l'invito né la distanza | Damn Cactus, 2026-12-27, `prova_compra.sh` |
| Cercare una cattura per il corpo e fare a mano solo il gesto che manca | Nessuna raccolta di casa ha un venditore o una mano in tasca; peso e respiro dell'attore bastano a rendere credibile anche la mano fatta da noi | Damn Cactus, venditore, 2026-12-27, `anima_venditore.py` |

## Non fare
| Non fare | Motivo | Origine |
|---|---|---|
| Animare un corpo con seni tutti alla stessa frequenza, o un ciclo da un passo solo ripetuto | Misure verdi e movimento «ingessato» (utente): i piedi non scivolavano, ma niente aveva peso | Damn Cactus, 2026-12-27; metodo in scheda 06, passo 12 |
| Confrontare le ossa di un FBX di sola animazione partendo dalla sua posa di riposo | Un FBX con sole ossa non la porta: scarti assurdi. Si confrontano le posizioni assolute | Damn Cactus, picchio, 2026-12-26 |
| Leggere le pose e riscriverle con `set_bone_track_keys`, o scrivere le traslazioni dello scheletro di riferimento | Le ossa si accorciano a ogni passaggio (da 56 a 45 cm bacino-testa) | P 3, PIP:354 |
| Usare `resize_number_of_frames` per tagliare o invertire una clip | Accorcia solo dalla fine e le chiavi non scorrono | P 3, PIP:349 |
| Assegnare l'ABP del template al corpo MetaHuman senza retarget | Il corpo non usa lo scheletro di Manny | P 1, PIP:208 |
| Misurare lo spostamento del root per il blend space | Dava 44,5 e 129; il piede in appoggio 43 e 147 | P 3, PIP:340 |
| Approvare animazioni su fogli di fotogrammi senza provarle in gioco con il personaggio vero e il suo ABP | Fogli approvati, clip bocciate in gioco | P 3, AUD:170, AUD:171 |
| Considerare finali le animazioni del manichino convertite | Sono un passo intermedio adattato alle proporzioni | P 1, P 2, PIP:199, PIP:271 |
| Usare il PIE guidato da Python con l'editor in secondo piano per misurare | Scende a pochi fps e i componenti risultano vuoti | P 3, PIP:358 |
| Dare per risolto un problema di rig dopo un riavvio dell'editor | I file erano già aggiornati; la causa era l'IK dei piedi | P tripo, PIP:294 |
| Lasciare la velocità della capsula fissa e la clip che non cammina dritta | Resta uno scivolamento laterale | P 3, PIP:357 |
| Usare Speed Planting aspettandosi un effetto su clip senza la curva di velocità del piede | Le clip del Sample hanno `contact_l/r`, non la curva: non fa niente | P 3, PIP:374 |
