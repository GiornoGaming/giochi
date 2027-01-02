# Strumenti

Stato verificato il 2026-12-12; decisioni dallo studio dei video di Stefan aggiunte il 2026-12-16. Le versioni cambiano in fretta: ricontrollare prima di installare.

## Stato sul PC

| Strumento | Stato | Nota |
|---|---|---|
| Unreal Engine | 5.9.0 in installazione dal 2026-12-12 (percorso: `unreal` in `_tools/macchina.json`) | Con dati MetaHuman Creator; plugin Fab e Quixel Bridge in coda. Resta installata anche la 5.6 |
| Scheda video | RTX 4080, 16 GB VRAM | Limite per i modelli AI locali |
| Blender | 5.3.1 installato il 2026-12-12 | percorso: `blender` in `_tools/macchina.json`; add-on MCP 1.0.3 installato e provato |
| Visual Studio | 2026 Community 18.13 installato il 2026-12-12 | workload giochi C++, desktop C++, .NET desktop; MSVC 14.52. Serve un riavvio del PC |
| uv | 0.13.15 | Avvia il server MCP di Blender |
| Substance Painter | Non installato, non si usa | Decisione del 2026-12-16: il PBR si fa con i materiali di Unreal (`metodo/04_uv_texture.md`, passo 1; `metodo/08_scena_resa.md`, passo 9) |
| RetopoFlow 3.4.10 (add-on Blender) | Installato il 2026-12-16, attivo in Blender 5.3.1 | Fonte: GitHub ufficiale `CGCookie/retopoflow`, release 3.4.10 (2026-01-29), GPL, zip in `<strumenti_esterni>\_scaricati\`. La 4.x è a pagamento (Superhive); la 3.4.10 gratis dichiara Blender 3.6+ |
| UnwrellaConnect 1.1.1 + Packer-IO 1.5.0 (ex UV-Packer) | Estensione installata e attiva il 2026-12-16; programma Packer-IO scaricato, **installatore non firmato, da lanciare a mano** | Fonte: uv-packer.com/blender → GitHub `3d-io/unwrella-connect-for-blender` (MIT) e `uv-packer.com/wp-content/uploads/Packer-IO_1.5.0.exe` (gratis), in `<strumenti_esterni>\_scaricati\` |
| `_tools/blender/controllo_pezzo.py` (nostro) | Dal 2026-12-16 | Controllo fisso di un pezzo nel Blender aperto: numeri di `controlli/mesh.py` piu' compenetrazioni (con i pezzi `infilati` apposta come avviso), pezzi staccati, ventagli, facce stirate, bocche aperte; fogli 8 x 3, primi piani sui difetti, sovrapposizione alla tavola. Procedura nella skill `blender-script`. Provato sugli occhiali e sui pantaloni bocciati del guardiano: trova sopracciglia e inforcatura |
| dcc-mcp-blender 0.2.32 (DCC Buddy, add-on Blender) | Installato il 2026-12-16, **spento** dopo la prova | Fonte: GitHub `dcc-mcp/dcc-mcp-blender`, release v0.2.32 (2026-12-14), MIT (zip Extensions GPL), zip in `<strumenti_esterni>\_scaricati\`. Server MCP HTTP dentro Blender (porta scelta all'avvio), 101 comandi; client `_tools/blender/dcc.py`. Prova sul guardiano: `create_primitive` fallisce su Blender 5.3.1 ("did not expose the created mesh as active"), `validate_mesh` da' valido anche i pezzi bocciati (controlla solo la validita' di base). Da riprovare a una versione nuova; l'idea utile e' il ciclo comando tipizzato + rilettura + confronto col riferimento |
| ComfyUI 0.50.0 (portable per Windows) | Installato il 2026-12-25 in `<strumenti_esterni>\comfyui` | Solo in locale (`127.0.0.1:8188`), nodi a pagamento spenti, nessun pacchetto della community. Modelli: Pixal3D a una e a quattro viste, TRELLIS.2 Turbo |
| RGB MoCap | Non installato; uso approvato il 2026-12-16 | Prima: licenze di SMPL-X e MANO, poi ok all'installazione (regola 6); prova nel prompt 3 |
| Git, Git LFS, Node, Python 3.14, ffmpeg, yt-dlp, winget | Presenti | |
| GitHub CLI (`gh`) 2.108.0 | Presente dal 2026-12-16, con login attivo | Repository, PR e segreti dal terminale. I repository stanno nell'organizzazione `GiornoGaming` |
| Spazio libero | D: circa 170 GB dopo le installazioni | Tutto il gamedev resta su D: (R: escluso, F: solo giochi) |

## Stack

| Passaggio | Strumento | Collegamento all'agente |
|---|---|---|
| Concept | Nano Banana (Gemini) | API, vedi `CONCEPT-MEMORIA.md` |
| Modellazione | Blender | MCP ufficiale Blender Lab (richiede Blender 5.1+) |
| Generazione 3D | ComfyUI in locale con Pixal3D e TRELLIS.2 Turbo; Tripo non si usa più (2026-12-26) | API locale di ComfyUI e sua pagina nel browser; scelte e alternative in `GENERATORI-3D.md` |
| Texture e materiali | Texture nostre sulle UV, Megascans e Fab; PBR nei materiali di Unreal | Megascans di nuovo gratis su Fab da nov 2026; niente Substance (2026-12-16) |
| Personaggi | MetaHuman Creator | Dentro Unreal dalla 5.6; gratis sotto 1 M$ di ricavi |
| Mocap | RGB MoCap (locale, 6–8 GB VRAM), MetaHuman Animator | |
| Motore | Unreal Engine | MCP ufficiale Epic (sperimentale) |

## MCP di Unreal (ufficiale, dalla 5.8)
1. Edit > Plugins: attivare **Unreal MCP** e **All Toolsets**, riavviare.
2. Editor Preferences > Agentic Workflows > Model Context Protocol: client Claude Code, **Generate Client Config**.
3. Viene scritto `.mcp.json` nella cartella del progetto Unreal, endpoint `http://127.0.0.1:8000/mcp`.
4. Avviare Claude Code da quella cartella con l'editor aperto.

**Provato il 2026-12-12 con la 5.9.0:** i plugin Unreal MCP (`ModelContextProtocol`) e All Toolsets sono attivi di default, quindi i passi 1–3 non servono. Aprendo il progetto di prova `_sandbox/PipelineTest/07_progetti/unreal/PipelineTest` il server `unreal-mcp` ha risposto su `http://127.0.0.1:8000/mcp` dopo circa 20 secondi. Espone 4 strumenti "contenitore" (`list_toolsets`, `describe_toolsets`, `describe_tools`, `call_tool`) attraverso cui si raggiungono i toolset veri (attori del livello, Widget Blueprint, PCG, World Partition, input sui widget…). In `.mcp.json` nella radice del repository è registrato come server `unreal`: funziona solo con l'editor aperto.

