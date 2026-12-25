# 08 — Scena e resa

Si legge quando si costruisce o si rifinisce un ambiente, un livello o la luce di una scena in Unreal.

Sigle: [P n] provato nella prova n; [L] letto e mai provato; [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi; [I] ipotesi.

## Ingressi richiesti
- Concept dell'ambiente approvato (regola 4).
- Elenco degli asset con fonte e licenza; per ognuno il campo "base cercata" (regola 18, `_docs/FAB-PUNTI-DI-PARTENZA.md`).
- Livello di controllo dell'ambiente: "principale" (giri di regia fissi) o "contorno" (nessun giro). I giri non servono per prop singoli né per livelli di prova del gameplay.
- Modelli degli asset su misura già approvati (regola 16): niente import in Unreal prima.

## Passi
**1. Brief del luogo.** [L Teddy] [P 9 per i numeri smentiti]
- Descrive il luogo fisico: chi ci vive, come sono fatti e come invecchiano i materiali, cosa c'è, ora e stagione.
- Include i riferimenti reali cercati prima (foto vere del tipo di luogo, scritte come note prima del primo oggetto, in `00_design/riferimenti/` con una riga su cosa si prende da ciascuna) e le inquadrature di prova: frasi controllabili su un'immagine.
- Niente numeri di luce, niente tecnica. I numeri scritti nel brief sono stati smentiti dai giri. [P 9]
- Il vocabolario di resa non va nel brief.

**2. Una stanza subito percorribile.** [L] Prima grigio, luce chiave e camera in prima persona. Si consegna appena ci si cammina.

**2b. Pianta, blocco, finale** (dal 2026-12-16, tabella "Da Unity a Unreal" dello studio di Stefan; decisione dell'utente di portarla tutta). [L Stefan]
1. **Pianta 2D approvata** dall'utente: stanze, percorsi, punti di gioco, quote principali. Senza pianta approvata non si blocca.
2. **Hub grigio dei movimenti** (solo per un gioco nuovo): una mappa grigia con salti, gradini, passaggi stretti e coperture alle misure del personaggio, per provare i movimenti prima di ogni livello. Le misure che ne escono (altezza di salto, larghezza minima di passaggio) diventano le quote del gray box.
3. **Gray box del livello:** blocco in grigio con BSP o Modeling Tools dell'editor, alle misure della pianta e dell'hub. È lo stop "presto" di questa scheda.
4. **Immagine finale dallo screenshot del gray box:** si cattura il gray box dalla camera di gioco e lo si dà a Nano Banana con il concept e la bibbia dello stile; l'immagine generata tiene volumi e inquadratura del blocco e diventa il riferimento della resa di quella zona. È la regola 4 applicata al livello: prima l'immagine approvata, poi il 3D finale. Si salva in `01_concept/` con le iterazioni numerate.
5. **Finale:** asset e luce sostituiscono il grigio seguendo quell'immagine (passi 3-6).

**3. Asset.** Prima Fab e Megascans gratuiti, poi le librerie CC0 di Blender (`_docs/FAB-PUNTI-DI-PARTENZA.md`), poi Blueprint Bin e Texel Atlas, poi ricerca online (regola 18). [P 9]
- **Kit di pezzi dal concept** (dal 2026-12-16): dal concept approvato si ricava l'elenco dei pezzi ripetibili (muro dritto, angolo, muro con vano, pavimento, scala, infissi, trim) con la misura della griglia; si fanno o si cercano i pezzi del kit, poi si assembla con la scala nota. Il kit va nell'elenco degli asset con fonte e licenza come tutto il resto. [L Stefan]
- **Una scena da una sola immagine** (Rodin WorldGen e simili): solo per il blocco, mai come geometria finale. [L Stefan]
- Lista da approvare prima di scaricare. Insieme, la scheda visiva: una pagina con anteprima, nome, gruppo, licenza e link di tutti gli asset scelti, salvata in `00_design/` del gioco e mostrata all'utente. Si aggiorna con le catture vere dal motore quando gli asset sono posati.
- Un asset già finito: si chiede se usarlo com'è e quali modifiche, prima di adattarlo al concept.
- Elenco fonti e licenze, file per file, compilato mentre si scarica. I crediti obbligatori (CC-BY) vanno nella schermata di fine.
- Contenuti con etichetta "no AI": mai a generatori esterni.

**3b. Oggetti sparsi con PCG** (dal 2026-12-25, decisione dell'utente). [L, istruzioni di Epic nella 5.9]
- Parallelo VFX: è uno scatter guidato da regole (densità, pendenza, distanza, zone escluse), che si rigenera cambiando un valore.
- Si usa per ciò che si ripete secondo una regola: sassi, ciuffi, detriti, vegetazione. I pezzi unici e quelli legati al gioco si posano uno per uno.
- Prima di costruire il grafo si leggono le istruzioni `Skill_PCGGraphGeneration` (`_docs/STRUMENTI.md`, "Istruzioni di Epic per gli agenti"). Si parte dai grafi di esempio e dai nodi già pronti, non dai nodi di base.
- Percorso del giocatore, punti di gioco e oggetti posati a mano sono zone escluse, scritte prima.
- Il risultato non si ritocca a mano: alla rigenerazione torna com'era. Si cambia il grafo o si aggiunge una zona esclusa.
- Se il grafo non si riesce a fare, ci si ferma e lo si dice. Niente mesh posate a mano al suo posto.
- Da provare: un primo grafo in `_sandbox`, e se `scena_controllo.py` (cancello sotto) legge anche gli oggetti generati.

**4. Imperfezioni misurate** (regola 19). [P 9]
- Muri, spigoli, soffitti e legni con fuori piombo e ondulazioni di 1-2 cm, rotazioni di frazioni di grado, spigoli smussati e irregolari. Valori usati: fuori piombo 1,2 cm, grana 3 mm, rotazione 0,6 gradi, con seme fisso.
- Il vano si fa sulle misure dell'asset che lo riempie (porta, finestra). Mai deformare l'asset per farlo entrare. [P 9]
- Dopo la geometria: controllo che non restino cunei o facce dentro il vano. Dopo una griglia di tagli si tolgono le facce con il centro dentro il vano. [P 9]
- Modulo comune: `_tools/geometria/imperfezioni.py` (Blender). `superficie()` applica fuori piombo e grana, `pezzi()` le piccole rotazioni, `apri_vano()` apre il vano leggendo l'ingombro dell'asset e controlla che l'asset ci entri, `controlla()` segnala la geometria rimasta "perfetta". I valori della prova di resa sono in `VALORI`. La griglia di tagli segue gli assi del muro, non quelli del mondo: su un muro ruotato i tagli lungo il mondo lasciano triangoli e la quota di quad scende sotto il 95%. [P, 2026-12-16]

**5. Ordine della luce.** [P 9] Prima la chiave e il bilanciamento del bianco confrontati con il concept. Poi riempimento, accenti, per ultimi atmosfera e post. Si parte da valori bassi.
- Il rapporto di colore tra le luci conta più della tinta dei materiali. [P 9]
- La resa pesa in quest'ordine: chiave motivata con rimbalzo, superfici vissute, densità di arredo, camera. [L]
- Lumen si assesta in qualche fotogramma: la prima cattura dopo un cambio di luce si scarta.

**6. Giri di regia** (solo ambienti principali). [P 9]
- Tre camere fisse (larga, media, stretta), sempre le stesse, esposizione manuale bloccata. Si guarda dalla larga alla stretta: dove sembra un videogioco, si lavora.
- **Giro zero**: misura comparata di saturazione e luminanza medie di tre o quattro riquadri (muro, pavimento, zona di luce) sul concept e sulla cattura, prima di toccare la luce.
- Ogni giro: cattura, confronto con il concept, elenco dei tre difetti peggiori, **una sola modifica**. Si dice cosa resta fermo e cosa guardare.
- Revisioni e registro dei giri usano i termini di `_docs/VOCABOLARIO-RESA.md` scelti per il passaggio. Mai "più realistico".
- Scatto di scarto dopo ogni cambio di luce.
- **Ritorno indietro** se un giro peggiora l'immagine. [L]
- Da cinque a dieci giri prima di mostrare. Registro dei giri in `08_test/screenshot/resa/REGISTRO_GIRI.md` con immagini prima e dopo.
- A ogni giro anche quattro viste dal centro e un giro a piedi su punti fissi, con la misura di quanto il personaggio viene spinto. Una vista sola nasconde i buchi. [P 9]
- Se un fotogramma sembra finto, prima si prova la camera (arretrare di mezzo passo), poi i materiali. [L Teddy]

**7. Dopo ogni posa di oggetti** si esegue il controllo di appoggio e compenetrazione (cancello sotto), anche se la posa l'ha fatta un subagente.

**8. Costo.** Obiettivo scritto nel brief: 60 FPS a 1440p su RTX 4080, cioè 16,7 ms per fotogramma. [P 9] Si misura GPU in ms prima e dopo i giri. Il dettaglio per passaggio (`stat gpu`) non è mai uscito a schermo: da rifare quando serve scendere sotto. [P 9]
- Lumen e Nanite si accendono secondo il budget del brief, non per default. Il tempo di fotogramma finale si misura sulla build pacchettizzata (scheda 12), non solo nel PIE.

**9. Materiali: il PBR si fa in Unreal** (decisione dell'utente del 2026-12-16). Non si usa Substance Painter. Roughness, metallic, normali e variazioni si costruiscono nei materiali di Unreal con impostazioni curate (istanze di un materiale madre per famiglia: legno, metallo, pietra, stoffa), sopra le texture nostre (scheda 04) o sopra texture e materiali di Fab e Megascans (regola 18). Superfici grandi con texture ripetibili in scala metrica; oggetti piccoli di scena su un atlas comune (scheda 04, passo 5). Motivo: Substance è a pagamento e lavora fuori dal motore; in Unreal il materiale si regola sulla luce vera della scena, durante i giri di regia.

**10. Terreno e look** (tabella "Da Unity a Unreal"). [L Stefan]
- **Terreno:** Landscape scolpito e dipinto con strati di materiale (Landscape Layer Blend); nessun limite pratico di 8 strati come in Unity, ma ogni strato in più costa: gli strati si contano nel budget del brief.
- **Look stilizzato:** si ottiene con un post process (materiale di post process e impostazioni del volume), scritto nella bibbia dello stile e regolato nei giri di regia con il vocabolario di resa; non con shader diversi per oggetto.

## Cancello d'uscita
Esito scritto in `08_test/cancelli/`; il passaggio è chiuso solo con esito verde.

| Controllo | Soglia | Strumento |
|---|---|---|
| Appoggio | sostegno a più di 0,5 cm dai punti più bassi: l'oggetto è sospeso. Un oggetto a muro (quadro, mappa) può stare fino a 1,5 cm dalla parete. Chi sta sopra un sospeso è segnato a parte: il difetto è dell'altro | `_tools/collaudo/scena_controllo.py` |
| Compenetrazione | la superficie di un oggetto entra in un altro per più di 1 cm, o l'oggetto affonda più di 1 cm nel piano che lo regge; lista degli incastri voluti nel file di configurazione (`incastri`, con il motivo) | `_tools/collaudo/scena_controllo.py` |
| Passaggi liberi | la capsula del personaggio sta ferma sui punti del giro e percorre i tratti tra un punto e l'altro senza toccare; con 10 cm di margine in più il passaggio è "stretto" | `_tools/collaudo/scena_controllo.py` |
| Vani | ogni vano misurato a raggi contro l'ingombro dell'asset che lo riempie: "stretto" se l'asset è più grande, "largo" oltre 3 cm di gioco per lato | `_tools/collaudo/scena_controllo.py` |
| Imperfezioni | geometria "perfetta" segnalata: più di metà dell'area in zone che stanno su un piano entro 1 mm. Avviso a parte se più del 60% degli spigoli vivi è dritto entro 1 mm | `_tools/geometria/imperfezioni.py` (`controlla`, o `blender -b <file> --python ... -- --controlla <prefisso>`) |
| Misura comparata | saturazione e luminanza dei riquadri contro il concept | da costruire (audit, proposta 12); esiste solo nella sandbox del Faro, da portare in `_tools` |
| Tempo di fotogramma | sotto l'obiettivo del brief | da costruire (audit, proposta 19) |
| Esito unico | un comando per passaggio | da costruire (audit, proposta 19) |

Le soglie sono [I] e nascono come avvisi; diventano blocchi dopo il primo asset vero.
**Controllo di scena** (dal 2026-12-16). Dopo ogni posa, con il livello aperto nell'editor e il gioco fermo, via MCP:
`exec(open(r".../_tools/collaudo/scena_controllo.py", encoding="utf-8").read())` e poi `await controlla(r"<gioco>/07_progetti/unreal/collaudo/scena_<livello>.json")`. Scrive in `08_test/cancelli/scena_<livello>/` la tabella (`esito.json`) e la cattura dall'alto; `python _tools/collaudo/scena_controllo.py pianta <esito.json>` stampa la tabella e disegna la vista dall'alto con gli oggetti segnati. Nell'editor restano selezionati gli oggetti segnalati, con la camera dall'alto e il soffitto nascosto (`mostra_soffitto()` lo rimette).
- Il file di configurazione dice quali attori sono struttura (muri, pavimento), i punti del giro a piedi, i vani con il loro asset, gli incastri voluti.
- Appoggio e compenetrazione si misurano sulla **geometria visibile**, non sulle collisioni: gli oggetti piccoli spesso non ne hanno e quelle dei mobili sono grossolane. I passaggi usano invece le collisioni vere del personaggio. [P, Faro 2026-12-16]
- Un oggetto posato alla quota del riquadro d'ingombro del mobile resta sospeso di mezzo centimetro o più se il piano del mobile non è piatto: la quota di posa si prende con un raggio sulla superficie vera. [P, Faro 2026-12-16: sei oggetti sul tavolo tra 0,55 e 0,90 cm]
- Tutte le soglie sono ancora avvisi. Gli attori nascosti in gioco non si controllano e sono elencati nell'esito.

## Stop per l'utente
Ambiente principale: ok sul concept; poi due controlli. [audit, proposta 17]
- **Presto**: blocco delle forme e inquadratura, in grigio, senza materiali; insieme, l'immagine finale generata dallo screenshot del gray box (passo 2b). La pianta 2D si approva prima, con il concept.
- **Tardi**: primi piani in gioco, prima della consegna.
- Tra i due non arrivano domande. Le note dell'utente a metà lavoro sono note da regista, senza tecnica; il resto della scena non si tocca.

Ambiente di contorno: un controllo, alla fine.
Prima dell'import in Unreal vale l'ok su modelli e texture (regola 16).

## Strumenti
- `_docs/VOCABOLARIO-RESA.md`, `_docs/FAB-PUNTI-DI-PARTENZA.md` (Fab, Blueprint Bin, guida Unreal di Texel Atlas).
- `_tools/prova-gioco.ps1` e `_tools/gioca-finestra.ps1` per giro a piedi e catture (scheda 12).
- Script di camere e catture, luci, materiali e foglio dei giri: oggi nella sandbox del Faro (`07_progetti/unreal/resa/`), da portare in `_tools`.
- Regolare dal vivo con l'editor aperto (MCP) e riportare nello script solo i valori buoni. Costanti in testa allo script. [P 9]
- Controllo di orientamento al primo import: bounding box del muro con la porta, in Unreal e in Blender. [P 9]
- Ambienti pubblicati a pezzi (muri, pavimento, soffitto, infissi), mai a guscio unico. [P 9]

## Lezioni collegate
- `_docs/lezioni/unreal_editor.md`
- `_docs/lezioni/prove_in_gioco.md`
