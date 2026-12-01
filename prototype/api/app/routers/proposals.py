"""/v1/proposals: site proposal workflow with tasks and an append-only activity log (App Flow §4.1)."""

import json
from datetime import date, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app import db, workflow
from app.deps import User, current_user, require_role
from app.errors import ApiError

router = APIRouter(prefix="/v1", tags=["workflow"])


class ProposalIn(BaseModel):
    run_id: UUID
    option_rank: int
    note: str | None = None


class TransitionIn(BaseModel):
    to: str
    note: str | None = None


def _open_task(conn, state: str, proposal_id: str, target: str, label: str) -> None:
    nxt = workflow.next_task(state)
    if nxt is None:
        return
    role, tid, ten, days = nxt
    conn.execute(
        "INSERT INTO app.task (kind, ref_id, assignee_role, title_id, title_en, due_on) VALUES ('review_proposal', %s, %s, %s, %s, %s)",
        (proposal_id, role, f"{tid}: {target}-{label}", f"{ten}: {target}-{label}", date.today() + timedelta(days=days)),
    )


def _activity(conn, actor, entity: str, entity_id: str, verb: str, detail: dict) -> None:
    conn.execute(
        "INSERT INTO app.activity (actor_id, entity, entity_id, verb, detail) VALUES (%s, %s, %s, %s, %s)",
        (actor, entity, entity_id, verb, json.dumps(detail)),
    )


def get_proposal(pid: str) -> dict | None:
    return db.fetch_one(
        "SELECT p.id::text AS id, p.run_id::text AS run_id, p.option_rank, p.state::text AS state, p.note, p.created_at, p.updated_at, "
        "o.label, r.target_id, t.aoi_id, u.display_name AS created_by_name, "
        "(SELECT w.id::text FROM app.well w WHERE w.proposal_id = p.id) AS well_id "
        "FROM app.proposal p JOIN app.siting_run r ON r.id = p.run_id JOIN app.well_target t ON t.id = r.target_id "
        "JOIN app.siting_option o ON o.run_id = p.run_id AND o.rank = p.option_rank JOIN app.app_user u ON u.id = p.created_by "
        "WHERE p.id = %s",
        (pid,),
    )


@router.post("/proposals")
def create_proposal(body: ProposalIn, user: User = require_role("perencana", "admin")) -> dict:
    opt = db.fetch_one(
        "SELECT o.label, r.target_id FROM app.siting_option o JOIN app.siting_run r ON r.id = o.run_id WHERE o.run_id = %s AND o.rank = %s",
        (str(body.run_id), body.option_rank),
    )
    if opt is None:
        raise ApiError(404, "not_found", "Opsi lokasi tidak ditemukan.", "Site option not found.")
    active = db.fetch_one(
        "SELECT p.id FROM app.proposal p JOIN app.siting_run r ON r.id = p.run_id WHERE r.target_id = %s AND p.state NOT IN ('approved', 'rejected')",
        (opt["target_id"],),
    )
    if active:
        raise ApiError(409, "proposal_exists", "Target ini sudah punya proposal aktif.", "This target already has an active proposal.")
    with db.pool().connection() as conn, conn.transaction():
        pid = str(conn.execute(
            "INSERT INTO app.proposal (run_id, option_rank, state, note, created_by) VALUES (%s, %s, 'land_review', %s, %s) RETURNING id",
            (str(body.run_id), body.option_rank, body.note, user.id),
        ).fetchone()["id"])
        _activity(conn, user.id, "proposal", pid, "created", {"to": "land_review", "label": opt["label"], "note": body.note})
        _open_task(conn, "land_review", pid, opt["target_id"], opt["label"])
    return get_proposal(pid)


@router.get("/proposals")
def list_proposals(_: User = Depends(current_user)) -> dict:
    ids = db.fetch_all("SELECT id::text AS id FROM app.proposal ORDER BY updated_at DESC LIMIT 50")
    return {"proposals": [get_proposal(r["id"]) for r in ids]}


@router.get("/proposals/{pid}")
def read_proposal(pid: UUID, _: User = Depends(current_user)) -> dict:
    p = get_proposal(str(pid))
    if p is None:
        raise ApiError(404, "not_found", "Proposal tidak ditemukan.", "Proposal not found.")
    return p


