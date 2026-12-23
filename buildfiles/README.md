# VELUMI · APK de test Android

La version de test utilise le paquet `com.sync30.velumi.preview` et le certificat de test VELUMI. Elle se distingue du futur paquet Google Play et peut coexister avec ce dernier. Le profil cible ARM64, API 24 ou supérieure, en portrait.

## Compiler sous Linux

Utiliser Godot 4.8 stable, les modèles Android officiels 4.8 stable, un JDK 17 ou 21, les Android Platform Tools, les Command-line Tools latest, la plateforme Android 36 et les Build Tools 36.1.0. Définir `ANDROID_HOME`, `JAVA_HOME` et `VELUMI_GODOT_DATA` (par exemple `$HOME/.local/share`, parent du répertoire `godot/export_templates/4.8.stable`).

Renseigner dans le coffre de compilation les variables `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `GODOT_ANDROID_KEYSTORE_RELEASE_USER` et `GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD`. Garder la clé et le mot de passe hors du dépôt. Depuis la racine :

```sh
bash buildfiles/build-android.sh game dist/VELUMI-arm64.apk
```

Le script importe une copie isolée du jeu, fabrique et signe l’APK de test avec le modèle optimisé, puis vérifie la signature, l’alignement, le paquet, l’architecture, l’orientation, l’absence de permission Internet, l’intégrité du ZIP et la présence de chaque GLB importé. Le fichier `.sha256` est enregistré à côté de l’APK. Ces vérifications ne remplacent pas un essai du jeu sur téléphone.

Avant une mise à jour, augmenter `version/code`, maintenir la cohérence de `version/name` et de la version de `project.godot`, puis contrôler le certificat avant installation. Empreinte SHA-256 du certificat de la première préversion locale :

```
ff93390e0302f6962380d21d5763bac5c3430e3d276aeaa9f4c85da338dde21b
```

## GitHub Actions

Le workflow manuel `velumi-android.yml` s’installe sous `.github/workflows/`. Il compile depuis la branche `main` uniquement. Configurer les secrets de dépôt `VELUMI_PREVIEW_KEYSTORE_BASE64`, `VELUMI_PREVIEW_ALIAS` et `VELUMI_PREVIEW_PASSWORD` avec la même clé de test. L'artefact de compilation inclut l’APK et son empreinte. Le workflow n’effectue aucune publication.

Le dossier `buildfiles/.cache/` est strictement local. Ne jamais le synchroniser, le joindre à une archive ou le publier.
