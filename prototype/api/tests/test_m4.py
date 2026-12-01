import io
import json

import httpx
import psycopg
import pytest

from app.ai import rules, writer
from tests.siting_fixture import PARAMS, result


@pytest.fixture
def drilling_well(seeded_db, login):
    with psycopg.connect(seeded_db) as conn:
        conn.execute("TRUNCATE app.well, app.alert, app.restoration_site, app.task CASCADE")
        conn.execute("DELETE FROM ref.zone WHERE aoi_id = 'tst' AND kind = 'kawasan_hutan'")
        conn.execute("INSERT INTO ref.zone (aoi_id, kind, geom, provenance) VALUES "
                     "('tst', 'kawasan_hutan', ST_Multi(ST_MakeEnvelope(111.9022, -7.1010, 111.9100, -7.0950, 4326)), 'demo')")
        wid = str(conn.execute("INSERT INTO app.well (aoi_id, name, pad_geom, area_by_class, status) VALUES "
                               "('tst', 'W-9', ST_MakeEnvelope(111.9000, -7.1000, 111.9015, -7.0985, 4326), '{\"tegalan\": 2.56}', 'planned') RETURNING id").fetchone()[0])
    c = login("raka")
    assert c.patch(f"/v1/wells/{wid}", json={"status": "drilling"}).status_code == 200
    return wid


def test_drilling_creates_demo_permit(drilling_well, seeded_db):
    with psycopg.connect(seeded_db) as conn:
        assert conn.execute("SELECT count(*) FROM app.permit WHERE well_id = %s", (drilling_well,)).fetchone()[0] == 1


def test_simulate_creates_pelanggaran_demo_alert_with_task(drilling_well, login):
    c = login("bayu")
    a = c.post("/v1/alerts/simulate", json={"well_id": drilling_well}).json()
    assert a["severity"] == "pelanggaran" and a["provenance"] == "demo" and a["pnbp_exposure_rp"] > 0
    assert any(t["ref_id"] == a["id"] for t in c.get("/v1/tasks").json()["tasks"])


def test_simulate_rejects_well_without_permit_409(seeded_db, login):
    with psycopg.connect(seeded_db) as conn:
        wid = str(conn.execute("INSERT INTO app.well (aoi_id, name, pad_geom, area_by_class) VALUES "
                               "('tst', 'W-0', ST_MakeEnvelope(111.95, -7.05, 111.951, -7.049, 4326), '{}') RETURNING id").fetchone()[0])
    assert login("bayu").post("/v1/alerts/simulate", json={"well_id": wid}).status_code == 409


def test_only_hsse_can_transition_and_false_positive_needs_note(drilling_well, login):
    a = login("bayu").post("/v1/alerts/simulate", json={"well_id": drilling_well}).json()
    assert login("raka").post(f"/v1/alerts/{a['id']}/transition", json={"to": "triaged"}).status_code == 403
    c = login("bayu")
    assert c.post(f"/v1/alerts/{a['id']}/transition", json={"to": "false_positive"}).status_code == 400
    assert c.post(f"/v1/alerts/{a['id']}/transition", json={"to": "triaged"}).json()["status"] == "triaged"


def test_ingest_is_idempotent(drilling_well, seeded_db, login):
    with psycopg.connect(seeded_db) as conn:
        conn.execute("INSERT INTO ref.change_candidate (aoi_id, period_a, period_b, geom, area_ha, min_lr_db) VALUES "
                     "('tst', '[2026-08-01,2026-09-30]', '[2026-10-01,2026-11-30]', ST_Multi(ST_MakeEnvelope(111.9016, -7.1000, 111.9020, -7.0996, 4326)), 0.2, -4.1)")
    c = login("bayu")
    assert c.post("/v1/admin/ingest-alerts?aoi=tst").json()["created"] == 1
    assert c.post("/v1/admin/ingest-alerts?aoi=tst").json()["created"] == 0


@pytest.fixture
def sites(seeded_db):
    with psycopg.connect(seeded_db) as conn:
        conn.execute("TRUNCATE app.restoration_site CASCADE")
        ids = {}
        for acct in ("wajib", "sukarela"):
            ids[acct] = str(conn.execute(
                "INSERT INTO app.restoration_site (aoi_id, name, account, geom, area_ha, planted_on, laju, status) VALUES "
                "('tst', %s, %s, ST_Multi(ST_MakeEnvelope(111.91, -7.11, 111.92, -7.10, 4326)), 2, current_date - 365, 'tanam', 'planted') RETURNING id",
                (acct, acct)).fetchone()[0])
    return ids


