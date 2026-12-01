"""Demo state (Backend Schema §5, seed 030), built from db/seed/siting_fixtures.json (computed_by='precompute').

Usage: DATABASE_URL=... python db/seed/030_demo_state.py [--reset]
Also called by POST /v1/admin/reset-demo. Users and targets are kept.
"""

import json
import os
import sys
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

FIXTURES = Path(__file__).with_name("siting_fixtures.json")
RESET = ("TRUNCATE app.proposal, app.siting_run, app.siting_option, app.well, app.permit, app.alert, "
         "app.restoration_site, app.monitoring_event, app.task, app.activity CASCADE")


def _poly(coords: list) -> str:
    return "POLYGON((" + ",".join(f"{x} {y}" for x, y in coords) + "))"


def _line(coords: list | None) -> str | None:
    return "LINESTRING(" + ",".join(f"{x} {y}" for x, y in coords) + ")" if coords and len(coords) >= 2 else None


def _store_run(conn, run: dict, admin) -> str:
    r = run["result"]
    p = {k: v for k, v in run["params"].items() if k != "targetXY"}
    rid = conn.execute(
        "INSERT INTO app.siting_run (target_id, params, status, already_optimal, rejected_counts, carbon_source, computed_by, "
        "engine_version, compute_ms, created_by) VALUES (%s, %s, %s, %s, %s, 'frl_class', 'precompute', %s, %s, %s) RETURNING id",
        (run["target_id"], json.dumps(p), r["status"], r["alreadyOptimal"], json.dumps(r["rejectedCounts"]), r["engineVersion"], r["computeMs"], admin),
    ).fetchone()["id"]
    for o in r["options"]:
        conn.execute(
            "INSERT INTO app.siting_option (run_id, rank, pad_geom, road_geom, area_total_ha, area_forest_ha, area_lsd_ha, label, area_by_class, "
            "co2_loss_t, well_debt_t, cost_rp, cost_components, road_length_m, dist_to_target_m) VALUES "
            "(%s, %s, ST_GeomFromText(%s, 4326), ST_GeomFromText(%s, 4326), %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (rid, o["rank"], _poly(o["padXY"]), _line(o["roadXY"]), o["areaTotalHa"], o["areaForestHa"], o["areaLsdHa"], o["label"],
             json.dumps(o["areaByClass"]), o["co2LossT"], o["wellDebtT"], o["costRp"], json.dumps(o["costComponents"]), o["roadLengthM"], o["distToTargetM"]),
        )
    return str(rid)


def _drilling_well(conn, run_id: str, aoi: str, name: str, kind: str, spud: str) -> str:
    wid = conn.execute(
        "INSERT INTO app.well (aoi_id, name, pad_geom, road_geom, area_by_class, status, spud_date) "
        "SELECT %s, %s, pad_geom, road_geom, area_by_class, 'drilling', %s FROM app.siting_option WHERE run_id = %s AND rank = 1 RETURNING id",
        (aoi, name, spud, run_id),
    ).fetchone()["id"]
    # Permit polygon = pad U road corridor + 10 m buffer (TRD §5.4).
    conn.execute(
        "INSERT INTO app.permit (well_id, kind, number, geom, valid_from, valid_to) SELECT id, %s, %s, "
        "ST_Multi(ST_Buffer(ST_Union(pad_geom, COALESCE(ST_Buffer(road_geom::geography, 5)::geometry, pad_geom))::geography, 10)::geometry), "
        "%s, %s::date + interval '10 years' FROM app.well WHERE id = %s",
        (kind, f"DEMO-{kind.upper()}-{name}", spud, spud, wid),
    )
    return str(wid)


