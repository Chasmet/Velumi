# VELUMI — Lot 07 : Royaume céleste
Sync 30 Numérique · 23 décembre 2026

Cinq GLB inédits, textures internes, squelettes et animations.
- B007 Aérovyr : grand rapace céleste, vol, piqué, cri, attaque de serres et tempête.
- F016 Azuriel : petit rapace turquoise, vol, plané, décollage et cri.
- F017 Iriscelle : libellule fantastique, ailes veinées et articulées.
- F018 Nuavelle : renard ailé, vol, trot, bond, observation.
- E005 Sanctuaire des Vents : îlot flottant, arche, cristaux, végétation et débris animés.

28 clips; les cinq fichiers passent le contrôle d'import, squelette et mouvement Godot 4.8, sans avertissement. Deux vues Blender inspectées par modèle. Détails et SHA-256 dans manifest.json.
Modèles procéduraux originaux stylisés; aucune IA, collision, interaction fonctionnelle, ni performance Android validée. Les modèles précédents et le héros officiel restent intacts.

## Reconstruction
Dans tools/lot07, récupérer les textures procédurales du lot 06 selon sa méthode ou les copier depuis le dossier local du lot 06, puis :
```sh
python3 create.py
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
