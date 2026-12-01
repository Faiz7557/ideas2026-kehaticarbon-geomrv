"""/v1 reference data: aoi, layers, params, zones, targets (TRD §7)."""

import json
import uuid

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app import db, params
from app.deps import User, current_user, require_role
from app.errors import ApiError

router = APIRouter(prefix="/v1", tags=["data"])

OUTSIDE = ("target_outside_aoi", "Titik target berada di luar area uji (AOI).", "The target is outside the test area (AOI).")


def _aoi_or_404(aoi_id: str) -> dict:
    row = db.fetch_one("SELECT id FROM ref.aoi WHERE id = %s", (aoi_id,))
    if row is None:
        raise ApiError(404, "not_found", "AOI tidak ditemukan.", "AOI not found.")
    return row


@router.get("/aoi")
def list_aoi(_: User = Depends(current_user)) -> dict:
    rows = db.fetch_all(
        "SELECT id, name, scenario, note, provenance::text AS provenance, "
        "ST_AsGeoJSON(geom)::json AS geom, ARRAY[ST_XMin(geom), ST_YMin(geom), ST_XMax(geom), ST_YMax(geom)] AS bbox "
        "FROM ref.aoi ORDER BY id"
    )
    return {"aoi": rows}


@router.get("/layers")
def layers(aoi: str, _: User = Depends(current_user)) -> dict:
    _aoi_or_404(aoi)
    rows = db.fetch_all(
        "SELECT id, kind::text AS kind, version, format, url, res_m::float8 AS res_m, units, bands, legend, source_ids, "
        "provenance::text AS provenance FROM ref.raster_layer WHERE aoi_id = %s AND is_active ORDER BY kind",
        (aoi,),
    )
    for r in rows:
        if r["format"] == "pmtiles":
            r["url"] = "pmtiles://" + r["url"]
    return {"aoi": aoi, "layers": rows}


@router.get("/params")
def get_params(_: User = Depends(current_user)) -> dict:
    return params.load()


@router.get("/zones")
def zones(aoi: str, kind: str = Query("kawasan_hutan,lsd,permukiman,air,bank_kehati"), _: User = Depends(current_user)) -> dict:
    kinds = [k for k in kind.split(",") if k]
    row = db.fetch_one(
        "SELECT json_build_object('type', 'FeatureCollection', 'features', COALESCE(json_agg(json_build_object("
        "'type', 'Feature', 'id', z.id, 'geometry', ST_AsGeoJSON(z.geom, 6)::json, "
        "'properties', json_build_object('kind', z.kind, 'name', z.name, 'provenance', z.provenance))), '[]'::json)) AS fc "
        "FROM ref.zone z WHERE z.aoi_id = %s AND z.kind::text = ANY(%s)",
        (aoi, kinds),
    )
    return row["fc"]


@router.get("/zones/at")
def zones_at(aoi: str, lon: float, lat: float, _: User = Depends(current_user)) -> dict:
    rows = db.fetch_all(
        "SELECT kind::text AS kind, name, provenance::text AS provenance FROM ref.zone "
        "WHERE aoi_id = %s AND ST_Intersects(geom, ST_SetSRID(ST_Point(%s, %s), 4326)) ORDER BY kind",
        (aoi, lon, lat),
    )
    return {"zones": rows}


def _target_row(where: str, args: tuple) -> list[dict]:
    return db.fetch_all(
        "SELECT id, aoi_id, name, ST_X(geom) AS lon, ST_Y(geom) AS lat, is_retro, provenance::text AS provenance "
        f"FROM app.well_target WHERE {where} ORDER BY id",
        args,
    )


@router.get("/targets")
def targets(aoi: str | None = None, _: User = Depends(current_user)) -> dict:
    rows = _target_row("aoi_id = %s", (aoi,)) if aoi else _target_row("true", ())
    return {"targets": rows}


class TargetIn(BaseModel):
    aoi: str
    lon: float
    lat: float
    name: str | None = None


@router.post("/targets")
def create_target(body: TargetIn, user: User = require_role("perencana", "admin")) -> dict:
    _aoi_or_404(body.aoi)
    inside = db.fetch_one(
        "SELECT ST_Contains(geom, ST_SetSRID(ST_Point(%s, %s), 4326)) AS ok FROM ref.aoi WHERE id = %s",
        (body.lon, body.lat, body.aoi),
    )
    if not inside["ok"]:
        raise ApiError(422, *OUTSIDE)
    tid = f"U-{uuid.uuid4().hex[:8]}"
    db.execute(
        "INSERT INTO app.well_target (id, aoi_id, name, geom, provenance, created_by) "
        "VALUES (%s, %s, %s, ST_SetSRID(ST_Point(%s, %s), 4326), 'demo', %s)",
        (tid, body.aoi, body.name or f"Target {tid}", body.lon, body.lat, user.id),
    )
    db.execute(
        "INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, 'well_target', %s, 'created', %s)",
        (user.id, tid, json.dumps({"lon": body.lon, "lat": body.lat})),
    )
    return _target_row("id = %s", (tid,))[0]
