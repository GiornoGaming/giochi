# 04 — UV e texture

Si legge quando il modello ha passato il controllo in grigio e va preparato per il colore. Sigle: [P n] provato nella prova n, [P tripo] prove Tripo Pro, [L] letto e mai provato, [L Stefan] dallo studio dei video di Stefan 3D AI (`_docs/ricerca/stefan/`), non ancora provato da noi, [I] ipotesi, NON PROVATA dove scritto.

## Ingressi richiesti
- Modello pulito e approvato nel controllo in grigio (scheda 03), con i confini di colore sugli edge loop.
- Tavola con le classi di colore (scheda 02) o, per gli organici, il fascicolo.
- Tipo in `ASSET_LIST.md`: "texture" (UV corrette) oppure "solo shader" (colore pieno, UV automatiche ammesse).
- Un asset scansionato o scaricato con UV e texture buone non passa di qui (vedi passo 9).

## Passi
1. **Materiali in Unreal, non in Blender.** Blender consegna forma, smussi, normali, UV e uno slot per materiale con il nome definitivo (`M_...`). Niente shader procedurali né bake di colore o materiale da Blender. Eccezioni: la cottura di normali e AO da un'alta (passo 13, in prova) e la ritinta di un prop da scansione (passo 9). Parallelo VFX: Blender è il reparto modeling, Unreal è lookdev e lighting.
   - **Il PBR si fa in Unreal, non in Substance Painter** (decisione dell'utente del 2026-12-16). Roughness, metallic e variazioni si costruiscono nei materiali di Unreal con impostazioni curate, sopra le texture nostre (colore piatto, normali e AO cotte) o sopra texture e materiali di Fab e Megascans (regola 18). Motivo: Substance è a pagamento e aggiunge un passaggio fuori dal motore; i materiali di Unreal si regolano dal vivo sulla luce vera del gioco. Dettaglio dei materiali di scena nella scheda 08, passo 9.
2. **UV degli organici da generatore: Smart UV di Tripo sul modello unito** (archivio: dal 2026-12-26 Tripo non si usa; le UV dei modelli locali si fanno in Blender e il metodo si fissa sul primo organico vero). Un oggetto solo (Tripo rifiuta i modelli a più oggetti; i pezzi restano staccati dentro lo stesso oggetto), pulito prima. All'import di un FBX Tripo chiede l'orientamento: da Blender arriva di lato e va ruotato di 90° sull'asse Y. 20 crediti, poi 3 rifacimenti gratuiti. Non triangola. [P tripo]

   | Metodo, stesso modello | Isole | Area usata |
   |---|---|---|
   | Tripo Smart UV sul pulito | 70 | 81% |
   | Smart UV Project di Blender (varie impostazioni) | 177-612 | 49-52% |
   | Cuciture su spigoli vivi più tagli sui loop | 143 | 73%, densità e angoli molto peggiori |
   | foil con cuciture riportate sui quad | 243 | 68%, isole stirate |
   Blender da solo spiana meglio ma fa più del doppio dei pezzi e usa metà della texture. [P tripo]
   - **Quattro Smart UV, si tiene il migliore** (dal 2026-12-16). Lo Smart UV dà tre rifacimenti gratuiti dopo il primo: si usano tutti e quattro e si tiene il layout con meno isole, più area usata e densità più uniforme. Motivo: Tripo ha rinnovato lo Smart UV il 18 settembre 2026 e i rifacimenti non costano. [L Stefan]
   - Le misure della tabella sono forse precedenti al nuovo Smart UV: si rifanno alla prima occasione (un prop e il guardiano del prompt 2).
   - **Cuciture a mano sulla P2.0 quando servono:** se nessuno dei quattro layout regge (isole spezzate sul viso, stiramenti su pezzi in vista), le cuciture si fanno a mano in Blender sui loop della P2.0, che a quad li ha puliti (circa mezz'ora per personaggio secondo Stefan). Mai foil (passo 3). [L Stefan]
3. **Mai foil su mesh a quad.** Sulle diagonali dei quad le cuciture si perdono. foil resta ammesso solo per pezzi irregolari a triangoli e mai su una mesh con UV già buone. [P tripo, P 4]
4. **UV delle forme dure: alla nascita, sulla forma.** Fianco in una striscia unica, tappi e coni a disco, sfere in due dischi, copie identiche sulla stessa isola, facce sepolte tolte; poi tutte le isole alla stessa scala (stessa densità di texel) e vicine per parte del corpo. Su torniti e scatole vince la UV costruita sulla forma. Le UV automatiche di Blender non si usano sui pezzi duri: frammentano e non ci si dipinge. [P 2, P 4]
5. **Regole di layout.**
   - Tagli dove non si vedono: interno di braccia e gambe, centro schiena, sotto. Un pezzo alla volta, isole raddrizzate, poi `Average Islands Scale`; margine 0,01. [L]
   - Densità di texel uniforme, controllata isola per isola (una media buona può nascondere un'isola schiacciata). Superfici grandi come muri e pavimenti in scala metrica, pronte per texture ripetibili.
   - Un atlante quadrato (1024 basta per i personaggi a pezzi duri). Prova con la scacchiera sul modello. [L]
   - **Metà simmetriche specchiate** dove non si vede la differenza (maniche, stivali, gambe, pezzi d'armatura): le due metà sulla stessa isola, il doppio di risoluzione a parità di atlante. Non sul viso né dove c'è una scritta o un dettaglio asimmetrico. [L Stefan]
   - **Atlas di scena:** gli oggetti di scena piccoli che stanno insieme (arredi di una stanza, prop di contorno) condividono un atlante, impacchettato con **UV Packer** (add-on gratuito di Blender, installazione approvata il 2026-12-16, non ancora installato). Meno materiali e meno draw call. [L Stefan]
6. **Cancello UV: automatico, senza stop dell'utente.** Controlla isole, area usata, stiramento, sovrapposizioni, isole rovesciate, niente fuori dal quadrato, densità. "UV approvate" della regola 3 vuol dire cancello UV verde. Le soglie nascono come avviso e diventano blocco dopo il primo asset vero; valori numerici: da definire.
7. **Texture piatta 1:1 sul layout UV, come export a parte** (regola 17). Si esporta l'immagine del layout UV e si dipinge su quella: tinte piatte prese dalla tavola o dal fascicolo (colore medio di ogni classe), senza luce né ombre dipinte. Colore di base dentro 30-243 sRGB, così resta illuminabile nel motore. [P 2, P tripo]
   - Colore per riempimento: ogni faccia riempie la sua isola con la tinta del pezzo, allargata di 2-4 pixel oltre il bordo contro le righe sulle giunzioni. [P 2]
   - Dettagli come geometria quando possibile (sopracciglia, bottoni, montatura). Dipinti solo i morbidi (viso, maglia), disegnati dentro l'isola da script o con Nano Banana a partire dal layout UV colorato per zone; si controllano sulla maschera delle isole.
   - Dove la mano è attaccata alla manica il colore della pelle si allarga dalla punta e si ferma sullo spigolo vivo del polsino. [P tripo]
   - Seconda mappa (emissione): stessa procedura con `texture_piatta.py` e `SOLO_FILE`, sulle stesse UV. [P 2]
8. **Niente texture di Tripo.** Si genera sempre senza texture. Il suo colore è una proiezione del concept: al più serve a scegliere la classe di una faccia. [P 5, P tripo]
9. **Le scansioni tengono le loro texture.** La regola 17 vale per gli asset fatti da noi. Uno scansionato non si rifà: al più si ritinta sulle UV originali (maschere da curvatura, altezza, occlusione). [P 4]
10. **Eccezione, NON PROVATA: proiezione da molte viste** per gli organici con UV difficili da fare a mano.
    - Si dipingono molte viste (circa 13) sui render del modello stesso, in grigio, e il risultato si cuoce sulle UV.
    - Resta vietato proiettare il concept o la tavola (la proiezione della tavola è stata provata e bocciata). [P 2]
    - Claude dice prima quando intende usarla e perché. Costo circa 13 immagini a pagamento per asset (circa 3,5 USD): serve ok (regola 6).
    - Prima dell'uso su un asset vero serve una prova minima (audit, "Prove minime"). Fonte: un solo video, senza testo né repository. [L]
11. **Pubblicazione:** texture PNG o TGA a potenze di 2, normal DirectX, ORM; cartelle e nomi in `_docs/CONVENZIONI.md`.
12. **UV leggibili si modificano come immagine.** Un layout Smart UV ordinato permette di correggere la texture piatta come un'immagine qualsiasi, anche con Nano Banana a partire dal layout colorato per zone (passo 7). [L Stefan]
13. **Normali e AO cotte, anche nella strada P2.0 — IN PROVA dal 2026-12-16.** Non è ancora regola: la prova è il guardiano semi-realistico del prompt 2 (`_docs/ricerca/stefan/PROMPT_DOPO_AUDIT.md`). [L Stefan]
    - Alta: la H3.5 dei pezzi ricchi (scheda 03, B2) o la parte stessa a densità piena. Bassa: la P2.0 a quad con le UV del passo 2. Cage misurata, distanza corta, resto della scena nascosto; normal con verde invertito per Unreal (lezioni, `blender_script.md`).
    - Confronto a tre sullo stesso modello, stessi render e stessa luce: (a) tinte piatte senza normali, (b) tinte piatte con normali e AO cotte, (c) base color nostra sulle UV con normali. Serve a decidere la regola 17 per i personaggi semi-realistici: **la decisione resta dell'utente**.
    - Motivo: nello studio è la differenza più visibile tra il personaggio di Stefan e il nostro (tinte piatte senza normal map). Le normali cotte non sono una proiezione del concept: la regola 17 non cambia.
    - Il bake già "superato" in `_docs/GENERATORI-3D.md` riguardava la mesh decimata, non la bassa a quad.
    - **Lista del bake**, da spuntare a ogni cottura: l'alta resta intatta su disco (si cuoce da una copia); normal, AO, roughness e metallic sono dati, quindi spazio colore lineare (Non-Color in Blender, sRGB spento in Unreal), il base color resta sRGB; normal in formato DirectX; dopo il reimport in Unreal si guarda il modello sotto la luce del gioco, non la texture da sola. [L mr-mak, `materials-to-game`]

14. **Forme dure da script: texture dipinta da script** [P robot v3, approvata dall'utente il 2026-12-20]. Strumenti: `_tools/forme_dure/` (`uv_atlante.py`, `dipingi.py`, `materiale.py`), comandi nella scheda 13.
    - **UV:** chi costruisce il pezzo scrive su ogni faccia un numero d'isola e il segno del taglio; smussi e tagli se li portano dietro. Fasce piane e fianchi sono isole diverse, il taglio va dietro. Isole che nessuno vede a un terzo di scala.
    - **Colore:** un texel alla volta, dal suo punto 3D: tinte del concept, usura dalla distanza dagli spigoli smussati, graffi come tratti sulla superficie, sporco nelle fessure. Il rumore sta nello spazio, quindi non si vedono i tagli UV. Niente luce dipinta, niente proiezione.
    - **Escono** base color, ORM ed emissione. L'ORM nasce insieme al colore perche' metallo scoperto e graffi devono combaciare; la resa si regola poi in Unreal (passo 1).
    - **Occlusione cotta a piu' oggetti insieme:** margine di 2 px, sempre molto sotto la distanza tra le isole, altrimenti un pezzo scrive sull'isola del vicino.

## Cancello d'uscita
| Controllo | Strumento |
|---|---|
| Isole, area usata, stiramento, sovrapposizioni, rovesciate, fuori quadrato, densità | da costruire (audit, proposta 19) |
| Layout UV esportato e maschera delle isole | `_tools/modello_da_concept/texture_piatta.py` (scrive anche il file con il layout disegnato sopra) |
| Valori della texture dentro 30-243 sRGB, niente luce dipinta | da costruire (audit, proposta 19) |
| Nomi degli slot (`M_...`) e dei file | da costruire (audit, proposta 19) |
| Texture e UV non cambiano dopo il controllo in grigio | a occhio, con il foglio di confronto (`confronto_concept.py`) |

## Stop per l'utente
Il cancello UV non ha stop (proposta 19). Alla fine di questa scheda c'è lo stop previsto in 03: **foglio con modello e texture accanto al concept, nelle stesse viste** (regola 16, proposta 17). Il rig e Unreal partono solo dopo l'ok esplicito. Per i prop di contorno è l'unico stop dell'asset.

## Strumenti
- `_tools/modello_da_concept/texture_piatta.py` (UV in atlante, colore pieno per faccia, layout disegnato).
- Tripo Studio (Smart UV); Blender (`Average Islands Scale`, scacchiera); Nano Banana per i dettagli dipinti (ok, regola 6).
- foil (`<strumenti_esterni>\foil`, percorso in `_tools/macchina.json`): solo per i casi del passo 3.
- UV Packer (atlas di scena) e RetopoFlow: installazione approvata il 2026-12-16, da fare nella prova del prompt 2; versione e fonte si scrivono in `_docs/STRUMENTI.md`.
- Substance Painter: non si usa (passo 1).

## Lezioni collegate
- `_docs/lezioni/blender_script.md`
- `_docs/lezioni/generatori.md`
