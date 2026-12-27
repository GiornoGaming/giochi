# Concept: memoria visiva gioco per gioco

Obiettivo: ogni gioco ha il suo stile e i suoi personaggi salvati una volta sola, e ogni nuova immagine parte da lì, mai da zero.

Aggiornato il 2026-12-12. Prezzi e modelli da ricontrollare al momento dell'uso.

## Due livelli di memoria

1. **Memoria su disco (sempre, per ogni gioco).** Cartella `01_concept` del gioco: style bible, immagini approvate, registro prompt. Vale con qualunque strumento e non si perde se cambia il servizio.
2. **Memoria dentro il generatore (da scegliere).** Lo strumento stesso "ricorda" lo stile, senza dover rimandare i riferimenti a ogni richiesta.

## Opzioni per il livello 2

| Opzione | Come ricorda | Guidabile da Claude | Costo | Giudizio |
|---|---|---|---|---|
| **ComfyUI locale + LoRA per gioco** | Si addestra un piccolo modello di stile e uno per personaggio; sono file nella cartella del gioco | Sì, MCP ufficiale `comfy-mcp` | Gratis; ~1–2 h di addestramento per LoRA sulla 4080 (stima) | Memoria più solida e senza costo per immagine. Richiede installazione e spazio su disco |
| **Scenario Pro** | Stessa idea, ma ospitata: modelli di stile/personaggio addestrati per progetto | Sì, API | 45 $/mese (30 $ annuale) | Comodo, niente installazione; costo fisso |
| **Nano Banana via API + cartella riferimenti** | Non ricorda: Claude rimanda ogni volta fino a 14 immagini della bibbia | Sì | ~0,03–0,24 $ a immagine | Qualità d'immagine più alta; coerenza buona ma non garantita sui personaggi |
| **Recraft `style_id`** | Stile salvato da immagini di riferimento, riusabile | Sì, API | 0,035 $ a immagine | Solo stile, non personaggi |
| **App Gemini, stili `@nome`** / **Flow, personaggi `@nome`** | Stile o personaggio salvato nell'app | No, solo a mano | Incluso nell'abbonamento | Buona memoria, ma si lavora a mano e i file vanno scaricati e rinominati |
| **Midjourney** (`--sref`, moodboard) | Codici stile | No, nessuna API ufficiale | Abbonamento | Escluso per l'automazione |

## Scelta proposta

- **Partenza:** Nano Banana via API + bibbia su disco. Costa poco, non richiede installazioni, e la bibbia che costruiamo serve comunque a tutto il resto.
- **Quando lo stile di un gioco è deciso** (10–20 immagini approvate): addestrare in locale una LoRA di stile per quel gioco, più una per ogni personaggio principale. Da lì la produzione in serie (props, varianti, icone) si fa in locale, coerente e gratis. Nano Banana resta per le immagini chiave e le correzioni.
- Le immagini approvate in `_bibbia/` sono anche il materiale di addestramento: nessun lavoro doppio.

Modelli locali adatti a 16 GB e con licenza commerciale: Z-Image base, FLUX.2 klein 4B (entrambi Apache-2.0; klein 4B è ultimo su 62 nella classifica di modifica di Artificial Analysis, 2026-12-26). Da valutare per la LoRA: FLUX 3 Image Klein, 8 GB di memoria video, fino a 10 riferimenti, uso commerciale gratuito sotto i 5 milioni di dollari di ricavi (testo della licenza da leggere prima). Da evitare per uso commerciale: klein 9B, Qwen-Image 2.1. Addestramento con ai-toolkit (MIT).

## Cos'è ComfyUI
- Programma open source e gratuito che gira sul PC: un editor a nodi per modelli AI, come Nuke per il compositing. Il sito a pagamento (Comfy Cloud) è solo la versione ospitata.
- In locale fa girare modelli aperti (Z-Image, FLUX.2 klein) sulla scheda video: nessun costo per immagine.
- **Nano Banana non gira in locale**: è un modello chiuso di Google. Dentro ComfyUI si può richiamare con un nodo API, ma si paga a immagine come altrove.
- Non tiene "contesto": la memoria sono i file LoRA del gioco e il workflow salvato.
- Uso deciso il 2026-12-12: solo per i concept.

## Struttura in ogni gioco

