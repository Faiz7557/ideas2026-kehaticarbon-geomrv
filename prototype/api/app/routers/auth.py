"""/v1/auth: demo login, logout, me, role switch (TRD §7)."""

import time
from collections import defaultdict, deque

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel

from app import db
from app.auth import COOKIE_NAME, issue_token, verify_password
from app.config import get_settings
from app.deps import USER_COLUMNS, User, current_user, user_from_row
from app.errors import ApiError

router = APIRouter(prefix="/v1/auth", tags=["auth"])

ROLES = {"perencana", "lahan", "hsse", "manajer", "verifikator", "admin"}


class LoginIn(BaseModel):
    login: str
    password: str


class SwitchIn(BaseModel):
    role: str


class LoginLimiter:
    """Sliding 60 s window of failed logins per client IP (successful logins are not throttled).

    # ponytail: rate limit in-memory per instance; pindah ke Redis/DB bila >1 replika.
    """

    def __init__(self, per_min: int):
        self.per_min = per_min
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        """True while the client has fewer than `per_min` failed attempts in the last 60 s."""
        now = time.monotonic()
        q = self.hits[key]
        while q and now - q[0] > 60:
            q.popleft()
        return len(q) < self.per_min

    def fail(self, key: str) -> None:
        self.hits[key].append(time.monotonic())


def _set_session(response: Response, user: User) -> None:
    s = get_settings()
    response.set_cookie(
        COOKIE_NAME, issue_token(user.id), max_age=s.session_hours * 3600,
        httponly=True, samesite="lax", secure=s.cookie_secure, path="/",
    )


@router.post("/login")
def login(body: LoginIn, request: Request, response: Response) -> dict:
    ip = request.client.host if request.client else "unknown"
    if not request.app.state.login_limiter.allow(ip):
        raise ApiError(429, "rate_limited", "Terlalu banyak percobaan masuk. Coba lagi dalam 1 menit.",
                       "Too many sign-in attempts. Try again in a minute.")
    row = db.fetch_one(
        f"SELECT {USER_COLUMNS}, salt, password_hash FROM app.app_user WHERE login = %s",
        (body.login.strip().lower(),),
    )
    if row is None or not verify_password(body.password, row["salt"], row["password_hash"]):
        request.app.state.login_limiter.fail(ip)
        raise ApiError(401, "invalid_credentials", "Email atau kata sandi salah.", "Wrong email or password.")
    user = user_from_row(row)
    _set_session(response, user)
    return user.public()


@router.post("/logout")
def logout(response: Response) -> dict:
    response.delete_cookie(COOKIE_NAME, path="/")
    return {"ok": True}


@router.get("/me")
def me(user: User = Depends(current_user)) -> dict:
    return user.public()


@router.post("/switch")
def switch(body: SwitchIn, response: Response, user: User = Depends(current_user)) -> dict:
    if not user.is_demo:
        raise ApiError(403, "forbidden", "Ganti peran hanya untuk akun demo.",
                       "Role switching is for demo accounts only.")
    if body.role not in ROLES:
        raise ApiError(400, "invalid_role", "Peran tidak dikenal.", "Unknown role.")
    if body.role == "admin" and user.role != "admin":
        raise ApiError(403, "forbidden", "Peran admin hanya lewat login dengan kata sandi.",
                       "The admin role requires a password login.")
    row = db.fetch_one(
        f"SELECT {USER_COLUMNS} FROM app.app_user WHERE role = %s AND is_demo ORDER BY login LIMIT 1",
        (body.role,),
    )
    if row is None:
        raise ApiError(404, "not_found", "Akun demo untuk peran ini tidak ada.", "No demo account for this role.")
    target = user_from_row(row)
    _set_session(response, target)
    return target.public()


GUEST_ROLES = ROLES - {"admin"}


@router.post("/guest")
def guest(body: SwitchIn, request: Request, response: Response) -> dict:
    """Password-less demo sign-in for public visitors (DEMO_OPEN=true). Never grants admin."""
    if not get_settings().demo_open:
        raise ApiError(403, "forbidden", "Masuk tamu tidak diaktifkan.", "Guest sign-in is disabled.")
    if body.role not in GUEST_ROLES:
        raise ApiError(400, "invalid_role", "Peran tamu tidak dikenal.", "Unknown guest role.")
    row = db.fetch_one(
        f"SELECT {USER_COLUMNS} FROM app.app_user WHERE role = %s AND is_demo ORDER BY login LIMIT 1",
        (body.role,),
    )
    if row is None:
        raise ApiError(404, "not_found", "Akun demo untuk peran ini tidak ada.", "No demo account for this role.")
    user = user_from_row(row)
    _set_session(response, user)
    return user.public()
