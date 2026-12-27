# 13 — Forme dure: la catena completa

Dal concept al personaggio che si muove in gioco, tutto da script e senza crediti a pagamento. Nata sul robot di ProvaRobot, approvato dall'utente il 2026-12-20 ("questo workflow ha funzionato alla grande"): **dal 2026-12-20 ogni lavoro di questo tipo si fa così** (regola 26). Strumenti in `_tools/forme_dure/`, già provati rifacendo il robot da zero in un progetto nuovo. Sigle come nelle altre schede.

## Quando vale
- **Sì:** robot, macchine, mobili, attrezzi, armi, veicoli, architettura: cose fatte di pezzi rigidi che si misurano con il righello.
- **No:** visi, mani vere, stoffa, animali, piante. Vanno al generatore (scheda 03, B).
- **Misto** (un uomo con un'armatura): l'organico dal generatore, i pezzi duri da qui.
- **Prima si cerca in libreria** (regola 18). Se una base c'è, si modifica quella e questa scheda serve solo per i pezzi che mancano.
- Provata su **un personaggio** e su **un prop fino alla pubblicazione** (macchinetta, 2026-12-25: forme, UV, texture, vetro, FBX). Per un prop nuovo manca ancora la prova in Unreal.

## Cosa si chiede all'utente
Tre volte, e nient'altro: **il concept**, **il foglio modello e texture accanto al concept** (regola 16), **la prova in gioco**. Le forme si mostrano in Blender mentre nascono, senza fermarsi ad aspettare. Tutto il resto lo decidono i controlli qui sotto.

## I passi
Cartella dell'asset: `<gioco>/07_progetti/blender/<asset>/`, con tre file scritti per lui: `asset.json` (misure, colori, usura, camera), `crea.py` (le forme), `ossa.py` (solo personaggi). Si scrivono guardando `_tools/forme_dure/esempio_robot/`; le forme dell'esempio non si copiano. Comandi esatti in testa a `passi.py`.

| # | Passo | Comando | Si va avanti se |
|---|---|---|---|
| 1 | **Concept e tavola** di fronte e di lato (schede 01, 02). Le quote vengono dalla tavola, **forme e spessori dal concept** | | concept approvato |
| 2 | **Le forme a parole**, in testa a `crea.py`: parte, forma vista, strumento. Mai la primitiva più vicina | | ogni parte del concept ha una riga |
| 3 | **Camera del concept** da 10-20 punti riconoscibili (`punti_concept`) | `camera_concept.py` | errore mediano sotto 10 px su 1932; un punto molto sopra gli altri si corregge |
| 4 | **Modello** pieno | `esegui("modello")`, poi `impagina.py` | `passa` vero (`bx_audit`), confronto con il concept guardato a colori. Smussi oltre 0,1: si guarda il pezzo e si corregge se si vede |
| 5 | **Versione da gioco** dallo stesso script | `esegui("gioco")`, poi `impagina.py <asset> controlli_gioco` | come sopra, triangoli nel budget (robot: 22.410) |
| 6 | **UV** | `esegui("uv")` | `layout.png` guardato; nessuna faccia irrisolta in `problemi`; isole che si sovrappongono a se stesse sotto il 3% (robot approvato: al massimo 2,25%). `verdetto` usa soglie più severe delle nostre: si legge, non blocca. Decide il passo 7. Dura 1-3 minuti (occlusione sulla scheda video, se c'è): la chiamata può andare in timeout ma Blender continua; è finita quando compare `texture/uv_esito.json`, e l'esito si legge lì. `sovrapposti_pct` deve essere 0 |
| 7a | **Bozza dei colori** | `dipingi.py <asset> --bozza`, poi `apri("uv")` e `esegui("materiale", C, bozza=True)` | colori, usura e sporco guardati in `controlli_bozza/`: si correggono qui, a 1024 (10-20 secondi). Scritte piccole e graffi sottili si giudicano solo sulla piena |
| 7 | **Texture** (regola 17) | `dipingi.py`, poi `apri("uv")` e `esegui("materiale")` | texel sovrapposti nessuno, fuori 30-243 vicino a zero |
| | **STOP: ok dell'utente su modello e texture** | | ok esplicito |
| 8 | **Rig rigido**, ossa con i nomi del manichino, perni al centro degli snodi modellati | `apri("uv")`, `esegui("rig")`, `foglio_pose.py` | 0 vertici non rigidi; nelle 12 pose i contatti nuovi sono solo sfioramenti agli snodi, guardati uno a uno |
| 9 | **Pubblicazione** | `apri("rig")` (prop: `"uv"`), `esegui("pubblica")`, `verifica_fbx.py`, `cancello.ps1` | stessi triangoli, altezza giusta, 1 materiale (2 con parti trasparenti: `Corpo` e `Vetro`), radice `root`; cancello verde |
| 10 | **Unreal** | `crea_progetto.ps1` se manca, poi `unreal_personaggio.py` via MCP. Prop: `_tools/unreal_importa_fbx.py` | esito `verde` in `08_test/<asset>_unreal.json` |
| 11 | **Prova in gioco** | `prova-gioco.ps1`, `collaudo_movimento.ps1` | codice 0 **e foglio guardato**: la corsa è una corsa, spalle attaccate, piedi a terra |
| | **STOP: l'utente gioca** (finestra aperta, regola 14) | | |

## Limiti di giri
Tre giri per il modello. Se al terzo è ancora lontano ci si ferma e si dice (regola 22). Prima dello stop guarda il `revisore-somiglianza`; le sue stime si verificano sulle misure.

## Cosa controlla da solo il passo in Unreal
Soglie prese dal robot: da rivedere quando ci sarà un secondo personaggio.
- La spalla non scorre sul busto (0,1 cm): le clavicole restano ferme nel retarget.
- La suola ha lo stesso angolo di quella del manichino (0,5 gradi) e poggia a terra (1,5 cm).
- Il piede avanza quanto il corpo, come nella clip del manichino (5%).
- Alle velocità di camminata e corsa suona **la clip giusta al 100%**. Il robot era stato approvato mentre, correndo, suonava la camminata: nessun numero lo guardava.

## Parti trasparenti (solo prop)
Una classe con `tipo: "trasparente"` (vetrine, oblò, bottiglie) diventa un secondo materiale sullo stesso FBX, con la sua texture `T_<nome>_V`: colore e, nel canale alfa, opacità. Non fa ombra sull'occlusione e non nasconde ciò che ha dietro. `opacita` è il minimo, lo sporco la alza; polvere e crepe si disegnano in `texture_extra.py` cambiando `C` e `OP`. `vetro` resta per il vetro **opaco** (schermi, visiere).

## Parti che si muovono o si scambiano (solo prop)
Dal 2026-12-26, provato sulla macchinetta di Damn Cactus. In `asset.json`, `parti`: nome, pezzi, perno, asse, corsa di prova e, se segue un'altra parte, il padre. `esegui("parti")`, dopo il passo 5 e di nuovo dopo il 7, muove ogni parte lungo la sua corsa, elenca le compenetrazioni nuove e fotografa le pose di `foto_parti` in `controlli_parti/`. Si va avanti con zero contatti nuovi, o spiegati uno a uno. Un interno in un pezzo solo che attraversa uno sportello non lo lascia aprire: si divide in due. `pubblica` esporta un FBX per parte, con l'origine nel suo perno, più il corpo fermo; posizioni, padri e assi in `parti.json` (il verso delle rotazioni si prova al primo import).

## Scritte e pezzi da guardare da vicino
Un atlante solo dà a tutti gli stessi pixel per metro: su una macchina da 1,75 m a 4096 sono circa 590, e una cifra di 4 cm ne riceve 25. In `asset.json`, `"densita": {"<pezzo>": 4}` dà a quel pezzo quattro volte i pixel per metro degli altri. Chi ha cifre, tasti o etichette aggiunge anche un primo piano a meno di un metro in `primi_piani` e lo guarda prima di mostrare il modello (osservazione dell'utente, 2026-12-26).

## Limiti noti
- Parti trasparenti: in Unreal il materiale del vetro va fatto a mano e non è ancora provato. Sui personaggi il passo `rig` si ferma e lo dice.
- Sulle rampe un piede resta un po' sollevato: l'adattamento dei piedi al terreno del manichino è spento perché su proporzioni diverse apre le gambe. Da rifare sulle gambe del personaggio solo se il gioco ha pendenze.
- Le animazioni sono quelle del manichino: un carattere suo nel movimento è un lavoro a parte, se l'utente lo chiede.
- Scheletro **umanoide**. Quattro zampe, ruote o cingoli: passi 1-7 uguali, dal rig in poi si cerca un'altra base (regola 23) e lo si dice prima.
- Servono le skill gratuite di Scenario in locale (`_docs/STRUMENTI.md`); senza, `passi.py` si ferma e lo dice.

## Se qualcosa non torna
Si corregge **lo strumento comune**, non una copia nell'asset, e la lezione va nella scheda del suo contesto. Così il prossimo asset parte già corretto.
