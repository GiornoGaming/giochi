# 02 — Tavola e fascicolo

Si legge dopo l'ok sul concept e prima di modellare o di generare un modello 3D. Sigle: [P n] provato nella prova n, [P tav] fascicolo di 18 immagini del guardiano, [P tripo] prove Tripo Pro, [L] letto e mai provato, [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi, [I] ipotesi.

## Ingressi richiesti
- Concept approvato (scheda 01).
- Livello dell'asset in `ASSET_LIST.md`: tavola per personaggi e prop eroe costruiti da zero, fascicolo solo per il livello "principale" (personaggi, creature). Un prop di contorno salta questa scheda: basta il concept (regola 17). Una base di libreria non passa di qui.
- Altezza reale dell'asset in metri.
- Ok sulla spesa delle immagini (regola 6).

## Passi
**Due immagini, due lavori** (regola 17):

| | Concept | Tavola modello |
|---|---|---|
| Serve a | Lookdev: luce, ombre, atmosfera, materiali | Modellare e texturizzare |
| Camera | Libera, in prospettiva | Ortografica: fronte, lato, retro, stessa scala, stessa quota di terra |
| Luce | Quella del gioco | Piatta, senza ombre portate |
| Contenuto | L'asset com'è nel gioco | Posa ad A, mani vuote e aperte, niente parti che ne coprono altre |
| Parallelo VFX | Concept art | Turnaround del reparto modeling |

