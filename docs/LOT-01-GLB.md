# VELUMI — Lot 01 / chapitre 1
Date : 23 décembre 2026 — Sync 30 Numérique

Statut : premières créations 3D originales, prototypes artistiques et techniques. Elles ne sont pas encore validées en qualité production finale.

| Modèle | Dossier | Taille sur téléphone (octets) | Os | Clips |
|---|---|---:|---:|---:|
| VEL_H001_Velumi.glb | 01-Heros | 1976464 | 20 | 6 |
| VEL_F001_Luminelle.glb | 02-Faune | 861784 | 6 | 3 |
| VEL_F002_Sylvandre.glb | 02-Faune | 1773256 | 18 | 4 |
| VEL_B001_Bramor.glb | 03-Boss | 2459616 | 13 | 4 |
| VEL_E001_Ancient_Root_Tree.glb | 04-Environnements | 3538116 | 0 | 0 |
 
Total : 5 modèles, 4 rigs, 17 clips d'animation. Arbre statique ; les collisions simplifiées et LOD seront réalisés lors de l'intégration.

## Clips inclus
- Velumi : Glide_Pose, Idle_Breathing, Jump_InPlace, Run, Swim, Walk.
- Luminelle : Flight_Glide, Flight_Hover, Rest_Wings.
- Sylvandre : Graze, Idle_Alert, Trot, Walk.
- Bramor : Idle_Guardian, Root_Slam, Stagger, Walk_Heavy.

## Contrôles effectués
- Création Blender 4.3.2 : maillages originaux, couleurs de sommets, matériaux PBR, normal maps embarquées, UV ; armatures et mouvements bouclés ou poses animées suivant le clip.
- Rendu visuel des cinq modèles ; aperçus PNG issus des modèles, pas des images conceptuelles.
- Godot 4.8 headless : cinq scènes importées localement ; quatre squelettes reconnus ; 17 clips retrouvés et lancés via AnimationPlayer. Ce contrôle technique ne valide pas encore collision, qualité des poses en mouvement, fluidité Android ou intégration au jeu.
- Téléphone : les cinq GLB ont été importés dans les dossiers demandés ; leurs tailles, MIME model/gltf-binary, en-têtes glTF v2 et longueurs déclarées ont été vérifiés. Pas encore de test de lecture visuelle du viewer sur le téléphone. La variante locale de Luminelle comporte une différence de taille par rapport au fichier livré ; le fichier téléphone a un en-tête valide, mais le contrôle Godot concerne le fichier local.
- Source originale du générateur conservée dans tools/build_assets.py du dépôt Velumi. Pas de modèle de jeu tiers réutilisé.

## Reste à faire
Validation des silhouettes et style artistique par l'éditeur ; améliorer le réalisme des fourrures, les transitions anatomiques, les détails des textures, les animations, intégrer collisions/LOD et contrôler le rendu sur Android. Continuer les lots par chapitre — objectifs de la feuille de route : 230 modèles, 10 chapitres.
