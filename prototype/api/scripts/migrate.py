"""Apply SQL migrations in name order, once each.

Usage (cwd ``api/``): ``python -m scripts.migrate`` with ``DATABASE_URL`` set.
Applied file names are recorded in ``public.schema_migrations``; each file runs in its own transaction.
"""

import os
import sys
from pathlib import Path

import psycopg

DEFAULT_DIR = Path(__file__).resolve().parents[2] / "db" / "migrations"


def migrate(db_url: str, migrations_dir: Path | None = None) -> list[str]:
    folder = Path(migrations_dir or os.environ.get("MIGRATIONS_DIR") or DEFAULT_DIR)
    files = sorted(folder.glob("*.sql"))
    applied: list[str] = []
    with psycopg.connect(db_url, autocommit=True) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS public.schema_migrations "
            "(name text PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now())"
        )
        done = {r[0] for r in conn.execute("SELECT name FROM public.schema_migrations")}
        for path in files:
            if path.name in done:
                continue
            with conn.transaction():
                conn.execute(path.read_text(encoding="utf-8"))
                conn.execute("INSERT INTO public.schema_migrations(name) VALUES (%s)", (path.name,))
            applied.append(path.name)
    return applied


def main() -> int:
    url = os.environ.get("DATABASE_URL")
    if not url:
        print("DATABASE_URL is not set", file=sys.stderr)
        return 2
    names = migrate(url)
    print(f"applied {len(names)} migration(s)" + (": " + ", ".join(names) if names else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
