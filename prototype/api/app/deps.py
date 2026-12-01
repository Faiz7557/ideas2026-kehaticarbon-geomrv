"""Request dependencies: current user and role checks."""

from dataclasses import dataclass
from uuid import UUID

from fastapi import Depends, Request

from app import db
from app.auth import COOKIE_NAME, decode_token
from app.errors import FORBIDDEN, UNAUTHORIZED, ApiError

USER_COLUMNS = "id, login, display_name, role::text AS role, title_id, title_en, is_demo"


@dataclass(frozen=True)
class User:
    id: UUID
    login: str
    display_name: str
    role: str
    is_demo: bool
    title_id: str = ""
    title_en: str = ""

    def public(self) -> dict:
        return {
            "id": str(self.id), "login": self.login, "display_name": self.display_name, "role": self.role,
            "is_demo": self.is_demo, "title_id": self.title_id, "title_en": self.title_en,
        }


def user_from_row(row: dict) -> User:
    return User(
        id=row["id"], login=row["login"], display_name=row["display_name"], role=row["role"],
        is_demo=row["is_demo"], title_id=row["title_id"], title_en=row["title_en"],
    )


def current_user(request: Request) -> User:
    token = request.cookies.get(COOKIE_NAME)
    user_id = decode_token(token) if token else None
    row = db.fetch_one(f"SELECT {USER_COLUMNS} FROM app.app_user WHERE id = %s", (user_id,)) if user_id else None
    if row is None:
        raise ApiError(401, *UNAUTHORIZED)
    return user_from_row(row)


def require_role(*roles: str):
    allowed = set(roles)

    def _check(user: User = Depends(current_user)) -> User:
        if user.role not in allowed:
            raise ApiError(403, *FORBIDDEN)
        return user

    return Depends(_check)
