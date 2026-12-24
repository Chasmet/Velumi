# VELUMI — candidature Google Play internationale
État au 24 décembre 2026.

- Éditeur : Sync 30 Numérique. Dépôt Chasmet/Velumi, branche `play-international`.
- Base personnelle : main, v0.4.0, package com.sync30.velumi.preview (préservé).
- Candidat Google Play : v0.5.0, code 1, package com.sync30.velumi.play, preset Android Play, ARM64, API 36, AAB signé.
- Téléchargement gratuit. Chapitre 1 (8 secteurs) accessible sans limite. Achat unique non consommable `velumi_full_unlock`, chapitres 2 à 10. Cible 1,39 € TTC en EUR, prix locaux ajustés au taux, aux règles et aux taxes Google Play. Distribution : tous les territoires admissibles. Pas de publicité ajoutée ni d'abonnement.
- Localisation FR, EN, ES : catalogue de 503 entrées, titres et dialogues des 80 secteurs, missions, menus et réglages; choix de langue du texte et du doublage distinct.
- Audio : lecteur de fichiers OGG par langue, chapitre, secteur et réplique, atténuation de l'ambiance pendant la voix. Trois premières répliques anglaises générées via Sound, découpées aux silences et importées par Godot; vérification auditive et doublages intégraux FR/EN/ES restant à faire. Ne pas annoncer le doublage complet.
- Achat : prix formaté retourné par Google Play, signature RSA des reçus, package et produit contrôlés, refus du paiement en attente, validation/accusé de réception, sauvegarde locale de l'achat validé, restauration et contrôle de révocation. Le cache local n'est pas une validation serveur anti-fraude; un contrôle backend pourra renforcer la sécurité.
- Séparation du package et du mécanisme de mise à jour personnelle. Le programme public ne lance pas l'installateur de prévisualisation.
- Test local Godot 4.8 : import sans erreur de script, `VELUMI_PLAY_SMOKE_OK` (catalogue, secteurs gratuits, écran d'achat, accès bloqué, annulation et déverrouillage simulé, signatures valides et altérées). Avertissements de nettoyage Godot à la fermeture. Pas de transaction réelle testée.
- Pipeline .github/workflows/velumi-play-aab.yml : test puis contrôle des secrets, compilation conditionnelle; vérification de la signature, package, version, API, permission Billing; pas de permission d'installation APK.
- Secrets dédiés à créer : VELUMI_PLAY_UPLOAD_JKS_B64, VELUMI_PLAY_UPLOAD_ALIAS, VELUMI_PLAY_UPLOAD_PASSWORD, VELUMI_PLAY_BILLING_PUBLIC_KEY_PEM. Ne pas réutiliser les secrets de la version preview ou de KAYRO. Conserver la clé de téléversement dans le coffre; documenter l'empreinte publique après génération.
- Fiche trilingue : play/store_listing.json. Il manque la création confirmée de la fiche Console, les captures finales de la version publique, les déclarations, l'activation du produit, les prix/territoires, les secrets et la clé publique, la compilation signée et les tests sur piste interne (achat, annulation, restauration, remboursement), puis soumission. Le package a été affiché disponible dans Play Console; aucun enregistrement de publication confirmé.

## Vérifications complémentaires — 24 décembre
- Campagne hors paiement (simulation de parcours par joystick et boutons) : `CAMPAIGN OK 10/10`, 80 secteurs, 80 dialogues, 20 décisions, aucun retry.
- Sauvegardes : 3/3 rechargées, défaite/reprise, talents, choix, coffre et migration avec sauvegarde de sécurité validés.
- Gate renforcé : un fichier de sauvegarde de chapitre payant est refusé sans altérer son empreinte SHA-256, et les 3 fichiers anglais sont importables.
- GitHub Actions run 51518909255 : test qualité terminé avec succès ; préflight a détecté les secrets de signature/clé non disponibles, donc **export AAB ignoré**. Le résultat ne signifie pas une compilation Android.
