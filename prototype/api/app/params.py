"""ref.parameter + ref.carbon_class, cached per process (constants come only from here, TRD §6.1)."""

from app import db

_cache: dict | None = None


def clear() -> None:
    global _cache
    _cache = None


def load() -> dict:
    global _cache
    if _cache is None:
        params = db.fetch_all(
            "SELECT key, value::float8 AS value, low::float8 AS low, high::float8 AS high, unit, label_id, label_en, "
            "source_ref, provenance::text AS provenance FROM ref.parameter ORDER BY key"
        )
        classes = db.fetch_all(
            "SELECT id, code, name_id, name_en, tc_ha::float8 AS tc_ha, uncertainty_pct::float8 AS uncertainty_pct, "
            "worldcover_codes, condition, is_constraint, source_ref, provenance::text AS provenance "
            "FROM ref.carbon_class ORDER BY code"
        )
        _cache = {"parameters": params, "carbon_classes": classes}
    return _cache


def value(key: str) -> float:
    for p in load()["parameters"]:
        if p["key"] == key:
            return p["value"]
    raise KeyError(key)


def diesel_t() -> float:
    return value("solar_l_hari") * value("durasi_bor_hari") * value("ef_solar_t_l")


def tc_by_class() -> dict[str, float]:
    return {c["id"]: c["tc_ha"] for c in load()["carbon_classes"]}
