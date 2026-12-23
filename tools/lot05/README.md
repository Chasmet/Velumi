# VELUMI — Lot 05 : Le monde du givre

Cinq nouveaux modèles originaux texturés avec animations intégrées. Veloluni officiel et les deux anciens personnages sont conservés sans modification.

| Modèle | Type | Triangles | Os | Animations |
|---|---|---:|---:|---:|
| Givremorne | Boss mammouth | 50068 | 26 | 7 |
| Passerelle des Aurores | Décor interactif | 49396 | 7 | 3 |
| Nivrel | Lièvre | 25208 | 19 | 5 |
| Pingoivre | Pingouin fantastique | 18464 | 10 | 5 |
| Selko | Phoque | 17136 | 8 | 5 |

Contrôles : 25 animations importées et testées dans Godot, rendu visuel Blender. Textures intégrées, aucun téléchargement de ressources externes nécessaire. Voir manifest.json pour les SHA-256 et résultats détaillés.
La collision de la passerelle, les comportements IA, le placement dans le monde et les tests de performances Android restent à réaliser lors de l'intégration. Prévoir des niveaux de détail pour les deux plus grands modèles.

## Reconstruction
Depuis tools/lot05 :
```sh
(cd ../velumi_v2 && bash genmaps.sh)
cp ../velumi_v2/{fur,iris}.jpg .
(cd ../lot02 && python3 -c 'import create; create.textures()')
cp ../lot02/{bark,stone,scale,leaf,wing}.jpg .
python3 create.py
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
