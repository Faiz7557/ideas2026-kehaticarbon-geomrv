import json
import statistics
import time

import psycopg
import pytest

from tests.siting_fixture import PARAMS, result

PAPER_AREA = {"hutan_tanaman": 2.0, "kebun_campur": 2.0}


@pytest.fixture
def well(seeded_db):
    with psycopg.connect(seeded_db) as conn:
        conn.execute("TRUNCATE app.well, app.restoration_site CASCADE")
        wid = conn.execute(
            "INSERT INTO app.well (aoi_id, name, pad_geom, area_by_class, status) VALUES "
            "('tst', 'W-1', ST_MakeEnvelope(111.90, -7.10, 111.902, -7.098, 4326), %s, 'drilling') RETURNING id",
            (json.dumps(PAPER_AREA),),
        ).fetchone()[0]
    return str(wid)


def _site(db_url, well_id, account, status):
    with psycopg.connect(db_url) as conn:
        sid = conn.execute(
            "INSERT INTO app.restoration_site (aoi_id, well_id, name, account, geom, area_ha, planted_on, laju, status) VALUES "
            "('tst', %s, 'S', %s, ST_Multi(ST_MakeEnvelope(111.91, -7.11, 111.92, -7.10, 4326)), 4, current_date - 730, 'tanam', %s) RETURNING id",
            (well_id, account, status),
        ).fetchone()[0]
        conn.execute("INSERT INTO app.monitoring_event (site_id, observed_on, method, density_per_ha, survival_pct, passed, created_by) "
                     "SELECT %s, current_date, 'plot', 800, 80, true, id FROM app.app_user LIMIT 1", (sid,))


def test_well_ledger_uses_area_by_class_and_params(login, well):
    lg = login("raka").get(f"/v1/wells/{well}").json()["ledger"]
    assert lg["total_t"] == pytest.approx(1476, abs=1)
    assert lg["payback"]["1:1_alami"] == pytest.approx(67, abs=1)


def test_patch_restoration_ratio_changes_payback(login, well):
    c = login("raka")
    before = c.get(f"/v1/wells/{well}").json()["ledger"]["payback_yr"]
    after = c.patch(f"/v1/wells/{well}", json={"restorasi_rasio": 3, "restorasi_laju": "tanam"}).json()["ledger"]["payback_yr"]
    assert after == pytest.approx(6.7, abs=0.1) and after < before


def test_only_linked_mandatory_passed_sites_reduce_debt(login, well, seeded_db):
    c = login("raka")
    _site(seeded_db, well, "sukarela", "verified")
    assert c.get(f"/v1/wells/{well}").json()["ledger"]["removals_t"] == 0
    _site(seeded_db, well, "wajib", "passed")
    lg = c.get(f"/v1/wells/{well}").json()["ledger"]
    assert lg["removals_t"] == pytest.approx(4 * 18.4 * 0.8 * 2, rel=0.01)
    assert lg["total_t"] == pytest.approx(1476 - lg["removals_t"], abs=1)


def test_compute_phe_dasar_via_api(login):
    r = login("raka").post("/v1/economics/compute", json={"params": {}}).json()
    assert r["result"]["npv_cash_rp"] == pytest.approx(17.3e9, abs=0.05e9)
    assert len(r["tornado"]) == 6 and r["provenance_by_param"]["pnbp_rp_ha_yr"] == "fakta"


def test_latency_under_100ms(login):
    c = login("raka")
    times = []
    for _ in range(20):
        t0 = time.perf_counter()
        c.post("/v1/economics/compute", json={"params": {"wells_per_year": 60}})
        times.append((time.perf_counter() - t0) * 1000)
    assert statistics.median(times) < 100


def test_param_out_of_range_400(login):
    r = login("raka").post("/v1/economics/compute", json={"params": {"wells_per_year": 999}})
    assert r.status_code == 400 and r.json()["error"]["code"] == "param_out_of_range"


def test_trust_contains_all_seeded_parameters(login):
    t = login("dewi").get("/v1/trust").json()
    assert len(t["parameters"]) == 31 and t["engine_carbon_source"] == "frl_class"


def test_kehati_factor_29_to_41(login):
    inv = {r["site"]: r for r in login("dewi").get("/v1/trust").json()["kehati_inventory"]}
    assert inv["Jombang"]["stock_tc_reanalysis"] / inv["Jombang"]["stock_tc_kajian"] == pytest.approx(29, abs=1)
    assert inv["Blitar"]["stock_tc_reanalysis"] / inv["Blitar"]["stock_tc_kajian"] == pytest.approx(41, abs=1)


def test_retro_from_stored_run(login, seeded_db):
    with psycopg.connect(seeded_db) as conn:
        conn.execute("INSERT INTO app.well_target(id, aoi_id, name, geom, is_retro) VALUES ('R-90', 'tst', 'R', ST_SetSRID(ST_Point(111.90, -7.10), 4326), true) ON CONFLICT DO NOTHING")
    c = login("raka")
    assert c.post("/v1/siting/runs", json={"target_id": "R-90", "params": PARAMS, "result": result()}).status_code == 200
    r = c.get("/v1/retro").json()
    assert r["label"].startswith("Rekonstruksi ilustratif")
    assert r["actual"]["label"] == "K" and r["optimized"]["label"] == "A" and r["delta"]["co2_t"] > 0
