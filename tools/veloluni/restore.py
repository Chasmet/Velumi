"""Reconstruct the losslessly compressed hero GLB from the repository root."""
import hashlib, json, zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
manifest=json.loads((root/'tools/veloluni/manifest.json').read_text())
folder=root/'assets/heros'
name='VEL_H001_Veloluni_Anime.glb'
with zipfile.ZipFile(folder/'Veloluni-GLB-LZMA.zip') as archive:
    assert archive.testzip() is None
    data=archive.read(name)
assert hashlib.sha256(data).hexdigest()==manifest['output_sha256']
assert len(data)==manifest['output_bytes']
p=folder/name
if not p.exists() or p.read_bytes()!=data:
    p.write_bytes(data)
print('Verified',p,len(data),manifest['output_sha256'])
