# Pubblicazione: repository dei giochi, licenze, PR, sito, dirette

Decisioni dell'utente del 2026-12-17, per la serie "Creo il mio gioco in IA": i giochi si fanno in diretta, ognuno con un repository pubblico, la community manda PR, la bacheca si pubblica su `game.giornogaming.it`. Regole dure: 6, 10 e 13 di `CLAUDE.md`. Dove questa pagina scrive "da costruire", lo strumento non esiste ancora.

## 1. Principio
I repository servono a chi segue il canale per partecipare **con i suoi strumenti, mai con quelli dell'utente**.
- Nei repository non entra niente dell'utente: chiavi (Gemini, Tripo, Cloudflare, GitHub), file con credenziali, percorsi del PC, email, account, crediti, `COSTI.csv`.
- Ogni strumento a pagamento si usa con la chiave di chi lavora, nella sua variabile d'ambiente o nel file indicato nel suo `_tools/macchina.json`. Senza chiave lo script si ferma: non esiste una chiave di riserva.
- I concept si fanno con lo strumento che si vuole, anche a mano. Si dichiara lo strumento in `PROMPT_LOG.md`.
- Nessun servizio di generazione o a pagamento nei workflow di GitHub.
- Percorsi nei documenti: `<RADICE>` e le voci di `macchina.json` (`CONVENZIONI.md`, "Percorsi nei documenti e negli script").
- Commit con l'email privata di GitHub dell'account personale (`<id>+<utente>@users.noreply.github.com`), impostata nel repository.

## 2. Repository
- **`GiornoGaming/giochi`**: metodo comune (`CLAUDE.md`, `AVVIO.md`, `_docs/` senza `ricerca/`, `_template/`, `_tools/`, `.claude/`, `_libreria/` con soli asset nostri o a licenza aperta). Ogni versione approvata del metodo prende un'etichetta `metodo-AAAA.MM.N` (prima: `metodo-2026.12.1`). `nuovo-gioco.ps1` la scrive in `METODO.txt`; se dopo l'etichetta ci sono altri commit, scrive `metodo-AAAA.MM.N-<n>-g<commit>`.
- **`GiornoGaming/<NomeGioco>`**: un repository per gioco, con la cartella del gioco così com'è, più `README.md`, `LICENSE`, `LICENSE-ASSETS`, `ATTRIBUZIONI.md`, `CONTRIBUTING.md`, `.github/` (modelli di PR, `CODEOWNERS`), `METODO.txt` (etichetta del metodo con cui il gioco è stato provato), `00_design/TERZI.md`, `.gitignore` e `.gitattributes` del gioco. Tutto questo sta in `_template/`; i due file di git stanno in `_template/_git/` per non agire dentro `giochi`, e `nuovo-gioco.ps1` li rinomina.
- **Creazione:** `_tools/nuovo-gioco.ps1 -Nome <Nome>` prepara la cartella; con `-Repository` (solo su richiesta) fa `git init` su `main`, attiva LFS e l'hook dei controlli, avvisa se l'email di git non è quella privata di GitHub e **stampa** i comandi `gh repo create GiornoGaming/<Nome> --private …`, commit firmato e push, senza lanciarli.
- **`GiornoGaming/game-sito`**: indice del sito, elenco dei giochi pubblicati (`giochi.json`), `wrangler.toml`, workflow di pubblicazione.
- **Clone annidato.** Il gioco si clona dentro la cartella madre, che lo ignora grazie alla lista bianca di `.gitignore`. I rimandi `../CLAUDE.md` e `../_docs/` restano validi, Claude legge entrambi i `CLAUDE.md`, le skill funzionano. Il submodule è scartato. `avvio.ps1` avviserà se `METODO.txt` e l'etichetta sul disco non coincidono (da costruire).
  ```
  git clone https://github.com/GiornoGaming/giochi
  cd giochi
  git clone https://github.com/GiornoGaming/<NomeGioco>
  ```
- **Accessi.** Collaboratori fidati: accesso in scrittura, rami nel repository, blocchi LFS. Community: fork e PR. Tutti entrano in `main` solo con una PR a controlli verdi; la unisce l'utente.
- **Rami.** Un ramo per lavoro; l'unione in `main` con il messaggio "Unione di <ramo>: …" (come in `studio`). Lavori in parallelo in worktree.
- **Dati di macchina.** Ognuno ha i suoi `CLAUDE.local.md`, `_tools/macchina.json`, `.mcp.json` (modelli `*.esempio.*`), fuori da git.

