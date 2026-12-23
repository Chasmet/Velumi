# VELUMI — Lot 04 : Grottes luminescentes

Cinq ressources originales : trois créatures, un boss et un décor animé. La direction artistique s'appuie sur la faune stylisée des lots 02 et 03 et les matières des grottes.

| Modèle | Type | Triangles | Os | Clips |
|---|---|---:|---:|---:|
| VEL_B004_Litharion | Boss dragon minéral | 48836 | 31 | 6 |
| VEL_E002_Porte_des_Cristaux | Portail minéral | 23096 | 16 | 3 |
| VEL_F007_Vesperelle | Chauve-souris magique | 21874 | 14 | 4 |
| VEL_F008_Axolune | Axolotl des grottes | 26690 | 24 | 4 |
| VEL_F009_Opalys | Scarabée gemme | 16602 | 21 | 4 |

21 clips intégrés avec UV, textures, couleurs par sommet, matériaux et squelette. Les cinq modèles ont passé les contrôles Godot 4.8 d'import et d'animation sans erreur ni avertissement; manifest.json détaille la lecture des clips, les tailles et les SHA-256. Les images de contrôle sont des réimportations Blender éclairées en studio.

Les comportements IA, impacts, collisions, effets du souffle de cristal, changement de chapitre lors de l'activation du portail, transitions de clips et performances Android doivent être implémentés et testés dans le jeu. Les GLB ne font que fournir les formes, matières et mouvements. Il est recommandé de prévoir des LOD pour le dragon. Aucune ancienne version n'est supprimée.

## Reconstruction
Prérequis : Bash, Python 3 (NumPy, SciPy, Pillow), g++ C++17 et FFmpeg.
Depuis tools/lot04 :
```bash
(cd ../velumi_v2 && bash genmaps.sh)
cp ../velumi_v2/{fur,iris}.jpg .
(cd ../lot02 && python3 -c 'import create; create.textures()')
cp ../lot02/{bark,stone,scale,leaf,wing}.jpg .
python3 create.py
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
Le script écrase les versions locales des fichiers produits. Les GLB du dépôt sont des instantanés prêts à importer.
