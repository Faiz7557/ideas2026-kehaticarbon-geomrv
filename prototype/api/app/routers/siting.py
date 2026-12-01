"""/v1/siting/runs: validate and store client siting results (TRD §6.2.1, §7)."""

import json
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app import db, params
from app.deps import User, current_user, require_role
from app.errors import ApiError
from app.geo import from_geojson, geojson, line, polygon
from app.siting_check import validate

router = APIRouter(prefix="/v1/siting", tags=["siting"])

PROVENANCE = {"areas": "estimasi", "cost": "asumsi", "zones_lsd": "demo"}


class RunIn(BaseModel):
    target_id: str
    params: dict
    result: dict


def _delta(k: dict, o: dict) -> dict:
    return {
        "co2_t": k["well_debt_t"] - o["well_debt_t"],
        "debt_pct": (k["well_debt_t"] - o["well_debt_t"]) / k["well_debt_t"] if k["well_debt_t"] else 0.0,
        "cost_rp": k["cost_rp"] - o["cost_rp"],
        "area_forest_ha": k["area_forest_ha"] - o["area_forest_ha"],
        "area_lsd_ha": k["area_lsd_ha"] - o["area_lsd_ha"],
    }


def _shape(run: dict, options: list[dict]) -> dict:
    k = options[0] if options else None
    for o in options:
        o["delta_vs_conventional"] = _delta(k, o)
    return {**run, "options": options, "provenance": PROVENANCE}


def load_run(run_id: UUID | str) -> dict | None:
    run = db.fetch_one(
        "SELECT r.id::text AS run_id, r.target_id, t.aoi_id, ST_X(t.geom) AS target_lon, ST_Y(t.geom) AS target_lat, r.params, "
        "r.status, r.already_optimal, r.rejected_counts, r.carbon_source, r.computed_by, r.engine_version, r.compute_ms, "
        "r.created_at FROM app.siting_run r JOIN app.well_target t ON t.id = r.target_id WHERE r.id = %s",
        (str(run_id),),
    )
    if run is None:
        return None
    opts = db.fetch_all(
        "SELECT rank, label, ST_AsGeoJSON(pad_geom, 7) AS pad, ST_AsGeoJSON(road_geom, 7) AS road, "
        "area_total_ha::float8 AS area_total_ha, area_forest_ha::float8 AS area_forest_ha, area_lsd_ha::float8 AS area_lsd_ha, "
        "area_by_class, co2_loss_t::float8 AS co2_loss_t, well_debt_t::float8 AS well_debt_t, cost_rp::float8 AS cost_rp, "
        "cost_components, road_length_m::float8 AS road_length_m, dist_to_target_m::float8 AS dist_to_target_m "
        "FROM app.siting_option WHERE run_id = %s ORDER BY rank",
        (str(run_id),),
    )
    for o in opts:
        o["pad"], o["road"] = json.loads(o["pad"]), json.loads(o["road"]) if o["road"] else None
    run["diesel_t"] = params.diesel_t()
    return _shape(run, opts)


@router.post("/runs")
def create_run(body: RunIn, user: User = require_role("perencana", "lahan", "manajer", "admin")) -> dict:
    t = db.fetch_one(
        "SELECT t.id, t.aoi_id, ST_X(t.geom) AS lon, ST_Y(t.geom) AS lat, ST_AsGeoJSON(a.geom) AS aoi_geom, "
        "ST_Contains(a.geom, t.geom) AS inside FROM app.well_target t JOIN ref.aoi a ON a.id = t.aoi_id WHERE t.id = %s",
        (body.target_id,),
    )
    if t is None:
        raise ApiError(404, "not_found", "Target tidak ditemukan.", "Target not found.")
    if not t["inside"]:
        raise ApiError(422, "target_outside_aoi", "Titik target berada di luar area uji (AOI).",
                       "The target is outside the test area (AOI).")
    res = body.result
    zones = db.fetch_all(
        "SELECT ST_AsGeoJSON(geom) AS g FROM ref.zone WHERE aoi_id = %s AND kind IN ('permukiman', 'air') "
        "AND ST_DWithin(geom::geography, ST_SetSRID(ST_Point(%s, %s), 4326)::geography, %s)",
        (t["aoi_id"], t["lon"], t["lat"], float(body.params.get("reach_m", 1500)) + 500),
    )
    diesel = params.diesel_t()
    failed = validate(res, (t["lon"], t["lat"]), from_geojson(t["aoi_geom"]), [from_geojson(z["g"]) for z in zones],
                      diesel, body.params)
    if failed:
        err = ApiError(422, "siting_result_invalid", "Hasil siting tidak lolos pemeriksaan: " + ", ".join(failed),
                       "Siting result failed checks: " + ", ".join(failed))
        err.extra = {"failed": failed}
        raise err

    run_params = {**body.params, "diesel_t": diesel}
    with db.pool().connection() as conn, conn.transaction():
        run_id = conn.execute(
            "INSERT INTO app.siting_run (target_id, params, status, already_optimal, rejected_counts, carbon_source, "
            "computed_by, engine_version, compute_ms, created_by) VALUES (%s, %s, %s, %s, %s, 'frl_class', 'client', %s, %s, %s) "
            "RETURNING id",
            (body.target_id, json.dumps(run_params), res["status"], bool(res.get("already_optimal")),
             json.dumps(res.get("rejected_counts", {})), res["engine_version"], int(res.get("compute_ms", 0)), user.id),
        ).fetchone()["id"]
        for o in res.get("options", []):
            road = line(o.get("road_xy"))
            conn.execute(
                "INSERT INTO app.siting_option (run_id, rank, pad_geom, road_geom, area_total_ha, area_forest_ha, area_lsd_ha, "
                "label, area_by_class, co2_loss_t, well_debt_t, cost_rp, cost_components, road_length_m, dist_to_target_m) "
                "VALUES (%s, %s, ST_GeomFromText(%s, 4326), ST_GeomFromText(%s, 4326), %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (run_id, o["rank"], polygon(o["pad_xy"]).wkt, road.wkt if road else None, o["area_total_ha"],
                 o["area_forest_ha"], o["area_lsd_ha"], o["label"], json.dumps(o["area_by_class"]), o["co2_loss_t"],
                 o["well_debt_t"], o["cost_rp"], json.dumps(o["cost_components"]), o["road_length_m"], o["dist_to_target_m"]),
            )
        conn.execute(
            "INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, 'siting_run', %s, 'created', %s)",
            (user.id, str(run_id), json.dumps({"target_id": body.target_id, "status": res["status"]})),
        )
    return load_run(run_id)


@router.get("/runs/{run_id}")
def get_run(run_id: UUID, _: User = Depends(current_user)) -> dict:
    run = load_run(run_id)
    if run is None:
        raise ApiError(404, "not_found", "Run siting tidak ditemukan.", "Siting run not found.")
    return run


@router.get("/runs")
def latest_runs(target_id: str, _: User = Depends(current_user)) -> dict:
    rows = db.fetch_all(
        "SELECT id::text AS run_id, created_at FROM app.siting_run WHERE target_id = %s ORDER BY created_at DESC LIMIT 10",
        (target_id,),
    )
    return {"runs": rows}


__all__ = ["geojson", "router", "load_run"]
