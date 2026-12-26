#!/usr/bin/env python3
"""Materialize the verified VELUMI Play voice pack for the APK-only build."""
import hashlib, io, pathlib, sys, zipfile
base=pathlib.Path(sys.argv[1])
game=pathlib.Path(sys.argv[2])
voices=game/"play"/"voices"
expected={f"{lang}/c{ch:02d}_s{sec:02d}_l{line:02d}.ogg" for lang in ("fr","en","es") for ch in range(1,11) for sec in range(1,9) for line in range(1,4)}
if base.exists():
    parts=sorted(base.glob("part-*"))
    assert len(parts)==76, f"Missing voice archive parts: {len(parts)}/76"
    archive=b"".join(p.read_bytes() for p in parts)
    assert hashlib.sha256(archive).hexdigest()=="6f38c5fed0b1810dd7a766e6bab42bca728acde383733ec32e0930cf085d806a"
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        names={n.removeprefix("play/voices/") for n in z.namelist() if n.endswith(".ogg")}
        assert names==expected
        for name in sorted(expected):
            target=voices/name
            target.parent.mkdir(parents=True,exist_ok=True)
            data=z.read("play/voices/"+name)
            assert data.startswith(b"OggS")
            target.write_bytes(data)
actual={p.relative_to(voices).as_posix() for p in voices.rglob("*.ogg")}
assert actual==expected,f"Voice pack incomplete: {len(actual)}/720"
print("Voices: 720 original Play Ogg assets verified")
