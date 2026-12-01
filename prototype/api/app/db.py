"""Connection pool and small SQL helpers. Parameterized SQL only."""

from typing import Any

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

_pool: ConnectionPool | None = None


def open_pool(db_url: str, disable_prepare: bool = False) -> ConnectionPool:
    global _pool
    kwargs = {"row_factory": dict_row, **({"prepare_threshold": None} if disable_prepare else {})}
    _pool = ConnectionPool(db_url, min_size=1, max_size=4, kwargs=kwargs, open=True)
    return _pool


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


def pool() -> ConnectionPool:
    if _pool is None:
        raise RuntimeError("database pool is not open")
    return _pool


def fetch_one(query: str, params: Any = None) -> dict | None:
    with pool().connection() as conn:
        return conn.execute(query, params).fetchone()


def fetch_all(query: str, params: Any = None) -> list[dict]:
    with pool().connection() as conn:
        return conn.execute(query, params).fetchall()


def execute(query: str, params: Any = None) -> int:
    with pool().connection() as conn:
        return conn.execute(query, params).rowcount
