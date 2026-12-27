# Convenzioni

## Nomi
- Cartella gioco: `PascalCase`, senza spazi (`TorreDelBottino`).
- File fuori da Unreal: `snake_case` minuscolo, niente accenti.
- File di lavoro: versione a tre cifre — `sgabello_v003.blend`. Mai `finale`, `nuovo`, `ok2`.
- File pubblicati: senza versione, è sempre l'ultima approvata — `SM_Sgabello.fbx`.
- Concept e tavole: `<soggetto>_<variante>_it##.png` — `guardia_fronte_it02.png`. Ogni giro di generazione tenuto è un'iterazione: `_it01`, `_it02`… non si sovrascrivono e non si saltano numeri. Lo scarto resta su disco con il suo motivo in `PROMPT_LOG.md`. `_v###` vale solo per i file di lavoro; i concept già salvati con `_v###` restano così e la bacheca li legge come iterazioni.
- Cartella dell'asset: un nome `snake_case` (`guardiano_p2`, `sedia`), scritto nella colonna `Cartella` di `ASSET_LIST.md`. È lo stesso nome in `07_progetti/<software>/.../<cartella>/`, in `02_modelli/.../<cartella>/` e in `08_test/screenshot/<cartella>/`.

## Immagini di un asset per la bacheca
La bacheca del gioco (`_tools/bacheca.ps1`, sotto) trova le immagini solo in questi posti:

| Riga della scheda | Dove | Come |
|---|---|---|
| Concept | `01_concept/**/<prefisso>_*.png` (sottocartelle: `personaggi`, `ambienti`, `props`, `gameplay` per schemi e flussi di gioco, `ui`, `esplorazione`) | `<prefisso>` dalla colonna `Concept` di `ASSET_LIST.md`; se manca vale la `Cartella`. Esclusi i nomi con `tavola` o `fasc` |
| Tavola e fascicolo | stessi file, con `tavola` o `fasc` nel nome | una fila per variante, iterazioni in ordine |
| Render | `07_progetti/blender/**/<cartella>/render/` e, nella cartella dell'asset, `foglio_*` e `confronto_*` | gli ultimi otto per data |
| In gioco | `08_test/screenshot/<cartella>/` e `08_test/screenshot/<cartella>_*` | gli ultimi otto per data |
| Cancello | `08_test/cancelli/<Asset>_<passaggio>.md` | l'esito più recente |

Analisi e prove intermedie (`_analisi/`, `_giro/`, `_pose/`) non vanno in bacheca. `Cartella` e `Concept` accettano più nomi separati da virgola.

## Vetrina del gioco
`00_design/vetrina.json` è la prima schermata della bacheca pubblica: parla a chi arriva dal canale, quindi parole semplici, niente codici né passaggi della pipeline. La scrive Claude quando il concept è approvato e la aggiorna quando un pezzo entra nel gioco; i testi li rilegge l'utente prima di pubblicare.
- `nome`, `tag` (etichetta breve, es. `/prova generale`), `frase` (una riga), `racconto` (poche righe), `repository` (indirizzo GitHub, solo quando è pubblico).
- `copertina`: cattura vera del gioco appena c'è, prima il concept approvato. `disegno` e `in_gioco`: lo stesso posto come concept e nel gioco; il confronto compare solo se ci sono entrambi.
- `fatto` e `in_corso`: elenchi di `{"nome", "testo", "asset", "immagine"}`; `asset` è il codice di `ASSET_LIST.md` e collega la scheda.
- Un'immagine è un percorso relativo al gioco, oppure `{"file", "ritaglio": [sinistra, alto, destra, basso], "posizione": "50% 100%"}`: il ritaglio è in pixel sulla versione web e serve a togliere la barra del titolo dalle catture.
- `bacheca.py --pubblica` elenca i campi da completare; una vetrina assente o rotta non ferma la pagina.

