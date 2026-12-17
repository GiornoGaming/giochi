# Avvio su una macchina nuova

Per chi clona il repository e deve lavorare con le stesse regole. Il repository contiene il metodo e gli strumenti comuni; **sandbox e giochi restano in locale** su ogni macchina (regola 10 di `CLAUDE.md`).

## Cosa serve installato
Versioni usate oggi e dettagli: `_docs/STRUMENTI.md`.

| Cosa | A cosa serve | Obbligatorio |
|---|---|---|
| Git e Git LFS | repository e file binari pesanti | sì |
| Unreal Engine (ultima stabile) | il motore | sì |
| Blender, con l'add-on MCP | modellazione da script | sì |
| Python 3 con i pacchetti di `requirements.txt` | misure, fogli di confronto, concept, audio | sì |
| ffmpeg nel PATH | strumenti audio | sì |
| uv | avvia il server MCP di Blender | per lavorare con Claude in Blender |
| Progetti di esempio di Epic | basi per animazione e gameplay (`_docs/FAB-PUNTI-DI-PARTENZA.md`) | quando servono |
| foil | UV automatiche di oggetti irregolari | facoltativo |

Installazioni e acquisti richiedono un ok esplicito (regola 6).

## Dieci passi
1. Clona il repository. Con Git LFS installato i file pesanti arrivano da soli.
2. `pip install -r requirements.txt`
3. Copia `_tools/macchina.esempio.json` in `_tools/macchina.json` e scrivi i percorsi di questa macchina (Unreal, Blender, campioni, strumenti esterni). Il file non va su GitHub.
4. Copia `.mcp.esempio.json` in `.mcp.json` e correggi il percorso del server MCP di Blender. Il file non va su GitHub.
5. Copia `CLAUDE.local.esempio.md` in `CLAUDE.local.md` e scrivi chi sei, dischi e PC. Non va su GitHub.
6. Chiave per i concept (solo se generi immagini): variabile d'ambiente `GEMINI_API_KEY`. In alternativa, in `macchina.json`, il percorso di un file **fuori dal repository** che la contiene. Mai una chiave dentro il repository.
7. Lancia il controllo:
   ```powershell
   .\_tools\avvio.ps1
   ```
   Non installa niente: stampa cosa c'è e cosa manca, e copia l'hook di git che controlla nomi dei file e chiavi a ogni commit.
8. Leggi `CLAUDE.md`: la tabella "Per questo compito leggi" dice quali schede aprire.
9. Crea un gioco di prova: `.\_tools\nuovo-gioco.ps1 -Nome ProvaReplica -Sandbox`
10. Apri una chat nella cartella del repository e chiedi un prop semplice da script fino al cancello di modellazione (`_docs/harness/CANCELLI.md`).

## Prova di replica
La macchina è pronta quando: il passo 7 dà tutte le voci obbligatorie a posto; il passo 9 crea la cartella completa; al passo 10 la chat nuova, senza altre istruzioni, apre le schede giuste e arriva al cancello.

Stato: provata solo in parte sulla macchina d'origine (2026-12-15). La prova vera è su un secondo PC.

## Cosa non arriva con il clone
- Sandbox e giochi (`_sandbox/`, cartelle dei giochi).
- I progetti di esempio di Epic e gli strumenti esterni: si scaricano dalle fonti indicate in `_docs/FAB-PUNTI-DI-PARTENZA.md` e `_docs/STRUMENTI.md`.
- La memoria automatica di Claude dell'altra macchina: tutto ciò che serve per lavorare sta nei file del repository (regola 24).
