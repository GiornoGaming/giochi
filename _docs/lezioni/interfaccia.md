# Lezioni — Interfaccia (UMG)
Si legge prima di disegnare o costruire menu, HUD, pausa, opzioni o altre schermate.

## Fare
| Fare | Motivo | Origine |
|---|---|---|
| Disegnare più direzioni in HTML sopra una cattura vera del livello, a 1080p, con testi veri | Costo zero e senza lettere sbagliate | P 10, PIP:733 |
| Ricavare dal concept scelto una tavola dei pezzi con stati, misure in px e colori, e metterla in un unico JSON letto sia dalla tavola sia dallo script | Si cambia lo stile in un posto solo, come una LUT | P 10, PIP:734 |
| Costruire prima i pezzi comuni (testo con ruolo da tabella, voce con quattro stati, cursore, tasto, pannello) e poi le schermate come composizione | Le schermate nuove costano una funzione | P 10, PIP:735, PIP:742, PIP:760 |
| Separare la regia (quale schermata è in cima, modo di input, pausa, salvataggio) dalle schermate, che parlano con un'interfaccia | Si rifà l'interfaccia senza toccare il gameplay | P 10, PIP:743, PIP:774 |
| Agganciare l'HUD al gameplay con le stesse funzioni del segnaposto, cambiando solo il tipo di variabile | Il gameplay non cambia | P 10, PIP:744 |
| Ogni Tick far controllare alla regia che la schermata in cima abbia un discendente con il focus, e se no rimetterlo sulla prima voce; `RenderFocusRule=Never` | Il focus dato in BeginPlay si perde e il menu diventa inerte | P 10, PIP:782, PIP:775 |
| Ritoccare ancore e proprietà nell'asset esistente (`ritocca()`) invece di ricrearlo | La cancellazione di un widget usato da altri ha fatto crollare l'editor | P 10, PIP:783 |
| Usare `set_width_override()` e `set_height_override()` per i SizeBox | La proprietà impostata da Python non accende la casella | P 10, PIP:784 |
| Leggere il valore "visto" della proiezione di un punto, e se è falso mettere l'invito in basso al centro | Un punto dietro la camera esce in un punto sbagliato | P 10, PIP:785 |
| In terza persona mettere i messaggi brevi in basso (84% dell'altezza) | Il centro dello schermo è il busto del personaggio | P 10, PIP:786 |
| Nascondere il personaggio nel menu e mettere `Collapsed` la schermata sotto le opzioni | Altrimenti si leggono male | P 10, PIP:787, PIP:788 |
| Togliere dalla viewport le schermate non visibili, evitare i binding di proprietà, usare BackgroundBlur solo in pausa | Ogni widget visibile costa a ogni fotogramma | P 10, PIP:776, PIP:779 |
| Usare le ancore e il margine di sicurezza (96x54 px a 1080p), con scala UI sul lato corto | È il reformat della UI, come la title safe | P 10, PIP:773 |
| Per eventi di input in pausa mettere `trigger_when_paused` sull'Input Action | Gli eventi di Enhanced Input non hanno `:paused` | P 10, PIP:795 |
| Provare in PIE senza mani: teletrasporto davanti agli oggetti, Interagisci con InputToolset, pad con WidgetExecutor, immagini con `CaptureGameViewport`; poi un giro nella finestra di gioco | Si verificano focus, navigazione e segno del tasto | P 10, PIP:752, PIP:800 |
| Verificare il volume sull'uscita registrata (-12 dB per guadagno 0,25) e che in pausa il personaggio resti allo stesso punto | È la prova che il regolatore agisce davvero | P 10, PIP:798, PIP:799 |
| Scegliere solo font con licenza commerciale libera (SIL OFL) e annotarli con fonte e obblighi | Evita obblighi non visti | P 10, PIP:758 |
| Nel DSL dei widget chiamare funzioni di un altro widget col percorso della classe e annidare `elif` come ultima forma del ramo | Sono errori di sintassi ricorrenti | P 10, PIP:792, PIP:793 |

## Non fare
| Non fare | Motivo | Origine |
|---|---|---|
| Dare il focus una volta sola all'avvio | Si perde quando la finestra si attiva dopo | P 10, PIP:782 |
| Cancellare in modo forzato `WBP_HUD` o altri widget usati da Blueprint | Crash dell'editor | P 10, PIP:783 |
| Mettere i messaggi al centro come nel concept se c'è un personaggio in terza persona | Il concept non aveva il personaggio | P 10, PIP:786 |
| Usare Common UI per una manciata di schermate | Costa più di quanto risparmia con UMG puro e una guardia del focus | P 10, PIP:757 |
| Provare la UI con il PC in uso | Gli input esterni falsano il contrasto e la navigazione | P 10, PIP:713, PIP:807 |
| Usare il primo Interagisci dopo Gioca come prova senza ricontrollare | Il primo non è arrivato (`handledTicks` 0) e i successivi sì | P 10, PIP:808 |
