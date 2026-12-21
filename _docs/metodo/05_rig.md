# 05 — Rig

Si legge quando l'utente ha dato l'ok su modello e texture e il personaggio va armato. Sigle: [P n] provato nella prova n, [P tripo] prove Tripo Pro, [L] letto e mai provato, [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi, [I] ipotesi.

## Ingressi richiesti
- **Ok esplicito dell'utente su modello e texture** (regola 16). Un modello bocciato non deve avere già un rig: il rig viene dopo lo stop, non prima.
- Modello pulito, con i gusci aperti già dotati di spessore (scheda 03, passo 7) e le parti nominate.
- Corpo base con gli stessi ingombri del personaggio vestito (scheda 03, sezione G), per i personaggi da generatore.
- UV e texture a posto (scheda 04).

## Passi
1. **Si parte da un rig che esiste** (regola 23, riscritta il 2026-12-17). Prima scelta: lo scheletro del manichino di Unreal, o il rig di un personaggio di libreria, adattato alle proporzioni della nostra mesh; le sue animazioni sono la base. Rig da capo solo se nessuna base regge il personaggio (non umanoide), e lo si dice prima. I pesi sulla nostra mesh restano lavoro nostro: i passi qui sotto servono a quello. Quando si costruisce uno scheletro ridotto: ossa con i nomi del manichino, così il retargeter si genera da solo, e articolazioni misurate sulla mesh. Giunti dentro la mesh, scala applicata prima del legame, al massimo 4 ossa per vertice, poi normalizzare. [P 2, P tripo]
2. **Il rig automatico di Tripo non si usa.** I pesi non sono modificabili. [L] UniRig, Puppeteer e l'auto rig di Meshy servono al più come confronto.
3. **Pezzi duri: pesi rigidi.** Ogni pezzo segue un osso solo al 100%, scritto dal nome del pezzo. Nessun vertice conteso, niente skinning da correggere. Parallelo VFX: rig a constraint in Maya. [P 2] Provato anche sul robot da script (2026-12-20): 82 pezzi, perni al centro degli snodi modellati, pose controllate contando i pezzi di ossa diverse che si toccano (`_tools/forme_dure/rig_rigido.py`, scheda 13). In Unreal clavicole ferme e piedi in piano: lezioni `unreal_animazione`.
4. **Organici: pesi per zona e a regole**, mai i pesi automatici di Blender su un guscio unico. [P tripo]
   - Busto, colletto e cappotto a 0 su tutte le ossa delle braccia; ogni mano al 100% sul suo osso; testa al 100% su `head`; cintura e tasche al 100% sul bacino. [L]
   - La falda lunga sotto i fianchi ha due ossa sue, davanti e dietro, figlie del bacino. [P 2]
   - Testa, occhiali e berretto rigidi; pantaloni e barba con pesi morbidi. [P tripo]
   - Cappotto con pesi a diffusione di calore (ARMATURE_AUTO su una copia della sola parte cappotto, riportati per posizione). [P tripo]
   - Un confine netto tra due zone (manica e busto, orlo e gambe) diventa una punta in posa: le zone si mescolano con un fattore morbido e i pesi si levigano con i vicini (10 passate di media). Si liscia solo attorno a spalla, gomito e ginocchio, dentro lo stesso pezzo; mai tra due pezzi diversi. [P tripo]
5. **Accessori rigidi con i pesi della stoffa sotto.** Ogni bottone prende la media dei pesi della stoffa sotto il suo centro; altrimenti entra nel cappotto nel salto. [P tripo]
6. **Gusci con spessore.** Il guscio interno di 8 mm (scheda 03, passo 7) segue lo stesso rig; da sotto, in gioco, non devono restare fili. [P tripo]
7. **Stivali e fondo dei pantaloni.** Lo stivale di gomma è rigido, tutto sul piede, senza osso della punta. Gambale e fondo dei pantaloni vanno sul polpaccio: con lo stivale tutto sul piede la bocca si sposta di circa 10 cm e taglia i pantaloni. [P tripo]
8. **Sei pose di prova a numeri:** braccio giù, gomito, gamba alzata, ginocchio, testa girata, busto piegato. Angoli indicativi dalle fonti: braccia su 90°, braccia avanti 60°, un passo per gamba, testa girata 60°; per le altre pose gli angoli sono da definire. Per ogni posa: lo spigolo più stirato rispetto al riposo e i 10 vertici peggiori con il loro osso. Massimo tre giri, poi si mostra. [L]
   Le pose inventate a mano non bastano: la prova vera è la camminata dell'ABP del gioco (scheda 06). [P tripo]
9. **Export FBX con rig.** `Apply Transform` spento, `Add Leaf Bones` spento, scala 1; reimportare in una scena vuota e stampare ossa, triangoli, altezza. [L]
10. **Animazioni dalla libreria.** Le clip del manichino e dei progetti di esempio di Epic, usate direttamente o convertite, sono la base normale (regole 18 e 23), non un passo provvisorio. Decide il collaudo in gioco: se piedi, salto e camminata reggono sulle proporzioni del personaggio, bastano. Clip proprie solo dove il collaudo boccia.
    - Foot IK del manichino, blendspace e velocità: scheda 06.

### Dallo studio di Stefan (decisioni del 2026-12-16)
Pratiche per i pesi e le ossa in più, valide su qualunque scheletro di partenza.

11. **Accessori rigidi su un osso solo.** Elmo, spallacci, armi, borse, piastre d'armatura: il pezzo segue un osso al 100% (come i pezzi duri del passo 3), senza pesi morbidi. Vale per gli accessori che non poggiano su una stoffa che si piega; quelli cuciti sulla stoffa (bottoni, fibbie) seguono il passo 5. Personaggi minori e unità: poche ossa, solo quelle che servono. Motivo: niente skinning da correggere, meno ossa per personaggio. [L Stefan]
12. **Pesi dei capi con Data Transfer.** Il corpo base (scheda 03, sezione G) si pesa per primo; i capi copiano i pesi dal corpo con il modificatore Data Transfer di Blender (Vertex Data, gruppi di vertici, *Nearest Face Interpolated*), applicato, poi normalizzati a 4 ossa. Si correggono a mano solo le zone critiche: ascelle, inguine, gomiti, ginocchia, falde lunghe (passo 4). Decisione dell'utente del 2026-12-16. Motivo: il capo si muove come il corpo che riempie, e il lavoro a mano scende alle zone critiche. **In prova:** script e collaudo in gioco nel prompt 3 di `_docs/ricerca/stefan/PROMPT_DOPO_AUDIT.md`; se il collaudo passa, prende il posto delle regole per zona del passo 4 per i capi. Il corpo base della sezione G di 03 oggi prende i pesi nella direzione opposta (dal capo): la prova decide quale direzione resta. [L Stefan]
13. **Ossa extra scritte dall'agente.** Orecchie, coda, falde, sciarpe, catene: le ossa si aggiungono da script (catena, nomi, genitore, orientamento lungo il pezzo) e si pesano con le stesse regole. Servono anche alla fisica (scheda 06, passo 11). [L Stefan]
14. **MetaHuman auto solve (UE 5.8+) per gli umani realistici — in prova** (decisione dell'utente del 2026-12-16; prova nel prompt 3). Da una mesh realistica dà corpo e testa con rig facciale Epic; si ricuoce il colore sulle UV del MetaHuman e i capi si pesano con il Data Transfer. Lo scheletro è di Epic: con la regola 23 riscritta è una base ammessa. Non vale per i personaggi stilizzati.

## Cancello d'uscita
| Controllo | Strumento |
|---|---|
| Nomi delle ossa uguali a quelli del manichino | da costruire (audit, proposta 19: `cancello.ps1`) |
| Pesi: massimo 4 ossa, normalizzati, nessun vertice senza peso, nessuna regola di zona violata | da costruire (audit, proposta 19) |
| Sei pose a numeri | da costruire (audit, proposta 19) |
| Reimport dell'FBX in scena vuota: ossa, triangoli, altezza | nessuno script; da costruire (audit, proposta 19) |
| Prova con facce posteriori nascoste in Blender, poi in gioco | `_tools/gioca-finestra.ps1` per la prova in gioco; il giro in Blender è a mano |

## Stop per l'utente
Nessuno nel rig (proposta 19). Lo stop dell'utente su modello e texture sta prima (schede 03 e 04); il successivo è il collaudo in gioco di un personaggio con salto, camminata e camera bassa. Mai "a posto" da un fotogramma fermo.

## Strumenti
- Blender (armatura, pesi, FBX, modificatore Data Transfer per i capi); nomi ossa del manichino di Unreal.
- AccuRig e Mixamo: basi possibili (regola 23), mai provate da noi; licenza da controllare prima di usarle in un gioco.
- `_tools/gioca-finestra.ps1`, `_tools/prova-gioco.ps1` per la prova in gioco.
- `_tools/unreal_importa_fbx.py` (rifiuta un asset non segnato "approvato": audit, proposta 19).

## Lezioni collegate
- `_docs/lezioni/blender_script.md`
- `_docs/lezioni/generatori.md`
