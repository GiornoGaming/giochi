# Brief standard dei subagenti

Un subagente sa solo ciò che sta nel brief. Ogni brief ha sette voci, in quest'ordine. Se una voce non si riesce a scrivere, il compito non è ancora chiaro e non si delega.

| # | Voce | Cosa contiene |
|---|---|---|
| 1 | **Scopo** | Una frase: cosa deve esistere alla fine |
| 2 | **Leggi** | File e righe, con percorso completo. Mai "i documenti del progetto" |
| 3 | **Non toccare** | Cosa resta com'è. Di default: nessun file fuori da quelli nominati, nessuna spesa, nessuna installazione, niente commit |
| 4 | **Fai** | I passi o il risultato, con formato e limiti di lunghezza |
| 5 | **Cancello** | Il comando o il controllo da eseguire prima di consegnare, e l'esito atteso |
| 6 | **Riporta** | File e riga per ogni affermazione; per ogni fatto se è **provato** (in quale prova), **letto** o **ipotesi**; cosa non è stato verificato; lunghezza massima |
| 7 | **Tetto** | Giri di correzione, tempo, spesa (di norma zero) |

## Quale agente

| Lavoro | Agente (`.claude/agents/`) | Modello |
|---|---|---|
| Trovare e leggere file, elenchi, inventari, rinomine, spostamenti | `lettore` | Haiku |
| Riassumere per area, riordinare documenti, script semplici | `sintesi` | Sonnet 5.6 (`claude-sonnet-5-6`) |
| Votare la somiglianza tra concept e render | `revisore-somiglianza` | Sonnet 5.6 (`claude-sonnet-5-6`) |
| Elencare cosa tradisce il finto in una scena | `revisore-scena` | Sonnet 5.6 (`claude-sonnet-5-6`) |
| Decisioni di design, stile, architettura, revisione finale | nessuno: restano alla chat | — |

Niente subagente se il compito si chiude in due o tre comandi: il passaggio di consegne costa più del lavoro.

## Regole
- **Il brief si scrive dai file come sono adesso**, non dal riassunto di un messaggio precedente: percorsi, versioni e stato si rileggono prima di passarli. Il brief tiene separati quattro momenti: com'era prima, cosa si è scelto, cosa ha fatto l'agente, cosa ha approvato l'utente. La verifica dell'agente non è l'ok dell'utente. [L mr-mak, `feature-handoff`]
- **Il rapporto di un subagente non è una prova.** Chi delega controlla il risultato (apre il file, guarda l'immagine, rilancia il cancello) prima di dirlo fatto.
- **Un revisore non riceve le conclusioni di chi ha fatto il lavoro**: riceve il materiale (immagini, file) e i criteri. Altrimenti conferma.
- **Chi posa oggetti in una scena esegue il cancello della posa** prima di consegnare (`_docs/metodo/08_scena_resa.md`).
- Lavori indipendenti partono insieme, in parallelo. Due subagenti non scrivono mai lo stesso file, e uno solo usa l'editor di Unreal (`_docs/metodo/12_collaudo.md`, passo 5).
- Un subagente non chiede ok all'utente e non spende: se serve, si ferma e lo riporta.
- **Niente ripieghi silenziosi.** Se la strada chiesta non funziona o manca uno strumento, il subagente si ferma e lo riporta; non consegna un risultato ottenuto in un altro modo senza dirlo. Per un lavoro in Unreal la voce 3 elenca per nome ciò che non deve cambiare (percorso, Player Start, comandi, camera, oggetti approvati). [L, 2026-12-25]

## Esempio

```
SCOPO: elencare ogni percorso assoluto scritto negli script di _tools.
LEGGI: tutti i file .ps1 e .py in <RADICE>\_tools, ricorsivo.
NON TOCCARE: nessun file. Non eseguire gli script.
FAI: una tabella file, riga, percorso, a cosa serve.
CANCELLO: il numero di file letti coincide con quello di un elenco della cartella.
RIPORTA: la tabella; i file che non sei riuscito a leggere. Massimo 300 parole.
TETTO: un giro; nessuna spesa.
```
