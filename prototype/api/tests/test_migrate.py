import psycopg
import pytest

from scripts.migrate import migrate


def test_migrate_idempotent(db_url):
    # The fixture already migrated once; a second run must apply nothing new.
    assert migrate(db_url) == []
    with psycopg.connect(db_url) as conn:
        for table in ("ref.parameter", "app.proposal", "app.activity"):
            assert conn.execute("select to_regclass(%s)", (table,)).fetchone()[0] is not None
        assert conn.execute("select count(*) from public.schema_migrations").fetchone()[0] == 3


def test_restoration_wajib_cannot_be_verified(db_url):
    with psycopg.connect(db_url) as conn:
        conn.execute(
            "insert into ref.aoi(id, name, geom, scenario, note) values "
            "('tst', 'Test', ST_MakeEnvelope(111.0, -7.1, 111.1, -7.0, 4326), 'lsd_jawa', 'test') ON CONFLICT DO NOTHING"
        )
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute(
                "insert into app.restoration_site(aoi_id, name, account, geom, area_ha, status) values "
                "('tst', 'S', 'wajib', "
                "ST_Multi(ST_MakeEnvelope(111.0, -7.1, 111.01, -7.09, 4326)), 1, 'verified')"
            )
        conn.rollback()
