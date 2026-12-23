# VELUMI — Lot 09 : Marais Lumineux
Sync 30 Numérique · 23 décembre 2026

Cinq GLB inédits, textures internes, squelettes et animations.
- B009 Myrk : boss amphibien, champignons bioluminescents, nage, saut, fouet de langue, frappe de boue, coassement, déséquilibre.
- F022 Lumescargot : escargot à coquille spiralée luminescente, locomotion, rétraction, observation.
- F023 Maralys : tortue des marais, carapace ornée, marche, nage, rétraction.
- F024 Brumegret : échassier à plumes bleues, marche, vol, décollage et pêche.
- E007 Sanctuaire des Lucioles : mangroves, pierres de passage, nénuphars, champignons, lianes et anneau lumineux animés.

25 clips ; cinq fichiers contrôlés avec Godot 4.8 (import, squelette et déformations) sans avertissement. Rendus Blender de deux angles inspectés ; retouches des yeux de Myrk et des extrémités de la coquille de Lumescargot puis nouveaux contrôles. Manifeste avec dimensions, SHA-256 et résultats détaillés.
Modèles procéduraux originaux stylisés. Les modèles précédents restent intacts. Pas de gameplay, collision, IA ni test de performance Android réalisé ; prévoir des LOD pour Myrk et le sanctuaire.

## Reconstruction
Dans tools/lot09, utiliser les mêmes textures procédurales que le lot 06, puis :
```sh
python3 create.py
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
