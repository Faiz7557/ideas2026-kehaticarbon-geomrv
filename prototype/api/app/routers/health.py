"""/v1/healthz: DB liveness, used by Render health check and the keepalive workflow."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app import db

router = APIRouter(prefix="/v1", tags=["health"])


@router.get("/healthz")
def healthz():
    try:
        ok = db.fetch_one("SELECT 1 AS ok")["ok"] == 1
    except Exception:  # noqa: BLE001 - any DB failure means unhealthy
        ok = False
    return JSONResponse({"status": "ok" if ok else "degraded", "db": ok}, status_code=200 if ok else 503)
