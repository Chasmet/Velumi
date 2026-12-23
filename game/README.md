# VELUMI · Le Souffle des Bois

Version Android ARM64 0.2.0 de Sync 30 Numérique. Cette édition est une campagne courte en dix chapitres. Elle tourne hors ligne. Seules les mises à jour utilisent Internet.

## Jouer

Installer l’APK signé depuis la rubrique Releases de Chasmet/Velumi, en conservant la version précédente et ses données. Ouvrir le premier emplacement pour reprendre la sauvegarde de la préversion 0.1.0, ou choisir l’un des deux autres. Sélectionner la difficulté depuis l’accueil.

Faire glisser le doigt sur le paysage pour orienter la caméra. Le bouton Vue recentre la caméra vers l’objectif. Approcher le losange et utiliser Agir. Saut devient Planer en l’air. Interrompre la voile avec Replier. Esquiver une onde en sautant juste avant l’impact. Le sac indique les quêtes annexes et permet de transformer deux baies en élixir.

Sur ordinateur, importer le fichier project.godot dans Godot 4.8. Se déplacer avec ZQSD, WASD ou les flèches. Utiliser E pour interagir, F pour attaquer, espace pour sauter et ouvrir la voile, Maj pour courir, C pour recentrer, M pour la carte, B pour le sac et Échap pour la pause.

## Contrôles de développement

Depuis la racine du dépôt, après installation de Godot 4.8 sous Linux, exécuter les commandes suivantes. Le dernier test exige un affichage. Les essais de sauvegarde sont isolés des données du joueur.

```sh
godot --headless --path game --editor --import
godot --headless --path game --fixed-fps 60 -s res://tests/campaign.gd -- --test
XDG_DATA_HOME="$(mktemp -d)/qa-velumi" godot --headless --path game -s res://tests/recovery.gd
godot --path game -s res://tests/touch.gd -- --test
```

Le parcours automatisé utilise le joystick et les actions, enchaîne les dix gardiens et vérifie l’épilogue. Les temps de ce parcours ne mesurent ni la durée d’une partie humaine ni les performances du téléphone. Le dossier buildfiles décrit l’export Android, la vérification du certificat et la publication. Le canal APK direct est distinct d’une éventuelle édition Google Play.

## Matériaux

Les GLB du catalogue VELUMI, la cape, le deltaplane et les compositions de cette édition accompagnent les dix terres d’Elyr. Le héros mobile est un maillage dérivé à 45 312 triangles et 24 clips. Le modèle maître demeure dans assets/heros à la racine du dépôt. Les quatre matériaux photographiques de Poly Haven sont distribués sous [CC0](https://polyhaven.com/license) — [Forest Ground 04](https://polyhaven.com/a/forest_ground_04), [Rocky Terrain 02](https://polyhaven.com/a/rocky_terrain_02), [Bark Brown 02](https://polyhaven.com/a/bark_brown_02) et [Mossy Rock](https://polyhaven.com/a/mossy_rock).
