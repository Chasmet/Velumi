#!/usr/bin/env bash
# VELUMI • isolated Android export. Only the game directory is copied.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
source_dir=$(realpath "${1:-$here/../game}")
out=$(realpath -m "${2:-$here/.cache/dist/VELUMI-0.1.0-arm64.apk}")
export ANDROID_HOME="${ANDROID_HOME:-$here/.cache/sdk}"
export JAVA_HOME="${JAVA_HOME:-$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")}"
export XDG_DATA_HOME="${VELUMI_GODOT_DATA:-$here/.cache/data}"
export XDG_CACHE_HOME="$here/.cache/cache"
export XDG_CONFIG_HOME="$here/.cache/config"
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="${GODOT_ANDROID_KEYSTORE_RELEASE_PATH:-$here/.cache/keys/preview.jks}"
export GODOT_ANDROID_KEYSTORE_RELEASE_USER="${GODOT_ANDROID_KEYSTORE_RELEASE_USER:-velumi-preview}"
if [[ -z "${GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD:-}" && -f "$here/.cache/keys/preview.pass" ]]; then
  export GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="$(cat "$here/.cache/keys/preview.pass")"
fi
: "${GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD:?Use the private VELUMI preview signing credentials}"
test -f "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH"
test -f "$source_dir/project.godot"
test -f "$source_dir/portrait.png"
test -f "$source_dir/export_presets.cfg"
test -f "$XDG_DATA_HOME/godot/export_templates/4.8.stable/android_release.apk"
godot --version | grep -q '^4\.8\.stable\.'
tools="$ANDROID_HOME/build-tools/36.1.0"
mkdir -p "$here/.cache" "$XDG_CACHE_HOME" "$XDG_CONFIG_HOME/godot" "$(dirname "$out")"
tmp=$(mktemp -d "$here/.cache/export.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/scene"
tar -C "$source_dir" --exclude='.godot' --exclude='.git' --exclude='*.keystore' --exclude='*.jks' --exclude='*.apk' --exclude='*.p12' --exclude='*.pass' --exclude='*.aab' -cf - . | tar -C "$tmp/scene" -xf -
cat > "$XDG_CONFIG_HOME/godot/editor_settings-4.8.tres" <<SETTINGS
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
echo 'Importing the isolated Godot game…'
run_godot "$here/.cache/import-android.log" --import
echo 'Exporting Android ARM64…'
run_godot "$here/.cache/export-android.log" --export-release Android "$tmp/game.apk"
"$tools/apksigner" verify --verbose --print-certs "$tmp/game.apk" > "$tmp/cert"
grep -q -E '^Verified using v[23] scheme .*: true' "$tmp/cert"
if ! grep -Fxq 'Signer #1 certificate SHA-256 digest: ff93390e0302f6962380d21d5763bac5c3430e3d276aeaa9f4c85da338dde21b' "$tmp/cert"; then
  echo 'Unexpected VELUMI preview certificate. Check the signing key before attempting an update.' >&2
  exit 1
fi
"$tools/zipalign" -c -P 16 4 "$tmp/game.apk"
"$tools/aapt" dump badging "$tmp/game.apk" > "$tmp/badging"
grep -q "^package: name='com.sync30.velumi.preview'" "$tmp/badging"
grep -q "^native-code: 'arm64-v8a'$" "$tmp/badging"
grep -q "uses-feature: name='android.hardware.screen.portrait'" "$tmp/badging"
if grep -q "^uses-permission: name='android.permission.INTERNET'" "$tmp/badging"; then
  echo 'Unexpected network permission' >&2
  exit 1
fi
python3 - "$tmp/game.apk" "$tmp/scene" <<'PY'
import pathlib, sys, zipfile
apk, game = map(pathlib.Path,sys.argv[1:])
with zipfile.ZipFile(apk) as z:
    bad = z.testzip()
    assert not bad, bad
    paths = set(z.namelist())
    for item in ('lib/arm64-v8a/libgodot_android.so','assets/project.binary','assets/main.tscn.remap','assets/portrait.png.import'):
        assert item in paths, f'Missing {item}'
    glbs = [p.relative_to(game).as_posix() for p in (game/'assets').rglob('*.glb')]
    absent = [model for model in glbs if ('assets/'+model+'.import') not in paths]
    assert not absent, 'Missing model remaps: '+str(absent)
    prohibited = [p for p in paths if p.endswith(('.jks','.keystore','.pass','.p12'))]
    assert not prohibited, 'Keystore content must never ship in the APK'
    print(f'ZIP OK. {len(glbs)} imported GLB files present. APK size {apk.stat().st_size} bytes')
PY
grep -E '^(package:|native-code:|sdkVersion:|targetSdkVersion:|uses-permission:)' "$tmp/badging"
grep -E 'certificate SHA-256|^Verified using v[23] ' "$tmp/cert"
mv -f "$tmp/game.apk" "$out"
(cd "$(dirname "$out")" && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
cat "$out.sha256"
echo "$out"
