import importlib.util
import os
import uuid
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.conninfo import make_conninfo

from scripts.migrate import migrate

# Admin connection used only to create/drop throwaway test databases.
ADMIN_URL = os.environ.get("TEST_DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/kc")
SEED_DIR = Path(__file__).resolve().parents[2] / "db" / "seed"
PASSWORD = "demo-pass-for-tests"


@pytest.fixture(scope="session")
def db_url():
    name = f"kc_test_{uuid.uuid4().hex[:8]}"
    with psycopg.connect(ADMIN_URL, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    url = make_conninfo(ADMIN_URL, dbname=name)
    try:
        migrate(url)
        yield url
    finally:
        with psycopg.connect(ADMIN_URL, autocommit=True) as conn:
            conn.execute(sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(name)))


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="session")
def seeded_db(db_url):
    """Reference seeds (010-013), demo users, and a small test AOI 'tst' with one settlement zone."""
    with psycopg.connect(db_url) as conn:
        for f in sorted(SEED_DIR.glob("01*.sql")):
            conn.execute(f.read_text(encoding="utf-8"))
        conn.execute(
            "INSERT INTO ref.aoi(id, name, geom, scenario, note) VALUES "
            "('tst', 'Test', ST_MakeEnvelope(111.80, -7.20, 112.00, -7.00, 4326), 'lsd_jawa', 'test') "
            "ON CONFLICT DO NOTHING"
        )
        conn.execute(
            "INSERT INTO ref.zone(aoi_id, kind, name, geom, provenance) VALUES "
            "('tst', 'permukiman', 'Desa uji', ST_Multi(ST_MakeEnvelope(111.950, -7.150, 111.955, -7.145, 4326)), 'fakta'), "
            "('tst', 'lsd', 'LSD uji', ST_Multi(ST_MakeEnvelope(111.86, -7.16, 111.87, -7.15, 4326)), 'demo')"
        )
        conn.execute(
            "INSERT INTO ref.raster_layer(id, aoi_id, kind, version, format, url, res_m, units, legend, provenance) VALUES "
            "('tst:carbon_tc_ha:v0', 'tst', 'carbon_tc_ha', 'v0', 'pmtiles', 'http://x/tst/carbon_tc_ha-v0.pmtiles', 20, 'tC/ha', "
            "'{\"stops\":[[0,\"#F5F1E3\"],[110,\"#1D5C3C\"]]}', 'fakta'), "
            "('tst:cost_stack:v0', 'tst', 'cost_stack', 'v0', 'cog', 'http://x/tst/cost_stack-v0.tif', 20, '-', '{}', 'estimasi')"
        )
        conn.execute(
            "INSERT INTO app.well_target(id, aoi_id, name, geom) VALUES "
            "('T-90', 'tst', 'Target uji', ST_SetSRID(ST_Point(111.90, -7.10), 4326))"
        )
    _load_module(SEED_DIR / "020_demo_users.py", "seed_demo_users").seed_demo_users(db_url, PASSWORD)
    return db_url


@pytest.fixture
def app_client(seeded_db, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", seeded_db)
    monkeypatch.setenv("JWT_SECRET", "test-secret-0123456789abcdef0123456789")
    monkeypatch.setenv("COOKIE_SECURE", "false")
    from app import params
    from app.main import create_app

    params.clear()
    with TestClient(create_app()) as c:
        yield c


@pytest.fixture
def login(app_client):
    def _as(name: str = "raka") -> TestClient:
        r = app_client.post("/v1/auth/login", json={"login": f"{name}@kehaticarbon.demo", "password": PASSWORD})
        assert r.status_code == 200, r.text
        return app_client

    return _as