## 3. Licenze
- **Codice: MIT.** **Asset e documenti nostri: CC BY 4.0**, attribuzione "GiornoGaming e contributori". CC BY-SA e GPL no: non si combinano con i contenuti di Unreal.
- **Contributi: DCO 1.1.** Ogni commit porta `Signed-off-by` (`git commit -s`); l'app DCO di GitHub blocca le PR senza firma. `CONTRIBUTING.md` dice che contributi e nome utente GitHub possono comparire nelle dirette e nei video.
- **Asset di terzi.** Fab Standard (anche gratuiti, anche Megascans), Starter Content e Mannequin di Epic **mai in un repository pubblico** né come file scaricabile sul sito. Si elencano in `00_design/TERZI.md` (nome, link, licenza, versione, cartella di destinazione in `Content/`, chi li usa) e ognuno li scarica a parte; le loro cartelle stanno nel `.gitignore` del gioco. Una modifica a un asset di terzi si salva in `Content/<Gioco>/`, ma se la base è Fab Standard resta fuori dal repository. Fab con licenza CC-BY: ammessi, con `ATTRIBUZIONI.md`. Progetti d'esempio di Epic: fuori finché non si rilegge l'EULA completo.
- **Asset generati.** Strumento, piano e data in `PROMPT_LOG.md` (concept) o nella PR (modelli). Tripo solo da piano a pagamento, privacy "Private"; i modelli del piano gratuito non si accettano. Gemini: termini del 23/03/2026, per utenti UE solo servizi a pagamento; immagini con SynthID. README e bacheca dichiarano "fatto con strumenti di IA".

