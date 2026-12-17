# Strumenti di collaudo in Unreal

Tre file, due lavori. Le schede che li usano: `_docs/metodo/08_scena_resa.md` (scena) e `07_interazione.md` (azioni).
Parallelo VFX: sono i controlli di QC che in produzione si fanno a occhio sul playblast (oggetti che galleggiano, un piede che scivola, un corpo che entra nella sedia), trasformati in misure con un esito scritto.

## 1. Controllo di scena (`scena_controllo.py`)
Dopo ogni posa di oggetti, con il livello aperto nell'editor e il gioco fermo.

1. Configurazione del livello in `<gioco>/07_progetti/unreal/collaudo/scena_<livello>.json` (modello: `esempi/scena_esempio.json`). Le etichette accettano `*`.
2. Nell'editor, via MCP:
   `exec(open(r"D:/ai/GIOCHI/_tools/collaudo/scena_controllo.py", encoding="utf-8").read())`
   `await controlla(r"<config>")`
3. Fuori da Unreal: `python _tools/collaudo/scena_controllo.py pianta <gioco>/08_test/cancelli/scena_<livello>/esito.json`

Cosa dice la tabella, per oggetto:

| Stato | Vuol dire |
|---|---|
| appoggiato | sotto i suoi punti più bassi c'è un sostegno entro 0,5 cm, e quel sostegno è retto a sua volta |
| a contatto | non ha niente sotto, ma tocca un oggetto retto |
| appeso | tocca la struttura (muro, soffitto) entro 1,5 cm |
| su un sospeso | sta bene sopra un oggetto che è sospeso: si corregge l'altro |
| SOSPESO | niente lo regge; la colonna dice quanto manca al sostegno più vicino |
| AFFONDA | è più di 1 cm sotto il piano che lo regge |

Limiti dichiarati: si guardano solo gli attori con una mesh statica visibile (niente skeletal mesh, niente attori nascosti in gioco, che sono elencati in `saltati_nascosti_in_gioco`); la profondità di una compenetrazione è stimata su 3000 punti di superficie per coppia; `prova()` aggiunge e toglie sette cubi nel livello aperto e lo lascia segnato come modificato: non si salva, si ricarica.

## 2. Collaudo di un'azione (`registro_collaudo.py` + `collaudo_azione.py`)
Prima, una volta per progetto e per personaggio (editor aperto, **finestra di gioco chiusa**):

1. `exec(open(r"D:/ai/GIOCHI/_tools/collaudo/registro_collaudo.py", encoding="utf-8").read())`
2. `await costruisci()` crea `/Game/Collaudo/BPC_RegistroCollaudo`.
3. `aggancia("/Game/.../BP_Personaggio")` aggiunge il componente al personaggio. Senza `-CollaudoAzione` sulla riga di comando il componente non fa niente.

Per ogni azione:

1. Scheda dell'azione (`07_progetti/unreal/azioni/<azione>.json`) e configurazione della prova in `07_progetti/unreal/collaudo/azione_<nome>.json` (modello: `esempi/azione_esempio.json`).
2. Con il livello di prova aperto nell'editor: `prepara(r"<config>")`. Scrive `azione_<nome>_piano.json`: punto di aggancio in coordinate mondo, punti di prova liberi (quattro direzioni dentro il raggio, bordo dentro, bordo fuori, distanza doppia), due camere fisse.
3. Da PowerShell, annunciando la prova: `python _tools/collaudo/collaudo_azione.py <config>`. Dura circa quattro minuti. Non si lancia nient'altro mentre gira: anche una finestra che prende il primo piano invalida la prova.
4. Esito in `<gioco>/08_test/cancelli/azione_<nome>/`: `esito.md` (la tabella), `esito.json` (tutte le misure), `lato.png`, `bassa.png`, il log.

Come lavora: il gioco parte a 60 fotogrammi al secondo fissi; nel gioco il tasto F porta il personaggio al punto di prova successivo e Invio cambia vista (camera del gioco, camera di lato, camera bassa). Lo script preme i tasti con `gioca-finestra.ps1`, un blocco per punto di prova, poi legge le righe `COLLAUDO` del log.

Limiti dichiarati:
- La penetrazione si misura con raggi lungo l'asse degli arti contro la mesh dell'oggetto: un arto segnato è dentro di almeno il suo raggio (4-8 cm). Una penetrazione più piccola, di sola superficie, non si vede: per quella restano le due foto. Serve che l'oggetto abbia le collisioni accese, altrimenti il criterio è "non misurabile" e non passa.
- Il busto non è misurato (solo braccia e gambe): uno schienale che entra nella schiena si vede solo nelle foto.
- Se un programma manda input di sistema a intervalli fissi, il primo giro viene invalidato e lo script lo rifà da capo aspettando quell'input prima di ogni blocco: la prova dura fino a dieci minuti invece di quattro.
- "In azione" è dedotto da movimento spento, collisioni spente o montage in corso: un'azione fatta in altro modo va dichiarata con un criterio suo.
- I tasti F e Invio non devono essere usati dal gioco nel livello di prova.
- Se la prova è disturbata lo script si ferma con codice 2 e non scrive esito: un'azione a interruttore ripetuta da metà darebbe misure false.