**Toolset provati sulla prova MetaHuman (2026-12-13):** `MetaHumanToolset` (crea, corpo, pelle, occhi), `FabToolset` (cerca, dettagli, installa; serve l accesso Fab dell utente), `IKRetargetEvaluationToolset.AutoGenerateRetargetAssets` (retargeter tra due mesh in un colpo), `AnimBlueprintDslToolset` e `BlueprintDslToolset` (grafici scritti come testo), `InputToolset.ApplyInput` (preme tasti nel PIE), `SceneCaptureToolset.CaptureGameViewport` (immagine del gioco), `WidgetFinder` + `WidgetExecutor` (cliccano pulsanti dell editor senza prendere schermo e mouse; helper `_tools/unreal_clic.py`). Il controllo dello schermo serve solo come ultima risorsa: i clic in background sull interfaccia Slate vengono rifiutati.

Nella 5.9 il server parte da solo con l'editor e l'agente può fare screenshot della viewport, render, profilazione e provare il gameplay. C'è anche un toolset Fab (cerca e scarica asset). Solo locale, senza autenticazione. Dettagli in `ricerca/2026-12-12_unreal-5-9.md`.

### Istruzioni di Epic per gli agenti (dal 2026-12-25)
Decisione dell'utente del 2026-12-25: si usano. La 5.9 contiene oltre quaranta "Agent Skill", istruzioni scritte da Epic per chi lavora nell'editor via MCP. Non c'è niente da installare. **Lette nei file del motore, non ancora provate con l'editor aperto.**

- **Come si leggono:** con l'editor aperto, `call_tool` con `toolset_name` `ToolsetRegistry.AgentSkillToolset` e `tool_name` `ListSkills` (elenco con descrizione), poi `GetSkills` con `SkillPaths`, la lista dei percorsi scelti. Si caricano solo quelle dell'area su cui si lavora.
- **A editor chiuso** si leggono dai file, in `Engine/Plugins/Experimental/Toolsets/<toolset>/Content/Python/**/skills/*.py` e `Engine/Plugins/PCG/Skills/`.
- **Se dicono una cosa diversa dalle nostre schede, valgono le schede.**

| Lavoro | Istruzioni |
|---|---|
| Blueprint, materiali, posa di attori, luce per esterni | `EditorToolset`: `blueprint_basics`, `material_basics`, `placing_actors`, `default_outdoor_lighting` |
| Distribuzione procedurale (PCG) | `PCGToolset`: `Skill_PCGGraphGeneration` per prima, poi biomi, terreno e grammatica delle forme; `Plugins/PCG/Skills` per generazione durante il gioco, prestazioni e controllo |
| Effetti | `NiagaraToolsets`: `fundamentals` per prima, poi `renderers`, `optimization`, `blueprint_interop` |
| Interfaccia | `EditorToolset`: `umg_basics`, `widget_animation`, `debug_runtime_ui_bug` |
| Audio | `MetaSoundToolset`: `fundamentals` per prima, poi `recipes`, `presets` |
| Sequencer e render | `AnimationAssistantToolset`: `sequencer_core` per prima; `MovieRenderPipelineToolset` |

Il plugin gratuito di Epic per Claude Code (`unreal-engine-skills-for-claude-code`) non è installato: aggiunge istruzioni d'uso del server, a cui siamo già collegati.