## 4. Binari e LFS
- **Strada A:** sorgenti (`.blend`, `.uasset`, `.umap`, immagini a piena risoluzione) in GitHub LFS; budget di GitHub a 0 $ (oltre la quota LFS si blocca fino al primo del mese, nessun addebito). Quota gratuita: 10 GiB di spazio e 10 GiB di banda al mese, consumate anche da fork e Actions.
- **Versioni web della bacheca in git normale**, fuori da LFS (ultima regola del `.gitattributes` del gioco, `**/web/**`): la pubblicazione non consuma banda LFS. Stanno in `<gioco>/web/`, che ricalca i percorsi delle sorgenti (`web/01_concept/props/sedia_it02.jpg`), JPG a 1200 px. Le scrive `bacheca.py --web`, che `cancello.ps1` lancia solo a cancello verde.
- **Repository snello: solo ciò che serve a far girare e modificare il gioco** (deciso dall'utente il 2026-12-21; limite del controllo 3 GB, sul Faro si scende da 1,6 GB a meno di 100 MB). Dentro: `Content/<Gioco>/` delle scene pubblicate con ciò che usano, `Config/`, `.uproject`, modelli e texture pubblicati, script, un solo `.blend` per asset approvato (compresso, senza percorsi del PC), concept approvati a piena risoluzione, esiti `.md` e `.json` dei cancelli, versioni web. Fuori, solo sul disco: concept intermedi a piena risoluzione, immagini di lavoro e dei cancelli, grezzi dei generatori, WAV originali, personaggi e scene in prova che il gioco non usa, cartelle rigenerate di Unreal, build, contenuti di terzi, prove di Blender, `08_test/screenshot` e `ripristino`, video, `_inbox`, `00_design/riferimenti`, `06_audio/_scaricati`, `00_design/COSTI.csv`. Le regole generali stanno in `_template/_git/gitignore`; quelle del gioco si aggiungono al suo `.gitignore`. Niente si cancella dal disco.
- **Un asset nostro ricavato da un pacchetto Fab Standard resta di terzi**, anche rinominato, ritinto o tagliato: fuori dal repository, in `TERZI.md` e nel `.gitignore`. I file CC BY possono entrare solo con il credito in `ATTRIBUZIONI.md`.
- **Chi scarica il gioco trova i riferimenti e le nostre modifiche** (deciso dall'utente il 2026-12-21; vale per tutti i giochi, niente zip già pronti). `PREPARA.bat` nella cartella del gioco lancia `_tools/prepara.ps1`, che legge `00_design/da_scaricare.json`:
  - `dal_motore`: contenuti di Epic (manichino, Input, Third Person) copiati dall'Unreal installato di chi scarica. **I file di Epic non si modificano mai:** chi scarica riceve l'originale e la modifica sparisce (nel Faro il tasto E stava in `IMC_Default` e la lanterna non si accendeva). Tasti e impostazioni vanno in file del gioco (`IMC_Interfaccia`, il Blueprint figlio). `prepara.ps1 -Stato` elenca i file di Epic modificati;
  - `pacchetti`: nome, autore, link, anteprima, a cosa serve, qualità da scegliere, cartella e asset da controllare. Quelli che mancano finiscono in una pagina che si apre da sola. `progetto_intero` per i pacchetti che Fab dà come progetto;
  - `ricette`: script che rifanno in Unreal ciò che non possiamo pubblicare (asset ricavati da Fab Standard, animazioni convertite da quelle di Epic). Stanno in `07_progetti/unreal/ricette/` e girano con `_tools/ricette/esegui.py`; `comune/…` indica quelle in `_tools/ricette/`. Partono solo se manca ciò che creano;
  - prima di pubblicare si rifà la prova da zero in una cartella con i soli file del repository, e si gioca con **i tasti veri** (`gioca-finestra.ps1`): una prova che attiva le azioni da script non vede un tasto mancante;
  - `mappa`: alla fine Unreal elenca gli asset che la scena usa e che non ci sono. Prima di pubblicare l'elenco deve essere vuoto in una copia fatta con i soli file del repository.
  L'ID di un Megascans (es. `slxoejhp`) è nel nome dei file scaricati: distingue gli omonimi su Fab (14 "Rusty Metal Sheet"). In `Content/Python/init_unreal.py` va una copia di `_tools/ricette/avviso_unreal.py`: avvisa all'apertura del progetto se manca qualcosa. Una modifica a un asset di Fab si fa quindi **sempre con uno script**: a mano nell'editor non si può rifare da un altro PC.
- **Clone leggero** per chi collabora: `GIT_LFS_SKIP_SMUDGE=1`, poi `git lfs pull --include "<file dell'asset>"` (script `_tools/clona-gioco.ps1` da costruire).
- **File non unibili.** Fork: un proprietario per asset, con la issue "Prendo in carico: <codice>". Fidati: `lockable` in `.gitattributes` e `git lfs lock` (da provare su GitHub e nel plugin Git di Unreal 5.9). Livelli con One File Per Actor.
- **Strada B, solo se la banda non basta:** spazio LFS su Cloudflare R2 con un servizio ponte in `.lfsconfig`, provato prima su un repository di test. Pacchetti dati di GitHub solo con ok (regola 6).

## 5. Pull request
- **Modelli** in `.github/PULL_REQUEST_TEMPLATE/`: `asset.md` (codice da `ASSET_LIST.md`, passaggio, issue "in carico", strumento e piano, fonte e licenza dei file, triangoli contro il budget; allegati: esito del cancello in `08_test/cancelli/`, immagini del confronto), `codice.md` (cosa cambia, come si prova, se tocca `Source/`, `Plugins/`, `Config/`, `.uproject`; esito del collaudo), `documento.md` (scheda o regola toccata e perché). Una PR, una cosa; unione con squash.
- **Controlli già scritti** (si lanciano a mano o dal workflow; ognuno ha `--prova` con caso buono e cattivo, dentro `prova_controlli.ps1`):
  - `_tools/controlli/segreti.py <repository>`: file privati (`CLAUDE.local.md`, `macchina.json`, `.mcp.json`, `.env`, chiavi, `COSTI.csv`), chiavi e token, email non private, percorsi di una macchina, **anche dentro i binari** (`.blend`, `.fbx`, `.uasset`, immagini). I binari si puliscono con `_tools/pulisci_binari.py <repository> --applica`, sulla copia da pubblicare e dopo l'ultimo salvataggio, poi si riaprono in Blender e Unreal. Ammessi i percorsi di sistema e d'esempio; una riga con `segreti: ok` si salta (solo casi di prova);
  - `_tools/controlli/licenze.py <gioco>`: licenze, `ATTRIBUZIONI.md` e `TERZI.md` presenti; contenuti di terzi (Fab, Megascans, Starter Content, Mannequin, file e cartelle di `TERZI.md`, file che un `FONTI_LICENZE*.md` dà come Fab Standard) bloccati; CC BY senza credito in `ATTRIBUZIONI.md` bloccati; voci di `TERZI.md` assenti dal `.gitignore` segnalate;
  - `_tools/controlli/lfs_peso.py <repository> [--limite-gb 3]`: binari fuori da LFS, versioni web in LFS, file oltre 100 MB fuori da LFS o 2 GB in LFS, LFS oltre il limite. Funziona anche su un checkout senza LFS.
  Guardano i file che andrebbero su GitHub (`git ls-files -co --exclude-standard`); codice 0 verde, 1 rosso, 2 errore.
  - `_tools/controlli/proposta.py <repository> [--da <commit>]`: tutti insieme, più nomi dei file e firma dei commit (DCO). È quello che gira su GitHub.
- **Controlli in Actions:** ogni gioco ha `.github/workflows/controlli.yml` (dal template), che usa l'azione comune `.github/actions/controlli` di `giochi`: nomi, segreti, licenze, peso, firma. Di LFS scarica solo i file cambiati dalla proposta. In `giochi`, `prove.yml` lancia le prove degli strumenti in Python. Finché `giochi` è privato va acceso Settings › Actions › General › Access › "Accessible from repositories in the organization". Le azioni esterne si fissano al commit. **Da costruire:** `struttura`, `cancello`, `mesh` (Blender 5.3.1 senza interfaccia, sempre con `--disable-autoexec`), `markdown`, `in-carico`; `prova_controlli.ps1` per intero vuole Blender e resta in locale. Restano in locale, con esito allegato: tutto ciò che vuole Unreal, le prove a schermo, i revisori.
- **Sicurezza.**
  1. Le PR dai fork girano con `pull_request`, senza segreti. Mai `pull_request_target` con il codice della PR. La pubblicazione gira solo con `push` su `main`, nell'ambiente `produzione`.
  2. Blender sempre con `--disable-autoexec`; "Auto Run Python Scripts" spento.
  3. `Source/`, `Plugins/`, `*.uproject`, `Config/`, `_tools/`, `.github/`, `.claude/`, `CLAUDE.md`: li rivede solo l'utente (CODEOWNERS), letti nella pagina della PR **prima** del checkout. Un `CLAUDE.md` o una skill da una PR diventano istruzioni per Claude.
- **Ruleset su `main`:** PR obbligatoria, controlli verdi, revisione del proprietario del codice per le parti sensibili, niente push forzati né cancellazioni, storia lineare. `GiornoGaming` è un'organizzazione: coda di unione e CODEOWNERS per squadre disponibili nei repository pubblici.

## 6. Bacheca pubblica
- `python _tools/bacheca.py <gioco> --pubblica <uscita>` a ogni unione su `main`. Legge le immagini solo da `web/` (le sorgenti possono essere puntatori LFS), lascia fuori la vista dei costi e i report di `08_test/report`, elenca le immagini senza versione web. Contiene: stato, diario, decisioni, iterazioni dei concept con quelle scartate e il motivo, per ogni asset concept, tavola, viste fisse del modello (fronte, lato, retro, 3/4, stessa camera e luce del foglio di confronto), grigio e texture, catture in gioco, numeri del cancello, licenza, strumenti usati, chi ha contribuito (nome utente GitHub, mai l'email), chi l'ha in carico.
- **Prima schermata per il pubblico** (approvata dall'utente il 2026-12-21): immagine del gioco, storia in parole semplici, "Dal disegno al gioco", cosa c'è già e cosa è in lavorazione, come si partecipa. Tema scuro con i colori del canale, scritte bianche sull'arancione, niente gergo di pipeline nei menu. I testi stanno in `00_design/vetrina.json` (campi in `CONVENZIONI.md`, "Vetrina del gioco"); la panoramica tecnica resta in "Dietro le quinte". Codice in `_tools/bacheca_vetrina.py`; la bacheca locale non cambia.
- **Nome del gioco in alto = menu per cambiare gioco** (richiesta dell'utente del 2026-12-22): `--elenco <file.json>` con nome e indirizzo di ogni gioco, preparato da `game-sito/genera.py` a partire da `giochi.json`. Un gioco aggiunto lì compare da solo nel menu di tutti gli altri. Un pezzo aperto dal menu o dalle carte si vede da solo, non in mezzo all'elenco.
- **Logo e font del canale non stanno in `giochi` né nei giochi**: li tiene `game-sito` nella cartella `comune/` (`logo.svg`, `marchio.svg`, `Geist-Bold.ttf`, `Geist-Medium.ttf`, `GeistMono-Regular.ttf`) e la bacheca li usa con `--comune ../comune`. Senza, scrive il nome del canale con il carattere di sistema.
- **Crediti e soldi solo in `00_design/COSTI.csv`** (decisione dell'utente del 2026-12-17). `DIARIO.md`, `DECISIONI.md`, `STATO.md`, `GDD.md`, `STYLE_BIBLE.md` e `01_concept/PROMPT_LOG.md` dicono cosa si è fatto e con quale strumento e piano (es. "Tripo, piano Pro"), mai quanti crediti, dollari o euro si sono spesi: quei documenti vanno nella bacheca pubblica, `COSTI.csv` no. `bacheca.py --pubblica` elenca le righe che li nominano ancora.
- Catture in gioco: `08_test/screenshot/` resta fuori dal repository; la bacheca pubblica le prende da `web/08_test/screenshot/`.
- Non contiene: `COSTI.csv` in nessuna forma, `_inbox`, riferimenti di terzi, immagini del negozio Fab, percorsi locali.
- **Niente visore 3D né GLB** nella bacheca pubblica. Il visore three.js (`_sandbox/Faro/08_test/visore_threejs/`) resta per le revisioni locali.

## 7. Sito `game.giornogaming.it`
- **Gli attuali Worker di Cloudflare non si toccano mai** (regola dell'utente del 2026-12-21: ci gira il suo sito). Né a mano, né da script, né dal pannello: niente modifiche, cancellazioni, rinomine, rollback, variabili o indirizzi di un Worker che non sia `game-sito`; niente modifiche a DNS e route già esistenti di `giornogaming.it`; mai le impostazioni che valgono per tutti i Worker (es. "Protect all Workers"). Se un passo ne richiede una, ci si ferma e si chiede. In `game-sito` lo garantisce `protezione.py`, prima di ogni pubblicazione.
- **Cloudflare Workers con asset statici**, sottodominio collegato come Custom Domain dal pannello (record DNS e certificato li crea Cloudflare; non creare un CNAME a mano). Limiti gratuiti: asset statici illimitati, 20.000 file per versione, 25 MiB per file.
- **Struttura:** `/` indice dei giochi, `/partecipa/` guida per la community (`game-sito/partecipa.py`; canali e testi di Discord in `_docs/DISCORD.md`, invito in `game-sito/contatti.json`), `/<gioco>/` bacheca (minuscolo), `/<gioco>/img/`, `404.html`.
- **Pubblicazione da `game-sito`:** si lancia **solo a mano**, quando lo chiede l'utente (pulsante "Run workflow" con `online`, oppure `gh workflow run pubblica.yml -f online=true`). Niente aggiornamento notturno né automatico alle unioni (deciso dall'utente il 2026-12-22). Checkout di `game-sito`, di `giochi` all'etichetta del metodo, di ogni gioco senza LFS; `bacheca.py --pubblica <uscita> --comune ../comune`; controlli su link, pesi e percorsi; `cloudflare/wrangler-action@v4`. Finché i giochi sono privati serve `LETTURA_TOKEN` (a grana fine, sola lettura di `giochi` e dei giochi). Al primo giro il Worker non ha nessun indirizzo pubblico (`workers_dev = false`): si protegge con Cloudflare Access, poi si accende.
- **Se fallisce** resta online la versione precedente; il workflow apre una issue. **Rollback:** Cloudflare › Workers & Pages › `game-sito` › Deployments › Rollback, oppure `npx wrangler rollback <id>`.
- **Segreti**, solo nell'ambiente `produzione` di `game-sito` limitato a `main` (con GitHub gratuito gli ambienti esistono solo nei repository pubblici: finché `game-sito` è privato stanno nei segreti del repository, e si spostano prima di renderlo pubblico): `CLOUDFLARE_API_TOKEN` (modello "Edit Cloudflare Workers", solo l'account, **senza permessi sul dominio**: l'indirizzo lo collega l'utente dal pannello; con scadenza) e `CLOUDFLARE_ACCOUNT_ID`. Nei giochi solo `SITO_DISPATCH_TOKEN` (token a grana fine limitato a `game-sito`). Token, DNS e segreti li crea l'utente, mai in diretta.

## 8. Dirette
- **Si mostra:** chat, Blender e Unreal al lavoro, prove annunciate (`metodo/12_collaudo.md`), bacheca, PR della community lette su GitHub, esiti dei cancelli.
- **Mai a schermo:** `CLAUDE.local.md`, `_tools/macchina.json`, `.mcp.json`, `.env`, file delle chiavi, variabili d'ambiente; pannelli di Cloudflare, GitHub (Settings, Billing, segreti, token), Google AI Studio, Tripo, email, gestore di password; login di `gh` e di ogni servizio; il primo checkout di una PR che tocca le parti sensibili.
- **Come:** OBS con cattura per finestra, mai lo schermo intero; ritardo di 20–30 secondi; in diretta Claude non stampa né legge ad alta voce i file privati.
- **Apertura e chiusura** con `_tools/diretta.ps1 -Apri|-Chiudi` (da costruire): pull, stato, PR aperte, asset in carico, ramo `diretta/AAAA-MM-GG`; alla chiusura cancello, bacheca, riga in `DIARIO.md`, commit, PR, pubblicazione.

### Fine diretta: "aggiorna tutto"
Deciso dall'utente il 2026-12-22: alla fine di ogni sessione in diretta chiede di aggiornare tutto. Quella richiesta vale come ok per questi passi, in quest'ordine:
1. **Documenti del gioco:** `STATO.md`, `DIARIO.md`, `DECISIONI.md`, `VOTO_CHAT.md`, `vetrina.json`; poi `bacheca.py <gioco> --web`.
2. **GitHub:** `controlli/proposta.py` verde, commit firmato su un ramo, push e PR. La unisce l'utente.
3. **Sito:** dopo l'unione, `gh workflow run pubblica.yml -R GiornoGaming/game-sito -f online=true`, poi si controlla la pagina online. Mai prima che la PR sia unita: il sito legge `main`.
4. **Discord**, dal Chrome dell'utente, nella sezione del progetto: `📢┃annunci` (cosa è cambiato e prossimo passo, con un'immagine), `🎨┃concept` (disegni nuovi, con lo strumento usato), `📸┃media` (catture e video), `💬┃generale` (domande aperte). Si scrive solo dove c'è qualcosa di nuovo e prima si leggono le risposte ai post precedenti. Regole di stile in `DISCORD.md`.
5. **Resoconto** in chat: cosa è online, i link, cosa resta all'utente.

Mai: `@everyone`, link che chi legge non può aprire, spoiler del finale o della trama, date di dirette non dette dall'utente. Restano da chiedere ogni volta: rendere pubblico un repository, togliere una protezione, creare, cambiare o cancellare canali.

## 9. Passi per la prima bacheca online
Prova con una copia ripulita del Faro in due repository **privati**, `FaroProva` e `game-sito`; pubblici solo dopo il collaudo.
1. Utente: email privata attiva sull'account personale (GitHub › Settings › Emails).
2. ~~Claude: template del gioco e etichetta del metodo~~ fatto il 2026-12-17 (`metodo-2026.12.1`).
3. ~~Claude: `bacheca.py --pubblica`, versioni web, controlli `segreti`, `licenze`, `lfs-peso`~~ fatto il 2026-12-17 (prova sul Faro: 158 immagini, 11 MB di versioni web).
4. ~~Claude: copia ripulita del Faro~~ fatto il 2026-12-17 in `_sandbox/FaroProva/`: 1,5 GB in LFS, 33 MB in git, tre controlli verdi. Esiti dei cancelli con percorsi relativi dal 2026-12-17 (`_tools/percorsi.py`). Prima del repository vero: licenze "da verificare" di `TERZI.md` rilette a mano.
5. ~~I due repository privati, con il primo push~~ fatto il 2026-12-21, riscaricati e confrontati: identici. Prima del push vanno tolti percorsi del PC e nome utente anche dai binari (FBX, `.blend`, `.uasset`): dal 2026-12-21 li trova `segreti.py` e li toglie `_tools/pulisci_binari.py`.
6. Claude: workflow dei controlli e di pubblicazione, preparati il 2026-12-21 (tre PR). La pubblicazione parte solo dal pulsante finché non è provata.
7. Utente: budget GitHub a 0 $, token Cloudflare, ambiente `produzione`, segreti.
8. Claude: primo deploy su `game-sito.<account>.workers.dev`.
9. Utente: Custom Domain `game.giornogaming.it`.
10. Insieme: collaudo (HTTPS, bacheca, PR con errore che diventa rossa, deploy rotto che lascia online la versione precedente, rollback).
11. Utente: rilettura di licenze e `TERZI.md`, poi repository pubblici, app DCO, ruleset.
12. Collegamenti dall'app del canale (`src/config.ts`, chiave `gamesUrl`) e dal sito giornogaming.it, nelle loro chat.

Studio completo con fonti, numeri e alternative: `_docs/ricerca/pubblicazione/2026-12-17_repository_pubblici_e_sito.html` (solo in locale).