```
01_concept/
  STYLE_BIBLE.md     regole di stile a parole + blocco di prompt fisso
  PROMPT_LOG.md      registro: data, file prodotto, prompt, riferimenti usati, esito
  _bibbia/           immagini canoniche approvate (stile, palette, turnaround personaggi)
  _lora/             modelli di stile e personaggio addestrati per questo gioco
  esplorazione/      tentativi e idee, niente di vincolante
  personaggi/ ambienti/ props/ ui/    concept approvati per categoria
```

Un'immagine entra in `_bibbia/` solo dopo approvazione esplicita. I concept si numerano per iterazione (`v001`, `v002`…) e non si sovrascrivono.

## Nano Banana: dati tecnici

| Modello | ID | Prezzo indicativo per immagine |
|---|---|---|
| **Nano Banana 3, in uso dal 2026-12-26** | `gemini-nano-banana-3` | 0,034 $ (1K), 0,05 $ (2K), 0,11 $ (4K), più il ragionamento: 0,06-0,07 $ misurati a 2K |
| Nano Banana Pro | `gemini-3-pro-image` | 0,13 $ (1K/2K), 0,24 $ (4K) |
| Nano Banana 2 | `gemini-3.1-flash-image` | 0,07 $ (1K), 0,15 $ (4K) |

Riferimenti per richiesta: fino a 14. Nano Banana 3 / 2: 10 oggetti + 4 personaggi. Pro: 6 oggetti + 5 personaggi + 3 di stile. Batch a metà prezzo. La chiave di AI Studio è la via più semplice; la disponibilità di Nano Banana 3 su Vertex AI non è confermata.

## Script `_tools/concept.py` (provato il 2026-12-12)
```
python _tools/concept.py <cartella_gioco> <nome_file> "<prompt>" [--tipo personaggi] [--ref img ...] [--formato 16:9]
python _tools/concept.py --modelli
```
- Allega da solo tutte le immagini in `01_concept/_bibbia/` e il "Blocco di prompt fisso" di `STYLE_BIBLE.md`.
- Salva in `01_concept/<tipo>/<nome>_itNN.png` (iterazioni, `CONVENZIONI.md`) e aggiunge la voce in `PROMPT_LOG.md`.
- Modello predefinito: `gemini-nano-banana-3`. Scelto dall'utente il 2026-12-26 dopo la prova sull'armadillo di Damn Cactus contro Pro (`DamnCactus/01_concept/esplorazione/confronto_armadillo.jpg`): più fedele al personaggio, meno della metà del costo; Pro era migliore solo sul profilo esatto.
- Chiave: la propria, nella variabile d'ambiente `GEMINI_API_KEY`; se manca, dal file indicato in `_tools/macchina.json` (`file_chiave_gemini`), fuori dal repository. Nessuna chiave di riserva: chi collabora usa la sua. Mai scriverla dentro il repository.

Prova in `_sandbox/PipelineTest`: scheda personaggio generata senza riferimenti, poi una scena con la sola scheda come riferimento e senza ridescrivere il personaggio. Personaggio e stile mantenuti. Non provato: più scene in sessioni diverse, più personaggi insieme, dettagli fini (scritte, simboli).

## Da fare
1. Impostare `GEMINI_API_KEY` come variabile d'ambiente utente (lo fa l'utente).
2. Prova di deriva più ampia quando c'è un gioco vero.
3. Eventuale, più avanti: ComfyUI su `D:` + LoRA per gioco.

## Concept fotorealistico (provato il 2026-12-13 su Faro)
Per un gioco realistico il concept è un'immagine che sembra una fotografia di scena: serve a scegliere materiali e luce, non a misurare.

- **Come si scrive il prompt:** "Photograph, not a 3D render, not an illustration", macchina e ottica (full frame, 24 mm, altezza occhi), materiali con usura e difetti, luce descritta come su un set (sorgenti, temperatura colore, esposizione bassa, foschia), "no HDR look".
- **Stile del gioco:** se il gioco è realistico, questo testo va nel "Blocco di prompt fisso" della style bible e l'immagine approvata in `_bibbia/`, come per ogni altro stile.
- **Prova di uno stile diverso da quello del gioco:** `--senza-bibbia`. Dal 2026-12-13 toglie sia le immagini sia il blocco di stile; prima toglieva solo le immagini e le due prime prove sono uscite low poly.
- **Non usare un'immagine stilizzata come riferimento di layout:** si porta dietro lo stile. La disposizione va descritta a parole.
- **Dal concept agli asset:** dall'immagine approvata si ricava la lista di superfici e oggetti da cercare su Fab (esempio: `Faro/00_design/PROVA_REALISTICA.md`).
