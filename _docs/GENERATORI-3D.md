# Generatori 3D: mesh di partenza

Aggiornato il 2026-12-16 (Tripo Pro provato su tre personaggi; prova H3.5 a quad; studio dei 30 video di Stefan 3D AI). Dettagli in `ricerca/2026-12-12_stefan-*.md`, `ricerca/2026-12-15_tripo-pro-studio.md` e `ricerca/stefan/`.

**Scelta chiusa dall'utente il 2026-12-16: Smart Mesh P2.0 a quad è la bassa standard dei personaggi; la H3.5 è l'alta da cui cuocere normali e AO, solo per i pezzi ricchi** (pieghe, fibbie, cuoio lavorato). Motivo: da settembre a dicembre Stefan indica il P2 come bassa migliore per lo stilizzato, anche contro Hy3D 3.6, e la serie H come alta per il dettaglio fine; la nostra prova del 2026-12-16 ha bocciato la H3.5 come bassa, non come alta. La strada parte per parte e la cottura sulla bassa P2.0 sono **in prova** (`metodo/03_modellazione.md`, B2; `metodo/04_uv_texture.md`, passo 13). Se questa pagina e le schede si contraddicono, valgono le schede.

**Non si usano Higgsfield e fal.ai** (decisione dell'utente del 2026-12-16): Higgsfield è servito solo a capire quali strumenti usa Stefan; con il nostro setup le immagini passano dall'API di Nano Banana e il 3D dai modelli locali (dal 2026-12-26 Tripo non si usa più).

## Cosa alleggeriscono e cosa no

| Passaggio | Con generatore |
|---|---|
| High poly / scolpito | Sostituito quasi del tutto per props e forme organiche |
| Retopo e bake | Parzialmente: Meshy genera high + low e fa il bake da solo; il "low" è una mesh ottimizzata, non un vero low poly da gioco |
| UV | Le UV automatiche sono utilizzabili per i props; da controllare |
| Texture | Base color buona; PBR completo solo con alcuni (Meshy fino a 8K) |
| Assemblaggio, scala, pivot, LOD, collisioni, export | Restano in Blender e Unreal |
| Corpo dei personaggi | Per i personaggi stilizzati il generatore dà il personaggio vestito; il corpo base sotto i capi lo facciamo noi, con gli stessi ingombri (`metodo/03_modellazione.md`, passo G: metodo provato una volta, con limiti). MetaHuman resta la strada per gli umani realistici. Humanoit (editor libero su base MetaHuman, provato il 2026-12-17 sulla ragazza del Faro) adatta bene corpo e proporzioni dalle viste ad A (83-88%); l'identità del viso va fatta a mano dai comandi; capelli e vestiti della libreria non arrivano al concept (lezioni in `lezioni/generatori.md`) |

Regola emersa da tutti i test: **oggetti complessi sempre generati in parti separate**, mai interi. Con una sola vista il retro viene inventato: per gli asset importanti servono più viste (fronte, lato, retro) fatte in fase di concept.

## Quale metodo per quale asset

| Asset | Metodo |
|---|---|
| Parti mobili o staccabili, misure, vetro; macchine, mobili, attrezzi, edifici | Blender da script |
| Pezzo unico importante e decorato (statue, armi ornate, armature) | Pixal3D, meglio con quattro viste, poi pulizia in Blender |
| Riempimento di scena, oggetti lontani | Fab e librerie gratuite, poi TRELLIS.2 Turbo |
| Organico importante, pezzo unico | Testa a testa fra Blender, Pixal3D e Turbo |

Tabella completa e motivi: `metodo/03_modellazione.md`, passo A0 (2026-12-25).

## Servizi a pagamento

| Servizio | Punto forte | Costo | Collegamento |
|---|---|---|---|
| **Meshy 7.5** | Texture migliori, low poly + bake automatico, rig | Pro 19 €/mese (1.000 crediti); modello con texture 30 crediti ≈ 0,57 € | MCP ufficiale, API dal piano Pro |
| **Tripo (Pro, non più in uso dal 2026-12-26)** | Forma fedele da tre viste in ogni stile; generazione già divisa in parti | 20 $/mese, 3.000 crediti; personaggio a parti 60 crediti ≈ 0,40 $ | Studio dal browser; ricetta sotto |
| **Rodin (Hyper3D)** | — | 30 $/mese, ~0,50 $ a modello; API solo dal piano da 120 $ | Nei test di Stefan il peggiore |

Piano gratuito di Meshy: licenza CC BY, non adatto a un gioco commerciale. Piano gratuito di Tripo (controllato il 2026-12-12, fonti discordi): 200–300 crediti al mese, circa 8 modelli; i modelli richiedono attribuzione e secondo la documentazione Tripo la proprietà resta a Tripo; i diritti commerciali pieni ci sono solo nei piani a pagamento (Pro circa 20 $/mese). Quindi Tripo non è un'alternativa gratuita a Meshy: entrambi vanno bene gratis solo per le prove. Tripo ha anche un'API a consumo (secondo Kensei 1 credito = 0,01 $, circa 0,60 $ per un personaggio con texture): da verificare se si può usare senza abbonamento e con quali diritti. Metodo completo in `ricerca/2026-12-12_kensei-modelli-claude-blender-tripo.md`. I video di Stefan su Meshy e Tripo hanno link affiliati.

## Tripo Pro: ricetta (archivio, provata il 2026-12-15)
**Non si usa più dal 2026-12-26:** gli organici si fanno in locale (`metodo/03_modellazione.md`, passo A0).

Provato su tre personaggi (stilizzato, realistico, sci-fi). Esito completo in `ricerca/2026-12-15_tripo-pro-studio.md`, punto 11.

**Ingresso.**
- Tre viste fatte con Nano Banana dal concept approvato: fronte, un fianco, retro.
- Nello stile finale, non in argilla: Tripo copia lo stile che riceve.
- Una figura per immagine, fondo bianco, posa ad A.
- Le viste di lato si fanno **con le braccia, nella stessa posa del fronte**: una vista che contraddice le altre dà un secondo viso sulla nuca (prova Tripo Pro; corretto con l'audit 2026-12, proposta 5). Quattro viste: fronte, retro, due lati.
- Il fianco va nello slot del lato che mostra: personaggio rivolto verso la **sinistra dell'immagine** → slot **Left**; rivolto verso destra → slot **Right**. Prima di generare si confronta con gli ingressi di un modello già riuscito. Lo slot Right può restare vuoto. (Slot scambiati il 2026-12-16 sul corpo del guardiano: davanti doppio, bottoni dietro, stivali sdoppiati, 100 crediti persi.)

**Impostazioni per un personaggio da gioco (standard dall'audit 2026-12):** Multi-View con quattro viste, **Smart Mesh P2.0 a quad**, Texture spenta, export FBX, Privacy **Private**; poi Smart UV sul modello unito. 100 + 20 crediti. Strada completa in `metodo/03_modellazione.md`: se questa pagina e la scheda si contraddicono, vale la scheda.

**Impostazioni della serie H (alte dense: oggetti rigidi, statue, riferimento da cui cuocere):** Multi-View, **H3.1**, Ultra Mesh, Texture spenta, Triangle, 2 M, Privacy **Private**. La tabella qui sotto riguarda la serie H. Per i **pezzi ricchi di un personaggio** l'alta si fa con la **H3.5** (dettaglio organico fine), una parte alla volta, e si cuoce sulla bassa a quad.

**Parte per parte (in prova, `metodo/03_modellazione.md` B2).** Un'immagine per parte in posa ad A, testa a sé; ogni parte semplice in Smart Mesh P2.0 a quad (il corpo vestito, con mani e pantaloni, è una parte sola), **quattro densità per parte** (testa circa 5.000 facce, pezzi piccoli 500-1.000, capelli 1.500-3.000), si tiene la migliore; pezzi ricchi in H3.5 più bassa a quad e cottura. Poi **quattro Smart UV** (il primo più tre rifacimenti gratuiti), si tiene il layout migliore. Lo Smart UV è stato rinnovato il 18 settembre 2026: le nostre misure (70 isole, 81%) sono forse precedenti.

**Crediti per asset.**

| Asset | Impostazione | Crediti | Costo |
|---|---|---|---|
| Personaggio da dividere (rig, capi) | H3.1 tre viste + Generate in Parts, Balanced | 60 | ≈ 0,40 $ |
| Personaggio o statua intera | H3.1 tre viste | 30 | ≈ 0,20 $ |
| Prop | H3.1 Standard senza texture, una o tre viste | 15 | ≈ 0,10 $ |

Si aggiungono circa 0,65 $ di Nano Banana per concept e viste di un personaggio. I tentativi si rifanno con il Free Retry, che dà 3 rigenerazioni gratis per modello.

**Fa Tripo:**
- la forma dalle viste: sagoma, proporzioni, pieghe, tasche, piastre, mantelli strappati;
- il retro, se c'è la vista;
- la divisione in parti, che segue i capi quando la forma è leggibile.

**Restiamo noi, in Blender:**
- **Retopo e LOD**: escono circa 2 M di triangoli.
- **UV**: non ce ne sono.
- **Texture**: piatte e 1:1 sulle UV.
- **Corpo base sotto i vestiti**: sotto un capo aderente non c'è niente.
- **Rig**.
- **Volto**, se deve avere un'identità: esce plausibile ma generico.
- **Parti sbagliate**: vanno riunite quando la divisione taglia male (testa o barba a pezzi).

**Non si usa:**
- una vista sola, perché il retro viene inventato;
- viste in argilla o in uno stile diverso da quello finale;
- texture di Tripo per il gioco;
- segmentazione Auto su un modello già fatto: si genera direttamente a parti;
- H3.5 per hard surface, che costa 15 crediti in più per lo stesso risultato. H3.5 serve solo per capelli, dettaglio organico fine e alte da cuocere dei pezzi ricchi;
- auto rig e plugin per Blender: non necessari. **Smart Mesh P2.0 è invece la partenza consigliata per i personaggi da gioco** (la regola 20 sui quad è tolta dal 2026-12-17; strada completa in `metodo/03_modellazione.md`): la riga precedente a questa correzione lo dava per "vecchio".

**H3.5 a quad (prova del 2026-12-16 sul guardiano).** Numeri completi in `metodo/03_modellazione.md`. **Scelta dell'utente: resta il P2.0** come bassa; la H3.5 entra solo come alta da cuocere (scelta in testa a questa pagina). Quanto segue è l'esito della prova della H3.5 come bassa, non una strada del metodo.
- **Retopology di Tripo sulla H3.5** (Quad, Smart Mesh spento, 27.000 poligoni, 10 crediti): 27.624 facce, 99,4% quad, 0,39 mm medi dall'alta, 11 parti conservate. Esce con UV proprie (379 isole, da rifare) e in un'altra scala. Le faccette piccole si attenuano.
- **P2.0 avvolto sulla H3.5 con shrinkwrap:** bocciato, i piani netti non tornano.
- **Non provati:** Smart UV sul retopo (20 crediti), Smart Mesh P2.0 dentro Retopology (60 crediti con Smart UV), le mappe di normali dell'export, rig e gioco.
- **Costo di questa strada:** H3.5 Ultra a parti 75 + retopo 10 = 85 crediti, più 20 se lo Smart UV regge.

**Dal grezzo al peso da gioco (fase 3, provata su guardiano e sci-fi).**
- **Superato per i personaggi (deformano male; la regola 20 è tolta dal 2026-12-17):** il decimate qui sotto vale solo per oggetti rigidi e per le alte da cui si cuoce.
- **Cosa è superato e cosa no (precisato il 2026-12-16):** superata è la **mesh decimata come bassa** di un personaggio, non la cottura. Cuocere normali e AO da un'alta su una bassa **a quad** (P2.0 o retopo a quad) resta valido ed è in prova anche nella strada P2.0 (`metodo/04_uv_texture.md`, passo 13).
- **Riduzione:** decimate per parte in Blender, con il budget ripartito per area (40–60 mila triangoli a personaggio). Ci mette circa 10 secondi e la sagoma regge.
- **Normali:** cotte dall'alta in 4K, in circa 20 secondi. Con le normali la bassa è quasi uguale all'alta.
- **Export:** FBX e GLB rientrano uguali.
- **Basta per oggetti rigidi.** Per un personaggio no: la mesh decimata si piega male, e le UV automatiche si spezzano in centinaia di isole, quindi non si dipingono 1:1. Servono una retopologia vera e UV con tagli scelti.
- **QuadriFlow di Blender rifiuta le mesh di Tripo**, anche chiuse con il voxel remesh.
- Script in `_sandbox/Faro/07_progetti/blender/tripo_fase3/` (locale).

**MCP e API: per ora no.** Una generazione si lancia dal browser in circa un minuto, e i passaggi cari (retopo, UV, rig) restano in Blender. L'API va su crediti a parte e richiede una chiave da tenere fuori dal repository. Il plugin Blender ufficiale e il vecchio MCP sono fermi e insicuri. Da riaprire solo per generare molti prop in lotto.

## Modelli locali (gratis, sulla RTX 4080 16 GB)

**Pixal3D e TRELLIS.2 Turbo, prima scelta fra i generatori dal 2026-12-25** (decisione dell'utente). Girano dentro ComfyUI, con i soli nodi ufficiali. Quale usare: `metodo/03_modellazione.md`, passo A0. **Gli organici si fanno solo così o in Blender, in locale** (ribadito dall'utente il 2026-12-26); Tripo non si propone più, salvo richiesta.

| | Pixal3D | TRELLIS.2 Turbo |
|---|---|---|
| Ingresso | una o quattro viste | una vista |
| Tempo su RTX 4080, a 1536 | 46-157 s | 38-94 s; 642 s sulla macchinetta, con la memoria video quasi piena |
| Licenza | MIT | MIT |

- Memoria: 10,5-15,5 GB di video e fino a 30,6 GB di RAM su 32. Si chiudono Unreal e Blender prima di lanciare.
- Sfondo tolto prima (BiRefNet, nel flusso), figura intera, un oggetto per immagine.
- Limite di triangoli e misura delle texture si scelgono nel flusso. Provati solo 200.000 triangoli e texture da 2048: una versione più leggera è da provare.
- In locale il lancio da terminale è `_sandbox/Gara3D/gara.py`, i flussi pronti sono in `_sandbox/Gara3D/flussi/`.
- Provati e scartati nello stesso giorno: TRELLIS.2 normale (come Turbo, più lento), Sculta (forme pulite ma senza texture).

Aggiornato il 2026-12-15. Resoconto con esempi in `ricerca/2026-12-15_modelli-3d-locali.html`. **Nessun modello locale dà una bassa a quad con UV**: in locale si fanno alte. Quad e UV si fanno in Blender.

| Modello | Licenza | Sta in 16 GB | Note |
|---|---|---|---|
| **TRELLIS.2** (Microsoft) | MIT (codice e pesi; le immagini della pagina progetto sono solo per ricerca) | A 512–1024 via ComfyUI; ufficiale ≥ 24 GB | Forma + PBR, remesh, UV e cottura nel flusso ComfyUI; nodo community Windows con remesh "a quad" |
| **Pixal3D** (TencentARC) | MIT (terzi nel NOTICE) | Modalità poca VRAM, numeri non dichiarati | Evoluzione di TRELLIS.2, anche multi-vista. Non è della linea Hunyuan3D |
| TripoSG (VAST) | MIT | Sì, 8 GB | Solo forma, molto sotto il Tripo a pagamento |
| PartCrafter | MIT | Sì, 8 GB | Forma già a parti, niente texture |
| Direct3D-S2 | MIT | Solo a 512 (sconsigliato) | Solo forma, 1024 vuole 24 GB |
| **Direct3D-V3 1.1** (DreamTech, dic. 2026) | MIT per codice e pesi; da evitare il passo Qwen (licenza di ricerca) e UltraTex/FLUX.2 klein (non commerciale) | Sì: 6-8 GB con i pesi INT8, qualità piena circa 13 GB | **Rifinisce** una forma grezza (VecShape, Pixal3D o TRELLIS.2), anche da 4 viste. Esce un'alta bianca con milioni di facce, senza UV né texture, a volte con buchi. Su Windows solo con i nodi ComfyUI della community. Letto il 2026-12-21, da provare (`ricerca/2026-12-21_direct3d-v3-1-1.md`) |
| Hi3D 1.0 | Commerciale con soglie (200.000 utenti al mese) | Non verificato (provato su 96 GB) | Rifinisce una mesh grezza. Vedi `ricerca/2026-12-12_stefan-hi3d-locale.md`. Non è il servizio cloud Hitem3D (sotto, "Nomi da non confondere") |
| UniRig, Puppeteer | MIT, Apache 2.0 | Sì, 8 GB | Rig automatico: per noi solo confronto, il rig lo facciamo da script |
| MeshAnything V2, BPT, DeepMesh | Da leggere (S-Lab, Tencent) | Sì | Mesh "da artista" ma a triangoli, senza UV, poche facce |
| Hunyuan3D 2.1 / Omni (Tencent) | **Esclude UE, Regno Unito, Corea del Sud** | — | Non utilizzabile dall'Italia |
| PartPacker (NVIDIA) | **Non commerciale** | — | Escluso |
| Dust (Sandflow) | **CC BY-NC, tutte le taglie** | Forse 2B-4B quantizzati | 3D come codice, solo per idee |
| Step1X-3D | Apache 2.0 | **No**, 27 GB | Escluso per VRAM |

Catena locale: Pixal3D o TRELLIS.2 Turbo (forma + PBR) in ComfyUI → per Pixal3D `liscia_facce.py` e `rete_adattiva.py` (scheda 03, passo B0) → Blender (versione leggera, UV, bake) → Unreal.

**Servizi a confronto con Tripo (letto il 2026-12-15).**
- **Meshy:** 7.5 e T3 Preview, quad di default ma "quad-dominant". Le sue UV triangolano e rifiutano i quad. Ha l'auto rig sullo scheletro UE5. Da provare solo come confronto sulle stesse 4 viste.
- **Scenario:** aggregatore di Tripo, Rodin, Meshy, Hunyuan e altri. Utile solo per provare Rodin Gen-2 (quad, fino a 10 viste). Per Hunyuan non è verificato se vale l'esclusione UE.

## Dallo studio di Stefan: altri servizi (2026-12-16)
Letti nei video e nelle pagine ufficiali, nessuno provato da noi. Note complete in `ricerca/stefan/`.

| Servizio | Cosa fa | Costo, licenza | Per noi |
|---|---|---|---|
| **Hy3D 3.6** e PolyGen 3.0 (Tencent, cloud) | Alta densa con texture (3.6) e bassa (PolyGen, anche "Quads") da immagine; retopo e "AI UV" nello studio globale | 5 generazioni gratis al giorno sul sito cinese; API circa il doppio di Tripo; termini di Tencent Cloud per l'Italia non letti | **No.** Per Stefan stesso Tripo ha topologia più logica, meno fallimenti e Smart UV migliore; la texture non si spegne (regola 17). Nota `ricerca/stefan/2026-12-07_WcJBCMwj6yk.md` |
| **Hitem3D** (Hi3D, cloud) | Alta dettagliata e realistica, a parti | Abbonamento, link affiliati nei video | **No per ora.** Da riaprire solo per un confronto con la H3.5 sugli umani realistici. Nota `ricerca/stefan/2026-09-20_4uy8X28k49U.md` |
| **Tripo Agentic Canvas** | Tela a nodi con un agente sopra Tripo Studio: divisione in parti sulle immagini, 3D, UV, texture, assemblaggio, rig; modalità Control (conferma a ogni passo) o Auto | Crediti di Studio, nel piano Pro | **Non cambia la strada:** stesso motore della ricetta sopra. Se si prova, in modalità Control, su un personaggio già fatto, per confrontare crediti e risultato. Texture e rig di Tripo non si usano (regole 17 e 23). Nota `ricerca/stefan/2026-11-22_zGi4XE02S4w.md` |
| **Part Composer** (AssetHub, cloud con CLI e MCP) | Personaggio da un'immagine già diviso in parti e assemblato | Prezzo, licenza e privacy non detti | **Una prova solo se serve**, con ok (regola 6) e dopo aver letto licenza e prezzo; video promozionale. Nota `ricerca/stefan/2026-10-14_CFA8Pfw6OIs.md` |

**Nomi da non confondere:**
- **Hy3D = Hunyuan 3D**, di Tencent. "Hy3D 3.6" è il servizio cloud (non open source). **Hunyuan3D 2.1 / Omni** sono i modelli locali open, la cui licenza esclude UE, Regno Unito e Corea del Sud: non utilizzabili dall'Italia (tabella dei modelli locali).
- **Hi3D / Hitem3D** è un'altra azienda: servizio cloud di alte realistiche. Da non confondere con **Hi3D 1.0**, il refiner locale della tabella dei modelli locali (`ricerca/2026-12-12_stefan-hi3d-locale.md`). Nella nota Tripo del 2026-12-12 "Hi3D v3" potrebbe essere Hy3D: da controllare.
- **Serie H di Tripo (H3.1, H3.5)** = le alte dense di Tripo, non Hunyuan. Il "Tripo 3.5" dei video di Stefan è la nostra H3.5; **P2 / P2.0** = Smart Mesh, la bassa a quad.

## Mocap
- **RGB MoCap** (locale, gratis): fonte principale per le clip da video, uso approvato il 2026-12-16 (`metodo/06_animazione.md`, "Fonti di clip"). Video di riferimento generati ammessi, con controllo della velocità (spesso al rallentatore, almeno 3 s).
- Dati tecnici di RGB MoCap: 6–8 GB di VRAM, ~2 minuti a clip, export FBX già sullo scheletro Mannequin di UE5. Nei test di Stefan batte QuickMagic e supera di poco MetaHuman Animator sul corpo; buono il contatto dei piedi. Non fa il volto. Licenze di SMPL-X e MANO da verificare prima dell'uso commerciale.
- **MetaHuman markerless capture** (gratis su Fab, beta): integrato in Unreal, una persona e una camera fissa.
- Volto: MetaHuman Animator.
Dettagli in `ricerca/2026-12-12_stefan-mocap.md`.

Anche i creatori di ComfyUI ammettono che i servizi chiusi danno ancora risultati migliori dei modelli locali.

## Deciso il 2026-12-12

1. **Si parte con la modellazione agentica in Blender**, asset semplici e low poly. Prima il gioco deve funzionare, il dettaglio arriva dopo.
2. **Si misura il consumo di token** dei primi modelli fatti in Blender (prova in `_sandbox`) prima di valutare Meshy Pro o altri servizi.
3. **Superato il 2026-12-25:** ComfyUI si usa per generare mesh con Pixal3D e TRELLIS.2 Turbo (sopra, "Modelli locali"); i concept restano a Nano Banana.

Spazio su disco di ComfyUI con Pixal3D e TRELLIS.2 Turbo: circa 24 GB.
