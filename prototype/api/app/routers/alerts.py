"""/v1/alerts: Footprint Watch (TRD §6.5, App Flow §4.3)."""

import json
from datetime import date, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app import db, params
from app.deps import User, current_user, require_role
from app.engines.watch import classify_alert
from app.errors import ApiError
from app.geo import from_geojson, to_utm

router = APIRouter(prefix="/v1", tags=["watch"])

TRANSITIONS = {("new", "triaged"), ("triaged", "confirmed"), ("confirmed", "resolved"), ("new", "false_positive"), ("triaged", "false_positive")}
NOTE_REQUIRED = {"false_positive", "resolved"}
COLS = ("a.id::text AS id, a.aoi_id, a.well_id::text AS well_id, w.name AS well_name, a.source::text AS source, ST_AsGeoJSON(a.geom, 7)::json AS geom, "
        "a.area_ha::float8 AS area_ha, a.area_outside_ha::float8 AS area_outside_ha, a.area_outside_forest_ha::float8 AS area_outside_forest_ha, "
        "a.severity::text AS severity, a.pnbp_exposure_rp::float8 AS pnbp_exposure_rp, a.status::text AS status, a.detected_at, a.triage_due, "
        "a.resolution_note, a.provenance::text AS provenance, (SELECT ST_AsGeoJSON(p.geom, 7)::json FROM app.permit p WHERE p.well_id = a.well_id LIMIT 1) AS permit")


def _classify(conn, alert_wkt: str, well_id: str | None, aoi: str) -> dict:
    permits = conn.execute("SELECT ST_AsGeoJSON(geom) AS g FROM app.permit WHERE well_id = %s", (well_id,)).fetchall() if well_id else []
    forest = conn.execute(
        "SELECT ST_AsGeoJSON(geom) AS g FROM ref.zone WHERE aoi_id = %s AND kind = 'kawasan_hutan' AND ST_DWithin(geom, ST_GeomFromText(%s, 4326), 0.01)",
        (aoi, alert_wkt)).fetchall()
    from shapely import wkt as shp_wkt

    c = classify_alert(to_utm(shp_wkt.loads(alert_wkt)), [to_utm(from_geojson(p["g"])) for p in permits],
                       [to_utm(from_geojson(f["g"])) for f in forest], params.value("tarif_pnbp_rp_ha_th"), params.value("pnbp_pelanggaran_kali"))
    return c.__dict__


def _insert(conn, aoi: str, well_id: str | None, source: str, wkt: str, provenance: str, actor, candidate_id=None) -> str:
    c = _classify(conn, wkt, well_id, aoi)
    due = date.today() + timedelta(days=c["triage_days"]) if c["triage_days"] else None
    aid = str(conn.execute(
        "INSERT INTO app.alert (aoi_id, well_id, source, change_candidate_id, geom, area_ha, area_outside_ha, area_outside_forest_ha, severity, "
        "pnbp_exposure_rp, triage_due, provenance) VALUES (%s, %s, %s, %s, ST_Multi(ST_GeomFromText(%s, 4326)), %s, %s, %s, %s, %s, %s, %s) RETURNING id",
        (aoi, well_id, source, candidate_id, wkt, c["area_ha"], c["area_outside_ha"], c["area_outside_forest_ha"], c["severity"],
         c["pnbp_exposure_rp"], due, provenance)).fetchone()["id"])
    if c["severity"] != "pantau":
        label = {"pelanggaran": ("Triase pelanggaran", "Triage breach"), "perlu_cek": ("Cek pembukaan lahan", "Check land clearing")}[c["severity"]]
        conn.execute("INSERT INTO app.task (kind, ref_id, assignee_role, title_id, title_en, due_on) VALUES ('triage_alert', %s, 'hsse', %s, %s, %s)",
                     (aid, label[0], label[1], due))
    conn.execute("INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, 'alert', %s, 'created', %s)",
                 (actor, aid, json.dumps({"severity": c["severity"], "source": source})))
    return aid


@router.get("/alerts")
def list_alerts(aoi: str | None = None, status: str | None = None, _: User = Depends(current_user)) -> dict:
    where, args = ["true"], []
    if aoi:
        where.append("a.aoi_id = %s")
        args.append(aoi)
    if status:
        where.append("a.status::text = %s")
        args.append(status)
    rows = db.fetch_all(f"SELECT {COLS} FROM app.alert a LEFT JOIN app.well w ON w.id = a.well_id WHERE {' AND '.join(where)} "
                        "ORDER BY CASE a.severity WHEN 'pelanggaran' THEN 0 WHEN 'perlu_cek' THEN 1 ELSE 2 END, a.detected_at DESC", tuple(args))
    return {"alerts": rows}


class SimIn(BaseModel):
    well_id: UUID | None = None


