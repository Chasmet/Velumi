# VELUMI — Le Souffle des Bois
**Feuille de route de conception — proposition v1** | Sync 30 Numérique | 23 décembre 2026

> Statut : catalogue GLB complet (230 modèles maîtres, 902 clips), prototype Godot jouable et APK/AAB non réalisés. Voir docs/ETAT_ASSETS_LOT_24.md. Les volumes, durées et performances ci-dessous sont des objectifs à valider sur appareil.

## 1. Vision
Jeu solo d'aventure et exploration 3D à la troisième personne, au format portrait sur Android, avec deux zones distinctes : scène 3D sans HUD superposé en haut, commandes et stats en bas (ratio initial 60/40, ajustable) ; contrôles tactiles personnalisables et retour haptique optionnel. Veloluni, le héros officiel fourni et choisi par Cheikh (assets/heros/VEL_H001_Veloluni_Anime.glb), protège les dix terres d'Elyr. Une brume minérale détraque les cycles de la nature. Le héros restaure les anciens sanctuaires, aide les habitants et apprend à maîtriser l'eau, le vent, la terre et la lumière. Une aventure accessible, sans violence graphique, mais exigeante dans ses énigmes et défis de déplacement.

La référence vidéo guide le genre (exploration, nage, vol, environnements naturels) ; aucun personnage, modèle, décor, nom, niveau, musique ni interface ne sera reproduit. Direction artistique propre : semi-réaliste, forêt détaillée, matériaux naturels, lumière atmosphérique, créatures expressives.

## 2. Durée et structure
- 10 chapitres connectés au récit, avec biomorphologie, ambiance, architecture, animaux, boss, énigmes et progression propres.
- Objectif : 2 à 3 heures d'histoire par chapitre (20 à 30 h pour l'histoire), 35 à 45 h au total en incluant l'exploration facultative et les secrets. Mesure par playtests : pas de marche vide ni de missions répétitives utilisées pour gonfler la durée.
- Par chapitre : 6 à 8 missions principales, 4 à 6 quêtes facultatives, un boss, un défi majeur ou mini-boss, des événements environnementaux, plusieurs chemins, un refuge et des secrets. Total 60–80 missions principales et 40–60 facultatives.
- Chaque biome comprend au moins un lieu d'habitation, une zone sauvage, un lieu caché et un sanctuaire, avec embranchements et raccourcis.
- Retour possible dans les anciennes régions grâce aux nouvelles compétences ; points de repos et voyages rapides débloqués progressivement.

## 3. Dix chapitres
| Chapitre | Monde et ambiance | Exploration, objectifs et compétence | Boss et résolution |
|---|---|---|---|
| 1 — L'Éveil des Racines | Forêt géante, clairières, villages arboricoles | Apprendre à marcher, sauter, escalader, retrouver le premier refuge et réparer des passages ; élan de racine | **Bramor**, gardien écorce et pierre : contourner ses charges, libérer ses racines |
| 2 — Les Eaux de Nérive | Rivières, cascades, lagons, grottes immergées | Nage, plongée, courants, reliques sous-marines, sauvetage de faune ; respiration prolongée | **Nacreon**, sentinelle aquatique : manipuler les courants et ouvrir des vannes |
| 3 — Les Cimes d'Oréal | Falaises, passerelles, canopée, montagnes | Planeur original en fibres végétales, courants ascendants, livraisons, passages aériens ; maîtrise du vent | **Aérovyr**, rapace de brume : parcours aérien et points d'ancrage |
| 4 — Les Cavernes de Sylve | Réseau souterrain, cristaux, tunnels, lacs obscurs | Échos, lumière, énigmes sonores et plateformes ; lanterne de graine | **Litharion**, colosse cristallin : réorienter les reflets pour dissiper ses protections |
| 5 — Le Désert des Chants | Dunes, canyons, ruines, oasis | Tempêtes, surf sur sable, pistes cachées, orientation ; glissade de sable | **Sablune**, créature fouisseuse : lire les vibrations et protéger l'oasis |
| 6 — Le Royaume des Neiges | Montagnes enneigées, glaciers, villages gelés | Traversées glissantes, grottes de glace, refuges thermiques, sauvetage ; adhérence de givre | **Givremorne**, cervidé titanesque : briser les entraves glacées via des balises |
| 7 — Les Marais Lumineux | Mangroves, plantes bioluminescentes, brume et îlots | Boues, radeaux, végétaux mobiles, observation nocturne ; rebond végétal | **Myrk**, amphibien ancien : assainir les bassins et rétablir les lucioles |
| 8 — Les Terres Ardentes | Volcans, falaises basaltiques, geysers, îlots | Plateformes thermiques, éruptions prévisibles, voies de refroidissement ; protection temporaire | **Ignorak**, salamandre minérale : refroidir les conduits et éviter les zones instables |
| 9 — L'Archipel des Nuages | Îles flottantes, cités suspendues, ponts organiques | Vol avancé, vent variable, ruines suspendues, défis d'altitude ; impulsion aérienne | **Orvane**, dragon-plante original : atteindre les sanctuaires flottants pour le délivrer |
| 10 — Le Cœur d'Elyr | Vallée ancienne, forêt de lumière et sanctuaire central | Énigmes combinant les compétences, retrouvailles, choix de fin et dernier voyage | **Umbrelith**, manifestation de la brume : affrontement multi-phase mêlant nage, vol, escalade, esquive et restauration |

