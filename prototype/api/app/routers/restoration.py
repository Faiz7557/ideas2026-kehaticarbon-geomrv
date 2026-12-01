"""/v1/restoration: Restoration MRV with mandatory/voluntary accounts (TRD §6.6, App Flow §4.4)."""

import json
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import Response

from app import db, params, storage
from app.deps import User, current_user, require_role
from app.engines.restoration import SiteState, assess, offset_ready_t
from app.errors import ApiError
from app.routers.wells import site_states

router = APIRouter(prefix="/v1", tags=["restoration"])


@router.get("/restoration/sites")
def sites(aoi: str | None = None, _: User = Depends(current_user)) -> dict:
    rows = [s for s in site_states() if not aoi or s["aoi_id"] == aoi]
    for s in rows:
        s["events"] = db.fetch_all(
            "SELECT id::text AS id, observed_on, method::text AS method, density_per_ha::float8 AS density_per_ha, survival_pct::float8 AS survival_pct, "
            "passed, evidence_path, note FROM app.monitoring_event WHERE site_id = %s ORDER BY observed_on DESC", (s["id"],))
        for e in s["events"]:
            e["evidence_url"] = storage.signed_url(e.pop("evidence_path")) if e.get("evidence_path") else None
    ready = offset_ready_t([SiteState(s["account"], s["status"], s["removal_p05_t"], s["removal_p50_t"]) for s in rows])
    return {"sites": rows, "offset_ready_t": ready,
            "provenance": {"removal": "estimasi", "band": "asumsi", "sites": "demo"},
            "thresholds": {"density_min": params.value("restorasi_kerapatan_min"), "density_max": params.value("restorasi_kerapatan_max"),
                           "survival_min": params.value("restorasi_tumbuh_min_pct")}}


@router.post("/restoration/sites/{sid}/events")
async def add_event(sid: UUID, observed_on: date = Form(...), method: str = Form(...), density_per_ha: float = Form(..., ge=0),
                    survival_pct: float = Form(..., ge=0, le=100), note: str | None = Form(None), file: UploadFile | None = File(None),
                    user: User = require_role("hsse", "admin")) -> dict:
    if method not in ("drone", "plot"):
        raise ApiError(400, "invalid_method", "Metode harus drone atau plot.", "Method must be drone or plot.")
    data, ctype = None, None
    if file is not None and file.filename:
        ctype = file.content_type or ""
        if ctype not in storage.ALLOWED:
            raise ApiError(400, "invalid_file", "Bukti harus CSV, JPG, atau PNG.", "Evidence must be CSV, JPG or PNG.")
        data = await file.read(storage.MAX_BYTES + 1)
        if len(data) > storage.MAX_BYTES:
            raise ApiError(400, "file_too_large", "Ukuran bukti maksimal 10 MB.", "Evidence must be 10 MB or smaller.")
    site = db.fetch_one("SELECT status::text AS status FROM app.restoration_site WHERE id = %s", (str(sid),))
    if site is None:
        raise ApiError(404, "not_found", "Situs tidak ditemukan.", "Site not found.")
    passed = assess(density_per_ha, survival_pct, params.value("restorasi_kerapatan_min"), params.value("restorasi_kerapatan_max"),
                    params.value("restorasi_tumbuh_min_pct"))
    path = storage.put_evidence(data, ctype) if data is not None else None
    new_status = site["status"] if site["status"] == "verified" else ("passed" if passed else "failed")
    with db.pool().connection() as conn, conn.transaction():
        eid = conn.execute(
            "INSERT INTO app.monitoring_event (site_id, observed_on, method, density_per_ha, survival_pct, passed, evidence_path, note, created_by) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id",
            (str(sid), observed_on, method, density_per_ha, survival_pct, passed, path, note, user.id)).fetchone()["id"]
        conn.execute("UPDATE app.restoration_site SET status = %s WHERE id = %s", (new_status, str(sid)))
        conn.execute("INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, 'restoration_site', %s, 'uploaded', %s)",
                     (user.id, str(sid), json.dumps({"event_id": str(eid), "passed": passed})))
    return {"event_id": str(eid), "passed": passed, "status": new_status, "evidence_url": storage.signed_url(path) if path else None}


@router.post("/restoration/sites/{sid}/verify")
def verify(sid: UUID, user: User = require_role("verifikator", "admin")) -> dict:
    with db.pool().connection() as conn, conn.transaction():
        s = conn.execute("SELECT account::text AS account, status::text AS status FROM app.restoration_site WHERE id = %s FOR UPDATE", (str(sid),)).fetchone()
        if s is None:
            raise ApiError(404, "not_found", "Situs tidak ditemukan.", "Site not found.")
        if s["account"] == "wajib":
            raise ApiError(409, "mandatory_not_offset", "Restorasi wajib tidak pernah menjadi offset.", "Mandatory restoration is never an offset.")
        if s["status"] != "passed":
            raise ApiError(409, "not_passed", "Hanya situs berstatus lolos yang bisa diverifikasi.", "Only passed sites can be verified.")
        conn.execute("UPDATE app.restoration_site SET status = 'verified', verified_by = %s, verified_at = now() WHERE id = %s", (user.id, str(sid)))
        conn.execute("INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, 'restoration_site', %s, 'transition', %s)",
                     (user.id, str(sid), json.dumps({"from": "passed", "to": "verified"})))
    return {"status": "verified"}


@router.get("/evidence/{path:path}")
def evidence(path: str, exp: int, sig: str) -> Response:
    hit = storage.read_local(path, exp, sig)
    if hit is None:
        raise ApiError(403, "forbidden", "Tautan bukti tidak sah atau kedaluwarsa.", "Evidence link is invalid or expired.")
    return Response(content=hit[0], media_type=hit[1])
