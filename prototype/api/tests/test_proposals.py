import threading

import psycopg
import pytest

from tests.siting_fixture import PARAMS, result

ROLE_USER = {"perencana": "raka", "lahan": "sari", "hsse": "bayu", "manajer": "laras"}


@pytest.fixture
def proposal(login, seeded_db):
    with psycopg.connect(seeded_db) as conn:  # one active proposal per target: start clean
        conn.execute("TRUNCATE app.proposal, app.task, app.well CASCADE")
    c = login("raka")
    run = c.post("/v1/siting/runs", json={"target_id": "T-90", "params": PARAMS, "result": result()}).json()
    p = c.post("/v1/proposals", json={"run_id": run["run_id"], "option_rank": 1}).json()
    assert p["state"] == "land_review"
    return p


def _as(login, role):
    return login(ROLE_USER[role])


def _go(login, pid, role, to, note=None):
    return _as(login, role).post(f"/v1/proposals/{pid}/transition", json={"to": to, "note": note})


@pytest.mark.parametrize(
    "path",
    [
        [("lahan", "hsse_review", None), ("hsse", "mgmt_review", None), ("manajer", "approved", None)],
        [("lahan", "draft", "Lahan sengketa"), ("perencana", "land_review", None)],
        [("lahan", "hsse_review", None), ("hsse", "draft", "Terlalu dekat sungai")],
        [("lahan", "hsse_review", None), ("hsse", "mgmt_review", None), ("manajer", "rejected", "Anggaran")],
    ],
)
def test_transition_matrix_valid(login, proposal, path):
    for role, to, note in path:
        r = _go(login, proposal["id"], role, to, note)
        assert r.status_code == 200, (role, to, r.text)
        assert r.json()["state"] == to


@pytest.mark.parametrize("role,to", [("lahan", "approved"), ("lahan", "mgmt_review"), ("manajer", "rejected")])
def test_invalid_transitions_409(login, proposal, role, to):
    assert _go(login, proposal["id"], role, to).status_code == 409


def test_wrong_role_403(login, proposal):
    assert _go(login, proposal["id"], "hsse", "hsse_review").status_code == 403


def test_note_required_on_return_and_reject(login, proposal):
    r = _go(login, proposal["id"], "lahan", "draft")
    assert r.status_code == 400 and r.json()["error"]["code"] == "note_required"


def test_approve_creates_planned_well(login, proposal, seeded_db):
    for role, to in [("lahan", "hsse_review"), ("hsse", "mgmt_review"), ("manajer", "approved")]:
        _go(login, proposal["id"], role, to)
    with psycopg.connect(seeded_db) as conn:
        name, status = conn.execute("SELECT name, status::text FROM app.well WHERE proposal_id = %s", (proposal["id"],)).fetchone()
    assert (name, status) == ("T-90-A", "planned")


def test_activity_appended_each_transition(login, proposal):
    _go(login, proposal["id"], "lahan", "hsse_review")
    log = login("raka").get(f"/v1/activity?entity=proposal&id={proposal['id']}").json()["activity"]
    assert [a["verb"] for a in log] == ["created", "transition"]
    assert log[1]["detail"] == {"from": "land_review", "to": "hsse_review", "note": None}


def test_task_moves_to_next_role(login, proposal):
    assert len(_as(login, "lahan").get("/v1/tasks").json()["tasks"]) == 1
    _go(login, proposal["id"], "lahan", "hsse_review")
    assert _as(login, "lahan").get("/v1/tasks").json()["tasks"] == []
    t = _as(login, "hsse").get("/v1/tasks").json()["tasks"]
    assert len(t) == 1 and t[0]["proposal"]["state"] == "hsse_review"


def test_concurrent_transition_one_wins(proposal, seeded_db, monkeypatch):
    """Two requests race on the same proposal; FOR UPDATE serialises them so exactly one succeeds."""
    from fastapi.testclient import TestClient

    from app.main import create_app
    from tests.conftest import PASSWORD

    monkeypatch.setenv("DATABASE_URL", seeded_db)
    codes: list[int] = []

    def worker():
        with TestClient(create_app()) as c:
            c.post("/v1/auth/login", json={"login": "sari@kehaticarbon.demo", "password": PASSWORD})
            codes.append(c.post(f"/v1/proposals/{proposal['id']}/transition", json={"to": "hsse_review"}).status_code)

    threads = [threading.Thread(target=worker) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sorted(codes) == [200, 409]