## 4. Gameplay et systèmes
- Déplacements : marche/course, sprint, saut, double saut à débloquer, escalade, nage surface et plongée, glissade, planer et courants ascendants. Interactions avec lianes, branches, ponts mobiles, eau, objets et montures si justifiées.
- Caméra libre à la troisième personne, zoom, correction collision, recentrage, sensibilité réglable ; pas de caméra tremblante imposée.
- Animations fluides avec rig squelettique, transitions AnimationTree, adaptation au sol (IK si compatible avec le rig), impacts non graphiques et physique de traversée fiable.
- Énigmes de l'environnement, défis chronométrés facultatifs, collecte utile, artisanat léger, compétences et carte avec journal des quêtes, objectifs, boussole et marqueurs facultatifs.
- Système de vie, endurance et progression ; pas de progression artificiellement bloquée par des achats ; difficulté réglable, avec aide à l'exploration.
- Faune autonome : déplacements, alimentation, repos, fuite, interactions sociales. PNJ avec dialogues, horaires simplifiés et quêtes contextuelles ; ennemis avec IA et télégraphie lisible.
- Cycle jour/nuit et météo par région lorsque le coût mobile le permet, musique originale distincte, ambiances naturelles et mixage paramétrable.
- Sauvegarde automatique aux étapes importantes et sauvegardes manuelles sur plusieurs emplacements, versionnement des sauvegardes et récupération en cas d'interruption ; jeu jouable hors ligne.

## 5. Production des GLB
Objectif initial (à affiner après le prototype) : environ 230 modèles maîtres uniques, hors variantes de texture, animations et LOD.
| Famille | Cible |
|---|---:|
| Héros jouable | 1 |
| PNJ et compagnons | 20 |
| Faune terrestre, aquatique, volante | 45 |
| Créatures hostiles distinctes | 24 |
| Boss majeurs / mini-boss | 10 / 10 |
| Végétation (arbres, plantes, champignons) | 35 |
| Structures (ponts, villages, ruines, sanctuaires) | 35 |
| Objets interactifs, équipements, transports légers, roches et accessoires | 50 |
| **Total** | **230** |

Pas de cubes, capsules ou primitives visibles comme assets finaux. Godot est le moteur d'intégration, pas l'outil de création des modèles finaux. Créer d'abord les planches de concept et vues utiles ; produire des meshes originaux avec Blender ou un pipeline 3D capable d'exporter GLB ; corriger topologie, UV, rig, matériaux et animations avant intégration. Les terrains seront assemblés par tuiles/reliefs, textures et modules GLB, plutôt qu'un modèle monolithique par monde.