def seed_demo_state(db_url: str, reset: bool = True) -> dict:
    runs = {r["target_id"]: r for r in json.loads(FIXTURES.read_text(encoding="utf-8"))["runs"]}
    with psycopg.connect(db_url, row_factory=dict_row) as conn:
        if reset:
            conn.execute(RESET)
        admin = conn.execute("SELECT id FROM app.app_user WHERE role = 'admin' ORDER BY login LIMIT 1").fetchone()["id"]
        raka = conn.execute("SELECT id FROM app.app_user WHERE login = 'raka@kehaticarbon.demo'").fetchone()["id"]
        ids = {t: _store_run(conn, runs[t], admin) for t in ("T-02", "T-03", "T-04", "R-01") if t in runs}

        w_blr = _drilling_well(conn, ids["T-04"], "blr", "T-04-A", "ppkh", "2026-10-20")
        w_bjn = _drilling_well(conn, ids["T-03"], "bjn", "T-03-A", "kkpr", "2026-11-05")

        # Restoration in the blr Kehati bank: west half mandatory (linked to T-04-A), east half voluntary.
        bank = conn.execute("SELECT geom FROM ref.zone WHERE aoi_id = 'blr' AND kind = 'bank_kehati' LIMIT 1").fetchone()
        sites = []
        if bank:
            for name, account, well, side in (("Restorasi wajib T-04-A", "wajib", w_blr, "west"), ("Restorasi sukarela Kehati Blora", "sukarela", None, "east")):
                sid = conn.execute(
                    "WITH b AS (SELECT geom, ST_XMin(geom) x0, ST_XMax(geom) x1, ST_YMin(geom) y0, ST_YMax(geom) y1 FROM ref.zone "
                    "WHERE aoi_id = 'blr' AND kind = 'bank_kehati' LIMIT 1), "
                    "h AS (SELECT ST_Multi(ST_CollectionExtract(ST_Intersection(geom, CASE WHEN %s = 'west' "
                    "THEN ST_MakeEnvelope(x0, y0, (x0 + x1) / 2, y1, 4326) ELSE ST_MakeEnvelope((x0 + x1) / 2, y0, x1, y1, 4326) END), 3)) g FROM b) "
                    "INSERT INTO app.restoration_site (aoi_id, well_id, name, account, geom, area_ha, planted_on, laju, status) "
                    "SELECT 'blr', %s, %s, %s, g, ST_Area(g::geography) / 10000, %s, 'tanam', 'passed' FROM h RETURNING id",
                    (side, well, name, account, "2024-01-15" if account == "wajib" else "2023-11-20"),
                ).fetchone()["id"]
                conn.execute(
                    "INSERT INTO app.monitoring_event (site_id, observed_on, method, density_per_ha, survival_pct, passed, note, created_by) "
                    "VALUES (%s, '2026-10-15', 'drone', %s, %s, true, 'Pemantauan drone (Demo)', %s)",
                    (sid, 850 if account == "wajib" else 900, 82 if account == "wajib" else 85, admin),
                )
                sites.append(str(sid))

        # One 'pantau' alert inside the blr permit.
        conn.execute(
            "INSERT INTO app.alert (aoi_id, well_id, source, geom, area_ha, area_outside_ha, area_outside_forest_ha, severity, status, provenance) "
            "SELECT 'blr', w.id, 'demo', ST_Multi(ST_Buffer(ST_Centroid(w.pad_geom)::geography, 20)::geometry), "
            "ST_Area(ST_Buffer(ST_Centroid(w.pad_geom)::geography, 20)) / 10000, 0, 0, 'pantau', 'new', 'demo' FROM app.well w WHERE w.id = %s",
            (w_blr,),
        )

        # Proposal for T-02 option A waiting for the manager (demo step "Setujui").
        pid = None
        if "T-02" in ids:
            pid = conn.execute(
                "INSERT INTO app.proposal (run_id, option_rank, state, note, created_by) VALUES (%s, 1, 'mgmt_review', %s, %s) RETURNING id",
                (ids["T-02"], "Hindari LSD; jalan akses lewat tegalan.", raka),
            ).fetchone()["id"]
            for frm, to in (("draft", "land_review"), ("land_review", "hsse_review"), ("hsse_review", "mgmt_review")):
                conn.execute("INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, 'proposal', %s, 'transition', %s)",
                             (admin, str(pid), json.dumps({"from": frm, "to": to, "note": None})))
            conn.execute(
                "INSERT INTO app.task (kind, ref_id, assignee_role, title_id, title_en, due_on) VALUES "
                "('review_proposal', %s, 'manajer', 'Setujui atau tolak lokasi: T-02-A', 'Approve or reject the site: T-02-A', current_date + 2)",
                (pid,),
            )
    return {"runs": ids, "wells": [w_blr, w_bjn], "sites": sites, "proposal": str(pid) if pid else None}


if __name__ == "__main__":
    url = os.environ.get("DATABASE_URL")
    if not url:
        print("DATABASE_URL must be set", file=sys.stderr)
        raise SystemExit(2)
    print(json.dumps(seed_demo_state(url, reset=True), indent=2))
