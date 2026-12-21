---
name: forme-dure
description: Da usare ogni volta che si costruisce da noi un asset di forme dure (robot, macchina, mobile, attrezzo, arma, veicolo, architettura), dal concept al modello in Blender, texture, rig e prova in Unreal. È la catena approvata dall'utente sul robot di ProvaRobot; dice l'ordine dei passi, i comandi pronti e quando fermarsi. Non per visi, stoffa, animali, piante.
---

# Forme dure: si fa sempre così (regola 26)

1. **Ricerca in libreria** (regola 18), e scrivi cosa hai cercato. Da zero solo ciò che manca; dillo all'utente.
2. **Leggi `_docs/metodo/13_forme_dure.md`**: passi, comandi, soglie, stop. Poi le lezioni del passaggio che stai per fare (`blender_script`, `unreal_animazione`).
3. **Segui la tabella dall'1 all'11, in ordine**, con gli strumenti di `_tools/forme_dure/`. Non riscriverli: scrivi solo `asset.json`, `crea.py` e, per un personaggio, `ossa.py`, guardando `esempio_robot/`.
4. **Tre stop soltanto:** concept; foglio modello e texture accanto al concept; prova in gioco. Niente rig né Unreal prima del secondo ok (regola 16).
5. Blender e gioco a schermo, annunciati. Gioco chiuso prima di salvare nell'editor.

Non dire "fatto" su un numero verde da solo: guarda sempre il foglio del passo (confronto, pose, movimento) e controlla che ogni foto mostri ciò che il suo nome dice.

Se uno strumento sbaglia, si corregge in `_tools/forme_dure/` e si scrive la lezione.
