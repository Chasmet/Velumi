# Velumi V2 · Le Souffle des Bois

Le fichier `VEL_H001_Velumi_V2.glb` est une nouvelle version du personnage H001. La V1 est conservée. Le héros a un pelage cuivre et crème, des oreilles en forme de feuilles, des iris turquoise, un foulard brodé et une graine lumineuse au bout de la queue.

## Construire le modèle

Depuis ce dossier, avec Bash, un compilateur C++17 (g++), FFmpeg et Python 3 doté de NumPy et SciPy, exécuter les commandes suivantes. Le premier script produit les trois textures originales dans le répertoire courant. Le second intègre les images, les poids, le squelette et les animations au fichier GLB. Une nouvelle exécution dans le même dossier remplace les fichiers générés.

```bash
bash genmaps.sh
python3 velumi.py
```

## Contrôle du 23 décembre 2026

Le fichier livré occupe 2 017 516 octets. Une reconstruction dans un dossier vierge a donné un résultat identique dans l’environnement de création. La compression JPEG peut varier selon la version de FFmpeg.

- Le modèle contient 34 984 triangles, 29 os et neuf matériaux. Les couleurs de sommets sont nécessaires à son apparence. Les trois textures sont intégrées.
- La face regarde vers +Z dans le fichier glTF et +Y est l’axe vertical. Les pattes touchent le sol à Y = 0 au repos. Le modèle mesure 1,624 unité de haut, oreilles comprises. Ajuster l’échelle lors de l’intégration.
- Godot 4.8 a importé le GLB et lu les huit clips. Le contrôle a mesuré les mouvements des os et des sommets et vérifié la concordance des poses initiales et finales. Les rendus de contrôle viennent d’une réimportation dans Blender 4.3.2.
- Les mouvements de marche et de course sont sur place. `Jump_InPlace` comporte une élévation du bassin. Éviter de la cumuler avec une seconde élévation visuelle sans compensation. La pose de vol ne comprend pas de planeur.
- Les mouvements de paupières, les oreilles et la queue utilisent le squelette. Les clips `Curious` et `Happy` sont des réactions. Activer les boucles pertinentes dans le moteur.
- Les performances dans une scène Android, les collisions et la lecture dans la visionneuse du téléphone restent à contrôler. Pas de modification des autres modèles.

| Clip | Durée en secondes |
| --- | ---: |
| Idle_Breathing | 4,00 |
| Walk | 1,04 |
| Run | 0,64 |
| Jump_InPlace | 1,00 |
| Swim | 1,54 |
| Glide_Pose | 2,45 |
| Curious | 3,30 |
| Happy | 2,60 |

Pour rejouer les contrôles avec Godot installé, utiliser cette commande depuis le dossier du générateur après avoir construit le GLB.

```bash
godot --headless --path qa -s test.gd -- "$PWD/VEL_H001_Velumi_V2.glb"
```
