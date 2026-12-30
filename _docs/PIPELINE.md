# Pipeline — indice

Due livelli: le **fasi del gioco** (quando) e la **catena dell'asset** (come). Qui c'è solo la mappa: ogni passaggio ha la sua scheda in `metodo/`, i suoi cancelli in `harness/CANCELLI.md`, le sue lezioni in `lezioni/`.

La versione lunga di questo file, com'era durante il collaudo (809 righe, con il diario delle dieci prove), è in `ricerca/prove/PIPELINE-prima-dell-audit.md`. Cosa è cambiato e perché: `AUDIT-2026-12.md`.

## 1. Fasi del gioco

| Fase | Cosa si produce | Si esce quando |
|---|---|---|
| Concept | Idea in una pagina, pilastri, meccaniche scelte (`metodo/14_game_design.md`), riferimenti | Il gioco si spiega in 2 frasi |
| Pre-produzione | Prototipo a blocchi grigi, style bible, lista asset, test tecnici | Il prototipo è divertente senza grafica |
| Vertical slice | Un pezzo piccolo del gioco a qualità finale | Dimostra gameplay + look + pipeline |
| Produzione | Tutti i contenuti | Lista asset chiusa |
| Alpha | Tutte le funzioni presenti | Feature complete |
| Beta | Tutti i contenuti presenti, solo bug fix | Content complete |
| Gold | Build di rilascio | Pubblicata |
| Post-lancio | Patch, aggiornamenti | — |

**Tre passi, prima le librerie** (`CLAUDE.md`, "Come si lavora", 2026-12-17): idea e concept insieme alla community; dai concept agli asset, prima Fab poi nostri; gameplay e blocchi grigi (`metodo/00_prototipo.md`), prima Fab poi su misura. La catena dell'asset qui sotto vale solo per ciò che nelle librerie non c'è; il caso normale è una base di libreria modificata.

Differenza principale rispetto al film: **il gameplay si prova prima della grafica**. Un prototipo brutto e divertente vale più di un ambiente bellissimo.

## 2. Catena dell'asset

| # | Passaggio | Cartella | Scheda |
|---|---|---|---|
| 0 | Design: l'asset è in `ASSET_LIST.md` con scopo, livello e budget | `00_design` | — |
| 1 | Concept (look) | `01_concept` | `metodo/01_concept.md` |
| 2 | Tavola modello o fascicolo | `01_concept` | `metodo/02_tavola_fascicolo.md` |
| 3 | Modellazione: blocco delle forme, poi modello | `07_progetti/blender` | `metodo/03_modellazione.md` |
| 4 | UV e texture | `07_progetti/blender`, `03_texture` | `metodo/04_uv_texture.md` |
| — | **Stop: ok dell'utente su modello e texture** (regola 16) | — | `harness/CANCELLI.md` |
| 5 | Rig e pesi | `04_rig` | `metodo/05_rig.md` |
| 6 | Animazione | `05_animazioni` | `metodo/06_animazione.md` |
| 7 | Pubblicazione e import nel motore | `02_modelli`, `07_progetti/unreal` | `CONVENZIONI.md` |
| 8 | Interazione e gameplay | `07_progetti/unreal` | `metodo/07_interazione.md` |
| 9 | Collaudo in gioco | `08_test` | `metodo/12_collaudo.md` |

Quale strada per il modello (script in Blender, generatore, scansione) lo decide il criterio scritto in `metodo/03_modellazione.md` (regola 22).

## 3. Lavoro a livello di gioco (dentro Unreal)

| Area | Scheda |
|---|---|
| Scena, luce, resa | `metodo/08_scena_resa.md` |
| Effetti | `metodo/09_effetti.md` |
| Audio | `metodo/10_audio.md` |
| Interfaccia | `metodo/11_interfaccia.md` |
| Ottimizzazione, test, build | non ancora provati: nessuna scheda |

I risultati finali vanno in `09_delivery`.

## 4. Quanto controllo per ogni asset

Il livello si scrive in `ASSET_LIST.md`; se manca vale "contorno". I momenti degli stop sono in `harness/CANCELLI.md`.

| Livello | Esempi | Stop per l'utente |
|---|---|---|
| **Contorno** | Casse, mobili, oggetti di scena | 1: alla fine, sul modello con texture |
| **Principale**: prop eroe, ambiente | Oggetto chiave, edificio, stanza | 2, più l'ok sul concept: presto sul blocco delle forme e sull'inquadratura, tardi sui primi piani in gioco |
| **Principale**: personaggio | Personaggi, creature | 3, più l'ok sul concept: blocco delle forme; modello e texture in Blender; collaudo in gioco |
| **In serie** | Case, recinzioni, rocce, vegetazione | 1 sul primo, poi a campione |

Tra uno stop e l'altro non si fanno domande all'utente: decide il cancello automatico e, dove serve un giudizio, un revisore separato (`.claude/agents/`).

Per tutti i livelli:
- Budget di triangoli, scala, origine e nomi si controllano in automatico e in silenzio: se ne parla solo se falliscono.
- **Materiali: si fanno in Unreal, non in Blender.** Blender consegna forma, smussi, normali, UV e uno slot per materiale con il nome definitivo (`M_...`). Parallelo VFX: Blender è il reparto modeling, Unreal è lookdev e lighting.

## 5. Cosa cambia rispetto al film

- **Tempo reale:** il budget è in millisecondi per frame, non in ore di render. Poligoni, numero di materiali e risoluzione delle texture si decidono prima.
- **LOD e collisioni** fanno parte dell'asset, non sono un extra.
- **Tutto si vede da ogni lato:** niente trucchi da camera fissa.
- **Bake:** il dettaglio dell'high poly finisce nella normal map del low poly.
- **Lumen/Nanite** in Unreal riducono molto questi vincoli su PC, ma i personaggi animati e i giochi multiplayer richiedono comunque asset leggeri.

Gli altri paralleli con il mondo VFX sono in `VOCABOLARIO-RESA.md`.
