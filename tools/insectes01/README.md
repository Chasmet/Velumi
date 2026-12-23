# VELUMI — collection d’insectes naturalistes 01
Sync 30 Numérique · 23 décembre 2026

Six modèles supplémentaires originaux, distincts des faunes et ennemis fantastiques existants. IDs I001–I006 réservés aux insectes naturalistes ; aucun fichier antérieur n’est remplacé. Les modèles sont volontairement un peu agrandis pour rester lisibles près du héros de 0,80 m. La taille exacte et les dimensions sont dans le manifeste.

| Modèle | Clips | Géométrie |
|---|---:|---|
| Fourmi rousse | 6 | Thorax rouge, gastre sombre, pétiole, mandibules, antennes coudées |
| Abeille mellifère | 7 | Soies en géométrie, abdomen rayé, yeux composés, quatre ailes transparentes |
| Libellule bleue | 7 | Abdomen segmenté, quatre ailes nervurées, grands yeux à facettes |
| Coccinelle à sept points | 6 | Élytres séparés, motifs texturés, vol et ouverture |
| Criquet vert | 6 | Pattes sauteuses, antennes, ailes repliées |
| Papillon paon-du-jour | 7 | Quatre ailes, motifs ocellés, trompe recourbée |

39 animations squelettiques intégrées, six pattes articulées par modèle ; tests d’import runtime Godot et de déformation réussis, textures générées et embarquées, rendus Blender. Approche macro naturaliste originale : pas de photogrammétrie, les couleurs/espèces sont des interprétations. Les états de déplacement sont des cycles visuels, pas un système de comportement autonome. Le vol et les mouvements sont simplifiés pour la lisibilité et devront être testés en jeu, notamment la transparence des ailes et les contacts au sol. Le LOD0 détaillé atteint 24,9–56,2 k triangles : prévoir LOD1/LOD2 ou imposteurs pour les essaims et la densité de faune sur Android, sans modifier les maîtres.

Intégration proposée : fourmis proches des racines et troncs, abeilles et papillons près des fleurs, libellules en bord d'eau, coccinelles et criquets dans la végétation. Les GLB sont prêts à importer, pas encore placés dans des chapitres jouables. Aucun fichier du héros ni des lots existants n’a été modifié. Cible du catalogue principal inchangée : ces six insectes sont des compléments à la faune. 

## Reproduction
Depuis tools/insectes01 ; Python 3, NumPy, SciPy, Pillow :
```bash
python3 create.py
for f in VEL_I*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
Le script écrase les GLB locaux portant les mêmes IDs ; conserver les maîtres validés. Manifeste : tailles et SHA-256, dimensions, squelette, matériaux et clips testés.
