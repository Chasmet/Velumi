#!/usr/bin/env python3
"""Share byte-identical embedded images across GLB imports in a fresh APK staging copy.

Usage: python3 buildfiles/share-textures.py --stage "$tmp/scene"
Run before Godot --import. Original repository assets must never be edited in place.
"""
import argparse
import hashlib
import json
import struct
from collections import Counter
from pathlib import Path

TYPES = {"image/jpeg": ".jpg", "image/png": ".png"}
# Match the existing lossless import, including mipmaps, and prevent 3D usage from
# changing the compression mode in the editor when textures become external.
SETTINGS = """[remap]
importer="texture"
type="CompressedTexture2D"

[params]
compress/mode=0
mipmaps/generate=true
detect_3d/compress_to=0
"""


def read_glb(path):
    raw = path.read_bytes()
    magic, version, size, length, kind = struct.unpack_from("<4sIII4s", raw)
    if (magic, version, size, kind) != (b"glTF", 2, len(raw), b"JSON"):
        raise ValueError(f"Invalid GLB header: {path.name}")
    doc = json.loads(raw[20:20+length])
    chunks = raw[20+length:]
    return doc, chunks


def embedded(doc, chunks):
    for image in doc.get("images", []):
        if "bufferView" not in image or image.get("mimeType") not in TYPES:
            continue
        view = doc["bufferViews"][image["bufferView"]]
        if view.get("buffer", 0) != 0 or "uri" in doc["buffers"][0]:
            continue
        size, kind = struct.unpack_from("<I4s", chunks)
        offset = view.get("byteOffset", 0)
        end = offset + view["byteLength"]
        if kind != b"BIN\0" or not 0 <= offset < end <= size <= len(chunks) - 8:
            raise ValueError("Invalid embedded image range")
        data = chunks[8+offset:8+end]
        name = hashlib.sha256(data).hexdigest() + TYPES[image["mimeType"]]
        yield image, name, data


def write_glb(path, doc, chunks):
    # Repack only the JSON. Keeping BIN intact preserves all indices, offsets,
    # animation tracks, meshes and potential references from glTF extensions.
    payload = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    payload += b" " * (-len(payload) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 20+len(payload)+len(chunks), len(payload), b"JSON")
    # Replace instead of mutating any inode hard-linked into the stage.
    temp = path.with_suffix(".glb.tmp")
    temp.write_bytes(header+payload+chunks)
    temp.replace(path)


def share(stage):
    assets = stage / "assets"
    if not (stage / "project.godot").is_file() or not assets.is_dir():
        raise ValueError("Expected a complete staged Godot game")
    if (stage / ".godot").exists() or (stage / ".git").exists() or (stage.parent / ".git").exists():
        raise ValueError("Use a fresh export copy outside the checkout root, without .godot")
    paths = sorted(assets.glob("*.glb"))
    if not paths or assets.is_symlink() or any(p.is_symlink() for p in paths):
        raise ValueError("Missing or linked stage assets")
    counts = Counter()
    for path in paths:
        counts.update(name for image, name, data in embedded(*read_glb(path)))
    duplicates = {name for name, count in counts.items() if count > 1}
    if not duplicates:
        print("No duplicated embedded GLB images")
        return
    shared = assets / "shared_glb"
    shared.mkdir()
    rewritten = 0
    removed = 0
    for path in paths:
        doc, chunks = read_glb(path)
        changed = False
        for image, name, data in embedded(doc, chunks):
            if name not in duplicates:
                continue
            target = shared / name
            if not target.exists():
                target.write_bytes(data)
                Path(str(target)+".import").write_text(SETTINGS)
            if target.read_bytes() != data:
                raise ValueError(f"Image content mismatch: {path.name}")
            # A local project copy may carry Godot's previous automatic extractions.
            # Remove only recognized generated copies with identical source bytes.
            filename = path.stem + "_" + image.get("name", "") + target.suffix
            if Path(filename).name == filename:
                old = assets / filename
                meta = assets / (filename+".import")
                if old.is_file() and meta.is_file() and 'generator_parameters=' in meta.read_text() and old.read_bytes() == data:
                    old.unlink()
                    meta.unlink()
                    removed += 1
            del image["bufferView"]
            image["uri"] = target.relative_to(assets).as_posix()
            changed = True
        if changed:
            write_glb(path, doc, chunks)
            rewritten += 1
    print(f"Shared GLB textures: {sum(counts.values())} references, {len(counts)} distinct images, "
          f"{len(duplicates)} shared files, {rewritten}/{len(paths)} staged models updated, "
          f"{removed} previous generated extractions pruned.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, type=Path, help="Fresh throwaway copy of the game directory")
    share(parser.parse_args().stage.resolve())
