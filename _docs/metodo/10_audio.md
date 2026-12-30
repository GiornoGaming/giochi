# 10 — Audio

Si legge quando si aggiunge, si mescola o si verifica un suono: ambiente, oggetti, passi, tuoni, musica.

Sigle: [P n] provato nella prova n; [L] letto e mai provato; [I] ipotesi.

## Ingressi richiesti
- Elenco degli eventi di gioco che devono avere un suono (oggetto, azione, ambiente).
- Oggetto interattivo con l'interfaccia `BPI_Interagibile`, se il suono è di un oggetto. [P 8]
- Obiettivo di mix scritto prima: da definire (l'obiettivo di mix manca ancora, [P 8]).
- Fonti cercate in quest'ordine: Fab, SFX Kit in `_libreria/audio/` (interfaccia, piccoli oggetti, teaser; niente passi né ambienti), OpenGameArt filtrato CC0, ricerca online (regola 18). Blueprint Bin non ha materiale utile per l'audio in Unreal. [P 8]
- Licenze controllate prima dell'uso: CC-BY chiede il credito, CC0 no.

## Passi
**1. Scarico e licenze.** Il file `06_audio/FONTI_LICENZE.md` si compila mentre si scarica, non dopo: file, fonte, licenza, derivati. [P 8]
- Siti che richiedono un account o bloccano gli accessi automatici si saltano.

**2. Standard dei file.** [P 8]
- WAV 48 kHz 24 bit. Mono per i suoni posizionati (lo stereo lo crea il motore), stereo per letti e musica.
- Loop a -23 LUFS integrati (come EBU R128 in TV). Colpi a -16 LUFS di loudness momentanea massima, perché sotto 400 ms un integrato non esiste. Picco vero massimo -1 dBTP.
- Le varianti dello stesso suono vanno allo stesso livello: le più forti scendono a quello della più debole.
- Loop chiusi con dissolvenza incrociata a potenza costante. Nei colpi si toglie il silenzio iniziale e si mette una dissolvenza di 10 ms in coda.
- Motivo: con un livello unico il mix in Unreal è una scelta di volumi a regola, non la correzione di file sbilanciati.
- I suoni impulsivi toccano il tetto di picco prima dell'obiettivo: si lasciano sotto e si allinea il gruppo; le varianti troppo impulsive si scartano. [P 8]

**3. Struttura in Unreal.** Il mix si fa a regole, non su una timeline: non si sa quando il giocatore apre la porta né dove sta. [P 8]

| Pezzo | Cosa è | Parallelo |
|---|---|---|
| MetaSound `MS_*` | grafo che genera il suono a ogni evento: sceglie il file, varia altezza e volume | un grafo di Nuke ricalcolato a ogni evento |
| Classe `SC_*` | gruppo di volume con gerarchia | gruppo di tracce (VCA) |
| Submix `SMX_*` | dove si mescola, con i suoi effetti | un bus |
| Attenuazione `ATT_*` | volume e filtro secondo la distanza | automazione scritta dalla distanza |
| Concorrenza `CON_*` | quante copie insieme e chi si ferma | regola sul numero di voci |
| Mix passivo | un suono ne abbassa un altro (tuono sulla musica) | sidechain |

- Priorità: passi al massimo 2 per personaggio, tuoni 2 (si ferma il più debole), suoni degli oggetti 1 (si ferma il più vecchio). [P 8]
- I letti esterni si tengono 8-10 dB sotto i suoni che devono emergere, con una regola e non con un file. Tre letti a -23 LUFS fanno un muro. [P 8]
- Agganci: gestore audio nel livello per letti, finestre e tuono; componente `BPC_SuoniOggetto` per gli oggetti; notify di appoggio sulle clip per i passi, con suono che segue l'osso del piede, altezza e volume variabili, mai lo stesso file due volte di fila. [P 8]

**4. Aggiungere un suono a un oggetto interattivo.** [P 8]
1. File in `06_audio/sfx/`, riga nel manifesto, standardizzazione, riga in `FONTI_LICENZE.md`.
2. Importazione del file in Unreal (script `audio_import`).
3. Un MetaSound con la lista dei file (classe Effetti e attenuazione Oggetto di default).
4. Nel Blueprint dell'oggetto, componente `BPC_SuoniOggetto` con suono d'uso, suono negato o suono continuo.
5. Compilare e salvare a gioco chiuso. Nessun grafo dell'oggetto cambia.

**5. Verifica senza ascolto.** [P 8]
- Ogni aggancio scrive nel log del gioco una riga `AUDIO ...` all'evento: il suono parte quando deve.
- Il gestore lancia `au.DumpActiveSounds` ogni 5 s: nessun doppione né suono rimasto acceso.
- Livello dei file: misura EBU R128 con ffmpeg.
- Giro registrato: il gioco, lanciato con `-RegistraAudio`, registra il mix in uscita; uno script incrocia registrazione e log e dice per ogni evento quanto sale il livello, più integrati e picco vero del giro.
- Un tuono si misura sul lungo (massimo dopo 3-6 s): una finestra di 1,5 s lo dà per assente.
- Per i colpi si usa la momentanea massima, con mezzo secondo di silenzio in coda.
- Che un suono ci sia davvero: spettrogramma della registrazione attorno all'evento.
- Se `gioca-finestra.ps1` segnala input esterno, i suoni da quel punto non valgono (scheda 12). [P 8]

**6. Cosa resta all'orecchio.** Timbro, naturalezza, se i passi suonano di legno, se la musica disturba, equilibrio tra suoni nella stessa banda. Lo giudica solo l'utente. [P 8]

## Cancello d'uscita
| Controllo | Strumento |
|---|---|
| File nello standard (formato, livello, picco) | `_tools/audio/audio_standard.py` (standardizza, misura) |
| Eventi nel log al momento giusto, senza doppioni | `_tools/audio/analisi_giro.py` sul log del gioco |
| Giro registrato e analizzato (livello per evento, integrati, picco vero) | `_tools/prova-gioco.ps1 -Extra '-RegistraAudio'` e `_tools/audio/analisi_giro.py` |
| Mix contro l'obiettivo scritto prima (da definire) | da costruire (audit, proposta 15, riga "Audio") |
| Fonti e licenze complete | da costruire (audit, proposta 19) |
| Esito unico per passaggio | da costruire (audit, proposta 19) |

## Stop per l'utente
- **Ascolto dell'utente**: dopo il cancello verde, sempre. Il passaggio non si chiude senza il suo ok. [P 8]
- Prima dell'ascolto si annuncia la prova e non si tocca il PC. [scheda 12]

## Strumenti
- `_tools/audio/audio_standard.py`: `standardizza manifesto.json`, `misura file.wav`.
- `_tools/audio/analisi_giro.py giro.wav log --json esito.json`.
- `_tools/prova-gioco.ps1` (parametro `-Extra`, che non va chiamato `-Argomenti`: PowerShell non distingue le maiuscole nei nomi di variabile). [P 8]
- Script Unreal in `07_progetti/unreal/audio/` del gioco: struttura, importazione, MetaSound, agganci.
- Nel DSL dei Blueprint i tipi si scrivono con il nome nativo; per legarsi a un dispatcher di un altro Blueprint serve un evento personalizzato senza firma. [P 8]
- File float sopra 0 dBFS: si riscala a picco 0,5 prima del file temporaneo, altrimenti la misura del picco è falsa. [P 8]
- `_docs/VOCABOLARIO-RESA.md`, sezione Audio.

## Lezioni collegate
- `_docs/lezioni/audio.md`
- `_docs/lezioni/prove_in_gioco.md`
