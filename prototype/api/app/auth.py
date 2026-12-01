"""Password hashing and session tokens (TRD §10: scrypt n=2**14, r=8, p=1; JWT HS256, 8 h)."""

import hashlib
import hmac
from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt

from app.config import get_settings

COOKIE_NAME = "kc_session"
ALGORITHM = "HS256"


def hash_password(pw: str, salt: str) -> str:
    return hashlib.scrypt(pw.encode(), salt=salt.encode(), n=2**14, r=8, p=1).hex()


def verify_password(pw: str, salt: str, expected_hex: str) -> bool:
    return hmac.compare_digest(hash_password(pw, salt), expected_hex)


def issue_token(user_id: UUID) -> str:
    s = get_settings()
    now = datetime.now(UTC)
    claims = {"sub": str(user_id), "iat": now, "exp": now + timedelta(hours=s.session_hours)}
    return jwt.encode(claims, s.jwt_secret, algorithm=ALGORITHM)


def decode_token(token: str) -> UUID | None:
    try:
        claims = jwt.decode(token, get_settings().jwt_secret, algorithms=[ALGORITHM])
        return UUID(claims["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None
