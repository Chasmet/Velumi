"""Add the project's DEX to the unsigned Godot export, before zipalign and signing."""
from pathlib import Path
import sys
import re
import zipfile

src, dex, dst = map(Path, sys.argv[1:])
assert dex.read_bytes()[:4] == b'dex\n'
with zipfile.ZipFile(src) as original, zipfile.ZipFile(dst, 'w') as package:
    indices=[int(m[1] or '1') for f in original.namelist() if (m:=re.fullmatch(r'classes(\d*)\.dex',f))]
    next_dex=f'classes{max(indices,default=1)+1}.dex'
    for info in original.infolist():
        data = original.read(info)
        if info.filename == 'AndroidManifest.xml':
            # 4.8 changes both provider authorities to .fileprovider. In its
            # binary XML string pool the first belongs to AndroidX Startup.
            # Keep its length unchanged. aapt validates both owners afterwards.
            name = 'com.sync30.velumi.preview.fileprovider'.encode('utf-16le')
            distinct = 'com.sync30.velumi.preview.startup.init'.encode('utf-16le')
            assert len(name) == len(distinct)
            if data.count(name) == 2:
                data = data.replace(name, distinct, 1)
        if info.filename.startswith('META-INF/') and info.filename.upper().endswith(('.RSA','.DSA','.SF','.EC','.MF')):
            continue
        info.extra = b''
        package.writestr(info, data)
    package.write(dex, next_dex, compress_type=zipfile.ZIP_DEFLATED)

