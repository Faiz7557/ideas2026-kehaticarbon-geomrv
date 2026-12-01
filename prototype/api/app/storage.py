"""Evidence storage. Supabase Storage (private bucket `evidence`) when configured; otherwise an in-process
store for local dev/tests (Render's disk is ephemeral, so nothing is written to disk). URLs are signed for 1 h.
"""

import hashlib
import hmac
import os
import time
import uuid

import httpx

from app.config import get_settings

ALLOWED = {"text/csv": "csv", "image/jpeg": "jpg", "image/png": "png"}
MAX_BYTES = 10 * 1024 * 1024
_memory: dict[str, tuple[bytes, str]] = {}  # ponytail: dev-only store; production uses the private Supabase bucket


def _supabase() -> tuple[str, str] | None:
    url, key = os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_SERVICE_KEY")
    return (url.rstrip("/"), key) if url and key else None


def _auth(key: str) -> dict:
    """New secret keys (sb_secret_...) use the apikey header; legacy service_role JWTs also go as Bearer."""
    return {"apikey": key} if key.startswith("sb_") else {"Authorization": f"Bearer {key}", "apikey": key}


def put_evidence(data: bytes, content_type: str) -> str:
    path = f"{time.strftime('%Y/%m')}/{uuid.uuid4().hex}.{ALLOWED[content_type]}"
    sb = _supabase()
    if sb:
        r = httpx.post(f"{sb[0]}/storage/v1/object/evidence/{path}", content=data, timeout=30,
                       headers={**_auth(sb[1]), "Content-Type": content_type})
        r.raise_for_status()
    else:
        _memory[path] = (data, content_type)
    return path


def _sig(path: str, exp: int) -> str:
    return hmac.new(get_settings().jwt_secret.encode(), f"{path}:{exp}".encode(), hashlib.sha256).hexdigest()[:32]


def signed_url(path: str, ttl: int = 3600) -> str:
    sb = _supabase()
    if sb:
        r = httpx.post(f"{sb[0]}/storage/v1/object/sign/evidence/{path}", json={"expiresIn": ttl}, timeout=15,
                       headers=_auth(sb[1]))
        r.raise_for_status()
        return f"{sb[0]}/storage/v1{r.json()['signedURL']}"
    exp = int(time.time()) + ttl
    return f"/api/v1/evidence/{path}?exp={exp}&sig={_sig(path, exp)}"


def read_local(path: str, exp: int, sig: str) -> tuple[bytes, str] | None:
    if exp < time.time() or not hmac.compare_digest(sig, _sig(path, exp)):
        return None
    return _memory.get(path)
