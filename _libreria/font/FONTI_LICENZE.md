# Fonti e licenze dei caratteri (libreria comune)

Solo licenze che permettono l'uso commerciale. Usati dall'interfaccia (`_template/07_progetti/unreal/ui/ui_unreal.py` li importa da qui).

| File | Famiglia | Fonte | Licenza | Obblighi |
|---|---|---|---|---|
| `CormorantGaramond-Light/Medium/SemiBold/MediumItalic.ttf` | Cormorant Garamond, Christian Thalmann | https://github.com/CatharsisFonts/Cormorant (cartella `fonts/ttf`, file statici) | SIL OFL 1.1, nessun nome riservato | copia della licenza insieme al gioco (`OFL_CormorantGaramond.txt`), copyright nei crediti: "© 2015 The Cormorant Project Authors"; non vendere il font da solo |
| `AlegreyaSans-Medium.ttf` | Alegreya Sans, Huerta Tipográfica | https://github.com/google/fonts/tree/main/ofl/alegreyasans | SIL OFL 1.1, nessun nome riservato | come sopra: `OFL_AlegreyaSans.txt`, "© 2013 The Alegreya Sans Project Authors" |

`Roboto-BoldCondensed.ttf` serve agli script della macchinetta di Damn Cactus ma non è nel repository: il file non porta scritta la sua licenza. Si copia qui dalla propria installazione di Unreal, `Engine/Content/Slate/Fonts/`.

Accenti italiani (à è é ì ò ù, maiuscole accentate, apostrofo tipografico) controllati con fontTools: presenti.
Candidati scartati per lo stile di Faro (tutti OFL, da riconsiderare per altri giochi): IM Fell English, EB Garamond, Cinzel.

Per ogni gioco che li usa: mettere la licenza OFL tra i file distribuiti e il copyright nella schermata dei crediti.
