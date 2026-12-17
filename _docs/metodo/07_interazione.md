# 07 — Interazione e gameplay

Si legge quando un oggetto o un personaggio deve fare un'azione su comando del giocatore (sedersi, aprire, raccogliere, accendere), o quando si costruisce il gameplay minimo di un livello. La locomozione sta nella scheda 06.

Sigle: [P n] provato nella prova n; [L] letto e mai provato; [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi; [I] ipotesi.

## Ingressi richiesti
Con i blocchi grigi (`00_prototipo.md`) un'azione si prova con il manichino e un blocco grigio, senza scheda e senza gli ingressi qui sotto. Questi valgono per l'azione di un personaggio nostro.
- Scheda azione scritta prima, una per azione: `07_progetti/unreal/azioni/<azione>.json`, dal modello `_template/00_design/scheda_azione.json`. Senza scheda non si costruisce niente.
- Il personaggio ha il suo ABP e la locomozione verde (scheda 06).
- L'oggetto è un asset finito, con collisioni e un punto di aggancio.
- Una base cercata prima (regola 18): Stack O Bot per lo schema del gameplay. [P 6]

## Passi
1. **Scheda azione.** Campi: oggetto, punto di aggancio, raggio e angolo di attivazione, clip, tasto, cosa succede a tasto ripetuto, uscita, interruzione.
2. **Aggancio sull'oggetto.** Il personaggio si porta su un punto dell'asset (un socket o un componente). Mai una posizione fissa del livello. [L, Motion Warping; non attivo nelle prove] Una posizione fissa fa partire da lontano e compenetrare. [P 3]
3. **Clip e collegamento** con `_tools/azione_sample/` (passi in `LEGGIMI.md`): copia, `prepara`, controlli interni, `collega`. [P 3]
4. **Durante l'azione:** [P 3]
   - capsula senza collisioni e senza movimento, altrimenti il motore la spinge fuori dall'oggetto;
   - braccio della camera senza controllo collisioni, girato davanti di tre quarti;
   - uscita: la capsula segue il passo della clip;
   - variabile dell'ABP modificabile sull'istanza.
5. **Salvataggi.** Dopo modifiche da script si salva con `save_asset(..., only_if_is_dirty=False)`. Si salvano anche gli asset installati da Fab. Si controlla il file su disco. Mai salvare con una finestra di gioco aperta. [P 6]
6. **Misure a raggi** per i vani: mai fidarsi della posizione di una mesh piazzata prima. [P 6]
7. **Prova** nel PIE, poi nella finestra di gioco con `_tools/prova-gioco.ps1`. Durante la prova l'utente non tocca mouse e tastiera. [P 6]

### Architettura del gameplay (tutto Blueprint, niente C++) [P 6]
Il C++ serve per prestazioni, sistemi molto grandi o funzioni non esposte. Qui non serve.

| Pezzo | Cosa fa |
|---|---|
| `BPI_Interagibile` (interfaccia) | `PuoInteragire`, `TestoInvito`, `Interagisci`; l'ultima restituisce evento e messaggio. Il controllo "si può fare?" sta separato dalla modifica |
| `BPC_Interazione` (componente del giocatore) | ogni 0,1 s cerca l'oggetto più vicino entro 170 cm dal centro dei bounds, mostra l'invito, con E chiama `Interagisci`; tiene l'inventario |
| `WBP_HUDProva` | obiettivo, invito, inventario, messaggio |
| `BP_GameModeProva` | elenco dei passi; ogni evento chiude il suo passo e quelli prima |
| Un Blueprint per oggetto | solo il proprio comportamento |

Si usa la distanza e non un volume trigger: vince l'oggetto più vicino.

### Dalle pratiche di Stefan in Unity (decisione del 2026-12-16)
L'utente ha deciso di portare in Unreal tutta la tabella "Da Unity a Unreal" dello studio (`_docs/ricerca/stefan/STUDIO_STEFAN.html`, sezione 5). Per questa scheda: [L Stefan]
- **Gameplay a primitive prima di ogni modello.** Il gameplay di un gioco nuovo si costruisce per giorni con cubi, capsule e il manichino, su una mappa di prova con Character Movement (o il campione di animazione di Epic), prima di modellare qualsiasi asset. Gli asset arrivano quando le regole del gioco reggono. Motivo: un modello fatto prima che il gameplay sia deciso si rifà. Parallelo VFX: l'animatic prima del layout.
- **Classi per tipo, non copie.** Ciò che in Unity è un prefab, qui è una classe Blueprint (un figlio per variante) più un **Data Asset** con i numeri (vita, velocità, danni, testi): si cambiano i valori senza toccare il grafico. Classi e Data Asset stanno nelle cartelle per entità di `_docs/CONVENZIONI.md` ("Cartella Content di Unreal"); le classi madri comuni in `Core/`.
- **Hub grigio dei movimenti** e gray box del livello: scheda 08, passo 2.
- Azioni nuove legate a un'azione Enhanced Input, non a un tasto grezzo (scheda 12, misura 6).

### Come aggiungere un oggetto interattivo [P 6]
1. Blueprint figlio di Actor con l'interfaccia `BPI_Interagibile`.
2. Componenti (mesh, luci) impostati sul modello del componente.
3. Le tre funzioni: quando si può usare; testo "E - ..."; cosa fa (restituisce `(evento messaggio)`, `"None"` se non fa avanzare nulla).
4. Se fa avanzare la prova: il suo evento nell'elenco di `Notifica` della GameMode e il testo in `AggiornaObiettivo`. Componente, HUD e tasto non si toccano.

## Cancello d'uscita
Soglie [I, da tarare]. Ogni riga risponde a un difetto visto in gioco.

| Difetto | Criterio | Come si misura |
|---|---|---|
| Personaggio che scivola | Piede in appoggio fermo: sotto 5 cm/s e sotto 2 cm per passo, in gioco con il suo ABP, a tre velocità più partenza, arresto e curva | posizione delle ossa dei piedi scritta nel log del gioco, analizzata da script |
| Azione che parte lontano dall'oggetto | Il tasto premuto fuori dal raggio non fa partire niente | tre prove: dentro, sul bordo, a distanza doppia |
| Seduta che compenetra la sedia | Prima della clip il personaggio è portato sul punto di aggancio; errore finale sotto 2 cm e 3°; nessuna penetrazione oltre 1 cm nella posa finale e in cinque fotogrammi | partenza da quattro direzioni; distanza tra le collisioni; due camere fisse, di lato e bassa |
| Personaggio che si sposta ripetendo il tasto | Dieci pressioni in due secondi, durante e dopo l'azione: la posizione non cambia oltre 1 cm e l'azione non riparte | posizione prima e dopo, dal log |
| Uscita (non visto, stessa famiglia) | Torna alla locomozione in una posizione valida; il tasto di movimento durante l'azione non lo incastra | prova di uscita e di interruzione |

Criteri del gameplay minimo [P 6]:

| Criterio | Esito atteso |
|---|---|
| Partenza | stato iniziale e obiettivo a schermo |
| Tasto lontano da tutto | non succede nulla |
| Azione non permessa (porta senza chiave) | messaggio, nessun cambio di stato |
| Azione già fatta (baule aperto) | non si ripete |
| Passi fuori ordine | il giro non si blocca |
| Fine | l'ultimo evento chiude la prova e compare il messaggio finale |
| Telecamera | contro un muro il corpo si nasconde sotto i 100 cm |

| Strumento | Stato |
|---|---|
| `_tools/collaudo/collaudo_azione.py` | attivo dal 2026-12-16, a livello avviso: apre il gioco, guida la finestra con le sequenze sopra (dieci blocchi, uno per punto di prova), legge il log, dà passa / non passa per criterio, più due foto dalle camere fisse. Uso in `_tools/collaudo/LEGGIMI.md`. Provato sulla seduta del Faro: bocciata su aggancio, tasto ripetuto e scivolamento |
| Componente di registrazione | `BPC_RegistroCollaudo`, costruito nel progetto da `_tools/collaudo/registro_collaudo.py` (`costruisci`, `aggancia`, `prepara`); dorme senza `-CollaudoAzione`. Nel progetto Unreal del template non c'è ancora: si costruisce nel gioco con lo script |
| Asset su disco più recenti dei sorgenti | da costruire (audit, proposta 19) |
| Penetrazione e appoggio degli oggetti posati | `_tools/collaudo/scena_controllo.py` (scheda `08_scena_resa.md`) |

Cosa misura lo strumento, e cosa no [P, Faro 2026-12-16]:
- **Raggio**: il raggio è quello dichiarato nella scheda dell'azione. Un raggio dichiarato troppo largo passa questo criterio; il difetto "parte da lontano" esce nel criterio di aggancio, come salto della capsula in un fotogramma (soglia 5 cm).
- **Scivolamento**: si misura solo dentro l'azione, a capsula ferma, quindi il teletrasporto dell'aggancio non vi entra due volte. La locomozione (scheda 06: tre velocità, partenza, arresto, curva) non è coperta.
- **Penetrazione**: raggi lungo l'asse di braccia e gambe contro la mesh dell'oggetto. Il busto non è misurato: uno schienale che entra nella schiena si vede solo nelle due foto.
- **Tasto ripetuto**: conta i montage ripartiti e lo scarto dalla posizione di un'azione normale.

## Stop per l'utente
- Un solo stop: l'ok sull'azione in gioco, sulla finestra di gioco o su una sequenza registrata lì. [audit, proposta 10]
- L'utente non è chiamato a giudicare fogli di fotogrammi.

## Strumenti
- `_tools/azione_sample/` (`copia_dal_sample.ps1`, `azione.py`, `dipendenze.py`, `LEGGIMI.md`): azione da un progetto d'esempio.
- `_tools/prova-gioco.ps1`, `_tools/gioca-finestra.ps1`: finestra di gioco e input.
- `gameplay_blueprint.py` (DSL dei Blueprint): per ora solo in sandbox; posizione comune da definire.

## Lezioni collegate
- `_docs/lezioni/unreal_animazione.md`
- `_docs/lezioni/prove_in_gioco.md`
