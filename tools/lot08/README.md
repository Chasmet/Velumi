# VELUMI — Lot 08 : Désert des Chants
Sync 30 Numérique · 23 décembre 2026

Cinq GLB inédits, textures internes, squelettes et animations.
- B008 Sablune : boss fouisseur, nage dans le sable, enfouissement, frappe en croissant, tempête et cri.
- F019 Ambryx : scarabée à carapace de jade, marche, déploiement des élytres, vol, creusement.
- F020 Duneli : petite gerboise aux oreilles expressives, bonds, écoute et recherche de nourriture.
- F021 Sahelis : gecko cornu, marche, course, bain de soleil et claquement de mâchoire.
- E006 Oasis du Soleil : sanctuaire et bassin, cristal, anneau et palmiers animés.

25 clips ; cinq fichiers contrôlés dans Godot 4.8 (import, squelette, déformation) sans avertissement. Deux vues Blender inspectées par modèle ; correction des ancrages d'écailles et du bassin avant nouvelle validation. SHA-256 et résultats détaillés dans manifest.json.
Modèles procéduraux originaux stylisés. Les modèles précédents restent intacts. Pas de gameplay, collision, IA ni test de performance Android réalisé.

## Reconstruction
Dans tools/lot08, utiliser les mêmes textures procédurales que le lot 06, puis :
```sh
python3 create.py
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
