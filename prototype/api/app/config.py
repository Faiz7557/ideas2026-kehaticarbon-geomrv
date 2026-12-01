from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings from env (TRD §4). Secrets are never logged."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    jwt_secret: str
    cookie_secure: bool = True  # false only for local http dev (DECISIONS 2026-12-01)
    cors_origins: str = ""
    session_hours: int = 8
    login_rate_per_min: int = 10
    db_disable_prepare: bool = False  # true behind Supabase's transaction pooler (port 6543)
    demo_open: bool = False  # true on the public demo: password-less guest sign-in (never admin)

    @field_validator("database_url", "cors_origins")
    @classmethod
    def _strip_pasted_punctuation(cls, v: str) -> str:
        """Values pasted from prose often carry a trailing period or space (e.g. 'sslmode=require.')."""
        return v.strip().rstrip(".").strip()

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
