# VELUMI — Lot 02 : créatures et gardiens

Art original de fantasy naturelle stylisée, destiné au jeu VELUMI. Les nouvelles révisions V2 n'effacent pas la V1.

| Modèle | Type | Triangles | Os | Clips |
|---|---|---:|---:|---:|
| VEL_B001_Bramor_V2 | Gardien sylvestre | 30572 | 16 | 5 |
| VEL_B002_Nacreon | Boss aquatique | 19366 | 12 | 5 |
| VEL_F001_Luminelle_V2 | Papillon féerique | 23358 | 16 | 3 |
| VEL_F002_Sylvandre_V2 | Cervidé forestier | 23884 | 20 | 5 |
| VEL_F003_Nymbrelle | Grenouille des marais | 16744 | 15 | 4 |

Les 22 clips sont intégrés dans les GLB, avec textures intégrées, poids de peau et squelette. Les versions V2 et les nouveaux modèles contiennent des matières à couleurs par sommet, des textures procédurales, et des accents émissifs.
Le fichier manifest.json rassemble SHA-256, tailles et résultats complets du contrôle Godot 4.8 (import, animation, déplacements des os et sommets, poids, erreurs). Les cinq modèles ont passé ce contrôle sans erreur ni avertissement. Les rendus de contrôle sont des réimportations Blender avec éclairage de studio.

## Reconstruire
Prérequis : Bash, Python 3 (NumPy, SciPy, Pillow), g++ C++17 et FFmpeg.
Depuis tools/lot02 :
```bash
(cd ../velumi_v2 && bash genmaps.sh)
cp ../velumi_v2/{fur,iris}.jpg .
python3 create.py
```
Le script écrase les GLB générés présents dans ce dossier. Le GLB encode Y vertical ; ajuster les échelles et l'orientation à l'intégration. Les mouvements restent visuels : navigation, dégâts, collisions, bruitages, activation des boucles et transitions, physique et performances Android restent à intégrer et tester. Les modèles n'ont pas encore été inspectés dans le lecteur GLB du téléphone.

Contrôle reproductible depuis tools/lot02 (Godot 4.x) :
```bash
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
