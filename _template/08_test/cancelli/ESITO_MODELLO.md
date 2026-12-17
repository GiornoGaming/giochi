# Esito di un cancello — modello

L'esito lo scrive `_tools/cancello.ps1 -Gioco <cartella> -Asset <nome> -Passaggio <nome>` in questo formato, come `<asset>_<passaggio>.md` in questa cartella. I controlli che non hanno ancora uno script si passano con `-AMano 'Controllo|valore|si'`. Questo modello serve solo se lo script non si può usare.

| | |
|---|---|
| **Asset** | |
| **Passaggio** | modellazione / UV e texture / rig / animazione / interazione / scena / collaudo |
| **Data** | |
| **Esito** | verde / rosso |
| **Giri di correzione** | |
| **Bocciature dell'utente** | |

## Controlli

| Controllo (dalla scheda del passaggio) | Come è stato fatto | Valore | Passa |
|---|---|---|---|
| | script (quale) / a mano | | sì / no |

## Non verificato
Cosa la scheda chiede e non è stato possibile controllare, e perché.

## Allegati
Fogli di immagini, sequenze, log: percorsi relativi.

Dopo: aggiorna `STATO.md`. La riga in `00_design/COSTI.csv` la aggiunge `cancello.ps1` quando il cancello è verde; a mano solo se l'esito è scritto a mano.
