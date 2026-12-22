# Contribuire a __NOME_GIOCO__

Grazie! Questo gioco si fa in diretta e con la community. Le regole sono poche ma fisse: servono a non perdere lavoro e a poter mostrare tutto in video.

Prima volta? Parti dalla [spiegazione semplice](https://game.giornogaming.it/partecipa/), con il link a Discord: è lì che si parla, si sceglie e si chiede aiuto. Qui sotto ci sono i dettagli tecnici.

## 1. Prepararsi
```
git clone https://github.com/GiornoGaming/giochi
cd giochi
git clone https://github.com/<tuo-utente>/__NOME_GIOCO__     # il tuo fork
```
Il gioco sta **dentro** la cartella `giochi`: le regole (`CLAUDE.md`), le schede (`_docs/`) e gli strumenti (`_tools/`) arrivano da lì. Poi segui `giochi/AVVIO.md`: ti crei il tuo `CLAUDE.local.md`, il tuo `_tools/macchina.json` e il tuo `.mcp.json`. Non vanno su GitHub.

Se lavori con Claude, aprilo nella cartella `giochi`: leggerà `CLAUDE.md` comune e quello del gioco, e userà le skill di `.claude/`.

### Clone leggero
I file pesanti (`.blend`, `.uasset`, immagini piene) stanno in Git LFS e la banda è limitata. Scarica solo quello che ti serve:
```
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/<tuo-utente>/__NOME_GIOCO__
cd __NOME_GIOCO__
git lfs pull --include "02_modelli/props/<asset>*,07_progetti/blender/<asset>*"
```
In PowerShell: `$env:GIT_LFS_SKIP_SMUDGE=1` prima del clone.

### Asset di terzi
Gli asset di Fab, Megascans e simili non sono nel repository: l'elenco con i link è in `00_design/TERZI.md`. Non devi cercarli a mano: fai doppio clic su `PREPARA.bat` nella cartella del gioco. Si apre una pagina con anteprima e link di quello che manca; quando l'hai preso, rilancialo e rifà da solo le nostre modifiche. Serve Unreal della versione scritta in `00_design/da_scaricare.json`.

## 2. I tuoi strumenti, mai quelli di altri
- Usi **le tue** chiavi e **i tuoi** crediti (Gemini, Tripo, qualunque servizio). Nessuna chiave sta nel repository e nessun workflow spende crediti.
- I concept puoi farli con lo strumento che vuoi, **anche a mano**. Scrivi strumento, piano e data in `01_concept/PROMPT_LOG.md`.
- Modelli da generatore: solo da piani che ti danno i diritti commerciali. **I modelli del piano gratuito di Tripo non si accettano.**

## 3. Prendere un lavoro
Un asset o una cosa alla volta. Prima di cominciare apri una issue **"Prendo in carico: <codice asset>"** (codice come in `00_design/ASSET_LIST.md`; l'elenco dei pezzi liberi è anche nel canale #pezzi di Discord, ma vale la issue), oppure commenta quella che c'è. Le PR su asset presi da altri vengono fermate.

## 4. Lavorare
- Un ramo per lavoro (`git switch -c <asset>-<passaggio>`).
- Segui la pipeline e i cancelli: la tabella "Per questo compito leggi" in `giochi/CLAUDE.md` dice quali schede aprire. Ogni passaggio si chiude con `_tools/cancello.ps1`, che scrive l'esito in `08_test/cancelli/`.
- Niente spazi, accenti o caratteri speciali nei nomi dei file (regola 2).
- Niente percorsi del tuo PC nei file: nelle istruzioni si scrive `<RADICE>` (`_docs/CONVENZIONI.md`).

## 5. Firmare e aprire la PR
Ogni commit porta la firma **DCO** (Developer Certificate of Origin 1.1, https://developercertificate.org/):
```
git commit -s -m "..."
```
La riga `Signed-off-by: Nome <email>` dichiara che hai il diritto di inviare il contributo con le licenze del repository. Usa l'email privata di GitHub (`<id>+<utente>@users.noreply.github.com`) se non vuoi pubblicare la tua.

Apri la PR verso `main` con il modello giusto: **asset**, **codice** o **documento**. I controlli automatici devono essere verdi. La unisce il proprietario del repository.

## 6. Cosa non inviare
- Chiavi, token, password, file `.env`, `CLAUDE.local.md`, `macchina.json`, `.mcp.json`.
- Asset di terzi non ridistribuibili (Fab Standard, Megascans, Starter Content, Mannequin).
- Riferimenti e immagini di altri (`00_design/riferimenti/`, `_inbox/`).
- File di prova pesanti, build, video.

## 7. Licenze e dirette
Il tuo contributo entra con le licenze del repository: **MIT** per il codice, **CC BY 4.0** per asset e documenti. Contributi e nome utente GitHub possono essere mostrati nelle dirette e nei video della serie, con il tuo nome utente come attribuzione.

Le PR che toccano codice eseguibile, configurazione di Unreal, workflow o istruzioni per Claude (`.claude/`, `CLAUDE.md`) vengono lette con più attenzione e possono richiedere più tempo.
