#!/usr/bin/env python3
"""Mirror and verify the exact Kusabue static bundle from its permitted public origin."""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "sync-manifest.json"
BASE_URL = "https://sudofish.com/demos/kusabue/"
USER_AGENT = "Mozilla/5.0 (compatible; KusabueSiteMirror/1.0; +https://github.com/developwithAhsan/Doraemon-World-Game)"

# The supplied fixed bundle contains the complete half-resolution atlas, not the full
# atlas set. Apply the same one-string compatibility adjustment to the live export.
LOAD_PATCH_FROM = b"c=n===`low`||n===`medium`||j()<4096?`half`:`full`"
LOAD_PATCH_TO = b"c=`half`"
LOAD_FILE = "assets/load-DMmFriFw.js"


def download(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "*/*",
            "Referer": BASE_URL,
        },
    )
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                if response.status != 200:
                    raise RuntimeError(f"Unexpected HTTP status {response.status} for {url}")
                return response.read()
        except (urllib.error.URLError, TimeoutError, OSError, RuntimeError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Could not download {url}: {last_error}")


def main() -> int:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if len(manifest) != 114:
        raise RuntimeError(f"Expected 114 website files in manifest, found {len(manifest)}")

    verified = 0
    total_bytes = 0
    for item in manifest:
        relative = pathlib.PurePosixPath(item["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise RuntimeError(f"Unsafe path in manifest: {relative}")

        url = BASE_URL + relative.as_posix()
        data = download(url)

        if relative.as_posix() == LOAD_FILE:
            occurrences = data.count(LOAD_PATCH_FROM)
            if occurrences != 1:
                raise RuntimeError(
                    f"Expected exactly one known texture-selection expression in {LOAD_FILE}; "
                    f"found {occurrences}. Refusing to alter an unexpected upstream file."
                )
            data = data.replace(LOAD_PATCH_FROM, LOAD_PATCH_TO, 1)

        actual_sha = hashlib.sha256(data).hexdigest()
        expected_sha = item["sha256"]
        if actual_sha != expected_sha:
            raise RuntimeError(
                f"Checksum mismatch for {relative}: expected {expected_sha}, got {actual_sha}"
            )

        destination = ROOT.joinpath(*relative.parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
        verified += 1
        total_bytes += len(data)
        print(f"Verified {verified:03d}/114  {relative}  ({len(data)} bytes)")

    print(f"SUCCESS: verified and wrote all {verified} website files ({total_bytes:,} bytes).")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"SYNC FAILED: {error}", file=sys.stderr)
        raise SystemExit(1)
