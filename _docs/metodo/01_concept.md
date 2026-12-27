# 01 — Concept

Si legge prima di generare qualsiasi immagine di un asset o di una scena. Sigle: [P n] provato nella prova n, [L] letto e mai provato, [I] ipotesi.

**Idea e concept si fanno insieme** all'utente e alla sua community (`CLAUDE.md`, "Come si lavora", 2026-12-17): è il primo passo di un gioco. Si fa un concept per ogni ambiente e per ogni personaggio, non per ogni prop. Il concept approvato è il bersaglio con cui si sceglie in Fab; solo ciò che lì non si trova passa a tavola e modello nostri.

## Ingressi richiesti
- L'asset è in `00_design/ASSET_LIST.md` con scopo, budget, livello (contorno, principale, in serie) e tipo (texture o solo shader). Se il livello manca, vale "contorno".
- `01_concept/STYLE_BIBLE.md` e le immagini approvate in `_bibbia/` (stile, palette, turnaround).
- Le reference del gioco lette (`<Gioco>/_reference/SCHEDA.md`); per un gioco nuovo si parte dalla bibbia comune `_reference/INDICE.md` (`_docs/CONVENZIONI.md`, "Reference").
- Base cercata prima di inventare (regola 18, `_docs/FAB-PUNTI-DI-PARTENZA.md`): Fab, poi Blueprint Bin, poi ricerca online. Nella scheda dell'asset si scrive cosa si è cercato.
- Ok sulla spesa per le immagini (regola 6).

## Passi
1. **Il concept è il look.** Luce, ombre, materiali, atmosfera, inquadratura dell'asset come sta nel gioco. Non serve a misurare: per modellare si fa una tavola a parte (scheda 02). Parallelo VFX: concept art e key frame. Regola 4: prima l'immagine, poi il 3D.
2. **Prompt con il vocabolario di resa** di `_docs/VOCABOLARIO-RESA.md` (luce, ombre, materiali, atmosfera, camera, game feel), scelto per il passaggio. Mai "più realistico" e simili.
3. **Generazione con `_tools/concept.py`.** Allega da solo la bibbia e il blocco di prompt fisso della style bible; salva in `01_concept/<tipo>/<nome>_itNN.png` (iterazioni numerate, `_docs/CONVENZIONI.md`) e scrive `PROMPT_LOG.md`. Modello: sempre Nano Banana 3 (`gemini-nano-banana-3`, circa 0,07 $ a immagine a 2K, ragionamento compreso), anche per tavole e viste (deciso dall'utente il 2026-12-26).
4. **Memoria dello stile su disco.** Un'immagine entra in `_bibbia/` solo con approvazione esplicita. Le versioni si numerano e non si sovrascrivono. Personaggio e stile si mantengono usando la scheda del personaggio come unico riferimento, senza ridescriverlo (prova in `_sandbox/PipelineTest`, fuori dalla tabella delle prove). Non provato: più scene in sessioni diverse, più personaggi insieme, dettagli fini come scritte e simboli. [I]
5. **Concept fotorealistico.** Il prompt dice "Photograph, not a 3D render, not an illustration", macchina e ottica (full frame, 24 mm, altezza occhi), materiali con usura, luce descritta come su un set (sorgenti, temperatura colore, esposizione bassa, foschia), "no HDR look". Se il gioco è realistico, questo testo va nel blocco fisso della style bible. [P 9]
6. **Prova di uno stile diverso da quello del gioco:** `--senza-bibbia` (toglie immagini e blocco di stile).
7. **Mai un'immagine stilizzata come riferimento di layout:** si porta dietro lo stile. La disposizione si descrive a parole.
8. **Dal concept all'elenco di asset.** Dall'immagine approvata si ricava la lista di superfici e oggetti da cercare su Fab. [P 9]
9. **Checklist dell'immagine** (prima del modello): 10-12 righe numerate su ciò che regge quell'immagine, ognuna verificabile e con un numero ("setole 0,15-0,25 dello spessore", non "sottili"); la parola "mai" dove il default sarebbe sbagliato. Si vota riga per riga guardando l'immagine, non il ricordo di ciò che si è costruito. [L]
10. **Le correzioni dell'utente entrano nel file delle regole del gioco**, così il quinto modello non ripete gli errori del primo. [L]
11. **Per correggere un'immagine** si chiede al generatore una modifica mirata, non si rigenera da capo.

## Cancello d'uscita
| Controllo | Strumento |
|---|---|
| Immagine salvata con nome versionato e voce in `PROMPT_LOG.md` | `_tools/concept.py` lo fa da solo |
| Coerenza con style bible e bibbia | a occhio dell'utente; nessuno script |
| Checklist dell'immagine votata sì / in parte / no | da definire |
| Vocabolario di resa usato nel prompt | testo, nessun controllo automatico (regola 15) |
| Base cercata scritta nella scheda dell'asset | da costruire (audit, proposta 19: campo obbligatorio "base cercata") |

## Stop per l'utente
Secondo la proposta 17:
- Principale (prop eroe, ambiente, personaggio): **ok sul concept** prima di ogni altro passo. Senza ok niente tavola e niente modello (regola 3).
- Contorno: nessuno stop separato sul concept; l'unico controllo è alla fine, sul modello con texture (scheda 03). Come si registra l'approvazione implicita: da definire.
- In serie: l'ok sul primo concept, poi a campione.
- Il concept approvato autorizza solo la modellazione, mai Unreal (regola 16).

## Strumenti
- `_tools/concept.py` (Nano Banana via API; chiave in `GEMINI_API_KEY`, la propria, mai dentro il repository).
- ComfyUI locale con LoRA per gioco: ComfyUI c'è dal 2026-12-25 ma solo per il 3D; modelli per immagini e LoRA non installati, serve ok (regola 6); da usare solo quando lo stile è deciso (10-20 immagini approvate). [L]
- `_docs/CONCEPT-MEMORIA.md` (opzioni di memoria, prezzi, struttura di `01_concept/`), `_docs/VOCABOLARIO-RESA.md`.

## Lezioni collegate
- `_docs/lezioni/generatori.md`
