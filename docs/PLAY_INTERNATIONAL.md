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

## Préparation Console — 24 décembre 2026
- Fiche réellement créée : VELUMI: Breath of the Woods, ID 4972618526290757925, com.sync30.velumi.play, jeu gratuit à télécharger, langue par défaut anglais (États-Unis). L'éditeur a confirmé les deux déclarations de création (règles Google Play et export américain).
- Tableau de bord : https://play.google.com/console/u/0/developers/6943961586606925576/app/4972618526290757925/app-dashboard
- Fiche anglaise enregistrée comme brouillon (titre, descriptions, icône RGBA 512x512, bannière JPEG 1024x500, 8 captures dont 4 en 1080x1920). Fiches FR/ES textuelles préparées dans play/store_listing.json, pas encore enregistrées dans la Console. Aucun envoi en revue.
- Les documents et les visuels sont rangés dans CHK, dossier « signature play store et autre », sous-dossiers « signature document » et « logo banieere image ».
- Politique FR/EN/ES publiée sur https://chasmet.github.io/sync30/velumi/privacy.html (HTTP 200 vérifié), dépôt Chasmet/sync30, commit e9710970fefd0ea995ef5bfca4cfae7e7d6ed8e5. URL enregistrée et vérifiée dans Play Console. Lien ajouté aux paramètres du jeu public; smoke test Godot OK.
- Déclarations enregistrées et confirmées par Console : confidentialité, aucune publicité, application non gouvernementale. Autres formulaires à finaliser. Accès à déclarer restreint en raison du déverrouillage payant, fournir une méthode d'accès intégral à Google pour la revue. Public cible à confirmer; ne pas prétendre avoir obtenu un classement PEGI. Audit sécurité des données à terminer sur AAB/SDK définitifs.
- Aucun produit payant activé, aucune clé de signature ajoutée au dossier documentaire, aucun AAB signé ni soumis. Conserver la clé privée dans un coffre sécurisé. Bande-annonce YouTube à intégrer lorsque fournie.

## Mise à jour finale de la session
- Fiche anglaise passée de brouillon à **Ready to send for review**. Étiquetage IA enregistré pour icône et bannière; les huit captures sont de véritables captures du jeu.
- Catégorie Adventure enregistrée et vérifiée après rechargement. Coordonnées saisies, mais les champs redeviennent vides après rechargement malgré « Change saved »; ne pas considérer la rubrique catégorie + contact terminée. Téléphone facultatif laissé vide. À reprendre sur un navigateur au premier plan.
- Tableau de bord vérifié : **4/12** tâches terminées (confidentialité, publicité, application gouvernementale, fiche principale). Aucun envoi en revue.

## Reprise — déclarations et accès revue (24 décembre, session suivante)
- Tableau de bord vérifié : **8/12** tâches terminées. En plus des 4 précédentes, déclarations santé (aucune fonction de santé), finances (aucun service financier), professionnel (statut trader hérité de l'entreprise) et accès restreint enregistrées. Aucun envoi en revue.
- Page One-time products vérifiée : la Console ne permet pas de créer le produit avant l'envoi d'un build avec permission BILLING. Prix de base 1,39 EUR TTC, produit velumi_full_unlock, non encore créé.
- Code public : mode de revue à part de l'entitlement Google Play. Une empreinte SHA-256 d'un code aléatoire non expirant est incluse; le code clair n'est ni dans le dépôt, ni dans les notes CHK. Entrer dans Réglages > Accès revue, choisir chapitre 1-10 et secteur 1-8; ouvrir la session sans achat ni sauvegarde et quitter via la même rubrique. Le statut d'achat n'est jamais modifié. La session ne persiste pas au redémarrage. Un code divulgué devra être remplacé dans une nouvelle version.
- Détails privés enregistrés en anglais sous « VELUMI full game - review access » dans Sign in details, relus après rechargement et vérifiés. Ne pas publier ni copier le code dans des documents. Tester l'accès sur le véritable AAB avant soumission.
- Test Godot local 4.8 : VELUMI_PLAY_SMOKE_OK incluant validation du vrai code (via variable de test, non affiché), rejet du code invalide, ouverture/fermeture du dialogue, accès direct au chapitre 10 secteur 8, aucune écriture de sauvegarde, retour à la barrière payante. Nettoyage Godot à la fermeture parfois avec avertissements; pas de test Android réel.
- Audit source du plugin officiel Godot Google Play Billing 3.3.0 : dépendance billing-ktx 9.1.0, interface de paiement, détail des produits, reçu/jeton de transaction validé et conservé localement, accusé de réception transmis à Google Play; aucun SDK publicitaire/analytique dans le code examiné. Le manifeste et les dépendances résolues du futur AAB restent à vérifier avant déclaration de sécurité des données définitive. Sources : https://support.google.com/googleplay/android-developer/answer/10787469 et https://support.google.com/googleplay/android-developer/answer/15748846.
- Contact : encore non persistant lors de deux méthodes de saisie, malgré « Change saved ». Traductions FR/ES : textes prêts, menu Manage languages inaccessible aux contrôles CHK en arrière-plan. Public cible en attente du choix de l'éditeur; classement IARC en attente d'accord aux conditions IARC (demande de confirmation envoyée). 