## Strumenti dell'agente in Unreal (dallo studio di Stefan, 2026-12-16)
Secondo Stefan il vantaggio di Unity per gli agenti sta negli strumenti (Unity CLI, MCP di AnkleBreaker con molte skill). L'utente ha deciso il 2026-12-16 di portare in Unreal tutta la tabella "Da Unity a Unreal" dello studio (`ricerca/stefan/STUDIO_STEFAN.html`, sezione 5). Per noi il punto va **rafforzato, non è un motivo per cambiare motore** (regola 8). Pratiche:
- **Server MCP di Unreal e Python dell'editor** sono il canale dell'agente: tutto ciò che si fa a mano nell'editor si prova prima a fare da script (sezioni sopra e `_tools/`).
- **Strumenti interni scritti dall'agente:** dove serve un attrezzo ripetuto (pose salvate, posa di oggetti, controlli, foglio dei giri) l'agente lo scrive come script Python dell'editor in `_tools/` o, se serve un pannello, come **Editor Utility Widget** nel progetto. Ogni strumento nuovo entra nella tabella "Script in _tools" qui sotto.
- **Build lanciata dall'agente:** Unreal Automation Tool, `RunUAT.bat BuildCookRun -project=<.uproject> -platform=Win64 -clientconfig=Development -build -cook -stage -pak -archive -archivedirectory=<gioco>/09_delivery/build`. Il collaudo del livello si fa anche sulla build pacchettizzata (`metodo/12_collaudo.md`, passo 5b). Script `_tools/build-gioco.ps1` (dal 2026-12-16): provato sul Faro, build Development in 4 minuti, 1,58 GB, il gioco pacchettizzato parte e mostra la stanza. Passa sempre `-build`: il plugin MetaHumanCharacter rende "con codice" anche un progetto solo Blueprint, e senza compilazione la build si ferma su `<Progetto>Editor.target` mancante.
- **Progetto e documenti su Git:** coerente con la regola 10 (giochi in locale finché l'utente non chiede un gioco per nome).
- Le altre righe della tabella sono nelle schede: gameplay a primitive e classi per tipo in `metodo/07_interazione.md`; hub grigio, gray box, immagine finale dallo screenshot, Landscape e post process in `metodo/08_scena_resa.md`; fisica dei capi in `metodo/06_animazione.md`; effetti dall'agente in `metodo/09_effetti.md`; accessori su un osso in `metodo/05_rig.md`.

### Confronto: il nostro MCP, Vibe UE, strumenti per agenti di UE 5.8/5.9
Stato al 2026-12-16: VibeUE letto, installato con l'ok dell'utente solo nella sandbox Faro e provato (esito e scelta sotto la tabella). Nessuna installazione in un gioco senza ok (regola 6); chi si collega a un server MCP locale senza autenticazione può fare tutto nell'editor (sezione "Sicurezza").

| Candidato | Cosa è | Da verificare |
|---|---|---|
| **MCP ufficiale di Unreal** (`unreal-mcp`, in uso dalla 5.9) | Toolset di Epic via `call_tool`: attori, Blueprint e ABP come testo, input nel PIE, catture, Fab, MetaHuman, retarget | Base del confronto: elenco dei toolset della 5.9 con `list_toolsets`, cosa manca nei nostri lavori (materiali? Niagara? Sequencer?) |
| **VibeUE** (`github.com/kevinpbuckley/VibeUE`, letto il 2026-12-16) | Plugin MIT che **estende il server MCP di Epic** (stesso endpoint `127.0.0.1:8000/mcp`, nessun server suo): aggiunge toolset e 34 pacchetti di skill. Ramo `5-9` (o `master`) per la 5.9, ramo `5-8` per la 5.8; si clona in `Plugins/` del progetto, c'è anche su Fab. Copre ciò che l'ufficiale non ha: Landscape e foliage, blockout procedurale, SoundCue, AnimSequence e montage, ossa e socket, colori e curve Niagara e moduli HLSL, timeline e dispatcher dei Blueprint, StateTree, Behavior Tree, annulla e ripeti, profilazione. Materiali, Sequencer e il CRUD di attori e Blueprint restano a Epic | Prima di installare: leggere il codice del plugin (gira nell'editor con l'MCP senza autenticazione); i suoi strumenti di ricerca web fanno richieste in uscita; lo script di build può chiudere l'editor (con `-Force` perde il non salvato). Account no; chiave gratuita solo per il terreno da GPS. Versione e data dell'ultimo rilascio non viste |
| **Strumenti per agenti di UE 5.8/5.9** (Agentic Workflows nelle preferenze, Unreal Canvas, toolset nuovi della 5.9) | Funzioni di Epic per agenti dentro l'editor | Quali sono attivi di default, quali usano chiavi proprie (Canvas), cosa danno in più dell'MCP |
| **MCP per Niagara** (terze parti, citato da Stefan) | Costruzione di effetti da agente | Chiuso il 2026-12-16: l'MCP ufficiale copre già Niagara (57 strumenti), non serve |

**Come si fa il confronto:** stesso compito su tutti e tre (un Blueprint interattivo da `metodo/07_interazione.md`, un materiale madre con istanza, un effetto Niagara piccolo), in `_sandbox`; si misurano passi riusciti, errori, tempo, token. Esito in una nota in `ricerca/` e la scelta qui, con data e motivo.

**Esito della prova del 2026-12-16** (sandbox Faro, VibeUE ramo `5-9`, commit `e29c705` del 2026-12-15, copia in `<strumenti_esterni>\_scaricati\`):
- **Lettura del codice:** nessun avvio di programmi esterni; rete solo dentro i suoi strumenti di ricerca web, terreno (vibeue.com, chiave) e anteprime Fab; all'avvio svuota solo `Saved/VibeUE/Screenshots` del progetto e prova la porta 8000 senza aprirla. Lo script di build del plugin non serve: basta `Build.bat <Progetto>Editor Win64 Development -Project=<.uproject>` (70 file, ~1 minuto, nessun errore).
- **Toolset:** con VibeUE il server ne espone 155, di cui 30 suoi. Sul ramo 5-9 VibeUE ha già tolto tutto ciò che Epic copre e tiene solo le aggiunte.
- **Blueprint con timeline** (luce che tremola): Epic 3 chiamate (Create, AddTimeline, scrittura del grafo in DSL con traccia e chiavi), 0 errori, ma il DSL non imposta loop né avvio automatico e non ha tracce vettore o colore. VibeUE 6 chiamate, 0 errori, loop, avvio automatico e interpolazione per chiave inclusi.
- **Materiale madre con istanza:** coperto per intero da `EditorToolset.MaterialToolset` e `MaterialInstanceToolset` di Epic (nodi, collegamenti, ricompilazione, istanze, statistiche dello shader). VibeUE aggiunge solo funzioni materiale, collezioni di parametri e l'elenco compatto degli override: niente prova doppia.
- **Niagara:** Epic ha 57 strumenti (sistemi, emettitori, moduli, renderer, valori, problemi dello stack); sistema creato dal modello SimpleExplosion in una chiamata. VibeUE aggiunge solo la rotazione di tinta di una curva colore e i moduli HLSL: sul modello SimpleExplosion la rotazione ha restituito `false` (nessun modulo ColorFromCurve), quindi serve solo su effetti costruiti con quella curva. Un MCP Niagara di terze parti non serve.

**Scelta (2026-12-16):** la base resta l'MCP di Epic. VibeUE resta **installato solo nella sandbox Faro** e si aggiunge a un gioco, con l'ok dell'utente, quando serve ciò che Epic non ha: timeline in loop o con tracce colore, Landscape e foliage, terreno da dati reali, SoundCue, StateTree e Behavior Tree. **Perché:** nei tre compiti Epic è bastato da solo o quasi; VibeUE è utile ma stretto, e ogni plugin in un gioco è codice in più che gira nell'editor con l'MCP aperto. Si installa solo con `_tools/installa-vibeue.ps1 -Gioco <cartella>`, che porta sempre la versione letta (commit fissato nello script); il plugin non va in git, va in git lo script. Si aggiorna solo dopo aver letto il codice della versione nuova, cambiando il commit nello script e qui. Si toglie cancellando `Plugins/VibeUE` del progetto. La riga "Strumenti per agenti di UE 5.8/5.9" resta da verificare (Canvas e preferenze Agentic Workflows).

## MCP di Blender (ufficiale Blender Lab)
Fonte: https://www.blender.org/lab/mcp-server/ e https://projects.blender.org/lab/blender_mcp/wiki/Setup. Sono due pezzi:
1. **Add-on dentro Blender** (`mcp-1.0.3.zip`, richiede Blender 5.1+): apre il collegamento dalla parte di Blender.
2. **Server MCP** (sorgente clonato in una cartella fuori dal repository, avviato con `uv`): è quello che Claude Code lancia.

Configurazione per Claude Code in `.mcp.json` nella radice (non va su GitHub; modello in `.mcp.esempio.json`): comando `uv --directory <cartella del server>\mcp run blender-mcp`. Funziona solo con Blender aperto e add-on attivo.

**Avvio:** `_tools\blender-mcp.ps1` apre Blender con `--online-mode`. L'add-on parte da solo (porta 9876) solo se Blender ha l'accesso online: il flag lo concede per quella sessione senza cambiare la preferenza permanente. Senza flag il server risponde "Cannot connect to Blender at localhost:9876".

**Provato il 2026-12-12:** il server elenca 26 strumenti (esecuzione Python, riepilogo scena e oggetti, screenshot, render di viewport, ricerca nel manuale e nell'API) e `get_objects_summary` ha restituito la scena di default. Claude Code carica `.mcp.json` solo all'avvio di una sessione nuova.

Esegue Python generato dall'agente senza filtri: usarlo solo su file di progetto. Alternativa della comunità: `mcp-for-blender` (non tenerli attivi insieme).

**Attesa dell'add-on (2027-01-02):** di fabbrica controlla le richieste ogni 0,25 s, e ogni secondo a riposo. Nelle preferenze dell'add-on si mettono i minimi: attivo 0,05 e riposo 0,1. Misurato sul teaser di Damn Cactus (circa 3.000 oggetti): un comando da 252 a 54 ms, una foto della vista da 1 s a 0,4 s.

**Lavori in secondo piano su Windows, corretti (2027-01-02):** gli strumenti `*_for_cli` restavano senza risposta. Nel server, `mcp/blmcp/tools_helpers/blender_cli.py`, alla chiamata `subprocess.run` sono stati aggiunti `stdin=subprocess.DEVNULL` (Blender aspettava sul canale del client) e `encoding="utf-8", errors="replace"` (l'uscita andava persa). In `.mcp.json`, al server `blender`, serve `"env": {"BLENDER_PATH": "<percorso di blender.exe>"}`. Provati tutti e sette: circa 4 s l'uno. La correzione è solo nella copia locale del server: va rifatta se lo si riscarica o su un'altra macchina.

**Alternative provate o lette il 2027-01-02:**
- `rust-blender-mcp` (Apache 2.0), provato: un comando in 8 ms, controlli di mesh già pronti, annullamento automatico se un comando fallisce. **Non adottato:** con la 0.8.0 Blender 5.3.1 non si chiude più (2 prove su 2; la 0.7.0 si chiude), con camere legate ai segnalibri alcune foto inquadrano altro, la protezione di fabbrica rifiuta `controllo_pezzo.py`. Da riprovare quando è chiusa la segnalazione 107 del progetto.
- `Steve524/bloodclay-mcp` (GPL 3.0), solo letto: il server ufficiale riscritto in linguaggio Blood, stessi strumenti e stesso add-on. L'autore dichiara avvio in 7 ms e nessun blocco dei lavori in secondo piano su Windows. Va compilato con Blood e Clang.

## Prova Blender → Unreal (2026-12-12)
Asset di prova: lanterna low poly in `_sandbox/PipelineTest`.
- Sorgente: `07_progetti/blender/props/lanterna/crea_lanterna.py` + `lanterna_v002.blend` (esempio nella sandbox del Faro, non nel repository). Lo script gira sia senza interfaccia (`blender -b --python`) sia dentro il Blender aperto tramite MCP.
- Pubblicato: `02_modelli/props/lanterna/SM_Lanterna.fbx` (Forward -Y, Up Z, scala applicata).
- Import in Unreal: `_tools/unreal_importa_fbx.py` (dal 2026-12-16 conta i triangoli con `get_static_mesh_description(0).get_triangle_count()` e rifiuta gli asset non approvati; nella prova qui sotto usava ancora `get_num_triangles(0)`) lanciato con `UnrealEditor-Cmd.exe ... -run=pythonscript` (editor chiuso), oppure Python eseguito dall'MCP con l'editor aperto.
- Esito: in Blender 284 triangoli, 16,8 × 14 × 31,9 cm; in Unreal 283 triangoli, stesse dimensioni in cm, pivot alla base, due slot materiale (`M_Ottone`, `M_VetroCaldo`). Scala e assi corretti senza ritocchi.
- Limiti dell'MCP di Blender: l'add-on blocca alcune operazioni (per esempio `read_factory_settings`); dentro il Blender aperto la scena si svuota a mano.

**Regola di lavoro:** si modella nel Blender aperto (avviato con `_tools\blender-mcp.ps1`), così il lavoro si vede. La modalità senza interfaccia si usa solo per operazioni in serie.

**Blender in stile Maya:** attivata la mappa tasti `Industry Compatible` (Alt + mouse per navigare, W/E/R per muovere, ruotare, scalare). Si cambia da Edit > Preferences > Keymap.

## Skill nano-code2video, per teaser e filmati da codice (2026-12-24)
Fonte: `github.com/NVlabs/nanolize`, cartella `nano-skill/nano-code2video`, Apache 2.0, commit `e9a8f1c` (2026-12-23). Decisione dell'utente del 2026-12-24, dopo il primo teaser di Damn Cactus: si riusa. Dal 2026-12-26 è installata globale (`~/.claude/skills/nano-code2video`) e prima di usarla si chiede sempre all'utente: questa o qualcosa di più semplice. Copia in `_sandbox/_esterni/nanolize`, in locale; chi collabora la scarica da sé:

```
git clone https://github.com/NVlabs/nanolize.git _sandbox/_esterni/nanolize; git -C _sandbox/_esterni/nanolize checkout e9a8f1cde0f42a4d872ef262871bb54c50eaa5dc
```

Per ora solo Blender, provata su un gioco: esempio completo in `DamnCactus/07_progetti/blender/teaser/`. Per filmati con scene già in Unreal lo strumento resta Sequencer.

- **Cosa si prende:** una tabella `SHOTS` con tempi, camera, bersaglio, lente, fuoco e movimento di ogni inquadratura; tutto in funzione del tempo; un foglio di provini prima del render completo.
- **Una camera per inquadratura**, legata da un marcatore: con una camera sola il motion blur attraversa gli stacchi.
- **Ritmo:** stacchi e colpi su una griglia di mezzo secondo, inquadrature brevi all'inizio, camera che arriva di colpo e poi rallenta, silenzio prima del momento forte (la v001, con quattro inquadrature lente nei primi 15 secondi, all'utente è sembrata lenta).
- **Scritte dentro la scena**, solide e con lo stesso carattere e materiale del titolo; mai sovrapposte piatte (bocciate dall'utente).
- **Provino, poi anteprima in movimento** a un quarto di risoluzione, poi il render: a schermo, al massimo due processi sulla stessa scheda video (tre insieme vanno più piano).
- **I fotogrammi già fatti si mettono al sicuro** in una cartella che nessuno script cancella: colore, audio e montaggio si rifanno in pochi secondi, il render no.

## Skill di Scenario, solo la parte gratuita (2026-12-20)
Fonte: `github.com/scenario-labs/skills`, MIT, commit `ba5474f` (2026-12-14). Decisione dell'utente del 2026-12-20: si prende tutto ciò che non è a pagamento. Copia in `_sandbox/_esterni/scenario-skills`, in locale; chi collabora la scarica da sé:

```powershell
git clone https://github.com/scenario-labs/skills.git _sandbox/_esterni/scenario-skills; git -C _sandbox/_esterni/scenario-skills checkout ba5474f9524b504f77834029e88bc6eac863325d
```

**Si consultano, non sono skill attive.** Le nostre skill rimandano qui; si apre la `SKILL.md` del solo argomento che serve. Se dicono una cosa diversa dalle nostre schede, **valgono le schede** (librerie prima, concept, materiali in Unreal, modelli in locale per ciò che non si trova).

| Lavoro | Cartella in `skills/` | Stato da noi |
|---|---|---|
| Pulizia e retopologia di mesh generate | `dcc/blender/scenario-blender-retopology` | moduli caricati in Blender 5.3.1, non provata su un asset |
| Controllo prima dell'export (parti staccate, z-fighting, normali, scala) | `dcc/blender/scenario-blender-expert`, `bx_audit.deliverable()` | test passati; girato sul robot di ProvaRobot e sulla stufa del Faro, dove ha trovato due facce sovrapposte (z-fighting) che `controllo_pezzo.py` non cerca. Si aggiunge a `controllo_pezzo.py`, che guarda un pezzo alla volta |
| Export FBX e GLB con rilettura | `dcc/blender/scenario-blender-export` | test passati; preset `unreal` mai importato nel motore, nemmeno dagli autori |
| Forme dure | `dcc/blender/scenario-blender-hard-surface` | provata il 2026-12-20 su un prop nuovo, la stufa del Faro (`_sandbox/Faro/07_progetti/blender/props/stufa_scenario`): due giri, forme dalla tavola misurata, controlli passati; piaciuta all'utente, che il 2026-12-20 ha chiesto di riprovare con il robot (`_sandbox/ProvaRobot/07_progetti/blender/robot_v3`: 82 pezzi, tre giri, piaciuto). `HS.review` va in errore con il commit fissato (passa un argomento in meno a `bx_review`): si aggira chiamando `bx_review.review` sulle copie. Strada da script riaperta il 2026-12-20 (scheda 03, sezione C) |
| UV e bake, rig, animazione, capelli, scultura, geometry nodes, luce | `dcc/blender/scenario-blender-*` | rig: test passati su pesi, pose e forme del viso; il resto solo caricato |
| Unreal: animazione, gameplay, luce, materiali, prestazioni, effetti, livelli | `game-engines/unreal/scenario-unreal-*` | **solo da leggere**: scritte per la 5.8 su Mac e mai eseguite nel motore dagli autori. Script non provati |
| Maya, ZBrush, 3ds Max, After Effects, Unity, Godot, Roblox | `dcc/`, `game-engines/` | scaricate, non usate né provate |

- **Escluse perché usano il servizio a pagamento:** le 87 skill fuori da `dcc/` e `game-engines/`, `scenario-3dsmax-generation`, `scenario-blender-blockout` (guida un video generato) e i plugin di Scenario. Mai collegare il loro server MCP senza ok (regola 6).
- **Controllo del codice (ricerca mirata, non lettura riga per riga):** nessun accesso a internet né cancellazione di file nelle famiglie Blender e Unreal. Godot e Roblox scaricano strumenti propri.
- **Test degli autori su Blender 5.3.1:** i 97 test che girano dentro Blender passano tutti (dichiarano la 5.2).

## Plugin valutati (non installati)

| Plugin | Cosa fa | Costo / rischio |
|---|---|---|
| Scenario per Blender | Concept, mesh, rig, materiali PBR, audio da dentro Blender, con MCP locale | Crediti a pagamento; sperimentale; MCP locale senza credenziali; chiavi salvate in chiaro nelle preferenze |
| Marso (Blender + Unreal) | Materiali PBR da prompt o immagine, retexture parziale, libreria asset personale | Crediti a pagamento; il video che lo presenta è sponsorizzato |
| Sensei environment workflow | Da un'immagine a un ambiente completo in Blender, poi Unreal | Gratis (MIT), Blender 5.2+; installa cartelle sue nel progetto: provarlo in `_sandbox` |
| Mr. Mak Workspace | App desktop con chat + pagine progetto, 20 skill | Gratis (MIT); è un'app in più, la nostra struttura copre già memoria e contesto. Si prende solo la vista d'insieme (bacheca del gioco, prompt 1 di `ricerca/stefan/PROMPT_DOPO_AUDIT.md`) |
| Higgsfield | Abbonamento con molti modelli di immagine, video e 3D, MCP | **Non si usa, mai** (decisione dell'utente del 2026-12-16): è servito solo a capire quali strumenti usa Stefan |
| fal.ai (Patina e altri) | Modelli a consumo via API | Non si usa (decisione del 2026-12-16): con il nostro setup le immagini passano dall'API di Nano Banana e il 3D dai modelli locali |
| Unreal Canvas (5.9) | Generazione di immagini, video e mesh dentro l'editor | Sperimentale; usa le proprie chiavi API |

## Sicurezza
- Le chiavi API non vanno mai in file dentro il repository. Si tengono in variabili d'ambiente utente.
- I server MCP locali non hanno autenticazione: un agente collegato può lanciare generazioni a pagamento. Tenere attivi solo quelli in uso.

## Prova completa Faro: concept → Blender → Unreal (2026-12-13)
Sandbox `_sandbox/Faro`: stanza + 6 prop di contorno, dal GDD al personaggio che cammina, senza fermate. 7 immagini Nano Banana (1 chiave + 6 fogli fronte/lato).
- **Progetto Unreal senza launcher:** si copiano `Templates/TP_ThirdPersonBP/Content/ThirdPerson` (senza la mappa) e i pacchetti `TemplateResources/High/Characters` e `Input` in `Content/Characters` e `Content/Input` (il nome del pacchetto è la cartella di montaggio), più le `.ini` con il nome sostituito. Manny e i controlli funzionano subito.
- **Python in Unreal:** con `-run=pythonscript -nullrhi` i materiali non si compilano e alcuni sottosistemi (StaticMeshEditorSubsystem) non esistono. Usare `UnrealEditor.exe progetto -ExecutePythonScript=script.py`: apre l'editor completo, esegue e chiude.
- **MCP di Unreal, sintassi provata:** `call_tool` con `toolset_name` (es. `EditorToolset.EditorAppToolset`) e `tool_name` corto (`StartPIE`); `execute_python` vuole `script: {language: "Python", content: "..."}` e sta nel toolset `editor_toolset.toolsets.python_scripting.PythonScriptingTools` (nome letto il 2026-12-20). Utili: `StartPIE`/`StopPIE`, `InputToolset.ApplyInput` (tasti W/A… al personaggio), `SceneCaptureToolset.CaptureGameViewport` (immagine della viewport).
- **Screenshot da consegnare:** `HighResShot 1920x1080` eseguito nel mondo PIE da Python (`unreal.SystemLibrary.execute_console_command`) salva in `Saved/Screenshots/WindowsEditor` a 16:9 anche se la viewport dell'editor è bassa.
- **Esposizione:** con metodo manuale e camera fisica spenta, il bias è in stop: positivo schiarisce. Per una stanza notturna con lanterna da 60 cd: -2,5.
- **Coordinate Blender → Unreal** (export Forward -Y, Up Z): Unreal (x, y, z) = Blender (-y, -x, z) × 100; yaw Unreal = -rotazione Z di Blender.

## Provare il gioco direttamente (2026-12-13)
- `_tools\prova-gioco.ps1 -Gioco <cartella>` apre la finestra di gioco sul livello predefinito, senza editor. `-Cattura file.png` salva anche un'immagine della finestra, per controllare il risultato senza aprire nulla a mano. Si esce con Alt+F4.
- `_tools\gioca-finestra.ps1 -Azioni "a:1200","e","foto:passo.png"` guida la finestra di gioco già aperta: tiene premuti i tasti (codici di scansione, come li legge il gioco), preme E, ruota la visuale e salva immagini della sola finestra (anche quando una cattura a schermo intero non la vede). Serve per giocare da soli un giro e controllare ogni passo. Mentre gira, mouse e tastiera vanno lasciati stare: la finestra di gioco prende il mouse. Dal 2026-12-16 la prova è protetta: avviso a schermo con conto alla rovescia, stop se le finestre di gioco sono più di una, immagini scartate e una ripetizione se arriva input esterno, stop al secondo disturbo (dettaglio e codici di uscita in `metodo/12_collaudo.md`). Si lancia con `&` da PowerShell: con `powershell -File` l'elenco delle azioni arriva come una stringa sola.
- Funziona anche con l'editor aperto sullo stesso progetto (parte un secondo processo).
- Gli script Python che costruiscono un livello non devono cancellare e ricreare la mappa: da editor aperto la mappa resta in memoria e gli attori finiscono in un livello temporaneo. Si carica la mappa e si svuota.
- Mai `-nullrhi` per script che creano materiali: senza grafica non si compilano.
- Stanze piccole e camera in terza persona: il braccio da 4 m del template finisce nei muri. Sotto i 6 m di stanza va accorciato (Faro: 2,1 m) e il giocatore deve partire ad almeno 1,5 m dal muro alle spalle.
- L'output di `print` di `execute_python` via MCP non torna indietro: per leggere un esito lo script lo scrive in un file.

## Megascans da Fab e materiali in Unreal (2026-12-13, provato su Faro)
- Le superfici Megascans si aggiungono dalla finestra Fab dell editor (pulsante Fab nel Content Browser, "Aggiungi al progetto", qualita media = 2K). Arrivano in `/Game/Fab/Megascans/Surfaces/<nome>/Medium/.../Textures` come tre mappe: `_B` colore sRGB, `_N` normal, `_ORM` maschere (R occlusione, G roughness, B metallic).
- Dopo un aggiunta da Fab vanno salvati i pacchetti (`EditorLoadingAndSavingUtils.save_dirty_packages`): finche restano solo in memoria, la finestra di gioco di `prova-gioco.ps1` non li trova e mostra superfici lisce.
- Unreal accetta solo mouse reale: per pilotare la finestra Fab serve il controllo a schermo intero.
- Nodo Noise del materiale: la posizione mondo e gia il suo default e la scala e una proprieta (`scale`), non si collega un Multiply al pin Position da Python.
- `StaticMesh.get_num_triangles(0)` ha dato un numero piu basso del reale; il conteggio giusto viene da `get_static_mesh_description(0).get_triangle_count()`. Misurato il 2026-12-16 su 250 mesh del Faro: i due numeri sono uguali sulle mesh senza Nanite e diversi su tutte quelle con Nanite acceso, dove `get_num_triangles(0)` conta la mesh di ripiego (fallback) e non il sorgente (tavolo Megascans: 584 contro 20.782; `SM_StanzaFaro`: 972 contro 1.112). Il budget si confronta con il numero della descrizione.
- Al primo avvio dopo materiali nuovi il gioco compila gli shader: la prima cattura puo mostrare il materiale grigio di default.

- **Assi FBX Blender -> Unreal (2026-12-13):** con Forward -Y / Up Z una mesh esportata all origine arriva in Unreal come (x, -y), non (-y, -x). Per piazzare luci o oggetti rispetto a una mesh importata, misurare la sua bounding box in Unreal invece di fidarsi di una formula.
- **Lumen in interni:** stanza a pezzi separati (muri, pavimento, soffitto), `r.RayTracing=True` e `r.Lumen.HardwareRayTracing=True`; i valori di luce si regolano sull immagine della finestra di gioco, partendo bassi (un rect light da 900 lm in una stanza di 6 m brucia tutto con esposizione manuale).
- **Ricostruzione in un colpo:** `07_progetti/unreal/ricostruisci_tutto.py` a editor chiuso (esempio nella sandbox del Faro, non nel repository) (materiali + import + livello).

## Dal concept al modello (`_tools/modello_da_concept/`)
- `misura_concept.py <cartella>`: legge `tavola.json`, divide le viste in classi di colore, scrive `misure.json`, `misure.npz`, `misure_classi.png`. Serve Pillow e numpy nel Python di sistema.
- `confronto_concept.py`: si esegue nel Blender aperto con `CARTELLA` e `USCITA`; rende il modello dalle viste della tavola e in tre quarti.
- `confronto_impagina.py <cartella>`: impagina il foglio e stampa la sovrapposizione delle sagome.
- Esempio completo: `_sandbox/Faro/07_progetti/blender/guardiano_lowpoly/` (locale). Metodo in `PIPELINE.md`.


## foil: UV automatiche da riga di comando (installato il 2026-12-14)
- Cos e: `codepawl/foil`, open source, licenza MIT. Prende un OBJ a triangoli e lo restituisce con le UV: sceglie le cuciture (nelle pieghe e nei punti poco visibili), spiana le isole e le impacchetta in un atlante quadrato unico. Niente UDIM.
- Dove sta: sorgente in `<strumenti_esterni>\foil` (revisione `0ab1d81` del 2026-12-11), programma in `<strumenti_esterni>\foil\target\release\foil.exe`. Rust 1.100.1 installato con winget in `<strumenti_esterni>\rust` (variabili utente `RUSTUP_HOME` e `CARGO_HOME`). Per ricompilare: `cargo build --release -p foil-cli --locked` dalla cartella del sorgente.
- Uso: `foil.exe --input mesh.obj --output mesh_uv.obj --stats stat.json`. Opzioni: `--margin-px`, `--res`, `--sd-limit`, `--no-weld`.
- Prova fatta (toro da 2048 triangoli piu un cubo): 36 millisecondi, 21 isole, coordinate tutte dentro 0-1, stesso numero di triangoli in uscita. Il toro esce come un isola grande messa in diagonale piu una decina di schegge; le facce del cubo come quadrati dritti.
- Quando usarlo: mesh dei generatori 3D (triangoli sporchi) e pezzi irregolari, al posto dello Smart UV di Blender. Va bene per le mappe da bake. Per le texture piatte dipinte sul layout restano le UV costruite a mano: le isole di foil non sono allineate agli assi.
- Limiti visti: dalla riga di comando non si possono imporre cuciture ne passare i gruppi di poligoni (lo fa solo la libreria); non ha un addon per Blender, quindi si passa da export e import OBJ via script. Non ancora provato su un modello vero ne confrontato con UV fatte a mano.


## Script in _tools
Elenco completo di ogni file di `_tools` (verificato il 2026-12-15; cancello, controlli e prova protetta aggiunti il 2026-12-16). Dove gira: PS = PowerShell; Py = Python di sistema (serve Pillow/numpy dove indicato); Blender = dentro il Blender aperto (MCP o `blender -b --python`); Unreal = dentro l'editor, via MCP `execute_python` o `UnrealEditor-Cmd.exe`. Gli script descritti sopra hanno qui solo un rimando.

| File | Cosa fa | Come si lancia | Dove gira |
|---|---|---|---|
| `nuovo-gioco.ps1` | Crea un gioco copiando `_template` (PascalCase, 3-31 caratteri) | `-Nome <Nome>` (`-Sandbox` per una prova) | PS |
| `prova-gioco.ps1` | Apre la finestra di gioco sul livello di prova, senza editor; vedi "Provare il gioco direttamente" | `-Gioco <cartella> [-Mappa] [-Risoluzione] [-SchermoIntero] [-Cattura file.png]` | PS |
| `gioca-finestra.ps1` | Guida la finestra di gioco aperta (tasti anche tenuti durante una foto, mouse, clic, foto) con la prova protetta: annuncio e conto alla rovescia, una sola finestra, ripetizione dopo un input esterno; vedi "Provare il gioco direttamente". Ha preso il posto di `guida-gioco.ps1`, tolto il 2026-12-16 | `-Azioni "a:1200","giu:w","foto:x.png","su:w" [-Cartella] [-Gioco] [-ContoAllaRovescia]` | PS |
| `cancello.ps1` | Cancello di un passaggio: controlli automatici (asset in lista, nomi, file su disco e recenti, mesh per la modellazione), esito in `08_test/cancelli/` del gioco, riga in `00_design/COSTI.csv` a cancello verde; vedi `harness/CANCELLI.md` | `-Gioco <cartella> -Asset <nome> -Passaggio <nome>` (`-Apri` all'inizio; `-File`, `-AMano`, `-Oggetto`, `-Origine`, `-Budget`, `-Bocciature`, `-Crediti`, `-SpesaUsd`, `-Note`) | PS (lancia Blender senza interfaccia) |
| `bacheca.ps1`, `bacheca.py` | Bacheca del gioco: una scheda per asset con passaggio, stato, livello, iterazioni in fila, ultimo esito del cancello; filtri per passaggio e stato; pagina statica pubblicabile; la lancia `cancello.ps1`; vedi `CONVENZIONI.md`, "Bacheca del gioco" | `bacheca.ps1 -Gioco <cartella> [-Apri]`; prova: `python _tools/bacheca.py --prova` | PS e Py (Pillow per ridurre le immagini) |
| `controlli/mesh.py` | Controllo di mesh su `.blend` o `.fbx`: quota di quad, facce oltre quattro lati, spigoli non manifold, facce doppie o ad area zero, vertici sciolti, triangoli contro il budget, scala, origine; esito in JSON, codice 0 verde, 1 rosso, 2 errore | `blender -b --python _tools/controlli/mesh.py -- --file <file> [--budget N] [--uscita esito.json] [--oggetto Nome] [--origine base\|centro\|libera]` | Blender senza interfaccia |
| `controlli/nomi.ps1` | Funzione `Test-NomeFile`: caratteri ammessi (regola 2) e convenzione dei nomi pubblicati e di lavoro | dot-source, usata da `cancello.ps1` | PS |
| `controlli/asset_list.py` | Legge `ASSET_LIST.md` e dice se un asset è "approvato" (regola 16) | `python asset_list.py <ASSET_LIST.md> <Asset>`; importato da `unreal_importa_fbx.py` | Py (solo libreria standard) e Unreal |
| `controlli/prova_controlli.ps1` | Prova dei controlli: genera i casi, esegue mesh, nomi, "approvato" e cancello su un gioco finto, confronta con `prove/attesi.json` | senza argomenti (`-Tieni` conserva la cartella temporanea) | PS (lancia Blender senza interfaccia e Python) |
| `controlli/prove/genera_casi.py` | Genera i casi di mesh: buona a quad, a triangoli, con difetti, più l'FBX della buona. I file generati non stanno nel repository | `blender -b --python ... -- <cartella>`; lanciato da `prova_controlli.ps1` | Blender senza interfaccia |
| `build-gioco.ps1` | Build pacchettizzata con `RunUAT BuildCookRun` in `09_delivery/build/<Config>/`, registro in `08_test/build/`; si ferma se c'è una finestra di gioco aperta sul progetto. Codici: 0 riuscita, 1 errore prima di partire, 2 build fallita. Collaudo sulla build: `metodo/12_collaudo.md`, passo 5b | `-Gioco <cartella> [-Config Development\|Shipping] [-Avvia] [-Risoluzione 1600x900]` | PS (lancia RunUAT; serve Visual Studio) |
| `installa-vibeue.ps1` | Installa VibeUE in un gioco al commit letto (`e29c705`, ramo `5-9`): scarica una volta in `<strumenti_esterni>\_scaricati\VibeUE_<commit>`, copia nel `Plugins\VibeUE` del progetto solo i pezzi del plugin con la marca `VIBEUE_COMMIT.txt`, compila l'editor, registro in `08_test/build/`. Si ferma se l'editor è aperto o se c'è già un'altra versione (`-Reinstalla` per sostituirla). Codici 0/1/2. Provato sul Faro il 2026-12-16: 45 s, 30 toolset caricati. Solo con l'ok dell'utente per quel gioco |
| `blender-mcp.ps1` | Apre Blender con `--online-mode` per l'MCP; vedi "MCP di Blender" | `[file.blend]` | PS |
| `concept.py` | Genera concept con Nano Banana usando la bibbia del gioco; vedi `CONCEPT-MEMORIA.md` | `python concept.py <cartella_gioco> <nome> "<prompt>" [--tipo] [--ref] [--formato] [--risoluzione]`; `--modelli` elenca i modelli | Py (solo libreria standard; chiave in variabile d'ambiente) |
| `unreal_importa_fbx.py` | Importa un FBX pubblicato e stampa triangoli (contati con `get_static_mesh_description(0).get_triangle_count()`) e dimensioni. Rifiuta l'import se l'asset non è "approvato" in `00_design/ASSET_LIST.md` del gioco (regola 16). Provato dentro Unreal 5.9 il 2026-12-16 (commandlet): rifiuto di un asset non approvato, import di uno approvato (cubo di prova: 192 triangoli, 80 cm, come in Blender) | Variabili `GIOCHI_FBX` e `GIOCHI_DEST` (facoltative `GIOCHI_ASSET`, `GIOCHI_ASSET_LIST`, `GIOCHI_TOOLS`), poi `UnrealEditor-Cmd.exe progetto -run=pythonscript -script=...` | Unreal |
| `unreal_clic.py` | Clic su un elemento dell'interfaccia dell'editor cercato per testo (WidgetFinder + WidgetExecutor), senza prendere lo schermo | `TESTO`, `FINESTRA`, `exec(open(...).read()); await clicca()` | Unreal (MCP) |
| `unreal_ripara_materiali.py` | Salva i flag di utilizzo mancanti dei materiali e spegne Nanite sulle mesh con vetri | `CARTELLA="/Game/Faro"; exec(open(...).read())` | Unreal (MCP, editor aperto) |
| `modello_da_concept/misura_concept.py` | Misura la tavola modello sui pixel: classi di colore, `misure.json`, `misure.npz`; vedi "Dal concept al modello" | `python misura_concept.py <cartella>` | Py (Pillow, numpy) |
| `modello_da_concept/confronto_concept.py` | Rende il modello dalle viste della tavola e in tre quarti (parte Blender del foglio di confronto) | `exec` con `CARTELLA`, `USCITA` (`GRIGIO`, `OGGETTO` facoltativi) | Blender |
| `modello_da_concept/confronto_impagina.py` | Impagina il foglio di confronto e stampa la sovrapposizione delle sagome (sotto 0,90 si corregge) | `python confronto_impagina.py <cartella>` | Py (Pillow, numpy) |
| `modello_da_concept/giro_grigio.py` | Rende il modello in grigio da 8 direzioni x 3 altezze, controllo prima di UV e texture | `exec` con `CARTELLA`, `ALTEZZA` (`TESTA_Z` facoltativa) | Blender |
| `modello_da_concept/giro_impagina.py` | Impagina il giro in grigio in un foglio per corpo e testa | `python giro_impagina.py <cartella> <foglio.png>` | Py (Pillow) |
| `modello_da_concept/texture_piatta.py` | Texture piatta 1:1 sul layout UV (colore pieno per faccia, export a parte, mai proiezione) piu il layout UV | `exec` con `OGGETTO`, `COLORI`, `LATO`, `USCITA`, `USCITA_LAYOUT` (`UV_PRONTE`, `SOLO_FILE`) | Blender |
| `forme_dure/` (elenco in `LEGGIMI.md`) | Catena completa delle forme dure, dal concept alla prova in gioco; scheda 13, regola 26 | `passi.py` nel Blender aperto, gli altri come scritto in testa a ciascuno | Blender, Py (uv), PS, Unreal (MCP) |
| `mesh_generata/pulisci_mesh.py` | Pulisce una mesh da generatore 3D: buchi, grinze, dissolve delle facce complanari, pieghe; restituisce i conteggi prima e dopo | `exec` con `OGGETTO` (`ANGOLO_SPIGOLO`) | Blender |
| `mesh_generata/liscia_facce.py` | Toglie le sfaccettature di Pixal3D dalla mesh densa, tenendo fermi i dettagli | `uv run --no-project --with numpy --with scipy python liscia_facce.py densa.glb liscia.npz` | uv |
| `mesh_generata/rete_adattiva.py` | Alleggerisce la mesh lisciata: triangoli larghi sul liscio, fitti sui dettagli; più pesi in un lancio | `blender -b --factory-startup -P rete_adattiva.py -- liscia.npz alta.glb=600000 gioco.glb=24000` | Blender |
| `animazione/asf_amc_a_bvh.py` | Converte il mocap CMU (.asf + .amc) in .bvh per Blender | `python asf_amc_a_bvh.py <scheletro.asf> <clip.amc>... [--uscita] [--fps 30]` | Py (numpy) |
| `animazione/foglio_fotogrammi.py` | Impagina un foglio di fotogrammi per vista con numero e titolo | `python foglio_fotogrammi.py <cartella> <nome> <uscita.png> [--titolo] [--fotogrammi]` | Py (Pillow) |
| `animazione/strobo_appoggio.py` | Foglio strobo di una clip con root motion: tracce dei piedi, fonte contro retargetata | `python strobo_appoggio.py <pose.json> <uscita> [--ogni 5] [--soglia 2]` | Py (Pillow) |
| `audio/audio_standard.py` | Porta i WAV allo standard (48 kHz 24 bit, LUFS per tipo, loop chiusi) e misura i livelli | `python audio_standard.py standardizza manifesto.json` oppure `misura file.wav [--serie 1.0]` | Py (serve ffmpeg nel PATH) |
| `audio/analisi_giro.py` | Incrocia il WAV di un giro registrato con le righe AUDIO del log: livello prima e dopo ogni evento | `python analisi_giro.py giro.wav gioco.log [--inizio] [--json]` | Py (serve ffmpeg nel PATH) |
| `collaudo/scena_controllo.py` | Controllo di scena dopo la posa: appoggio (sospesi), compenetrazione, passaggi della capsula sui punti del giro, vani contro l'asset; tabella in JSON, cattura dall'alto, oggetti segnalati selezionati in viewport. Fuori da Unreal disegna la vista dall'alto segnata | Unreal: `exec(...)`, `await controlla(<config.json>)`; prova: `await prova()`. Poi `python scena_controllo.py pianta <esito.json>` | Unreal (MCP, editor aperto, gioco fermo; serve Geometry Script, attivo di default) e Py (Pillow) |
| `collaudo/registro_collaudo.py` | Costruisce `BPC_RegistroCollaudo` (il gioco scrive nel log posizione, stato, ossa, tasti; tasto F = prossimo punto di prova, Invio = camera fissa), lo aggancia al personaggio, prepara punti e camere di una prova. Il componente dorme senza `-CollaudoAzione` | `exec(...)`, `await costruisci()`, `aggancia(<BP personaggio>)`, `prepara(<config.json>)` con il livello di prova aperto | Unreal (MCP, editor aperto, finestra di gioco chiusa) |
| `collaudo/collaudo_azione.py` | Collaudo di un'azione: apre il gioco, guida la finestra con `gioca-finestra.ps1`, legge il log, dà passa o non passa sui cinque criteri della scheda 07, salva due foto da camere fisse. Codici: 0 passa, 1 non passa, 2 prova non valida | `python collaudo_azione.py <config.json>`; `--analizza <log>` rifà solo i conti; `--prova` caso buono e cattivo senza gioco | Py (solo libreria standard; lancia PowerShell e il gioco) |
| `geometria/imperfezioni.py` | Imperfezioni misurate per la geometria da script (fuori piombo 1,2 cm, grana 3 mm, rotazione 0,6 gradi, seme fisso), vano aperto dall'ingombro dell'asset, controllo della geometria "perfetta" | modulo: `superficie`, `pezzi`, `apri_vano`, `controlla`; da riga di comando `blender -b [file] --python imperfezioni.py -- --controlla <prefisso>` oppure `-- --prova [cartella] [--mostra]` | Blender (aperto o senza interfaccia) |
| `azione_sample/LEGGIMI.md` | Procedura per aggiungere a un personaggio un'azione da un progetto di esempio di Epic | Si legge, non si lancia | documento |
| `azione_sample/copia_dal_sample.ps1` | Copia nel gioco le clip dell'azione con tutte le dipendenze, senza toccare i file presenti | `-Config <azione>.json` (finestra di gioco chiusa) | PS (lancia `UnrealEditor-Cmd.exe`) |
| `azione_sample/dipendenze.py` | Elenca le clip e tutto da cui dipendono nel progetto di esempio | Lanciato da `copia_dal_sample.ps1` (variabile `AZIONE_CFG`) | Unreal (progetto di esempio) |
| `azione_sample/azione.py` | Retarget, controlli, pose per il foglio, montage e tasto dell'azione | `exec(...)`, poi `await prepara(cfg)` e `await collega(cfg)` | Unreal (MCP, editor aperto) |

Script citati sopra ma che non stanno in `_tools`: `crea_lanterna.py` e `ricostruisci_tutto.py` (esempio nella sandbox del Faro, non nel repository).

## Dati di questa installazione
I percorsi cambiano da macchina a macchina: ognuno li scrive nel suo `_tools/macchina.json` (modello `_tools/macchina.esempio.json`, vedi AVVIO.md); `<strumenti_esterni>` in questa pagina è la voce omonima. Dischi e PC di chi lavora stanno nel suo `CLAUDE.local.md` (regole 7 e 9).

- **Unreal:** sempre l'ultima versione stabile (5.9 a dicembre 2026).
- **Git LFS:** i file binari pesanti (immagini, 3D, Unreal, Substance, audio e video: l'elenco esatto e in `.gitattributes`) passano da LFS; git tiene solo un puntatore. Il testo ha sempre fine riga LF, tranne i `.ps1` (CRLF). Cache di Unreal, build e segreti sono esclusi dal repository; le cartelle vuote hanno un `.gitkeep`.