## Bacheca del gioco
- `_tools/bacheca.ps1 -Gioco <cartella>` scrive `<Gioco>/bacheca/index.html` con le immagini ridotte (1200 px, JPG) in `bacheca/img/`. La lancia da sola `_tools/cancello.ps1` alla fine di ogni cancello.
- Si rigenera e non si tocca a mano. È statica e pubblicabile: niente percorsi assoluti, niente dati di macchina, solo file del gioco.
- È una dashboard con il menu a sinistra, pensata per diventare il sito del gioco: **Panoramica** (stato, contatori, avanzamento per categoria e passaggio, cosa aspetta l'utente, ultimi cancelli); **Progetto** (`GDD.md`, `01_concept/STYLE_BIBLE.md` con le immagini di `_bibbia/`, `DECISIONI.md`, `DIARIO.md`, report di `08_test/report/`); **Concept** (una vista per sottocartella di `01_concept/`: personaggi, ambienti, props, gameplay, ui, esplorazione; le immagini si raggruppano per asset secondo la colonna `Concept` e mostrano l'esito di `PROMPT_LOG.md`); **Produzione** (asset raggruppati per categoria: personaggi, ambienti, prop, interfaccia, audio, effetti); **Gameplay e livelli** (azioni da `08_test/cancelli/azione_*`, livelli da `08_test/cancelli/scena_*`); **Qualità** (tutti i cancelli, `00_design/COSTI.csv`). Ricerca degli asset in cima al menu.
- **Crediti e soldi solo in `00_design/COSTI.csv`** (decisione dell'utente del 2026-12-17). `DIARIO.md`, `DECISIONI.md`, `STATO.md`, `GDD.md`, `STYLE_BIBLE.md` e `01_concept/PROMPT_LOG.md` dicono cosa si è fatto e con quale strumento e piano (es. "Tripo, piano Pro"), mai quanti crediti, dollari o euro si sono spesi: quei documenti vanno nella bacheca pubblica, `COSTI.csv` no. `bacheca.py --pubblica` elenca le righe che li nominano ancora.
- La categoria viene dalla colonna `Categoria` di `ASSET_LIST.md`; se manca, dal prefisso del codice (`SK_` personaggio, `SM_` prop, `L_` ambiente, `WBP_` interfaccia). I percorsi assoluti trovati nei testi diventano "[percorso locale]".
- Fonti: `STATO.md` (tabella "Asset": la prima colonna porta il codice dell'asset tra apici inversi, es. `` `SK_GuardianoP2` Guardiano P2.0 ``), `00_design/ASSET_LIST.md`, `08_test/cancelli/` e le immagini della tabella sopra. Quando le due liste non concordano la bacheca lo scrive sulla scheda e non sceglie.

## Inbox del gioco
Ogni immagine o file che l'utente passa in chat per un gioco si salva in `<Gioco>/_inbox/` prima di usarlo:
- Nome: `AAAA-MM-GG_<descrizione>.<estensione>`, `snake_case` (`2026-12-16_riferimento_cappotto.jpg`).
- Una riga in `_inbox/INDICE.md`: data, file, da dove arriva, cosa è, dove è finito.
- Il file non si sposta: se diventa un riferimento o un concept, se ne fa una copia nel posto giusto (regola 1) e la colonna "Dove è finito" lo dice.
- Se l'immagine è solo incollata in chat e non esiste come file su disco, si chiede all'utente di salvarla in `_inbox/` o di trascinarla dal disco: un'immagine che non sta su disco non entra nella pipeline.

## Reference
Deciso dall'utente il 2026-12-26: ciò che trova online e gli piace non si deve perdere.

**Due posti.**
- `_reference/` nella cartella madre: la bibbia comune a tutti i giochi. `tipi/<nome>/` per il genere di gioco o di mondo (`looter_shooter_cittadino_notturno`), `elementi/<nome>/` per una cosa sola che piace (`atmosfera`, `animazioni`).
- `<Gioco>/_reference/`: le reference da seguire per quel gioco. Nei giochi creati prima del 2026-12-26 è `00_design/riferimenti/`.

**Quando l'utente ne manda una:**
1. Tipo o elemento lo dice l'utente. Se non lo dice, la reference si salva comunque sotto "Da smistare" in `_reference/INDICE.md` e glielo si chiede. Mai inventare una cartella; se ne esiste già una quasi uguale, si propone quella. Una cartella nuova si crea con la sua prima reference.
2. L'immagine si salva nella cartella come `AAAA-MM-GG_<descrizione>.<estensione>`, senza passare da `_inbox/`. Se è solo incollata in chat e non esiste come file, si chiede di salvarla o trascinarla dal disco.
3. Di un link si salvano indirizzo, titolo e autore, più un'immagine della pagina o un fotogramma: i link spariscono. Se la pagina non si apre, si tiene il link e lo si scrive.
4. Una voce in cima alla `SCHEDA.md` della cartella, con il modello qui sotto. "Cosa piace" riporta le parole dell'utente; se non l'ha detto si scrive "da chiedere", non si indovina.
5. Si aggiorna la riga della cartella in `_reference/INDICE.md`.

```
## <titolo breve>
![](AAAA-MM-GG_descrizione.jpg)
- Data:
- Link:
- Autore o gioco:
- Cosa piace:
- Vedi anche:
```

Se una reference vale per un tipo e per un elemento, il file sta in un posto solo e l'altra scheda la richiama in "Vedi anche".

**Quando nasce un gioco:** si guarda l'indice comune con l'utente, e quelle scelte si copiano nella `SCHEDA.md` del gioco con cosa si prende da ognuna. Prima di un concept si legge quella scheda.

**Limiti:** sono opere di altri. Si guardano per capire cosa funziona, non si copiano; non vanno mai in un repository, sul sito, nella bacheca o su Discord (lì solo il link).

## Report di una prova o di una ricerca
- Modello: `_template/08_test/report/report_modello.html` (titolo, data, cosa si è provato, esito, numeri, immagini, decisioni aperte).
- Una prova di un gioco: `<Gioco>/08_test/report/AAAA-MM-GG_<argomento>.html`, immagini in `08_test/report/img/<argomento>/`. Una ricerca: `_docs/ricerca/<argomento>/` (solo in locale, regola 10).
- Percorsi relativi e immagini accanto, come la bacheca: si deve poter pubblicare così com'è.

## Percorsi nei documenti e negli script
- Nessun percorso di una macchina nei file del repository: niente lettere di disco, cartelle utente, download.
- `<RADICE>` nelle istruzioni d'uso è la cartella dove si è clonato il repository (quella con `CLAUDE.md`). Claude la sostituisce con il percorso vero prima di lanciare il comando.
- Programmi e cartelle esterne si leggono da `_tools/macchina.json` (fuori da git); nei documenti si citano con il nome della voce, es. `<strumenti_esterni>`.
- Esiti scritti dagli strumenti (`mesh.py`, `controllo_pezzo.py`, collaudo delle azioni e delle scene, esiti dell'interfaccia): percorsi relativi alla cartella del gioco, con `_tools/percorsi.py` (`ripulisci`) prima di scrivere il JSON. Uno strumento nuovo che scrive un esito fa lo stesso.
- Chiavi: quelle di chi lavora, in una variabile d'ambiente o in un file fuori dal repository. Nessuna chiave di riserva.

## Work e publish
| Tipo | Dove | Esempio |
|---|---|---|
| Lavoro (sorgenti) | `07_progetti/<software>/<categoria>/<asset>/` | `07_progetti/blender/props/sgabello/sgabello_v003.blend` |
| Pubblicato | `02_modelli`, `03_texture`, `05_animazioni` | `02_modelli/props/sgabello/SM_Sgabello.fbx` |

Unreal importa solo dal pubblicato.

## Unità ed export
- 1 unità Unreal = 1 cm. In Blender: Unit System Metric, Unit Scale 1.0, export FBX con scala applicata.
- Assi Unreal: Z in alto, X in avanti. Export FBX da Blender: Forward `-Y`, Up `Z`.
- Pivot: alla base per gli oggetti appoggiati, al centro per quelli impugnati.
- Trasformazioni applicate (scale 1, rotazione 0) prima dell'export.
- Texture: potenze di 2 (1024, 2048, 4096), PNG o TGA. Normal map formato DirectX (canale verde invertito rispetto a Blender/OpenGL).
- Packing consigliato: `ORM` = Occlusion (R), Roughness (G), Metallic (B) in una sola texture.

## Prefissi Unreal (convenzione Epic)
Schema: `Prefisso_NomeAsset_Descrittore_Variante`

| Asset | Prefisso | Asset | Prefisso |
|---|---|---|---|
| Static Mesh | `SM_` | Blueprint | `BP_` |
| Skeletal Mesh | `SK_` | Widget Blueprint | `WBP_` |
| Skeleton | `SKEL_` | Animation Blueprint | `ABP_` |
| Physics Asset | `PHYS_` | Actor Component | `AC_` |
| Texture | `T_` | Blueprint Interface | `BI_` |
| Material | `M_` | Enum / Struct | `E_` / `F_` |
| Material Instance | `MI_` | Data Table | `DT_` |
| Post Process Material | `PPM_` | Niagara System / Emitter | `FXS_` / `FXE_` |
| Physics Material | `PM_` | Anim Sequence / Montage | `AS_` / `AM_` |
| HDRI | `HDR_` | Blend Space | `BS_` |
| Control Rig | `Rig_` | Level Sequence | `LS_` |

Suffissi texture: `_BC` base color, `_N` normal, `_ORM` occlusion/roughness/metallic, `_E` emissive.

## Cartella Content di Unreal
Tutto sotto `Content/<NomeGioco>/`, organizzato per entità e non per tipo:

```
Content/<NomeGioco>/
  Core/          game mode, controller, dati comuni
  Characters/    un sottocartella per personaggio (mesh, materiali, animazioni insieme)
  Environment/   kit e props per zona
  Maps/          livelli
  UI/
  Audio/
  VFX/
  Developers/    prove personali, mai referenziate dal gioco
```

Asset di terze parti (Fab, Megascans, MetaHuman) restano nelle loro cartelle fuori da `Content/<NomeGioco>/`.
