"""Seed demo accounts (PRD §4). Idempotent: re-running re-hashes with a fresh salt.

Usage: DATABASE_URL=... DEMO_PASSWORD=... python db/seed/020_demo_users.py
Hashing matches api/app/auth.py (scrypt n=2**14, r=8, p=1).
"""

import hashlib
import os
import secrets
import sys

import psycopg

# (login, display_name, role, title_id, title_en)
DEMO_USERS = [
    ("raka@kehaticarbon.demo", "Raka Pratama", "perencana", "Perencana Sumur", "Well Planner"),
    ("sari@kehaticarbon.demo", "Sari Wulandari", "lahan", "Lahan & Perizinan", "Land & Permitting"),
    ("bayu@kehaticarbon.demo", "Bayu Nugroho", "hsse", "HSSE / Lingkungan", "HSSE / Environment"),
    ("laras@kehaticarbon.demo", "Laras Anindita", "manajer", "Manajer Keberlanjutan", "Sustainability Manager"),
    ("dewi@kehaticarbon.demo", "Dewi Kartika", "verifikator", "Verifikator", "Verifier"),
    ("admin@kehaticarbon.demo", "Admin Demo", "admin", "Administrator", "Administrator"),
]


def _hash(password: str, salt: str) -> str:
    return hashlib.scrypt(password.encode(), salt=salt.encode(), n=2**14, r=8, p=1).hex()


def seed_demo_users(db_url: str, password: str) -> int:
    with psycopg.connect(db_url) as conn:
        for login, name, role, title_id, title_en in DEMO_USERS:
            salt = secrets.token_hex(16)
            conn.execute(
                """
                INSERT INTO app.app_user (login, display_name, role, title_id, title_en, salt, password_hash, is_demo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, true)
                ON CONFLICT (login) DO UPDATE SET
                  display_name = EXCLUDED.display_name, role = EXCLUDED.role, title_id = EXCLUDED.title_id,
                  title_en = EXCLUDED.title_en, salt = EXCLUDED.salt, password_hash = EXCLUDED.password_hash
                """,
                (login, name, role, title_id, title_en, salt, _hash(password, salt)),
            )
    return len(DEMO_USERS)


if __name__ == "__main__":
    url, pw = os.environ.get("DATABASE_URL"), os.environ.get("DEMO_PASSWORD")
    if not url or not pw:
        print("DATABASE_URL and DEMO_PASSWORD must be set", file=sys.stderr)
        raise SystemExit(2)
    print(f"seeded {seed_demo_users(url, pw)} demo users")
