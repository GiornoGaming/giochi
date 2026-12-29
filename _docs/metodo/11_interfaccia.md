# 11 — Interfaccia

Si legge quando si disegna o si costruisce menu, HUD, pausa, opzioni o una schermata nuova.

Sigle: [P n] provato nella prova n; [L] letto e mai provato; [I] ipotesi.

## Ingressi richiesti
- Una scena giocabile dove l'interfaccia si appoggia (livello con le catture vere). [P 10]
- Il gioco espone lo stato che l'HUD mostra: obiettivo, oggetto davanti, inventario, messaggi brevi. [P 10]
- Base cercata (regola 18): Stack O Bot per la struttura, Lyra solo per l'idea dei livelli. Common UI valutato e scartato per cinque schermate; da riconsiderare con molte schermate annidate o multiplayer locale. [P 10]
- Font solo con licenza commerciale libera (SIL OFL), con fonte e obblighi in `_libreria/font/FONTI_LICENZE.md`. [P 10]
- Margine di sicurezza e scala: si disegna a 1080p una volta sola.

## Passi
**1. Concept a direzioni, in HTML.** [P 10]
- Tre direzioni (A, B, C) disegnate in HTML sopra una cattura vera del livello, tre schermate ciascuna (menu, HUD, pausa).
- Costo zero e testi veri: un'interfaccia generata da un modello di immagini ha lettere sbagliate.
- Riferimenti da guardare prima di disegnare: 15.112 schermate divise per tipo e stile (`_docs/FAB-PUNTI-DI-PARTENZA.md`, "OpenGame"). Danno la direzione, non i pezzi. [L]
- Sceglie l'utente.

**2. Tavola dei pezzi.** [P 10]
- Dal concept scelto: ogni pezzo con stati (normale, selezionato, premuto, disabilitato), misure in px a 1080p e colori.
- Fonte unica: un solo file json di stile (nel template `stile_ui.json`). La tavola HTML e lo script di Unreal leggono lo stesso file. Come una LUT di show: si cambia in un posto solo.

**3. Pezzi comuni prima delle schermate.** [P 10]
- Testo (aspetto dal ruolo, tabella `DT_StileTesti`), voce con quattro stati, cursore, tasto (E o X secondo tastiera o pad), pannello (il velo, con uno slot).
- Le schermate sono solo composizione di pezzi.

**4. Regia separata dalla schermata.** [P 10]
- Un controller decide quale schermata sta in cima, il modo di input, la pausa e il salvataggio delle opzioni.
- Le schermate chiedono alla regia attraverso un'interfaccia (`BPI_Regia`) e non fanno niente da sole.
- Parallelo: come il comp separato dal render, si rifà l'interfaccia senza toccare il gameplay.

**5. Aggancio al gioco senza riscriverlo.** [P 10] L'HUD vero ha le stesse funzioni del segnaposto: si cambia solo il tipo della variabile, si mette il controller nella GameMode, si dà un tag alla camera del menu. Se si riesegue il gameplay, si riesegue l'aggancio.

**6. Aggiungere una schermata.** [P 10]
1. Si disegna nel concept HTML della direzione scelta, sopra una cattura del livello.
2. Pezzi nuovi: prima nel json di stile e nella tavola.
3. Una funzione nello script sul modello della pausa: pannello ancorato, testi e voci, ogni voce manda un messaggio alla regia, una funzione porta il focus sulla prima voce.
4. Nella regia: una variabile, la creazione all'avvio, un evento che la mette in cima. Il caso entra anche in "Indietro" (Esc e B) e nel ripristino del focus.
5. Prova in PIE con il pad (focus e navigazione) e una foto che include l'interfaccia.

**7. Regole di costo.** [P 10] Schermate non visibili tolte dalla viewport, non solo trasparenti. Niente binding di proprietà. Sfocatura dello sfondo solo in pausa. Il costo non è stato misurato a parte: da definire.

**8. Criteri di accettazione** (cancello sotto), scritti prima della prova e non dopo.

## Cancello d'uscita
| Criterio | Come | Strumento |
|---|---|---|
| Giro completo con tastiera | menu, opzioni, pausa e ripresa, oggetti, fine con i crediti | `_tools/gioca-finestra.ps1` nella finestra di gioco; in PIE script di prova dell'interfaccia del gioco |
| Giro completo con pad | croce sposta il focus, A conferma, B torna, Start pausa; il segno del tasto passa da E a X da solo | prova in PIE del gioco [P 10] |
| 1080p e 1440p | stesso giro ai due formati, `prova-gioco.ps1 -Risoluzione` | `_tools/prova-gioco.ps1` |
| Margine di sicurezza | nessun elemento nei 96 x 54 px del bordo a 1080p (title safe) | da costruire (audit, proposta 15, riga "Interfaccia") |
| Contrasto misurato | misura sulle immagini della finestra; soglia: da definire. A 1440p ancora da rifare a PC fermo [P 10] | da costruire (audit, proposta 15) |
| Pausa | il gioco è fermo; alla ripresa il personaggio è nello stesso punto (0 cm) e l'obiettivo è lo stesso [P 10] | prova in PIE del gioco |
| Opzioni che funzionano | volume dall'80% al 20% e ritorno: circa -12 dB per un guadagno di 0,25, misurato sulla registrazione [P 10] | `_tools/audio/analisi_giro.py` |
| Esito unico | un comando per passaggio | da costruire (audit, proposta 19) |

Un giro disturbato da input esterno non vale e si ripete (scheda 12). [P 10]

## Stop per l'utente
- Scelta della direzione sul concept HTML.
- Prova a mano dell'interfaccia dopo il cancello verde.
- Il contrasto a 1440p aspetta una prova a PC fermo.

## Strumenti
- Concept HTML in `07_progetti/ui/concept/` del gioco; stile riusabile in `_template/07_progetti/ui/` e `_template/07_progetti/unreal/ui/`; font in `_libreria/font/`.
- `_tools/prova-gioco.ps1`, `_tools/gioca-finestra.ps1` (tasti, `clic:x,y`, `punta:x,y`, foto della finestra).
- Foto che include l'interfaccia: `CaptureGameViewport`, non `HighResShot`. [P 10]
- Parallelo VFX: UMG è un comp a livelli (schermata = precomp, Overlay = merge "over", ordine Z = ordine dei nodi); ancore e scala sono i formati di consegna.
- Errori noti: focus perso in apertura (la regia lo rimette a ogni Tick); mai cancellare un widget usato da altri asset (l'editor crolla: si ritocca sul posto); `SizeBox` da Python vuole `set_width_override()`; invito con l'oggetto alle spalle va in basso al centro; in terza persona i messaggi stanno all'84% dell'altezza; dopo un riavvio dell'editor si carica il livello giusto prima del PIE. [P 10]
- La finestra di gioco si chiude per numero di processo, mai per titolo. [P 10]
- `_docs/VOCABOLARIO-RESA.md` per i termini di camera e post usati nelle revisioni.

## Lezioni collegate
- `_docs/lezioni/interfaccia.md`
- `_docs/lezioni/unreal_editor.md`
