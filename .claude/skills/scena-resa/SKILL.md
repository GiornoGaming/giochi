---
name: scena-resa
description: Da usare prima di costruire o rivedere una scena in Unreal - posa di oggetti, architettura da script, luce, materiali, atmosfera, camera, giri di regia - e per scrivere il brief di un ambiente. Dice quali schede leggere, come si scrive il brief e quali controlli chiudono la posa.
---

# Scena, luce, resa

Prima di iniziare:

1. Leggi `_docs/metodo/08_scena_resa.md` e `_docs/VOCABOLARIO-RESA.md`.
2. Leggi le lezioni: `_docs/lezioni/unreal_editor.md`.
3. Cerca la materia prima (regola 18): `_docs/FAB-PUNTI-DI-PARTENZA.md`. Prepara la scheda visiva degli asset scelti, con fonte e licenza. Di un asset già finito chiedi prima come usarlo.
4. Il **brief iniziale descrive il luogo fisico**: chi ci vive, come sono fatti e come invecchiano i materiali, cosa c'è, ora e stagione; più i riferimenti reali e le inquadrature di prova. Niente numeri di luce, niente tecnica.

Durante:
- Geometria da script: imperfezioni misurate, vani sulle misure dell'asset vero (regola 19).
- Dopo ogni posa di oggetti: controllo di appoggio, compenetrazione, passaggi liberi, vani. Vale anche per un subagente.
- Giri di regia: tre camere fisse a esposizione bloccata; giro zero con misura comparata contro il concept; una modifica per giro; se un giro peggiora si torna indietro; da cinque a dieci giri prima di mostrare.
- A ogni giro l'agente `revisore-scena` elenca i tre difetti peggiori.
- Revisioni e registro dei giri usano i termini del vocabolario di resa, mai "più realistico" (regola 15).
- Il lavoro si fa visibile nella viewport dell'editor.
- Consultazione facoltativa: skill gratuite di Scenario in locale, elenco e limiti in `_docs/STRUMENTI.md` ("Skill di Scenario"). Utili qui: `scenario-unreal-lighting-rendering`, `-materials`, `-world-building`, `-performance`, solo da leggere (mai eseguite nel motore). Valgono sempre le nostre schede.

Per chiudere:
- Due stop per l'utente: presto sul blocco e sull'inquadratura, tardi sui primi piani.
- Collaudo del livello in `_docs/metodo/12_collaudo.md`; "fatto" solo con l'esito allegato (regola 21).
- Aggiorna `STATO.md` e `00_design/COSTI.csv`.