@router.post("/alerts/simulate")
def simulate(body: SimIn, user: User = require_role("hsse", "admin")) -> dict:
    with db.pool().connection() as conn, conn.transaction():
        if body.well_id:
            w = conn.execute("SELECT w.id::text AS id, w.aoi_id FROM app.well w WHERE w.id = %s", (str(body.well_id),)).fetchone()
        else:
            w = conn.execute("SELECT w.id::text AS id, w.aoi_id FROM app.well w JOIN app.permit p ON p.well_id = w.id WHERE w.aoi_id = 'blr' AND w.status = 'drilling' LIMIT 1").fetchone()
        if w is None or not conn.execute("SELECT 1 FROM app.permit WHERE well_id = %s", (w["id"],)).fetchone():
            raise ApiError(409, "no_permit", "Simulasi hanya untuk sumur yang punya izin (drilling/completed).", "Simulation needs a well with a permit (drilling/completed).")
        # A 40 m wide corridor from the permit edge to 40 m inside the nearest forest within 500 m, minus the permit,
        # so >= 0.1 ha lies outside the permit AND in forest (TRD §6.5). Without forest nearby: a 0.3 ha square
        # touching the permit edge (severity then follows the normal rules).
        geom = conn.execute(
            "WITH p AS (SELECT geom FROM app.permit WHERE well_id = %s LIMIT 1), "
            "f AS (SELECT z.geom FROM ref.zone z, p WHERE z.aoi_id = %s AND z.kind = 'kawasan_hutan' "
            "      AND ST_DWithin(z.geom::geography, p.geom::geography, 500) ORDER BY z.geom <-> p.geom LIMIT 1), "
            # aim at the forest mass near the permit (not a thin sliver at the closest point)
            "m AS (SELECT p.geom AS pg, ST_Difference(ST_Intersection(f.geom, ST_Buffer(p.geom::geography, 200)::geometry), p.geom) AS near FROM p JOIN f ON true), "
            "pts AS (SELECT pg, ST_PointOnSurface(near) AS c FROM m WHERE NOT ST_IsEmpty(near)), "
            "dir AS (SELECT pg, c, ST_ClosestPoint(pg, c) AS a FROM pts) "
            "SELECT ST_AsText(ST_CollectionExtract(ST_Difference(ST_Buffer(ST_MakeLine(a, ST_Project(c::geography, 30, ST_Azimuth(a, c))::geometry)::geography, 20, "
            "'endcap=flat')::geometry, pg), 3)) AS wkt FROM dir",
            (w["id"], w["aoi_id"])).fetchone()
        if geom is None or not geom["wkt"] or geom["wkt"].endswith("EMPTY"):
            geom = conn.execute(
                "WITH p AS (SELECT geom FROM app.permit WHERE well_id = %s LIMIT 1), q AS (SELECT ST_PointOnSurface(ST_Boundary(geom)) AS a, geom FROM p) "
                "SELECT ST_AsText(ST_Envelope(ST_Buffer(ST_Project(a::geography, 27, ST_Azimuth(ST_Centroid(geom), a))::geography, 27.4)::geometry)) AS wkt FROM q",
                (w["id"],)).fetchone()
        geom = geom["wkt"]
        aid = _insert(conn, w["aoi_id"], w["id"], "demo", geom, "demo", user.id)
    return get_alert(UUID(aid), user)


@router.get("/alerts/{aid}")
def get_alert(aid: UUID, _: User = Depends(current_user)) -> dict:
    row = db.fetch_one(f"SELECT {COLS} FROM app.alert a LEFT JOIN app.well w ON w.id = a.well_id WHERE a.id = %s", (str(aid),))
    if row is None:
        raise ApiError(404, "not_found", "Alert tidak ditemukan.", "Alert not found.")
    return row


class AlertMove(BaseModel):
    to: str
    note: str | None = None


@router.post("/alerts/{aid}/transition")
def transition(aid: UUID, body: AlertMove, user: User = require_role("hsse", "admin")) -> dict:
    with db.pool().connection() as conn, conn.transaction():
        row = conn.execute("SELECT status::text AS status FROM app.alert WHERE id = %s FOR UPDATE", (str(aid),)).fetchone()
        if row is None:
            raise ApiError(404, "not_found", "Alert tidak ditemukan.", "Alert not found.")
        if (row["status"], body.to) not in TRANSITIONS:
            raise ApiError(409, "invalid_transition", f"Transisi {row['status']} → {body.to} tidak sah.", f"Transition {row['status']} → {body.to} is not allowed.")
        if body.to in NOTE_REQUIRED and not (body.note or "").strip():
            raise ApiError(400, "note_required", "Catatan wajib diisi untuk langkah ini.", "A note is required for this step.")
        conn.execute("UPDATE app.alert SET status = %s, resolution_note = COALESCE(%s, resolution_note) WHERE id = %s", (body.to, body.note, str(aid)))
        if body.to in ("resolved", "false_positive", "confirmed"):
            conn.execute("UPDATE app.task SET state = 'done', closed_at = now() WHERE ref_id = %s AND state = 'open'", (str(aid),))
        conn.execute("INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, 'alert', %s, 'transition', %s)",
                     (user.id, str(aid), json.dumps({"from": row["status"], "to": body.to, "note": body.note})))
    return get_alert(aid, user)


@router.post("/admin/ingest-alerts")
def ingest(aoi: str, user: User = require_role("admin", "hsse")) -> dict:
    """S1 change candidates within 500 m of active wells become alerts, once each (idempotent)."""
    created = 0
    with db.pool().connection() as conn, conn.transaction():
        rows = conn.execute(
            "SELECT DISTINCT ON (c.id) c.id, ST_AsText(ST_GeometryN(c.geom, 1)) AS wkt, w.id::text AS well_id FROM ref.change_candidate c "
            "JOIN app.well w ON w.aoi_id = c.aoi_id AND w.status IN ('drilling', 'completed') AND ST_DWithin(c.geom::geography, w.pad_geom::geography, 500) "
            "WHERE c.aoi_id = %s AND NOT EXISTS (SELECT 1 FROM app.alert a WHERE a.change_candidate_id = c.id) ORDER BY c.id", (aoi,)).fetchall()
        for r in rows:
            _insert(conn, aoi, r["well_id"], "s1_change", r["wkt"], "estimasi", user.id, r["id"])
            created += 1
    return {"created": created}
