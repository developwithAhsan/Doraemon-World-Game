#!/usr/bin/env python3
"""Mirror and verify the Kusabue static bundle, then apply the small local UI patches."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "sync-manifest.json"
BASE_URL = "https://sudofish.com/demos/kusabue/"
USER_AGENT = "Mozilla/5.0 (compatible; KusabueSiteMirror/1.0; +https://github.com/developwithAhsan/Doraemon-World-Game)"

# The supplied export contains the complete half-resolution texture atlas.
LOAD_PATCH_FROM = b"c=n===`low`||n===`medium`||j()<4096?`half`:`full`"
LOAD_PATCH_TO = b"c=`half`"
LOAD_FILE = "assets/load-DMmFriFw.js"
INDEX_FILE = "index.html"
ENTRY_FILE = "assets/index-GTq6tbz0.js"


def apply_android_ui(path: str, data: bytes) -> bytes:
    if path == INDEX_FILE:
        text = data.decode("utf-8")

        def remove_between(source: str, start_marker: str, end_marker: str) -> str:
            start = source.find(start_marker)
            end = source.find(end_marker, start)
            if start < 0 or end < 0 or end <= start:
                raise RuntimeError(f"Could not find expected HTML section: {start_marker}")
            return source[:start] + source[end:]

        text = remove_between(text, "<!-- the welcome popup", "<!-- then, on iPhones")
        text = remove_between(text, "<!-- then, on iPhones", "<!-- start screen -->")
        text, count = re.subn(r'\s*<a class="dhoom"[\s\S]*?</a>\s*', "\n", text, count=1)
        if count != 1:
            raise RuntimeError("Expected exactly one cricket promotion in the pause menu")

        old_help = "<div><dt>Left thumb</dt><dd>Walk. Push far to run</dd></div><div><dt>Right thumb</dt><dd>Drag to look</dd></div>"
        new_help = "<div><dt>Left thumb</dt><dd>Virtual joystick · push farther to run</dd></div><div><dt>Right thumb</dt><dd>Drag anywhere on the right side to look</dd></div>"
        if old_help not in text:
            raise RuntimeError("Touch control help text did not match the expected source")
        text = text.replace(old_help, new_help, 1)

        old_css = '<link rel="stylesheet" crossorigin href="./assets/index-CzzkaH8n.css">'
        new_css = old_css + '\n  <link rel="stylesheet" crossorigin href="./assets/android-touch-ui.css">'
        if old_css not in text:
            raise RuntimeError("Base stylesheet link not found")
        text = text.replace(old_css, new_css, 1)

        if re.search(r"dhoom|cricket", text, flags=re.IGNORECASE):
            raise RuntimeError("Cricket promotion markup remains after cleanup")
        return text.encode("utf-8")

    if path == ENTRY_FILE:
        marker = b"})();var r="
        loader = b"var O=`modulepreload`"
        prefix_end = data.find(marker)
        loader_start = data.find(loader)
        if prefix_end < 0 or loader_start <= prefix_end:
            raise RuntimeError("Could not isolate the original promotion bootstrap")
        upright_flag = (
            b"var r=/iPhone/.test(navigator.userAgent)&&/Instagram/.test(navigator.userAgent)"
            b"||new URLSearchParams(location.search).has(`upright`);"
            b"document.body.classList.toggle(`stays`,r);\n"
        )
        patched = data[:prefix_end + len(b"})();")] + b"\n" + upright_flag + data[loader_start:]
        if re.search(rb"dhoom|welcome|needs", patched, flags=re.IGNORECASE):
            raise RuntimeError("Promotion/bootstrap references remain in the entry module")
        return patched

    return data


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
    if len(manifest) != 111:
        raise RuntimeError(f"Expected 111 website files in manifest, found {len(manifest)}")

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

        data = apply_android_ui(relative.as_posix(), data)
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
        print(f"Verified {verified:03d}/111  {relative}  ({len(data)} bytes)")

    print(f"SUCCESS: verified and wrote all {verified} website files ({total_bytes:,} bytes).")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"SYNC FAILED: {error}", file=sys.stderr)
        raise SystemExit(1)
