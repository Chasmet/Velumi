set -eu
cd "$(dirname "$0")"
for f in "$@"; do
 name="${f%.glb}"
 godot --headless --path ../qa_v2 -s test.gd -- "$PWD/$f" > "$name.qa" 2>&1
 clip=$(python - "$f" <<'PY'
import sys,struct,json
d=open(sys.argv[1],'rb').read();j=json.loads(d[20:20+struct.unpack_from('<I',d,12)[0]]);print(j['animations'][0]['name'])
PY
)
 blender -b --factory-startup --threads 3 --python-exit-code 1 -P render.py -- "$f" --clip "$clip" --width 650 --spp 3 --out "$name-preview" > "$name.render" 2>&1 || { tail -30 "$name.render"; exit 1; }
 echo "$name validated"
done
