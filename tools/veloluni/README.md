# Veloluni — héros principal officiel de VELUMI

Le 23 décembre 2026, Cheikh a choisi le modèle fourni `velonni-local-c2466ca6.glb` comme héros principal du jeu. L'original est conservé sans modification. La nouvelle version `VEL_H001_Veloluni_Anime.glb` contient 23 os et 24 clips (voir manifest.json). Hauteur en jeu : 0,80 m, pieds au sol au repos ; aucune modification des proportions. Le matériau non éclairé et la texture d'origine restent en place afin de respecter le rendu approuvé.

## Conservation des anciens personnages
- `VEL_H001_Velumi.glb` : ancienne création, conservée pour un rôle secondaire à définir.
- `VEL_H001_Velumi_V2.glb` : seconde création, conservée pour un rôle secondaire à définir.
- `VEL_H001_Veloluni_Anime.glb` : héros officiel à utiliser pour le joueur.
Les anciens fichiers et leurs noms sont conservés dans le gestionnaire de fichiers. Ne pas les remplacer ou les supprimer.

## Compression et contrôle
384 000 triangles conservés. Positions, normales et UV de chaque coin de triangle vérifiés bit à bit ; seuls les index sont repartis en sous-maillages 16 bits, sans changer l'ordre ou l'orientation des triangles. Image RGBA 4096 x 2048 conservée pixel pour pixel, PNG réencodé sans perte. Les poids de déformation (nouveaux) sont normalisés sur 8 bits. L'original mesure 17 129 284 octets, le GLB animé 16 768 340 octets. L'archive ZIP fait 13 034 652 octets et restitue le GLB à l'identique. La compression ne réduit pas le nombre de triangles ; un modèle LOD distinct serait nécessaire si les tests Android révèlent des problèmes de performance.

Godot 4.8 a importé le fichier, lu les 24 clips et mesuré la déformation des sommets avec 23 os, sans erreur ni avertissement. 0,80 m dans le repère du jeu. Les poses principales ont aussi été inspectées visuellement à partir d'une réimportation Blender. Animations procédurales initiales, à affiner au besoin pendant les tests de gameplay. Les pieds courts et la silhouette laineuse d'origine limitent les grands mouvements. Les yeux et la bouche sont peints dans la texture ; pas de morphes faciaux indépendants. Les déplacements et collisions dans le jeu, les transitions, la synchronisation du saut, les effets de combat et les performances Android restent à intégrer et tester.

## Reconstruction
Depuis tools/veloluni, avec Python 3, NumPy, SciPy et Pillow :
```bash
python rig.py chemin/vers/velonni-local-c2466ca6.glb VEL_H001_Veloluni_Anime.glb
godot --headless --path ../velumi_v2/qa -s test.gd -- "$PWD/VEL_H001_Veloluni_Anime.glb"
```
Le script écrase seulement le fichier de sortie indiqué ; ne pas utiliser la source comme sortie.

## Archive compacte pour le transfert
`Veloluni-GLB-LZMA.zip` (11 447 071 octets) utilise ZIP/LZMA et extrait le GLB octet pour octet. Depuis la racine du dépôt, lancer `python3 tools/veloluni/restore.py` pour restaurer le GLB et vérifier son SHA-256. Certains lecteurs ZIP Android anciens peuvent ne pas prendre en charge LZMA ; dans ce cas utiliser le GLB direct ou le ZIP standard.
