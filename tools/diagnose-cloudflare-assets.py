#!/usr/bin/env python3
import json
import time
import urllib.error
import urllib.request

BASE = "https://kusabue-3d.pages.dev/"
UA = "Kusabue-Cloudflare-Asset-Diagnostic/1.0"

def fetch(path, expected=None):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA, "Cache-Control":"no-cache"})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            data = response.read()
            elapsed = time.monotonic() - start
            ctype = response.headers.get("Content-Type", "")
            print(f"OK {response.status} {len(data):,} bytes {elapsed:.2f}s {ctype} {path}", flush=True)
            if expected is not None and len(data) != expected:
                print(f"SIZE_MISMATCH expected={expected:,} actual={len(data):,} {path}", flush=True)
            return data
    except Exception as exc:
        elapsed = time.monotonic() - start
        print(f"FAIL {elapsed:.2f}s {path}: {type(exc).__name__}: {exc}", flush=True)
        return None

def main():
    critical = [
        "index.html",
        "assets/index-GTq6tbz0.js",
        "assets/main-BNL4QGKe.js",
        "assets/load-DMmFriFw.js",
        "assets/worker-c6U-0geP.js",
        "town/town-4.json",
    ]
    for p in critical:
        if fetch(p) is None:
            raise SystemExit(2)

    raw = fetch("town/town-4.json")
    if raw is None:
        raise SystemExit(2)
    manifest = json.loads(raw)
    files = manifest["files"]
    required = ["geo.bin", "world.bin", "probes.bin", "ground.webp", "signs.webp"]
    required += [f"half-{family}-{period}-{i}.webp"
                 for family, count in (("sun", manifest["sets"]["half"]["fine"]["layers"]),
                                       ("ind", manifest["sets"]["half"]["coarse"]["layers"]),
                                       ("avg", manifest["sets"]["half"]["coarse"]["layers"]))
                 for period in ("morning",) for i in range(count)]
    # Check the selected low/half environment set plus the town base payload.
    total = 0
    failed = 0
    for logical in required:
        info = files.get(logical)
        if not info:
            print(f"MANIFEST_MISSING {logical}", flush=True)
            failed += 1
            continue
        data = fetch("town/" + info["f"], info["n"])
        total += len(data) if data else 0
        failed += data is None
    # Also check the shared game runtime files, stylesheet and HTML.
    print(f"SUMMARY required={len(required)} failures={failed} downloaded={total:,} bytes", flush=True)
    if failed:
        raise SystemExit(3)

if __name__ == "__main__":
    main()