@router.post("/proposals/{pid}/transition")
def transition(pid: UUID, body: TransitionIn, user: User = Depends(current_user)) -> dict:
    with db.pool().connection() as conn, conn.transaction():
        row = conn.execute("SELECT state::text AS state, run_id, option_rank FROM app.proposal WHERE id = %s FOR UPDATE", (str(pid),)).fetchone()
        if row is None:
            raise ApiError(404, "not_found", "Proposal tidak ditemukan.", "Proposal not found.")
        frm, to = row["state"], body.to
        if (frm, to) not in workflow.TRANSITIONS:
            raise ApiError(409, "invalid_transition", f"Transisi {frm} → {to} tidak sah.", f"Transition {frm} → {to} is not allowed.")
        if not workflow.allowed(frm, to, user.role):
            roles = ", ".join(sorted(workflow.TRANSITIONS[(frm, to)]))
            raise ApiError(403, "forbidden", f"Aksi ini milik peran {roles}.", f"This action belongs to role {roles}.")
        if (frm, to) in workflow.NOTE_REQUIRED and not (body.note or "").strip():
            raise ApiError(400, "note_required", "Catatan wajib diisi untuk langkah ini.", "A note is required for this step.")
        conn.execute("UPDATE app.proposal SET state = %s, updated_at = now() WHERE id = %s", (to, str(pid)))
        conn.execute("UPDATE app.task SET state = 'done', closed_at = now() WHERE ref_id = %s AND state = 'open'", (str(pid),))
        opt = conn.execute(
            "SELECT o.label, r.target_id, t.aoi_id FROM app.siting_option o JOIN app.siting_run r ON r.id = o.run_id "
            "JOIN app.well_target t ON t.id = r.target_id WHERE o.run_id = %s AND o.rank = %s",
            (row["run_id"], row["option_rank"]),
        ).fetchone()
        _activity(conn, user.id, "proposal", str(pid), "transition", {"from": frm, "to": to, "note": body.note})
        _open_task(conn, to, str(pid), opt["target_id"], opt["label"])
        if to == "approved":
            well = conn.execute(
                "INSERT INTO app.well (aoi_id, name, proposal_id, pad_geom, road_geom, area_by_class, status) "
                "SELECT %s, %s, %s, pad_geom, road_geom, area_by_class, 'planned' FROM app.siting_option WHERE run_id = %s AND rank = %s "
                "RETURNING id",
                (opt["aoi_id"], f"{opt['target_id']}-{opt['label']}", str(pid), row["run_id"], row["option_rank"]),
            ).fetchone()["id"]
            _activity(conn, user.id, "well", str(well), "created", {"status": "planned", "proposal_id": str(pid)})
    return get_proposal(str(pid))


@router.get("/tasks")
def tasks(mine: bool = True, user: User = Depends(current_user)) -> dict:
    where = "t.state = 'open'" + (" AND t.assignee_role = %s" if mine else "")
    args = (user.role,) if mine else ()
    rows = db.fetch_all(
        "SELECT t.id::text AS id, t.kind::text AS kind, t.ref_id::text AS ref_id, t.assignee_role::text AS assignee_role, "
        f"t.title_id, t.title_en, t.state::text AS state, t.due_on, t.created_at FROM app.task t WHERE {where} "
        "ORDER BY t.due_on NULLS LAST, t.created_at",
        args,
    )
    for r in rows:
        if r["kind"] == "review_proposal":
            r["proposal"] = get_proposal(r["ref_id"])
    return {"tasks": rows}


@router.get("/activity")
def activity(entity: str, id: str, _: User = Depends(current_user)) -> dict:
    rows = db.fetch_all(
        "SELECT a.seq, a.at, a.verb, a.detail, u.display_name AS actor, u.role::text AS actor_role FROM app.activity a "
        "LEFT JOIN app.app_user u ON u.id = a.actor_id WHERE a.entity = %s AND a.entity_id = %s ORDER BY a.seq",
        (entity, id),
    )
    return {"activity": rows}
