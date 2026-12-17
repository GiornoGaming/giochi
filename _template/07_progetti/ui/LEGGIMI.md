# Interfaccia (UI) — punto di partenza

Nato dal gioco di prova Faro. Lo stile è un dato (`stile_ui.json`): chi lo cambia cambia tavola, icone e widget in Unreal.

## Cosa c'è
- `stile_ui.json` — colori, font, misure (px a 1080p). Fonte unica, da ritoccare con il concept UI del gioco.
- `tavola_pezzi.html` — tavola dei pezzi, legge il json. Sfondo: gradiente neutro; metterci una cattura del proprio livello.
- `icone_ui.py` — genera le texture `T_UI_*.png` in `03_texture/ui/`.
- `../unreal/ui/ui_unreal.py` — costruisce in Unreal (Python via MCP) pezzi comuni, schermate e regia.

## Ordine d'uso
1. Concept UI approvato (`01_concept/ui/`).
2. Aggiornare `stile_ui.json` e rifare la tavola dei pezzi; approvarla.
3. `python icone_ui.py` per le texture.
4. In Unreal, editor aperto e finestra di gioco chiusa, `ui_unreal.py` via MCP: risorse, stile, pezzi comuni, schermate, contorno, controller, aggancio.
   Le parti marcate `# DA ADATTARE AL GIOCO:` (gameplay, input, crediti) vanno collegate al gioco.

## Font
Stanno in `_libreria/font/` con le licenze (`FONTI_LICENZE.md`, OFL): licenza insieme al gioco e copyright nei crediti.

## Metodo
Completo in `_docs/PIPELINE.md`, sezione "Interfaccia".
`nuovo-gioco.ps1` sostituisce `__NOME_GIOCO__` e `__RADICE_GIOCO__` in questi file.