### Normes qualité
- Format glTF 2.0 .glb avec textures intégrées, échelle mètres, orientation cohérente, noms stables et pivot correct.
- Textures PBR (base color, normal, roughness, metallic, AO si utile), cohérentes selon les familles ; 2K pour héros/boss rapprochés si justifié, 1K pour beaucoup d'accessoires, 512 px ou atlas pour petits éléments ; variantes selon budgets et tests.
- Générer LOD et collision simplifiée séparée pour les modèles lourds. Budgets initiaux par LOD0 à ajuster : héros ~15–35k triangles, boss ~20–60k, PNJ/faune ~4–20k, accessoires ~300–6k selon taille/importance. Les formes, silhouettes et lisibilité priment sur un nombre de triangles.
- Rig en os déformant correctement le mesh, poids propres, animations bouclées et synchronisées. Héros : repos, marche, course, sprint, saut, chute, atterrissage, nage, plongée, escalade, glissade, planage, interactions, réactions, émotions. Créatures : animation par anatomie (quadrupède, vol, reptile, amphibien, poisson), boss : attaques lisibles et états de phase.
- Pour chaque GLB : fiche ID, famille, chapitre, statut, source/droits, dimensions, triangles, textures, poids et liste des animations ; aperçu visuel de plusieurs angles et vérification de l'import Godot, rig, collision et performances.
- Aucune réutilisation d'assets de jeux tiers ; provenance vérifiée, pas de secrets dans le dépôt. Compression et optimisations contrôlées visuellement.
- Stockage de développement : dépôt Velumi, assets organisés par catégories ; stratégie Git LFS/registre d'artefacts à confirmer avant l'envoi de gros binaires. Remettre les GLB validés dans l'espace de fichiers de l'éditeur (dossier prévu) et documenter les statuts. Ne pas annoncer une livraison avant de vérifier le transfert.

### Organisation prévue
```
assets/
  characters/hero/
  characters/npc/
  creatures/{land,aquatic,flying,hostile}/
  bosses/ch01_ch10/
  minibosses/
  environments/ch01_ch10/
  vegetation/
  props/
  equipment/
  animations/
  audio/
  manifests/
scenes/
scripts/
data/quests/
data/chapters/
tests/
docs/
```

## 6. Phasage avec portes de validation
1. **Préproduction** : bible graphique, narration, mécaniques, style du héros, concept de chacun des 10 boss, inventaire et gabarits des GLB. Valider les premiers rendus.
2. **Prototype vertical** : un segment complet du chapitre 1 avec héros finement modélisé, faune, PNJ, véritable quête, terrain détaillé, déplacements, caméra et boss jouable. Appareil Android : mesurer chargement, fluidité et interactions. Aucun chapitre suivant n'est déclaré prêt tant que ce socle n'est pas validé.
3. **Production artistique par lots** : héros et animations, végétation/structures du premier biome, créatures, boss ; puis lots par biomes 2–10. Contrôle de chaque GLB avant intégration et sauvegarde des versions approuvées.
4. **Production gameplay** : finaliser chapitre 1 ; chapitres 2–3 ; chapitres 4–6 ; chapitres 7–9 ; chapitre 10 et fin. Tests de durée et de variété à chaque lot.
5. **Alpha intégrale** : toutes les quêtes terminables, sauvegardes, animations et collisions, absence de softlocks, progression, interactions et tutoriel.
6. **Bêta Android** : appareils de différentes puissances ; qualité basse/moyenne/haute, fluidité cible 30 FPS stables sur cible Android moyenne et option 60 FPS si possible ; profils thermiques, mémoire et autonomie. Streaming des zones, instancing, occlusion/LOD, textures compressées et audio adapté sans dégrader inutilement le rendu.
7. **Préparation Google Play** : APK de test distinct si nécessaire, package public proposé com.sync30.velumi (disponibilité à vérifier), build release AAB signé, versionCode croissant, GitHub Actions, clés en secrets sécurisés, politiques à jour, fiche Play avec captures réelles, droits, confidentialité et classification adéquate. Test interne/fermé avant production. Modèle économique et prix à valider séparément ; proposition : démo gratuite du premier chapitre puis déblocage unique des neuf autres, hors connexion après validation de l'achat selon les règles de Google Play. Aucune publicité intrusive.
8. **Publication et maintenance** : publier uniquement après validation des tests et vérifier l'état réel Play Console ; journal de reprise, commits par phase, suivi des bugs et mises à jour compatibles.

## 7. Critères d'acceptation
- Chaque chapitre a son identité visuelle, objectifs distincts, boss et mécanismes propres ; une quête scénarisée, pas un simple texte ou une cible vide.
- Toutes les missions principales sont terminables ; chemins, collisions, UI, sauvegardes et retours Android testés.
- Tous les modèles finaux passent import et contrôle visuel, animation/collision si applicables. Aucun low-poly générique à la place du rendu approuvé.
- Les objectifs de durée sont mesurés avec des joueurs ; les objectifs FPS et qualité sont vérifiés sur appareils, pas déduits d'un simple build.
- Aucune prétention de publication, de validation, de performance ou de modèle livré avant vérification effective.
- État du projet : 230 modèles maîtres créés et contrôlés. Le prototype vertical, les collisions, l'IA et le gameplay restent à développer et tester.
