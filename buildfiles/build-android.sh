#!/usr/bin/env bash
# VELUMI • isolated Android export. Only the game directory is copied.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
source_dir=$(realpath "${1:-$here/../game}")
out=$(realpath -m "${2:-$here/.cache/dist/VELUMI-0.5.2-arm64.apk}")
export ANDROID_HOME="${ANDROID_HOME:-$here/.cache/sdk}"
export JAVA_HOME="${JAVA_HOME:-$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")}"
export XDG_DATA_HOME="${VELUMI_GODOT_DATA:-$here/.cache/data}"
export XDG_CACHE_HOME="$here/.cache/cache"
export XDG_CONFIG_HOME="$here/.cache/config"
unsigned_only="${VELUMI_UNSIGNED_ONLY:-0}"
if [[ "$unsigned_only" != 1 ]]; then
  export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="${GODOT_ANDROID_KEYSTORE_RELEASE_PATH:-$here/.cache/keys/preview49.jks}"
  export GODOT_ANDROID_KEYSTORE_RELEASE_USER="${GODOT_ANDROID_KEYSTORE_RELEASE_USER:-velumi-preview49}"
  if [[ -z "${GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD:-}" && -f "$here/.cache/keys/preview49.pass" ]]; then
    export GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="$(cat "$here/.cache/keys/preview49.pass")"
  fi
  : "${GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD:?Use the private VELUMI preview signing credentials}"
  test -f "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH"
else
  [[ "$out" == *-UNSIGNED.apk ]] || { echo 'Unsigned audit output must end with -UNSIGNED.apk' >&2; exit 1; }
