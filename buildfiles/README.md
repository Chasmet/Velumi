# VELUMI · APK de test Android

La version de test utilise le paquet `com.sync30.velumi.preview` et le certificat de test VELUMI. Elle se distingue du futur paquet Google Play et peut coexister avec ce dernier. Le profil cible ARM64, API 24 ou supérieure, en portrait.

## Compiler sous Linux

Utiliser Godot 4.9 Dev 1, les modèles Android officiels 4.9 Dev 1, un JDK 17 ou 21, les Android Platform Tools, les Command-line Tools latest, la plateforme Android 36 et les Build Tools 36.1.0. Définir `ANDROID_HOME`, `JAVA_HOME` et `VELUMI_GODOT_DATA` (par exemple `$HOME/.local/share`, parent du répertoire `godot/export_templates/4.9.dev1`).

Renseigner dans le coffre de compilation les variables `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `GODOT_ANDROID_KEYSTORE_RELEASE_USER` et `GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD`. Garder la clé et le mot de passe hors du dépôt. Exécuter cette commande depuis la racine du projet.

```sh
bash buildfiles/build-android.sh game dist/VELUMI-arm64.apk
```

Le script importe une copie isolée du jeu, fabrique et signe l’APK de test avec le modèle optimisé, puis vérifie la signature, l’alignement, le paquet, l’architecture, l’orientation, les permissions Internet et de demande d’installation, l’intégrité du ZIP et la présence de chaque GLB importé. Le fichier `.sha256` est enregistré à côté de l’APK. Ces vérifications ne remplacent pas un essai du jeu sur téléphone.

Avant une mise à jour, augmenter `version/code`, maintenir la cohérence de `version/name` et de la version de `project.godot`, puis contrôler le certificat avant installation. Le script exige cette empreinte SHA-256 du certificat de la première préversion locale.

```
ff93390e0302f6962380d21d5763bac5c3430e3d276aeaa9f4c85da338dde21b
```

## Mise à jour de la version de test

Ce profil est réservé aux essais distribués en dehors de Google Play. Il utilise `INTERNET` pour la recherche et le téléchargement et `REQUEST_INSTALL_PACKAGES` pour appeler la confirmation d’Android. La version Google Play devra utiliser un profil et un circuit de mise à jour distincts.

Le script compile `UpdateInstaller.java` avec le SDK Android et D8. Avant l’alignement et la signature, `assemble-preview.py` ajoute la classe au paquet et sépare les autorités de FileProvider et AndroidX Startup, dupliquées lors de l’export avec ce modèle Godot. L’export standard depuis l’éditeur ne réalise pas ces étapes.

Après vérification de l’empreinte du téléchargement, le jeu peut appeler `UpdateInstaller.install(Activity, String)` avec le chemin absolu d’un APK placé directement sous `user://updates/`. Le module vérifie l’identité du paquet, la signature et la progression du code de version. Il partage un accès temporaire en lecture seule à l’APK grâce à FileProvider.

- `PERMISSION_REQUIRED` ouvre la gestion des sources d’installation. Après autorisation, relancer la demande pour effectuer à nouveau les contrôles.
- `INSTALL_REQUESTED` indique l’ouverture du dialogue Android. Vérifier la version au démarrage suivant avant de conclure à une installation.
- `INVALID_FILE`, `INVALID_PACKAGE`, `INVALID_SIGNATURE` et `NOT_NEWER` empêchent la demande d’installation.
- `UNAVAILABLE` et `ERROR` indiquent un échec technique. Conserver la version actuelle et sa sauvegarde.

## GitHub Actions

Le fichier `velumi-android.yml` se place sous `.github/workflows/`. La branche de diffusion est `main`.

**Publication de l’APK signé localement.** Une modification de `release/preview.json` sur `main` déclenche le téléchargement des objets Git de l’APK dans l’ordre du tableau `chunks`. Le manifeste doit contenir `version` au format `x.y.z`, `versionCode` entier, `sha256` en hexadécimal et `chunks` sous forme de liste d’identifiants Git de 40 caractères en minuscules. Aucun secret de signature n’est nécessaire dans ce mode.

**Compilation manuelle.** Configurer dans le coffre de compilation les secrets de dépôt `VELUMI_PREVIEW_KEYSTORE_BASE64`, `VELUMI_PREVIEW_ALIAS` et `VELUMI_PREVIEW_PASSWORD` avec la même clé de test. L’artefact de compilation inclut l’APK et son empreinte. Le paramètre manuel `publish`, désactivé par défaut, permet également la diffusion de cette nouvelle version si le nom et le code de version progressent.

**Contrôle.** Avant diffusion, le workflow vérifie le paquet, sa signature, le certificat, les permissions attendues, la version, l’architecture ARM64 et l’alignement. La publication porte le tag `vX.Y.Z`, le fichier `VELUMI-X.Y.Z-arm64.apk` et les lignes `versionCode` et `SHA256` dans les notes. Le workflow relit la dernière publication et vérifie l’empreinte de l’APK téléchargé. Pour le jeu, la consultation sans authentification de la dernière publication et du fichier doit être possible.

Le dossier `buildfiles/.cache/` est strictement local. Ne jamais le synchroniser, le joindre à une archive ou le publier.


### APK 0.5.0 — expérience Godot 4.9
Branche isolée `apk-0.5.0-godot49`. Le nouveau pipeline teste la physique et la campagne avant signature et publication du seul canal APK direct. Identifiant, certificat, sauvegardes et mécanisme de mise à jour restent inchangés. Aucun export Play Store.
