# VELUMI — Lot 06 : Les abysses de nacre
Sync 30 Numérique · 23 décembre 2026

Cinq modèles originaux texturés et riggés, sans modification de Veloluni officiel ni des modèles précédents.

| Modèle | Type | Triangles | Os | Animations |
|---|---|---:|---:|---:|
| Abysmare | Boss pieuvre à huit tentacules | 62966 | 45 | 7 |
| Portail des Nacres | Décor animé à cristaux et coraux | 38092 | 17 | 3 |
| Nacraya | Raie fantastique | 20722 | 13 | 5 |
| Coralin | Hippocampe | 16728 | 12 | 5 |
| Lanterelle | Poisson-lanterne | 22558 | 10 | 5 |

Godot : 25 clips importés, poses et déformations vérifiées, zéro erreur ou avertissement dans le contrôle. Rendus Blender vérifiés de deux angles. Fichiers autonomes contenant les textures, le squelette et les animations. Empreintes SHA-256 et résultats détaillés dans manifest.json.
La nage, l'IA de combat, les collisions, les effets de magie et le passage fonctionnel du portail devront être réalisés dans le jeu. Les modèles ont des cycles de pose et ne constituent pas une IA. Prévoir des LOD pour le boss, les limites de visibilité et les tests de performances Android. La géométrie du boss a été optimisée avant la livraison (environ 63 000 triangles au lieu de 92 000).
## Reconstruction
Depuis tools/lot06 :
```sh
(cd ../velumi_v2 && bash genmaps.sh)
cp ../velumi_v2/{fur,iris}.jpg .
(cd ../lot02 && python3 -c 'import create; create.textures()')
cp ../lot02/{bark,stone,scale,leaf,wing}.jpg .
python3 create.py
for f in VEL_*.glb; do godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/$f"; done
```