def _event(c, sid, density=800, survival=80, file=None):
    files = {"file": file} if file else None
    return c.post(f"/v1/restoration/sites/{sid}/events", data={"observed_on": "2026-11-20", "method": "plot", "density_per_ha": density,
                                                               "survival_pct": survival}, files=files)


def test_event_assessed_and_status_updated(sites, login):
    c = login("bayu")
    r = _event(c, sites["wajib"]).json()
    assert r["passed"] is True and r["status"] == "passed"
    assert _event(c, sites["sukarela"], density=500).json()["status"] == "failed"


def test_verify_mandatory_409(sites, login):
    _event(login("bayu"), sites["wajib"])
    assert login("dewi").post(f"/v1/restoration/sites/{sites['wajib']}/verify").status_code == 409


def test_offset_ready_uses_p05_voluntary_verified_only(sites, login):
    _event(login("bayu"), sites["wajib"])
    _event(login("bayu"), sites["sukarela"])
    c = login("dewi")
    assert c.get("/v1/restoration/sites?aoi=tst").json()["offset_ready_t"] == 0
    assert c.post(f"/v1/restoration/sites/{sites['sukarela']}/verify").status_code == 200
    body = c.get("/v1/restoration/sites?aoi=tst").json()
    vol = next(s for s in body["sites"] if s["account"] == "sukarela")
    assert body["offset_ready_t"] == pytest.approx(vol["removal_p05_t"]) and body["offset_ready_t"] > 0


def test_upload_rejects_wrong_type_and_over_10mb_without_side_effects(sites, login, seeded_db):
    c = login("bayu")
    assert _event(c, sites["wajib"], file=("x.pdf", io.BytesIO(b"%PDF"), "application/pdf")).status_code == 400
    assert _event(c, sites["wajib"], file=("x.png", io.BytesIO(b"0" * (10 * 1024 * 1024 + 1)), "image/png")).status_code == 400
    with psycopg.connect(seeded_db) as conn:
        assert conn.execute("SELECT count(*) FROM app.monitoring_event WHERE site_id = %s", (sites["wajib"],)).fetchone()[0] == 0


def test_evidence_url_is_signed(sites, login):
    c = login("bayu")
    r = _event(c, sites["wajib"], file=("p.png", io.BytesIO(b"\x89PNG-demo"), "image/png")).json()
    assert "sig=" in r["evidence_url"]
    assert c.get(r["evidence_url"].replace("/api", "")).content == b"\x89PNG-demo"
    assert c.get(r["evidence_url"].replace("/api", "").replace("sig=", "sig=00")).status_code == 403


@pytest.fixture
def run_id(login):
    return login("raka").post("/v1/siting/runs", json={"target_id": "T-90", "params": PARAMS, "result": result()}).json()["run_id"]


def test_template_when_no_key(run_id, login, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    r = login("raka").post("/v1/ai/siting-brief", json={"run_id": run_id, "lang": "id"}).json()
    assert r["source"] == "template" and "707 tCO₂" in r["text"]


def test_request_cannot_inject_numbers(run_id, login):
    assert login("raka").post("/v1/ai/siting-brief", json={"run_id": run_id, "co2_t": 99999}).status_code == 422


def test_hourly_cap_falls_back_to_template(run_id, login, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("OPENAI_HOURLY_CAP", "0")
    assert login("raka").post("/v1/ai/memo", json={"lang": "en"}).json()["source"] == "template"


def test_openai_timeout_falls_back(run_id, login, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    writer._cache.clear()

    def boom(*a, **k):
        raise httpx.ReadTimeout("timeout")

    monkeypatch.setattr(writer.httpx, "post", boom)
    r = login("raka").post("/v1/ai/memo", json={"preset": "phe_dasar", "lang": "id"}).json()
    assert r["source"] == "template" and "Rp17,3 miliar" in r["text"]


def test_rules_id_forbid_claims():
    for phrase in ("jangan mengarang angka", "restorasi wajib", "lokasi sumur PHE"):
        assert phrase in rules.RULES_ID
    json.dumps(rules.RULES_EN)


def test_export_csv_columns_and_geojson(run_id, login):
    c = login("raka")
    header = c.get(f"/v1/export/siting/{run_id}.csv").text.splitlines()[0]
    assert header == "rank,label,area_total_ha,area_forest_ha,area_lsd_ha,co2_loss_t,well_debt_t,cost_rp,dist_to_target_m,provenance"
    fc = c.get(f"/v1/export/siting/{run_id}.geojson").json()
    assert {f["properties"]["part"] for f in fc["features"]} == {"pad", "road"}
    assert c.get("/v1/export/ledger.csv").text.startswith("name,aoi_id,status")


def test_reset_admin_only(login):
    assert login("raka").post("/v1/admin/reset-demo").status_code == 403
