#!/usr/bin/env python3
"""Validate the four user-supplied character bundles and extract exact approved assets."""
from __future__ import annotations

import hashlib
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
PARTS = [ROOT / f"character-assets-part-{i}.zip" for i in range(1, 5)]

EXPECTED = {
    "assets/character/fbx/jumping.fbx": ("01da6a8c88bc2ee53a0775ece22acce71749d4e1e0cd64a4040fe787b5c175ac", 10231552),
    "assets/character/fbx/punching.fbx": ("2eebac49bdab18fd108994787f3e386b2b3245528ffb6ab85428497ef903d2f2", 10139216),
    "assets/character/fbx/running-to-stop.fbx": ("32d2085a332ac6e85315018d4d1eb39c3f2d6ba7296f40e85c54935373e8a759", 10223488),
    "assets/character/fbx/running-to-turn.fbx": ("9544f55acd1b5e9257d9d223cd1a7d67662a26c48e9417a543f535826db87fc4", 10269184),
    "assets/character/fbx/running.fbx": ("0ad6c68cce66eb0c80201cfde026afff3384a9684abee6163769aaf8ef52a049", 10108432),
    "assets/character/fbx/start-walking.fbx": ("4dca1fb498b94baa7e448a54d3351c71d7db3ea463801438f115c80823fbbc31", 10337584),
    "assets/character/fbx/walking.fbx": ("8adb57ac029715fb9d2b9367ee907809db0d58a605b6386fd69174897b372086", 10140400),
    "assets/character/textures/texture_pbr_20260108.jpeg": ("4667f20230b79eddc06df666957c39d2ec3e7aebc7e4b507ae1434dc24ef5261", 3498579),
    "assets/character/textures/texture_pbr_20260108_metallic.jpeg": ("92e580dc68a1fe3f4eadbf461a88f24ec036c89eec7fd4ec164e4ef33fa12f88", 540544),
    "assets/character/textures/texture_pbr_20260108_normal.jpeg": ("b82ebed29f67c429a4f6cdb8785e133e061df8996478ef7c3a64fded993fc282", 724555),
    "assets/character/textures/texture_pbr_20260108_roughness.jpeg": ("35a7621c1dc16ca07ce32c9e7b0ef6564a069719e42c24379dc1b21ec312d194", 1293263),
}

def fail(message: str) -> None:
    raise RuntimeError(message)

def main() -> None:
    missing = [str(p.name) for p in PARTS if not p.is_file()]
    if missing:
        fail("Upload all four character-assets-part-*.zip files in one GitHub commit. Missing: " + ", ".join(missing))

    extracted: dict[str, bytes] = {}
    for part in PARTS:
        with zipfile.ZipFile(part) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                name = pathlib.PurePosixPath(info.filename).as_posix()
                if name not in EXPECTED:
                    fail(f"Unexpected file in {part.name}: {name}")
                if name in extracted:
                    fail(f"Duplicate asset across upload bundles: {name}")
                data = archive.read(info)
                expected_hash, expected_size = EXPECTED[name]
                actual_hash = hashlib.sha256(data).hexdigest()
                if len(data) != expected_size or actual_hash != expected_hash:
                    fail(f"Asset validation failed for {name}: size={len(data)}, sha256={actual_hash}")
                extracted[name] = data
                print(f"Verified {name} ({len(data):,} bytes)")

    if set(extracted) != set(EXPECTED):
        missing_assets = sorted(set(EXPECTED) - set(extracted))
        fail("Character bundle is incomplete. Missing: " + ", ".join(missing_assets))

    for name, data in extracted.items():
        target = ROOT.joinpath(*pathlib.PurePosixPath(name).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    for part in PARTS:
        part.unlink()

    print(f"SUCCESS: extracted and verified all {len(extracted)} character assets.")

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"CHARACTER IMPORT FAILED: {error}", file=sys.stderr)
        raise SystemExit(1)
