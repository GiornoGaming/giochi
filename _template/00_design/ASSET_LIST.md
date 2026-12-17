# Lista asset — __NOME_GIOCO__

Ogni asset entra qui prima di essere prodotto. I cancelli (`../../_docs/harness/CANCELLI.md`) leggono queste colonne.

| Asset | Cartella | Concept | Categoria | Livello | Scopo nel gioco | Budget (tris / texture) | Superficie | Base cercata | Metodo | Passaggio | Ok dell'utente |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | snake_case, es. `sedia` | prefisso dei concept, se diverso dalla cartella | personaggio / ambiente / prop | contorno / principale / in serie | | | texture / solo shader | dove si è cercato e cosa si è trovato (regola 18) | script / generatore / scansione / libreria / Fab | ultimo cancello chiuso | — / concept / blocco / **approvato** (modello e texture) |

- **Livello:** decide quanti stop ha l'utente e quando. Se manca vale "contorno".
- **Ok dell'utente:** senza "approvato" niente rig e niente Unreal (regola 16).
- **Base cercata:** obbligatoria prima di costruire da zero.
- **Cartella e Concept:** dicono alla bacheca dove trovare le immagini dell'asset (`_docs/CONVENZIONI.md`, "Immagini di un asset per la bacheca").
