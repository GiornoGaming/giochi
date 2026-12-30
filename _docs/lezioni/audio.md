# Lezioni — Audio
Si legge prima di scegliere, preparare, importare, agganciare o misurare suoni.

## Fare
| Fare | Motivo | Origine |
|---|---|---|
| Compilare file per file fonte, licenza e derivati mentre si scarica; mettere il credito dei CC-BY nel gioco | Il credito è obbligatorio; compilarlo dopo fa perdere pezzi | P 8, PIP:584, PIP:586, PIP:594 |
| Cercare i suoni su Fab, poi SFX Kit in `_libreria/audio/` (interfaccia, piccoli oggetti, teaser), poi OpenGameArt filtrato CC0 | freesound chiede un account e BigSoundBank è bloccato | P 8, PIP:593 |
| Standardizzare i file: WAV 48 kHz 24 bit, mono per i suoni posizionati e stereo per letti e musica | Lo stereo lo crea il motore | P 8, PIP:597 |
| Portare i loop a -23 LUFS integrati, i colpi a -16 LUFS di momentanea massima, picco vero massimo -1 dBTP | Sotto 400 ms non esiste un integrato | P 8, PIP:598 |
| Portare le varianti dello stesso suono allo stesso livello (le più forti scendono alla più debole) | Il mix diventa una scelta di volumi a regola | P 8, PIP:599, PIP:601 |
| Chiudere i loop con dissolvenza incrociata a potenza costante; nei colpi togliere il silenzio iniziale e mettere 10 ms di dissolvenza in coda | Altrimenti il suono arriva in ritardo sull'evento | P 8, PIP:600 |
| Mixare con regole (classi, submix, attenuazione, concorrenza, ducking), non con la timeline | In gioco non si sa quando il giocatore farà cosa né dove sarà | P 8, PIP:614, PIP:615 |
| Tenere i letti 8-10 dB sotto i suoni che devono emergere, con una regola e non con un file | Tre letti a -23 LUFS più finestre fanno un muro | P 8, PIP:651 |
| Mettere un limite di concorrenza (passi al massimo 2, tuoni 2, oggetti 1) | Il motore ha un numero massimo di voci | P 8, PIP:615 |
| Agganciare i passi ai marcatori di appoggio con variazioni di altezza e volume e mai lo stesso file due volte di fila | Nessun passo deve ripetersi | P 8, PIP:624 |
| Dare a ogni oggetto interattivo un componente di suoni (uso, rifiuto, continuo) letto dall'interazione | Nessun grafo dell'oggetto cambia | P 8, PIP:631 |
| Far scrivere a ogni aggancio una riga `AUDIO ...` nel log e lanciare `au.DumpActiveSounds` a intervalli | Si verifica che ogni suono parta all'evento giusto senza doppioni | P 8, PIP:635, PIP:636 |
| Registrare il mix con `-RegistraAudio` e incrociarlo con il log (`analisi_giro.py`); usare uno spettrogramma intorno all'evento | Si misura quanto sale il livello a ogni evento | P 8, PIP:638, PIP:639 |
| Misurare il tuono sul lungo (3-6 s) e i colpi con la momentanea massima con mezzo secondo di silenzio in coda (`ffmpeg -v verbose`) | Una finestra di 1,5 s dà il tuono per assente | P 8, PIP:652, PIP:653 |
| Riscalare i file float al picco 0,5 prima del file temporaneo di misura | Sopra 0 dBFS il file si taglia e il picco vero risulta falso | P 8, PIP:654 |
| Scartare le varianti troppo impulsive e accettare che i suoni impulsivi stiano sotto, allineando il gruppo | Toccano il tetto di picco prima dell'obiettivo | P 8, PIP:655 |
| Compilare e salvare i Blueprint dei suoni a gioco chiuso | I file aperti dal gioco non si salvano | P 8, PIP:632 |
| Lasciare all'orecchio dell'utente timbro, naturalezza, equilibrio tra suoni nella stessa banda | Nessuna misura li dice | P 8, PIP:640 |
| Usare il ritardo lampo-tuono per decidere volume e filtro (più ritardo = più lontano, più piano, più cupo) | Si ottiene la distanza senza file diversi | P 8, PIP:622 |

## Non fare
| Non fare | Motivo | Origine |
|---|---|---|
| Aggiungere un letto a -23 LUFS senza controllare la regola di livello | Gli oggetti salivano di 0-2 dB e il mix era un muro | P 8, PIP:651 |
| Dare un suono per assente da una misura corta o su un evento in cui la finestra è fuori portata | Il tuono arriva dopo secondi; le finestre lontane non suonano | P 8, PIP:647, PIP:652 |
| Giudicare il mix dalla sola misura | Timbro e naturalezza sono dell'utente | P 8, PIP:640 |
| Usare un integrato per i colpi sotto 400 ms | Non esiste | P 8, PIP:598, PIP:653 |
| Scrivere in DSL i tipi di dispatcher e il mondo di gioco come per gli altri nodi | `GetTimeSeconds` e `GetGameMode` sono nascosti e non si passano; il dispatcher richiede `CreateDelegate` | P 8, PIP:657 |
