# VELUMI — Lot 03 : Bois vivants et cavernes

Art original, fantasy naturelle stylisée. Le lot conserve la V1 de l'arbre et ne remplace aucun modèle existant.

| Modèle | Type | Triangles | Os | Clips |
|---|---|---:|---:|---:|
| VEL_F004_Rousseve | Renard forestier | 26522 | 25 | 5 |
| VEL_F005_Astreplume | Chouette féerique | 23780 | 10 | 4 |
| VEL_F006_Mossara | Tortue végétale | 31520 | 13 | 5 |
| VEL_B003_Scorvane | Gardien scorpion minéral | 44806 | 42 | 6 |
| VEL_E001_Ancient_Root_Tree_V2 | Arbre des souvenirs | 84742 | 38 | 3 |

23 animations intégrées. Les 5 modèles ont passé les tests Godot d'importation, d'animation et de déformation des sommets sans erreur ni avertissement. Voir manifest.json pour les résultats, tailles et SHA-256. Les rendus des modèles proviennent d'une réimportation Blender.
L'arbre est pensé comme un grand monument unique, pas une ressource à dupliquer massivement : il faudra créer des LOD et mesurer le coût GPU lors de l'intégration Android. Pas de navigation, physique, comportements IA, transitions de clips ou collisions intégrés aux fichiers GLB. Les performances Android et le lecteur GLB du téléphone restent à contrôler.

## Reconstruction
Prérequis : Bash, Python 3 (NumPy, SciPy, Pillow), g++ C++17 et FFmpeg. Depuis tools/lot03 :
```bash
(cd ../velumi_v2 && bash genmaps.sh)
cp ../velumi_v2/{fur,iris}.jpg .
(cd ../lot02 && python3 -c 'import create; create.textures()')
cp ../lot02/{bark,stone,scale,leaf,wing}.jpg .
python3 create.py
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
Le script écrase les GLB locaux portant les mêmes noms. Les fichiers publiés sont des instantanés prêts à importer, avec couleurs de sommets, textures, matériaux, squelette et clips.
