set -eu
cd "$(dirname "$0")"
for f in "$@"; do
 name="${f%.glb}"
 godot --headless --path ../qa_static -s test.gd -- "$PWD/$f" > "$name.qa" 2>&1
 blender -b --factory-startup --threads 2 --python-exit-code 1 -P render.py -- "$f" --width 420 --spp 4 --out "$name-preview" > "$name.render" 2>&1 || { tail -30 "$name.render"; exit 1; }
 echo "$name validated"
done
