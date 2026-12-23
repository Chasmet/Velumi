# VELUMI — Lot 10 : Terres Ardentes
Sync 30 Numérique · 23 décembre 2026

Cinq GLB inédits, textures internes, squelettes et animations.
- B010 Ignorak : salamandre volcanique à cuirasse de basalte, marche, souffle de magma, balayage de queue, plongeon, frappe au sol, cri, déséquilibre.
- F025 Pyrik : hérisson aux piquants de braise, marche, repli, roulade, reniflement.
- F026 Magmalys : crabe de lave, marche latérale, claquement des pinces, garde, déplacement rapide.
- F027 Cendral : bouquetin aux cornes minérales, marche, course, saut et charge.
- E008 Forge des Braises : sanctuaire volcanique, piliers, bassin de lave, passerelle, cristaux et anneau lumineux animés.

26 clips ; cinq fichiers contrôlés avec Godot 4.8 (import, squelette et déformations) sans avertissement. Deux angles Blender inspectés ; manifeste avec dimensions, SHA-256 et résultats détaillés.
Modèles procéduraux originaux stylisés. Les modèles précédents restent intacts. Pas de gameplay, collision, IA ni test de performance Android réalisé ; prévoir des LOD pour Ignorak. Les animations de souffle et d'éruption ne sont pas des effets particulaires Godot ni de la physique.

## Reconstruction
Dans tools/lot10, utiliser les mêmes textures procédurales que le lot 06, puis :
```sh
python3 create.py
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
