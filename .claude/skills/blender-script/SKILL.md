---
name: blender-script
description: Da usare prima di scrivere o modificare uno script Python che crea o cambia geometria in Blender (pezzi da script, raccordi tra parti, accessori, occhiali, stivali, pantaloni, fili), e prima di mostrare all'utente un pezzo fatto così. Dice quale strada è ammessa, con quali strumenti di Blender si costruisce e quale controllo fisso passa ogni pezzo.
---

# Script di Blender

Nata il 2026-12-16 dai giri bocciati del guardiano semi-realistico: mani montate al contrario, gambe a pera, stivali a dischi, avambracci a ventaglio, occhiali dentro le sopracciglia. Le lezioni per evitarli c'erano già, ma nessuno le applicava. Questa skill le trasforma in passi obbligati.

## 1. Prima di scrivere: è una cosa da script?
Rileggi la regola 22 e la scheda `_docs/metodo/03_modellazione.md`.
- **Da script:** forme che si misurano con il righello. Prop, architettura, pezzi rigidi, fili e montature, accessori, gusci semplici.
- **Non da script:**
  - organici: viso, mani, pieghe;
  - **raccordi tra parti di un personaggio**: polsi nelle maniche, bacino sotto il cappotto, collo. Questi escono già uniti dal generatore (corpo vestito in un pezzo, scheda 03, B2).
- **Da script, ma come uno scultore:** spostare, lisciare, chiudere un buco, spingere un sopracciglio sopra una lente. Mai costruire geometria nuova per un raccordo.

**Eccezione dal 2026-12-24, per il momento:** figure vestite, stoffa e bende con quattro viste coerenti si fanno da script più Sculpt, seguendo il passo B0 della scheda 03. Volti e creature no.

Fuori da quel caso, se il pezzo è organico, fermati e dillo all'utente. Lo stesso se a un pezzo bocciato rispondi con altra geometria da script: anche lì ti fermi e lo dici.

## 2. Piano scritto, prima del codice
Per un asset intero di forme dure usa la skill `forme-dure` (regola 26): costruttori già pronti in `_tools/forme_dure/costruttori.py`, esempio in `esempio_robot/crea.py`. Il perché di ogni scelta è nella scheda 03, sezione C (lettere a-g).

In testa allo script, oppure nel `PARTI.md` dell'asset, scrivi per ogni pezzo:
- **forma e strumento**, presi dalla tabella del punto 3;
- **quote**: dalla tavola o dal fascicolo, in pixel e in metri, con la scala dichiarata;
- **attacchi**: a cosa si attacca, cosa lo copre e cosa copre lui;
- **facce che nessuno vede**: si cancellano, mai gonfiate o deformate (lezione);
- **verso**: dove guarda il pezzo, dove sta il pollice o la punta, quale lato è il sinistro. In Blender il personaggio guarda verso -Y, e la sua sinistra sta a +X.

## 3. Strumenti di Blender, non vertici calcolati a mano

| Forma | Strumento |
|---|---|
| Filo, montatura, cavo, maniglia tonda | Curva con bevel tondo, torsione minima, poi conversione in mesh |
| Corpo simmetrico | Metà del modello con Mirror (Clipping, Merge 0,001) |
| Forma morbida (stivale, berretto) | Gabbia piccola a quad più Subdivision, con crease sugli spigoli vivi |
| Solido di rivoluzione (bottone, lente, vaso) | Profilo più Screw |
| Guscio con spessore | Solidify (mai `bmesh.ops.solidify` sulle mesh di Tripo) |
| Pezzo appoggiato a una superficie | Shrinkwrap con offset, oppure raycast e una distanza dichiarata |
| Profilo estruso (prop dalla sagoma) | Curva o contorno, extrude, bevel 2 mm |
| Raccordo tra parti già fatte | Smooth, Corrective Smooth, spostamento proporzionale; Weld e chiusura buchi |

Per smussi e tagli di forme dure si può consultare `scenario-blender-hard-surface` (in locale, `_docs/STRUMENTI.md`, "Skill di Scenario"): smusso di design sugli spigoli scelti, poi i tagli, poi il micro-smusso, normali per ultime.

Il calcolo dei vertici a mano si fa solo per gabbie piccole, sotto i 50 vertici circa, che poi passano da un modificatore. Gli anelli impilati a fette sono vietati per le forme organiche. Per un solido rigido vanno bene sezioni e torniti con il profilo misurato, scritti da costruttori riusabili.

## 4. Controllo fisso dopo ogni pezzo
Nel Blender aperto, visibile all'utente:

```python
p = r"<RADICE>/_tools/blender/controllo_pezzo.py"; ns = {"__file__": p}; exec(open(p, encoding="utf-8").read(), ns)
r = ns["controlla"]("<pezzo>", contesto=["<pezzi che tocca>"], infilati=["<pezzi in cui entra apposta>"],
                    uscita=r"<gioco>/08_test/cancelli/<asset>/controllo_pezzo",
                    tavola={"fronte": ..., "lato": ..., "altezza_m": ..., "piedi_px": ..., "centro_px": ..., "altezza_px": ...})
result = r["sintesi"]
```

- **Numeri.** Contano i difetti di mesh di `_tools/controlli/mesh.py` più le compenetrazioni con il contesto e con se stesso, i pezzi staccati, i ventagli, le facce stirate, gli spigoli oltre 15 cm e le bocche aperte. `rosso` significa che il pezzo non si mostra. Ogni avviso si spiega in una riga.
- **Fogli: si guardano tutti e tre, ogni volta.**
  - `_8x3`: 8 direzioni per 3 altezze, da sotto, a metà e da sopra;
  - `_primi_piani`: i 6 difetti più gravi, presi da soli;
  - `_tavola`: il pezzo in rosso sopra la tavola, di fronte e di lato. Serve a controllare verso e posizione; non misura la somiglianza.
- **Tetto: tre giri per pezzo.** Se al terzo il pezzo non passa, ti fermi e proponi all'utente un cambio di strada: generatore, oppure il suo intervento a mano. Non si insiste.

## 5. Quando mostri il pezzo all'utente
- Si mostrano i tre fogli e la sintesi del controllo: esito, avvisi, cosa resta da guardare. Mai una vista sola scelta da te.
- Il pezzo rientra poi nel cancello della modellazione (`_tools/cancello.ps1`, skill `modellazione`).
- Una correzione nuova dell'utente si scrive in `_docs/lezioni/blender_script.md`.
