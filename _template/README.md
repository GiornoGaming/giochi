# __NOME_GIOCO__

Un gioco fatto in diretta per la serie YouTube **"Creo il mio gioco in IA"** di GiornoGaming. Si costruisce passo passo, con un metodo scritto e controlli automatici, insieme alla community.

- **Bacheca del gioco** (stato, concept, asset, iterazioni): https://game.giornogaming.it/__SLUG__/
- **Metodo comune** (regole, schede, strumenti): [`GiornoGaming/giochi`](https://github.com/GiornoGaming/giochi). Questo gioco è stato provato con la versione scritta in `METODO.txt`.
- **Dove siamo:** `STATO.md`. **Perché si è deciso così:** `00_design/DECISIONI.md`. **Cronaca:** `DIARIO.md`.

## Provarlo
1. Installa [Unreal Engine](https://www.unrealengine.com/) e [Git LFS](https://git-lfs.com), poi clona `giochi` e, dentro, questo repository (`CONTRIBUTING.md`).
2. Doppio clic su `PREPARA.bat`: ti dice quali pacchetti gratuiti prendere su Fab, con anteprima e link.
3. Presi i pacchetti, rilancia `PREPARA.bat`: rifà da solo le nostre modifiche. Quando dice "Tutto pronto", apri il progetto e premi Play.

## Partecipare
Leggi [`CONTRIBUTING.md`](CONTRIBUTING.md). In breve:
1. clona `giochi` e, dentro, questo repository;
2. apri o prendi una issue "Prendo in carico: <asset>";
3. lavora su un ramo con i **tuoi** strumenti e le **tue** chiavi;
4. chiudi il passaggio con il cancello (`_tools/cancello.ps1`) e apri una PR con l'esito allegato, firmando i commit (`git commit -s`).

## Fatto con l'IA
Parte di concept, modelli e testi è fatta con strumenti di intelligenza artificiale (per esempio Nano Banana per i concept, Tripo per i modelli), poi lavorata a mano: retopologia, UV, texture, rig, scelte. Strumento, piano e data di ogni asset sono in `01_concept/PROMPT_LOG.md` e nelle PR.

## Licenze
- **Codice:** MIT (`LICENSE`).
- **Asset e documenti:** CC BY 4.0 (`LICENSE-ASSETS`). Puoi riusarli anche in un tuo gioco, citando "__NOME_GIOCO__ di GiornoGaming e contributori".
- **Asset di terzi:** quelli non ridistribuibili non sono qui e si scaricano a parte (`00_design/TERZI.md`); quelli con licenza aperta sono in `ATTRIBUZIONI.md`.
- **Contributi:** sotto le stesse licenze, con la firma DCO (`CONTRIBUTING.md`).

Unreal Engine e i contenuti di Epic sono soggetti all'EULA di Unreal Engine.
