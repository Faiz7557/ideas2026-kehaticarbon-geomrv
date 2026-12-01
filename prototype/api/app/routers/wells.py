"""/v1/wells: Well Carbon Ledger (Persamaan 4, TRD §6.3) with mandatory restoration removals (TRD §6.6)."""

import json
from datetime import date
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app import db, params
from app.deps import User, current_user, require_role
from app.engines import ledger
from app.engines.restoration import SiteState, annual_removal, ledger_removal_t
from app.errors import ApiError

router = APIRouter(prefix="/v1/wells", tags=["ledger"])

WELL_COLS = ("w.id::text AS id, w.aoi_id, w.name, w.status::text AS status, w.area_by_class, w.solar_l_hari::float8 AS solar_l_hari, "
             "w.durasi_bor_hari::float8 AS durasi_bor_hari, w.ef_solar_t_l::float8 AS ef_solar_t_l, w.restorasi_rasio::float8 AS restorasi_rasio, "
             "w.restorasi_laju, w.spud_date, w.provenance::text AS provenance, ST_AsGeoJSON(w.pad_geom, 7)::json AS pad, "
             "ST_AsGeoJSON(w.road_geom, 7)::json AS road")


def rate(laju: str) -> float:
    return params.value("laju_tanam_t_ha_th" if laju == "tanam" else "laju_alami_t_ha_th")


def site_states(well_id: str | None = None, today: date | None = None) -> list[dict]:
    """Restoration sites with cumulative P5/P50 removal since planting (survival from the latest event)."""
    today = today or date.today()
    where = "s.well_id = %s" if well_id else "true"
    rows = db.fetch_all(
        "SELECT s.id::text AS id, s.aoi_id, s.well_id::text AS well_id, s.name, s.account::text AS account, s.status::text AS status, "
        "s.area_ha::float8 AS area_ha, s.planted_on, s.laju, s.verified_at, ST_AsGeoJSON(s.geom, 7)::json AS geom, "
        "(SELECT survival_pct::float8 FROM app.monitoring_event e WHERE e.site_id = s.id ORDER BY observed_on DESC LIMIT 1) AS survival_pct, "
        "(SELECT density_per_ha::float8 FROM app.monitoring_event e WHERE e.site_id = s.id ORDER BY observed_on DESC LIMIT 1) AS density_per_ha "
        f"FROM app.restoration_site s WHERE {where} ORDER BY s.name",
        (well_id,) if well_id else (),
    )
    for r in rows:
        years = max((today - r["planted_on"]).days / 365.25, 0) if r["planted_on"] else 0
        rem = annual_removal(r["area_ha"], rate(r["laju"]), r["survival_pct"] or 0)
        r.update(years=round(years, 2), removal_p05_t=rem.p05 * years, removal_p50_t=rem.p50 * years, removal_p95_t=rem.p95 * years,
                 annual_p50_t=rem.p50)
    return rows


def ledger_for(w: dict) -> dict:
    sites = site_states(w["id"])
    removals = ledger_removal_t([SiteState(s["account"], s["status"], s["removal_p05_t"], s["removal_p50_t"]) for s in sites])
    tc = params.tc_by_class()
    res = ledger.well_ledger(w["area_by_class"], tc, tc["tanah_terbuka"], w["solar_l_hari"], w["durasi_bor_hari"], w["ef_solar_t_l"],
                             w["restorasi_rasio"], rate(w["restorasi_laju"]), removals,
                             rates={"alami": rate("alami"), "tanam": rate("tanam")})
    chosen = ledger.payback_years(res.land_t + res.diesel_t, sum(w["area_by_class"].values()), w["restorasi_rasio"], rate(w["restorasi_laju"]))
    return {"land_t": res.land_t, "diesel_t": res.diesel_t, "removals_t": removals, "total_t": res.total_t, "payback": res.payback,
            "payback_yr": chosen, "curve": [{"year": y, "debt_t": d, "removal_t": r} for y, d, r in res.curve], "sites": sites,
            "provenance": {"land_t": "estimasi", "diesel_t": "asumsi", "removals_t": "estimasi", "payback": "asumsi"}}


@router.get("")
def list_wells(_: User = Depends(current_user)) -> dict:
    out = []
    for w in db.fetch_all(f"SELECT {WELL_COLS} FROM app.well w ORDER BY w.created_at"):
        lg = ledger_for(w)
        out.append({k: w[k] for k in ("id", "aoi_id", "name", "status", "provenance", "spud_date")} | {
            k: lg[k] for k in ("land_t", "diesel_t", "removals_t", "total_t", "payback_yr")})
    return {"wells": out}


@router.get("/{well_id}")
def get_well(well_id: UUID, _: User = Depends(current_user)) -> dict:
    w = db.fetch_one(f"SELECT {WELL_COLS} FROM app.well w WHERE w.id = %s", (str(well_id),))
    if w is None:
        raise ApiError(404, "not_found", "Sumur tidak ditemukan.", "Well not found.")
    return {**w, "ledger": ledger_for(w)}


class WellPatch(BaseModel):
    status: Literal["planned", "drilling", "completed", "restored"] | None = None
    solar_l_hari: float | None = Field(None, gt=0)
    durasi_bor_hari: float | None = Field(None, gt=0)
    spud_date: date | None = None
    restorasi_rasio: float | None = Field(None, gt=0)
    restorasi_laju: Literal["alami", "tanam"] | None = None


@router.patch("/{well_id}")
def patch_well(well_id: UUID, body: WellPatch, user: User = require_role("perencana", "manajer", "admin")) -> dict:
    changes = body.model_dump(exclude_none=True)
    if not changes:
        return get_well(well_id, user)
    with db.pool().connection() as conn, conn.transaction():
        cur = conn.execute("SELECT status::text AS status FROM app.well WHERE id = %s FOR UPDATE", (str(well_id),)).fetchone()
        if cur is None:
            raise ApiError(404, "not_found", "Sumur tidak ditemukan.", "Well not found.")
        sets = ", ".join(f"{k} = %s" for k in changes)
        conn.execute(f"UPDATE app.well SET {sets} WHERE id = %s", (*changes.values(), str(well_id)))
        # Entering 'drilling' creates the demo permit polygon (TRD §5.4) so Footprint Watch has a boundary.
        if changes.get("status") == "drilling" and cur["status"] != "drilling":
            conn.execute(
                "INSERT INTO app.permit (well_id, kind, number, geom, valid_from, valid_to) SELECT w.id, "
                "CASE WHEN EXISTS (SELECT 1 FROM ref.zone z WHERE z.aoi_id = w.aoi_id AND z.kind = 'kawasan_hutan' AND ST_Intersects(z.geom, w.pad_geom)) "
                "THEN 'ppkh'::permit_kind ELSE 'kkpr'::permit_kind END, 'DEMO-' || w.name, "
                "ST_Multi(ST_Buffer(ST_Union(w.pad_geom, COALESCE(ST_Buffer(w.road_geom::geography, 5)::geometry, w.pad_geom))::geography, 10)::geometry), "
                "current_date, current_date + interval '10 years' FROM app.well w WHERE w.id = %s AND NOT EXISTS (SELECT 1 FROM app.permit p WHERE p.well_id = w.id)",
                (str(well_id),),
            )
        conn.execute("INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, 'well', %s, 'updated', %s)",
                     (user.id, str(well_id), json.dumps(changes, default=str)))
    return get_well(well_id, user)
