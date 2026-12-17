# Azione da un progetto di esempio

Aggiunge a un personaggio un'azione presa da un progetto di esempio di Epic (Game Animation Sample o simili).
Un'azione è per esempio sedersi su una sedia, raccogliere qualcosa o aprire una porta.
Tutto parte da un file JSON per azione, in `<gioco>/07_progetti/unreal/azioni/<azione>.json`. Esempio completo: `_sandbox/Faro/07_progetti/unreal/azioni/seduta.json`.

## Passi

1. **Copia.** Con la finestra di gioco chiusa:
   ```
   _tools\azione_sample\copia_dal_sample.ps1 -Config <azione>.json
   ```
   Copia le clip e tutte le loro dipendenze. Non tocca i file già presenti nel gioco.
2. **Retarget, controlli e pose.** Nell'editor aperto, via MCP:
   ```
   exec(open(r"D:/ai/GIOCHI/_tools/azione_sample/azione.py", encoding="utf-8").read())
   await prepara(r"<azione>.json")
   ```
   I controlli vanno in `<azione>_esito/controlli.json` e confrontano fonte e personaggio: durata, bacino a fine clip, scivolata del piede appoggiato, root.
3. **Foglio.** `python _tools/animazione/strobo_appoggio.py <azione>_esito/pose.json <azione>_esito/fogli`
   Il foglio è un controllo interno: non si chiede l'ok all'utente sui fogli. Il suo ok arriva sull'azione in gioco (`_docs/metodo/07_interazione.md`).

Prima di tutto si scrive la scheda azione (`00_design/scheda_azione.json` come modello). L'aggancio va su un punto dell'oggetto: la posizione fissa davanti all'oggetto usata nella seduta del Faro è un difetto noto, non il metodo.
4. **Collegamento.** `await collega(r"<azione>.json")` crea, nell'ordine:
   - il montage di entrata e quello di uscita;
   - lo stato in loop nell'ABP, con la variabile bool;
   - il tasto nel personaggio.

   Il tasto funziona così:
   - **Vicino all'oggetto** il personaggio si mette in posizione davanti a lui e parte l'entrata.
   - **Premuto di nuovo** parte l'uscita, e la capsula segue il passo della clip.
5. **Prova.** Una prova nel PIE e poi nella finestra di gioco (`prova-gioco.ps1`).

## Cose imparate (seduta di Faro, 2026-12-13)

- **Root motion.** Le clip in uno stato dell'ABP vanno con `force_root_lock`: il root motion si estrae solo dai montage. Il root motion del corpo MetaHuman non arriva alla capsula, quindi la capsula si sposta a mano: posizione fissa davanti all'oggetto in entrata, `MoveComponentTo` lungo il passo in uscita.
- **Durante l'azione:** niente collisioni e niente movimento. Altrimenti il motore spinge la capsula fuori dall'oggetto.
- **Telecamera.** Il perno del braccio cade dentro l'oggetto, la sonda lo schiaccia e la telecamera entra nel corpo. Durante l'azione il braccio non controlla le collisioni e si gira davanti di tre quarti.
- **Variabile dell'ABP.** Va resa modificabile sull'istanza (instance editable), altrimenti Python non la imposta.
- **Salvataggi.** Si salva solo con la finestra di gioco chiusa, poi si controllano le date dei .uasset.