1. **Generare la tavola dal concept approvato**, una vista per immagine se serve. Parti diverse in colori ben distinti: è ciò che permette di misurarle. [P 2]
2. **Il concept non si proietta mai** sul modello e non è mai il riferimento per le quote. Mai quote a occhio quando esiste una tavola.
3. **Tavola misurata per le forme dure (da script).**
   - `tavola.json` nella cartella di lavoro: file delle viste, altezza reale, classi di colore (una per pezzo o materiale).
   - `python _tools/modello_da_concept/misura_concept.py <cartella>` divide le viste in classi e scrive le misure. Si guarda `misure_classi.png`: se una classe è sbagliata si corregge l'intervallo di colore, non il modello. [P 2]
   - Le viste devono concordare in altezza (collo e altri punti entro il 6% dell'altezza) prima di modellare. Dove non concordano comanda la vista di fronte e si scrive in `parti.md` quale vista comanda. [P 2]
   - Per le forme dure la tavola può avere il lato senza braccio: serve a chi modella da script o a mano. Al generatore non si dà mai.
4. **Fascicolo ridotto** (personaggi e creature da generatore):

| Tavola | Immagini | Resta? | Perché |
|---|---|---|---|
| Quattro viste coerenti con le braccia, stile finale | 4 | sì | ingresso del generatore [P tripo] |
| Volume in argilla: tre quarti davanti, dietro, dall'alto | 3 | sì, solo per l'occhio | mostra da sola il modello; **mai come ingresso** al generatore [P tripo] |
| Corpo base con gli stessi ingombri, fronte e lato | 2 | sì | sotto i capi Tripo non crea niente |
| Testa, fronte e lato | 2 | sì | il viso esce generico |
| Lato senza braccio | 1 | tolta | al generatore dà un secondo viso sulla nuca [P tripo] |
| Capi separati, mano, stivale | 6-7 | tolte | usate solo dal modello v005, bocciato [P tav]. Tornano, in prova, come ingresso per parte del generatore (sotto, "Immagini per parte") |

   Da 18 a 11 immagini: da 4,86 a circa 3 USD. Il costo a immagine è [P tav]; il totale è una stima [I].
5. **Le quattro viste per il generatore** (fronte, retro, due lati):
   - i lati si fanno **con le braccia**, nella stessa posa del fronte: una vista che contraddice le altre è un conflitto [P tripo];
   - **posa ad A, identica in tutte le viste** (regola 25): braccia a circa 45° e staccate dal busto, gomiti appena flessi, palmi in basso, dita un po' aperte, piedi alla larghezza delle spalle. Anche nei lati e nel retro le braccia restano ad A, mai lungo i fianchi. La T solo se un generatore o un rig automatico la chiede per iscritto. Prova del 2026-12-17: Humanoit adattato sulla ragazza R2 con il fronte ad A e il lato a braccia giù ha tenuto la posa iniziale e il lato è rimasto al 60%. Con il corpo messo ad A, fronte e retro sono passati dal 62-64% all'80% [P humanoit];
   - stessa luce, stesso sfondo bianco o grigio piatto, stesso stile, stessa scala e stessa linea dei piedi; soggetto al 70-90% del quadro, fronte centrato, PNG, JPG o WebP da 512 x 512;
   - nello **stile finale**, mai in argilla: Tripo copia lo stile che riceve [P tripo];
   - il lato mancante si genera con Nano Banana 3 (`_tools/concept.py`) dal solo fronte. Alla prima prova il profilo è uscito un po' girato: si vedevano il secondo orecchio e le zampe lontane. Prima di usarlo si controlla che le parti lontane siano coperte; se non lo sono si chiede una modifica mirata [I]. La vista opposta si ottiene specchiando il lato, se il personaggio è simmetrico;
   - negli slot: Left è il lato in cui il personaggio guarda a sinistra, Right quello in cui guarda a destra [P tripo].
6. **Il volume in argilla serve solo all'occhio** dell'utente (stop della scheda 03). Non entra mai nel generatore.
7. **Correggere una tavola:** modifica mirata dell'immagine, non rigenerazione. Un pezzo che manca vuol dire una tavola che manca, non una forma inventata. Primi piani per pezzo difficile (mano, viso, cappuccio): [L], non fanno parte del fascicolo ridotto.
8. **Per i prop** basta la tavola ortografica.
9. **Prima l'elenco, poi le immagini; prima il fronte, poi il resto.** Dal concept approvato si scrive l'elenco di corpo, capi e accessori che il fascicolo deve coprire; si genera il fronte in posa ad A e solo quando il fronte passa si fanno lati, retro e parti, tutti dalla stessa sorgente. Un fronte che non passa dopo tre iterazioni (`_it03`) non si ritenta: si ferma e si chiede all'utente quale strada prendere. Controllo di ogni immagine: identità, posa, luce, nessuna parte dell'elenco mancante, nessuna aggiunta non chiesta. [L mr-mak, `character-sheet-pipeline`]

**Immagini per parte — IN PROVA dal 2026-12-16** (strada parte per parte della scheda 03, sezione B2). Non è ancora regola: la prova è il guardiano semi-realistico del prompt 2 in `_docs/ricerca/stefan/PROMPT_DOPO_AUDIT.md`; l'esito decide se diventa il fascicolo standard dei personaggi. [L Stefan]
- Dal concept approvato, oltre alle quattro viste del corpo intero: **un'immagine per parte**, in **posa ad A**, fondo bianco, nello stile finale. Parti tipiche: testa, corpo, capi (cappotto, cappuccio), stivali, mani, accessori.
- **La testa grande, in un'immagine a sé** (fronte e lato): nelle viste intere il volto è piccolo ed esce generico.
- Il corpo sotto i capi segue la sezione G della scheda 03 (stessi ingombri).
- Nell'immagine della forma il dettaglio fine (cuciture, trame) si tiene leggero: va in texture o nelle normali cotte, non nella mesh.
- Le parti ricche (pieghe, fibbie, cuoio lavorato) possono avere più viste: diventano alte da cuocere (scheda 03, B2).
- Si fanno con modifiche mirate dell'immagine intera (Nano Banana), una parte alla volta, e si controllano accanto al concept prima di generare.
- Motivo: è la differenza principale tra il personaggio di Stefan e il nostro (studio, sezione 2). Decisione dell'utente del 2026-12-16 (prompt 0, punto 1).

## Cancello d'uscita
| Controllo | Strumento |
|---|---|
| Classi di colore giuste su ogni vista | `_tools/modello_da_concept/misura_concept.py` (controllo di `misure_classi.png` a occhio) |
| Viste concordi in altezza entro il 6% | da definire (oggi a occhio sulle misure) |
| Tutte le viste: stessa posa, scala, linea dei piedi, fondo, stile; lati con le braccia | da costruire (audit, proposta 19) |
| File nei posti giusti (`01_concept`, nomi versionati) | da costruire (audit, proposta 19: `cancello.ps1`) |

## Stop per l'utente
Secondo la proposta 17 nessuno stop sulla tavola: non arrivano domande tra il concept approvato e il primo stop di modellazione (blocco delle forme, scheda 03). Per un personaggio il volume in argilla è nel foglio di quello stop.

## Strumenti
- `_tools/concept.py` per generare le tavole (stesso script della scheda 01).
- `_tools/modello_da_concept/misura_concept.py`.
- Nano Banana 3 per tutte le viste, anche il lato mancante.

## Lezioni collegate
- `_docs/lezioni/generatori.md`
- `_docs/lezioni/blender_script.md`
