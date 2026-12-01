"""Builds a self-consistent SitingResult (snake_case, EPSG:4326) like the web worker sends."""

import copy

from pyproj import Transformer

TO_UTM = Transformer.from_crs(4326, 32749, always_xy=True)
TO_LL = Transformer.from_crs(32749, 4326, always_xy=True)
DIESEL_T = 4000 * 20 * 0.00268
TARGET = (111.90, -7.10)


def _square(cx: float, cy: float, side: float = 160) -> list[list[float]]:
    h = side / 2
    ring = [(cx - h, cy + h), (cx + h, cy + h), (cx + h, cy - h), (cx - h, cy - h), (cx - h, cy + h)]
    return [list(TO_LL.transform(x, y)) for x, y in ring]


def _option(rank: int, label: str, dx: float, dy: float, co2: float, comps: dict[str, float], road_m: float = 0) -> dict:
    tx, ty = TO_UTM.transform(*TARGET)
    pad_ha = 2.56
    road = None
    if road_m:
        road = [list(TO_LL.transform(tx + dx, ty + dy - k)) for k in (0, road_m / 2, road_m)]
    return {
        "rank": rank, "label": label, "pad_xy": _square(tx + dx, ty + dy), "road_xy": road,
        "area_total_ha": pad_ha + road_m * 10 / 10_000, "area_forest_ha": 0.0, "area_lsd_ha": 0.0,
        "area_by_class": {"tegalan": pad_ha}, "co2_loss_t": co2, "well_debt_t": co2 + DIESEL_T,
        "cost_rp": sum(comps.values()), "cost_components": comps, "road_length_m": road_m,
        "dist_to_target_m": (dx * dx + dy * dy) ** 0.5,
    }


def comps(total: float) -> dict[str, float]:
    return {"pnbp": 0.0, "karbon": total * 0.1, "lsd": 0.0, "bio": total * 0.05, "konstruksi": total * 0.85}


BASE = {
    "status": "ok", "already_optimal": False, "compute_ms": 120, "engine_version": "siting-ts-1.0.0",
    "rejected_counts": {"permukiman": 12, "air": 0, "lainnya": 0, "lereng": 0, "luar_aoi": 0, "tanpa_akses": 0},
    "options": [
        _option(0, "K", 0, 0, 1261.0, comps(600e6)),
        _option(1, "A", 400, 0, 554.0, comps(446e6), road_m=200),
        _option(2, "B", -400, 300, 600.0, comps(470e6)),
        _option(3, "C", 0, -700, 700.0, comps(500e6)),
    ],
}

PARAMS = {"reach_m": 1500, "pad_ha": 2.5, "road_width_m": 10, "road_search_m": 3000,
          "include_lsd": True, "include_forest": True, "conventional_rule": "nearest"}


def result() -> dict:
    return copy.deepcopy(BASE)