fi
test -f "$source_dir/project.godot"
test -f "$source_dir/portrait.png"
test -f "$source_dir/export_presets.cfg"
test -f "$XDG_DATA_HOME/godot/export_templates/4.9.dev1/android_release.apk"
godot --version | grep -q '^4\.9\.dev1\.'
tools="$ANDROID_HOME/build-tools/36.1.0"
mkdir -p "$here/.cache" "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME/godot" "$(dirname "$out")"
tmp=$(mktemp -d "$here/.cache/export.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/scene"
tar -C "$source_dir" --exclude='.godot' --exclude='.git' --exclude='*.keystore' --exclude='*.jks' --exclude='*.apk' --exclude='*.p12' --exclude='*.pass' --exclude='*.aab' -cf - . | tar -C "$tmp/scene" -xf -
python3 "$here/share-textures.py" --stage "$tmp/scene"
python3 "$here/prepare-voices.py" "$here/../build-assets/velumi-voices-0.6.0" "$tmp/scene"
cat > "$XDG_CONFIG_HOME/godot/editor_settings-4.9.tres" <<SETTINGS
[gd_resource type="EditorSettings" format=3]

[resource]
export/android/android_sdk_path = "$ANDROID_HOME"
export/android/java_sdk_path = "$JAVA_HOME"
SETTINGS
run_godot() {
  local where="$1"
  shift
  if ! godot --headless --path "$tmp/scene" "$@" > "$where" 2>&1 || grep -qE '^(SCRIPT )?ERROR:|Parse Error:|Compile Error:' "$where"; then
    grep -B 2 -A 4 -E 'ERROR:|[Pp]arse [Ee]rror:|[Cc]ompile [Ee]rror:' "$where" || tail -n 40 "$where"
    exit 1
  fi
}
# Sign exactly once after adding the native integration to the project.
sed -i 's/^package\/signed=true$/package\/signed=false/' "$tmp/scene/export_presets.cfg"
android_jar="$ANDROID_HOME/platforms/android-36/android.jar"
mkdir -p "$tmp/java" "$tmp/dex"
if [[ -x "$JAVA_HOME/bin/javac" ]]; then
  "$JAVA_HOME/bin/javac" --release 8 -classpath "$android_jar" -d "$tmp/java" "$here/UpdateInstaller.java"
else
  "$JAVA_HOME/bin/java" -jar "$here/.cache/ecj.jar" -1.8 -proc:none -classpath "$android_jar" -d "$tmp/java" "$here/UpdateInstaller.java"
fi
"$tools/d8" --min-api 24 --lib "$android_jar" --output "$tmp/dex" "$tmp/java/com/sync30/velumi/preview49/UpdateInstaller.class"
echo 'Importing the isolated Godot game…' 
run_godot "$here/.cache/import-android.log" --import
echo 'Exporting Android ARM64…'
run_godot "$here/.cache/export-android.log" --export-release Android "$tmp/unsigned.apk"
python3 "$here/assemble-preview.py" "$tmp/unsigned.apk" "$tmp/dex/classes.dex" "$tmp/native.apk"
"$tools/zipalign" -f -P 16 4 "$tmp/native.apk" "$tmp/aligned.apk"
if [[ "$unsigned_only" == 1 ]]; then
  cp "$tmp/aligned.apk" "$tmp/game.apk"
  if "$tools/apksigner" verify "$tmp/game.apk" >/dev/null 2>&1; then
    echo 'Audit APK unexpectedly has a valid signature.' >&2; exit 1
  fi
else
  "$tools/apksigner" sign --ks "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH" --ks-key-alias "$GODOT_ANDROID_KEYSTORE_RELEASE_USER" --ks-pass env:GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD --key-pass env:GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD --out "$tmp/game.apk" "$tmp/aligned.apk"
  "$tools/apksigner" verify --verbose --print-certs "$tmp/game.apk" > "$tmp/cert"
  grep -q -E '^Verified using v[23] scheme .*: true' "$tmp/cert"
  if ! grep -Fxq 'Signer #1 certificate SHA-256 digest: 4a6c537a4f6906ab19e6fe77495673e3f7310610ae2069b003ce2b1898ca987d' "$tmp/cert"; then
    echo 'Unexpected VELUMI preview certificate. Check the signing key before attempting an update.' >&2
    exit 1
  fi
fi
"$tools/zipalign" -c -P 16 4 "$tmp/game.apk"
"$tools/aapt" dump badging "$tmp/game.apk" > "$tmp/badging"
grep -q "^package: name='com.sync30.velumi.preview49'" "$tmp/badging"
grep -q "^native-code: 'arm64-v8a'$" "$tmp/badging"
grep -q "uses-feature: name='android.hardware.screen.portrait'" "$tmp/badging"
for perm in INTERNET REQUEST_INSTALL_PACKAGES; do
  grep -Fq "uses-permission: name='android.permission.$perm'" "$tmp/badging" || { echo "Missing $perm" >&2; exit 1; }
done
"$tools/aapt" dump xmltree "$tmp/game.apk" AndroidManifest.xml > "$tmp/manifest"
"$tools/aapt" dump xmltree "$tmp/game.apk" res/xml/godot_provider_paths.xml > "$tmp/paths"
grep -q 'files-path' "$tmp/paths"
grep -A4 'androidx.core.content.FileProvider' "$tmp/manifest" | grep -q 'com.sync30.velumi.preview49.fileprovider'
# The 4.9 template needs distinct AndroidX Startup and FileProvider authorities.
python3 - "$tmp/manifest" <<'PY_AUTHORITY'
import sys,re
text=open(sys.argv[1]).read()
providers=re.split(r"(?m)^\s*E: provider\b",text)[1:]
auth={}
for provider in providers:
    top=provider.split("E: ",1)[0]
    name=re.search(r'android:name[^=]*="([^"]+)"',top)
    authority=re.search(r'android:authorities[^=]*="([^"]+)"',top)
    if name and authority: auth[name.group(1)]=authority.group(1)
file_provider=auth.get("androidx.core.content.FileProvider")
startup_provider=auth.get("androidx.startup.InitializationProvider")
assert file_provider=="com.sync30.velumi.preview49.fileprovider",auth
assert startup_provider and startup_provider!=file_provider,auth
PY_AUTHORITY
"$tools/dexdump" "$tmp/dex/classes.dex" > "$tmp/dexinfo"
grep -q 'Lcom/sync30/velumi/preview49/UpdateInstaller;' "$tmp/dexinfo"
grep -q '(Landroid/app/Activity;Ljava/lang/String;)Ljava/lang/String;' "$tmp/dexinfo"
python3 - "$tmp/game.apk" "$tmp/scene" "$tmp/dex/classes.dex" <<'PY'
import pathlib, sys, zipfile
apk, game, helper = map(pathlib.Path,sys.argv[1:])
with zipfile.ZipFile(apk) as z:
    bad = z.testzip()
    assert not bad, bad
    paths = set(z.namelist())
    assert any(z.read(path)==helper.read_bytes() for path in paths if path.startswith('classes') and path.endswith('.dex')), 'Missing updater DEX'
    for item in ('classes.dex','lib/arm64-v8a/libgodot_android.so','assets/project.binary','assets/main.tscn.remap','assets/portrait.png.import'):
        assert item in paths, f'Missing {item}'
    glbs = [p.relative_to(game).as_posix() for p in (game/'assets').rglob('*.glb')]
    absent = [model for model in glbs if ('assets/'+model+'.import') not in paths]
    assert not absent, 'Missing model remaps: '+str(absent)
    voices = [p.relative_to(game).as_posix() for p in (game/'play'/'voices').rglob('*.ogg')]
    assert len(voices)==720, f'Expected 720 voices, found {len(voices)}'
    missing_voices=[v for v in voices if ('assets/'+v+'.import') not in paths]
    assert not missing_voices, 'Missing voice remaps: '+str(missing_voices)
    for v in voices:
        remap=z.read('assets/'+v+'.import').decode()
        import re
        m=re.search(r'path="res://([^"]+)"',remap)
        assert m and 'assets/'+m.group(1) in paths, (v,remap[:120])
    print('Voice pack: 720 imported audio resources present')
    prohibited = [p for p in paths if p.endswith(('.jks','.keystore','.pass','.p12'))]
    assert not prohibited, 'Keystore content must never ship in the APK'
    print(f'ZIP OK. {len(glbs)} imported GLB files present. APK size {apk.stat().st_size} bytes')
PY
grep -E '^(package:|native-code:|sdkVersion:|targetSdkVersion:|uses-permission:)' "$tmp/badging"
if [[ "$unsigned_only" != 1 ]]; then
  grep -E 'certificate SHA-256|^Verified using v[23] ' "$tmp/cert"
else
  echo 'UNSIGNED AUDIT ONLY — NOT INSTALLABLE, NEVER PUBLISH AS AN UPDATE'
fi
mv -f "$tmp/game.apk" "$out"
(cd "$(dirname "$out")" && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
cat "$out.sha256"
echo "$out"

