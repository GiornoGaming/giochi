# Fonti e licenze dei suoni (libreria comune)

Solo licenze che permettono l'uso commerciale e la ridistribuzione.

| Cartella | Fonte | Licenza | Obblighi |
|---|---|---|---|
| `sfx_kit/` | SFX Kit 1.0.0 di Wyzowl, https://github.com/wyzowl/sfx-kit (commit `92780e7`), scaricato il 2026-12-30 | CC0 1.0 (`sfx_kit/LICENSE`) | nessuno; credito facoltativo: "SFX Kit by Wyzowl" |

## SFX Kit
- 320 suoni in 28 categorie, 67 MB, WAV 48 kHz 24 bit (228 mono, 92 stereo). Controllati all'arrivo: tutti presenti e leggibili.
- **Non è nel repository** (`.gitignore` di questa cartella). Chi clona lo scarica dalla fonte e lo estrae in `_libreria/audio/sfx_kit/`.
- **Per cosa:** interfaccia, piccoli oggetti, premi ed errori, teaser e grafiche. **Non ci sono** passi, vento, pioggia, ambienti, animali: per quelli Fab e OpenGameArt CC0.
- **Come si sceglie:** `catalogue.md` ha una riga per suono; `sounds.json` dice quando usarlo, quando no (`avoid_for`) e il punto da far cadere sull'evento (`sync.at`, in secondi).
- I nomi originali con il trattino restano qui, perché `sounds.json` li richiama. Nel gioco si copia solo il file che serve in `06_audio/sfx/`, in `snake_case`, portato ai nostri livelli (`_tools/audio/audio_standard.py`), con la sua riga nel `FONTI_LICENZE.md` del gioco.
- Sono suoni sintetizzati da codice scritto con un modello AI, senza registrazioni: quelli di materiali veri (legno, stoffa, vetro) li giudica l'utente a orecchio. Prima di pubblicare su un negozio si controlla se vanno dichiarati.
