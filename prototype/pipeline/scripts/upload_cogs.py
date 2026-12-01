"""Upload pipeline/out/cogs/<aoi>/* to the public Supabase bucket `cogs` (upsert). Task 0.6 / 1.3.

Usage (cwd pipeline/): SUPABASE_URL=... SUPABASE_SERVICE_KEY=... uv run python scripts/upload_cogs.py
Prints only file names and sizes; never the key.
"""

import os
import sys
from pathlib import Path

import httpx

OUT = Path(__file__).resolve().parents[1] / "out" / "cogs"
TYPES = {".tif": "image/tiff", ".pmtiles": "application/octet-stream", ".json": "application/json"}


def main() -> int:
    url, key = os.environ.get("SUPABASE_URL", "").rstrip("/"), os.environ.get("SUPABASE_SERVICE_KEY")
    if not url or not key:
        print("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set", file=sys.stderr)
        return 2
    files = sorted(p for p in OUT.rglob("*") if p.is_file() and p.suffix in TYPES)
    # New Supabase secret keys (sb_secret_...) go in the apikey header; legacy service_role JWTs as Bearer.
    auth = {"apikey": key} if key.startswith("sb_") else {"Authorization": f"Bearer {key}", "apikey": key}
    with httpx.Client(timeout=300, headers={**auth, "x-upsert": "true", "cache-control": "max-age=3600"}) as c:
        for p in files:
            rel = p.relative_to(OUT).as_posix()
            size = p.stat().st_size
            # Skip files already present with the same size (public bucket, so a HEAD needs no key).
            head = c.head(f"{url}/storage/v1/object/public/cogs/{rel}")
            if head.status_code == 200 and int(head.headers.get("content-length", -1)) == size:
                print(f"skip {rel}")
                continue
            for attempt in range(4):
                try:
                    r = c.post(f"{url}/storage/v1/object/cogs/{rel}", content=p.read_bytes(), headers={"Content-Type": TYPES[p.suffix]})
                    break
                except httpx.TransportError as e:
                    print(f"retry {attempt + 1} {rel}: {type(e).__name__}", file=sys.stderr)
            else:
                return 1
            print(f"{r.status_code} {rel} {size / 1e6:.1f} MB")
            if r.status_code >= 300:
                print(r.text[:200], file=sys.stderr)
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
