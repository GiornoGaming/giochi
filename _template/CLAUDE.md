# __NOME_GIOCO__

Regole comuni in `../CLAUDE.md`, metodo in `../_docs/`. Qui solo ciò che vale per questo gioco.

Se il gioco ha un suo repository, è clonato dentro la cartella madre (`giochi`) e la versione del metodo con cui è provato sta in `METODO.txt`. Licenze, PR e bacheca pubblica: `../_docs/PUBBLICAZIONE.md`.

## Stato
In `STATO.md`: fase, ultimo passaggio approvato, prossimo, asset. La cronaca va in `DIARIO.md`. Creato: __DATA__.

Prima schermata della bacheca pubblica: `00_design/vetrina.json`, in parole semplici; si aggiorna quando un pezzo entra nel gioco (`../_docs/CONVENZIONI.md`, "Vetrina del gioco").

Costi e tempi per asset e passaggio: una riga in `00_design/COSTI.csv` a ogni cancello chiuso. Il file resta solo in locale: è nel `.gitignore` del gioco e non va mai nella bacheca pubblica (`../_docs/PUBBLICAZIONE.md`).

## Il gioco in due frasi
_da scrivere_

## Cartelle
| Cartella | Contenuto |
|---|---|
| `00_design` | GDD, decisioni, lista asset |
| `01_concept` | Style bible, registro prompt, concept approvati |
| `02_modelli` | Modelli pubblicati, pronti per Unreal |
| `03_texture` | Texture e materiali pubblicati |
| `04_rig` | Rig e scheletri pubblicati |
| `05_animazioni` | Mocap grezzo e clip pubblicate |
| `06_audio` | Musica, effetti, voce |
| `07_progetti` | File di lavoro: Blender, Substance, Unreal |
| `08_test` | Scene e livelli di prova, esiti dei cancelli, report delle prove (`report/`) |
| `09_delivery` | Build, trailer, materiale store e stampa |
| `_reference` | Reference da seguire per questo gioco: immagini, link e cosa si prende da ognuna (`SCHEDA.md`). Solo in locale |
| `_inbox` | File passati in chat, con data, e il loro `INDICE.md` |
| `bacheca` | Vista d'insieme generata da `_tools/bacheca.ps1`: non si modifica a mano, non va nel repository |
| `.github` | Modelli di PR e `CODEOWNERS`, per il repository pubblico |

## Regole specifiche
_nessuna per ora_
