import pytest

from tests.conftest import PASSWORD


@pytest.fixture
def client(app_client):
    return app_client


def _login(client, login="raka@kehaticarbon.demo", password=PASSWORD):
    return client.post("/v1/auth/login", json={"login": login, "password": password})


def test_login_sets_httponly_cookie(client):
    r = _login(client)
    assert r.status_code == 200
    cookie = r.headers["set-cookie"]
    assert "kc_session=" in cookie
    assert "HttpOnly" in cookie
    assert "samesite=lax" in cookie.lower()
    assert r.json()["role"] == "perencana"


def test_wrong_password_401(client):
    r = _login(client, password="wrong")
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "invalid_credentials"


def test_me_requires_cookie_401(client):
    assert client.get("/v1/auth/me").status_code == 401


def test_switch_changes_role(client):
    assert _login(client).status_code == 200
    r = client.post("/v1/auth/switch", json={"role": "manajer"})
    assert r.status_code == 200
    me = client.get("/v1/auth/me").json()
    assert me["role"] == "manajer"
    assert me["login"] == "laras@kehaticarbon.demo"


def test_logout_clears_session(client):
    _login(client)
    client.post("/v1/auth/logout")
    assert client.get("/v1/auth/me").status_code == 401


def test_login_rate_limited_after_10_per_min(client):
    codes = [_login(client, password="wrong").status_code for _ in range(10)]
    assert set(codes) == {401}
    r = _login(client)
    assert r.status_code == 429
    assert r.json()["error"]["code"] == "rate_limited"


def test_error_shape(client):
    body = client.get("/v1/auth/me").json()
    assert body["error"]["code"] == "unauthorized"
    assert body["error"]["message_id"] and body["error"]["message_en"]


def test_healthz_checks_db(client):
    r = client.get("/v1/healthz")
    assert r.status_code == 200
    assert r.json()["db"] is True


def test_guest_login_disabled_by_default(client):
    assert client.post("/v1/auth/guest", json={"role": "perencana"}).status_code == 403


def test_guest_login_when_open_never_admin(seeded_db, monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import create_app

    monkeypatch.setenv("DATABASE_URL", seeded_db)
    monkeypatch.setenv("JWT_SECRET", "test-secret-0123456789abcdef0123456789")
    monkeypatch.setenv("COOKIE_SECURE", "false")
    monkeypatch.setenv("DEMO_OPEN", "true")
    with TestClient(create_app()) as c:
        r = c.post("/v1/auth/guest", json={"role": "manajer"})
        assert r.status_code == 200 and r.json()["role"] == "manajer"
        assert c.get("/v1/auth/me").json()["login"] == "laras@kehaticarbon.demo"
        assert c.post("/v1/auth/guest", json={"role": "admin"}).status_code == 400
        assert c.post("/v1/auth/switch", json={"role": "admin"}).status_code == 403
        assert c.post("/v1/admin/reset-demo").status_code == 403
