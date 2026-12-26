# VELUMI — canal APK Test 4.9

Branche isolée : `apk-0.5.0-godot49`. Paquet `com.sync30.velumi.preview49`, Android ARM64, API 24+, portrait. Ce paquet coexiste avec `com.sync30.velumi.preview` (0.1–0.4) et la version Play Store. L'ancien paquet et ses sauvegardes ne sont pas modifiés. Les sauvegardes du nouveau paquet sont indépendantes.

La clé permanente a été créée le 26/12/2026. **Ne jamais committer la clé privée ni le mot de passe.** La copie JKS chiffrée et les informations de restauration sont conservées dans la note privée « Nouvelle clé » de l'utilisateur, sous le dossier jeux vidéo vellomi. Alias `velumi-preview49`. Certificat vérifié SHA-256 :

`4a6c537a4f6906ab19e6fe77495673e3f7310610ae2069b003ce2b1898ca987d`

## Compilation et diffusion
Installer Godot 4.9 Dev 1 et ses templates officiels, Android SDK (platform-tools, cmdline-tools/latest, platforms/android-36, build-tools/36.1.0), Java 17/21. Configurer les variables de signature privées en local, ou les secrets chiffrés GitHub Actions `VELUMI_PREVIEW49_KEYSTORE_BASE64`, `VELUMI_PREVIEW49_ALIAS`, `VELUMI_PREVIEW49_PASSWORD`. Le script de compilation exige la correspondance du certificat. Ne jamais produire une nouvelle clé pour une mise à jour.

`buildfiles/build-android.sh game dist/VELUMI-0.5.2-arm64.apk`

`assemble-preview.py` corrige les attributs Vulkan de type texte dans le manifeste binaire généré par Godot 4.9 Dev 1, distingue les autorités AndroidX, ajoute le DEX de vérification/téléchargement, puis le script aligne et signe l'APK. Ne pas supprimer cette correction avant validation d'une nouvelle version du moteur.

Le canal utilise les tags **preview49-vX.Y.Z** sur les prépublications GitHub (asset VELUMI-X.Y.Z-arm64.apk, versionCode et SHA256 dans les notes). L'ancienne release latest et Google Play restent inchangés. Chaque nouvelle mise à jour doit augmenter simultanément versionCode et version/name, et conserver le package + certificat. Le fichier 0.5.2 délivré directement a été contrôlé avec apksigner v2/v3 et zipalign, et contient 106 GLB. Les performances graphiques sur téléphone restent à valider.

### Voice pack (0.5.3)
The APK-only build materializes the existing 76-part Play voice archive from build-assets/velumi-voices-0.6.0 with SHA-256 verification. Local builds may use the complete already-extracted 720 Ogg files. All 720 voice paths and imported streams are validated in the signed APK.
