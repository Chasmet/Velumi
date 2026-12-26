# VELUMI · Le Souffle des Bois

Version Android ARM64 0.5.0 (APK expérimental) de Sync 30 Numérique. Les dix chapitres comportent chacun huit secteurs de 145 mètres, soit 11,6 km de progression sur leur axe longitudinal. Elle tourne hors ligne. Seules les mises à jour utilisent Internet.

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

## APK Test 0.5.3 (Godot 4.9-dev1)

- Text and dialogue languages FR / EN / ES are independently selectable. The same 720 original Play voice lines are loaded on demand; the background audio ducks during speech. No Play billing code or entitlement restrictions are included in this personal APK.
- Native climbable ladder and rocky grips, stamina, climbing/descending, jump release, walkable summits, enterable cabins, persistent optional objects. Sites are selected per sector, with supported platforms in the lava region.
- Old save format 2 preserved; new exploration fields are optional and prior checkpoints inside new geometry migrate to the nearby safe route.
- Tests: exploration.gd, exploration_view.gd, campaign.gd, physical_world.gd.

## APK Test 0.5.4 — tower ladder regression
All original E027 tower meshes register their sloped ladder from the instance transform, with a precise native deck. The approximate cylinder is removed only for E027. Contextual Grimper/Descendre buttons support one-touch travel, directional approach and manual joystick. Regression covers the two original chapter-2 sector-1 towers, including tactile actions and landing on the deck.

## APK Test 0.6.0 — Adventure update

- Contextual vault, crouch, ledge hanging and climbing; controlled swimming and diving in the lagoon; sliding on suitable slopes; movable crates and stones, cuttable local vegetation, and doors and drawers. Local movable props and cut vegetation reset when the sector is loaded again.
- Parry, dodge, counterattack and projectile reflection; enemy alert propagation, local avoidance, and guardian phases. Optional Android vibration.
- Day/night cycle, weather, procedural wind, wet ground, mobile sky reflections, contact shadows, and contextual wildlife and citizen behavior. Original visual identity and quality settings retained. Dialogue has additive head, ear, and jaw motion on the existing skeletons.
- Optional merchant, coins, three equipment upgrades, ten chapter contracts and sealed relic chambers. Equipment, currency, clock, contract progress and puzzle rewards are saved per slot.
- French, English and Spanish UI. Original 720 voiced story lines retained. Legacy checkpoint migration handles new obstacles.
- Android package and signing certificate unchanged from 0.5.4. Preview only. Regression checks: campaign, recovery, imported_ladders, traversal, combat, climate, adventure_save, adventure_touch, physical_world, trace_integrity, home, touch, hud_layers, pacing_check and live_smoke. Linux headless and software-rendered Vulkan/OpenGL checks do not certify Android FPS or thermal performance.

## APK Test 0.6.1 — Veloluni animation update

Only the hero animation controller is changed. Eight shuffled gestures with varied timing, asymmetry and smooth additive posing; contextual recovery, warming hands, alertness and long idle rest. Motion and actions interrupt idle immediately. Actual travel speed controls blended locomotion and stride cadence; turning and movement influence spine, head, ears and satchel. Falling uses an airborne pose, landing adds a reaction, dialogue uses directed head movement and nodding. Existing skeleton, mesh, collision dimensions and other characters are unchanged. Facial expression is limited to the existing head/ear bones (no independent eye or mouth rig on the hero). Test: tests/hero_motion.gd.
