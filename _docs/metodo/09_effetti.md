# 09 — Effetti

Si legge quando si costruisce un effetto in Niagara o con materiali e luci animati (fuoco, pioggia, lampi, fumo, scintille).

Sigle: [P n] provato nella prova n; [L] letto e mai provato; [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi; [I] ipotesi.

## Ingressi richiesti
- Scena o livello dove l'effetto vive, con luce generale e camera già fissate: l'effetto non le tocca. [P 7]
- Base cercata in Fab e Blueprint Bin (regola 18); cosa è stato cercato e dove va scritto. [P 7]
- Tetto di costo scritto prima: ms per fotogramma e luci dinamiche ammesse. Valore: da definire.
- Contenuti Fab con etichetta "no AI": mai a generatori esterni.

## Passi
**1. Base.** Si cerca un emettitore o un esempio pronto e lo si adatta con le nostre scelte. [P 7]
- Se la base non regge, si scarta presto. Per effetti piccoli e vicini alla camera si prova subito una card con materiale, non particelle. [P 7]
- Parallelo VFX: la card sempre rivolta alla camera è uno sprite in comp. Un nodo Custom in HLSL è un'espressione scritta a mano: forma e colori sono matematica.

**2. Costruzione.** Editor aperto e gioco chiuso. [P 7]
- Uno script per effetto, con i valori che si regolano a occhio in testa.
- Tutto ciò che è legato a una finestra o a un oggetto si scrive nello spazio locale (vento incluso). Nello spazio del mondo la pioggia entra nella stanza. [P 7]
- Prima di spegnere un emettitore si legge la sua maschera di qualità: spento quello sbagliato, il sistema non parte. [P 7]
- Fiamma e luce tremano insieme: l'intensità della fiamma segue lo stesso rumore della luce. [P 7]
- Non tutto è esposto a Python: le istanze dinamiche dei materiali si creano nel Blueprint. [P 7]

**3. Controllo visivo.** Mai un fotogramma solo. [P 7]
- Sequenza di 4-6 fotogrammi, da tre camere fisse (larga, media, stretta), esposizione bloccata.
- Con la luce dei lampi o con particelle veloci un fotogramma non dice niente.
- Le particelle piccole spariscono: a pochi centimetri gli sprite sono sotto il pixel e l'antialiasing temporale li cancella. Si controlla alla distanza vera di gioco. [P 7]

**4. Costo.** [P 7]
- Millisecondi per fotogramma con l'effetto acceso e spento, un effetto alla volta, in PIE, FPS sbloccati, media su alcuni secondi.
- Differenze sotto 0,2 ms sono dentro il rumore della misura.
- Si contano anche le luci dinamiche aggiunte e le istruzioni di pixel dei materiali traslucidi.
- Il costo maggiore sono i traslucidi che si sovrappongono (overdraw), non le particelle.
- Numero di particelle e overdraw in percentuale: mai misurati. [P 7] Si fanno con `stat Niagara` e la vista Shader Complexity. Soglie: da definire.

**5. Confronto con il tetto.** Il costo misurato si scrive accanto al tetto scritto prima. Sopra il tetto non si consegna.

**5b. Effetti fatti dall'agente** (tabella "Da Unity a Unreal" dello studio di Stefan, decisione del 2026-12-16). In Unity Stefan fa costruire gli effetti all'agente; da noi è già così: l'agente scrive l'effetto in Niagara con uno script via MCP (passo 2), a editor aperto, e lo controlla con sequenza e costo (passi 3-4). Il giudizio resta sulla sequenza in gioco, mai sul solo script. Un server MCP per Niagara di terze parti non serve: il confronto del 2026-12-16 (`_docs/STRUMENTI.md`) ha trovato 57 strumenti Niagara già nell'MCP di Epic. Per cambiare la tinta di un effetto con curva colore c'è `VibeUE.NiagaraEmitterService.ShiftColorHue`, solo dove VibeUE è installato. [L Stefan]

**6. Lampi e suoni.** Un effetto che deve far partire un suono espone un evento (esempio: `Tuono` di un lampo). Aggancio in scheda 10. [P 7, P 8]

## Cancello d'uscita
| Controllo | Strumento |
|---|---|
| Sequenza di 4-6 fotogrammi da tre camere a esposizione bloccata | da costruire (audit, proposta 19): oggi uno script nella sandbox del Faro (`vfx_controllo.py`), da portare in `_tools` |
| Costo con effetto acceso e spento | da costruire (audit, proposta 19): oggi uno script nella sandbox del Faro (`vfx_costi.py`), da portare in `_tools` |
| Costo sotto il tetto scritto prima (valore da definire) | da costruire (audit, proposta 15, riga "Effetto") |
| Particelle e sovrapposizione delle trasparenze | mai misurati: da definire |
| Prova nella finestra di gioco, senza input esterno | `_tools/gioca-finestra.ps1` (scheda 12) |

## Stop per l'utente
- Effetto dentro un ambiente principale: si guarda nei primi piani in gioco (stop "tardi" della scheda 08).
- Effetto isolato o di contorno: un controllo, alla fine, sulla sequenza e sul costo.
- Se l'effetto cambia la resa della scena (luce che si accende), la scheda 08 vale per quella parte.

## Strumenti
- Niagara in Unreal, script Python via MCP a editor aperto.
- `_tools/prova-gioco.ps1`, `_tools/gioca-finestra.ps1` per la prova in finestra.
- Strumenti Niagara via MCP: i parametri hanno nomi propri (`variablesToAdd`, `materialOrFunction`); per gli input di un modulo serve `stackInputRef`. [P 7]
- Se resta una sessione PIE aperta, ogni script successivo fallisce con "NoneType": prima si controlla `is_in_play_in_editor()`. [P 9]
- Parallelo: lo spazio locale e del mondo del vento è come un campo di velocità in Houdini legato all'oggetto o alla scena.
- `_docs/VOCABOLARIO-RESA.md`, sezioni VFX e fisica, atmosfera, prestazioni.

## Lezioni collegate
- `_docs/lezioni/unreal_editor.md`
- `_docs/lezioni/prove_in_gioco.md`
