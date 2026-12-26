# VELUMI · Le Souffle des Bois

Version Android ARM64 0.5.2 (APK expérimental) de Sync 30 Numérique. Les dix chapitres comportent chacun huit secteurs de 145 mètres, soit 11,6 km de progression sur leur axe longitudinal. Elle tourne hors ligne. Seules les mises à jour utilisent Internet.

## Jouer

Installer l’APK signé depuis la rubrique Releases de Chasmet/Velumi, en conservant la version précédente et ses données. Depuis le nouvel écran d’accueil, choisir Reprendre l’aventure pour charger la dernière partie enregistrée ou ouvrir son emplacement habituel. Le logo et l’illustration d’accueil sont les visuels validés. Les boutons et la progression sont rendus dynamiquement. La police Lora est distribuée sous SIL OFL dans fonts/ Le premier chargement du format précédent garde une copie .v2.bak dans le répertoire privé du jeu. Une partie en cours reprend au secteur 1 du chapitre, ou directement au secteur 8 si le boss était déjà atteint. Un épilogue acquis reste accessible. Sélectionner la difficulté depuis l’accueil.

Faire glisser le doigt sur le paysage pour orienter la caméra. Le bouton Vue recentre la caméra vers l’objectif. Approcher le losange et utiliser Agir. Saut devient Planer en l’air. Interrompre la voile avec Replier. Esquiver une onde en sautant juste avant l’impact. Le sac indique les quêtes annexes et permet de transformer deux baies en élixir.

Deux coffres par secteur donnent de la vie, des baies et de l’expérience. Les secteurs 3 et 5 permettent de choisir une bénédiction pour la fin de la région puis une approche discrète ou offensive pour le passage des patrouilles. La course chronométrée du secteur 6 reste facultative pour le bonus. Les gardiens des secteurs 4 et 8 donnent un point pour le menu Talents jusqu’à quinze points au total. Le dernier épilogue permet de repartir avec les compétences et l’expérience acquises après confirmation.

Sur ordinateur, importer le fichier project.godot dans Godot 4.9 Dev 1. Se déplacer avec ZQSD, WASD ou les flèches. Utiliser E pour interagir, F pour attaquer, espace pour sauter et ouvrir la voile, Maj pour courir, C pour recentrer, M pour la carte, B pour le sac et Échap pour la pause. Utiliser les touches 1 et 2 pour les réponses.

## Contrôles de développement

Depuis la racine du dépôt, après installation de Godot 4.9 Dev 1 sous Linux, exécuter les commandes suivantes. Le dernier test exige un affichage. Les essais de sauvegarde sont isolés des données du joueur.

```sh
godot --headless --path game --editor --import
godot --headless --path game --fixed-fps 60 -s res://tests/campaign.gd -- --test
XDG_DATA_HOME="$(mktemp -d)/qa-velumi" godot --headless --path game -s res://tests/recovery.gd
godot --path game -s res://tests/touch.gd -- --test
```

Le parcours automatisé utilise le joystick et les actions, enchaîne les dix gardiens et vérifie l’épilogue. Les temps de ce parcours ne mesurent ni la durée d’une partie humaine ni les performances du téléphone. Le dossier buildfiles décrit l’export Android, la vérification du certificat et la publication. Le canal APK direct est distinct d’une éventuelle édition Google Play.

## Matériaux

Les GLB du catalogue VELUMI, la cape, le deltaplane et les compositions de cette édition accompagnent les dix terres d’Elyr. Le héros mobile est un maillage dérivé à 45 312 triangles et 24 clips. Le modèle maître demeure dans assets/heros à la racine du dépôt. Les quatre matériaux photographiques de Poly Haven sont distribués sous [CC0](https://polyhaven.com/license) — [Forest Ground 04](https://polyhaven.com/a/forest_ground_04), [Rocky Terrain 02](https://polyhaven.com/a/rocky_terrain_02), [Bark Brown 02](https://polyhaven.com/a/bark_brown_02) et [Mossy Rock](https://polyhaven.com/a/mossy_rock).


## Mise à jour physique et visuelle (APK direct 0.5.0)

- Volumes statiques pour les décors rigides, déplacement balayé et support physique des passerelles. Le terrain procédural garde sa fonction de hauteur déterministe.
- Traces alternées, marques de pattes, ondulations et particules de contact ; au maximum 192 marques par secteur.
- Herbes instanciées sensibles au passage et flexion amortie des modèles de plantes.
- Rendu Mobile avec repli Compatibility, trois qualités réglables, cape procédurale et correction IK des pieds du héros.
- Variations des effets de pas, contournement local, réaction visuelle de chute (pas encore un ragdoll articulé).
- Le paquet APK, le système d’installation et les formats de sauvegarde restent inchangés. Tous les tests graphiques et thermiques restent à valider sur téléphone.


## Fluidité et graphismes (APK Test 4.9, version 0.5.1)

Les modes Économique et Élevé adaptent la résolution 3D selon la durée des images. Les commandes gardent leur résolution. Le mode Ultra utilise la résolution native et le MSAA 2×. Le menu de pause suspend le rendu du monde.

Le jeu regroupe les planches du pont, anime la cascade et allège les arbres et les cailloux. Les feuillages changent de niveau de détail avec la distance. Les textures identiques des modèles sont partagées dans la copie d’export. Les déplacements de la faune, les traces et les commandes tactiles demandent moins de calculs.

Les tests pacing_check, hud_layers et trace_integrity couvrent les nouvelles optimisations. Le script route_bench mesure le temps CPU de 5 400 pas de simulation dans les chapitres 1, 2 et 6. Il ne mesure pas les images par seconde sur téléphone.


## Anticrénelage et stabilité visuelle (APK Test 4.9, version 0.5.2)

- MSAA 2× dans les modes Économique et Élevé, 4× en Ultra, selon les capacités du GPU. Un filtre directionnel de contours s'applique à la scène 3D seulement.
- Résolution liée à la taille physique de l'écran, avec limites de 840, 1080 et 1440 pixels en largeur (Économique, Élevé, Ultra). Les trois modes adaptent ensuite leur résolution à la durée des images, avec hystérésis et sans désactiver l'anticrénelage. Les commandes et textes restent indépendants.
- Filtrage anisotrope, mipmaps, atténuation des détails des normales lointaines et filtrage des détails procéduraux de l'eau, des traces, du sable et des planches. Ombres directionnelles adoucies avec mélange des cascades.
- Interpolation physique du héros et de la caméra, remise à zéro lors des téléportations.
- Tests supplémentaires dans tests/aa_edges.gd (captures d'un motif oblique et référence suréchantillonnée) et tests/render_walk.gd (trois qualités et dix chapitres). Les essais de rendu par logiciel ne mesurent pas les performances sur un téléphone Android.

Validation de la campagne en 0.5.2 : 10 chapitres, 80 secteurs, 69 307 étapes, aucune reprise. Contrôles de collision, sauvegarde/migration, traces, HUD, réglages et parcours réussis. APK direct ARM64 signé avec le certificat permanent Preview49.
